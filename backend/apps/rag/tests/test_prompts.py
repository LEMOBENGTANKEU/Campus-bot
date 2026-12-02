"""Tests unitaires des prompts RAG (WILLY, J2-01).

Vérifie la forme du prompt : contexte numéroté, historique, question,
et le comportement « pas de contexte ».
"""
from apps.rag.prompts import (
    FetchedFaq,
    HistoryMessage,
    build_prompt,
    refusal_prompt,
)


def _faq(i, cat="Frais"):
    return FetchedFaq(
        index=i,
        faq_id=f"faq-{i}",
        question=f"Q{i}",
        answer=f"A{i}",
        category_name=cat,
        similarity=0.9,
    )


class TestBuildPrompt:
    def test_includes_numbered_context(self):
        prompt = build_prompt("frais ?", [_faq(1), _faq(2)])
        assert "[1]" in prompt and "[2]" in prompt
        assert "Frais" in prompt
        assert "frais ?" in prompt

    def test_empty_context_says_none(self):
        prompt = build_prompt("question ?", [])
        assert "(aucune FAQ pertinente trouvée)" in prompt

    def test_history_included_when_present(self):
        history = [
            HistoryMessage("user", "combien ça coûte ?"),
            HistoryMessage("assistant", "150 000 FCFA [1]."),
        ]
        prompt = build_prompt("et la 2e tranche ?", [_faq(1)], history)
        assert "Étudiant" in prompt
        assert "CampusBot" in prompt
        assert "combien ça coûte ?" in prompt

    def test_no_history_block_when_absent(self):
        prompt = build_prompt("question ?", [_faq(1)])
        assert "HISTORIQUE DE LA CONVERSATION" not in prompt

    def test_response_instruction_present(self):
        prompt = build_prompt("q", [_faq(1)])
        assert "RÉPONSE :" in prompt

    def test_refusal_prompt_mentions_scolarity(self):
        assert "scolarité" in refusal_prompt()
