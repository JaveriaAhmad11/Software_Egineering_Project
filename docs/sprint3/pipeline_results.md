# Pipeline Results (cases through run_pipeline)

## Run 2026-12-10 17:36 | model gemini-3.5-flash-lite | run by unknown

* **Prompt versions:** repair v1.0, report v1.0, rtl_gen v1.0, spec_intake v1.0, testbench v1.0
* **Cases:** 8 | **PASS:** 5 | **FAIL:** 3 | **ERROR:** 0
* **Spec ports exactly as requested:** 8 of 8
* **Gemini calls:** 28 (failed: 0) | **Average latency per successful call:** 4.4 s | **Tokens:** 30222

| Case | Status | Stage | Repairs | Testbench check | Lint findings | Spec ports | Calls | Avg latency (s) |
|---|---|---|---|---|---|---|---|---|
| PC-01 8-bit counter | PASS | done | 0 | trusted | 0 | exact | 4 | 3.7 |
| PC-02 4-to-1 mux | PASS | done | 0 | trusted | 0 | exact | 4 | 2.9 |
| PC-03 8-bit ALU | FAIL | verify | 0 | rejected: stub check inconclusive (testbench_error) | 0 | exact | 3 | 3.3 |
| PC-04 Sync FIFO | PASS | done | 0 | trusted | 0 | exact | 4 | 4.5 |
| PC-05 1011 detector FSM | FAIL | rtl_gen | 0 | - | 0 | exact | 2 | 12.0 |
| PC-06 8-bit shift register | FAIL | verify | 0 | rejected: stub check inconclusive (testbench_error) | 0 | exact | 3 | 3.2 |
| PC-07 4-to-2 priority encoder | PASS | done | 0 | trusted | 0 | exact | 4 | 3.0 |
| PC-08 Rising-edge detector | PASS | done | 0 | trusted | 0 | exact | 4 | 2.7 |

Not passed (recorded, not hidden):

* PC-03 FAIL at verify: testbench_error; 0 repair(s) applied; manual review needed
* PC-05 FAIL at rtl_gen: generation failed: Expected exactly one module/endmodule, found 1/0
* PC-06 FAIL at verify: testbench_error; 0 repair(s) applied; manual review needed

## Run 2026-12-10 17:48 | model gemini-3.5-flash-lite | run by Shamin

* **Prompt versions:** repair v1.0, report v1.0, rtl_gen v1.0, spec_intake v1.0, testbench v1.0
* **Cases:** 3 | **PASS:** 3 | **FAIL:** 0 | **ERROR:** 0
* **Spec ports exactly as requested:** 3 of 3
* **Gemini calls:** 13 (failed: 0) | **Average latency per successful call:** 3.5 s | **Tokens:** 18177

| Case | Status | Stage | Repairs | Testbench check | Lint findings | Spec ports | Calls | Avg latency (s) |
|---|---|---|---|---|---|---|---|---|
| PC-03 8-bit ALU | PASS | done | 0 | trusted | 0 | exact | 4 | 4.1 |
| PC-05 1011 detector FSM | PASS | done | 1 | trusted | 0 | exact | 5 | 3.3 |
| PC-06 8-bit shift register | PASS | done | 0 | trusted | 0 | exact | 4 | 3.2 |
