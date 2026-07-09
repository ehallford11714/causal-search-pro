"""End-to-end CausalSearch Pro pipeline on top of causalsearch."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

from causalsearchpro.agents import AgentTrace, critique_from_library, rewrite_query
from causalsearchpro.causaliv_bridge import EstimatorResult, estimate_for_method
from causalsearchpro.report import ProReport

Mode = Literal["offline", "web"]


def _dag_to_mermaid(dag: dict[str, Any]) -> str:
    lines = ["flowchart LR"]
    edges = dag.get("edges") or []
    if not edges:
        # variables-only fallback
        vars_ = dag.get("variables") or []
        if vars_:
            for v in vars_[:8]:
                vid = str(v.get("id") or v.get("label") or "n").replace(" ", "_")
                lines.append(f"  {vid}[{v.get('label', vid)}]")
        else:
            lines.append("  empty[No edges]")
        return "\n".join(lines)
    for e in edges:
        src = str(e.get("source", "src")).replace(" ", "_")
        tgt = str(e.get("target", "tgt")).replace(" ", "_")
        kind = e.get("kind") or e.get("relation") or "causes"
        lines.append(f'  {src} -->|"{kind}"| {tgt}')
    return "\n".join(lines)


def _citations_from_evidence(evidence: list[Any]) -> list[dict[str, Any]]:
    cites: list[dict[str, Any]] = []
    for i, ev in enumerate(evidence):
        if hasattr(ev, "to_dict"):
            d = ev.to_dict()
        elif isinstance(ev, dict):
            d = ev
        else:
            d = {"claim": str(ev)}
        cites.append(
            {
                "source_id": d.get("source") or f"ev_{i}",
                "title": (d.get("claim") or "")[:120],
                "url": d.get("url"),
                "snippet": d.get("claim") or "",
                "polarity": d.get("polarity"),
            }
        )
    return cites


def _synthesize(
    *,
    question: str,
    mode: str,
    lib_report: Any,
    agent: AgentTrace,
    estimator: EstimatorResult | None,
) -> ProReport:
    estimand = getattr(lib_report, "recommended_estimand", "unknown")
    dag = getattr(lib_report, "dag", {}) or {}
    evidence = list(getattr(lib_report, "evidence", []) or [])
    answer = getattr(lib_report, "answer", "") or ""
    summary = (
        f"For «{question}», CausalSearch Pro retrieved {len(evidence)} evidence claim(s) "
        f"(mode={mode}). Recommended estimand/method: **{estimand}**. {answer}"
    ).strip()

    caveats = list(agent.critique)
    caveats.append("Software-assisted synthesis does not prove identification assumptions.")
    if estimator and not estimator.available:
        caveats.append(estimator.note)

    citations = _citations_from_evidence(evidence)
    mermaid = _dag_to_mermaid(dag)

    md_lines = [
        "# CausalSearch Pro Report",
        "",
        f"**Question:** {question}",
        "",
        f"**Mode:** `{mode}` · **Recommended method:** `{estimand}`",
        "",
        "## Summary",
        summary,
        "",
        "## Agent trace",
        f"- rewritten query: {agent.rewritten}",
    ]
    for note in agent.critique:
        md_lines.append(f"- critique: {note}")
    for step in agent.steps:
        md_lines.append(f"- step `{step.get('name')}` [{step.get('status')}] {step.get('detail', '')}")

    md_lines += ["", "## Evidence"]
    for i, cite in enumerate(citations, start=1):
        url = f" — {cite['url']}" if cite.get("url") else ""
        md_lines.append(f"{i}. {cite.get('snippet', '')}{url}")

    md_lines += ["", "## DAG", "```mermaid", mermaid, "```", ""]

    lib_md = getattr(lib_report, "markdown", "") or ""
    if lib_md:
        md_lines += ["## Library report (causalsearch)", "", lib_md, ""]

    if estimator:
        md_lines += [
            "## Estimator bridge (causaliv)",
            f"- method=`{estimator.method}` available={estimator.available}",
            f"- estimate={estimator.estimate}",
            f"- diagnostics={estimator.diagnostics}",
            f"- {estimator.note}",
            "",
        ]

    md_lines += ["## Caveats"]
    for c in caveats:
        md_lines.append(f"- {c}")

    md_lines += ["", "## Citations"]
    for c in citations:
        url = f" {c['url']}" if c.get("url") else ""
        md_lines.append(f"- {c.get('title', '')}{url}")

    evidence_dicts = [e.to_dict() if hasattr(e, "to_dict") else (e if isinstance(e, dict) else {"claim": str(e)}) for e in evidence]

    return ProReport(
        question=question,
        mode=mode,
        summary=summary,
        recommended_method=str(estimand),
        evidence=evidence_dicts,
        dag=dag if isinstance(dag, dict) else {},
        mermaid=mermaid,
        citations=citations,
        agent={
            "original": agent.original,
            "rewritten": agent.rewritten,
            "critique": agent.critique,
            "steps": agent.steps,
        },
        estimator=estimator.to_dict() if estimator else None,
        caveats=caveats,
        markdown="\n".join(md_lines),
        library_report=lib_report.to_dict() if hasattr(lib_report, "to_dict") else {},
    )


@dataclass
class CausalSearchPro:
    """Product orchestrator over causalsearch.CausalSearchAgent + causaliv bridge."""

    mode: Mode = "offline"
    top_k: int = 5
    run_estimators: bool = True
    prefer_slm: bool = False

    def ask(self, question: str) -> ProReport:
        from causalsearch import CausalSearchAgent

        rewritten = rewrite_query(question)
        allow_network = self.mode == "web"
        agent = CausalSearchAgent(
            allow_network=allow_network,
            prefer_slm=self.prefer_slm,
            max_infill_level=3,
        )
        lib_report = agent.run(rewritten)

        steps = [s.to_dict() if hasattr(s, "to_dict") else dict(s) for s in (lib_report.steps or [])]
        trace = AgentTrace(
            original=question,
            rewritten=rewritten,
            critique=critique_from_library(lib_report),
            steps=steps,
        )

        estimator = None
        if self.run_estimators:
            # Prefer library causaliv hook if it already ran with data; else demo bridge
            civ = getattr(lib_report, "causaliv", None)
            if civ is not None and getattr(civ, "available", False) and getattr(civ, "method", None) not in (None, "deferred"):
                estimator = EstimatorResult(
                    method=str(civ.method),
                    available=True,
                    estimate=None,
                    diagnostics=getattr(civ, "meta", {}) or {},
                    note=getattr(civ, "summary", "causaliv hook"),
                )
            else:
                estimator = estimate_for_method(lib_report.recommended_estimand)

        mode = "web" if allow_network else "offline"
        # Library may still be offline curated even if web requested without network tools
        web = getattr(lib_report, "web", None)
        if web is not None and getattr(web, "mode", None):
            mode = str(web.mode)

        return _synthesize(
            question=question,
            mode=mode,
            lib_report=lib_report,
            agent=trace,
            estimator=estimator,
        )
