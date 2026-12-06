"""The count of how many witnesses the mind's four numbers are (gates/witnesses.py)."""
import random

from gates.witnesses import broken_bonds, count, leftover, looks_of, missing_number


def test_leftover_is_what_the_sentence_does_not_have():
    assert leftover("Which tram stops at the harbour?", "The number 12 tram stops at the harbour.") == 0.0
    assert leftover("Which regional tram stops at the harbour?", "The number 12 tram stops at the harbour.") == 0.25


def test_a_bond_is_broken_when_the_same_words_stand_apart():
    sentence = "The depot holds 40 trams; the line has 12 stops along the old sea wall."
    assert broken_bonds("Which depot holds 12 trams?", sentence) == 1       # 12 goes with stops there
    assert broken_bonds("Which depot holds 40 trams?", sentence) == 0
    assert broken_bonds("Which depot holds 40 ferries?", sentence) == 0     # a word that is not there breaks nothing


def test_a_number_in_the_question_must_be_in_the_sentence():
    assert missing_number("What opened in 1929?", "The hall opened in 1930.")
    assert not missing_number("What opened in 1930?", "The hall opened in 1930.")
    assert not missing_number("What opened then?", "The hall opened in 1930.")


def _rows(numbers, right):
    """One question a look, each with its four numbers and whether it was read right."""
    return [{"id": str(i), "q": "Which tram stops at the harbour?", "impossible": False, "read_right": [ok],
             "looked": [dict(zip(("sure", "can", "says", "claim_says"), four), sentence="The 12 tram stops at the harbour.",
                             source="p", said="12", others=[["14", 0.1]], chance=0.8 if ok else 0.3,
                             stopped=None if ok else "chance")]}
            for i, (four, ok) in enumerate(zip(numbers, right))]


def test_four_copies_of_one_witness_are_one_witness():
    rnd = random.Random(7)
    right = [rnd.random() < 0.4 for _ in range(300)]
    one = [min(0.99, max(0.01, (0.7 if ok else 0.3) + rnd.uniform(-0.3, 0.3))) for ok in right]
    same = count(looks_of(_rows([[p, p, p, p] for p in one], right)))
    assert same["alike"]["witnesses_in_effect"] == 1.0
    assert abs(same["worth"]["mean_of_four"] - same["worth"]["each_alone"]["sure"]) < 1e-6
    assert abs(same["worth"]["weakest_adds_to_mean"]) < 1e-6        # a veto among copies adds nothing


def test_four_witnesses_who_stand_apart_are_worth_more_than_one():
    rnd = random.Random(11)
    right = [rnd.random() < 0.4 for _ in range(400)]
    four = [[min(0.99, max(0.01, (0.65 if ok else 0.35) + rnd.uniform(-0.3, 0.3))) for _ in range(4)] for ok in right]
    apart = count(looks_of(_rows(four, right)))
    assert apart["alike"]["witnesses_in_effect"] > 2.5
    assert apart["worth"]["mean_of_four"] > 1.5 * max(apart["worth"]["each_alone"].values())
    assert apart["line"]["vouched"]["right"] == sum(right)
