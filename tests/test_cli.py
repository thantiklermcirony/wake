from wake import cli
from wake.mind import Answer, KEPT, CHANGED, LET_GO


def test_add_status_present_without_a_model(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("WAKE_HOME", str(tmp_path / "home"))
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "a.txt").write_text("The ferry leaves at 8:05 each morning.", encoding="utf-8")
    assert cli.main(["add", str(docs)]) == 0
    assert cli.main(["status"]) == 0
    assert cli.main(["present"]) == 0
    out = capsys.readouterr().out
    assert "Added 1 pages" in out and "world    1 pages" in out and "It holds nothing yet." in out


def test_ask_without_a_model_explains_itself(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("WAKE_HOME", str(tmp_path / "home"))
    monkeypatch.delenv("WAKE_MODEL", raising=False)
    assert cli.main(["ask", "anything"]) == 2
    assert "model file" in capsys.readouterr().err


def test_it_says_what_it_read_where_and_what_it_expected_first():
    r = Answer(question="When does the ferry leave?", said="8:05", sure=0.96, resolved=True,
               standard=0.75, grounds="read", source="ferry.txt", first="9:00", first_sure=0.2,
               looked=[{"source": "ferry.txt"}], bits=19.9,
               events=[{"type": KEPT, "bits": 19.9}], seconds=4.2)
    out = cli.render(r)
    assert out.startswith("8:05   (sure: 96%)")
    assert "Read in ferry.txt." in out and "Before looking I expected: 9:00 (20% sure)." in out
    r.sentence = "The ferry leaves at 8:05 each morning."
    assert 'Read in ferry.txt: "The ferry leaves at 8:05 each morning."' in cli.render(r)
    assert "Kept. It changed my mind by 19.9 bits." in out


def test_it_says_when_it_cannot_tell_and_where_it_looked():
    r = Answer(question="q", said="9:00", sure=0.2, resolved=False, standard=0.75,
               looked=[{"source": "a.txt"}, {"source": "b.txt"}],
               events=[{"type": LET_GO, "q": "q", "a": "8:05", "why": "to make room"}])
    out = cli.render(r)
    assert out.startswith("I can't tell.   (best guess: 9:00, 20% sure; I only say so at 75%)")
    assert "Looked in: a.txt, b.txt." in out and "Let go: q 8:05  (to make room)" in out


def test_it_says_when_the_world_changed_and_when_it_spoke_from_what_it_holds():
    r = Answer(question="q", said="9:40", sure=0.9, resolved=True, standard=0.75,
               grounds="read", source="ferry.txt", first="8:05", first_sure=0.97,
               events=[{"type": CHANGED, "q": "q", "was": "8:05", "a": "9:40"}])
    assert "The world has changed: I held 8:05; it is now 9:40." in cli.render(r)
    held = Answer(question="q", said="8:05", sure=0.97, resolved=True, standard=0.75,
                  grounds="present")
    assert "From what I hold. Nothing was read." in cli.render(held)
