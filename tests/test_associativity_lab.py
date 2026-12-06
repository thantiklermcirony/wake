"""The exact controls in lab/associativity, run as they came and set against the results that came with them."""
import importlib.util
import json
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent / "lab" / "associativity"


def load():
    spec = importlib.util.spec_from_file_location("associativity_lab", LAB / "associativity_lab.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_every_control_gives_what_the_lab_recorded():
    lab = load()
    got = {"event_binding": lab.shell_reitan_case(), "pairwise_evidence": lab.pairwise_case(),
           "prefix_and_reusable_blocks": lab.bit_blocks(), "revision_order": lab.revision_case(),
           "early_pruning": lab.bounded_pruning(), "information": lab.information_cases()}
    assert got == json.loads((LAB / "results.json").read_text(encoding="utf-8"))


def test_bound_by_the_event_the_swap_finds_no_date_and_bound_by_the_page_it_finds_the_wrong_one():
    case = load().shell_reitan_case()
    assert case["typed_shell_reitan"] == ["2007-08-27"] and case["typed_st1_reitan"] == []
    assert case["source_only_st1_reitan"] == ["2007-08-27"] and case["both_joins_associative"]
