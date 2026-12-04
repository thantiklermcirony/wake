from wake.labels import label, MET, KEPT, EXPECTED, ABSTAIN, GLUE, verified

FERRY = "The ferry to Harrow's Ford leaves at 7:40 each morning."
SUNDAY = "It does not run on Sundays."
SRC = {"1": FERRY + "\n" + SUNDAY}


def labels(spans):
    return [s.label for s in spans if s.label != GLUE]


def test_verbatim_quote_is_met():
    spans = label('"The ferry to Harrow\'s Ford leaves at 7:40 each morning." [1]', SRC)
    assert labels(spans) == [MET]
    assert spans[0].sources == ["1"] and spans[0].quote == FERRY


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
    assert labels(spans) == [MET] and spans[0].quote == SUNDAY


def test_one_changed_word_inside_quote_marks_breaks_the_match():
    spans = label('"It does not run on Mondays." [1]', SRC)
    assert labels(spans) == [EXPECTED] and spans[0].claimed_quote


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


def test_a_fragment_in_quote_marks_is_shown_as_the_whole_source_sentence():
    spans = label('"leaves at 7:40 each morning" [1]', SRC)
    assert labels(spans) == [MET]
    assert spans[0].quote == FERRY                  # copied from the source, not from the model


def test_a_sentence_copied_without_quote_marks_is_still_met():
    spans = label("The ferry to Harrow's Ford leaves at 7:40 each morning [1].", SRC)
    assert labels(spans) == [MET] and spans[0].quote == FERRY


def test_only_the_copied_run_points_and_the_rest_stays_expected():
    spans = label("I believe the ferry to Harrow's Ford leaves at 7:40 each morning and it is always late.", SRC)
    assert labels(spans) == [EXPECTED, MET, EXPECTED]
    assert spans[1].quote == FERRY


def test_four_shared_words_are_not_enough_outside_quote_marks():
    spans = label("People say it does not run at night.", SRC)        # "it does not run"
    assert labels(spans) == [EXPECTED]


def test_a_wrong_ending_shows_what_the_record_really_says():
    spans = label("It does not run on Mondays in winter at all.", SRC)
    assert labels(spans) == [MET, EXPECTED]
    assert spans[0].quote == SUNDAY                 # the record's sentence, in full
    assert "Mondays" in spans[1].text               # the model's ending stays unverified


def test_punctuation_and_case_do_not_break_a_run():
    spans = label("the ferry to harrow's ford, leaves at 7:40 each morning", SRC)
    assert labels(spans) == [MET]


def test_a_run_found_only_in_the_present_is_kept():
    kept = {"K1": "The ferry was moved to 8:05 in March."}
    spans = label("The ferry was moved to 8:05 in March.", SRC, kept)
    assert labels(spans) == [KEPT]


def test_two_pointers_at_one_sentence_are_shown_once():
    spans = label('"The ferry to Harrow\'s Ford" [1] "leaves at 7:40 each morning" [1]', SRC)
    assert labels(spans) == [MET]


def test_a_dropped_negation_cannot_hide():
    src = {"1": "It is not true that the ferry runs on Sundays in summer."}
    spans = label("The ferry runs on Sundays in summer.", src)
    assert labels(spans) == [MET]
    assert spans[0].quote.startswith("It is not true that")
