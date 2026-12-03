"""Embeddings Gemini pour le RAG (CDC §8, D-01).

Exposes deux fonctions, ``embed_query`` et ``embed_document``, qui renvoient
un ``RagVector`` (vecteur de 768 valeurs, D-01 / P-02). En échec d'API,
elles lèvent ``EmbeddingUnavailableError`` : le pipeline replie alors sur la
recherche plein texte PostgreSQL (CDC §8.2) au lieu de bloquer.

Le SDK est importé en différé pour que les tests unitaires (faux) tournent
sans dépendance réseau.
"""
from __future__ import annotations

from typing import Protocol, Sequence

from apps.rag.config import RagConfig


class EmbeddingUnavailableError(RuntimeError):
    """L'API d'embedding est indisponible / quota atteint / erreur.

    Le pipeline intercepte cette exception et bascule sur le repli plein
    texte (CDC §8.2).
    """


class Embedder(Protocol):
    """Contrat d'embedder (injection de dépendances, CDC §D.4)."""

    def embed_query(self, text: str) -> list[float]: ...

    def embed_document(self, text: str) -> list[float]: ...


class RagVector:
    """Vecteur d'embedding + métadonnées de traçabilité (CDC §8)."""

    __slots__ = ("values", "model", "dimension")

    def __init__(self, values: Sequence[float], model: str, dimension: int):
        if len(values) != dimension:
            raise ValueError(
                f"Dimension incohérente : {len(values)} ≠ {dimension} "
                f"(modèle {model})."
            )
        self.values = list(values)
        self.model = model
        self.dimension = dimension

    def __len__(self) -> int:
        return len(self.values)


class GeminiEmbedder:
    """Wrapper du SDK ``google-generativeai`` pour les embeddings.

    Un seul embedder sert à la fois les requêtes et les documents : le
    modèle et la dimension sont identiques (contrainte de la recherche
    cosinus — voir DATABASE_SCHEMA.md §2.4).
    """

    def __init__(self, config: RagConfig, client=None):
        self._config = config
        # ``client`` injectable pour les tests (un faux).
        self._client = client

    def _sdk(self):
        if self._client is not None:
            return self._client
        import google.generativeai as genai  # import différé (pas de réseau)

        key = self._config.extra.get("api_key")
        if key:
            genai.configure(api_key=key)
        self._client = genai
        return genai

    def _embed(self, text: str) -> list[float]:
        cfg = self._config
        try:
            result = self._sdk().embed_content(
                model=cfg.embedding_model,
                content=text,
            )
            values = result["embedding"]
        except Exception as exc:  # noqa: BLE001 — tous les échecs API
            raise EmbeddingUnavailableError(str(exc)) from exc
        return values

    def embed_query(self, text: str) -> list[float]:
        return self._embed(text)

    def embed_document(self, text: str) -> list[float]:
        return self._embed(text)

    def vectorize(self, text: str) -> RagVector:
        values = self._embed(text)
        return RagVector(
            values,
            model=self._config.embedding_model,
            dimension=self._config.embedding_dim,
        )


def create_embedder(config: RagConfig, client=None) -> Embedder:
    """Fabrique d'embedder — pointe par défaut sur ``GeminiEmbedder``."""
    return GeminiEmbedder(config, client=client)
