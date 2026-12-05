"""The belief: an open-weight model file, used as it is and never retrained.

Wake asks three things of a model and nothing else:

    expect(messages)          what it would say, how likely it is to say
                              exactly that, and what else it might have said
    score(messages, tokens)   how likely the reply is to begin with given words
    yes(messages)             how likely it is to say Yes rather than No

The first is how the mind knows how sure it is. The second measures how much
a look changed its mind. The third lets it check that a page states what it
took from it.

LlamaBelief runs any GGUF file through llama.cpp on an ordinary CPU.
"""
from __future__ import annotations

import math
import os
import time
from dataclasses import dataclass, field

from .same import same

LN2 = math.log(2.0)


@dataclass
class Said:
    """An expectation: the words, and how much of the expectation they are."""
    text: str
    tokens: list = field(default_factory=list)
    logprob: float = 0.0            # nats: the reply begins with exactly these tokens
    p: float = 1.0                  # the reply is exactly this and nothing more
    others: list = field(default_factory=list)   # [(text, probability)] else it might have said

    @property
    def sure(self) -> float:
        """The share of what it might say that says the same thing."""
        return min(1.0, self.p + sum(p for text, p in self.others if same(text, self.text)))


class Belief:
    """Interface. `messages` is a list of {"role": ..., "content": ...}."""

    def expect(self, messages: list, max_tokens: int = 24) -> Said:
        raise NotImplementedError

    def score(self, messages: list, tokens: list) -> float:
        """Log-probability (nats) that the reply to `messages` begins with `tokens`."""
        raise NotImplementedError

    def yes(self, messages: list) -> float:
        """Of Yes and No, the share it gives to Yes as the first word of its reply."""
        raise NotImplementedError

    def fits(self, messages: list, reserve: int = 0) -> bool:
        """Can the model read `messages` and still write `reserve` tokens?"""
        return True

    def cost(self) -> dict:
        return {}


def _log_softmax(x):
    import numpy as np
    m = float(x.max())
    return x - (m + math.log(float(np.exp(x - m).sum())))


class LlamaBelief(Belief):
    FLOOR = 0.02        # another opening is followed if it has at least this much weight
    MOST = 6            # and at most this many are followed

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
        self._mind = None       # the tokens it is holding in mind (already read)
        self._yes_no = None
        self.forks = []         # other openings of the last expectation: (tokens, log-probability)
        self.tokens_in = 0      # tokens read as context
        self.tokens_out = 0     # tokens written or force-scored
        self.reads_saved = 0    # tokens it did not have to read again
        self.seconds = 0.0

    # ------------------------------------------------------------ helpers
    def _token_text(self, tok: int) -> str:
        if tok is None or tok < 0:
            return ""
        return self.llm.detokenize([tok], special=True).decode("utf-8", "ignore")

    def _tok(self, text: str, special: bool) -> list:
        return list(self.llm.tokenize(text.encode("utf-8"), add_bos=False, special=special))

    def _text(self, tokens: list) -> str:
        return self.llm.detokenize(tokens).decode("utf-8", "ignore").strip()

    def render(self, messages: list) -> str:
        if self._fmt is not None:
            try:
                return self._fmt(messages=messages, enable_thinking=False).prompt
            except Exception:
                pass
        # plain ChatML when the file carries no usable template
        parts = [f"<|im_start|>{m['role']}\n{m['content']}<|im_end|>\n" for m in messages]
        return "".join(parts) + "<|im_start|>assistant\n"

    def prompt_tokens(self, messages: list) -> tuple:
        """The prompt as tokens, and how many of them come before the last
        message begins. That leading part is who the model is and what it holds
        in mind. It is always read on its own, so it can stay read."""
        prompt = self.render(messages)
        last = messages[-1]["content"]
        cut = prompt.rfind(last) if last else -1
        if cut > 0:
            head = self._tok(prompt[:cut], True)
            toks, n_head = head + self._tok(prompt[cut:], True), len(head)
        else:
            toks, n_head = self._tok(prompt, True), 0
        if len(toks) + 8 >= self.n_ctx:
            raise ValueError(
                f"prompt is {len(toks)} tokens but the context holds {self.n_ctx}; "
                "use a smaller present or shorter pages")
        return toks, n_head

    def fits(self, messages: list, reserve: int = 0) -> bool:
        return len(self._tok(self.render(messages), True)) + reserve + 12 < self.n_ctx

    def _is_eog(self, tok: int) -> bool:
        try:
            return bool(self._lc.llama_vocab_is_eog(self._vocab, tok))
        except Exception:
            return tok == self.llm.token_eos()

    def _last_logits(self):
        import numpy as np
        ptr = self._lc.llama_get_logits_ith(self.llm.ctx, -1)
        return np.ctypeslib.as_array(ptr, shape=(self.n_vocab,)).astype(np.float64)

    def _eval(self, tokens: list) -> None:
        t0 = time.time()
        self.llm.eval(tokens)
        self.seconds += time.time() - t0

    def _read(self, tokens: list, head: int = 0):
        """Read `tokens` and return the logits for the next token.

        The first `head` tokens are read on their own, from an empty memory,
        and the rest after them. If those same head tokens are what the model
        is already holding in mind, they are not read again: the memory is
        wound back to the end of them. Either way every number that follows is
        computed from the same stored values in the same order, so the same
        words in the same context always get the same numbers, whatever the
        model read before. (Letting the runner reuse whatever happened to be
        left over is faster still, but then the numbers depend on what came
        before; the second G0 run failed on exactly that.)
        """
        llm = self.llm
        head = max(0, min(head, len(tokens) - 1))
        if head and self._mind == tokens[:head] and llm.n_tokens >= head:
            llm.n_tokens = head
            self.reads_saved += head
        else:
            mem = self._lc.llama_get_memory(llm.ctx)
            if mem is not None:
                self._lc.llama_memory_clear(mem, True)
            llm.n_tokens = 0
            self._mind = None
            if head:
                self._eval(tokens[:head])
                self._mind = list(tokens[:head])
                self.tokens_in += head
        self._eval(tokens[head:])
        self.tokens_in += len(tokens) - head
        return self._last_logits()

    def _step(self, tok: int):
        """Append one token to what has been read and return the next logits."""
        self._eval([tok])
        self.tokens_out += 1
        return self._last_logits()

    def _follow(self, logits, budget: int):
        """Say the likeliest thing from here.

        Returns (tokens, log-probability of those tokens, log-probability of
        stopping after them or 0.0 if it was cut short, forks met on the way).
        A fork is (how many tokens in, the other token, log-probability of
        getting there and taking it).
        """
        import numpy as np
        out, lp, forks = [], 0.0, []
        for i in range(budget):
            logp = _log_softmax(logits)
            tok = int(np.argmax(logp))
            for alt in np.argsort(logp)[-5:]:
                alt = int(alt)
                if alt != tok and logp[alt] >= math.log(self.FLOOR):
                    forks.append((i, alt, lp + float(logp[alt])))
            if self._is_eog(tok):
                return out, lp, float(logp[tok]), forks
            lp += float(logp[tok])
            out.append(tok)
            if i + 1 < budget:
                logits = self._step(tok)
        return out, lp, 0.0, forks

    # ---------------------------------------------------------- interface
    def expect(self, messages: list, max_tokens: int = 24) -> Said:
        prompt, head = self.prompt_tokens(messages)
        base = len(prompt)
        budget = max(min(max_tokens, self.n_ctx - base - 2), 0)
        if not budget:
            return Said(text="")
        path, lp, lp_stop, forks = self._follow(self._read(prompt, head), budget)
        others, self.forks = [], []
        forks = sorted(forks, key=lambda f: -f[2])[:self.MOST]
        # Deepest fork first: following one writes over everything after its
        # own fork, and the shallower ones need only what comes before theirs.
        for depth, alt, lp0 in sorted(forks, key=lambda f: -f[0]):
            if self._is_eog(alt):                     # it might have stopped here
                others.append((self._text(path[:depth]), math.exp(lp0)))
                continue
            self.llm.n_tokens = base + depth          # wind back to the fork
            room = min(budget, len(path) + 8) - depth - 1     # a little longer than what it said
            rest, lp1, stop1, _ = self._follow(self._step(alt), max(room, 0))
            self.forks.append((path[:depth] + [alt] + rest, lp0 + lp1))
            others.append((self._text(path[:depth] + [alt] + rest),
                           math.exp(lp0 + lp1 + stop1)))
        return Said(text=self._text(path), tokens=path, logprob=lp,
                    p=math.exp(lp + lp_stop), others=others)

    def score(self, messages: list, tokens: list) -> float:
        prompt, head = self.prompt_tokens(messages)
        if len(prompt) + len(tokens) + 2 >= self.n_ctx:
            raise ValueError("context too small to score this answer")
        total = 0.0
        logits = self._read(prompt, head) if tokens else None
        for i, tok in enumerate(tokens):
            total += float(_log_softmax(logits)[tok])
            if i + 1 < len(tokens):
                logits = self._step(tok)
        return total

    def yes(self, messages: list) -> float:
        if self._yes_no is None:
            y, n = self._tok("Yes", False), self._tok("No", False)
            start = 0
            while start < min(len(y), len(n)) - 1 and y[start] == n[start]:
                start += 1
            self._yes_no = (y[:start], y[start], n[start])
        start, y, n = self._yes_no
        prompt, head = self.prompt_tokens(messages)
        logits = self._read(prompt, head)
        for tok in start:                       # tokenisers that open both words alike
            logits = self._step(tok)
        logp = _log_softmax(logits)
        py, pn = math.exp(float(logp[y])), math.exp(float(logp[n]))
        return py / (py + pn) if py + pn > 0 else 0.5

    def cost(self) -> dict:
        return {"tokens_in": self.tokens_in, "tokens_out": self.tokens_out,
                "reads_saved": self.reads_saved, "seconds": round(self.seconds, 3)}
