"""The real llama.cpp path, tested on a tiny random model built on the spot.

Skipped when llama-cpp-python, gguf or numpy is not installed. The model knows
nothing; these tests are about the machinery: generate, score, rewind.
"""
import math

import pytest

pytest.importorskip("numpy")
pytest.importorskip("gguf")
pytest.importorskip("llama_cpp")

from gates.tiny_model import build, EOT_ID  # noqa: E402
from wake import Wake, World, Present  # noqa: E402
from wake.belief import LlamaBelief  # noqa: E402

ALONE = [{"role": "system", "content": "You are a careful assistant."},
         {"role": "user", "content": "Question: When does the ferry leave?\nAnswer in one short sentence."}]
WITH = [ALONE[0],
        {"role": "user", "content": "Sources:\n[1] (a.txt) The ferry leaves at 8:05.\n\n"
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
    assert belief.prompt_tokens(ALONE)[0] == 3          # the special token, not its letters


def test_the_same_question_gives_the_same_words_whatever_came_before(belief):
    a = belief.generate(ALONE, max_tokens=16)
    belief.generate(WITH, max_tokens=5)                 # read something else in between
    b = belief.generate(ALONE, max_tokens=16)
    assert a.tokens == b.tokens and a.logprob == b.logprob      # exactly, not approximately


def test_forced_scoring_reproduces_generation_exactly(belief):
    g = belief.generate(ALONE, max_tokens=16)
    belief.generate(WITH, max_tokens=5)
    assert belief.score(ALONE, g) == g.logprob


def test_the_same_words_score_differently_once_the_world_is_in_view(belief):
    g = belief.generate(ALONE, max_tokens=16)
    assert math.isfinite(belief.score(WITH, g))
    assert abs(belief.score(WITH, g) - g.logprob) > 1e-6


def test_every_read_starts_from_an_empty_memory(belief):
    import numpy as np
    toks = belief.prompt_tokens(ALONE)
    first = belief._read(toks)
    belief._read(belief.prompt_tokens(WITH))            # leave a different context behind
    again = belief._read(toks)
    assert float(np.abs(first - again).max()) == 0.0


def test_end_of_turn_is_recognised(belief):
    assert belief._is_eog(EOT_ID) and not belief._is_eog(300)


def test_too_long_a_prompt_is_refused_clearly(belief):
    long = [{"role": "user", "content": "word " * 3000}]
    with pytest.raises(ValueError, match="context"):
        belief.prompt_tokens(long)


def test_the_whole_loop_runs_on_a_real_model_file(belief):
    world = World()
    world.add_text("ferry.txt", "The ferry leaves at 8:05 each morning.")
    wake = Wake(belief, world, Present(), expect_tokens=8, answer_tokens=12)
    r = wake.ask("When does the ferry leave?")
    assert r.surprise_bits is not None and math.isfinite(r.surprise_bits)
    assert r.spans and r.cost["tokens_in"] > 0


def test_given_words_are_scored_the_same_way_every_time(belief):
    """Relevance rests on this: the probability that a reply begins with given words."""
    a = belief.score_text(WITH, "Not in the record.")
    belief.generate(ALONE, max_tokens=8)                 # something else in between
    b = belief.score_text(WITH, "Not in the record.")
    assert a == b and a < 0.0 and math.isfinite(a)
    assert belief.score_text(ALONE, "Not in the record.") != a      # the source in view matters
    longer = belief.score_text(WITH, "Not in the record. Nothing else.")
    assert longer < a                                    # more words can only be less likely
