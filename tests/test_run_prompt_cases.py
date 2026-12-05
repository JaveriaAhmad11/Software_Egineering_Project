"""Tests for the golden-set runner (SCRUM-53, SCRUM-63): no API key, no Icarus, no real pipeline."""
import json
import re
from datetime import datetime
from pathlib import Path

import pytest

from agents.gemini_client import GeminiConfigError
from tests import run_prompt_cases as rpc

CASES_FILE = Path(__file__).with_name("prompt_cases.json")
NOW = datetime(2026, 12, 28, 14, 5, 0)

CASE_A = {"id": "PC-01", "name": "counter", "request": "counter", "ports": ["clk", "rst_n", "en", "count"]}
CASE_B = {"id": "PC-02", "name": "mux", "request": "mux", "ports": ["a", "b", "y"]}


class FakeClient:
    model = "fake-model"

    def __init__(self):
        self.stats = []


def spec_with(*names):
    return {"ports": [{"name": n, "direction": "input", "width": 1} for n in names]}


def passing(ports=("clk", "rst_n", "en", "count"), **kw):
    base = {"status": "PASS", "stage": "report", "message": "", "spec": spec_with(*ports),
            "verification": {"iterations": 1}, "lint": [], "testbench_check": {"trusted": True},
            "versions": {"spec_intake": "v1.0", "rtl_gen": "v1.0"}}
    return {**base, **kw}


class FakePipeline:
    """Stands in for run_pipeline: returns prepared results and records calls on the shared client."""

    def __init__(self, results, stats=None):
        self.results, self.stats, self.requests = results, stats or {}, []

    def __call__(self, request, client=None):
        self.requests.append(request)
        client.stats.extend(self.stats.get(request, []))
        outcome = self.results[request]
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


def go(tmp_path, cases, results, stats=None, existing=""):
    out = tmp_path / "docs" / "sprint3" / "pipeline_results.md"
    out.parent.mkdir(parents=True)
    out.write_text(existing, encoding="utf-8")
    client, pipeline, log = FakeClient(), FakePipeline(results, stats), []
    code = rpc.run_pipeline_mode(cases, client_factory=lambda: client, pipeline=pipeline,
                                 out_file=out, now=NOW, progress=log.append)
    return code, pipeline, out.read_text(encoding="utf-8"), log


OK = {"ok": True, "latency_s": 4.0, "total_tokens": 100}
BAD = {"ok": False, "latency_s": 30.0}


def test_golden_set_has_eight_cases_with_unique_ids():
    cases = json.loads(CASES_FILE.read_text(encoding="utf-8"))
    assert len(cases) == 8
    assert len({c["id"] for c in cases}) == 8


def test_every_case_names_its_ports_in_the_request():
    for case in json.loads(CASES_FILE.read_text(encoding="utf-8")):
        assert set(case) == {"id", "name", "request", "ports"}
        for port in case["ports"]:
            assert re.search(r"\b" + re.escape(port) + r"\b", case["request"]), (case["id"], port)


def test_a_combinational_case_exists_to_expose_latch_risk():
    cases = json.loads(CASES_FILE.read_text(encoding="utf-8"))
    assert any("clk" not in c["ports"] and "priority" in c["request"] for c in cases)


def test_only_selects_the_named_cases():
    assert [c["id"] for c in rpc.load_cases("PC-03, pc-01")] == ["PC-01", "PC-03"]


def test_unknown_case_id_is_an_error_line(capsys):
    assert rpc.main(["--only", "PC-99"]) == 2
    assert "unknown case id(s): PC-99" in capsys.readouterr().out


def test_every_selected_case_goes_through_the_pipeline(tmp_path):
    code, pipeline, _, _ = go(tmp_path, [CASE_A, CASE_B], {"counter": passing(), "mux": passing(("a", "b", "y"))})
    assert code == 0 and pipeline.requests == ["counter", "mux"]


def test_results_name_model_run_versions_and_counts(tmp_path, monkeypatch):
    monkeypatch.setenv("RUN_BY", "Laraib")
    _, _, text, _ = go(tmp_path, [CASE_A], {"counter": passing()}, stats={"counter": [OK, OK]})
    assert "## Run 2026-12-28 14:05 | model fake-model | run by Laraib" in text
    assert "rtl_gen v1.0, spec_intake v1.0" in text
    assert "**PASS:** 1" in text and "**Gemini calls:** 2 (failed: 0)" in text
    assert "**Tokens:** 200" in text


def test_calls_and_latency_come_from_the_shared_client(tmp_path):
    _, _, text, _ = go(tmp_path, [CASE_A], {"counter": passing()}, stats={"counter": [OK, BAD, OK]})
    assert "(failed: 1)" in text and "| 3 | 4.0 |" in text


def test_results_are_appended_not_overwritten(tmp_path):
    _, _, text, _ = go(tmp_path, [CASE_A], {"counter": passing()}, existing="OLD RUN\n")
    assert text.startswith("OLD RUN\n") and text.count("## Run") == 1


def test_failures_are_recorded_with_their_stage_and_message(tmp_path):
    failed = {"status": "FAIL", "stage": "verify", "message": "compile_error after 3 repairs",
              "spec": spec_with("a", "b", "y"), "verification": {"iterations": 3}, "lint": [{"code": "L1"}]}
    _, _, text, _ = go(tmp_path, [CASE_A, CASE_B], {"counter": passing(), "mux": failed})
    assert "**PASS:** 1 | **FAIL:** 1" in text
    assert "* PC-02 FAIL at verify: compile_error after 3 repairs" in text
    assert "| PC-02 mux | FAIL | verify | 3 | - | 1 |" in text


def test_spec_ports_are_compared_with_the_expected_ports(tmp_path):
    results = {"counter": passing(ports=("clk", "rst_n", "count", "extra"))}
    _, _, text, _ = go(tmp_path, [CASE_A], results)
    assert "missing en; extra extra" in text and "exactly as requested:** 0 of 1" in text


def test_rejected_testbench_is_shown_with_its_reason(tmp_path):
    rejected = passing(testbench_check={"trusted": False, "reason": "passes a do-nothing stub | vacuous"})
    _, _, text, _ = go(tmp_path, [CASE_A], {"counter": rejected})
    assert "rejected: passes a do-nothing stub / vacuous" in text


def test_a_crashing_pipeline_is_recorded_as_error(tmp_path):
    code, _, text, _ = go(tmp_path, [CASE_A, CASE_B],
                          {"counter": RuntimeError("boom"), "mux": passing(("a", "b", "y"))})
    assert code == 0 and "* PC-01 ERROR at pipeline: RuntimeError: boom" in text
    assert "**ERROR:** 1" in text and "**PASS:** 1" in text


def test_missing_report_fields_do_not_break_the_runner(tmp_path):
    _, _, text, _ = go(tmp_path, [CASE_A], {"counter": {"status": "PASS"}})
    assert "| PC-01 counter | PASS | - | - | - | 0 | no spec |" in text
    assert "**Prompt versions:** not reported" in text


def test_missing_api_key_is_one_clear_line(tmp_path):
    def no_key():
        raise GeminiConfigError("GEMINI_API_KEY not found. Check your .env file.")

    log = []
    code = rpc.run_pipeline_mode([CASE_A], client_factory=no_key, pipeline=FakePipeline({}),
                                 out_file=tmp_path / "r.md", progress=log.append)
    assert code == 2 and log == ["ERROR: GEMINI_API_KEY not found. Check your .env file."]
    assert not (tmp_path / "r.md").exists()


def test_interrupted_run_records_the_finished_cases(tmp_path):
    def interrupt(request, client=None):
        if request == "mux":
            raise KeyboardInterrupt
        return passing()

    out = tmp_path / "r.md"
    code = rpc.run_pipeline_mode([CASE_A, CASE_B], client_factory=FakeClient, pipeline=interrupt,
                                 out_file=out, now=NOW, progress=lambda s: None)
    text = out.read_text(encoding="utf-8")
    assert code == 2 and "PARTIAL: 1 of 2 cases" in text


def test_sprint1_mode_still_checks_and_appends(tmp_path, monkeypatch):
    design = tmp_path / "counter8.v"
    design.write_text("module counter8 (input clk, input rst_n, input en, output reg [7:0] count);\n"
                      "always @(posedge clk) count <= count + 1;\nendmodule\n", encoding="utf-8")
    out = tmp_path / "prompt_test_results.md"
    monkeypatch.setattr(rpc, "OUT_FILE", out)
    monkeypatch.setattr(rpc, "generate_rtl", lambda request: design)
    monkeypatch.setattr(rpc, "run_verification",
                        lambda path: {"compiled": True, "errors": [], "log": ""})
    rpc.run_prompt_mode([CASE_A])
    text = out.read_text(encoding="utf-8")
    assert "| PC-01 | counter | PASS | none |" in text and "Result: 1/1 passed" in text


def test_cases_option_reads_another_file(tmp_path):
    other = tmp_path / "edge.json"
    other.write_text(json.dumps([{"id": "EC-01", "name": "vague", "request": "make something"}]),
                     encoding="utf-8")
    assert [c["id"] for c in rpc.load_cases(None, other)] == ["EC-01"]


def test_missing_cases_file_is_an_error_line(capsys):
    assert rpc.main(["--cases", "does_not_exist.json"]) == 2
    assert "ERROR" in capsys.readouterr().out


def test_cases_without_ports_are_recorded_without_a_fidelity_claim(tmp_path):
    case = {"id": "EC-01", "name": "vague", "request": "make something"}
    failed = {"status": "FAIL", "stage": "spec", "message": "request is not a hardware module"}
    _, _, text, _ = go(tmp_path, [case], {"make something": failed})
    assert "| EC-01 vague | FAIL | spec | - | - | 0 | n/a |" in text
    assert "exactly as requested" not in text
    assert "* EC-01 FAIL at spec: request is not a hardware module" in text


def test_prompt_key_and_missing_name_are_supported(tmp_path):
    case = {"id": "EC-02", "prompt": "write a poem", "note": "Expected fail"}
    failed = {"status": "FAIL", "stage": "spec", "message": "not hardware"}
    _, pipeline, text, _ = go(tmp_path, [case], {"write a poem": failed})
    assert pipeline.requests == ["write a poem"]
    assert "| EC-02 | FAIL | spec |" in text


def test_out_option_chooses_the_results_file(tmp_path):
    other = tmp_path / "edge.json"
    other.write_text(json.dumps([{"id": "EC-01", "name": "vague", "request": "make something"}]),
                     encoding="utf-8")
    out = tmp_path / "docs" / "edge_results.md"
    pipeline = FakePipeline({"make something": {"status": "ERROR", "stage": "spec", "message": "no module"}})
    code = rpc.main(["--pipeline", "--cases", str(other), "--out", str(out)],
                    client_factory=FakeClient, pipeline=pipeline)
    assert code == 0 and "EC-01" in out.read_text(encoding="utf-8")


def test_edge_case_file_is_valid_and_documents_the_expected_behaviour():
    edge = Path(__file__).with_name("edge_cases.json")
    if not edge.exists():
        pytest.skip("tests/edge_cases.json not merged yet (SCRUM-65)")
    cases = rpc.load_cases(None, edge)
    assert len(cases) >= 6 and len({c["id"] for c in cases}) == len(cases)
    for case in cases:
        assert {"id", "note"} <= set(case)
        assert "request" in case or "prompt" in case
        assert bool(case["note"].strip())