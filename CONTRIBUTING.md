# Contributing

## Run the tests

```
pip install -e ".[dev]"
pytest                               # no model needed
```

To also test the real llama.cpp path on a tiny random model:

```
pip install -r requirements-gates.txt
pytest tests/test_llama_belief.py
```

## Ground rules

1. **No claim without a gate.** If a change is supposed to make Wake better, say which gate would show it.
2. **Bars before results.** A gate's bars go into `PREREG/` in a commit before its first run. Failed runs stay in `RESULT/`.
3. **Labels by string match only.** No change may let a model decide whether its own output is Met.
4. **No self-feeding.** Unverified model text must never re-enter a later prompt as a source.
5. **The core stays small.** `wake/` should stay readable in one sitting. New sources of truth (web, notes, calendars) belong in plug-ins, not in the core.
6. **Nothing leaves the machine** unless the person asked for it.

## Where help is most useful now

- Running G0 with other small models and reporting the result.
- Readers for more file types (PDF, Word) that keep the text word for word.
- Windows and macOS packaging, towards gate G5.
