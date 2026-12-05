"""A unit drawn on questions the belief made itself: the study's own counting."""
from gates import own, point
from wake.belief import Said
from wake.mind import ANSWERS, sentences


class Maker:
    """A stand-in that makes a question out of a sentence's own words, gives nearly all its
    share to the sentence holding most of the question, and says yes there."""
    def __init__(self):
        self.calls = 0

    def expect(self, messages, max_tokens=24, others=True):
        self.calls += 1
        content = messages[-1]["content"]
        if own.TWIN in content:                         # one detail changed: its last word
            q = content.split("Question: ", 1)[1].splitlines()[0]
            text = " ".join(q.rstrip("?").split()[:-1] + ["Zennor"]) + "?"
            return Said(text=text, tokens=text.split())
        shown = content.split("\n")[1]
        words = [w for w in shown.rstrip(".").split() if len(w) > 3][:6]
        text = "What about " + " ".join(words) + "?"
        return Said(text=text, tokens=text.split())

    def _like(self, question, text):
        q = {w.strip("?.,").lower() for w in question.split()}
        return len(q & {w.strip("?.,").lower() for w in text.split()})

    def begins(self, messages, options):
        self.calls += 1
        content = messages[-1]["content"]
        q = content.split("Question: ", 1)[1].splitlines()[0]
        rows = [r.partition(". ")[2] for r in content.splitlines() if r.partition(". ")[0].isdigit()]
        like = [self._like(q, r) for r in rows]
        w = [0.05] + [0.9 if x == max(like) and x >= 5 else 0.01 for x in like]
        return [x / sum(w) for x in w][:len(options)]

    def yes(self, messages):
        self.calls += 1
        content = messages[-1]["content"]
        assert ANSWERS in content
        q = content.split("Question: ", 1)[1].splitlines()[0]
        return 0.97 if self._like(q, content.split("\n")[1]) >= 5 else 0.04

    def cost(self):
        return {"calls": self.calls}


NOUNS = "ferry market bakery quarry chapel orchard tannery foundry granary harbour windmill brewery".split()
NAMES = "Ada Bram Cleo Dov Esme Finn Greta Hale Ines Jory Kasia Lorn".split()


def article(title, n=6):
    """Paragraphs that share nothing but small words, so one sentence can be told from another."""
    j = int(title[1:])
    paras = []
    for i in range(n):
        noun, name = NOUNS[(i + 2 * j) % 12], NAMES[(i + 5 * j) % 12]
        paras.append({"context": (
            f"The {title} {noun} opens beside {name}{i}{j} wharf every {noun}day{i} morning sharply. "
            f"Old {name}{j}{i} Vale{i} keeps {title} {noun}{i} ledgers under seven brass {name}locks{j}. "
            f"A short one."), "qas": [
            {"id": f"{title}-{i}-{k}", "question": "q?", "is_impossible": bool(k % 2),
             "answers": [{"text": "x", "answer_start": 0}], "plausible_answers": []} for k in range(4)]})
    return {"title": title, "paragraphs": paras}


DATA = {"data": [article(f"T{j}") for j in range(6)]}


def test_it_makes_a_question_from_a_sentence_and_knows_the_right_place_without_being_told():
    res = own.run_shard(Maker(), DATA, "s", 0, n_articles=3, per_article=4, log=lambda s: None)
    rows = res["rows"]
    here = [r for r in rows if r["kind"] == "can"]
    gone = [r for r in rows if r["kind"] == "gone"]
    assert len(here) == len(gone) == 12 and all(r["q"].endswith("?") for r in here)
    for r in here:
        assert r["made_from"] in sentences(next(p["context"] for a in DATA["data"] for i, p in
                                                enumerate(a["paragraphs"]) if f"{a['title']}#{i}" == r["source"]))
        assert len(r["made_from"].split()) >= own.LEAST and r["words_taken"] >= 3
    for r in gone:                                              # the page it came from is not looked at
        assert all(p["source"] != r["source"] and not p["own"] and p["at"] is None for p in r["pages"])
    twins = [r for r in rows if r["kind"] == "twin"]
    assert len(twins) == 12 and all(r["q"].endswith("Zennor?") and r["twin_of"] != r["q"] for r in twins)
    assert all(not p["own"] and p["at"] is None for r in twins for p in r["pages"])     # no place is right
    assert any(p["source"] == r["source"] for r in twins for p in r["pages"])          # its page is a near twin
    # on its own page, yes was asked at the sentence it was made from, whatever was picked
    own_pages = [p for r in here for p in r["pages"] if p["own"]]
    assert own_pages and all(str(p["at"]) in p["yes"] for p in own_pages)


def test_a_unit_is_drawn_from_what_it_made_and_tried_on_other_rows():
    parts = [own.run_shard(Maker(), DATA, "s", k, n_articles=3, per_article=6, log=lambda s: None)
             for k in (0, 1)]
    rows = [dict(r, shard=s["shard"]) for s in parts for r in s["rows"]]
    t = own.tally(rows, marked=rows)
    assert t["questions_made"] == 36 and t["no_question_written"] == 0
    assert t["its_page_was_looked_at"] > 20
    unit = t["units_drawn_on_what_it_made"]["words+point"]
    assert unit["tare"]["keys"][0] == "yes" and unit["tare"]["weights"][0] > 0
    tried = t["on_questions_people_wrote"]["words+point"]["its_own_unit"]
    assert tried["orders_right_above_wrong"] > 0.8          # its twins fool the stand-in, as they should
    # the stand-in says yes to right places and to some that are only like them: the unit drawn
    # from that makes its yes worth what it was right, and no more
    from wake.odds import chance, real
    from gates import point as _point
    seen = [(n, ok) for n, ok, _ in _point.witnessed([r for r in rows if r["kind"] != "none"], "words+point")]
    firm = [ok for n, ok in seen if n.get("yes", 0) > 0.9]
    assert abs(chance(real({"yes": 0.97}, unit["tare"])) - sum(firm) / len(firm)) < 0.04
    at = tried["vouched_at_a_chance_of"]["0.9"]
    assert at["pages"] == at["right"] + at["wrong"]
    assert tried["right"] == 36 and tried["bits_lost_a_page"] < tried["knowing_only_the_rate"]
    assert t["twins_made"] == 36 and set(t["units_drawn_without_the_twins"]) == set(t["units_drawn_on_what_it_made"])


def test_a_sentence_with_no_question_written_is_set_aside():
    class Mute(Maker):
        def expect(self, messages, max_tokens=24, others=True):
            return Said(text="", tokens=[])
    res = own.run_shard(Mute(), DATA, "s", 0, n_articles=2, per_article=2, log=lambda s: None)
    assert all(r["kind"] == "none" for r in res["rows"]) and len(res["rows"]) == 4
    assert point.tares(res["rows"]) == {}


def test_the_question_is_found_in_whatever_was_written_around_it():
    q = own.question_in
    assert q("What is the height of Harkness Tower?") == "What is the height of Harkness Tower?"
    assert q("This passage answers the question:\n**What are the seasonal rhythms of reindeer?**") == \
        "What are the seasonal rhythms of reindeer?"
    assert q('The question that this passage answers is: "Is there a strong association?" Yes.') == \
        "Is there a strong association?"
    assert q("Question: Who built the ferry? It was Ada.") == "Who built the ferry?"
    assert q("At 8:05, when does it leave?") == "At 8:05, when does it leave?"       # a colon inside is kept
    assert q("No question here.") == "" and q("") == ""
