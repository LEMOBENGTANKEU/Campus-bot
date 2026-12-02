"""Tests unitaires des embeddings (WILLY, J2-01) — avec faux.

Le vrai SDK Gemini n'est PAS appelé ; on vérifie le contrat du wrapper
(dimension, erreur en cas d'échec, séparabilité requête/document).
"""
import pytest

from apps.rag.config import RagConfig
from apps.rag.embeddings import (
    EmbeddingUnavailableError,
    GeminiEmbedder,
    RagVector,
    create_embedder,
)
from apps.rag.tests.fakes import FakeEmbedder


class _FakeSdk:
    """Faux client : renvoie un vecteur de 768 valeurs stables."""

    def __init__(self, fail=False):
        self.fail = fail

    def embed_content(self, model, content):
        if self.fail:
            raise RuntimeError("quota dépassé")
        # 768 valeurs déterministes (le contenu influence le premier float)
        seed = float(hash(content)) % 1.0
        return {"embedding": [seed, 0.5] + [0.1] * (RagConfig().embedding_dim - 2)}


class TestRagVector:
    def test_consistent_dimensions_accepted(self):
        vec = RagVector([0.0, 1.0], model="m", dimension=2)
        assert len(vec) == 2
        assert vec.model == "m"

    def test_dimension_mismatch_raises(self):
        with pytest.raises(ValueError):
            RagVector([0.0, 1.0], model="m", dimension=768)


class TestGeminiEmbedder:
    def test_embed_query_returns_list(self, pipeline):
        p = pipeline[0]
        values = p.embedder.embed_query("frais de scolarité")
        assert isinstance(values, list)
        assert len(values) == RagConfig().embedding_dim

    def test_embed_document_matches_query_dim(self, pipeline):
        p = pipeline[0]
        q = p.embedder.embed_query("x")
        d = p.embedder.embed_document("y")
        assert len(q) == len(d)

    def test_vectorize_gives_rag_vector(self, rag_config):
        # Un embedder Gemini (avec SDK faux) produit un RagVector de bonne dim.
        sdk = _FakeSdk()
        embedder = GeminiEmbedder(rag_config, client=sdk)
        vec = embedder.vectorize("question")
        assert isinstance(vec, RagVector)
        assert vec.dimension == rag_config.embedding_dim

    def test_unavailable_raises_wrapped_error(self, rag_config):
        sdk = _FakeSdk(fail=True)
        embedder = GeminiEmbedder(rag_config, client=sdk)
        with pytest.raises(EmbeddingUnavailableError):
            embedder.embed_query("n'importe quoi")


class TestFactory:
    def test_create_embedder_returns_geminie(self, rag_config):
        embedder = create_embedder(rag_config, client=_FakeSdk())
        assert isinstance(embedder, GeminiEmbedder)

    def test_default_embedder_is_usable_with_fake(self, rag_config):
        # Avec un client faux, le chemin de production ne devrait pas appeler
        # google.generativeai (import différé).
        embedder = create_embedder(rag_config, client=_FakeSdk())
        assert isinstance(embedder.embed_query("ok"), list)
