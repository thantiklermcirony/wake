from wake import Present


def filled(room=1500):
    p = Present(room=room)
    p.keep("When does the ferry leave?", "8:05", "ferry.txt", "s1", bits=12.0, now=1000.0)
    p.keep("Who runs the ferry?", "Ada Marsh", "ferry.txt", "s1", bits=6.0, now=1000.0)
    p.keep("How many people work at the mill?", "8", "mill.txt", "s2", bits=9.0, now=1000.0)
    return p


def test_it_reads_as_the_minds_own_notes():
    assert filled().text() == ("- When does the ferry leave? 8:05\n"
                               "- Who runs the ferry? Ada Marsh\n"
                               "- How many people work at the mill? 8")


def test_the_same_question_has_one_answer():
    p = filled()
    p.keep("When does the ferry leave?", "9:40", "ferry.txt", "s3", bits=10.0, now=2000.0)
    assert len(p.lines) == 3 and p.lines[0].a == "9:40" and p.lines[0].where == {"ferry.txt": "s3"}


def test_the_line_it_spoke_from_holds_what_its_answer_adds_to_the_question():
    p = filled()
    assert p.leaned("At what time does the ferry go?", "8:05 AM").a == "8:05"
    assert p.leaned("At what time does the ferry go?", "9:00") is None       # another answer
    # a whole sentence about something else still came from the line with the name in it
    assert p.leaned("Who runs the mill?", "Ada Marsh runs the mill").q == "Who runs the ferry?"
    # the same value by chance is still a line it may be speaking from; the loop checks it
    spider = p.leaned("How many legs does a spider have?", "8")
    assert spider.q.endswith("mill?") and p.leaned("How many legs?", "8", skip=[spider]) is None


def test_a_line_for_this_very_question_comes_first():
    p = filled()
    p.keep("Who paints the ferry?", "Ada Marsh", "paint.txt", "s9", bits=5.0, now=3000.0)
    assert p.leaned("Who runs the ferry?", "Ada Marsh").q == "Who runs the ferry?"


def test_when_full_it_lets_go_of_what_would_be_missed_least():
    p = filled(room=70)
    gone = p.fit(now=1000.0)
    assert [x.a for x in gone] == ["Ada Marsh", "8"] and p.size() <= 70
    assert [x.a for x in p.lines] == ["8:05"]


def test_what_goes_unused_fades_and_what_is_used_does_not():
    p = filled(room=70)
    p.lines[1].last = 1000.0 + 90 * 86400            # the weakest line was used lately
    gone = p.fit(now=1000.0 + 90 * 86400)
    assert [x.a for x in gone] == ["8"] and [x.a for x in p.lines] == ["8:05", "Ada Marsh"]


def test_it_is_one_plain_file_that_comes_back_the_same(tmp_path):
    path = str(tmp_path / "present.jsonl")
    p = Present(path)
    p.keep("When does the ferry leave?", "8:05", "ferry.txt", "s1", bits=12.0, now=1000.0)
    p.save()
    again = Present(path)
    assert again.lines == p.lines and again.text() == p.text()
    assert open(path, encoding="utf-8").read().count("\n") == 1
