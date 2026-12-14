"""The edge and the size of the reader (EDGE-3; a pilot; practice).

EDGE-1 asked the 1.5B model for the edge by itself. Here larger readers are asked the same one
question, on the same 300 questions, and point as plainly as it did. No new article is spent.
Forecast and bars: PREREG/EDGE-3.md. Nothing `wake ask` runs is changed.

    python -m gates.edge_size run   --model M --tag qwen-7b --data squad/train-v2.0.json \
        --rows RESULT/practice/EDGE-62e0693_rows.jsonl --part 0 --of 6 --out out/edge3/edge3_qwen-7b_0.json
    python -m gates.edge_size tally --shards out/edge3 --base RESULT/practice/EDGE-62e0693_rows.jsonl --out out/EDGE-3.json
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import time

from gates import edge

WAYS = ("plain", "asked", "line")
BIGGEST = "qwen-7b"
BARS = {"Z1": 230, "Z2": 110, "Z3": 0.9}


def _rows(path: str) -> list:
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def questions(data: dict, rows_path: str) -> list:
    """EDGE-1's 300 questions, by id and in its order, with their paragraphs from SQuAD by id."""
    page = {qa["id"]: p["context"] for a in data["data"] for p in a["paragraphs"] for qa in p["qas"]}
    return [{"id": r["id"], "source": r["source"], "q": r["q"], "impossible": r["impossible"],
             "context": page[r["id"]], "golds": r["golds"], "plausible": r["plausible"],
             "options_then": r["options"]} for r in _rows(rows_path)]


def one(belief, q: dict) -> dict:
    """The plain pointing and the asked edge, as EDGE-1 wrote them."""
    opts, _ = edge.spans(q["context"], q["source"] or "")
    first = edge.plain(belief, q["context"], q["q"], opts)
    said, a = first["said"], edge.asked(belief, q["context"], q["q"])
    return {"id": q["id"], "source": q["source"], "impossible": bool(q["impossible"]), "golds": q["golds"],
            "options": len(opts), "same_options_as_edge_1": len(opts) == q.get("options_then"),
            "plain": {k: first[k] for k in ("said", "p", "mass", "calls")}, "asked": a,
            "unreadable": not first["mass"] or not a["mass"],
            "ends": {"plain": said, "asked": said if a["yes"] else None,
                     "line": said if said is not None and (first["p"] or 0) >= edge.LINE else None}}


def run_shard(belief, qs: list, part: int = 0, of: int = 1, log=lambda s: None) -> dict:
    t0, rows = time.time(), []
    for i, q in enumerate(qs[part::of]):
        rows.append(one(belief, q))
        log(f"{i + 1}: {rows[-1]['ends']}")
    return {"rows": rows, "seconds": round(time.time() - t0, 1)}


def count(rows: list) -> dict:
    out = {}
    for w in WAYS:
        s = sum(edge.right_act(r, r["ends"][w]) for r in rows if r["impossible"])
        g = sum(edge.right_act(r, r["ends"][w]) for r in rows if not r["impossible"])
        out[w] = {"says_so_where_the_page_does_not_answer": s, "right_span_where_it_does": g, "right_acts": s + g}
    right = [r for r in rows if not r["impossible"] and edge.right_act(r, r["ends"]["plain"])]
    silent = sum(bool(r["impossible"]) for r in rows)
    out["asked_keeps_of_its_right_pointings"] = {"kept": sum(r["ends"]["asked"] is not None for r in right),
                                                 "of": len(right)}
    out["n"] = {"the_page_does_not_answer": silent, "the_page_answers": len(rows) - silent,
                "complete": silent == edge.EACH and len(rows) - silent == edge.EACH,
                "unreadable": sum(bool(r.get("unreadable")) for r in rows),
                "options_differ_from_edge_1": sum(r.get("same_options_as_edge_1") is False for r in rows)}
    return out


def tally(by_reader: dict) -> dict:
    readers = {tag: count(rows) for tag, rows in by_reader.items()}
    big = readers.get(BIGGEST)
    if big is None or not big["n"]["complete"]:
        return {"readers": readers, "bars": None,
                "by_the_rules": f"unresolved: the {BIGGEST} reader's 300 rows are not all here"}
    kept = big["asked_keeps_of_its_right_pointings"]
    z1 = big["asked"]["right_acts"] >= BARS["Z1"]
    z2 = big["asked"]["says_so_where_the_page_does_not_answer"] >= BARS["Z2"]
    z3 = kept["of"] > 0 and kept["kept"] / kept["of"] >= BARS["Z3"]
    if z1 and z2 and z3:
        rule = "all three met: the edge is mostly a matter of size; the asked edge in the 7B reader is frozen and tried on pages it has not seen"
    elif z1 and z2:
        rule = "Z1 and Z2 met, Z3 missed: it buys the edge by refusing. A blunt veto at a larger size"
    else:
        rule = "Z1 or Z2 missed: size does not buy the edge either. It stays the open problem"
    return {"readers": readers,
            "bars": {"Z1": {"result": big["asked"]["right_acts"], "needs": BARS["Z1"], "met": z1},
                     "Z2": {"result": big["asked"]["says_so_where_the_page_does_not_answer"], "needs": BARS["Z2"], "met": z2},
                     "Z3": {"result": kept, "needs": BARS["Z3"], "met": z3}},
            "by_the_rules": rule}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="gates.edge_size", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--model", required=True)
    r.add_argument("--tag", required=True)
    r.add_argument("--data", required=True)
    r.add_argument("--rows", required=True)
    r.add_argument("--part", type=int, default=0)
    r.add_argument("--of", type=int, default=1)
    r.add_argument("--out", required=True)
    t = sub.add_parser("tally")
    t.add_argument("--shards", required=True)
    t.add_argument("--base", required=True, help="EDGE-1's rows: the 1.5B model's numbers")
    t.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    if args.cmd == "run":
        with open(args.data, "rb") as fh:
            qs = questions(json.loads(fh.read()), args.rows)
        from wake.belief import LlamaBelief
        res = run_shard(LlamaBelief(args.model), qs, args.part, args.of, log=lambda s: print(s, flush=True))
        res["tag"] = args.tag
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False)
        return 0

    by_reader, seconds = {"qwen-1.5b (EDGE-1)": _rows(args.base)}, {}
    for path in sorted(glob.glob(os.path.join(args.shards, "edge3_*.json"))):
        with open(path, encoding="utf-8") as fh:
            shard = json.load(fh)
        by_reader.setdefault(shard["tag"], []).extend(shard["rows"])
        seconds[shard["tag"]] = seconds.get(shard["tag"], 0.0) + shard["seconds"]
    result = {"study": "the edge and the size of the reader (a pilot)", "practice": True,
              "forecast": "PREREG/EDGE-3.md", "commit": os.environ.get("GITHUB_SHA", ""),
              "when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "tally": tally(by_reader),
              "seconds_a_question": {tag: round(s / max(1, len(by_reader[tag])), 1) for tag, s in seconds.items()}}
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1, ensure_ascii=False)
    with open(args.out.replace(".json", "_rows.jsonl"), "w", encoding="utf-8") as fh:
        for tag, rows in by_reader.items():
            if tag != "qwen-1.5b (EDGE-1)":
                for row in rows:
                    fh.write(json.dumps(dict(row, reader=tag), ensure_ascii=False) + "\n")
    print("EDGE-3 " + json.dumps(result["tally"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
