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


def test_the_record_can_be_asked_whether_it_still_says_something():
    w = World()
    w.add_text("ferry.txt", "The ferry leaves at 7:40 each morning. It does not run on Sundays.")
    assert w.says("ferry.txt", "the ferry leaves at 7:40 each morning") is True
    assert w.says("ferry.txt", "The ferry leaves at 8:05 each morning.") is False
    assert w.says("ferry.txt", "ferry leaves at 7:4") is False        # whole words only
    assert w.says("other.txt", "anything") is None                    # not at hand: no say


def test_adding_the_same_source_again_replaces_it():
    w = World()
    w.add_text("ferry.txt", "The ferry leaves at 7:40 each morning.")
    w.add_text("ferry.txt", "The ferry leaves at 8:05 each morning.")
    assert [p.text for p in w.passages] == ["The ferry leaves at 8:05 each morning."]
    assert w.says("ferry.txt", "The ferry leaves at 7:40 each morning.") is False


def test_a_changed_file_is_read_again(tmp_path):
    d = tmp_path / "docs"
    d.mkdir()
    a, b = d / "a.txt", d / "b.txt"
    a.write_text("The ferry leaves at 7:40 each morning.", encoding="utf-8")
    b.write_text("The mill is now a library.", encoding="utf-8")
    w = World()
    w.add_folder(str(d))
    assert w.refresh() == 0
    st = os.stat(a)
    a.write_text("The ferry leaves at 8:05 each morning.", encoding="utf-8")   # same length
    os.utime(a, ns=(st.st_atime_ns, st.st_mtime_ns + 2_000_000_000))
    assert w.refresh() == 1
    assert w.says("a.txt", "The ferry leaves at 8:05 each morning.") is True
    assert w.says("a.txt", "The ferry leaves at 7:40 each morning.") is False
    b.unlink()
    (d / "c.txt").write_text("A new note about the weir.", encoding="utf-8")
    assert w.refresh() == 2                                           # one gone, one new
    assert w.says("b.txt", "The mill is now a library.") is None
    assert w.search("weir")[0][0].source == "c.txt"
    path = os.path.join(tmp_path, "state", "world.jsonl")
    w.save(path)
    w2 = World.load(path)
    assert w2.roots == w.roots and w2.refresh() == 0                  # it remembers where it read
    c = d / "c.txt"
    st = os.stat(c)
    c.write_text("A new note about the lock.", encoding="utf-8")
    os.utime(c, ns=(st.st_atime_ns, st.st_mtime_ns + 2_000_000_000))
    assert w2.refresh() == 1 and w2.search("lock")[0][0].source == "c.txt"


def test_a_folder_that_is_away_changes_nothing(tmp_path):
    d = tmp_path / "docs"
    d.mkdir()
    (d / "a.txt").write_text("The ferry leaves at 7:40 each morning.", encoding="utf-8")
    w = World()
    w.add_folder(str(d))
    (d / "a.txt").unlink()
    d.rmdir()
    assert w.refresh() == 0 and len(w.passages) == 1
