#!/usr/bin/env python
"""J5-03 — Vérification des quotas Google en conditions réelles (WILLY).

Script autonome (Django PAS requis). Mesure, sur le modèle de génération et
le modèle d'embedding configurés, en conditions réelles :
  - taux de réussite / échec (quota 429),
  - latence p50 / p95,
  - volume par minute (pour dimensionner le quota chat ``D-14`` : 20/min,
    100/jour).

Usage :
    export GEMINI_API_KEY="..."
    python apps/rag/quota_probe.py [--embeddings 10] [--generations 10] [--concurrent 5]

Lancer **avant** le gel J6 pour :
  1. confirmer qu'aucun quota n'est atteint (sinon réduire les lots
     d'ingestion — Plan B du J2/J5),
  2. estimer le coût/jour au volume cible,
  3. renseigner ``docs/DECISIONS.md`` §4 (quotas observés).

Sortie : un rapport console lisible + une ligne JSON (``--json``) à copier
dans DECISIONS.md.
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import time
from dataclasses import dataclass, field
from typing import Callable

# ---------------------------------------------------------------------------
# Paramètres par défaut (cohérents avec config.RagConfig)
# ---------------------------------------------------------------------------
DEFAULT_EMBED_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-004")
DEFAULT_CHAT_MODEL = os.getenv("CHAT_MODEL", "gemini-1.5-flash")

_SAMPLE_DOC = (
    "Les frais de scolarité de la licence sont de 150 000 FCFA par an, "
    "payables en trois tranches : 60 000 à l'inscription, 45 000 le 15 "
    "décembre et 45 000 le 15 mars."
)
_SAMPLE_PROMPT = (
    "Tu es CampusBot. Réponds en français à partir du contexte. "
    "CONTEXTE : " + _SAMPLE_DOC + " QUESTION : combien ça coûte ?"
)


@dataclass
class ProbeResult:
    kind: str
    model: str
    n: int
    ok: int = 0
    failures: int = 0
    quota_hits: int = 0
    latencies_ms: list[float] = field(default_factory=list)

    @property
    def p50_ms(self) -> float:
        return _percentile(self.latencies_ms, 50)

    @property
    def p95_ms(self) -> float:
        return _percentile(self.latencies_ms, 95)

    @property
    def success_rate(self) -> float:
        return (self.ok / self.n) if self.n else 0.0


def _percentile(values: list[float], pct: int) -> float:
    if not values:
        return 0.0
    s = sorted(values)
    k = (len(s) - 1) * (pct / 100)
    f = int(k)
    c = min(f + 1, len(s) - 1)
    return s[f] + (s[c] - s[f]) * (k - f)


def _is_quota_error(exc: BaseException) -> bool:
    """Heuristique : l'échec est-il un quota/limit (429) ?"""
    text = str(exc).lower()
    return any(t in text for t in ("429", "quota", "rate limit", "resource",
                                    "exhausted", "too many"))


def _timed_call(fn: Callable[[], None], result: ProbeResult) -> None:
    start = time.perf_counter()
    try:
        fn()
        result.ok += 1
    except Exception as exc:  # noqa: BLE001
        result.failures += 1
        if _is_quota_error(exc):
            result.quota_hits += 1
    finally:
        result.latencies_ms.append((time.perf_counter() - start) * 1000.0)


def probe_embedding(genai, model: str, n: int) -> ProbeResult:
    res = ProbeResult(kind="embedding", model=model, n=n)
    for _ in range(n):
        _timed_call(lambda: genai.embed_content(model=model, content=_SAMPLE_DOC), res)
    return res


def probe_generation(genai, model: str, n: int) -> ProbeResult:
    res = ProbeResult(kind="generation", model=model, n=n)
    for _ in range(n):
        def _gen():
            m = genai.GenerativeModel(model)
            m.generate_content(_SAMPLE_PROMPT)
        _timed_call(_gen, res)
    return res


def main() -> int:
    ap = argparse.ArgumentParser(description="Probe des quotas Google Gemini (J5-03).")
    ap.add_argument("--embeddings", type=int, default=5,
                    help="nombre d'appels embedding à mesurer")
    ap.add_argument("--generations", type=int, default=5,
                    help="nombre d'appels génération à mesurer")
    ap.add_argument("--json", action="store_true", help="sortie JSON (copier dans DECISIONS.md)")
    args = ap.parse_args()

    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key:
        print("✗ GEMINI_API_KEY absente. Définissez-la puis relancez.")
        return 2

    import google.generativeai as genai  # import différé
    genai.configure(api_key=key)

    results = [
        probe_embedding(genai, DEFAULT_EMBED_MODEL, args.embeddings),
        probe_generation(genai, DEFAULT_CHAT_MODEL, args.generations),
    ]

    report = {
        "date": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "embed_model": DEFAULT_EMBED_MODEL,
        "chat_model": DEFAULT_CHAT_MODEL,
        "probe": [
            {
                "kind": r.kind,
                "model": r.model,
                "requests": r.n,
                "ok": r.ok,
                "failures": r.failures,
                "quota_hits": r.quota_hits,
                "success_rate": round(r.success_rate, 3),
                "p50_ms": round(r.p50_ms, 1),
                "p95_ms": round(r.p95_ms, 1),
            }
            for r in results
        ],
    }

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print("\n=== Quotas Google (J5-03) ===")
        for r in results:
            print(f"\n[{r.kind.upper()}] {r.model}")
            print(f"  appels      : {r.n}   ok={r.ok}   échecs={r.failures} "
                  f"(quota={r.quota_hits})")
            print(f"  taux succès : {r.success_rate:.1%}")
            print(f"  latence p50 : {r.p50_ms:.0f} ms   p95 : {r.p95_ms:.0f} ms")
        any_quota = any(r.quota_hits for r in results)
        print("\nConclusion :", "⚠ QUOTA ATTEINT — réduire les lots d'ingestion (Plan B)."
                              if any_quota
                              else "✓ aucun quota atteint ; volumes conformes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
