"""Product agents — thin wrappers around causalsearch agent steps."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class AgentTrace:
    original: str
    rewritten: str
    critique: list[str]
    steps: list[dict[str, Any]]


def rewrite_query(question: str) -> str:
    q = (question or "").strip()
    if not q:
        return q
    lower = q.lower()
    if not any(w in lower for w in ("effect", "impact", "cause", "causal", "does", "iv", "did", "instrument")):
        return f"What is the causal effect: {q}"
    return q


def critique_from_library(report: Any) -> list[str]:
    notes: list[str] = []
    estimand = getattr(report, "recommended_estimand", "") or ""
    evidence = getattr(report, "evidence", []) or []
    if not evidence:
        notes.append("No evidence claims — widen query or enable web agents.")
    if estimand in ("ate", "unknown"):
        notes.append("Estimand is associative/ATE-style — strengthen design (IV/DiD/RCT) if claiming causality.")
    if "iv" in estimand:
        notes.append("IV path recommended — check exclusion restriction and first-stage strength.")
    if "did" in estimand:
        notes.append("DiD path recommended — parallel trends must be justified.")
    if getattr(report, "offline", True) is False:
        notes.append("Network search was enabled for this run.")
    else:
        notes.append("Offline curated/mocked search mode.")
    return notes
