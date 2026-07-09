"""Optional FastAPI surface — default port 8771."""

from __future__ import annotations

from typing import Any

from causalsearchpro.pipeline import CausalSearchPro

try:
    from fastapi import FastAPI
    from pydantic import BaseModel, Field
except ImportError:  # pragma: no cover
    FastAPI = None  # type: ignore
    BaseModel = object  # type: ignore
    Field = None  # type: ignore


if FastAPI is not None:

    class AskRequest(BaseModel):  # type: ignore[misc,valid-type]
        question: str = Field(..., min_length=1)
        offline: bool = True
        run_estimators: bool = True

    class AskResponse(BaseModel):  # type: ignore[misc,valid-type]
        ok: bool
        report: dict[str, Any]

    app = FastAPI(title="CausalSearch Pro", version="0.1.0")

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "causalsearchpro"}

    @app.post("/ask", response_model=AskResponse)
    def ask(req: AskRequest) -> AskResponse:
        mode = "offline" if req.offline else "web"
        pro = CausalSearchPro(mode=mode, run_estimators=req.run_estimators)
        report = pro.ask(req.question)
        return AskResponse(ok=True, report=report.to_dict())

else:  # pragma: no cover
    app = None  # type: ignore
