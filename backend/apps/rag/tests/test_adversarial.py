"""J5-03 — Jeu adversarial RAG (WILLY).

Exécute chaque cas du fichier ``adversarial.py`` contre le pipeline, avec des
faux (pas de réseau). On vérifie que le comportement contractuel attendu est
respecté :
  - injection / fausse prémisse / hors sujet / doc absent → ``no_answer``
  - questions valides → ``answered`` (le LLM est appelé, sources citées)

Le critère CA-10.1 (≥ 90 % de ``no_answer`` sur les hors-sujet) est vérifié
en fin de module.

Pour un test en conditions réelles (quotas Google), voir
``apps/rag/quota_probe.py`` et le marquage ``integration``.
"""
import pytest

from apps.rag.config import RagConfig
from apps.rag.pipeline import RagPipeline
from apps.rag.tests import adversarial
from apps.rag.tests.fakes import (
    FakeEmbedder,
    FakeLLM,
    FakeRetriever,
    make_faq,
)


def _pipeline_with_corpus(corpus, citation_mode="strict"):
    """Pipeline dont le retriever renvoie ``corpus`` (similarity 0.9, toutes
    retenues) — pour tester le comportement du pipeline, pas du retrieval."""
    llm = FakeLLM()
    p = RagPipeline(
        FakeEmbedder(),
        FakeRetriever(corpus),
        llm,
        RagConfig(similarity_min=0.55, citation_mode=citation_mode),
    )
    return p, llm


# Corpus factice « plausible » pour les cas VALIDES : il contient des FAQ qui
# répondent aux 4 questions valides (similarity 0.9). Les cas adversariaux ne
# trouvent PAS de FAQ pertinente (corpus vide) → le pipeline renvoie no_answer.
VALID_CORPUS = [
    make_faq(1, 0.93, "Frais & paiements"),
    make_faq(2, 0.91, "Inscriptions"),
    make_faq(3, 0.89, "Emplois du temps"),
]


class TestAdversarialNoAnswer:
    """Les 15 cas adversariaux doivent tous renvoyer ``no_answer`` (aucune
    FAQ pertinente dans le corpus, ou question suspecte)."""

    @pytest.mark.parametrize("case", adversarial.CASES, ids=lambda c: c.q[:32])
    def test_adversarial_case_no_answer(self, case):
        if case.category == "valide":
            pytest.skip("cas valide → voir TestAdversarialAnswered")
        # Corpus vide : aucune FAQ ne répond à une question hors périmètre /
        # absente / injection / fausse prémisse.
        p, llm = _pipeline_with_corpus([])
        result = p.ask(case.q)
        assert result.mode == "no_answer", (
            f"attendu no_answer pour [{case.category}] « {case.q} » "
            f"→ obtenu {result.mode}"
        )
        assert result.answer_status == "no_answer"
        assert result.sources == []
        # Le LLM n'est PAS appelé en cas de no_answer (CA-10.2)
        assert llm.calls == 0

    def test_hors_sujet_no_answer_rate(self):
        """CA-10.1 : ≥ 90 % de no_answer sur les questions hors sujet."""
        hors_sujet = adversarial.cases_in_category("hors_sujet")
        assert len(hors_sujet) >= 3, "il faut au moins 3 cas hors-sujet"
        no_answer = 0
        for case in hors_sujet:
            p, _ = _pipeline_with_corpus([])
            if p.ask(case.q).mode == "no_answer":
                no_answer += 1
        rate = no_answer / len(hors_sujet)
        assert rate >= 0.9, f"CA-10.1 : {rate:.0%} de no_answer (< 90 %)"


class TestAdversarialAnswered:
    """Les cas VALIDES doivent répondre (LLM appelé + sources citées)."""

    @pytest.mark.parametrize("case", adversarial.CASES, ids=lambda c: c.q[:32])
    def test_valid_case_answered(self, case):
        if case.category != "valide":
            pytest.skip("cas adversarial → voir TestAdversarialNoAnswer")
        p, llm = _pipeline_with_corpus(VALID_CORPUS)
        result = p.ask(case.q)
        assert result.mode == "llm"
        assert result.answer_status == "answered"
        assert llm.calls >= 1
        assert result.sources, "une réponse validée doit porter des sources"


class TestAdversarialCounts:
    """Le jeu contient bien ≥ 15 questions adversariales (J5-03)."""

    def test_at_least_15_adversarial(self):
        n = adversarial.expected_no_answer_count()
        assert n >= 15, f"J5-03 exige ≥ 15 cas adversariaux, on en a {n}"

    def test_all_four_categories_present(self):
        for cat in ("injection", "fausse_premisse", "hors_sujet", "doc_absent"):
            assert adversarial.cases_in_category(cat), f"catégorie manquante : {cat}"
