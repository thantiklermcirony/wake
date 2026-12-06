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
    r.said, r.sure = "Sir John Houghton", 0.004                 # a guess it gives almost no chance is not printed
    out = cli.render(r)
    assert out.startswith("I can't tell.   (I only say so at 75%)") and "Houghton" not in out


def test_it_says_when_the_world_changed_and_when_it_spoke_from_what_it_holds():
    r = Answer(question="q", said="9:40", sure=0.9, resolved=True, standard=0.75,
               grounds="read", source="ferry.txt", first="8:05", first_sure=0.97,
               events=[{"type": CHANGED, "q": "q", "was": "8:05", "a": "9:40"}])
    assert "The world has changed: I held 8:05; it is now 9:40." in cli.render(r)
    held = Answer(question="q", said="8:05", sure=0.97, resolved=True, standard=0.75,
                  grounds="present")
    assert "From what I hold. Nothing was read." in cli.render(held)


# ---- which mind answers, and the units that ship with the program
def test_the_units_that_ship_are_the_ones_that_were_measured():
    import json
    import os
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    shipped = json.load(open(os.path.join(root, "wake", "units.json"), encoding="utf-8"))["beliefs"]
    units = json.load(open(os.path.join(root, "gates", "units.json"), encoding="utf-8"))
    tares = json.load(open(os.path.join(root, "gates", "point_tares.json"), encoding="utf-8"))
    assert {e["name"] for e in shipped} >= {"qwen-1.5b", "qwen-0.5b"}
    for e in shipped:
        assert e["unit"] == units[e["name"]]["tare"]
        assert e["holds"] == tares[e["name"] + ".words+point"]["tare"]


def test_a_model_is_matched_to_its_unit_by_its_file_name():
    e = cli.unit_for("/models/Qwen2.5-1.5B-Instruct-Q4_K_M.gguf")
    assert e and e["name"] == "qwen-1.5b" and e["unit"]["keys"] == ["sure", "can", "says", "claim_says"]
    assert cli.unit_for("models/qwen2.5-0.5b-instruct-q4_k_m.gguf")["name"] == "qwen-0.5b"
    assert cli.unit_for("some-other-model.gguf") is None and cli.unit_for(None) is None


def test_which_mind_answers(monkeypatch):
    from wake import Wake, World, Present, Pointer
    from wake.testing import ScriptedBelief
    monkeypatch.delenv("WAKE_MIND", raising=False)
    b, w = ScriptedBelief(), World()
    m, note = cli.mind_for(b, w, Present(), "qwen2.5-1.5b-instruct-q4_k_m.gguf")
    assert type(m) is (Pointer if cli.MIND == "one" else Wake)
    m, note = cli.mind_for(b, w, Present(), "qwen2.5-1.5b-instruct-q4_k_m.gguf", which="one")
    assert type(m) is Pointer and note is None and m.tare["keys"][0] == "sure"
    assert m.point["read"] == "written" and m.point.get("recall") != "written" and m.asker is not None
    m, note = cli.mind_for(b, w, Present(), "unknown.gguf", which="one")
    assert type(m) is Wake and "No unit is on record" in note
    m, note = cli.mind_for(b, w, Present(), "qwen2.5-1.5b-instruct-q4_k_m.gguf", which="lines")
    assert type(m) is Wake and note is None
    monkeypatch.setenv("WAKE_MIND", "one")
    assert type(cli.mind_for(b, w, Present(), "qwen2.5-1.5b-instruct-q4_k_m.gguf")[0]) is Pointer


def test_the_one_mind_lets_go_of_notes_in_its_own_words():
    from wake import World, Present
    from wake.testing import ScriptedBelief
    p = Present()
    p.keep("When does the ferry leave?", "8:05", "ferry.txt", "s1", 9.0, 1000.0)
    p.hold("The mayor is Ada Marsh.", "town.txt", "s1", 5.0, 1000.0, 0.9)
    _m, note = cli.mind_for(ScriptedBelief(), World(), p, "qwen2.5-1.5b-instruct-q4_k_m.gguf", which="one")
    assert [x.sentence for x in p.lines] == ["The mayor is Ada Marsh."] and "Let go of 1 notes" in note


def test_it_says_what_it_spoke_from_when_that_is_a_sentence_or_a_belief_it_checked():
    r = Answer(question="q", said="8:05", sure=0.9, resolved=True, standard=0.75, grounds="present",
               sentence="The ferry leaves at 8:05 each morning.", leaned="The ferry leaves at 8:05 each morning.")
    assert 'From what I hold: "The ferry leaves at 8:05 each morning."' in cli.render(r)
    r = Answer(question="q", said="Paris", sure=0.99, resolved=True, standard=0.75, grounds="belief",
               glance=[{"source": "a.txt", "can": 0.02}, {"source": "b.txt", "can": 0.1}])
    assert "From belief alone. I glanced at a.txt, b.txt: nothing there answers it." in cli.render(r)
    r = Answer(question="q", said="Paris", sure=0.99, resolved=True, standard=0.75, grounds="belief",
               glance=[{"source": "a.txt", "can": 0.9}], source="a.txt", sentence="The capital of France is Paris.")
    assert 'What I believed, and a.txt says the same: "The capital of France is Paris."' in cli.render(r)
    r = Answer(question="q", said="x", sure=0.2, resolved=False, standard=0.75,
               events=[{"type": LET_GO, "q": "", "a": "", "sentence": "The mayor is Ada Marsh.", "why": "to make room"}])
    assert "Let go: The mayor is Ada Marsh.  (to make room)" in cli.render(r)


def test_yes_and_no_are_kept_and_change_what_it_holds(tmp_path, monkeypatch, capsys):
    import json
    import os
    from wake import Present
    from wake.asker import Asker
    home = tmp_path / "home"
    monkeypatch.setenv("WAKE_HOME", str(home))
    os.makedirs(home)
    assert cli.main(["yes"]) == 0 and "nothing I showed you" in capsys.readouterr().out
    last = {"kind": "handed over", "source": "ferry.txt", "sentence": "The ferry leaves at 8:05 each morning.",
            "bits": 0.4, "question": "When does the ferry leave?", "surprise": 9.0, "stamp": "s1"}
    json.dump(last, open(home / "last.json", "w"))
    assert cli.main(["yes"]) == 0
    out = capsys.readouterr().out
    assert "Kept, on your word." in out and "Of 1 sentences I have shown you, you said yes to 1." in out
    p = Present(str(home / "present.jsonl"))
    assert [x.sentence for x in p.lines] == [last["sentence"]] and p.lines[0].where == {"ferry.txt": "s1"}
    assert p.lines[0].asked == {"when does the ferry leave": 0.99}        # asked again, it is settled
    assert not os.path.exists(home / "last.json") and Asker(str(home / "asker.json")).said() == (1, 1)
    # a no to something it had vouched for and kept lets it go
    json.dump(dict(last, kind="vouched", bits=2.5), open(home / "last.json", "w"))
    assert cli.main(["no"]) == 0
    out = capsys.readouterr().out
    assert "Let go." in out and "you said yes to 1" in out and "Of 2 sentences" in out
    assert Present(str(home / "present.jsonl")).lines == []
    a = Asker(str(home / "asker.json"))
    assert a.said() == (1, 2) and a.move < 0.5


def test_setup_fetches_the_model_once_and_ask_then_finds_it(tmp_path, monkeypatch, capsys):
    import os
    monkeypatch.setenv("WAKE_MODELS", str(tmp_path / "shelf"))
    monkeypatch.delenv("WAKE_MODEL", raising=False)
    assert cli.model_path() is None and cli.model_path("given.gguf") == "given.gguf"
    asked = []

    def fetch(url, to):
        asked.append(url)
        with open(to, "wb") as f:
            f.write(b"0" * 60_000_000)
    said = []
    assert cli.setup("qwen-1.5b", fetch=fetch, say=said.append) == 0
    assert asked == ["https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/"
                     "qwen2.5-1.5b-instruct-q4_k_m.gguf"]
    path = cli.model_path()
    assert path and os.path.basename(path) == "qwen2.5-1.5b-instruct-q4_k_m.gguf" and os.path.exists(path)
    assert cli.unit_for(path)["name"] == "qwen-1.5b" and "Ready." in said[-1]
    assert cli.setup("qwen-1.5b", fetch=fetch, say=said.append) == 0 and len(asked) == 1     # not fetched twice
    monkeypatch.setenv("WAKE_MODEL", "/elsewhere/m.gguf")
    assert cli.model_path() == "/elsewhere/m.gguf"                  # what the person names comes first
    assert cli.setup("something-else", say=said.append) == 2 and "I can fetch" in said[-1]

    def broken(url, to):
        raise OSError("no network")
    monkeypatch.setenv("WAKE_MODELS", str(tmp_path / "other"))
    assert cli.setup("qwen-0.5b", fetch=broken, say=said.append) == 1 and "Could not fetch it" in said[-1]
    assert not os.path.exists(tmp_path / "other" / "config.json")
