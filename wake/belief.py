"""The belief: an open-weight model file, used as it is and never retrained.

Wake asks three things of a model and nothing else:

    expect(messages)          what it would say, how likely it is to say
                              exactly that, and what else it might have said
    score(messages, tokens)   how likely the reply is to begin with given words
    yes(messages)             how likely it is to say Yes rather than No

The first is how the mind knows how sure it is. The second measures how much
a look changed its mind. The third is how it checks its grounds.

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

    def expect(self, messages: list, max_tokens: int = 24, others: bool = True) -> Said:
        """What it would say. With others=False only the words are wanted,
        and the other things it might have said are not followed."""
        raise NotImplementedError

    def score(self, messages: list, tokens: list) -> float:
        """Log-probability (nats) that the reply to `messages` begins with `tokens`."""
        raise NotImplementedError

    def yes(self, messages: list) -> float:
        """Of Yes and No, the share it gives to Yes as the first word of its reply."""
        raise NotImplementedError

    def words(self, text: str) -> list:
        """A piece of text as this belief reads it: the tokens to hand to `score` or `each`."""
        raise NotImplementedError

    def each(self, messages: list, tokens: list) -> list:
        """Log-probability (nats) of each of `tokens` in turn, as the reply to `messages`.
        Their sum is `score`. Less the logarithm of 2, each is the surprise of one token in bits."""
        raise NotImplementedError

    def begins(self, messages: list, options: list) -> list:
        """The chance that the reply to `messages` begins with each of `options`.
        Each option is one short word, such as a digit. The chances are not made to add to one."""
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
    MINDS = 2           # how many things it can hold in mind at once

    def __init__(self, model_path: str, n_ctx: int = 4096, n_threads: int | None = None,
                 verbose: bool = False):
        import llama_cpp
        from llama_cpp import Llama

        self._lc = llama_cpp
        self.model_path = model_path
        # It can hold two things in mind at once (its present, and a page it is
        # reading), so reading does not push the present out. Each is a
        # separate memory over the same model file.
        self._slots = [Llama(model_path=model_path, n_ctx=n_ctx, n_batch=512,
                             n_threads=n_threads or os.cpu_count() or 4,
                             logits_all=False, verbose=verbose)
                       for _ in range(self.MINDS)]
        self.llm = self._slots[0]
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
        self._held = [[] for _ in self._slots]   # the leading parts each memory has read
        self._last = [0] * len(self._slots)      # when each memory was last used
        self._clock = 0
        self._yes_no = None
        self._spelt = None           # single tokens by the short word they spell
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
        plain = [{"role": m["role"], "content": m["content"]} for m in messages]
        if self._fmt is not None:
            try:
                return self._fmt(messages=plain, enable_thinking=False).prompt
            except Exception:
                pass
        # plain ChatML when the file carries no usable template
        parts = [f"<|im_start|>{m['role']}\n{m['content']}<|im_end|>\n" for m in plain]
        return "".join(parts) + "<|im_start|>assistant\n"

    def prompt_tokens(self, messages: list) -> tuple:
        """The prompt as tokens, and where its leading parts end.

        The first part is everything before the last message begins: who the
        model is and what it holds. If the last message says how much of its
        own start should be kept ("keep": a number of characters, used for a
        page being read), that is a second part. Parts are always read one at
        a time, each on its own, so a part already read can stay read.
        """
        prompt = self.render(messages)
        last = messages[-1]["content"]
        cut = prompt.rfind(last) if last else -1
        if cut <= 0:
            toks, cuts = self._tok(prompt, True), []
        else:
            keep = min(max(int(messages[-1].get("keep", 0)), 0), len(last) - 1)
            toks, cuts = [], []
            for part in (prompt[:cut], prompt[cut:cut + keep]):
                if part:
                    toks += self._tok(part, True)
                    cuts.append(len(toks))
            toks += self._tok(prompt[cut + keep:], True)
        if len(toks) + 8 >= self.n_ctx:
            raise ValueError(
                f"prompt is {len(toks)} tokens but the context holds {self.n_ctx}; "
                "use a smaller present or shorter pages")
        return toks, cuts

    def fits(self, messages: list, reserve: int = 0) -> bool:
        return len(self._tok(self.render(messages), True)) + reserve + 16 < self.n_ctx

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

    def forget(self) -> None:
        """Hold nothing in mind: the next prompt is read from an empty memory."""
        self._held = [[] for _ in self._slots]

    def _read(self, tokens: list, cuts=()):
        """Read `tokens` and return the logits for the next token.

        `cuts` mark where the leading parts of the prompt end. Each part is
        read on its own, after the one before it, starting from an empty
        memory. If a memory has already read the same leading parts, they are
        not read again: that memory is wound back to the end of them. Either
        way every number that follows is computed from the same stored values
        in the same order, so the same words in the same context always get
        the same numbers, whatever the model read before. (Letting the runner
        reuse whatever happened to be left over is faster still, but then the
        numbers depend on what came before; the second G0 run of the first
        loop failed on exactly that.)
        """
        cuts = [c for c in cuts if 0 < c < len(tokens)]
        parts = [tokens[a:b] for a, b in zip([0] + cuts, cuts)]
        self._clock += 1
        # the memory that already holds the first part, else the one used longest ago
        i = next((k for k, held in enumerate(self._held) if parts and held[:1] == parts[:1]),
                 None)
        if i is None:
            i = min(range(len(self._slots)), key=lambda k: self._last[k])
        self.llm, held = self._slots[i], self._held[i]
        kept = 0
        while kept < min(len(parts), len(held)) and held[kept] == parts[kept]:
            kept += 1
        n = sum(len(p) for p in parts[:kept])
        if kept and self.llm.n_tokens >= n:
            self.llm.n_tokens = n
            self.reads_saved += n
        else:
            kept = 0
            mem = self._lc.llama_get_memory(self.llm.ctx)
            if mem is not None:
                self._lc.llama_memory_clear(mem, True)
            self.llm.n_tokens = 0
        self._held[i] = []
        for part in parts[kept:] + [tokens[cuts[-1] if cuts else 0:]]:
            self._eval(part)
            self.tokens_in += len(part)
        self._held[i], self._last[i] = [list(p) for p in parts], self._clock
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
    def expect(self, messages: list, max_tokens: int = 24, others: bool = True) -> Said:
        prompt, cuts = self.prompt_tokens(messages)
        base = len(prompt)
        budget = max(min(max_tokens, self.n_ctx - base - 2), 0)
        if not budget:
            return Said(text="")
        path, lp, lp_stop, forks = self._follow(self._read(prompt, cuts), budget)
        follow, others, self.forks = others, [], []
        forks = sorted(forks, key=lambda f: -f[2])[:self.MOST] if follow else []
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
        prompt, cuts = self.prompt_tokens(messages)
        if len(prompt) + len(tokens) + 2 >= self.n_ctx:
            raise ValueError("context too small to score this answer")
        total = 0.0
        logits = self._read(prompt, cuts) if tokens else None
        for i, tok in enumerate(tokens):
            total += float(_log_softmax(logits)[tok])
            if i + 1 < len(tokens):
                logits = self._step(tok)
        return total

    def words(self, text: str) -> list:
        return self._tok(text, False)

    def spell(self, tokens: list) -> list:
        """Each token as text, to show which word a number belongs to."""
        return [self._token_text(t) for t in tokens]

    def each(self, messages: list, tokens: list) -> list:
        prompt, cuts = self.prompt_tokens(messages)
        if len(prompt) + len(tokens) + 2 >= self.n_ctx:
            raise ValueError("context too small to score this answer")
        out = []
        logits = self._read(prompt, cuts) if tokens else None
        for i, tok in enumerate(tokens):
            out.append(float(_log_softmax(logits)[tok]))
            if i + 1 < len(tokens):
                logits = self._step(tok)
        return out

    def _spellings(self, word: str) -> list:
        """Every single token that is this word and nothing more (with or without a space before it)."""
        if self._spelt is None:
            self._spelt = {}
            for tok in range(self.n_vocab):
                text = self._token_text(tok).replace("\u2581", " ")
                if 0 < len(text) <= 3 and text.strip():
                    self._spelt.setdefault(text.strip(), []).append(tok)
        return self._spelt.get(word, [])

    def begins(self, messages: list, options: list) -> list:
        toks = [self._spellings(o) for o in options]
        missing = [o for o, t in zip(options, toks) if not t]
        if missing:
            raise ValueError(f"not single tokens for this model: {missing}")
        prompt, cuts = self.prompt_tokens(messages)
        logp = _log_softmax(self._read(prompt, cuts))
        return [sum(math.exp(float(logp[t])) for t in ts) for ts in toks]

    def yes(self, messages: list) -> float:
        if self._yes_no is None:
            self._yes_no = self._find_yes_no()
        start, y, n = self._yes_no
        prompt, cuts = self.prompt_tokens(messages)
        logits = self._read(prompt, cuts)
        for tok in start:                       # tokenisers that open both words alike
            logits = self._step(tok)
        logp = _log_softmax(logits)
        py, pn = math.exp(float(logp[y])), math.exp(float(logp[n]))
        return py / (py + pn) if py + pn > 0 else 0.5

    def _find_yes_no(self) -> tuple:
        """The tokens this model opens a reply with for Yes and for No.

        Tokenisers differ on whether a word at the start of a reply carries a
        leading space. Where there is a choice, the model is asked one plain
        yes-or-no question and the spelling it gives more weight to is used.
        """
        first = lambda words: list(dict.fromkeys(self._tok(w, False)[0] for w in words))  # noqa: E731
        ys, ns = first(("Yes", " Yes")), first(("No", " No"))
        ys, ns = [t for t in ys if t not in ns], [t for t in ns if t not in ys]
        if ys and ns:
            if len(ys) > 1 or len(ns) > 1:
                prompt, cuts = self.prompt_tokens([{"role": "user", "content":
                                                    "Does a week have seven days? Answer Yes or No."}])
                logp = _log_softmax(self._read(prompt, cuts))
                ys, ns = [max(ys, key=lambda t: logp[t])], [max(ns, key=lambda t: logp[t])]
            return ([], ys[0], ns[0])
        y, n = self._tok("Yes", False), self._tok("No", False)     # both open alike: step past that
        start = 0
        while start < min(len(y), len(n)) - 1 and y[start] == n[start]:
            start += 1
        return (y[:start], y[start], n[start])

    def cost(self) -> dict:
        return {"tokens_in": self.tokens_in, "tokens_out": self.tokens_out,
                "reads_saved": self.reads_saved, "seconds": round(self.seconds, 3)}
