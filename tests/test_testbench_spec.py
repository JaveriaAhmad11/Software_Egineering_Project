"""Tests for the spec-driven testbench and the usefulness (vacuity) check (SCRUM-52 / S3-07).

The LLM is mocked: no API key is needed. The check_vacuity tests need Icarus Verilog and skip without it.
"""
from pathlib import Path

import pytest

from agents.spec_intake.schema import SpecError
from agents.testbench import agent as tb
from agents.verifier.harness import _find_tool

FIX = Path(__file__).parent / "fixtures"
PROMPTS = Path(tb.PROMPT_PATH).parents[1]

SPEC = {
    "module_name": "counter8",
    "summary": "8-bit up counter with active-low synchronous reset",
    "ports": [
        {"name": "clk", "direction": "input", "width": 1},
        {"name": "rst_n", "direction": "input", "width": 1},
        {"name": "count", "direction": "output", "width": 8},
    ],
    "behaviour": ["count resets to 0 when rst_n is low", "count increments by 1 on every rising clk edge"],
    "test_scenarios": ["reset", "count up for 20 cycles"],
}

GOOD_TB = (FIX / "counter_ref_tb.v").read_text()


class FakeClient:
    def __init__(self, reply):
        self.reply, self.prompts = reply, []

    def generate(self, prompt):
        self.prompts.append(prompt)
        return self.reply


def fenced(code):
    return f"```verilog\n{code}\n```"


needs_iverilog = pytest.mark.skipif(
    _find_tool("iverilog") is None or _find_tool("vvp") is None, reason="iverilog/vvp not installed"
)


# ---- AC1: <module>_tb.v from the spec alone, with prompt v1.1; v1.0 and generate_testbench unchanged
def test_writes_module_tb_from_the_spec_without_rtl(tmp_path):
    client = FakeClient(fenced(GOOD_TB))
    path = tb.generate_testbench_from_spec(SPEC, client=client, out_dir=tmp_path)
    assert path == tmp_path / "counter8_tb.v" and "counter8 dut" in path.read_text()
    prompt = client.prompts[0]
    assert "Module: counter8" in prompt and "count: output width 8" in prompt
    assert "count resets to 0" in prompt and "count up for 20 cycles" in prompt
    assert "Testbench Generation System Prompt - v1.1" in prompt
    assert "endmodule" not in prompt  # no RTL was given to the model


def test_prompt_v11_folder_is_complete_and_v10_is_unchanged():
    v11, v10 = PROMPTS / "v1.1", PROMPTS / "v1.0"
    assert (v11 / "system_prompt.md").is_file() and (v11 / "CHANGELOG.md").is_file()
    assert "v1.1" in (v11 / "CHANGELOG.md").read_text()
    assert tb.SPEC_PROMPT_VERSION == "v1.1" and tb.PROMPT_VERSION == "v1.0"
    assert "v1.0" in (v10 / "system_prompt.md").read_text() and "v1.1" not in (v10 / "system_prompt.md").read_text()
    assert callable(tb.generate_testbench) and callable(tb.check_testbench)


def test_invalid_spec_is_rejected_before_any_model_call(tmp_path):
    bad = dict(SPEC, ports=SPEC["ports"] + [SPEC["ports"][0]])  # duplicate port
    client = FakeClient(fenced(GOOD_TB))
    with pytest.raises(SpecError):
        tb.generate_testbench_from_spec(bad, client=client, out_dir=tmp_path)
    assert client.prompts == [] and list(tmp_path.iterdir()) == []


# ---- AC2: the reply passes the existing validate_testbench rules before anything is written
@pytest.mark.parametrize(
    "reply",
    [
        "I cannot write that.",
        fenced(GOOD_TB + "\nmodule extra; endmodule"),
        fenced(GOOD_TB.replace("$finish", "")),
        fenced(GOOD_TB.replace("counter8 dut", "other_unit dut")),
        fenced(GOOD_TB.replace('$display("PASS")', '$display("ok")')),
    ],
)
def test_bad_replies_are_rejected_and_nothing_is_written(tmp_path, reply):
    with pytest.raises(tb.InvalidTestbenchError):
        tb.generate_testbench_from_spec(SPEC, client=FakeClient(reply), out_dir=tmp_path)
    assert list(tmp_path.iterdir()) == []


# ---- AC5: no API key is needed
def test_runs_without_an_api_key(monkeypatch, tmp_path):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert tb.generate_testbench_from_spec(SPEC, client=FakeClient(fenced(GOOD_TB)), out_dir=tmp_path).exists()


# ---- the stub used by the usefulness check
def test_stub_has_the_spec_ports_and_no_behaviour():
    stub = tb.build_stub(SPEC)
    assert "module counter8(" in stub and "input clk" in stub and "input rst_n" in stub
    assert "output [7:0] count" in stub and "assign count = 8'd0;" in stub
    assert "always" not in stub and "<=" not in stub


def test_stub_drives_inout_ports_to_high_z():
    spec = dict(SPEC, ports=SPEC["ports"] + [{"name": "bus", "direction": "inout", "width": 4}])
    assert "inout [3:0] bus" in tb.build_stub(spec) and "assign bus = 4'bz;" in tb.build_stub(spec)


# ---- AC3 / AC4: usefulness (vacuity) check, real iverilog runs
@needs_iverilog
def test_useful_testbench_fails_the_stub_and_is_trusted():
    out = tb.check_vacuity(FIX / "counter_ref_tb.v", SPEC)
    assert out["trusted"] is True and "fails a do-nothing stub" in out["reason"]
    assert set(out) == {"trusted", "reason"}


@needs_iverilog
def test_testbench_that_prints_pass_against_the_stub_is_vacuous(tmp_path):
    vacuous = tmp_path / "counter8_tb.v"
    vacuous.write_text(
        "`timescale 1ns/1ps\nmodule counter8_tb;\n  reg clk = 0, rst_n = 0;\n  wire [7:0] count;\n"
        "  counter8 dut (.clk(clk), .rst_n(rst_n), .count(count));\n"
        "  initial begin #50; $display(\"PASS\"); $finish; end\nendmodule\n"
    )
    out = tb.check_vacuity(vacuous, SPEC)
    assert out["trusted"] is False and "vacuous" in out["reason"]


@needs_iverilog
def test_testbench_with_wrong_ports_does_not_match_the_spec(tmp_path):
    wrong = tmp_path / "counter8_tb.v"
    wrong.write_text(
        "`timescale 1ns/1ps\nmodule counter8_tb;\n  reg clock = 0; wire [7:0] count;\n"
        "  counter8 dut (.clock(clock), .count(count));\n"
        "  initial begin #10; $display(\"FAIL: x\"); $finish; end\nendmodule\n"
    )
    out = tb.check_vacuity(wrong, SPEC)
    assert out["trusted"] is False and "does not match the spec" in out["reason"]


@needs_iverilog
def test_testbench_that_does_not_compile_is_rejected():
    out = tb.check_vacuity(FIX / "counter_tb_broken.v", SPEC)
    assert out["trusted"] is False and "does not compile" in out["reason"]


@needs_iverilog
def test_hanging_testbench_is_rejected():
    out = tb.check_vacuity(FIX / "hang_tb.v", SPEC, timeout=2)
    assert out["trusted"] is False and "hangs" in out["reason"]


@needs_iverilog
def test_silent_testbench_is_rejected(tmp_path):
    silent = tmp_path / "counter8_tb.v"
    silent.write_text("module counter8_tb; initial $finish; endmodule\n")
    out = tb.check_vacuity(silent, SPEC)
    assert out["trusted"] is False and "neither PASS nor FAIL" in out["reason"]


def test_missing_simulator_is_reported_not_trusted(monkeypatch):
    monkeypatch.setattr("agents.verifier.harness._find_tool", lambda name: None)
    out = tb.check_vacuity(FIX / "counter_ref_tb.v", SPEC)
    assert out["trusted"] is False and "not found" in out["reason"]
