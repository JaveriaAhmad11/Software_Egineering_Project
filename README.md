# VeriLoop - VLSI Design Assistant

VeriLoop turns a plain-English hardware request into a verified Verilog module. An LLM (Gemini) writes the specification, the design, the testbench and the repairs, but the Icarus Verilog simulator decides whether the result is correct, never the model.

## Problem

Unlike most agentic AI applications, RTL design has a deterministic, non-LLM ground truth: a Verilog module either compiles and passes simulation, or it doesn't. This project uses that property to build a verification-first agent pipeline, where an LLM's generated output is always treated as a hypothesis to be tested, never as a final answer.

## Architecture

Six agents, driven in order by one function, `run_pipeline()` in `agents/pipeline.py`:

1. **Spec intake** - turns the request into a structured, validated specification (module name, ports, behaviour, test scenarios).
2. **RTL generation** - writes the Verilog module from the specification with Gemini.
3. **Testbench** - writes a self-checking testbench; a testbench that passes a do-nothing stub design is rejected. The testbench agent can also write a testbench from the specification alone (`generate_testbench_from_spec`, prompt v1.1); the pipeline does not call that function yet.
4. **Verifier** - compiles and simulates with Icarus Verilog (no LLM) and classifies any failure.
5. **Repair** - fixes compile errors and assertion failures, at most 3 times, without changing the module name or ports.
6. **Report** - writes a Markdown design report; lint findings are included but advisory.

```
request -> spec -> validate -> RTL -> port check -> testbench -> usefulness check
        -> verify <-> repair (max 3) -> lint -> report
```

The data-flow diagram, interfaces, prompt registry, failure kinds, lint rules, guardrails and known limitations are in [docs/architecture.md](docs/architecture.md).

## Tech stack

- Python 3.12 or 3.13 (use a `.venv`; Python 3.15 is too new for the Gemini SDK's dependencies at the time of writing)
- Google GenAI SDK (Gemini API). Default model `gemini-3.5-flash-lite`, 45 s timeout, 3 attempts per call (set in `.env`, see `.env.example`)
- Icarus Verilog (`iverilog`, `vvp`) for compile and simulation
- pytest

## Project structure

```
agents/
  pipeline.py            run_pipeline: the single entry point
  gemini_client.py       shared Gemini client (config, retries, timeout, stats)
  spec_intake/           extract_spec, validate_spec, render_spec, check_ports
  rtl_gen/               generate_rtl
  testbench/             generate_testbench, generate_testbench_from_spec, check_testbench, check_vacuity
  verifier/              harness (run_verification, classify_failure), lint, port_signature
  repair/                repair_verilog, run_repair_loop
  report/                generate_report
prompts/<agent>/v1.0/    versioned system prompts, each with a CHANGELOG.md (testbench also has v1.1)
tests/                   unit tests (the LLM is mocked) and fixtures
docs/                    architecture, requirements, traceability, sprint records
examples/                a sample generated design and report
main.py                  command-line interface
.env                     local only, holds GEMINI_API_KEY, never committed
```

## Setup

1. Create and activate a virtual environment, then install the packages:
   ```
   python -m venv .venv
   .venv\Scripts\Activate.ps1          # Windows PowerShell; on Linux/macOS: source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Copy `.env.example` to `.env` and put your own key in it (get one at https://aistudio.google.com/apikey). Never commit `.env` or paste the key anywhere.
3. Install Icarus Verilog (below).

### Install Icarus Verilog (`iverilog`, `vvp`)

The verifier needs Icarus Verilog 12 or newer.

**Windows**
1. `winget install Icarus.Verilog` (if the download is blocked on your network, use a mobile hotspot for the install).
2. If `iverilog` is not recognised, add it to PATH: `[Environment]::SetEnvironmentVariable("Path", $env:Path + ";C:\iverilog\bin", "User")`
3. Restart your terminal and VS Code.

**Ubuntu / WSL:** `sudo apt install iverilog`

Check the install with `iverilog -V` and `vvp -V`. The harness also looks in `C:\iverilog\bin` and the usual Program Files folders if PATH is not set.

## Usage

```
python main.py "8-bit counter with enable" --pipeline   full pipeline: spec, RTL, testbench, verify, repair, lint, report
python main.py "8-bit counter"                          generate with Gemini, then compile
python main.py "8-bit counter" --tb tb.v                ...and also simulate with your testbench
python main.py "8-bit counter" --repair                 ...generate a testbench, repair on failure
python main.py "8-bit counter" --repair --tb tb.v       ...repair against your own testbench
python main.py --verify design.v --tb tb.v              verify an existing file (no API call)
python main.py --verify design.v --tb tb.v --repair     verify an existing file, repair on failure
```

On Windows, use `py` instead of `python` if `python` opens the Microsoft Store.

- **`--pipeline`** prints one `[stage] message` line per stage, then `Result: PASS|FAIL|ERROR at stage <stage>`, a message if there is one, and the report path. It cannot be combined with `--verify`.
- **Exit codes:** 0 = PASS, 1 = FAIL, 2 = error (for example a missing `GEMINI_API_KEY`, or an API failure). Errors print one clear line, never a stack trace.
- **Testbench convention:** a testbench prints `PASS` on success and the word `FAIL` on a mismatch. A design passes only after a clean compile and a `PASS`.
- **Repair:** each attempt is saved in `outputs/repair/<name>_attempts/` and the original file is never overwritten. Failures that look like testbench problems are not sent to repair.
- **Outputs:** generated designs, testbenches and reports are written to `outputs/` (git-ignored). `examples/` holds a sample design and report.
- **Limitation:** with `--repair` and no `--tb`, the testbench is written by Gemini and is not validated against a reference design.

## Tests

```
python -m pytest -q
```

All tests run without an API key: the LLM is mocked. The simulator tests skip themselves if Icarus Verilog is not installed.

## Status

**Sprint 3 (23-29 Nov 2026):** the pipeline runs end to end from a plain-English request to a verified design and a Markdown report (`--pipeline`), with spec validation, a port contract, a testbench usefulness check, bounded repair, advisory lint and a report agent. Sprint 1 built the generate-and-compile slice, Sprint 2 added the testbench, failure classification and repair loop. Sprint 4 candidates: a web UI over `run_pipeline`, lint findings as a repairable failure kind, and demo hardening.

## Documentation

- [docs/architecture.md](docs/architecture.md) - data flow, interfaces, prompt registry, failure kinds, lint rules, guardrails, limitations
- [docs/requirements.md](docs/requirements.md) and [docs/traceability.md](docs/traceability.md) - requirements and their stories, PRs, prompt versions and tests
- [docs/team_agreements.md](docs/team_agreements.md) - Definition of Ready and Done
- `docs/sprint1/`, `docs/sprint2/`, `docs/sprint3/` - plans, logs, retrospectives and evidence (kept as a historical record)

### Run the Web UI
```bash
streamlit run app.py