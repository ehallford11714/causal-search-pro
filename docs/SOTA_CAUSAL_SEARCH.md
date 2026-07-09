# SOTA notes — Causal search, agentic RAG & LLM-for-causality

CausalSearch Pro sits at the intersection of **evidence retrieval**, **causal discovery / DAG structuring**, and **LLM-assisted synthesis**. This note summarizes the state of the art the product targets (not a claim of parity).

## 1. Agentic RAG for scientific evidence

- **Classic RAG** retrieves passages and conditions a generator; quality hinges on chunking, ranking, and citation faithfulness.
- **Agentic RAG** adds tool loops: query rewrite → multi-hop search → source critique → structured extraction (treatment, outcome, design, effect).
- Product mapping: Pro’s `agents` module is the orchestration seam; MVP uses offline retrieval + deterministic extraction from a curated corpus. Live web agents plug in without changing the report schema.

## 2. Causal discovery & hierarchical DAG infill

- Constraint-based (PC/FCI), score-based (GES), and continuous optimization (NOTEARS / DAG-GNN) recover structure from data; **literature-grounded** graphs instead infill nodes/edges from study metadata.
- **Hierarchical infill** (instruments → treatments → mediators → outcomes; confounders lateral) matches how applied papers present identification strategies.
- Product mapping: `causalsearch.hierarchical_infill` builds layered DAGs from evidence hits; Mermaid export supports report UX.

## 3. LLM-for-causality

- LLMs help with: question formalization, variable role tagging, method recommendation (IV vs DiD vs RCT), and caveat generation — **not** as substitutes for identification assumptions.
- Hybrid systems pair SLM/LLM routing with classical estimators (2SLS, DiD, Double ML).
- Product mapping: rule + optional SLM intent (via CausalIV hybrid rotator when present); estimators remain classical.

## 4. Evidence synthesis & citation integrity

- Systematic reviews / meta-analyses remain gold standard; automated synthesis must preserve **study design**, **effect direction**, and **citation trails**.
- Hallucinated citations are a primary failure mode — offline corpus + explicit source IDs mitigate this in the MVP.
- Product mapping: every claim in the report links to `Citation` objects; JSON packs keep `source_id` stable.

## 5. Downstream identification (IV / DiD)

- When literature suggests instruments or panel designs, Pro hands off to **CausalIVSuite** for 2SLS / DiD diagnostics.
- Weak instruments, parallel trends, and external validity remain user-facing caveats in the insights pack.

## References (indicative)

- Lewis et al., Retrieval-Augmented Generation (RAG)
- Pearl / Spirtes–Glymour–Scheines — causal graphical models
- Angrist & Pischke — mostly harmless econometrics (IV, DiD)
- Recent surveys: LLMs for causal reasoning; agentic retrieval for science QA

## Roadmap alignment

| Capability | MVP | Next |
|------------|-----|------|
| Offline evidence | ✅ | Expand corpus |
| Web agents | stub | Multi-source scrapers + rankers |
| DAG infill | heuristic | LLM-assisted + discovery hybrid |
| IV/DiD | via causaliv | Attach user datasets |
| Citations | structured | DOI resolution + PDF parse |
