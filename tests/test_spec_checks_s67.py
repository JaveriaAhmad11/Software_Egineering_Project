"""Tests for the SCRUM-67 spec checks: an output port is required, reserved words are rejected."""
import pytest

from agents.spec_intake.schema import SpecError, validate_spec


def make_spec(**changes):
    spec = {
        "module_name": "counter8",
        "summary": "An 8-bit counter.",
        "ports": [
            {"name": "clk", "direction": "input", "width": 1},
            {"name": "count", "direction": "output", "width": 8},
        ],
        "behaviour": ["counts up on every clock edge"],
        "test_scenarios": [],
    }
    spec.update(changes)
    return spec


def test_a_spec_with_an_output_is_accepted():
    assert validate_spec(make_spec())["module_name"] == "counter8"


def test_a_spec_with_only_inputs_is_rejected():
    ports = [{"name": "clk", "direction": "input", "width": 1},
             {"name": "rst", "direction": "input", "width": 1}]
    with pytest.raises(SpecError, match="no output port"):
        validate_spec(make_spec(ports=ports))


def test_an_inout_port_counts_as_an_output():
    ports = [{"name": "clk", "direction": "input", "width": 1},
             {"name": "bus", "direction": "inout", "width": 8}]
    assert validate_spec(make_spec(ports=ports))["ports"][1]["name"] == "bus"


@pytest.mark.parametrize("name", ["always", "module", "wire", "reg"])
def test_a_reserved_word_module_name_is_rejected(name):
    with pytest.raises(SpecError, match="reserved word"):
        validate_spec(make_spec(module_name=name))


@pytest.mark.parametrize("name", ["module", "wire", "input"])
def test_a_reserved_word_port_name_is_rejected(name):
    ports = [{"name": "clk", "direction": "input", "width": 1},
             {"name": name, "direction": "output", "width": 1}]
    with pytest.raises(SpecError, match="reserved word"):
        validate_spec(make_spec(ports=ports))
