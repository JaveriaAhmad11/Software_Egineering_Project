"""Report agent (SCRUM-50): a finished pipeline run -> <module>_report.md.

generate_report(result, client=None, out_dir=OUTPUT_DIR) returns the path of the report.

Every fact in the report (specification, ports, files, verification attempts, lint findings, testbench
check, model, prompt versions, Gemini calls) is rendered by plain Python from the run data in `result`.
The model writes ONE paragraph, the "Design rationale", and it is labelled unverified. If the model call
fails for any reason, the report is still written with "Rationale unavailable" and no exception reaches
the caller. Paths are shown relative to the repo so reports never contain local user names.
"""
from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

from agents.gemini_client import GeminiClient

ROOT = Path(__file__).resolve().parents[2]
PROMPT_VERSION = "v1.0"
PROMPT_PATH = ROOT / "prompts" / "report" / PROMPT_VERSION / "system_prompt.md"
OUTPUT_DIR = ROOT / "outputs"
MAX_RATIONALE_CHARS = 1200


def load_system_prompt(path=PROMPT_PATH) -> str:
    return Path(path).read_text(encoding="utf-8")


def _one_line(value) -> str:
    return " ".join(str(value).split())


def _cell(value) -> str:
    """One markdown table cell that can never break the table."""
    if value is None or value == "":
        return "n/a"
    return _one_line(value).replace("|", "\\|")


def _num(value, fmt="{}") -> str:
    return "n/a" if value is None else fmt.format(value)


def _table(headers, rows) -> str:
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    lines += ["| " + " | ".join(_cell(c) for c in row) + " |" for row in rows]
    return "\n".join(lines)


def _bullets(items) -> list:
    return [f"- {item}" for item in items] if items else ["- none"]


def _path(value) -> str:
    """Repo-relative path when possible, else only the file name."""
    if not value:
        return "n/a"
    path = Path(str(value))
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except (ValueError, OSError):
        return path.name


def _detail(step) -> str:
    """First error, or else the first log line, of one verification attempt."""
    errors = step.get("errors") or []
    if errors:
        err = errors[0]
        where = f"{Path(str(err['file'])).name}:{err['line']}: " if err.get("file") and err.get("line") else ""
        return f"{where}{err.get('message', '')}"
    lines = [ln.strip() for ln in str(step.get("log") or "").splitlines() if ln.strip()]
    return lines[0][:100] if lines else ""


def _attempt_rows(history) -> list:
    rows = []
    for step in history:
        kind = step.get("kind", "unknown")
        if kind == "repair_error":
            label = "repair stopped"
        elif not step.get("attempt"):
            label = "original"
        else:
            label = f"repair {step['attempt']}"
        rows.append((label, kind, _detail(step)))
    return rows


def _clean_rationale(text) -> str:
    """Keep the model's reply to one plain paragraph: no code blocks, headings or line breaks."""
    text = re.sub(r"```.*?```", " ", str(text), flags=re.S)
    lines = [ln for ln in text.splitlines() if not ln.lstrip().startswith("#")]
    return " ".join(" ".join(lines).split())[:MAX_RATIONALE_CHARS].rstrip()


def _rationale(result, client, spec_text):
    """Ask the model for the rationale paragraph. Returns (text or None, reason, new Gemini stats).

    Never raises: any failure becomes "rationale unavailable" in the report (AC3).
    """
    before = 0
    try:
        design_file = result.get("final_file") or result.get("design")
        if not design_file:
            return None, "no design file in the run data", []
        code = Path(design_file).read_text(encoding="utf-8")
        client = client or GeminiClient()
        before = len(getattr(client, "stats", []))
        prompt = f"{load_system_prompt()}\n\n---\nSPECIFICATION:\n{spec_text}\n\nDESIGN:\n{code}"
        text = _clean_rationale(client.generate(prompt))
        if not text:
            return None, "empty reply from the model", list(getattr(client, "stats", []))[before:]
        return text, "", list(getattr(client, "stats", []))[before:]
    except Exception as exc:  # AC3: no exception reaches the caller
        new = list(getattr(client, "stats", []))[before:] if client is not None else []
        return None, type(exc).__name__, new


def render_report(result, rationale, reason, calls) -> str:
    spec = result.get("spec") or {}
    name = spec.get("module_name") or "design"
    lines = [f"# Design report: {name}", "",
             f"- **Status:** {result.get('status', 'n/a')} (stage: {result.get('stage', 'n/a')})"]
    if result.get("message"):
        lines.append(f"- **Message:** {_one_line(result['message'])}")
    lines += [f"- **Repairs applied:** {result.get('repairs', 0)}",
              f"- **Request:** {_one_line(result.get('request', 'n/a'))}",
              f"- **Generated:** {datetime.now():%Y-%m-%d %H:%M}",
              "", "## Specification", ""]
    if spec:
        lines.append(f"**Summary:** {_one_line(spec.get('summary', 'n/a'))}")
        lines += ["", "**Behaviour:**"] + _bullets([_one_line(b) for b in spec.get("behaviour") or []])
        lines += ["", "**Test scenarios:**"] + _bullets([_one_line(s) for s in spec.get("test_scenarios") or []])
    else:
        lines.append("No specification in the run data.")

    ports = spec.get("ports") or []
    lines += ["", "## Ports", ""]
    lines.append(_table(("Name", "Direction", "Width"),
                        [(p.get("name"), p.get("direction"), p.get("width")) for p in ports])
                 if ports else "No ports in the run data.")

    lines += ["", "## Files", "",
              f"- Design as generated: `{_path(result.get('design'))}`",
              f"- Testbench: `{_path(result.get('testbench'))}`",
              f"- Final design: `{_path(result.get('final_file'))}`"]

    lines += ["", "## Verification attempts", ""]
    rows = _attempt_rows(result.get("history") or [])
    lines.append(_table(("Step", "Result", "Detail"), rows) if rows else "No verification attempts recorded.")

    lines += ["", "## Lint findings", ""]
    lint = result.get("lint") or []
    if lint:
        lines.append(_table(("Code", "Line", "Message"),
                            [(f.get("code"), f.get("line"), f.get("message")) for f in lint]))
        lines += ["", "Lint is advisory: it uses text heuristics and does not change the verification verdict."]
    else:
        lines.append("No lint findings.")

    check = result.get("testbench_check") or {}
    lines += ["", "## Testbench check", ""]
    if check:
        lines.append(f"- **Usefulness check:** {check.get('verdict', 'n/a')}: {_one_line(check.get('message', ''))}")
    else:
        lines.append("- Usefulness check: not recorded in the run data.")
    lines += [f"- {_one_line(note)}" for note in result.get("notes") or []]

    versions = dict(result.get("prompt_versions") or {})
    versions["report"] = PROMPT_VERSION
    lines += ["", "## Model and prompt versions", "", f"- **Model:** {result.get('model') or 'n/a'}", "",
              _table(("Agent", "Prompt version"), sorted(versions.items()))]

    stages = result.get("stages") or []
    if stages:
        lines += ["", "## Stage timings", "",
                  _table(("Stage", "Prompt version", "Elapsed (s)"),
                         [(s.get("stage"), s.get("prompt_version"), s.get("elapsed_s")) for s in stages])]

    lines += ["", "## Gemini calls", ""]
    if calls:
        rows = [(i, c.get("model"), "yes" if c.get("ok") else "no", c.get("attempt"),
                 _num(c.get("latency_s"), "{:.1f}"), _num(c.get("input_tokens")),
                 _num(c.get("output_tokens")), _num(c.get("total_tokens")))
                for i, c in enumerate(calls, 1)]
        lines.append(_table(("#", "Model", "OK", "Attempt", "Latency (s)", "Input tokens",
                             "Output tokens", "Total tokens"), rows))
        seconds = sum(c["latency_s"] for c in calls if isinstance(c.get("latency_s"), (int, float)))
        tokens = sum(c["total_tokens"] for c in calls if isinstance(c.get("total_tokens"), int))
        lines += ["", f"{len(calls)} call(s), {seconds:.1f} s of API latency, {tokens} total tokens "
                      "(calls without token data are not counted). Calls are listed in the order they were made."]
    else:
        lines.append("No Gemini calls recorded in the run data.")

    lines += ["", "## Design rationale (unverified, written by the model)", ""]
    if rationale:
        lines += ["> Written by the model from the specification and the design. It is not checked against "
                  "the verification results and may contain mistakes.", "", rationale]
    else:
        lines.append(f"Rationale unavailable (reason: {reason}).")
    lines += ["", "---", "Every section above except the design rationale is rendered from the run data."]
    return "\n".join(lines) + "\n"


def generate_report(result, client=None, out_dir=OUTPUT_DIR) -> Path:
    """Write <module>_report.md for a pipeline run and return its path."""
    spec = result.get("spec") or {}
    name = re.sub(r"\W", "_", str(spec.get("module_name") or "design"))
    rationale, reason, new_calls = _rationale(result, client, result.get("spec_text") or "")
    calls = list(result.get("gemini_calls") or []) + new_calls  # includes this report's own call
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{name}_report.md"
    path.write_text(render_report(result, rationale, reason, calls), encoding="utf-8")
    return path