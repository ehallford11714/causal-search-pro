"""Product report schema for CausalSearch Pro."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class ProReport:
    """Cited product report wrapping causalsearch + optional causaliv."""

    question: str
    mode: str
    summary: str
    recommended_method: str
    evidence: list[dict[str, Any]] = field(default_factory=list)
    dag: dict[str, Any] = field(default_factory=dict)
    mermaid: str = ""
    citations: list[dict[str, Any]] = field(default_factory=list)
    agent: dict[str, Any] = field(default_factory=dict)
    estimator: dict[str, Any] | None = None
    caveats: list[str] = field(default_factory=list)
    markdown: str = ""
    library_report: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
