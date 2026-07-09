import json

from causalsearchpro import CausalSearchPro


def test_ask_offline_markdown():
    report = CausalSearchPro(mode="offline", run_estimators=False).ask(
        "Does lagged SPY volume cause AAPL returns?"
    )
    assert "CausalSearch Pro Report" in report.markdown
    assert report.recommended_method
    assert report.dag is not None


def test_ask_json_serializable():
    report = CausalSearchPro(mode="offline", run_estimators=False).ask(
        "What instruments identify smile → affect?"
    )
    payload = report.to_dict()
    json.dumps(payload, default=str)
    assert payload["question"]


def test_cli_ask(tmp_path):
    from causalsearchpro.cli import main

    out = tmp_path / "r.md"
    rc = main(
        [
            "ask",
            "Does campaign spend cause sales?",
            "--offline",
            "--no-iv",
            "-o",
            str(out),
        ]
    )
    assert rc == 0
    assert out.exists()
    assert "Report" in out.read_text(encoding="utf-8")
