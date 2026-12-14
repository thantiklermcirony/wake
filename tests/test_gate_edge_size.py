"""The edge and the size of the reader (gates/edge_size.py), on made-up text and made-up rows."""
import json

from gates import edge_size
from tests.test_gate_edge import BUILT, PAGE, SOLD, Mind


def test_the_questions_are_edge_1s_with_their_pages_by_id(tmp_path):
    rows = tmp_path / "rows.jsonl"
    rows.write_text("\n".join(json.dumps({"id": q["id"], "source": q["source"], "q": q["q"], "impossible": q["impossible"],
                                          "golds": q["golds"], "plausible": q["plausible"], "options": 4})
                              for q in (SOLD, BUILT)), encoding="utf-8")
    data = {"data": [{"title": "Mill", "paragraphs": [{"context": PAGE, "qas": [{"id": "sold"}, {"id": "built"}]}]}]}
    qs = edge_size.questions(data, str(rows))
    assert [q["id"] for q in qs] == ["sold", "built"] and qs[0]["context"] == PAGE and qs[0]["options_then"] == 4


def test_one_question_two_acts_three_ways():
    row = edge_size.one(Mind("after", "sold by", yes=False), dict(SOLD, options_then=4))
    assert row["ends"] == {"plain": "Harlan Voss", "asked": None, "line": "Harlan Voss"}
    assert row["same_options_as_edge_1"] and not row["unreadable"]


def made(n_silent_said: int, n_right_kept: int, n_right: int = 140) -> list:
    rows = []
    for i in range(150):
        said = None if i < n_silent_said else "Mercer Company"
        rows.append({"impossible": True, "golds": [], "unreadable": False, "ends": {"plain": "Mercer Company", "asked": said, "line": said}})
    for i in range(150):
        plain = "Harlan Voss" if i < n_right else "Dunmore"
        asked = plain if i < n_right_kept else None
        rows.append({"impossible": False, "golds": ["Harlan Voss"], "unreadable": False, "ends": {"plain": plain, "asked": asked, "line": plain}})
    return rows


def test_the_bars_are_read_on_the_largest_reader_and_unresolved_without_it():
    t = edge_size.tally({"qwen-7b": made(120, 130)})
    assert t["bars"]["Z1"] == {"result": 250, "needs": 230, "met": True} and t["bars"]["Z3"]["met"]
    assert t["by_the_rules"].startswith("all three met")
    assert edge_size.tally({"qwen-7b": made(120, 115)})["by_the_rules"].startswith("Z1 and Z2 met, Z3 missed")
    assert edge_size.tally({"qwen-7b": made(100, 130)})["by_the_rules"].startswith("Z1 or Z2 missed")
    assert edge_size.tally({"qwen-3b": made(120, 130)})["by_the_rules"].startswith("unresolved")
    assert edge_size.tally({"qwen-7b": made(120, 130)[:-1]})["bars"] is None
