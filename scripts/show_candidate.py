#!/usr/bin/env python3
"""Print a candidate commit's message, source-file diffs and post-commit file lengths.

Usage: python3 scripts/show_candidate.py <repo> <sha> [--no-diff]
Reads the cached .patch written by screen.py; fetches file lengths from raw.githubusercontent.com.
"""
import os, re, sys, urllib.request

sys.path.insert(0, os.path.dirname(__file__))
from screen import fetch_patch, SRC_EXT, NON_SRC

repo, sha = sys.argv[1], sys.argv[2]
p = fetch_patch(repo, sha)
msg = p.split("\n---\n", 1)[0]
lines = [l for l in msg.splitlines() if not l.startswith(("From ", "Date: "))]
print("\n".join(lines[:25])[:2500])
print("=" * 80)
for chunk in re.split(r"(?=^diff --git )", p, flags=re.M)[1:]:
    path = re.match(r"diff --git a/(.*) b/(.*)", chunk).group(2)
    if not SRC_EXT.search(path) or NON_SRC.search(path):
        print(f"[skipped non-source: {path}]")
        continue
    try:
        url = f"https://raw.githubusercontent.com/{repo}/{sha}/{path}"
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "x"}), timeout=20) as r:
            n = r.read().decode("utf-8", "replace").count("\n")
    except Exception as e:
        n = f"? ({e})"
    print(f"### {path}  (after: {n} lines)")
    if "--no-diff" not in sys.argv:
        print("\n".join(chunk.splitlines()[4:])[:6000])
