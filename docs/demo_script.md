# VeriLoop Demo Script and Viva Preparation (S4-07)

Owner: Areesha (Product Owner). Length: about 8 minutes. Rule for the whole demo: the simulator decides, never the model.

## 1. Before the demo (do the day before)

- One laptop with the environment already tested, and a backup laptop with the same setup.
- Virtual environment active. `python -m pytest -q` is green (297 passed, 0 skipped on 6 Dec 2026). `iverilog -V` and `vvp -V` print a version.
- Own API key in a local `.env`, checked the day before with one live run. Keys are never shown on screen.
- `streamlit run app.py` starts. In the sidebar, Source can be switched to "Replay a recorded run" and the recorded run in section 3 opens.
- Printed copies as fallback: the data-flow diagram from `docs/architecture.md`, the golden-set and edge-case result tables, the burndown and velocity table, and the screenshot `docs/sprint4/screenshots/cli_repair_run.png`.
- Start the live run while the previous step is still being explained.

## 2. Timed flow (about 8 minutes)

| Step | Time | Who | What | Fallback |
|---|---|---|---|---|
| 1 | 0:00-0:30 | Areesha | Problem and architecture in one diagram: an LLM writes, the simulator judges | Printed diagram |
| 2 | 0:30-3:00 | Laraib | Live run in the UI with a golden-set example; walk through the seven tabs | Replay the recorded clean pass |
| 3 | 3:00-4:30 | Javeria | A run that used a repair: CLI repair run on the fault fixture `counter_bad.v` (compile_error, 1 repair, final PASS), then the second table of `docs/sprint2/repair_results.md` | Screenshot `docs/sprint4/screenshots/cli_repair_run.png`, or the second table in `docs/sprint2/repair_results.md` |
| 4 | 4:30-5:30 | Javeria | One edge case on screen (for example the prompt-injection case) and what the system did | Show `docs/sprint4/edge_case_results.md` |
| 5 | 5:30-7:00 | Shamin | Evidence: golden-set results, test count and CI, burndown and velocity table | Screenshots in the report |
| 6 | 7:00-8:00 | All | Questions | - |

If a live run is not finished or the network fails at any step, switch the sidebar Source to Replay at once and say so. Do not wait.

Step 3 command (needs the key in `.env` and Icarus Verilog on PATH):

```
python main.py --verify tests\fixtures\counter_bad.v --tb tests\fixtures\counter_tb.v --repair
```

Only the second table in `docs/sprint2/repair_results.md` is a real result. The first table came from a placeholder runner and must not be quoted.

## 3. Recorded runs (`examples/demo_runs/`)

| Run | File | What it shows | Status |
|---|---|---|---|
| Clean pass | `counter_8bit_enable_20261205_130853.json` | PASS at stage done, no repair, no lint finding (recorded 5 Dec 2026, model gemini-3.5-flash-lite) | Committed. The duplicate `counter_8bit_enable_20261205_130925.json` was removed |
| Run with a repair | CLI run, no JSON file | `python main.py --verify tests\fixtures\counter_bad.v --tb tests\fixtures\counter_tb.v --repair`: compile_error (syntax error, line 2), 1 repair, final PASS (6 Dec 2026, gemini-3.5-flash-lite, 5.4 s). Screenshot: `docs/sprint4/screenshots/cli_repair_run.png` | Recorded. None of the live UI requests (8-bit counter with enable, 1011 detector FSM and others) needed a repair, so the repair is shown from the CLI |
| Run with a lint finding | none | No live UI request produced a lint finding. Lint behaviour is shown by `tests/test_lint.py` (42 tests) | Not available, stated plainly in the report |

Rule: a recorded run is never edited by hand. If no request needs a repair or produces a finding, the report says so and shows the repair benchmark and the lint tests instead.

## 4. Dry runs (record the real times)

| Step | Planned | Dry run 1 | Dry run 2 |
|---|---|---|---|
| 1 | 0:30 | | |
| 2 | 2:30 | | |
| 3 | 1:30 | | |
| 4 | 1:00 | | |
| 5 | 1:30 | | |
| 6 | 1:00 | | |
| Total | 8:00 | | |

Dry run 2 includes a forced network failure: switch off the network while step 2 is running, check that the UI shows a warning and no traceback, then switch Source to Replay and carry on.

## 5. Viva questions (each member explains their own work line by line)

### Laraib
1. Name the lint rules and one thing the heuristics miss. - `agents/verifier/lint.py`, `docs/architecture.md` section 6: H0 missing module or endmodule, H1 missing port, H2 `#delay`, H3 blocking assignment in a clocked block, H5 markdown fences, L1 possible latch. They do not check widths or multiple drivers, and L1 can give false alarms.
2. Why are lint findings advisory? - They are text heuristics, not a parser, so they never change PASS or FAIL; the simulator is the only judge.
3. What does PASS mean in the golden-set runner, and what is spec fidelity? - `tests/run_prompt_cases.py`: PASS is the pipeline status PASS; fidelity compares the port names in the extracted specification with the ports the request asked for.
4. Why does the UI contain no pipeline logic? - `app.py` calls `run_pipeline` and renders the result, so it can be tested with a fake pipeline and works in Replay without network or key.

### Javeria
1. Why is the specification the contract, and what happens on a mismatch? - `check_ports` compares the generated ports with the spec; a mismatch stops the run with FAIL at the port check, with no regeneration (decision D2).
2. What does `validate_spec` reject? - Invalid identifiers, duplicate ports, unknown directions, widths outside 1-64 and an empty behaviour list (`agents/spec_intake/schema.py`).
3. What does the CI workflow do, and why does it need no secret? - `.github/workflows/ci.yaml` installs Icarus Verilog and the packages and runs the tests; the LLM is mocked in every test.
4. What did the edge cases show, and why was a rerun needed? - `docs/sprint4/edge_case_results.md`: four cases were recorded as tool_missing, which means the simulator was not installed for that run, so those cases did not test the system.

### Shamin
1. Name the pipeline stages in order and say where ERROR differs from FAIL. - Spec intake, validate, RTL, port check, testbench, usefulness, verify and repair, lint, report; ERROR is a missing key or a failed Gemini call, FAIL is an expected failure (`agents/pipeline.py`).
2. Why one shared client for the whole run? - `client.stats` then covers every call: attempts, failures, latency and tokens.
3. Why at most 3 repairs, and which failures are repaired? - It bounds cost and time; only compile_error and assertion_failure are repaired (`agents/repair/loop.py`).
4. Why does success need a clean compile and a PASS? - A FAIL print or silence is never success; the simulator output is the ground truth.

### Areesha
1. How does the usefulness check work and what can it not detect? - A stub with the spec's ports and every output tied to 0 is simulated with the testbench; the testbench must compile and must fail (`check_vacuity`). It cannot tell a vacuous testbench from a real one when the correct outputs are all 0.
2. Name the six failure kinds and the order they are checked. - `classify_failure`: tool_missing, timeout, compile error (testbench file means testbench_error, design means compile_error), not simulated means testbench_error, FAIL printed means assertion_failure, PASS printed means ok, otherwise testbench_error.
3. Why is a silent testbench a testbench_error? - It ran but printed neither PASS nor FAIL, so it proves nothing, and it is never sent to the repair agent.
4. Why Replay mode and these recorded runs? - Network or quota can fail during a demo; the recorded clean pass covers the UI, and the repair is covered by the CLI run and the benchmark table.
