# Sprint 2 - System Requirements & Constraints

## Functional Requirements
* **FR-01:** The verification harness must automatically classify simulation outputs into distinct categories (`ok`, `compile_error`, `testbench_error`, `assertion_failure`, `timeout`, `tool_missing`).
* **FR-02:** The repair loop must invoke the repair agent and re-verify code up to a maximum bound of 3 repair attempts.
* **FR-03:** The repair agent must enforce a port-invariance guard ensuring module names and port lists remain completely identical to the original design.

## Non-Functional Requirements
* **NFR-01:** Unit tests for components must execute successfully offline using mocked clients without requiring active API keys.

## AI Constraints
* **AIR-01:** Repair prompt generation must strictly enforce Verilog-2001 standards, prohibit `#delay` primitives, and output a single code block.


# Sprint 3 and Sprint 4 - System Requirements & Constraints

IDs FR-11 and above are unique across the project. The story in brackets is the Jira ticket.

## Functional Requirements
* **FR-11 (SCRUM-49):** `run_pipeline` runs the stages in a fixed order (spec, validate, RTL, port contract, testbench, usefulness check, verify and repair, lint, report) and returns a result with status PASS, FAIL or ERROR, the stage and a message. Expected failures raise no exception.
* **FR-12 (SCRUM-50):** The report agent writes `<module>_report.md` from run data (specification, ports, files, verification attempts, lint findings, testbench check, model, prompt versions, Gemini calls).
* **FR-13 (SCRUM-48):** A plain-English request is converted into a structured specification (module name, summary, ports, behaviour, test scenarios). An unusable reply raises `SpecError` and nothing is written.
* **FR-14 (SCRUM-56):** `validate_spec` rejects invalid specifications and `check_ports` compares the generated RTL ports with the specification; a mismatch stops the run with FAIL.
* **FR-15 (SCRUM-52):** A testbench can be generated from the specification alone, and `check_vacuity` rejects a testbench that does not fail a do-nothing stub design.
* **FR-16 (SCRUM-51):** One shared lint module reports H0, H1, H2, H3, H5 and L1 findings. Findings are advisory and never change PASS or FAIL.
* **FR-17 (SCRUM-58):** `python main.py "<request>" --pipeline` prints one line per stage and the result, with exit codes 0 (PASS), 1 (FAIL) and 2 (error).
* **FR-18 (SCRUM-53):** The golden set (8 cases) runs through `run_pipeline` and a dated section is appended to the results file, failures included.
* **FR-19 (SCRUM-62):** The web UI (`streamlit run app.py`) takes a request, runs `run_pipeline` and shows the status, stage and message with seven tabs: specification, design, testbench, verification, lint, report and run information.
* **FR-20 (SCRUM-62, SCRUM-63):** A run can be saved to `examples/demo_runs/` as JSON with the generated files inlined, and replayed offline.
* **FR-21 (SCRUM-63):** The prompt runner accepts `--cases FILE` and `--out FILE`, so other case files such as the edge cases can be run through the pipeline.

## Non-Functional Requirements
* **NFR-04 (SCRUM-49):** One Gemini client is shared by all agents in a pipeline run; each stage records its prompt version and elapsed time.
* **NFR-05 (SCRUM-50):** The report is written even when the model fails.
* **NFR-06 (SCRUM-62):** The UI contains no pipeline logic: it calls `run_pipeline` and renders the result. A missing key or a crash is shown as a warning, never a traceback.
* **NFR-07 (SCRUM-64):** The test suite runs on every pull request and every push to main, with no API key or secret.

## AI Constraints
* **AIR-03 (SCRUM-49, SCRUM-52):** A generated testbench must fail a do-nothing stub design to be trusted.
* **AIR-04 (SCRUM-50):** The model-written design rationale is labelled unverified; every other fact in a report comes from run data.
* **AIR-05 (SCRUM-65):** Edge cases (vague, non-hardware, oversized, contradictory, prompt injection, SystemVerilog, reserved words) are run through the pipeline and the observed behaviour is recorded.
