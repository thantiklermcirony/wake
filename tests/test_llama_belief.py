"""The real llama.cpp path, tested on a tiny random model built on the spot.

Skipped when llama-cpp-python, gguf or numpy is not installed. The model knows
nothing; these tests are about the machinery: expect, score, wind back.
"""
import math

import pytest

pytest.importorskip("numpy")
pytest.importorskip("gguf")
pytest.importorskip("llama_cpp")

from gates.tiny_model import build, EOT_ID  # noqa: E402
from wake import Wake, World, Present  # noqa: E402
from wake.belief import LlamaBelief  # noqa: E402

ALONE = [{"role": "system", "content": "You are a careful assistant.\n\nNotes:\n- bus 512"},
         {"role": "user", "content": "Question: When does the ferry leave?\nAnswer in one short sentence."}]
WITH = [ALONE[0],
        {"role": "user", "content": "You have just read:\n[a.txt] The ferry leaves at 8:05.\n\n"
                                    "Question: When does the ferry leave?\nAnswer in one short sentence."}]


@pytest.fixture(scope="module", params=[None, "Q4_0"], ids=["float32", "quantised"])
def belief(request, tmp_path_factory):
    path = tmp_path_factory.mktemp("model") / "tiny.gguf"
    dims = {} if request.param is None else {"n_embd": 64, "n_ff": 128}
    build(str(path), quant=request.param, **dims)
    return LlamaBelief(str(path), n_ctx=1024)


def test_template_comes_from_the_model_file(belief):
    prompt = belief.render(ALONE)
    assert prompt.startswith("<|im_start|>system\n") and prompt.endswith("<|im_start|>assistant\n")
    assert belief.prompt_tokens(ALONE)[0][0] == 3       # the special token, not its letters


def test_the_same_question_gives_the_same_words_whatever_came_before(belief):
    a = belief.expect(ALONE, max_tokens=16)
    belief.expect(WITH, max_tokens=5)                   # read something else in between
    b = belief.expect(ALONE, max_tokens=16)
    assert (a.tokens, a.logprob, a.p, a.others) == (b.tokens, b.logprob, b.p, b.others)


PAGE = "You have just read:\n[a.txt] The ferry leaves at 8:05 from the east pier.\n\n"
ASK = "Question: When does the ferry leave?\nAnswer in one short sentence."
SELF_ONLY = {"role": "system", "content": "You are a careful assistant."}
PROMPTS = {
    "held": ALONE,                                                    # itself and its notes
    "alone": [SELF_ONLY, {"role": "user", "content": ASK}],
    "page": [SELF_ONLY, {"role": "user", "content": PAGE + ASK, "keep": len(PAGE)}],
    "check": [SELF_ONLY, {"role": "user", "keep": len(PAGE), "content":
              PAGE + "Question: When?\nAnswer: 8:05\nDoes it say so? Answer Yes or No."}],
}


def _ask(belief, name):
    m = PROMPTS[name]
    if name == "check":
        return belief.yes(m)
    said = belief.expect(m, max_tokens=8)
    return (said.tokens, said.logprob, said.p, said.others)


def test_what_it_holds_in_mind_is_not_read_again_and_the_numbers_do_not_move(belief):
    """Who it is and what it holds are read once and stay read, and so is a page
    between reading it and checking it. Exactly the same numbers must come out
    as when everything is read from an empty memory."""
    fresh = {}
    for name in PROMPTS:
        belief.forget()
        fresh[name] = _ask(belief, name)
    belief.forget()
    saved = belief.reads_saved
    for name in ("held", "alone", "page", "check", "held", "page", "alone", "check", "held"):
        assert _ask(belief, name) == fresh[name], name
    assert belief.reads_saved > saved


def test_reading_a_page_does_not_push_its_present_out_of_mind(belief):
    belief.forget()
    _ask(belief, "held")
    held = belief.prompt_tokens(PROMPTS["held"])[1][0]          # tokens of itself and its notes
    for name in ("page", "check", "alone", "page"):
        _ask(belief, name)
    before = belief.reads_saved
    _ask(belief, "held")
    assert belief.reads_saved - before == held                  # none of it was read again
    page_parts = belief.prompt_tokens(PROMPTS["page"])[1]
    _ask(belief, "page")
    before = belief.reads_saved
    _ask(belief, "check")                                       # the page stays read for its check
    assert belief.reads_saved - before == page_parts[-1]


def test_forced_scoring_reproduces_what_it_said_exactly(belief):
    said = belief.expect(ALONE, max_tokens=16)
    belief.expect(WITH, max_tokens=5)
    assert belief.score(ALONE, said.tokens) == said.logprob


def test_each_other_thing_it_might_have_said_is_scored_as_if_said_afresh(belief):
    """Other openings are followed by winding the memory back to the fork.
    Each must get exactly the probability a fresh forced reading gives it."""
    said = belief.expect(ALONE, max_tokens=12)
    forks = list(belief.forks)
    assert forks and len(said.others) >= len(forks)
    for tokens, lp in forks:
        assert belief.score(ALONE, tokens) == pytest.approx(lp, abs=1e-9)
    assert said.p + sum(p for _, p in said.others) <= 1.0 + 1e-9
    assert 0.0 <= said.sure <= 1.0


def test_the_same_words_score_differently_once_the_world_is_in_view(belief):
    said = belief.expect(ALONE, max_tokens=16)
    assert math.isfinite(belief.score(WITH, said.tokens))
    assert abs(belief.score(WITH, said.tokens) - said.logprob) > 1e-6


def test_yes_or_no_is_a_share_and_does_not_depend_on_what_came_before(belief):
    a = belief.yes(WITH)
    belief.expect(ALONE, max_tokens=8)
    assert belief.yes(WITH) == a and 0.0 <= a <= 1.0
    assert belief.yes(ALONE) != a


def test_end_of_turn_is_recognised(belief):
    assert belief._is_eog(EOT_ID) and not belief._is_eog(300)


def test_too_long_a_prompt_is_refused_clearly(belief):
    long = [{"role": "user", "content": "word " * 3000}]
    with pytest.raises(ValueError, match="context"):
        belief.prompt_tokens(long)
    assert not belief.fits(long)


def test_the_whole_loop_runs_on_a_real_model_file(belief):
    world = World()
    world.add_text("ferry.txt", "The ferry leaves at 8:05 each morning.")
    wake = Wake(belief, world, Present(), words=8)
    r = wake.ask("When does the ferry leave?")
    assert r.looks_before_expecting == 0 and 0.0 <= r.sure <= 1.0
    assert r.looked and math.isfinite(r.bits) and r.cost["tokens_in"] > 0


def test_the_three_checks_on_a_reading_give_the_same_numbers_inside_the_loop_as_fresh(belief):
    """The loop asks about a page while it is still in mind. That must not change a number."""
    q = "How many people work at the Varley museum?"
    w = World()
    w.add_text("register.txt", "Entries copied from the register. The Varley museum has a staff "
               "of 97 people. The Tolland art school stands at 12 Mill Lane.")
    wake = Wake(belief, w, Present(), standard=0.0, says=0.0, together=0.0, believe=False)
    look = wake.ask(q).looked[0]
    assert None not in (look["can"], look["says"], look["claim_says"], look["together"])
    belief.forget()
    page = w.passages[0]
    fresh = wake.angles(q, look["said"], page.source, look["sentence"], page.text, every=True)
    for k in ("can", "says", "claim", "claim_says", "together"):
        assert fresh[k] == look[k], k



def test_the_surprise_of_each_token_adds_up_to_the_score(belief):
    tokens = belief.words("When does the ferry leave?")
    each = belief.each(WITH, tokens)
    assert len(each) == len(tokens) and all(x < 0 for x in each)
    total = 0.0
    for x in each:                                               # added one at a time, as score adds them
        total += x                                               # (sum() rounds differently from Python 3.12 on)
    assert total == belief.score(WITH, tokens)
    belief.expect(ALONE, max_tokens=5)                           # read something else in between
    assert belief.each(WITH, tokens) == each
    assert len(belief.spell(tokens)) == len(tokens) and "".join(belief.spell(tokens)).strip()
    assert belief.each(WITH, []) == []
    assert sum(belief.each(ALONE, tokens)) != sum(each)          # what was read changes the surprise


def test_how_a_reply_might_begin_is_a_chance_for_each_option(belief):
    ask = [SELF_ONLY, {"role": "user", "content": "You have just read:\n1. The ferry leaves at 8:05.\n2. It is red.\n\n"
                                                  "Question: When does the ferry leave?\nWhich sentence? Reply 0, 1 or 2.",
                       "keep": len("You have just read:\n1. The ferry leaves at 8:05.\n2. It is red.\n\n")}]
    a = belief.begins(ask, ["0", "1", "2"])
    assert len(a) == 3 and all(0 < p < 1 for p in a) and sum(a) <= 1.0 + 1e-9
    belief.expect(WITH, max_tokens=5)
    assert belief.begins(ask, ["0", "1", "2"]) == a              # whatever came before
    assert belief.begins(ask, ["2", "0"]) == [a[2], a[0]]
    with pytest.raises(ValueError):
        belief.begins(ask, ["0", "eleven"])
