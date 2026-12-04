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


@pytest.fixture(scope="module")
def belief(tmp_path_factory):
    path = tmp_path_factory.mktemp("model") / "tiny.gguf"
    build(str(path))
    return LlamaBelief(str(path), n_ctx=1024)


def test_template_comes_from_the_model_file(belief):
    prompt = belief.render(ALONE)
    assert prompt.startswith("<|im_start|>system\n") and prompt.endswith("<|im_start|>assistant\n")
    assert belief.prompt_tokens(ALONE)[0] == 3          # the special token, not its letters


def test_generation_is_deterministic(belief):
    a = belief.generate(ALONE, max_tokens=16)
    belief.generate(WITH, max_tokens=5)                 # disturb the context in between
    b = belief.generate(ALONE, max_tokens=16)
    assert a.tokens == b.tokens and abs(a.logprob - b.logprob) < 1e-4


def test_forced_scoring_reproduces_generation(belief):
    g = belief.generate(ALONE, max_tokens=16)
    assert abs(belief.score(ALONE, g) - g.logprob) < 1e-4 * max(g.n, 1)


def test_the_same_words_score_differently_once_the_world_is_in_view(belief):
    g = belief.generate(ALONE, max_tokens=16)
    assert math.isfinite(belief.score(WITH, g))
    assert abs(belief.score(WITH, g) - g.logprob) > 1e-6


def test_rewinding_gives_the_same_logits_as_a_fresh_read(belief):
    import numpy as np
    toks = belief.prompt_tokens(ALONE)
    belief._logits_after(belief.prompt_tokens(WITH))    # leave a different context behind
    reused = belief._logits_after(toks)
    belief.llm.reset()
    fresh = belief._logits_after(toks)
    assert float(np.abs(reused - fresh).max()) < 1e-3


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
