"""Tests for S3-11: --pipeline CLI flag (no API key, no Icarus)."""

import pytest
import agents.pipeline as pipeline_mod
import main


def fake_result(status):
    return {
        "request": "8-bit counter",
        "status": status,
        "stage": "done",
        "message": "",
        "report": "/tmp/counter8_report.md",
    }


def test_pipeline_pass_exit_0(monkeypatch, capsys):
    monkeypatch.setattr(pipeline_mod, "run_pipeline", lambda *a, **k: fake_result("PASS"))
    code = main.main(["8-bit counter", "--pipeline"])
    assert code == 0
    out = capsys.readouterr().out
    assert "counter8_report.md" in out


def test_pipeline_fail_exit_1(monkeypatch):
    monkeypatch.setattr(pipeline_mod, "run_pipeline", lambda *a, **k: fake_result("FAIL"))
    assert main.main(["8-bit counter", "--pipeline"]) == 1


def test_pipeline_error_exit_2(monkeypatch):
    monkeypatch.setattr(pipeline_mod, "run_pipeline", lambda *a, **k: fake_result("ERROR"))
    assert main.main(["8-bit counter", "--pipeline"]) == 2


def test_pipeline_with_verify_is_usage_error(capsys):
    with pytest.raises(SystemExit) as excinfo:
        main.main(["8-bit counter", "--pipeline", "--verify"])
    assert excinfo.value.code == 2