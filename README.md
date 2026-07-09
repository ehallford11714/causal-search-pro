<p align="center">
  <img src="assets/logo.svg" alt="CausalSearch Pro" width="96" height="96" />
</p>

# CausalSearch Pro

**Ask any causal question.** Product layer on [`causalsearch`](../CausalSearch): SLM + web agents → DAG hierarchical infill → optional IV/DiD via [`causaliv`](../CausalIVSuite) → cited markdown/JSON report.

Pricing-agnostic architecture: library core + CLI + optional FastAPI (**:8771**). No billing hooks. Does not touch NextFrameSeq face demo (:8765).

## Install

```bash
cd CausalSearchPro
pip install -e ../CausalSearch
pip install -e ../CausalIVSuite   # optional but recommended
pip install -e ".[dev,api]"
```

## Quick start

```bash
python -m causalsearchpro ask "Does lagged SPY volume cause AAPL returns?" --offline
python -m causalsearchpro ask "What instruments identify smile → affect?" --json -o out/report.json
python -m causalsearchpro ask "minimum wage employment" --no-iv
python -m causalsearchpro info
```

### FastAPI (optional)

```bash
pip install -e ".[api]"
python -m causalsearchpro serve --port 8771
# POST /ask  {"question":"...","offline":true}
```

## License

MIT
