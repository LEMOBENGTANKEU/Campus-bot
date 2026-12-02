"""Pipeline RAG — CDC §8 (recherche → génération → garde-fous).

Orchestration avec **injection de dépendances** (CDC §D.4) : le pipeline ne
connaît ni le SDK Gemini ni la base. On lui injecte un ``embedder``, un
``retriever``, un ``llm`` et des ``guards`` ; le développement se fait avec
des faux, puis on branche le réel.

Déroulement par question (CDC §8) :
  1. Validation + prétraitement de la question (``guards.pre_process``)
  2. Vectorisation (``embedder.embed_query``) ; en échec → repli plein texte
  3. Recherche pgvector top_k (``retriever.search``)
  4. ``guards.is_confident`` : si aucun candidat au-dessus du seuil →
     ``no_answer`` **sans appel LLM** (CA-10.2)
  5. Génération (``llm.generate``) avec prompt + sources
  6. ``guards.verify_citations`` : si citation fantôme → ``faq_fallback``
  7. Enregistrement atomique (message user + assistant + sources + journal)
     — effectué par la vue qui appelle ce pipeline (``views_ask.py``, J3-03)

Le mode de génération retourné (``RagResult.mode``) :
  - ``"llm"``           : réponse reformulée par Gemini, avec sources
  - ``"faq_fallback"``  : LLM indisponible ou citation invalidée → texte de la
                          meilleure FAQ repris tel quel
  - ``"no_answer"``     : aucun contexte pertinent → message de repli, sans
                          source ni LLM
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Protocol

from apps.rag.config import RagConfig
from apps.rag.embeddings import EmbeddingUnavailableError
from apps.rag.guards import (
    build_no_answer_response,
    is_confident,
    pre_process,
    verify_citations,
)
from apps.rag.prompts import FetchedFaq, HistoryMessage, build_prompt


# ---------------------------------------------------------------------------
# Contrats (Protocols) des dépendances injectées
# ---------------------------------------------------------------------------
class Retriever(Protocol):
    """Recherche vectorielle (implémentée par RAYANNE, J2-02).

    ``search`` reçoit le vecteur de la question (list[float]) et renvoie des
    candidats ``FetchedFaq`` triés par similarité décroissante, filtres :
    documents **actifs** et **READY** uniquement (CA-5.2).
    """

    def search(self, embedding: list[float], k: int,
               threshold: float) -> list[FetchedFaq]: ...


class LLM(Protocol):
    """Génération (Gemini Flash). ``generate`` doit honorer le timeout."""

    def generate(self, prompt: str, timeout_s: float,
                 context: dict) -> str: ...


# ---------------------------------------------------------------------------
# Résultat du pipeline (consommé par la vue chat, J3-03)
# ---------------------------------------------------------------------------
@dataclass
class RagResult:
    """Sortie du pipeline, prête à être persistée par la vue."""

    mode: str                                # "llm" | "faq_fallback" | "no_answer"
    answer: str
    sources: list[FetchedFaq] = field(default_factory=list)
    model: str = ""
    latency_ms: int = 0
    similarity_scores: list[float] = field(default_factory=list)
    # J4-04 : si l'échec amont est un quota (et non un timeout), la vue peut
    # rendre 429 UPSTREAM_QUOTA (contrat §4) plutôt qu'un 503 générique.
    upstream_quota: bool = False

    @property
    def answer_status(self) -> str:
        return "answered" if self.mode in ("llm", "faq_fallback") else "no_answer"

    def to_message_payload(self) -> dict:
        """Forme sérialisable pour le message assistant (contrat §6.5)."""
        return {
            "role": "assistant",
            "content": self.answer,
            "answer_status": self.answer_status,
            "generation_mode": self.mode if self.mode == "llm" else (
                self.mode if self.mode == "faq_fallback" else None
            ),
            "model": self.model or None,
            "latency_ms": self.latency_ms,
            "sources": [
                {
                    "faq_id": s.faq_id,
                    "question": s.question,
                    "category": {"name": s.category_name},
                }
                for s in self.sources
            ],
        }


class RagPipeline:
    """Assemble embedder + retriever + LLM + guards (injection de dépendances)."""

    def __init__(self, embedder, retriever: Retriever, llm: LLM,
                 config: RagConfig, guards=None):
        self.embedder = embedder
        self.retriever = retriever
        self.llm = llm
        self.config = config
        # ``guards`` est par défaut le module ``apps.rag.guards`` (les fonctions
        # pures). On l'importe ici pour que ``g.pre_process`` etc. soient
        # toujours résolus.
        import apps.rag.guards as default_guards
        self.guards = guards or default_guards

    # -- pipeline principal ------------------------------------------------
    def ask(self, question: str,
            history: list[HistoryMessage] | None = None) -> RagResult:
        cfg = self.config
        g = self.guards
        start = time.perf_counter()
        clean = g.pre_process(question)

        # 2. Vectorisation — en échec, on tente le repli plein texte plus bas
        embedding: list[float] | None = None
        embed_error = False
        try:
            embedding = self.embedder.embed_query(clean)
        except EmbeddingUnavailableError:
            embed_error = True

        # 3. Recherche
        candidates: list[FetchedFaq] = []
        if not embed_error and embedding is not None:
            candidates = self.retriever.search(
                embedding, cfg.top_k, cfg.similarity_min
            )

        # 2bis. F12 — salutation : réponse fixe, SANS appel au LLM (économie)
        if g.is_greeting(clean):
            payload = g.build_greeting_response(cfg.chat_model)
            return RagResult(
                mode=payload["generation_mode"],
                answer=payload["content"],
                model=cfg.chat_model,
                latency_ms=_ms(start),
            )

        # Signaux adversariaux (J4-04) : injection / fausse prémisse.
        adversarial = g.detect_injection(clean)
        false_premise = g.detect_false_premise(clean)

        # 4. Confiance — si insuffisant (ou embedding en échec) → no_answer
        similarities = [c.similarity for c in candidates if c.similarity is not None]
        # Une question adversariale/hors-sujet sans contexte fiable est refusée
        # sans LLM (CA-10.1 : ≥ 90 % de no_answer sur hors-sujet).
        if not g.is_confident(similarities, cfg.similarity_min) and not candidates:
            payload = g.build_no_answer_response(cfg.no_answer_message, cfg.chat_model)
            return RagResult(
                mode="no_answer",
                answer=payload["content"],
                model=cfg.chat_model,
                latency_ms=_ms(start),
            )

        # 5. Génération — prompt v2 durci + timeout 20 s + 1 relance (J4-04)
        context_faq = build_prompt(
            clean,
            candidates,
            history or [],
            adversarial=adversarial,
            false_premise=false_premise,
        )
        answer = self._generate_with_retry(context_faq, candidates, cfg)
        last_err = self._last_upstream_error
        upstream_quota = bool(getattr(last_err, "quota_exhausted", False))
        if answer is None:
            # Échec du LLM (timeout épuisé / quota) → faq_fallback (meilleure FAQ)
            best = candidates[0] if candidates else None
            if best is not None:
                return RagResult(
                    mode="faq_fallback",
                    answer=best.answer,
                    sources=[best],
                    model=cfg.chat_model,
                    latency_ms=_ms(start),
                    similarity_scores=similarities,
                    upstream_quota=upstream_quota,
                )
            payload = g.build_no_answer_response(cfg.no_answer_message, cfg.chat_model)
            return RagResult(
                mode="no_answer",
                answer=payload["content"],
                model=cfg.chat_model,
                latency_ms=_ms(start),
                upstream_quota=upstream_quota,
            )

        # 6. Vérification des citations selon le mode (P-13, J5-03)
        available = {f.index for f in candidates}
        if not g.verify_citations_by_mode(answer, available, cfg.citation_mode):
            best = candidates[0]
            return RagResult(
                mode="faq_fallback",
                answer=best.answer if best else cfg.no_answer_message,
                sources=[best] if best else [],
                model=cfg.chat_model,
                latency_ms=_ms(start),
                similarity_scores=similarities,
            )

        # Succès — réponse LLM avec sources
        return RagResult(
            mode="llm",
            answer=answer,
            sources=list(candidates),
            model=cfg.chat_model,
            latency_ms=_ms(start),
            similarity_scores=similarities,
        )

    # -- génération avec timeout + 1 relance (CDC §8.5, J4-04) -----------
    def _generate_with_retry(self, prompt: str, candidates, cfg: RagConfig):
        """Appelle le LLM, avec 1 relance en cas de timeout (CDC §8.5).

        En cas d'échec définitif (timeout épuisé OU quota amont), renvoie
        ``None`` : le pipeline bascule alors sur ``faq_fallback`` (CDC §8.5).
        Le quota amont est distingué pour que la vue puisse rendre
        ``429 UPSTREAM_QUOTA`` (contrat §4) au lieu d'un 503 générique.
        """
        attempts = 1 + max(0, cfg.retry_on_timeout)
        last: Exception | None = None
        for attempt in range(attempts):
            try:
                return self.llm.generate(
                    prompt,
                    timeout_s=cfg.llm_timeout.total_seconds(),
                    context={"faqs": candidates},
                )
            except Exception as exc:  # noqa: BLE001 — timeout / quota / erreur
                last = exc
                # Un échec de quota n'a pas de chance à la relance : on stoppe.
                if getattr(exc, "quota_exhausted", False):
                    break
                if attempt + 1 >= attempts:
                    break
        self._last_upstream_error = last
        return None

    _last_upstream_error: Exception | None = None

    def last_upstream_error(self):
        """Erreur amont éventuelle (pour que la vue rende 429/503 + code)."""
        return self._last_upstream_error


def _ms(start: float) -> int:
    return int((time.perf_counter() - start) * 1000)


def create_pipeline(config: RagConfig, embedder, retriever, llm,
                    guards=None) -> RagPipeline:
    """Fabrique standard du pipeline (injecte le module ``guards`` par défaut)."""
    import apps.rag.guards as default_guards
    return RagPipeline(
        embedder=embedder,
        retriever=retriever,
        llm=llm,
        config=config,
        guards=guards or default_guards,
    )
