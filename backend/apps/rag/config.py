"""Configuration du pipeline RAG — CDC §8, D-01 / D-02 / D-04.

Toutes les valeurs proviennent de l'environnement (``.env``), avec des
défauts cohérents avec le contrat. Le pipeline reçoit ces paramètres par
injection de dépendances (CDC §D.4) : le développement se fait avec des
faux, puis on branche le réel.

J4-04 (WILLY) : durcissement des garde-fous
  - ``llm_timeout`` 20 s + 1 relance (CDC §8.5)
  - ``citation_mode`` strict/souple (P-13, décision J5-03)
  - ``greeting_patterns`` pour F12 (salutations, réponse sans appel LLM)
  - codes d'erreur ``UPSTREAM_QUOTA`` / ``UPSTREAM_ERROR`` (429/503)
"""
from dataclasses import dataclass, field
from datetime import timedelta

from django.conf import settings


@dataclass(frozen=True)
class RagConfig:
    """Paramètres de recherche/génération du RAG (CDC §8)."""

    top_k: int = 4                       # D-02 : nombre de candidats pgvector
    similarity_min: float = 0.55        # D-02 : seuil de similarité cosinus

    # --- Génération LLM (J4-04 : timeout 20 s + 1 relance) ---------------
    llm_timeout: timedelta = timedelta(seconds=20)   # CDC §8.5 / J4-04
    retry_on_timeout: int = 1           # CDC §8.5 : 1 relance si timeout

    # --- Modèles (D-01 / D-04 / P-02) -----------------------------------
    embedding_model: str = "text-embedding-004"
    embedding_dim: int = 768            # P-02 (confirmé au J1-02)
    chat_model: str = "gemini-1.5-flash"

    # --- Contexte & messages (CDC §8.4, D-12) ---------------------------
    context_messages: int = 6           # 6 derniers messages

    # --- Comportement en absence de contexte (CDC §8.4) -----------------
    no_answer_message: str = (
        "Je n'ai pas trouvé de réponse fiable à cette question. "
        "Contactez la scolarité : scolarite@uhy.cm ou bureau 12, bâtiment A."
    )

    # --- Mode de vérification des citations (P-13, décision J5-03) -------
    # "strict" : toute citation fantôme → repli faq_fallback (défaut, le plus sûr)
    # "loose"  : tolère les citations absentes (on renvoie quand même la réponse)
    citation_mode: str = "strict"

    # --- F12 : salutations (réponse sans appel LLM, économie de quota) ---
    greeting_patterns: tuple = (
        "bonjour", "bonsoir", "salut", "hello", "coucou", "hey",
        "ca va", "ça va", "comment ça va", "bonjour campusbot",
    )

    # --- Codes d'erreur amont (contrat §4 : 429/503) ---------------------
    quota_error_code: str = "UPSTREAM_QUOTA"
    upstream_error_code: str = "UPSTREAM_ERROR"

    extra: dict = field(default_factory=dict)

    @classmethod
    def from_settings(cls) -> "RagConfig":
        """Construit une config depuis ``settings`` (variables d'env)."""
        s = settings
        return cls(
            top_k=getattr(s, "RAG_TOP_K", 4),
            similarity_min=getattr(s, "RAG_SIMILARITY_MIN", 0.55),
            llm_timeout=timedelta(seconds=getattr(s, "RAG_LLM_TIMEOUT_S", 20)),
            embedding_model=getattr(s, "EMBEDDING_MODEL", cls().embedding_model),
            chat_model=getattr(s, "CHAT_MODEL", cls().chat_model),
            embedding_dim=768,  # confirmé P-02 au J1-02
        )
