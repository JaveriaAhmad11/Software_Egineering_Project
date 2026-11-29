# VeriLoop Architecture

VeriLoop turns a plain-English hardware request into a verified Verilog module. An LLM (Gemini) writes the specification, the design, the testbench and the repairs, but **it never decides whether the result is correct: the Icarus Verilog simulator does.** Everything an LLM returns is treated as a hypothesis, validated before it is used, and checked by a real compile and simulation before the run is a PASS.

The single entry point is `run_pipeline(request, progress=None, ...)` in `agents/pipeline.py`. The CLI (`python main.py "<request>" --pipeline`) and the planned Sprint 4 UI both call it and read the result dictionary it returns.

## 1. Data flow

```mermaid
flowchart TD
    REQ["Plain-English request"] --> SI["1 spec_intake: extract_spec"]
    SI -->|"reply rejected"| F1["FAIL"]
    SI --> VAL["2 validate: validate_spec"]
    VAL -->|"spec rejected"| F2["FAIL"]
    VAL --> RTL["3 rtl_gen: generate_rtl from render_spec"]
    RTL -->|"unusable reply"| F3["FAIL"]
    RTL --> PORT["4 port_check: check_ports vs spec"]
    PORT -->|"ports differ from spec"| F4["FAIL"]
    PORT --> TB["5 testbench: generate_testbench"]
    TB -->|"unusable reply"| F5["FAIL"]
    TB --> USE["6 usefulness: do-nothing stub check"]
    USE -->|"testbench passes the stub"| F6["FAIL: untrusted testbench"]
    USE --> VER["7 verify: run_verification + classify_failure"]
    VER -->|"compile_error or assertion_failure, at most 3 repairs"| REP["repair_verilog"]
    REP --> VER
    VER -->|"not repaired"| F7["FAIL: manual review"]
    VER -->|"ok"| LINT["8 lint: check_rtl (advisory)"]
    LINT --> REPORT["9 report: generate_report"]
    REPORT --> PASS["PASS + report file"]
    GC[("One shared Gemini client per run")] -.-> SI
    GC -.-> RTL
    GC -.-> TB
    GC -.-> REP
    GC -.-> REPORT
```

A missing API key or a failed Gemini call at any model stage ends the run with status **ERROR** instead of FAIL.

## 2. Stages

| # | Stage | What it does | Ends the run with |
|---|---|---|---|
| 1 | spec_intake | `extract_spec` asks the model for a structured spec (JSON) | FAIL if the reply is rejected; ERROR on API problems |
| 2 | validate | `validate_spec` checks identifiers, duplicate ports, directions, widths 1-64, non-empty behaviour | FAIL (spec rejected) |
| 3 | rtl_gen | `generate_rtl` writes the Verilog from `render_spec(spec)` | FAIL if the reply is unusable; ERROR on API problems |
| 4 | port_check | `check_ports` compares the design's ports with the spec (name, direction, width) | FAIL (the spec's port list is the contract; no regeneration) |
| 5 | testbench | `generate_testbench` writes `<module>_tb.v` | FAIL if the reply is unusable; ERROR on API problems |
| 6 | usefulness | the testbench is run against a stub with the spec's ports and every output tied to 0 | FAIL if the testbench still passes the stub |
| 7 | verify | `run_repair_loop`: verify, classify, repair, verify again, at most 3 repairs | FAIL (manual review needed) if not repaired; ERROR on API problems |
| 8 | lint | `check_rtl` on the final design | never changes the verdict |
| 9 | report | `generate_report` writes `<module>_report.md` | never changes the verdict |

Exit codes of the CLI: 0 = PASS, 1 = FAIL, 2 = ERROR or bad usage.

### Run result

`run_pipeline` returns one dictionary: `status` ("PASS", "FAIL" or "ERROR"), `stage`, `message` and `report` (path or None), plus the run data: `request`, `spec`, `spec_text`, `design`, `testbench`, `final_file`, `repairs`, `history`, `lint`, `testbench_check`, `notes`, `model`, `gemini_calls`, `prompt_versions` and `stages` (each stage with the prompt version it used and its elapsed seconds). Stages are injectable parameters, so the whole pipeline can be unit-tested with fakes and no API key or Icarus.

## 3. Interfaces

| Module | Function | Returns |
|---|---|---|
| `agents/spec_intake/agent.py` | `extract_spec(request, client=None)` | spec dict, or raises `SpecError` |
| `agents/spec_intake/schema.py` | `validate_spec(spec)`, `render_spec(spec)`, `check_ports(code, spec)` | validated spec; text; list of mismatch messages |
| `agents/rtl_gen/agent.py` | `generate_rtl(request, client=None, out_dir)` | path of the saved `.v` file |
| `agents/testbench/agent.py` | `generate_testbench(code, spec, client=None, out_dir)` | path of `<module>_tb.v` (the model sees the RTL and the spec; prompt v1.0) |
| `agents/testbench/agent.py` | `generate_testbench_from_spec(spec, client=None, out_dir)` | path of `<module>_tb.v`, written from the spec alone, without the RTL (prompt v1.1) |
| `agents/testbench/agent.py` | `check_testbench(testbench, reference, mutant, timeout)` | `{"trusted", "reference", "mutant", "reason"}` |
| `agents/testbench/agent.py` | `check_vacuity(testbench, spec, timeout=10)` | `{"trusted", "reason"}`: trusted only if the testbench compiles against a do-nothing stub built from the spec's ports and fails as `assertion_failure` |
| `agents/verifier/harness.py` | `run_verification(design, testbench=None, timeout)` | `{"compiled", "simulated", "timed_out", "errors", "log"}` |
| `agents/verifier/harness.py` | `classify_failure(result, testbench=None)` | `{"kind", "errors", "log"}` |
| `agents/verifier/lint.py` | `check_rtl(code, expected_ports=None)` | list of findings `{"code", "line", "message"}` |
| `agents/repair/agent.py` | `repair_verilog(code, failure, spec, client=None, testbench="")` | corrected code, or raises `RepairError` |
| `agents/repair/loop.py` | `run_repair_loop(design, testbench, spec, max_repairs=3, repair=None, verify=None, outdir=None)` | `{"success", "iterations", "final_file", "history", "manual_review"}` |
| `agents/report/agent.py` | `generate_report(result, client=None, out_dir)` | path of `<module>_report.md` |
| `agents/pipeline.py` | `run_pipeline(request, progress=None, ...)` | run result (section 2) |
| `agents/gemini_client.py` | `GeminiClient.generate(prompt)`, `client.stats` | reply text; one stats entry per attempt (model, latency, tokens, ok or error) |

Rules for everyone: every function that calls the model accepts an optional `client`, one client is shared across a pipeline run, and library functions return dictionaries and never print.

### Testbench generation and trust checks

There are two ways to get a testbench:

1. `generate_testbench(code, spec)`: the model sees the RTL and the specification (prompt v1.0). The pipeline uses this today.
2. `generate_testbench_from_spec(spec)`: the model sees only the spec dictionary (module name, summary, ports, behaviour, test scenarios) and uses prompt v1.1. Because the testbench is written without the RTL, it cannot copy the RTL's mistakes. The pipeline does not call it yet.

Both pass `validate_testbench` before anything is written to disk: exactly one module, a name different from the design, a timescale directive, an instance of the design, `$finish`, and both a PASS and a FAIL message. Nothing is saved if validation fails.

A testbench can itself be wrong or useless, so two checks decide whether to trust it:

- `check_testbench(testbench, reference, mutant)` trusts a testbench only if it passes a known-good design and fails a known-bad mutant. A compile error, a hang or silence is reported as a testbench problem, never as an RTL bug.
- `check_vacuity(testbench, spec)` builds a do-nothing stub from the spec's ports (every output tied to 0). The testbench must compile against it and fail as `assertion_failure`. A testbench that passes the stub is rejected as vacuous, and one that does not compile against the stub is rejected as not matching the spec. The stub is written next to the testbench as `<module>_stub.v` and is left there.

All of these are covered by unit tests that use a mocked client, so no API key is needed.

## 4. Prompt registry

Every prompt change creates a new version folder with a changelog entry, and every run records the versions it used (`prompt_versions` in the run result).

| Agent | Version | Path |
|---|---|---|
| spec_intake | v1.0 | `prompts/spec_intake/v1.0/` |
| rtl_gen | v1.0 | `prompts/rtl_gen/v1.0/` |
| testbench (RTL and spec) | v1.0 | `prompts/testbench/v1.0/` |
| testbench (spec only) | v1.1 | `prompts/testbench/v1.1/` |
| repair | v1.0 | `prompts/repair/v1.0/` |
| report | v1.0 | `prompts/report/v1.0/` |

Each folder holds `system_prompt.md` and `CHANGELOG.md`. Older versions are kept unchanged.

## 5. Failure kinds

`classify_failure` returns exactly one kind per verification result. Only real RTL problems go to the repair agent.

| Kind | Meaning | Sent to repair |
|---|---|---|
| ok | compiled, simulated, printed PASS and never printed FAIL | no (success) |
| compile_error | the design does not compile | yes |
| assertion_failure | the testbench ran to the end and printed FAIL (even on a clean exit) | yes |
| testbench_error | the testbench does not compile, vvp crashed, or it ran silently and proved nothing | no |
| timeout | compile or simulation hit the timeout | no |
| tool_missing | iverilog or vvp is not installed | no |

## 6. Lint rules

Lint (`agents/verifier/lint.py`) is the only place the rules live. The rules are text heuristics, not a Verilog parser. They report what the simulator does not, and findings are advisory: they appear in the report and the CLI output but never change PASS or FAIL.

| Code | Finding |
|---|---|
| H0 | missing `module` / `endmodule` (checking stops) |
| H1 | a requested port is missing from the module header |
| H2 | `#delay` used (not synthesizable) |
| H3 | blocking `=` inside a clocked always block |
| H5 | markdown fences left in the code |
| L1 | possible latch: `if` without `else`, or `case` without `default`, in a combinational always block |

Known limits of the rules: H3 also flags a legitimate blocking assignment to a temporary variable in a clocked block; L1 is skipped when the block assigns a default before its first `if` or `case`, and a `case` that lists every value without a default is reported although it is complete; width mismatches and multiple drivers are not checked; comments are ignored but text inside string literals is not.

## 7. Guardrails

- **The simulator is the only judge.** A FAIL print is never success, and a model's claim is never accepted without a real compile and simulation.
- **Every model reply is validated before use:** the spec schema, `validate_verilog` and `validate_testbench` reject unusable replies, and nothing is written to disk on rejection.
- **The spec's port list is a contract.** A design that breaks it stops the run with FAIL.
- **A testbench must be able to fail.** One that passes a do-nothing stub is rejected as untrusted.
- **Testbench problems are never "repaired" as RTL bugs:** `testbench_error` and `timeout` are not sent to the repair agent.
- **Port-invariance guard:** the repair agent raises `RepairError` if a repair changes the module name or the port list, and the original file is never overwritten (each attempt is saved under `outputs/repair/<name>_attempts/`).
- **Bounded cost:** at most 3 repairs per run, a timeout and retry limit on every Gemini call (defaults in `.env.example`).
- **The harness is isolated:** compile and simulation run in a temporary directory with timeouts and never through a shell.
- **The report states facts from run data only.** The one model-written paragraph, the design rationale, is labelled unverified, and the report is still written if the model fails.
- **No secrets in the repository:** the API key lives in a local `.env`, which is git-ignored.

## 8. Known limitations

- The pipeline's testbench is model-written and is not validated against a reference design. The usefulness check only catches a testbench that passes an all-zero stub, and it cannot tell a vacuous testbench from a real one for a design whose correct outputs are all 0. Designs with `inout` ports are skipped by that check.
- The testbench usefulness check exists twice: the pipeline has its own stub check, and `check_vacuity` does the same job. They differ in one case: the pipeline skips a testbench that does not compile against the stub, while `check_vacuity` rejects it. The pipeline should reuse `check_vacuity`. `generate_testbench_from_spec` is also not called by the pipeline yet, which still uses `generate_testbench`.
- `check_vacuity` leaves a `<module>_stub.v` file next to the testbench it checks.
- Lint rules are heuristics and can give false alarms (see section 6).
- Only single-module designs are supported (`validate_verilog` requires exactly one module).
- A port mismatch stops the run; there is no automatic regeneration.
- There are two functions named `port_signature` (`agents/verifier/port_signature.py` and `agents/repair/agent.py`). They should be merged into one shared helper.
- Results depend on the Gemini model and its availability: output is not deterministic, and a server error ends a run with ERROR. The default model, timeout and retries are documented in `.env.example`.
- The report agent does not prepare a commit; automatic commit preparation is not implemented.
- The spec-intake prompt constant is `spec_intake/v1.0` while the other agents use `v1.0`; the registry above uses the folder names.
