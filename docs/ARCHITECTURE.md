# Architecture — CausalSearch Pro

## Layers

1. **Ingest** — natural-language causal question + mode (`offline` | `web`)
2. **Retrieve** — `causalsearch.CausalSearcher` (offline corpus; web falls back)
3. **Structure** — `hierarchical_infill` → layered DAG + method recommendation
4. **Estimate** (optional) — `causaliv` 2SLS / DiD on synthetic or attached tabular data
5. **Synthesize** — SLM-style rule synthesizer → cited markdown/JSON report
6. **Serve** — CLI or FastAPI on port **8771**

## Offline-first MVP

All demos and tests run without network. Web mode is a reserved agent hook that currently falls back to the offline corpus with an explicit meta flag.

## Optional CausalIV bridge

If `causaliv` is importable, Pro runs a lightweight IV/DiD path when the DAG recommends `iv` or `did`. Otherwise estimators are stubbed and the report notes the missing dependency.

## Surfaces

| Surface | Entry |
|---------|--------|
| CLI | `python -m causalsearchpro ask "..."` |
| API | `python -m causalsearchpro serve --port 8771` |
| Library | `from causalsearchpro import CausalSearchPro` |
