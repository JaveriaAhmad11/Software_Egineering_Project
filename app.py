"""VeriLoop web UI: one page over agents.pipeline.run_pipeline.

Run:  streamlit run app.py

Live mode calls Gemini through run_pipeline. Replay mode shows a recorded run from
examples/demo_runs/, so a demo still works without network access or API quota.
"""
import json
import os
from datetime import datetime
from pathlib import Path

import streamlit as st

RUNS_DIR = Path(os.getenv("VERILOOP_RUNS_DIR", "examples/demo_runs"))
CASES_FILE = Path("tests/prompt_cases.json")
LIVE, REPLAY = "Live (Gemini)", "Replay a recorded run"


def read_text(path) -> str:
    try:
        return Path(path).read_text(encoding="utf-8")
    except (OSError, TypeError, ValueError):
        return ""


def call_summary(stats) -> dict:
    """Gemini calls, failures, average latency and tokens from the shared client's records."""
    ok = [s for s in stats if s.get("ok")]
    tokens = [s["total_tokens"] for s in ok if isinstance(s.get("total_tokens"), int)]
    return {
        "calls": len(stats),
        "failed": len(stats) - len(ok),
        "avg_latency_s": round(sum(s["latency_s"] for s in ok) / len(ok), 1) if ok else None,
        "tokens": sum(tokens) if tokens else None
    }


def snapshot(result: dict, stats, model: str) -> dict:
    """Plain-data copy of a run with the generated files inlined, so it can be saved and replayed."""
    data = json.loads(json.dumps(result, default=str))
    design_path = result.get("final_file") or result.get("design")
    data["files"] = {
        "design": read_text(design_path),
        "testbench": read_text(result.get("testbench")),
        "report": read_text(result.get("report")),
    }
    data["calls"] = call_summary(stats)
    data.setdefault("model", model)
    return data


def first_message(step: dict) -> str:
    errors = step.get("errors") or []
    if errors:
        first = errors[0]
        return str(first.get("message", first)) if isinstance(first, dict) else str(first)
    lines = [ln.strip() for ln in (step.get("log") or "").splitlines() if ln.strip()]
    return lines[0][:80] if lines else ""


def run_live(request: str) -> dict:
    """Run the pipeline once with one shared client. Never raises: problems become an ERROR result."""
    try:
        from agents.gemini_client import GeminiClient, GeminiConfigError
        from agents.pipeline import run_pipeline
    except ImportError as exc:
        return {"status": "ERROR", "stage": "start", "message": f"missing module: {exc.name}"}
    try:
        client = GeminiClient()
    except GeminiConfigError as exc:
        return {"status": "ERROR", "stage": "start", "message": str(exc)}
    try:
        result = run_pipeline(request, client=client)
    except Exception as exc:
        result = {"status": "ERROR", "stage": "pipeline", "message": f"{type(exc).__name__}: {exc}"[:200]}
    return snapshot(result, client.stats, getattr(client, "model", "unknown"))


def example_requests() -> dict:
    try:
        return {c["name"]: c["request"] for c in json.loads(CASES_FILE.read_text(encoding="utf-8"))}
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def render(data: dict) -> None:
    """Show one run: a status banner and seven tabs. Handles both real pipeline and mock keys."""
    status = data.get("status", "ERROR")
    banner = f"{status} at stage '{data.get('stage', '-')}'" + (f": {data['message']}" if data.get("message") else "")
    {"PASS": st.success, "FAIL": st.error}.get(status, st.warning)(banner)

    spec, files = data.get("spec") or {}, data.get("files") or {}
    verification, check = data.get("verification") or {}, data.get("testbench_check") or {}
    tabs = st.tabs(["Specification", "Design", "Testbench", "Verification", "Lint", "Report", "Run info"])

    with tabs[0]:
        st.write(spec.get("summary") or "No specification was extracted.")
        if spec.get("ports"):
            st.table(spec["ports"])
        for line in spec.get("behaviour") or []:
            st.markdown(f"- {line}")
    with tabs[1]:
        st.code(files.get("design") or "(no design was generated)", language="verilog")
    with tabs[2]:
        if check:
            if "trusted" in check:
                is_trusted = bool(check.get("trusted"))
                reason = check.get("reason", "")
            else:
                verdict_val = str(check.get("verdict", "")).lower()
                is_trusted = verdict_val in ("useful", "trusted", "ok", "pass")
                reason = check.get("message") or check.get("reason") or ""
            label = "trusted" if is_trusted else "rejected"
            (st.success if is_trusted else st.error)(f"Usefulness check: {label}. {reason}".strip())
        st.code(files.get("testbench") or "(no testbench was generated)", language="verilog")
    with tabs[3]:
        repairs = data.get("repairs") if "repairs" in data else verification.get("iterations", "-")
        history = data.get("history") if "history" in data else (verification.get("history") or [])
        st.metric("Repairs used", str(repairs))
        if history:
            st.table([{"attempt": str(h.get("attempt", "")), "result": str(h.get("kind", "")),
                       "first message": first_message(h)} for h in history])
        else:
            st.write("No verification ran.")
    with tabs[4]:
        findings = data.get("lint") or []
        if findings:
            st.table([{"rule": str(f.get("code", "")), "line": str(f.get("line") or ""),
                       "finding": str(f.get("message", ""))} for f in findings])
        else:
            st.write("No lint findings.")
        st.caption("Lint findings are advisory: they never change PASS or FAIL.")
    with tabs[5]:
        st.markdown(files.get("report") or "No report was written.")
    with tabs[6]:
        calls = data.get("calls") or {}
        versions = data.get("prompt_versions") or data.get("versions") or {}
        stages = data.get("stages") or []
        stage_times = data.get("stage_times") or {
            s["stage"]: s["elapsed_s"] for s in stages
            if isinstance(s, dict) and s.get("elapsed_s") is not None
        }
        rows = [("model", data.get("model", "-"))]
        rows += [(f"prompt {agent}", version) for agent, version in sorted(versions.items())]
        rows += [(f"time {stage}", f"{seconds:.1f} s" if isinstance(seconds, (int, float)) else seconds)
                 for stage, seconds in stage_times.items()]
        rows += [("Gemini calls", calls.get("calls", "-")), ("failed calls", calls.get("failed", "-")),
                 ("average latency (s)", calls.get("avg_latency_s", "-")), ("tokens", calls.get("tokens", "-"))]
        st.table([{"item": str(k), "value": str(v)} for k, v in rows])


def main() -> None:
    st.set_page_config(page_title="VeriLoop", layout="wide")
    st.title("VeriLoop")
    st.caption("Plain English, specification, Verilog, testbench, verify and repair, lint, report.")
    recorded = sorted(RUNS_DIR.glob("*.json"))
    with st.sidebar:
        mode = st.radio("Source", [LIVE] + ([REPLAY] if recorded else []))
        st.caption("Replay needs no network and no API key.")

    if mode == LIVE:
        examples = example_requests()
        choice = st.selectbox("Example request", ["(write your own)"] + list(examples))
        request = st.text_area("Hardware request", value=examples.get(choice, "8-bit counter with enable"),
                               height=110, key=f"request-{choice}")
        if st.button("Run pipeline", type="primary", disabled=not request.strip()):
            with st.spinner("Running the pipeline. This can take a minute."):
                st.session_state["live"] = run_live(request.strip())
        data = st.session_state.get("live")
        if data and st.button("Save this run for offline replay"):
            RUNS_DIR.mkdir(parents=True, exist_ok=True)
            module = (data.get("spec") or {}).get("module_name", "run")
            target = RUNS_DIR / f"{module}_{datetime.now():%Y%m%d_%H%M%S}.json"
            target.write_text(json.dumps(data, indent=2), encoding="utf-8")
            st.info(f"Saved {target}")
    else:
        pick = st.selectbox("Recorded run", recorded, format_func=lambda p: p.stem)
        try:
            data = json.loads(pick.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = {"status": "ERROR", "stage": "replay", "message": f"cannot read {pick.name}"}
    if data:
        render(data)


if __name__ == "__main__":
    main()