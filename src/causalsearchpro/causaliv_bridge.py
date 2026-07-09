"""Optional causaliv bridge with graceful stubs."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

import numpy as np
import pandas as pd

_HAS_CAUSALIV = False
try:
    from causaliv import difference_in_differences, estimate_2sls  # type: ignore
    from causaliv.adapters import synthetic_iv_dgp  # type: ignore

    _HAS_CAUSALIV = True
except Exception:  # noqa: BLE001 — optional dep
    estimate_2sls = None  # type: ignore
    difference_in_differences = None  # type: ignore
    synthetic_iv_dgp = None  # type: ignore


@dataclass
class EstimatorResult:
    method: str
    available: bool
    estimate: float | None
    diagnostics: dict[str, Any]
    note: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def causaliv_available() -> bool:
    return _HAS_CAUSALIV


def _fallback_iv(n: int = 400, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    z = rng.normal(size=n)
    u = rng.normal(size=n)
    x = 0.8 * z + 0.5 * u + rng.normal(scale=0.3, size=n)
    y = 1.5 * x + u + rng.normal(scale=0.5, size=n)
    return pd.DataFrame({"Z": z, "X": x, "Y": y})


def _synthetic_did(n_units: int = 40, t_pre: int = 5, t_post: int = 5, seed: int = 11) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(n_units):
        treated = int(i >= n_units // 2)
        for t in range(t_pre + t_post):
            post = int(t >= t_pre)
            y = 2.0 + 0.3 * treated + 0.2 * post + 1.0 * treated * post + rng.normal(scale=0.4)
            rows.append({"unit": i, "time": t, "treated": treated, "post": post, "y": y})
    return pd.DataFrame(rows)


def run_iv_demo(*, seed: int = 7) -> EstimatorResult:
    if not _HAS_CAUSALIV or estimate_2sls is None:
        return EstimatorResult(
            method="2sls",
            available=False,
            estimate=None,
            diagnostics={},
            note="causaliv not installed — pip install -e ../CausalIVSuite",
        )
    df = synthetic_iv_dgp(400, seed=seed) if synthetic_iv_dgp is not None else _fallback_iv(seed=seed)
    res = estimate_2sls(df["Z"], df["X"], df["Y"])
    return EstimatorResult(
        method="2sls",
        available=True,
        estimate=float(res.beta_iv),
        diagnostics={"first_stage_f": float(res.first_stage_f), "n": int(res.n_obs)},
        note="Synthetic IV DGP demo via causaliv.estimate_2sls",
    )


def run_did_demo(*, seed: int = 11) -> EstimatorResult:
    if not _HAS_CAUSALIV or difference_in_differences is None:
        return EstimatorResult(
            method="did",
            available=False,
            estimate=None,
            diagnostics={},
            note="causaliv not installed — pip install -e ../CausalIVSuite",
        )
    df = _synthetic_did(seed=seed)
    res = difference_in_differences(y=df["y"], treated=df["treated"], post=df["post"])
    return EstimatorResult(
        method="did",
        available=True,
        estimate=float(res.att),
        diagnostics={"n": int(res.n_obs)},
        note="Synthetic DiD panel demo via causaliv.difference_in_differences",
    )


def _normalize_method(method: str) -> str:
    m = (method or "").lower()
    if "iv" in m or "2sls" in m:
        return "iv"
    if "did" in m or "diff" in m:
        return "did"
    if "rct" in m:
        return "rct"
    return "observational"


def estimate_for_method(method: str) -> EstimatorResult:
    m = _normalize_method(method)
    if m == "iv":
        return run_iv_demo()
    if m == "did":
        return run_did_demo()
    if m == "rct":
        return EstimatorResult(
            method="rct",
            available=True,
            estimate=None,
            diagnostics={},
            note="RCT designs: synthesize literature effects; no local estimator run.",
        )
    return EstimatorResult(
        method="observational",
        available=True,
        estimate=None,
        diagnostics={},
        note="Observational synthesis only — identification not established.",
    )
