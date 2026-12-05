"""Tests for the web UI. No API key and no network: pipeline and client are fakes."""
import json
import sys
import types
from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

import app  # noqa: E402

APP_FILE = str(Path(__file__).resolve().parents[1] / "app.py")
DESIGN = "module counter8 (input clk, input rst_n, output reg [7:0] count);\nendmodule\n"


class FakeClient:
    model = "fake-model"

    def __init__(self):
        self.stats = [{"ok": True, "latency_s": 4.0, "total_tokens": 100},
                      {"ok": False, "latency_s": 30.0}]


def make_result(tmp_path, status="PASS", stage="report", message=""):
    design = tmp_path / "counter8.v"
    design.write_text(DESIGN, encoding="utf-8")
    report = tmp_path / "counter8_report.md"
    report.write_text("# Report\nAll good.\n", encoding="utf-8")
    return {"status": status, "stage": stage, "message": message, "design": design, "report": report,
            "spec": {"module_name": "counter8", "summary": "An 8-bit counter.",
                     "ports": [{"name": "clk", "direction": "input", "width": 1}],
                     "behaviour": ["counts up when enabled"]},
            "verification": {"iterations": 1, "history": [
                {"attempt": 0, "kind": "compile_error", "errors": [{"message": "syntax error"}], "log": ""},
                {"attempt": 1, "kind": "ok", "errors": [], "log": "PASS count=10\n"}]},
            "testbench_check": {"trusted": True, "reason": "fails the do-nothing stub"},
            "lint": [{"code": "L1", "line": None, "message": "possible latch"}],
            "versions": {"rtl_gen": "v1.0", "spec_intake": "v1.0"}, "stage_times": {"rtl": 3.2}}


@pytest.fixture
def live(tmp_path, monkeypatch):
    """Patch the pipeline and the client, and point the recorded runs at tmp_path."""
    monkeypatch.setenv("VERILOOP_RUNS_DIR", str(tmp_path / "runs"))
    holder = {"result": make_result(tmp_path)}
    fake = types.ModuleType("agents.pipeline")
    fake.run_pipeline = lambda request, client=None: holder["result"]
    monkeypatch.setitem(sys.modules, "agents.pipeline", fake)
    monkeypatch.setattr("agents.gemini_client.GeminiClient", FakeClient)
    return holder


def run_app():
    at = AppTest.from_file(APP_FILE, default_timeout=20)
    at.run()
    return at


def click_run(at):
    at.button[0].click().run()
    return at


# ---- a live run ---------------------------------------------------------------------------

def test_a_passing_run_shows_a_banner_and_all_seven_tabs(live):
    at = click_run(run_app())
    assert not at.exception
    assert "PASS at stage 'report'" in at.success[0].value
    assert [t.label for t in at.tabs] == ["Specification", "Design", "Testbench", "Verification",
                                          "Lint", "Report", "Run info"]


def test_the_generated_design_and_spec_are_shown(live):
    at = click_run(run_app())
    assert any("module counter8" in c.value for c in at.code)
    assert any("counts up when enabled" in m.value for m in at.markdown)


def test_a_failed_run_is_an_error_banner_with_the_message(live):
    live["result"] = {"status": "FAIL", "stage": "verify", "message": "compile_error after 3 repairs"}
    at = click_run(run_app())
    assert not at.exception
    assert "FAIL at stage 'verify': compile_error after 3 repairs" in at.error[0].value


def test_a_missing_api_key_is_one_warning(live, monkeypatch):
    from agents.gemini_client import GeminiConfigError

    def no_key():
        raise GeminiConfigError("GEMINI_API_KEY not found. Check your .env file.")

    monkeypatch.setattr("agents.gemini_client.GeminiClient", no_key)
    at = click_run(run_app())
    assert not at.exception
    assert "GEMINI_API_KEY not found" in at.warning[0].value


def test_a_crashing_pipeline_is_shown_not_raised(live, monkeypatch):
    def boom(request, client=None):
        raise RuntimeError("boom")

    monkeypatch.setattr(sys.modules["agents.pipeline"], "run_pipeline", boom)
    at = click_run(run_app())
    assert not at.exception
    assert "RuntimeError: boom" in at.warning[0].value


def test_the_run_button_is_disabled_for_an_empty_request(live):
    at = run_app()
    at.text_area[0].set_value("   ").run()
    assert at.button[0].disabled


# ---- save and replay ----------------------------------------------------------------------

def test_a_run_can_be_saved_and_replayed_offline(live, tmp_path):
    at = click_run(run_app())
    at.button[1].click().run()
    saved = list((tmp_path / "runs").glob("counter8_*.json"))
    assert len(saved) == 1
    data = json.loads(saved[0].read_text(encoding="utf-8"))
    assert data["files"]["design"] == DESIGN and data["calls"]["calls"] == 2

    replay = run_app()                      # a fresh session, no pipeline call
    replay.radio[0].set_value(app.REPLAY).run()
    assert not replay.exception
    assert "PASS at stage 'report'" in replay.success[0].value


def test_replay_is_only_offered_when_a_recording_exists(live):
    assert run_app().radio[0].options == [app.LIVE]


# ---- helpers ------------------------------------------------------------------------------

def test_snapshot_inlines_files_and_is_plain_json(tmp_path):
    data = app.snapshot(make_result(tmp_path), FakeClient().stats, "fake-model")
    json.dumps(data)                         # must not raise: no Path objects left
    assert data["files"]["design"] == DESIGN and data["files"]["testbench"] == ""
    assert data["model"] == "fake-model"


def test_call_summary_counts_failures_latency_and_tokens():
    assert app.call_summary(FakeClient().stats) == {"calls": 2, "failed": 1, "avg_latency_s": 4.0, "tokens": 100}
    assert app.call_summary([]) == {"calls": 0, "failed": 0, "avg_latency_s": None, "tokens": None}


def test_first_message_prefers_errors_then_the_log():
    assert app.first_message({"errors": [{"message": "bad"}]}) == "bad"
    assert app.first_message({"errors": [], "log": "\nPASS count=10\n"}) == "PASS count=10"
    assert app.first_message({}) == ""