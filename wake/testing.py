"""A scripted stand-in for the model, so the loop can be tested with no model file.

It reads what the loop shows it, the same way the real model would, and says
what its script says about that:

    knows   {question: (answer, probability)}    what it says from belief alone
    reads   {question: [(text, answer, probability), ...]}
            what it says when a page in view contains `text` (first match wins)
    states  {question: probability}   how likely it is to agree that what it
            read states the answer it gave. By default it reads well: 0.99 for
            a page it would itself take that answer from, or a note for the
            same question (in either wording); 0.05 for anything else.
    means   {another wording: question}   questions it takes to be the same
    borrows {question: another question}  with a note for the other question
            in view, it gives that note's answer to this one (as a small
            model does with a note about something similar)
    blurred {question: (answer, probability)}  what it says to this question
            when it holds any notes at all and none of them is for it
    owns    {question: probability}  how likely it is to say it knows its
            own answer for a fact (default: 0.99 for what is in `knows`,
            0.05 for anything else)
    claims  {question: probability}  how likely it is to agree that what it
            read says the question and answer written as one statement
            (default: as `states`)
    cans    {question: probability}  how likely it is to say the question can
            be answered from a page (default: 0.99 for a page it would itself
            take an answer from or a note for the same question, 0.05 for
            anything else)

A note in its present that answers the question (in either wording) is said
back with probability `p_note`. Anything else gets `guess`.
It remembers every prompt it was shown.
"""
from __future__ import annotations

import math

from .belief import Belief, Said
from .mind import NOTES, READ, KNOW, CLAIM, CAN, ANSWERS, POINT
from .same import same


def parse(messages: list) -> dict:
    system, user = messages[0]["content"], messages[-1]["content"]
    notes = {}
    if NOTES in system:
        for row in system.split(NOTES, 1)[1].splitlines():
            if row.startswith("- ") and "?" in row:
                q, a = row[2:].split("?", 1)
                notes[q.strip() + "?"] = a.strip()
    pages, question, answer = [], "", None
    rows = user.splitlines()
    for n, row in enumerate(rows):
        if row.startswith("["):
            pages.append(row.split("] ", 1)[1] if "] " in row else row)
        elif n > 0 and rows[n - 1] == READ and row.strip():
            pages.append(row)                             # one sentence, shown on its own
        elif row.startswith("Question: "):
            question = row[len("Question: "):]
        elif row.startswith("Answer: "):
            answer = row[len("Answer: "):]
    return {"notes": notes, "pages": pages if READ in user else [], "question": question,
            "answer": answer}


class ScriptedBelief(Belief):
    def __init__(self, knows: dict | None = None, reads: dict | None = None,
                 states: dict | None = None, means: dict | None = None,
                 borrows: dict | None = None, blurred: dict | None = None,
                 owns: dict | None = None, claims: dict | None = None,
                 cans: dict | None = None,
                 p_note: float = 0.97, guess: tuple = ("I don't know", 0.2)):
        self.knows, self.reads = knows or {}, reads or {}
        self.states, self.means, self.borrows = states or {}, means or {}, borrows or {}
        self.blurred, self.owns = blurred or {}, owns or {}
        self.claims, self.cans = claims or {}, cans or {}
        self.p_note, self.guess = p_note, guess
        self.seen: list = []
        self.calls = 0

    def _would_say(self, messages: list) -> tuple:
        v = parse(messages)
        q = self.means.get(v["question"], v["question"])
        for text, answer, p in self.reads.get(q, []):
            if any(text in page for page in v["pages"]):
                return answer, p
        for wording in (v["question"], q, self.borrows.get(q)):
            if wording in v["notes"]:
                return v["notes"][wording], self.p_note
        if v["notes"] and q in self.blurred:
            return self.blurred[q]
        return self.knows.get(q, self.guess)

    def expect(self, messages: list, max_tokens: int = 24, others: bool = True) -> Said:
        self.seen.append(messages)
        self.calls += 1
        if CLAIM in messages[-1]["content"]:              # the question and answer as one statement
            v = parse(messages)
            text = f"{v['question']} {v['answer']}"
            return Said(text=text, tokens=text.split())
        content = messages[-1]["content"]
        if content.rstrip().endswith("Write one question that this answers."):
            # asked to make a question from a sentence: the one it would read an answer to there
            for q, texts in self.reads.items():
                if any(text in content for text, _said, _p in texts):
                    return Said(text=q, tokens=q.split())
            return Said(text="", tokens=[])
        if "Change one detail of this question" in content:
            # its near twin: the same question about a place there is no such thing as
            q = content.split("Question: ", 1)[1].splitlines()[0]
            text = " ".join(q.rstrip("?").split()[:-1] + ["Zennorwick?"])
            return Said(text=text, tokens=text.split())
        text, p = self._would_say(messages)
        return Said(text=text, tokens=text.split(), logprob=math.log(p), p=p)

    def score(self, messages: list, tokens: list) -> float:
        self.seen.append(messages)
        self.calls += 1
        text, p = self._would_say(messages)
        return math.log(p) if text.split() == list(tokens) else math.log(2.0 ** -20)

    def yes(self, messages: list) -> float:
        self.seen.append(messages)
        self.calls += 1
        v = parse(messages)
        content = messages[-1]["content"]
        q, answer = self.means.get(v["question"], v["question"]), v["answer"]
        if KNOW in content:
            return self.owns.get(q, 0.99 if q in self.knows else 0.05)
        if CAN in content or ANSWERS in content:          # no answer is shown
            if q in self.cans:
                return self.cans[q]
            for page in v["pages"]:
                noted = page.split("?", 1)[0].strip() + "?" if "?" in page else None
                if noted is not None and self.means.get(noted, noted) == q:
                    return 0.99                           # a note for the same question
                if any(text in page for text, _said, _p in self.reads.get(q, [])):
                    return 0.99
            return 0.05
        if "Statement: " in content:                      # the statement it wrote itself
            stated = content.split("Statement: ", 1)[1].splitlines()[0]
            asked, _, answer = stated.partition("?")
            q = self.means.get(asked.strip() + "?", asked.strip() + "?")
            answer = answer.strip()
            if q in self.claims:
                return self.claims[q]
        if q in self.states:
            return self.states[q]
        for page in v["pages"]:
            if "?" in page:                               # a line of its own notes
                noted, said = page.split("?", 1)
                noted = noted.strip() + "?"
                if self.means.get(noted, noted) == q and same(said, answer or ""):
                    return 0.99
            for text, said, _p in self.reads.get(q, []):
                if text in page and same(said, answer or ""):
                    return 0.99
        return 0.05

    def begins(self, messages: list, options: list) -> list:
        """Numbered sentences and a question: nearly all its weight on the sentence it would
        take an answer from, or on 0 when none of them is one."""
        self.seen.append(messages)
        self.calls += 1
        content = messages[-1]["content"]
        q = content.split("Question: ", 1)[1].splitlines()[0] if "Question: " in content else ""
        q = self.means.get(q, q)
        weight = {}
        for row in content.splitlines():
            head, dot, text = row.partition(". ")
            if dot and head.isdigit():
                weight[head] = 0.9 if any(t in text for t, _said, _p in self.reads.get(q, [])) else 0.01
        weight["0"] = 0.02 if any(w > 0.5 for w in weight.values()) else 0.9
        total = sum(weight.values())
        return [0.95 * weight.get(o, 0.0) / total for o in options]

    def words(self, text: str) -> list:
        return text.split()

    def cost(self) -> dict:
        return {"calls": self.calls}
