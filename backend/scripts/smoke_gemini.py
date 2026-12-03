#!/usr/bin/env python
"""Verify one Gemini embedding and one generation request using environment config."""
from __future__ import annotations

import os
import sys

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-004")
CHAT_MODEL = os.getenv("CHAT_MODEL", "gemini-1.5-flash")
EXPECTED_DIMENSION = 768
SAMPLE_TEXT = "CampusBot répond aux questions des étudiants à partir des FAQ."
SAMPLE_PROMPT = (
    "Réponds en une phrase en français : que fait CampusBot ? "
    "Contexte : CampusBot aide les étudiants à trouver des informations universitaires."
)


def main() -> int:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("GEMINI_API_KEY is not set; export it before running this smoke test.", file=sys.stderr)
        return 2

    import google.generativeai as genai

    genai.configure(api_key=api_key)

    embedding_result = genai.embed_content(
        model=EMBEDDING_MODEL,
        content=SAMPLE_TEXT,
    )
    embedding = embedding_result["embedding"]

    generation_result = genai.GenerativeModel(CHAT_MODEL).generate_content(
        SAMPLE_PROMPT
    )
    generated_text = generation_result.text.strip()

    if len(embedding) != EXPECTED_DIMENSION:
        raise RuntimeError(
            f"{EMBEDDING_MODEL} returned {len(embedding)} dimensions; "
            f"expected {EXPECTED_DIMENSION}."
        )
    if not generated_text:
        raise RuntimeError(f"{CHAT_MODEL} returned an empty response.")

    print(f"Embedding: {EMBEDDING_MODEL}, dimensions={len(embedding)} (OK)")
    print(f"Generation: {CHAT_MODEL} (OK)")
    print(f"Sample response: {generated_text}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
