from wake import cli
from wake.loop import Result
from wake.labels import Span, MET, EXPECTED


def test_add_status_present_without_a_model(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("WAKE_HOME", str(tmp_path / "home"))
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "a.txt").write_text("The ferry leaves at 8:05 each morning.", encoding="utf-8")
    assert cli.main(["add", str(docs)]) == 0
    assert cli.main(["status"]) == 0
    assert cli.main(["present"]) == 0
    out = capsys.readouterr().out
    assert "Added 1 passages" in out and "world    1 passages" in out and "Nothing kept yet." in out


def test_ask_without_a_model_explains_itself(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("WAKE_HOME", str(tmp_path / "home"))
    monkeypatch.delenv("WAKE_MODEL", raising=False)
    assert cli.main(["ask", "anything"]) == 2
    assert "model file" in capsys.readouterr().err


def test_render_shows_labels_and_sources():
    r = Result(question="q", expected="At 7:40.", answer="x", surprise_bits=6.0)
    r.sources = {"1": {"name": "timetable.txt", "text": "t", "kind": "world"}}
    r.spans = [Span('"leaves at 8:05"', MET, ["1"], "The ferry leaves at 8:05 each morning."),
               Span(" It is always late.", EXPECTED)]
    text = cli.render(r, color=False)
    assert "Expected (before looking): At 7:40." in text
    assert 'Met: "The ferry leaves at 8:05 each morning."  (timetable.txt)' in text
    assert "Expected, unverified: It is always late." in text
    assert "+6.0 bits" in text


def test_render_shows_what_was_held_what_changed_and_the_warrant():
    from wake.labels import KEPT
    r = Result(question="q", expected="At 8:05.", bare="At 7:40.", answer="x")
    r.held = [{"kind": "kept", "id": "b2", "text": "The ferry leaves at 8:05.",
               "name": "timetable.txt", "relevance_bits": 9.0}]
    r.events = [{"type": "source_retracted", "item": "b2", "text": "The ferry leaves at 8:05.",
                 "sources": ["notice.txt"], "retracted": ["timetable.txt"]}]
    r.sources = {"K1": {"name": "notice.txt", "text": "t", "kind": "kept"}}
    r.spans = [Span('"leaves at 8:05"', KEPT, ["K1"], "The ferry leaves at 8:05.")]
    r.warrant = {"supports": [{"quote": "The ferry leaves at 8:05.", "label": KEPT,
                               "sources": ["notice.txt"], "standing": "kept; its source still says it",
                               "relevance_bits": 9.0, "on_point": True}],
                 "warranted": True, "independent_sources": 1}
    text = cli.render(r, color=False)
    assert "Expected (before looking): At 8:05." in text
    assert "formed with 1 kept sentence in view" in text and "At 7:40." in text
    assert 'Kept: "The ferry leaves at 8:05."  (notice.txt)' in text
    assert "One source no longer says it, but other support stands for" in text
    assert "Warrant: backed by 1 source." in text
    assert "rests on what was kept" in text


def test_render_says_when_a_shown_sentence_does_not_answer_the_question():
    r = Result(question="q", expected="At 7:40.", answer="x", surprise_bits=6.0)
    r.sources = {"1": {"name": "mill.txt", "text": "t", "kind": "world"}}
    r.spans = [Span('"x"', MET, ["1"], "The mill is now a library.")]
    r.warrant = {"supports": [{"quote": "The mill is now a library.", "label": MET,
                               "sources": ["mill.txt"], "standing": "met now",
                               "relevance_bits": 0.0, "on_point": False}],
                 "warranted": False, "independent_sources": 0}
    text = cli.render(r, color=False)
    assert "[in the record, but it does not answer the question]" in text
    assert "Warrant: none." in text
