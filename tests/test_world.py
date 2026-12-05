import os

from wake.world import World, split_passages


def normalize(text):
    return " ".join(text.split())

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


def test_every_source_has_a_stamp_that_changes_when_its_text_does():
    w = World()
    w.add_text("ferry.txt", "The ferry leaves at 7:40 each morning.")
    first = w.stamp("ferry.txt")
    w.add_text("ferry.txt", "The ferry leaves at 7:40 each morning.")
    assert w.stamp("ferry.txt") == first                      # same text, same stamp
    w.add_text("ferry.txt", "The ferry leaves at 8:05 each morning.")
    assert w.stamp("ferry.txt") not in (first, None, "")
    assert [p.text for p in w.passages] == ["The ferry leaves at 8:05 each morning."]
    assert w.stamp("other.txt") is None                       # never had it: no say
    w.remove("ferry.txt")
    assert w.stamp("ferry.txt") == ""                         # it was here and is gone


def test_where_to_look_puts_the_places_it_read_before_first():
    w = World()
    w.add_text("ferry.txt", "The ferry leaves at 7:40 each morning.")
    w.add_text("paint.txt", "The ferry was painted green in May.")
    w.add_text("mill.txt", "The mill closed in 1987.")
    assert [p.source for p in w.pages("When does the ferry leave?", most=2)] == \
        ["ferry.txt", "paint.txt"]
    assert [p.source for p in w.pages("When does the ferry leave?", first=["mill.txt"],
                                      most=2)] == ["mill.txt", "ferry.txt"]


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
    assert w.passages and "8:05" in w.search("ferry")[0][0].text
    b.unlink()
    (d / "c.txt").write_text("A new note about the weir.", encoding="utf-8")
    assert w.refresh() == 2                                           # one gone, one new
    assert w.stamp("b.txt") == ""
    assert w.search("weir")[0][0].source == "c.txt"
    path = os.path.join(tmp_path, "state", "world.jsonl")
    w.save(path)
    w2 = World.load(path)
    assert w2.roots == w.roots and w2.refresh() == 0                  # it remembers where it read
    assert w2.stamps == w.stamps and w2.stamp("b.txt") == ""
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
    stamp = w.stamp("a.txt")
    (d / "a.txt").unlink()
    d.rmdir()
    assert w.refresh() == 0 and len(w.passages) == 1 and w.stamp("a.txt") == stamp
