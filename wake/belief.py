"""The belief: an open-weight model file, used as it is and never retrained.

Wake needs two things from a model and nothing else:

    generate(messages)        its own words, with their log-probability
    score(messages, words)    the log-probability of GIVEN words in a context

The second is what makes surprise measurable: the same expected answer is
scored before and after the world has spoken.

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
        # models whose state cannot be rewound token by token are re-read from the start
        self._no_rewind = bool(getattr(self.llm, "_is_recurrent", False)
                               or getattr(self.llm, "_is_hybrid", False))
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

    def _logits_after(self, tokens: list):
        """Make the model's context equal to `tokens`, reusing the shared
        prefix, and return the logits for the next token."""
        import numpy as np
        llm = self.llm
        cur = np.asarray(llm.input_ids[: llm.n_tokens])
        new = np.asarray(tokens, dtype=cur.dtype)
        n = min(len(cur), len(new))
        diff = np.nonzero(cur[:n] != new[:n])[0]
        k = int(diff[0]) if len(diff) else n
        if k >= len(new):
            k = len(new) - 1                 # always decode at least the last token
        if self._no_rewind and k < llm.n_tokens:
            llm.reset()
            k = 0
        llm.n_tokens = k                     # eval() trims the cache beyond this point
        t0 = time.time()
        llm.eval(tokens[k:])
        self.seconds += time.time() - t0
        self.tokens_in += len(tokens) - k
        ptr = self._lc.llama_get_logits_ith(llm.ctx, -1)
        return np.ctypeslib.as_array(ptr, shape=(self.n_vocab,)).astype(np.float64)

    # ---------------------------------------------------------- interface
    def generate(self, messages: list, max_tokens: int = 64) -> Gen:
        import numpy as np
        prompt = self.prompt_tokens(messages)
        out, total, eog = [], 0.0, None
        budget = min(max_tokens, self.n_ctx - len(prompt) - 2)
        for _ in range(max(budget, 0)):
            logits = self._logits_after(prompt + out)
            tok = int(np.argmax(logits))
            lp = float(logits[tok]) - _logsumexp(logits)
            total += lp
            if self._is_eog(tok):
                eog = tok
                break
            out.append(tok)
        self.tokens_out += len(out) + (1 if eog is not None else 0)
        text = self.llm.detokenize(out).decode("utf-8", "ignore").strip()
        return Gen(text=text, logprob=total, tokens=out, eog=eog)

    def score(self, messages: list, gen: Gen) -> float:
        prompt = self.prompt_tokens(messages)
        seq = list(gen.tokens) + ([gen.eog] if gen.eog is not None else [])
        if len(prompt) + len(seq) + 2 >= self.n_ctx:
            raise ValueError("context too small to score this answer")
        total = 0.0
        for i, tok in enumerate(seq):
            logits = self._logits_after(prompt + seq[:i])
            total += float(logits[tok]) - _logsumexp(logits)
        self.tokens_out += len(seq)
        return total

    def cost(self) -> dict:
        return {"tokens_in": self.tokens_in, "tokens_out": self.tokens_out,
                "seconds": round(self.seconds, 3)}
