"""Spec schema, validation, rendering and port-contract checks (S3-04)."""

from __future__ import annotations

import re
from typing import Any

try:
    # AC3: reuse the existing header parser, do not write a second one.
    from agents.verifier.port_signature import port_signature
except ImportError:  # pragma: no cover - adjust to the real path in the repo
    raise ImportError(
        "Could not import port_signature. Check its real module path "
        "(e.g. agents/verifier/port_signature.py) and fix this import."
    )


class SpecError(ValueError):
    """Raised when a spec is invalid or a model reply cannot be trusted."""


VALID_DIRECTIONS = ("input", "output", "inout")
IDENTIFIER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
MIN_WIDTH = 1
MAX_WIDTH = 64
# Verilog-2001 keywords: a module or port may not use one as its name (SCRUM-67)
VERILOG_RESERVED_WORDS = frozenset("""
always and assign automatic begin buf bufif0 bufif1 case casex casez cell cmos config
deassign default defparam design disable edge else end endcase endconfig endfunction
endgenerate endmodule endprimitive endspecify endtable endtask event for force forever
fork function generate genvar highz0 highz1 if ifnone incdir include initial inout input
instance integer join large liblist library localparam macromodule medium module nand
negedge nmos nor noshowcancelled not notif0 notif1 or output parameter pmos posedge
primitive pull0 pull1 pulldown pullup pulsestyle_ondetect pulsestyle_onevent rcmos real
realtime reg release repeat rnmos rpmos rtran rtranif0 rtranif1 scalared showcancelled
signed small specify specparam strong0 strong1 supply0 supply1 table task time tran
tranif0 tranif1 tri tri0 tri1 triand trior trireg unsigned use vectored wait wand weak0
weak1 while wire wor xnor xor
""".split())

REQUIRED_SPEC_KEYS = (
    "module_name",
    "summary",
    "ports",
    "behaviour",
    "test_scenarios",
)


def _check_identifier(value: Any, what: str) -> None:
    if not isinstance(value, str) or not IDENTIFIER_RE.match(value):
        raise SpecError(f"{what} is not a valid identifier: {value!r}")
    if value in VERILOG_RESERVED_WORDS:
        raise SpecError(f"{what} is a Verilog reserved word: {value!r}")

def validate_spec(spec: dict) -> dict:
    """Validate a spec dict and return it unchanged.

    Rejects: invalid identifiers, duplicate ports, unknown directions,
    widths outside 1-64, and an empty behaviour list (S3-04 AC1).
    """
    if not isinstance(spec, dict):
        raise SpecError(f"spec must be a dict, got {type(spec).__name__}")

    missing = [k for k in REQUIRED_SPEC_KEYS if k not in spec]
    if missing:
        raise SpecError(f"spec is missing required keys: {missing}")

    _check_identifier(spec["module_name"], "module_name")

    ports = spec["ports"]
    if not isinstance(ports, list) or not ports:
        raise SpecError("ports must be a non-empty list")

    seen: set[str] = set()
    for i, port in enumerate(ports):
        if not isinstance(port, dict):
            raise SpecError(f"ports[{i}] must be a dict")
        for key in ("name", "direction", "width"):
            if key not in port:
                raise SpecError(f"ports[{i}] is missing '{key}'")
        _check_identifier(port["name"], f"ports[{i}].name")
        if port["name"] in seen:
            raise SpecError(f"duplicate port name: {port['name']!r}")
        seen.add(port["name"])
        if port["direction"] not in VALID_DIRECTIONS:
            raise SpecError(
                f"ports[{i}] has unknown direction {port['direction']!r}; "
                f"expected one of {VALID_DIRECTIONS}"
            )
        width = port["width"]
        if not isinstance(width, int) or isinstance(width, bool):
            raise SpecError(f"ports[{i}].width must be an int, got {width!r}")
        if not (MIN_WIDTH <= width <= MAX_WIDTH):
            raise SpecError(
                f"ports[{i}].width must be between {MIN_WIDTH} and {MAX_WIDTH}, "
                f"got {width}"
            )
    if not any(p["direction"] in ("output", "inout") for p in ports):
        raise SpecError(
            "spec has no output port: a design needs at least one output or inout"
        )
    behaviour = spec["behaviour"]
    if not isinstance(behaviour, list) or not behaviour:
        raise SpecError("behaviour must be a non-empty list")

    scenarios = spec["test_scenarios"]
    if not isinstance(scenarios, list):
        raise SpecError("test_scenarios must be a list")

    return spec


def render_spec(spec: dict) -> str:
    """Render a validated spec as deterministic text (S3-04 AC2).

    Names the module and lists every port with direction and width.
    Used as the request for generate_rtl and as the specification text
    for the testbench and repair agents.
    """
    spec = validate_spec(spec)
    lines = [
        f"Module: {spec['module_name']}",
        f"Summary: {spec['summary']}",
        "Ports:",
    ]
    for port in spec["ports"]:
        lines.append(
            f"  - {port['name']}: {port['direction']} width {port['width']}"
        )
    lines.append("Behaviour:")
    for item in spec["behaviour"]:
        lines.append(f"  - {item}")
    if spec["test_scenarios"]:
        lines.append("Test scenarios:")
        for item in spec["test_scenarios"]:
            lines.append(f"  - {item}")
    return "\n".join(lines) + "\n"


def check_ports(code: str, spec: dict) -> list[str]:
    """Compare generated RTL ports with the spec contract (S3-04 AC3/AC4).

    Returns a list of mismatch messages; empty list means the contract holds.
    Order is ignored; name, direction and width are compared.
    """
    spec = validate_spec(spec)
    try:
        actual = port_signature(code)  # existing parser, not a second one
    except Exception as exc:  # header could not be parsed at all
        return [f"could not parse RTL header: {exc}"]

    expected = {
        p["name"]: (p["direction"], p["width"]) for p in spec["ports"]
    }

    messages: list[str] = []
    for name, (direction, width) in expected.items():
        if name not in actual:
            messages.append(f"port '{name}' is missing from the design")
            continue
        act_dir, act_width = actual[name]
        if act_dir != direction:
            messages.append(
                f"port '{name}' direction is {act_dir}, spec says {direction}"
            )
        if act_width != width:
            messages.append(
                f"port '{name}' width is {act_width}, spec says {width}"
            )
    for name in actual:
        if name not in expected:
            messages.append(f"unexpected port '{name}' in the design")
    return messages