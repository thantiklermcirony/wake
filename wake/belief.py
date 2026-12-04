"""The belief: an open-weight model file, used as it is and never retrained.

Wake needs two things from a model and nothing else:

    generate(messages)        its own words, with their log-probability
    score(messages, words)    the log-probability of GIVEN words in a context

The second is what makes surprise measurable: the same expected answer is
scored before and after the world has spoken. It also measures whether a
kept sentence bears on a question: how unlikely the model is to decline
when that sentence is in view.

LlamaBelief runs any GGUF file through llama.cpp on an ordinary CPU.
"""
from __future__ import annotations

import math
import os
import time
from dataclasses import dataclass, field

LN2 = math.log(2.0)


@dataclass
class Gen:
    text: str
    logprob: float                 # natural log, summed over tokens (and end-of-turn if reached)
    tokens: list = field(default_factory=list)
    eog: int | None = None         # the end-of-turn token, when generation reached it

    @property
    def n(self) -> int:
        return len(self.tokens) + (1 if self.eog is not None else 0)


class Belief:
    """Interface. `messages` is a list of {"role": ..., "content": ...}."""

    def generate(self, messages: list, max_tokens: int = 64) -> Gen:
        raise NotImplementedError

    def score(self, messages: list, gen: Gen) -> float:
        """Log-probability (nats) of producing exactly `gen` after `messages`."""
        raise NotImplementedError

    def score_text(self, messages: list, text: str) -> float:
        """Log-probability (nats) that the reply to `messages` begins with `text`."""
        raise NotImplementedError

    def fits(self, messages: list, reserve: int = 0) -> bool:
        """Can the model read `messages` and still write `reserve` tokens?"""
        return True

    def cost(self) -> dict:
        return {}


def _logsumexp(x):
    import numpy as np
    m = float(x.max())
    return m + math.log(float(np.exp(x - m).sum()))


class LlamaBelief(Belief):
    def __init__(self, model_path: str, n_ctx: int = 4096, n_threads: int | None = None,
                 verbose: bool = False):
        import llama_cpp
        from llama_cpp import Llama

        self._lc = llama_cpp
        self.model_path = model_path
        self.llm = Llama(model_path=model_path, n_ctx=n_ctx, n_batch=512,
                         n_threads=n_threads or os.cpu_count() or 4,
                         logits_all=False, verbose=verbose)
        self.n_ctx = self.llm.n_ctx()
        self.n_vocab = self.llm.n_vocab()
        self._vocab = llama_cpp.llama_model_get_vocab(self.llm.model)
        self._fmt = None
        template = (self.llm.metadata or {}).get("tokenizer.chat_template")
        if template:
            from llama_cpp.llama_chat_format import Jinja2ChatFormatter
            eos, bos = self.llm.token_eos(), self.llm.token_bos()
            self._fmt = Jinja2ChatFormatter(
                template=template,
                eos_token=self._token_text(eos),
                bos_token=self._token_text(bos),
                stop_token_ids=[eos],
            )
        self.tokens_in = 0      # tokens decoded as context
        self.tokens_out = 0     # tokens generated or force-scored
        self.seconds = 0.0

    # ------------------------------------------------------------ helpers
    def _token_text(self, tok: int) -> str:
        if tok is None or tok < 0:
            return ""
        return self.llm.detokenize([tok], special=True).decode("utf-8", "ignore")

    def render(self, messages: list) -> str:
        if self._fmt is not None:
            try:
                return self._fmt(messages=messages, enable_thinking=False).prompt
            except Exception:
                pass
        # plain ChatML when the file carries no usable template
        parts = [f"<|im_start|>{m['role']}\n{m['content']}<|im_end|>\n" for m in messages]
        return "".join(parts) + "<|im_start|>assistant\n"

    def _tokenize(self, messages: list) -> list:
        prompt = self.render(messages)
        return list(self.llm.tokenize(prompt.encode("utf-8"), add_bos=False, special=True))

    def fits(self, messages: list, reserve: int = 0) -> bool:
        return len(self._tokenize(messages)) + reserve + 8 < self.n_ctx

    def prompt_tokens(self, messages: list) -> list:
        toks = self._tokenize(messages)
        if len(toks) + 8 >= self.n_ctx:
            raise ValueError(
                f"prompt is {len(toks)} tokens but the context holds {self.n_ctx}; "
                "use fewer or shorter sources")
        return toks

    def _is_eog(self, tok: int) -> bool:
        try:
            return bool(self._lc.llama_vocab_is_eog(self._vocab, tok))
        except Exception:
            return tok == self.llm.token_eos()

    def _last_logits(self):
        import numpy as np
        ptr = self._lc.llama_get_logits_ith(self.llm.ctx, -1)
        return np.ctypeslib.as_array(ptr, shape=(self.n_vocab,)).astype(np.float64)

    def _read(self, tokens: list):
        """Read `tokens` from an empty memory and return the logits for the
        next token.

        Every generate() and score() starts here. Nothing is carried over from
        an earlier call, so the same words in the same context always get the
        same numbers, whatever the model read before. (Reusing an earlier
        context is faster, but on quantised models the numbers then depend on
        how that context was built; the second G0 run failed on exactly that.)
        """
        llm = self.llm
        mem = self._lc.llama_get_memory(llm.ctx)
        if mem is not None:
            self._lc.llama_memory_clear(mem, True)
        llm.n_tokens = 0
        t0 = time.time()
        llm.eval(tokens)
        self.seconds += time.time() - t0
        self.tokens_in += len(tokens)
        return self._last_logits()

    def _step(self, tok: int):
        """Append one token to what has been read and return the next logits."""
        t0 = time.time()
        self.llm.eval([tok])
        self.seconds += time.time() - t0
        return self._last_logits()

    # ---------------------------------------------------------- interface
    def generate(self, messages: list, max_tokens: int = 64) -> Gen:
        import numpy as np
        prompt = self.prompt_tokens(messages)
        out, total, eog = [], 0.0, None
        budget = max(min(max_tokens, self.n_ctx - len(prompt) - 2), 0)
        logits = self._read(prompt) if budget else None
        for i in range(budget):
            tok = int(np.argmax(logits))
            total += float(logits[tok]) - _logsumexp(logits)
            if self._is_eog(tok):
                eog = tok
                break
            out.append(tok)
            if i + 1 < budget:
                logits = self._step(tok)
        self.tokens_out += len(out) + (1 if eog is not None else 0)
        text = self.llm.detokenize(out).decode("utf-8", "ignore").strip()
        return Gen(text=text, logprob=total, tokens=out, eog=eog)

    def score(self, messages: list, gen: Gen) -> float:
        prompt = self.prompt_tokens(messages)
        seq = list(gen.tokens) + ([gen.eog] if gen.eog is not None else [])
        if len(prompt) + len(seq) + 2 >= self.n_ctx:
            raise ValueError("context too small to score this answer")
        total = 0.0
        logits = self._read(prompt) if seq else None
        for i, tok in enumerate(seq):
            total += float(logits[tok]) - _logsumexp(logits)
            if i + 1 < len(seq):
                logits = self._step(tok)
        self.tokens_out += len(seq)
        return total

    def score_text(self, messages: list, text: str) -> float:
        toks = list(self.llm.tokenize(text.encode("utf-8"), add_bos=False, special=False))
        return self.score(messages, Gen(text=text, logprob=0.0, tokens=toks, eog=None))

    def cost(self) -> dict:
        return {"tokens_in": self.tokens_in, "tokens_out": self.tokens_out,
                "seconds": round(self.seconds, 3)}
