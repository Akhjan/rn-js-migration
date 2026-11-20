#!/usr/bin/env python3
"""Automatic first-pass screening of candidate migration commits.

Input: TSV on stdin with columns  pair  repo  sha  [title]
Output: TSV on stdout with screening facts per commit; patches cached in .cache/patch/.

Fetches https://github.com/<repo>/commit/<sha>.patch (not counted against the REST API
quota). Computes:
  - src_files: changed JS/TS source files (excludes package.json, lockfiles, docs, configs)
  - lib_files: src files whose diff removes a source-library usage
  - other_files: src files whose diff does NOT touch the source library (sign of mixed commit)
  - added/removed lines over src files
  - ai_trailer: commit message has an AI co-author / generated-by trailer
"""
import os, re, sys, time, urllib.request

ROOT = os.path.join(os.path.dirname(__file__), "..")
PCACHE = os.path.join(ROOT, ".cache", "patch")
os.makedirs(PCACHE, exist_ok=True)

SRC_EXT = re.compile(r"\.(js|jsx|ts|tsx|mjs|cjs)$")
NON_SRC = re.compile(r"(package(-lock)?\.json|yarn\.lock|pnpm-lock\.yaml|bun\.lockb?|"
                     r"\.d\.ts$|\.config\.|jest\.setup|__mocks__|\.md$)")
TEST = re.compile(r"(\.test\.|\.spec\.|__tests__/)")

LIB_PATTERNS = {
    "asyncstorage-mmkv": re.compile(r"AsyncStorage|async-storage"),
    "moment-dayjs": re.compile(r"\bmoment\b"),
    "request-axios": re.compile(r"""require\(['"]request['"]\)|from ['"]request['"]|\brequest\s*\(|request\.(get|post|put|del|delete|patch)\b"""),
}
AI = re.compile(r"(Co-Authored-By:.*(Claude|Copilot|Cursor|Devin|Codex|GPT|Gemini|noreply@anthropic|openai))|"
                r"^From: .*(Claude|Copilot|Cursor|Devin|Codex|\[bot\]|noreply@anthropic)|Generated with \[?Claude|claude\.ai/code|🤖 Generated|AGENT-RUN|cursor\.com|copilot", re.I | re.M)


def fetch_patch(repo, sha):
    path = os.path.join(PCACHE, f"{repo.replace('/', '__')}__{sha}.patch")
    if os.path.exists(path):
        return open(path, encoding="utf-8", errors="replace").read()
    url = f"https://github.com/{repo}/commit/{sha}.patch"
    req = urllib.request.Request(url, headers={"User-Agent": "migration-pilot-research"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                txt = r.read().decode("utf-8", errors="replace")
            open(path, "w", encoding="utf-8").write(txt)
            time.sleep(1)
            return txt
        except urllib.error.HTTPError as e:
            if e.code == 429 or e.code >= 500:
                time.sleep(20 * (attempt + 1)); continue
            return None
        except Exception:
            time.sleep(5)
    return None


def parse(patch):
    """Return (message, {path: (added_lines[], removed_lines[])}, is_multi_patch)."""
    msg = patch.split("\n---\n", 1)[0]
    files = {}
    cur = None
    for line in patch.splitlines():
        if line.startswith("diff --git "):
            m = re.match(r"diff --git a/(.*) b/(.*)", line)
            cur = m.group(2) if m else None
            if cur: files[cur] = ([], [])
        elif cur and line.startswith("+") and not line.startswith("+++"):
            files[cur][0].append(line[1:])
        elif cur and line.startswith("-") and not line.startswith("---"):
            files[cur][1].append(line[1:])
    multi = patch.count("\nFrom ") > 0  # merge/multi-commit patches
    return msg, files, multi


def main():
    print("\t".join(["pair", "repo", "sha", "n_src", "n_lib", "n_other", "n_test", "added", "removed",
                     "ai_trailer", "lib_files", "other_files", "title"]))
    for row in sys.stdin:
        parts = row.rstrip("\n").split("\t")
        if len(parts) < 3 or parts[0].startswith("#"): continue
        pair, repo, sha = parts[:3]
        title = parts[3] if len(parts) > 3 else ""
        p = fetch_patch(repo, sha)
        if p is None:
            print("\t".join([pair, repo, sha, "FETCH_FAIL"] + [""] * 8 + [title])); continue
        msg, files, multi = parse(p)
        pat = LIB_PATTERNS[pair]
        src = {f: v for f, v in files.items() if SRC_EXT.search(f) and not NON_SRC.search(f)}
        tests = [f for f in src if TEST.search(f)]
        lib = [f for f, (a, r) in src.items() if any(pat.search(l) for l in r) and f not in tests]
        other = [f for f in src if f not in lib and f not in tests]
        added = sum(len(src[f][0]) for f in src if f not in tests)
        removed = sum(len(src[f][1]) for f in src if f not in tests)
        ai = "yes" if AI.search(msg) else ("multi" if multi else "no")
        print("\t".join([pair, repo, sha, str(len(src) - len(tests)), str(len(lib)), str(len(other)),
                         str(len(tests)), str(added), str(removed), ai, ",".join(lib),
                         ",".join(other)[:200], title]))
        sys.stdout.flush()


if __name__ == "__main__":
    main()
