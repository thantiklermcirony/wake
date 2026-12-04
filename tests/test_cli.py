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
