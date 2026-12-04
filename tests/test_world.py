import os

from wake.labels import normalize
from wake.world import World, split_passages

TEXT = """Harrow's Ford is a river town of about nine hundred people.

The ferry to Harrow's Ford leaves at 7:40 each morning. It does not run on Sundays.

The mill closed in 1987 and is now a library. The library opens at ten.
"""


def test_passages_are_word_for_word():
    for piece in split_passages(TEXT):
        assert normalize(piece) in normalize(TEXT)


def test_long_paragraph_is_cut_at_sentence_ends():
    long = " ".join(f"Sentence number {i} is here." for i in range(120))
    pieces = split_passages(long)
    assert len(pieces) > 1
    assert all(len(p.split()) <= 180 for p in pieces)
    assert normalize(" ".join(pieces)) == normalize(long)


def test_search_puts_the_right_passage_first():
    w = World()
    w.add_text("town.txt", "Harrow's Ford is a river town of about nine hundred people.")
    w.add_text("ferry.txt", "The ferry leaves at 7:40 each morning. It does not run on Sundays.")
    w.add_text("mill.txt", "The mill closed in 1987 and is now a library.")
    hits = w.search("When does the ferry leave?", k=2)
    assert hits[0][0].source == "ferry.txt"


def test_search_on_empty_world_is_empty():
    assert World().search("anything") == []
    w = World()
    w.add_text("a.txt", "Alpha beta gamma.")
    assert w.search("zzz qqq") == []


def test_folder_roundtrip(tmp_path):
    d = tmp_path / "docs"
    d.mkdir()
    (d / "a.txt").write_text("The ferry leaves at 7:40 each morning.", encoding="utf-8")
    (d / "b.md").write_text("The mill is now a library.", encoding="utf-8")
    (d / "c.bin").write_bytes(b"\x00\x01")
    w = World()
    assert w.add_folder(str(d)) == 2
    assert w.add_folder(str(d)) == 0          # adding twice changes nothing
    path = os.path.join(tmp_path, "state", "world.jsonl")
    w.save(path)
    w2 = World.load(path)
    assert [p.text for p in w2.passages] == [p.text for p in w.passages]
    assert w2.search("mill library")[0][0].source == "b.md"
