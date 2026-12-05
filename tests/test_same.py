from wake import same
from wake.belief import Said


def test_more_words_around_the_same_answer_say_the_same():
    assert same("11:55", "11:55 AM")
    assert same("Bus 512", "512") and same("512", "Number 512.")
    assert same("Paris", "The capital of France is Paris.")
    assert same("Seven", "7") and same("7 days", "seven")
    assert same("1,000", "1000")


def test_a_different_answer_does_not():
    assert not same("1914", "1915")
    assert not same("12", "125") and not same("7:35", "7:30")
    assert not same("Maud Trevelyan", "Maud Okonjo")
    assert not same("Yes", "No")
    assert not same("", "Paris") and same("", "")


def test_sure_adds_up_what_says_the_same():
    said = Said(text="512", p=0.5, others=[("Bus 512", 0.3), ("Number 512", 0.1), ("612", 0.1)])
    assert abs(said.sure - 0.9) < 1e-9
    assert Said(text="9:00", p=0.2, others=[("8:00", 0.2), ("10:00", 0.1)]).sure == 0.2
