"""Fetch one GGUF model file for a gate run.

    python -m gates.fetch_model --repo Qwen/Qwen2.5-1.5B-Instruct-GGUF --pattern q4_k_m --dir models

Prints the local path on the last line. Skips the download when the file is
already there (the CI cache).
"""
from __future__ import annotations

import argparse
import os
import sys


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--pattern", default="q4_k_m", help="text the file name must contain")
    ap.add_argument("--dir", default="models")
    args = ap.parse_args(argv)

    from huggingface_hub import hf_hub_download, list_repo_files
    files = [f for f in list_repo_files(args.repo)
             if f.lower().endswith(".gguf") and args.pattern.lower() in f.lower()
             and "-of-" not in f.lower()]
    if not files:
        print(f"No single-file GGUF containing '{args.pattern}' in {args.repo}", file=sys.stderr)
        return 1
    name = sorted(files, key=len)[0]
    local = os.path.join(args.dir, name)
    if not os.path.exists(local):
        os.makedirs(args.dir, exist_ok=True)
        local = hf_hub_download(args.repo, name, local_dir=args.dir)
    print(f"{args.repo}/{name}", file=sys.stderr)
    print(local)
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write(f"path={local}\nname={args.repo}/{name}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
