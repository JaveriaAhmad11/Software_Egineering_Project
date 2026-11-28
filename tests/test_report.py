"""Tests for agents/report/agent.py (SCRUM-50). A fake client stands in for Gemini: no API key needed."""
from agents.gemini_client import GeminiCallFailed
from agents.report.agent import PROMPT_PATH, PROMPT_VERSION, generate_report

DESIGN = "module counter(input clk, input rst, output reg [7:0] q);\nendmodule\n"
REPLY = "The counter increments q on every clock edge and clears it on reset."


class FakeClient:
    model = "fake-model"

    def __init__(self, reply=REPLY, error=None):
        self.reply, self.error, self.stats, self.prompts = reply, error, [], []

    def generate(self, prompt):
        self.prompts.append(prompt)
        if self.error:
            self.stats.append({"ok": False, "attempt": 1, "model": "fake-model", "latency_s": 0.1,
                               "input_tokens": None, "output_tokens": None, "total_tokens": None})
            raise self.error
        self.stats.append({"ok": True, "attempt": 1, "model": "fake-model", "latency_s": 1.5,
                           "input_tokens": 100, "output_tokens": 40, "total_tokens": 140})
        return self.reply


def make_result(tmp_path):
    design = tmp_path / "counter.v"
    design.write_text(DESIGN)
    return {
        "status": "PASS", "stage": "done", "message": "repaired with 1 repair(s)",
        "request": "8-bit counter", "repairs": 1,
        "spec": {"module_name": "counter", "summary": "8-bit counter with synchronous reset",
                 "ports": [{"name": "clk", "direction": "input", "width": 1},
                           {"name": "rst", "direction": "input", "width": 1},
                           {"name": "q", "direction": "output", "width": 8}],
                 "behaviour": ["q increments on every rising clock edge", "rst clears q"],
                 "test_scenarios": ["reset then count 3 cycles"]},
        "spec_text": "Module: counter\n",
        "design": str(design), "testbench": str(tmp_path / "counter_tb.v"), "final_file": str(design),
        "history": [{"kind": "assertion_failure", "attempt": 0, "errors": [], "log": "FAIL q mismatch\nmore"},
                    {"kind": "ok", "attempt": 1, "errors": [], "log": "PASS"}],
        "lint": [{"code": "L1", "line": 4, "message": "possible latch"}],
        "testbench_check": {"verdict": "useful", "message": "rejects a do-nothing design"},
        "notes": ["the testbench is model-generated and not validated against a reference design"],
        "model": "fake-model",
        "gemini_calls": [{"ok": True, "attempt": 1, "model": "fake-model", "latency_s": 2.5,
                          "input_tokens": 10, "output_tokens": 20, "total_tokens": 30}],
        "prompt_versions": {"spec_intake": "v1.0", "rtl_gen": "v1.0", "testbench": "v1.0", "repair": "v1.0"},
        "stages": [{"stage": "rtl_gen", "prompt_version": "v1.0", "elapsed_s": 2.6}],
    }


def report_text(tmp_path, client=None, result=None):
    path = generate_report(result or make_result(tmp_path), client=client or FakeClient(), out_dir=tmp_path)
    return path, path.read_text(encoding="utf-8")


# AC1: the report holds every required fact
def test_report_is_written_as_module_report_md(tmp_path):
    path, _ = report_text(tmp_path)
    assert path.name == "counter_report.md" and path.is_file()


def test_report_has_every_required_section(tmp_path):
    _, text = report_text(tmp_path)
    for heading in ("## Specification", "## Ports", "## Files", "## Verification attempts", "## Lint findings",
                    "## Testbench check", "## Model and prompt versions", "## Gemini calls",
                    "## Design rationale"):
        assert heading in text


def test_report_facts_come_from_the_run_data(tmp_path):
    _, text = report_text(tmp_path)
    assert "8-bit counter with synchronous reset" in text and "rst clears q" in text
    assert "| clk | input | 1 |" in text and "| q | output | 8 |" in text
    assert "counter.v" in text and "counter_tb.v" in text
    assert "| original | assertion_failure | FAIL q mismatch |" in text and "| repair 1 | ok |" in text
    assert "| L1 | 4 | possible latch |" in text
    assert "useful" in text and "not validated against a reference design" in text
    assert "fake-model" in text and "| rtl_gen | v1.0 |" in text


def test_report_lists_every_prompt_version_including_its_own(tmp_path):
    _, text = report_text(tmp_path)
    for agent in ("spec_intake", "rtl_gen", "testbench", "repair", "report"):
        assert f"| {agent} | v1.0 |" in text
    assert PROMPT_VERSION == "v1.0"


def test_gemini_calls_show_latency_and_tokens_including_the_reports_own_call(tmp_path):
    _, text = report_text(tmp_path)
    assert "| 1 | fake-model | yes | 1 | 2.5 | 10 | 20 | 30 |" in text
    assert "| 2 | fake-model | yes | 1 | 1.5 | 100 | 40 | 140 |" in text
    assert "2 call(s), 4.0 s of API latency, 170 total tokens" in text


def test_missing_token_data_is_shown_as_not_available(tmp_path):
    result = make_result(tmp_path)
    result["gemini_calls"] = [{"ok": True, "attempt": 1, "model": "m", "latency_s": 1.0}]
    _, text = report_text(tmp_path, result=result)
    assert "| 1 | m | yes | 1 | 1.0 | n/a | n/a | n/a |" in text


def test_no_lint_findings_and_no_attempts_are_stated_plainly(tmp_path):
    result = make_result(tmp_path)
    result["lint"], result["history"] = [], []
    _, text = report_text(tmp_path, result=result)
    assert "No lint findings." in text and "No verification attempts recorded." in text


# AC2: only the rationale is model-written, and it is labelled unverified
def test_rationale_is_labelled_unverified_and_holds_the_model_text(tmp_path):
    _, text = report_text(tmp_path)
    assert "unverified" in text.lower() and REPLY in text
    assert text.index(REPLY) > text.index("## Design rationale")


def test_a_lying_model_cannot_change_the_facts(tmp_path):
    lie = "All 99 tests passed and there were no repairs."
    _, text = report_text(tmp_path, client=FakeClient(reply=lie))
    assert text.index(lie) > text.index("## Design rationale")
    assert "| repair 1 | ok |" in text and "**Repairs applied:** 1" in text


def test_the_model_gets_the_specification_and_the_design(tmp_path):
    client = FakeClient()
    report_text(tmp_path, client=client)
    assert "SPECIFICATION:" in client.prompts[0] and "module counter" in client.prompts[0]


def test_model_reply_is_cleaned_to_one_plain_paragraph(tmp_path):
    reply = "# Heading\n```verilog\nmodule x;\n```\nGood design."
    _, text = report_text(tmp_path, client=FakeClient(reply=reply))
    assert "Good design." in text and "module x;" not in text and "Heading" not in text


def test_a_runaway_reply_is_cut_short(tmp_path):
    _, text = report_text(tmp_path, client=FakeClient(reply="x" * 3000))
    assert "x" * 1201 not in text


# AC3: a model failure never stops the report
def test_gemini_failure_still_writes_the_report(tmp_path):
    client = FakeClient(error=GeminiCallFailed("quota exceeded"))
    path, text = report_text(tmp_path, client=client)
    assert path.is_file() and "Rationale unavailable" in text and "GeminiCallFailed" in text
    assert "| 2 | fake-model | no |" in text  # the failed call is still listed


def test_unexpected_error_from_the_client_is_swallowed(tmp_path):
    _, text = report_text(tmp_path, client=FakeClient(error=RuntimeError("boom")))
    assert "Rationale unavailable" in text


def test_empty_reply_means_rationale_unavailable(tmp_path):
    _, text = report_text(tmp_path, client=FakeClient(reply="   "))
    assert "Rationale unavailable" in text


def test_missing_api_key_still_writes_the_report(tmp_path, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    path = generate_report(make_result(tmp_path), out_dir=tmp_path)  # no client: a real one is requested
    assert "Rationale unavailable" in path.read_text(encoding="utf-8")


def test_missing_design_file_means_rationale_unavailable_and_no_model_call(tmp_path):
    result = make_result(tmp_path)
    result["final_file"] = result["design"] = None
    client = FakeClient()
    _, text = report_text(tmp_path, client=client, result=result)
    assert "Rationale unavailable" in text and client.prompts == []


def test_empty_run_data_does_not_crash(tmp_path):
    client = FakeClient()
    path = generate_report({}, client=client, out_dir=tmp_path)
    text = path.read_text(encoding="utf-8")
    assert path.name == "design_report.md" and "No specification in the run data." in text
    assert "No Gemini calls recorded in the run data." in text


# robustness and privacy
def test_pipe_characters_cannot_break_a_table(tmp_path):
    result = make_result(tmp_path)
    result["lint"] = [{"code": "H3", "line": 1, "message": "a|b"}]
    _, text = report_text(tmp_path, result=result)
    assert "a\\|b" in text


def test_local_paths_stay_out_of_the_report(tmp_path):
    _, text = report_text(tmp_path)
    assert str(tmp_path) not in text


# AC4: the prompt files exist
def test_prompt_files_exist():
    assert PROMPT_PATH.is_file() and PROMPT_PATH.with_name("CHANGELOG.md").is_file()