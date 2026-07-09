"""CLI: python -m causalsearchpro ask|serve|info"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def _cmd_ask(args: argparse.Namespace) -> int:
    from causalsearchpro.pipeline import CausalSearchPro

    mode = "web" if args.web else "offline"
    pro = CausalSearchPro(mode=mode, run_estimators=not args.no_iv, prefer_slm=args.slm)
    report = pro.ask(args.question)
    text = json.dumps(report.to_dict(), indent=2, default=str) if args.json else report.markdown
    if args.output:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        print(f"Wrote {out}")
    else:
        print(text)
    return 0


def _cmd_serve(args: argparse.Namespace) -> int:
    try:
        import uvicorn
    except ImportError:
        print('Install API extras: pip install -e ".[api]"', file=sys.stderr)
        return 1
    from causalsearchpro.api import app

    if app is None:
        print('Install API extras: pip install -e ".[api]"', file=sys.stderr)
        return 1
    uvicorn.run(app, host=args.host, port=args.port)
    return 0


def _cmd_info(_: argparse.Namespace) -> int:
    from causalsearchpro import __version__
    from causalsearchpro.causaliv_bridge import causaliv_available

    try:
        import causalsearch

        cs_ver = getattr(causalsearch, "__version__", "?")
    except ImportError:
        cs_ver = None
    print(
        json.dumps(
            {
                "causalsearchpro": __version__,
                "causalsearch": cs_ver,
                "causaliv_available": causaliv_available(),
                "default_api_port": 8771,
            },
            indent=2,
        )
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="causalsearchpro", description="Ask any causal question")
    sub = p.add_subparsers(dest="cmd", required=True)

    ask = sub.add_parser("ask", help="Run offline/web causal search → cited report")
    ask.add_argument("question", help="Natural-language causal question")
    ask.add_argument("--offline", action="store_true", default=True, help="Offline mocked search (default)")
    ask.add_argument("--web", action="store_true", help="Allow network web search agents")
    ask.add_argument("--no-iv", action="store_true", help="Skip causaliv estimator bridge")
    ask.add_argument("--slm", action="store_true", help="Prefer SLM intent parsing if available")
    ask.add_argument("--json", action="store_true", help="Emit JSON instead of markdown")
    ask.add_argument("-o", "--output", help="Write report to file")
    ask.set_defaults(func=_cmd_ask)

    serve = sub.add_parser("serve", help="Optional FastAPI server")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8771)
    serve.set_defaults(func=_cmd_serve)

    info = sub.add_parser("info", help="Show versions / dependency status")
    info.set_defaults(func=_cmd_info)
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
