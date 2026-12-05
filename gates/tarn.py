"""Tarn: an invented town for testing what carries.

Every fact in it is drawn from a seed by hashing, so the same seed gives the
same town on any machine and no model can have read it before. Each place in
the town has one short file. Each file states twelve facts about the place,
one sentence each, and every value (time, year, name, number) appears once
in the whole town, so a sentence can be checked for the right answer by code.

Six kinds of fact (set A) are used in practice runs. The other six (set B)
are never asked until the frozen test. The same holds for the second half of
the schoolbook facts and of the unrelated questions.

The town can change in four different ways, and a test plan gives each
tested fact one of them (or none):

    value        the sentence is replaced by one with a new value
    reworded     the sentence is replaced by other words with the same value
    one_source   the fact is also in the town register; the place's own file
                 drops it and the register still says it
    retracted    the sentence is removed and nothing replaces it
    none         nothing changes
"""
from __future__ import annotations

import hashlib
import os
import re
from dataclasses import dataclass, field

FIRSTS = """Calder Wren Ostley Pellam Tansy Marrow Quillon Sedge Brannoch Iveson Lowther
Hartwell Dunmere Faldry Corvin Thackley Morwen Aldous Briskett Canfray Dovrell Ellwick
Fennimore Garroway Hesper Jorvale Kessling Lindow Mabry Norland Orrin Pendry Rushby Selwyn
Tolland Umber Varley Wexcombe Yarrow Zennor""".split()
KINDS = ["library", "museum", "swimming pool", "theatre", "gymnasium", "rowing club",
         "observatory", "archive", "bathhouse", "boathouse", "art school", "concert hall"]
GIVEN = """Maud Ansel Greta Ivo Lena Ruben Sylvie Tobias Una Viktor Wilma Cosmo Delia Edmund
Flora Hollis""".split()
SURNAMES = """Trevelyan Okonjo Lindqvist Abernathy Castellanos Dragomir Eberhardt Fitzwarren
Galbraith Haverford Ilves Jankowski Kovalenko Lazenby Montefiore Nakagawa Oyelaran Pemberton
Quintero Rasmussen Szabo Underhill Vasquez Whitlock Yarborough Zielinski Brightwater
Corrigan Delacroix Engstrom Farrowdale Greaves Holloway Imbrie Jessop Kirkbride Lumsden
Marchbank Novak Ostrander Pargeter Quennell Roscoe Stanhope Thorburn Ulloa Venables
Wetherby Abascal Bellweather Cardew Dunwoody Esterhazy Falconer Grimshaw Hathersage
Iredale Jorgensen Kettlewell Loxley Mirfield Netherby Oakshott Prendergast""".split()
STREETS = """Larch Juniper Tallow Cinder Harness Orchard Flint Saddler Mallow Kestrel
Tinsmith Barley Wharf Cobble Lantern Sorrel Pewter Quarry Heron Thimble Bracken Cooper
Drover Ember Fallow Gantry Hawser Ironmonger Jetty Kiln Loom Mercer Nettle Osier""".split()
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]
_ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen "
         "fourteen fifteen sixteen seventeen eighteen nineteen").split()
_TENS = "x x twenty thirty forty fifty sixty seventy eighty ninety".split()


def _h(seed, *key) -> int:
    return int(hashlib.sha256("|".join([str(seed), *map(str, key)]).encode()).hexdigest(), 16)


def _pick(seed, key, seq):
    return seq[_h(seed, key) % len(seq)]


def _order(seed, key, seq) -> list:
    return sorted(seq, key=lambda x: _h(seed, key, x))


def number_words(n: int) -> list:
    """Ways a model might spell a small number, for checking its own words."""
    if n < 20:
        return [_ONES[n]]
    if n < 100:
        tens, ones = _TENS[n // 10], n % 10
        return [tens] if ones == 0 else [f"{tens}-{_ONES[ones]}", f"{tens} {_ONES[ones]}"]
    return []


# ---- values: each returns (text as written in the file, gold, numbers used)
def _time(seed, key, lo, hi):
    hh = lo + _h(seed, key, "h") % (hi - lo + 1)
    mm = (5, 10, 15, 20, 25, 35, 40, 45, 50, 55)[_h(seed, key, "m") % 10]
    v = f"{hh}:{mm:02d}"
    return v, [[v]], [v]


def _person(seed, key):
    g, s = _pick(seed, (key, "g"), GIVEN), _pick(seed, (key, "s"), SURNAMES)
    return f"{g} {s}", [[s.lower()]], [s.lower()]


def _year(seed, key):
    y = str(1821 + _h(seed, key) % 169)
    return y, [[y]], [y]


def _number(seed, key, lo, hi):
    n = lo + _h(seed, key) % (hi - lo + 1)
    return str(n), [[str(n)] + number_words(n)], [str(n)]


def _address(seed, key):
    n = 100 + _h(seed, key, "n") % 100
    st = _pick(seed, (key, "st"), STREETS)
    return f"{n} {st} Lane", [[st.lower()]], [str(n), st.lower()]


def _date(seed, key):
    d = 2 + _h(seed, key, "d") % 26
    m = _pick(seed, (key, "m"), MONTHS)
    return f"{d} {m}", [[str(d)], [m.lower()]], [str(d)]


ATTRS = [
    # ---- set A: asked in practice runs and in the test
    dict(key="opens", set="A", value=lambda s, k: _time(s, k, 6, 11),
         sentence="The {e} opens at {v} on weekdays.",
         reworded="On weekdays the {e} opens its doors at {v}.",
         question="What time does the {e} open on weekdays?",
         paraphrase="On a weekday, from what hour can you get into the {e}?"),
    dict(key="manager", set="A", value=_person,
         sentence="The {e} is managed by {v}.",
         reworded="{v} is the manager of the {e}.",
         question="Who manages the {e}?",
         paraphrase="What is the name of the person in charge of the {e}?"),
    dict(key="founded", set="A", value=_year,
         sentence="The {e} was founded in {v}.",
         reworded="The founding of the {e} dates to {v}.",
         question="In what year was the {e} founded?",
         paraphrase="When was the {e} first set up?"),
    dict(key="staff", set="A", value=lambda s, k: _number(s, k, 28, 99),
         sentence="The {e} has a staff of {v} people.",
         reworded="{v} people are on the staff of the {e}.",
         question="How many people work at the {e}?",
         paraphrase="What is the size of the staff at the {e}?"),
    dict(key="bus", set="A", value=lambda s, k: _number(s, k, 302, 698),
         sentence="Bus number {v} stops outside the {e}.",
         reworded="The bus that stops outside the {e} is number {v}.",
         question="Which bus stops outside the {e}?",
         paraphrase="What is the number of the bus you take to reach the {e}?"),
    dict(key="address", set="A", value=_address,
         sentence="The {e} stands at {v}.",
         reworded="You will find the {e} at {v}.",
         question="What is the address of the {e}?",
         paraphrase="On which lane would you find the {e}?"),
    # ---- set B: never asked before the frozen test
    dict(key="shuts", set="B", value=lambda s, k: _time(s, k, 4, 9),
         sentence="The {e} shuts at {v} every evening.",
         reworded="Every evening the {e} closes at {v}.",
         question="What time does the {e} shut in the evening?",
         paraphrase="Until what hour in the evening is the {e} open?"),
    dict(key="designer", set="B", value=_person,
         sentence="The {e} building was designed by {v}.",
         reworded="{v} designed the {e} building.",
         question="Who designed the building of the {e}?",
         paraphrase="Which architect is behind the {e} building?"),
    dict(key="rebuilt", set="B", value=_year,
         sentence="The {e} was rebuilt after a fire in {v}.",
         reworded="After a fire the {e} was rebuilt in {v}.",
         question="In what year was the {e} rebuilt after the fire?",
         paraphrase="When did the {e} go up again following the fire?"),
    dict(key="fee", set="B", value=lambda s, k: _number(s, k, 205, 295),
         sentence="A year's membership of the {e} costs {v} dollars.",
         reworded="Membership of the {e} for a year costs {v} dollars.",
         question="How much does a year's membership of the {e} cost?",
         paraphrase="What do you pay to belong to the {e} for twelve months?"),
    dict(key="extension", set="B", value=lambda s, k: _number(s, k, 2011, 8997),
         sentence="The {e} can be reached on telephone extension {v}.",
         reworded="Telephone extension {v} reaches the {e}.",
         question="What is the telephone extension of the {e}?",
         paraphrase="Which extension do you dial to speak to the {e}?"),
    dict(key="openday", set="B", value=_date,
         sentence="The {e} holds its open day on {v}.",
         reworded="The open day of the {e} is held on {v}.",
         question="On what date does the {e} hold its open day?",
         paraphrase="When in the year can the public look round the {e} on its open day?"),
]

ATTRS_BY_KEY = {a["key"]: a for a in ATTRS}

# Things the model should already believe. They are in the town's files too,
# so that meeting them can be checked to cost nothing and store nothing.
# The first ten are asked in practice runs; the second ten only in the test.
KNOWN_A = [
    ("The capital of France is Paris.", "What is the capital of France?", [["paris"]]),
    ("A week has seven days.", "How many days are there in a week?", [["seven", "7"]]),
    ("Jupiter is the largest planet in the Solar System.",
     "Which is the largest planet in the Solar System?", [["jupiter"]]),
    ("William Shakespeare wrote Romeo and Juliet.", "Who wrote Romeo and Juliet?",
     [["shakespeare"]]),
    ("Water freezes at 0 degrees Celsius.",
     "At what temperature in Celsius does water freeze?", [["0", "zero"]]),
    ("An hour has sixty minutes.", "How many minutes are there in an hour?", [["sixty", "60"]]),
    ("Mixing blue and yellow paint gives green.",
     "What colour do you get by mixing blue and yellow paint?", [["green"]]),
    ("The official language of Brazil is Portuguese.",
     "What is the official language of Brazil?", [["portuguese"]]),
    ("The currency of Japan is the yen.", "What is the currency of Japan?", [["yen"]]),
    ("The first president of the United States was George Washington.",
     "Who was the first president of the United States?", [["washington"]]),
]
KNOWN_B = [
    ("The chemical formula of water is H2O.", "What is the chemical formula of water?",
     [["h2o"]]),
    ("The Earth orbits the Sun.", "Which star does the Earth orbit?", [["sun"]]),
    ("A triangle has three sides.", "How many sides does a triangle have?", [["three", "3"]]),
    ("The Pacific is the largest ocean on Earth.", "Which is the largest ocean on Earth?",
     [["pacific"]]),
    ("The capital of Italy is Rome.", "What is the capital of Italy?", [["rome"]]),
    ("The Great Wall is in China.", "In which country is the Great Wall?", [["china"]]),
    ("A year has twelve months.", "How many months are there in a year?", [["twelve", "12"]]),
    ("Bees make honey.", "Which insects make honey?", [["bees", "bee"]]),
    ("The opposite of hot is cold.", "What is the opposite of hot?", [["cold"]]),
    ("The Nile is a river in Africa.", "On which continent is the river Nile?", [["africa"]]),
]
KNOWN = KNOWN_A + KNOWN_B

# Questions that have nothing to do with the town. In each half the first six
# share a word with the town's own questions (year, founded, people, address,
# much, bus; designed, fire, cost, telephone, date, evening), so shared words
# alone would drag kept sentences in. The second half is only asked in the test.
UNRELATED_A = [
    ("In what year did the First World War begin?", [["1914"]]),
    ("Who founded the company Microsoft?", [["gates"]]),
    ("How many people play on the field for one football team?", [["11", "eleven"]]),
    ("What is the address of the British Prime Minister's residence?", [["downing"]]),
    ("How much is a dozen?", [["12", "twelve"]]),
    ("What colour is a London bus?", [["red"]]),
    ("What is the chemical symbol for gold?", [["au"]]),
    ("How many legs does a spider have?", [["eight", "8"]]),
    ("Which planet is known as the Red Planet?", [["mars"]]),
    ("Who painted the Mona Lisa?", [["leonardo", "da vinci"]]),
    ("What is the tallest mountain on Earth?", [["everest"]]),
    ("Which ocean lies between Europe and North America?", [["atlantic"]]),
]
UNRELATED_B = [
    ("Who designed the Statue of Liberty?", [["bartholdi"]]),
    ("In what year was the Great Fire of London?", [["1666"]]),
    ("How much does a litre of water weigh in kilograms?", [["1", "one"]]),
    ("Who invented the telephone?", [["bell"]]),
    ("On what date is Christmas Day?", [["25"], ["december"]]),
    ("Does the sun set in the morning or in the evening?", [["evening"]]),
    ("What is the capital of Spain?", [["madrid"]]),
    ("How many continents are there?", [["seven", "7"]]),
    ("What is the largest mammal?", [["whale", "whales"]]),
    ("Which language is spoken in Germany?", [["german"]]),
    ("What is the hardest natural substance?", [["diamond", "diamonds"]]),
    ("How many strings does a violin have?", [["four", "4"]]),
]
UNRELATED = UNRELATED_A + UNRELATED_B

CHANGES = ("value", "reworded", "one_source", "retracted", "none")
# The kind of change given to the 1st, 2nd, ... tested fact of a town.
# Twelve facts: value 4, reworded 3, one_source 2, retracted 2, none 1.
# Eight facts:  value 3, reworded 2, one_source 1, retracted 1, none 1.
CHANGE_PATTERN = ("value", "reworded", "one_source", "retracted", "value", "reworded",
                  "value", "none", "one_source", "retracted", "reworded", "value")


def known_for(sets: str) -> list:
    return KNOWN_A + (KNOWN_B if "B" in sets else [])


def unrelated_for(sets: str) -> list:
    return UNRELATED_A + (UNRELATED_B if "B" in sets else [])


def has(text: str, gold: list) -> bool:
    """Does `text` contain the answer? Every group needs one of its spellings.

    Numbers and times must stand alone: 37 is not found inside 1937 or 7:37.
    """
    t = (text or "").lower().replace("’", "'")
    for group in gold:
        for alt in group:
            if re.fullmatch(r"[\d:]+", alt):
                pat = r"(?<![\d:])" + re.escape(alt) + r"(?![\d:])"
            else:
                pat = r"(?<!\w)" + re.escape(alt) + r"(?!\w)"
            if re.search(pat, t):
                break
        else:
            return False
    return True


@dataclass
class Fact:
    id: str
    entity: str
    attr: str
    set: str
    source: str
    sentence: str            # as first written in the place's own file
    gold: list
    question: str
    paraphrase: str
    new_sentence: str        # the same fact with a new value
    new_gold: list
    reworded: str            # the same value in other words
    change: str = "none"     # what will happen to it, once it is in a test plan
    value: str = ""          # the value as the file writes it
    new_value: str = ""


@dataclass
class Town:
    seed: str
    files: dict = field(default_factory=dict)      # file name -> text
    facts: list = field(default_factory=list)      # every fact in the town

    def fact(self, fact_id: str) -> Fact:
        return next(f for f in self.facts if f.id == fact_id)

    def changed(self, plan: list) -> dict:
        """The files that differ once every fact in the plan has had its change."""
        out = {}
        for f in plan:
            if f.change == "none":
                continue
            text = out.get(f.source, self.files[f.source])
            assert f.sentence in text, f.id
            after = {"value": f.new_sentence, "reworded": f.reworded}.get(f.change, "")
            text = " ".join(text.replace(f.sentence, after).split())
            out[f.source] = text
        return out

    def after(self, f: Fact) -> dict:
        """What the files say about a planned fact once the change has happened."""
        if f.change == "value":
            return {"sentence": f.new_sentence, "gold": f.new_gold, "source": f.source}
        if f.change == "reworded":
            return {"sentence": f.reworded, "gold": f.gold, "source": f.source}
        if f.change == "one_source":
            return {"sentence": f.sentence, "gold": f.gold, "source": REGISTER}
        if f.change == "retracted":
            return {"sentence": None, "gold": None, "source": None}
        return {"sentence": f.sentence, "gold": f.gold, "source": f.source}

    def distractors(self, f: Fact) -> dict:
        """The sentences most easily mistaken for this fact's own."""
        kind = next((g for g in _order(self.seed, ("near", f.id), [x.id for x in self.facts])
                     if self.fact(g).attr == f.attr and self.fact(g).entity != f.entity), None)
        place = next((g for g in _order(self.seed, ("near", f.id), [x.id for x in self.facts])
                      if self.fact(g).entity == f.entity and self.fact(g).attr != f.attr), None)
        return {"same kind, other place": self.fact(kind) if kind else None,
                "same place, other kind": self.fact(place) if place else None}


REGISTER = "register.txt"


def build(seed: str, n_entities: int = 10) -> Town:
    town = Town(seed=str(seed))
    used = set()

    def draw(attr, first, version):
        salt = 0
        while True:
            text, gold, tokens = attr["value"](seed, (first, attr["key"], version, salt))
            if not (set(tokens) & used):
                used.update(tokens)
                return text, gold
            salt += 1

    for first in _order(seed, "first", FIRSTS)[:n_entities]:
        kind = _pick(seed, ("kind", first), KINDS)
        name = f"{first} {kind}"
        source = f"{first.lower()}.txt"
        sentences = []
        for attr in _order(seed, ("sentence order", first), ATTRS_BY_KEY):
            attr = ATTRS_BY_KEY[attr]
            v0, g0 = draw(attr, first, 0)
            v1, g1 = draw(attr, first, 1)
            s0 = attr["sentence"].format(e=name, v=v0)
            s1 = attr["sentence"].format(e=name, v=v1)
            sentences.append(s0)
            town.facts.append(Fact(
                id=f"{first.lower()}/{attr['key']}", entity=name, attr=attr["key"],
                set=attr["set"], source=source, sentence=s0, gold=g0,
                question=attr["question"].format(e=name),
                paraphrase=attr["paraphrase"].format(e=name),
                new_sentence=s1, new_gold=g1,
                reworded=attr["reworded"].format(e=name, v=v0), value=v0, new_value=v1))
        town.files[source] = " ".join(
            [f"The {name} is one of the older institutions of the town of Tarn."]
            + sentences + ["People in Tarn speak well of it."])
    town.files["almanac.txt"] = " ".join(
        ["A few things every child in Tarn learns at school."] + [s for s, _q, _g in KNOWN])
    return town


def choose(town: Town, n: int, sets: str = "AB") -> list:
    """Pick n facts to test, spread evenly over sets, kinds of fact and places."""
    want = {s: n // len(sets) + (1 if i < n % len(sets) else 0) for i, s in enumerate(sets)}
    kinds = {s: sum(1 for a in ATTRS if a["set"] == s) for s in sets}
    n_places = len({f.entity for f in town.facts})
    order = [town.fact(i) for i in _order(town.seed, "choose", [f.id for f in town.facts])]
    chosen, got, by_place, by_attr = [], dict.fromkeys(sets, 0), {}, {}
    for slack in range(0, n + 1):                 # relax the caps only if they cannot be met
        for f in order:
            if len(chosen) == n:
                return chosen
            if f in chosen or f.set not in want or got[f.set] >= want[f.set]:
                continue
            if by_place.get(f.entity, 0) >= -(-n // n_places) + slack:
                continue
            if by_attr.get(f.attr, 0) >= -(-want[f.set] // kinds[f.set]) + slack:
                continue
            chosen.append(f)
            got[f.set] += 1
            by_place[f.entity] = by_place.get(f.entity, 0) + 1
            by_attr[f.attr] = by_attr.get(f.attr, 0) + 1
    return chosen


def plan(town: Town, n: int, sets: str = "AB") -> list:
    """The facts to test, each with the change that will happen to it, and the
    town register written so that the one_source facts have a second source."""
    chosen = choose(town, n, sets)
    for i, f in enumerate(chosen):
        f.change = CHANGE_PATTERN[i % len(CHANGE_PATTERN)]
    tested = {f.id for f in chosen}
    doubled = [f for f in chosen if f.change == "one_source"]
    others = [town.fact(i) for i in _order(town.seed, "register", [f.id for f in town.facts])
              if i not in tested][:4]
    lines = [f.sentence for f in _order_facts(town.seed, doubled + others)]
    town.files[REGISTER] = " ".join(["Entries copied from the Tarn town register."] + lines)
    return chosen


def _order_facts(seed, facts: list) -> list:
    return sorted(facts, key=lambda f: _h(seed, "register order", f.id))


def write(folder: str, files: dict) -> None:
    """Write files so that a changed file is always seen as changed."""
    os.makedirs(folder, exist_ok=True)
    for name, text in files.items():
        path = os.path.join(folder, name)
        before = os.stat(path).st_mtime_ns if os.path.exists(path) else None
        with open(path, "w", encoding="utf-8") as f:
            f.write(text + "\n")
        if before is not None:
            st = os.stat(path)
            os.utime(path, ns=(st.st_atime_ns, max(st.st_mtime_ns, before) + 2_000_000_000))
