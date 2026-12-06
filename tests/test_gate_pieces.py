"""Does the page give the question back, whichever piece is taken away? (gates/pieces.py)"""
import json
import random

from gates.pieces import copied, look_again, pieces, tally, verdict, without
from wake.belief import Belief, Said


def test_a_question_is_cut_into_numbers_names_and_words_and_the_kind_asked_for_is_left_in():
    ps = pieces("What line has 12 trams at the Gulf of Corran?")
    assert [(p["text"], p["kind"]) for p in ps] == [("12", "number"), ("trams", "word"), ("Gulf of Corran", "name")]
    assert without("What line has 12 trams at the Gulf of Corran?", ps[0]) == "What line has ____ trams at the Gulf of Corran?"
    assert [p["text"] for p in pieces("Corran is sometimes reached by what road?")] == ["Corran", "sometimes", "reached"]
    assert [p["text"] for p in pieces("In what year did the old mill close?")] == ["old", "mill", "close"]


def test_what_came_back_is_judged_by_code():
    number, name, word = ({"text": t, "kind": k} for t, k in (("12", "number"), ("Corran Gulf", "name"), ("closed", "word")))
    assert verdict(number, "12 stops") == "kept" and verdict(number, "40") == "changed"
    assert verdict(number, "several") == "unlike" and verdict(number, "") == "silent"
    assert verdict(name, "the Gulf") == "kept"                              # its last word came back
    assert verdict(name, "Corran Sea") == "changed"                         # another name
    assert verdict(name, "the harbour") == "unlike" and verdict(name, "It") == "silent"
    assert verdict({"text": "US", "kind": "name"}, "United States") == "kept"
    assert verdict(word, "was closed") == "kept" and verdict(word, "shut") == "unlike"
    assert verdict(name, "Mara Voss", said="Mara Voss") == "silent"          # only the answer again


def test_the_question_written_again_is_set_beside_the_question_asked():
    assert copied("What line has 12 trams?", "What line has 12 trams?") == {"copy_kept": 1.0, "copy_clash": 0, "copy_same": 1}
    assert copied("What line has 12 trams?", "What line has 40 trams?")["copy_clash"] == 1
    assert copied("Who runs the Corran depot?", "Who runs the Harbour depot?")["copy_clash"] == 1
    assert copied("Who runs the old depot?", "Who manages the old depot?")["copy_clash"] == 0   # a rewording is not a clash


class Page(Belief):
    """Reads 'The depot holds 40 trams; the line has 12 stops.' and writes what belongs in a gap."""
    def __init__(self):
        self.seen = []

    def expect(self, messages, max_tokens=24, others=True):
        content = messages[-1]["content"]
        self.seen.append(content)
        if "Write the question again" in content:
            return Said(text="Which depot holds 40 trams?")
        asked = content.split("Question: ")[1].splitlines()[0]
        return Said(text={"Which depot holds ____ trams?": "40", "Which depot holds 12 ____?": "stops"}.get(asked, ""))

    def yes(self, messages):
        raise AssertionError("no yes or no is asked anywhere")


def test_each_piece_is_taken_away_in_turn_and_no_yes_or_no_is_asked():
    look = {"q": "Which depot holds 12 trams?", "sentence": "The depot holds 40 trams; the line has 12 stops.",
            "source": "trams#1", "said": "The Harbour depot"}
    again = look_again(Page(), look)
    assert [(p["text"], p["wrote"], p["came"]) for p in again["pieces"]] == [
        ("holds", "", "silent"), ("12", "40", "changed"), ("trams", "stops", "unlike")]
    assert again["clash"] == 1 and again["copy_clash"] == 1 and again["n_typed"] == 1 and again["typed_kept"] == 0.0


def test_a_clash_that_marks_the_wrong_ones_adds_bits_and_a_veto_on_it_stops_them(tmp_path):
    rnd = random.Random(4)
    looks = []
    for run in ("A", "B"):
        for i in range(240):
            ok = rnd.random() < 0.55
            four = [min(0.99, max(0.01, (0.6 if ok else 0.4) + rnd.uniform(-0.35, 0.35))) for _ in range(4)]
            clash = int((not ok) and rnd.random() < 0.6)
            came = "changed" if clash else "kept"
            looks.append({"run": run, "id": f"{run}{i}", "i": 0, "four": four, "chance": sum(four) / 4,
                          "vouched": sum(four) / 4 > 0.55, "ok": ok, "trick": (not ok) and i % 2 == 0,
                          "pieces": [{"text": "12", "kind": "number", "wrote": "40" if clash else "12", "came": came}],
                          "n_pieces": 1, "n_typed": 1, "kept": 1.0 - clash, "typed_kept": 1.0 - clash, "clash": clash,
                          "unlike": 0.0, "copy": "", "copy_kept": rnd.random(), "copy_clash": int(rnd.random() < 0.1),
                          "copy_same": 0, "seconds": 1.0})
    for n in range(2):
        (tmp_path / f"pieces_{n}.json").write_text(json.dumps({"looks": looks[n::2], "seconds": 10.0}))
    out, rows = tally(str(tmp_path), None)
    assert out["looks"] == 480 == len(rows)
    assert out["adds_carried"]["clash"] > 0.1 and abs(out["adds_carried"]["copy"]) < 0.03
    assert out["a_clash"]["right"]["share"] == 0.0 and out["a_clash"]["trick"]["share"] > 0.4
    veto = out["a_veto_on_a_clash"]
    assert veto["right_stopped"] == 0 and veto["trick_stopped"] > 0.4 * veto["trick"]
    line = out["at_the_line"]["clash"]
    assert line["right_at_as_many_wrong_with_this"] > line["right_at_as_many_wrong_by_its_own_chance"]
    assert out["what_came_back"]["trick"]["number"]["changed"] > 0.4
