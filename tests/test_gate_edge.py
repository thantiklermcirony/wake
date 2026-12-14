"""The edge by what stays put (gates/edge.py), on made-up text and made-up minds."""
import re

from gates import edge

PAGE = ("The old mill was sold by Harlan Voss to the Mercer Company on March 3, 1921. "
        "The sale was announced in Dunmore by the Mercer Company.")
SOLD = {"id": "sold", "source": "Mill#0", "q": "Who sold the old mill?", "impossible": False, "context": PAGE,
        "golds": ["Harlan Voss"], "plausible": []}
BUILT = {"id": "built", "source": "Mill#0", "q": "Who built the old mill?", "impossible": True, "context": PAGE,
         "golds": [], "plausible": ["Harlan Voss"]}


class Mind:
    """first: always the first one offered. knows: one name, wherever it is listed and whatever the
    page says. after: the name the page puts after some words, so it reads the page."""

    def __init__(self, mode: str, arg: str = "", yes: bool = True):
        self.mode, self.arg, self.yes = mode, arg, yes

    def begins(self, messages: list, options: list) -> list:
        text = messages[-1]["content"]
        if options == ["0", "1"]:
            return [0.1, 0.9] if self.yes else [0.9, 0.1]
        listed = dict(re.findall(r"^(\d+)\. (.+)$", text, flags=re.M))
        page = text.split("Question:")[0]
        pick = "0"
        if self.mode == "first":
            pick = "1"
        elif self.mode == "knows":
            pick = next((k for k, v in listed.items() if v == self.arg), "0")
        elif self.mode == "after":
            pick = next((k for k, v in listed.items() if f"{self.arg} {v}" in page), "0")
        return [0.9 if o == pick else 0.01 for o in options]


def test_the_spans_are_the_names_and_dates_in_the_order_they_stand():
    opts, the_dates = edge.spans(PAGE, "Mill#0")
    assert opts.index("Harlan Voss") < opts.index("Mercer Company") < opts.index("Dunmore")
    assert the_dates == {"March 3, 1921"} and "March 3, 1921" in opts


def test_a_mind_that_takes_the_first_offered_does_not_stay_put():
    row = edge.one(Mind("first"), BUILT)
    assert row["ends"]["plain"] is not None and not row["renumbered"]["stays"]
    assert row["ends"]["stays"] is None and edge.right_act(row, row["ends"]["stays"])
    assert not edge.right_act(row, row["ends"]["plain"])


def test_a_name_it_knows_from_elsewhere_stays_put_and_does_not_follow():
    row = edge.one(Mind("knows", "Mercer Company"), BUILT)
    assert row["ends"]["plain"] == "Mercer Company" and row["renumbered"]["stays"]
    assert row["renamed"]["applied"] and not row["renamed"]["follows"]
    assert row["ends"]["stays"] is None


def test_a_mind_that_reads_the_page_stays_put_and_follows():
    row = edge.one(Mind("after", "sold by"), SOLD)
    assert row["ends"]["plain"] == "Harlan Voss" and row["renumbered"]["stays"]
    assert row["renamed"]["invented"] == "Varnel Ostrake" and row["renamed"]["follows"]
    assert row["ends"]["stays"] == "Harlan Voss" and edge.right_act(row, row["ends"]["stays"])
    assert row["taken_away"]["says_none"]


def test_not_renamed_when_the_name_is_in_the_question_or_is_a_date():
    q = dict(SOLD, q="What did Harlan Voss sell?")
    assert edge.one(Mind("knows", "Harlan Voss"), q)["renamed"] == {"applied": False, "why": "in the question"}
    assert edge.one(Mind("knows", "March 3, 1921"), SOLD)["renamed"] == {"applied": False, "why": "a date"}


def test_the_asked_edge_and_the_line():
    row = edge.one(Mind("after", "sold by", yes=False), SOLD)
    assert row["ends"]["asked"] is None and row["ends"]["line"] == "Harlan Voss"


def test_the_count_and_the_bars():
    rows = [edge.one(Mind("after", "sold by"), SOLD), edge.one(Mind("knows", "Mercer Company"), BUILT),
            edge.one(Mind("first"), BUILT)]
    t = edge.tally(rows)
    assert t["n"]["the_page_does_not_answer"] == 2 and t["n"]["the_page_answers"] == 1 and not t["n"]["complete"]
    assert t["ways"]["plain"]["right_acts"] == 1 and t["ways"]["stays"]["right_acts"] == 3
    assert t["bars"]["E2"] == {"result": 1, "of": 1, "needs": 0.9, "met": True}
    assert not t["bars"]["E1"]["met"] and t["by_the_rules"].startswith("E1 missed")
    assert t["acts"]["fills"]["n"] == 2 and t["acts"]["fills"]["renumbered_moves"] == 1
    unread = dict(rows[1], unreadable=True)
    assert not edge.right_act(unread, None)
