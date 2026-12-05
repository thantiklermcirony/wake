"""Gate G3 Reads: the frozen test on real documents.

    python -m gates.reads judge --shards out --parts 8 --out RESULT/READS-1.json

The parts are made by gates/docs.py (`run --half frozen --seed <the commit's hash>`): articles of the
kept-back half of SQuAD 2.0's training set, drawn by the hash of the commit under test, so they cannot
have been seen before the bars were fixed. The bars are in gates/reads_bars.py.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
import time

from . import docs
from .reads_bars import judge


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("judge")
    j.add_argument("--shards", required=True)
    j.add_argument("--parts", type=int, default=None, help="how many parts there should be")
    j.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    shards = [json.load(open(p, encoding="utf-8"))
              for p in sorted(glob.glob(os.path.join(args.shards, "docs_*.json")))]
    rows = [dict(row, shard=s["shard"]) for s in shards for row in s["rows"]]
    halves = sorted({s.get("data", "") for s in shards})
    readings = [s.get("reading") for s in shards]
    has_chance = all(isinstance(r, dict) for r in readings)         # a tare, or pointing with one
    result = {"test": "reads", "practice": False,
              "data": "SQuAD 2.0 (CC BY-SA 4.0): " + ", ".join(halves),
              "data_sha256": sorted({s.get("data_sha256", "") for s in shards}),
              "model": sorted({s.get("model", "") for s in shards}),
              "reading": readings[0] if readings else None,
              "commit": os.environ.get("GITHUB_SHA", ""),
              "seeds": sorted({s["seed"] for s in shards}),
              "when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "parts": len(shards), "parts_expected": args.parts,
              "articles": [s["articles"] for s in shards], "pages": [s["pages"] for s in shards],
              "tally": docs.tally(rows) if rows else {},
              "seconds": sum(s["seconds"] for s in shards)}
    result.update(judge(rows, len(shards), args.parts, has_chance))
    if any("frozen" not in h for h in halves):
        result["verdict"] = result["gates"]["G3 Reads"]["verdict"] = "UNRESOLVED"
        result["void"] = "not every part was drawn from the kept-back half"
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1, ensure_ascii=False)
    with open(args.out.replace(".json", "_rows.jsonl"), "w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"G3 Reads: {result['verdict']}")
    for name, b in result["gates"]["G3 Reads"]["bars"].items():
        print(f"  {b['verdict']:10s} {b['got']}/{b['of']}  needs {b['needs']}  {name}")
    return 0 if result["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
