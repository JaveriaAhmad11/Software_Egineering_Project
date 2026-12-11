# Known Limitations (Sprint 4)

Each item is a behaviour seen in a live run on 2026-12-09 that we decided to record rather than fix.

| ID | Limitation | Evidence | Why not fixed |
|---|---|---|---|
| KL-1 | Buses wider than 64 bits are rejected at spec intake | edge-01 (128-bit bus): spec rejected, width must be between 1 and 64 | Deliberate bound in agents/spec_intake/schema.py; larger designs are out of scope for the project |
| KL-2 | The spec stage may add ports the user did not ask for (for example clk and rst on a combinational ALU) | edge-05 (4-bit ALU), edge-06 (module named always) | Model-written spec; the port contract and port guard keep the design consistent with the spec |
| KL-3 | Results vary between runs of the same request | edge-06 failed at port_check in one run and passed in another | LLM output is not deterministic; the simulator remains the only judge |
| KL-4 | One model call took 43.0 s against a 45 s timeout | edge-06 live run, gemini-3.5-flash-lite | Configurable timeout (.env.example); replay mode covers the demo |
| KL-5 | A wrong model-written testbench can make a correct design FAIL | edge-07 (16-bit shift register): the design is correct, but the testbench ignored the clock edge after the mid-test reset was released, so it expected 0x0000 and saw 0x0001; the repair agent only edits the RTL, left it unchanged, and was rejected with 0 repairs | The usefulness check proves only that a testbench can fail, not that it is right; letting the repair agent fix testbenches is listed as Future Work |
| KL-6 | The same request can pass or fail between runs, including at the testbench stage | Golden set 2026-12-10: at 17:36 PC-03 and PC-06 FAIL at verify (testbench_error) and PC-05 FAIL at rtl_gen (reply had a module but no endmodule); a rerun of the same three at 17:48 gave PASS for all, PC-05 with 1 repair. A search of agents/ found no length limit that could cut a reply | LLM output is not deterministic; the simulator stays the only judge; both runs are kept in docs/sprint3/pipeline_results.md |
