"""Doublons (faux) pour les tests unitaires du module RAG — CDC §D.4.

Ces objets permettent de tester le pipeline **sans réseau** ni base : on
injecte ces faux à la place du SDK Gemini, du retriever pgvector et du LLM.
Ils reproduisent le comportement contractuel minimal.
"""
from __future__ import annotations

import hashlib
from typing import Sequence

from apps.rag.embeddings import EmbeddingUnavailableError
from apps.rag.prompts import FetchedFaq


class FakeEmbedder:
    """Embedder déterministe : hache le texte en un vecteur pseudo-768.

    Deux textes *identiques* donnent le même vecteur ; deux textes *proches*
    (mêmes mots-clés) donnent des vecteurs de cosinus élevé. Pour les tests
    de pipeline seul le fait « un vecteur est produit » compte.
    """

    DIM = 768

    def __init__(self, dimension: int = 768, fail: bool = False):
        self.dimension = dimension
        self.fail = fail
        self.calls: list[str] = []

    def _vector(self, text: str) -> list[float]:
        digest = hashlib.md5(text.encode("utf-8")).digest()
        # Tire ``dimension`` floats stables depuis le digest
        values = []
        i = 0
        while len(values) < self.dimension:
            values.append((digest[i % len(digest)] / 255.0) * 2 - 1.0)
            i += 1
        return values

    def embed_query(self, text: str) -> list[float]:
        if self.fail:
            raise EmbeddingUnavailableError("quota")
        self.calls.append(text)
        return self._vector(text)

    def embed_document(self, text: str) -> list[float]:
        return self.embed_query(text)


class FakeRetriever:
    """Retriever de test : renvoie une liste fixe de ``FetchedFaq``.

    Respecte ``threshold`` : ne renvoie que les candidats dont la similarité
    est ≥ seuil, triés décroissants, borné à ``k``.
    """

    def __init__(self, faqs: list[FetchedFaq]):
        self._faqs = faqs

    def search(self, embedding, k: int, threshold: float) -> list[FetchedFaq]:
        ranked = [
            f for f in self._faqs
            if f.similarity is not None and f.similarity >= threshold
        ]
        ranked.sort(key=lambda f: f.similarity, reverse=True)
        return ranked[:k]


class FakeLLM:
    """LLM de test : produit une réponse déterministe avec citations.

    - ``answer_template`` : corps de la réponse (peut contenir ``[1]``).
    - ``raise`` : si True, simule un échec LLM → le pipeline doit replier.
    - ``timeout_s`` : consigné pour vérification.
    """

    def __init__(self, answer_template: str = "Réponse factice {citations}",
                 raise_error: bool = False, quota_exhausted: bool = False):
        self.answer_template = answer_template
        self.raise_error = raise_error
        self.quota_exhausted = quota_exhausted
        self.last_prompt: str | None = None
        self.last_timeout: float | None = None
        self.calls = 0

    def generate(self, prompt: str, timeout_s: float, context: dict) -> str:
        self.calls += 1
        self.last_prompt = prompt
        self.last_timeout = timeout_s
        if self.raise_error or self.quota_exhausted:
            exc = RuntimeError(
                "quota amont épuisé" if self.quota_exhausted else "llm timeout simulé"
            )
            exc.quota_exhausted = self.quota_exhausted
            raise exc
        faqs: Sequence[FetchedFaq] = context.get("faqs", [])
        citations = " ".join(f"[{f.index}]" for f in faqs)
        return self.answer_template.format(citations=citations)


def make_faq(index: int, sim: float, category: str = "Frais & paiements") -> FetchedFaq:
    """Construit une ``FetchedFaq`` de test."""
    return FetchedFaq(
        index=index,
        faq_id=f"faq-{index:04d}",
        question=f"Question {index}",
        answer=f"Réponse {index} à la question {index}.",
        category_name=category,
        similarity=sim,
    )
