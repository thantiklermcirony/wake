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
OTHER_SELF = [{"role": "system", "content": "Someone else."}, ALONE[1]]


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


def test_what_it_holds_in_mind_is_not_read_again_and_the_numbers_do_not_move(belief):
    """The part of the prompt before the question (who it is, what it holds) is
    read once and stays read. Exactly the same numbers must come out as when
    everything is read from an empty memory."""
    fresh = belief.expect(ALONE, max_tokens=16)         # head read from empty (or kept)
    saved = belief.reads_saved
    kept = belief.expect(WITH, max_tokens=8)            # same head: kept in mind
    assert belief.reads_saved > saved
    belief.expect(OTHER_SELF, max_tokens=4)             # a different head pushes it out
    saved = belief.reads_saved
    again = belief.expect(WITH, max_tokens=8)           # head read again from empty
    assert belief.reads_saved == saved
    assert (kept.tokens, kept.logprob, kept.p, kept.others) == \
        (again.tokens, again.logprob, again.p, again.others)
    assert belief.expect(ALONE, max_tokens=16).logprob == fresh.logprob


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
