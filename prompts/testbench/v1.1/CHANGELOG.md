# Testbench Prompt v1.1 Changelog

v1.0 (prompts/testbench/v1.0/) is unchanged and still used by generate_testbench.

## v1.1 - spec-driven variant (generate_testbench_from_spec)
- Input is the rendered specification only; the RTL is not shown, so the testbench cannot copy the design's logic
- Every test scenario listed in the specification must be covered
- New rule 12: the testbench must be able to fail (non-zero expected outputs), because check_vacuity rejects a testbench that passes a stub design with all outputs tied to 0
- All other rules are the same as v1.0 (PASS / FAIL markers, !== comparisons, watchdog, $finish)
