"""Fixtures partagées pour les tests RAG (WILLY, J2-01).

Aucun accès réseau ni base : les doublons ``fakes`` suffisent. Les fixtures
ici sont volontairement minimales pour rester réutilisables par les autres
suites (planning J2-03 : « factories utilisées par ≥ 2 suites »).
"""
from __future__ import annotations

import pytest

from apps.rag.config import RagConfig
from apps.rag.pipeline import RagPipeline
from apps.rag.tests.fakes import (
    FakeEmbedder,
    FakeLLM,
    FakeRetriever,
    make_faq,
)


@pytest.fixture
def rag_config() -> RagConfig:
    """Config RAG par défaut (valeur de dev, non issue de Django)."""
    return RagConfig(top_k=4, similarity_min=0.55)


@pytest.fixture
def candidate_faqs():
    """Quatre FAQ candidates, similarités décroissantes (une sous le seuil)."""
    return [
        make_faq(1, 0.93, "Frais & paiements"),
        make_faq(2, 0.81, "Inscriptions"),
        make_faq(3, 0.62, "Emplois du temps"),
        make_faq(4, 0.40, "Examens"),  # sous 0,55 → exclue par le threshold
    ]


@pytest.fixture
def pipeline(rag_config, candidate_faqs):
    """Pipeline complet avec faux (embedder, retriever, LLM)."""
    embedder = FakeEmbedder()
    retriever = FakeRetriever(candidate_faqs)
    llm = FakeLLM()
    return RagPipeline(embedder, retriever, llm, rag_config), {
        "embedder": embedder,
        "retriever": retriever,
        "llm": llm,
        "config": rag_config,
    }
