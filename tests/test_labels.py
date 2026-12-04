from wake.labels import label, MET, KEPT, EXPECTED, ABSTAIN, GLUE, verified

SRC = {"1": "The ferry to Harrow's Ford leaves at 7:40 each morning.\nIt does not run on Sundays."}


def labels(spans):
    return [s.label for s in spans if s.label != GLUE]


def test_verbatim_quote_is_met():
    spans = label('"The ferry to Harrow\'s Ford leaves at 7:40 each morning." [1]', SRC)
    assert labels(spans) == [MET]
    assert spans[0].sources == ["1"]


def test_paraphrase_is_expected():
    spans = label("The ferry leaves at twenty to eight.", SRC)
    assert labels(spans) == [EXPECTED]


def test_fabricated_quote_is_flagged_not_met():
    spans = label('"The ferry leaves at 9:15 each evening." [1]', SRC)
    assert labels(spans) == [EXPECTED]
    assert spans[0].claimed_quote is True
    assert verified(spans) == []


def test_curly_quotes_and_whitespace_still_match():
    spans = label("“It does   not run\non Sundays” [1]", SRC)
    assert labels(spans) == [MET]


def test_one_changed_word_breaks_the_match():
    spans = label('"It does not run on Mondays." [1]', SRC)
    assert labels(spans) == [EXPECTED]


def test_short_quote_does_not_count():
    spans = label('The answer is "7:40" [1].', SRC)
    assert MET not in labels(spans)


def test_words_outside_the_quote_stay_expected():
    spans = label('The boat is always late. "It does not run on Sundays." [1]', SRC)
    assert labels(spans) == [EXPECTED, MET]


def test_abstain():
    assert labels(label("Not in the record.", SRC)) == [ABSTAIN]
    assert labels(label("I don't know.", SRC)) == [ABSTAIN]


def test_kept_label_when_only_the_present_holds_it():
    kept = {"K1": "The ferry was moved to 8:05 in March."}
    spans = label('"The ferry was moved to 8:05 in March." [K1]', SRC, kept)
    assert labels(spans) == [KEPT]
    assert spans[0].sources == ["K1"]


def test_quote_may_start_mid_sentence_and_drop_the_final_stop():
    spans = label('"it does not run on Sundays" [1]', SRC)
    assert labels(spans) == [MET]
