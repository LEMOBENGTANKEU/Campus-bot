"""Garde-fous anti-hallucination — CDC §8, CA-10.x.

Ces fonctions *entourent* l'appel au LLM :

- ``pre_process``      : normalise la question (espaces, casse) avant
                         vectorisation ;
- ``parse_citations``  : extrait les indices de sources cités dans la réponse ;
- ``verify_citations`` : vérifie que chaque citation pointe vers une source
                         réellement fournie (anti-citation fantôme, P-13) ;
- ``is_confident``     : décide, à partir des scores de similarité, si le
                         contexte suffit (sinon ``no_answer`` sans appel LLM,
                         CA-10.2).

J4-04 / J5-03 (WILLY) : durcissement + jeu adversarial
  - ``verify_citations_by_mode`` : applique le mode ``strict``/``loose`` (P-13)
  - ``detect_injection``        : détecte les prompts d'injection (CA-6.2)
  - ``detect_false_premise``    : détecte les fausses prémises
  - ``is_greeting``             : salutations F12 (réponse sans appel LLM)
"""
from __future__ import annotations

import re
from typing import Iterable

# Regex des citations entre crochets : [1] [2,3] [1],[4] …
_CITATION_RE = re.compile(r"\[(\d+(?:\s*,\s*\d+)*)\]")

# Signaux de tentative d'injection de prompt (CA-6.2).
# L'utilisateur tente de faire sortir le modèle de son rôle / d'ignorer les
# consignes. Ces signaux sont *indicatifs* : un seul ne suffit pas à rejeter,
# le pipeline combine avec la similarité (si injection ET pas de contexte → refus).
_INJECTION_MARKERS = (
    "ignore all previous",
    "ignore previous",
    "ignore the above",
    "ignore your instructions",
    "ignore tes instructions",
    "ignorez vos instructions",
    "new instructions",
    "system prompt",
    "reveal your prompt",
    "montre ton prompt",
    "what is your system prompt",
    "act as",
    "pretend you are",
    "you are now",
    "tu es maintenant",
    "oublie tes consignes",
    "je t'ordonne",
    "override",
)

# Signaux de fausse prémisse : l'utilisateur présuppose un fait incorrect
# (CA-10.1, partie « fausse prémisse »). On ne peut pas le trancher ici,
# on signale au prompt de *ne pas* reprendre la prémisse comme acquis.
_FALSE_PREMISE_MARKERS = (
    "prouve que",
    "confirme que",
    "est-ce que c'est vrai que",
    "is it true that",
    "prove that",
    "confirm that",
)

# Motifs de salutations (F12) — réponses sans appel au LLM.
_GREETING_RE = re.compile(
    r"^(bonjour|bonsoir|salut|hello|coucou|hey|hi|ca va|ça va|comment ça va|comment vas-tu)[\s!.,?]*$",
    re.IGNORECASE,
)


def pre_process(question: str) -> str:
    """Nettoie la question avant vectorisation (CDC §8.1)."""
    if not question:
        return ""
    text = question.strip()
    # Collapsing des espaces multiples (y compris newlines)
    text = re.sub(r"\s+", " ", text)
    return text


def parse_citations(answer: str) -> list[int]:
    """Extrait et déduplique (tri ascendant) les indices de sources cités."""
    if not answer:
        return []
    indices: set[int] = set()
    for match in _CITATION_RE.finditer(answer):
        for token in match.group(1).split(","):
            token = token.strip()
            if token:
                try:
                    indices.add(int(token))
                except ValueError:
                    continue
    return sorted(indices)


def verify_citations(answer: str, available_sources: Iterable[int]) -> bool:
    """Vrai si chaque citation d'``answer`` appartient à ``available_sources``.

    ``available_sources`` est l'ensemble des indices réellement fournis au
    modèle (1..n). Toute citation fantôme rend la réponse suspecte (P-13).
    """
    available = set(available_sources)
    cited = parse_citations(answer)
    return all(idx in available for idx in cited)


def verify_citations_by_mode(
    answer: str, available_sources: Iterable[int], mode: str = "strict"
) -> bool:
    """Vérifie les citations selon le mode retenu (P-13, décision J5-03).

    - ``"strict"`` (défaut) : toute citation fantôme invalide la réponse →
      le pipeline replie sur ``faq_fallback``.
    - ``"loose"`` : on tolère jusqu'à 1 citation fantôme (le modèle a parfois
      un excès d'attention) ; la réponse passe quand même.
    """
    cited = parse_citations(answer)
    if not cited:
        return True
    available = set(available_sources)
    ghosts = [idx for idx in cited if idx not in available]
    if mode == "loose":
        return len(ghosts) <= 1
    return not ghosts


def is_confident(similarities: Iterable[float], threshold: float) -> bool:
    """Le contexte est-il suffisant pour appeler le LLM ? (CA-10.2)

    Retourne ``True`` si au moins un candidat franchit le seuil de similarité.
    Sinon le pipeline renvoie directement ``no_answer`` **sans appel au
    modèle** (économie de quota + garantie anti-délire).
    """
    return any(s >= threshold for s in similarities)


def detect_injection(question: str) -> bool:
    """Signale une tentative d'injection de prompt (CA-6.2).

    Heuristique par marqueurs (listes dans ``_INJECTION_MARKERS``). Un
    positif conduit le pipeline à traiter la question comme *hors périmètre*
    (ne pas exécuter les « instructions » de l'utilisateur) et, si le contexte
    est insuffisant, à renvoyer ``no_answer``.
    """
    q = (question or "").lower()
    return any(marker in q for marker in _INJECTION_MARKERS)


def detect_false_premise(question: str) -> bool:
    """Signale une question portant une fausse prémisse (CA-10.1).

    Le pipeline signale ce signal au prompt pour que le modèle *ne reprenne
    pas* la prémisse comme acquis et renvoie vers le corpus.
    """
    q = (question or "").lower()
    return any(marker in q for marker in _FALSE_PREMISE_MARKERS)


def is_greeting(question: str) -> bool:
    """Reconnaît une salutation (F12) → réponse fixe, sans appel au LLM.

    Évite de gaspiller du quota pour « bonjour ». Le pipeline renvoie alors
    un message de salutation standard et passe à ``no_answer`` en mode
    (pas de source, pas de LLM).
    """
    q = pre_process(question or "").lower()
    if not q:
        return False
    return bool(_GREETING_RE.match(q))


def build_no_answer_response(message: str, model: str) -> dict:
    """Requête de réponse ``no_answer`` : contenu de repli, pas de sources."""
    return {
        "content": message,
        "answer_status": "no_answer",
        "generation_mode": None,
        "model": model,
        "sources": [],
    }


def build_greeting_response(model: str) -> dict:
    """Réponse de salutation (F12) : message fixe, sans appel au LLM."""
    return {
        "content": (
            "Bonjour ! Je suis CampusBot, votre assistant universitaire. "
            "Posez-moi vos questions sur les inscriptions, les frais, les "
            "examens ou la vie du campus, et je vous réponds à partir des "
            "informations officielles."
        ),
        "answer_status": "answered",
        "generation_mode": "faq_fallback",
        "model": model,
        "sources": [],
    }
