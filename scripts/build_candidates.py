#!/usr/bin/env python3
"""Build candidates.csv: every commit looked at, with keep/reject and a reason.

Stages:
  title    - search hit whose commit title was not a forward migration for the pair
             (e.g. MMKV -> AsyncStorage, MMKV v3 -> v4, unrelated). Only titles were read.
  auto     - rejected by scripts/screen.py facts (file counts, AI authorship, mixed diff).
  manual   - diff read by hand (scripts/show_candidate.py).
Inputs are the cached search TSVs and screening TSVs under .cache/ (regenerate with
scripts/gh_search.py and scripts/screen.py).
"""
import csv, glob, json, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
C = os.path.join(ROOT, ".cache")

QUERY_PAIR = {
    "AsyncStorage_mmkv": "asyncstorage-mmkv", "migrate_to_react-native-mmkv": "asyncstorage-mmkv",
    "replace_AsyncStorage_with_MMKV": "asyncstorage-mmkv", "async-storage_mmkv": "asyncstorage-mmkv",
    "replace_moment_with_dayjs": "moment-dayjs", "migrate_moment_to_dayjs": "moment-dayjs",
    "moment_to_dayjs": "moment-dayjs",
    "replace_request_with_axios": "request-axios", "request_to_axios": "request-axios",
}

# Decisions made after reading the diff (sha prefix -> (decision, reason)).
MANUAL = {
    "f7c48056": ("keep", "asyncstorage-mmkv-01"),
    "51e7be13": ("keep", "asyncstorage-mmkv-02"),
    "3726c18f": ("keep", "asyncstorage-mmkv-03"),
    "f7367b88": ("keep", "asyncstorage-mmkv-04"),
    "b8d1300b": ("reserve", "asyncstorage-mmkv-05 (reserve): developer also removed try/catch and renamed key (non-migration edits); student project"),
    "9636151f": ("keep", "moment-dayjs-01"),
    "8de2652c": ("keep", "moment-dayjs-02"),
    "fe32202c": ("keep", "moment-dayjs-03"),
    "73858941": ("keep", "moment-dayjs-04"),
    "58d573e9": ("reserve", "moment-dayjs-05 (reserve): source library is moment-timezone, not moment; developer also extracted a helper function"),
    "ca74ede4": ("keep", "request-axios-01"),
    "95bfbf9c": ("keep", "request-axios-02 (app/main.js excluded: only tweaks existing axios calls)"),
    "32557556": ("reject", "before-file already used MMKV (AsyncStorage only as Expo Go fallback); commit removes the fallback rather than migrating"),
    "734c09a7": ("reject", "migrates to a project-internal storage wrapper (Util/Storage), not to the MMKV API"),
    "786523ac": ("reject", "passes filters but adds non-migration change (encryptionKey); not selected, MMKV quota reached"),
    "ea78d21d": ("reject", "migrated file is 724 lines (> 300)"),
    "573973bf": ("reject", "AvDateRange.js is 436 lines (> 300); commit also adds a console.log"),
    "54e331d8": ("reject", "file is 322 lines (> 300) and diff is mostly Prettier reformatting"),
    "c0f718c6": ("reject", "mixed: also removes lodash and rewrites error handling"),
    "2ed8b5e2": ("reject", "mixed: Next.js upgrade, RSS feed removal, README/CI; no JS/TS migration in this commit"),
    "4ade3208": ("reject", "source library is moment-timezone, not moment; not selected"),
    "99869d4f": ("reject", "mixed: reformatting and destructuring refactors across files; adds console.log"),
    "5fb238a0": ("reject", "~30 Vue SFC files changed in the same commit (> 3 source files; .vue out of scope)"),
}

AI_REASON = "AI-authored or AI-assisted commit (author line or trailer names Claude/Copilot/Cursor/etc.); ground truth not human-written"


def load_screen():
    out = {}
    for f in ["screen_round1b.tsv", "screen_round2b.tsv"]:
        with open(os.path.join(C, f)) as fh:
            for row in csv.DictReader(fh, delimiter="\t"):
                out[row["sha"]] = row
    return out


def auto_reason(r):
    if r["n_src"] == "FETCH_FAIL":
        return "reject", "auto", "patch could not be fetched (HTTP 503 after retries)"
    if r["ai_trailer"] == "yes":
        return "reject", "auto", AI_REASON
    n_src, n_lib, n_other = int(r["n_src"]), int(r["n_lib"]), int(r["n_other"])
    if n_src == 0:
        return "reject", "auto", "no JS/TS source changes (only package.json/lockfiles/docs, tests, or other file types such as .vue)"
    if n_src > 3:
        return "reject", "auto", f"changes {n_src} non-test source files (> 3)"
    if n_lib == 0:
        return "reject", "auto", "no removed usage of the source library in the diff"
    if n_other > 0:
        return "reject", "auto", f"mixed: {n_other} changed source file(s) do not use the source library"
    return None


def main():
    screen = load_screen()
    salmc_shas = set()
    if os.path.exists(os.path.join(C, "cands_salmc.tsv")):
        salmc_shas = {l.split("\t")[2] for l in open(os.path.join(C, "cands_salmc.tsv"))}
    rows, seen = [], set()
    # 1. screened commits
    for sha, r in screen.items():
        seen.add(sha)
        source = "SALMC" if sha in salmc_shas else "github-search"
        prefix = sha[:8]
        if prefix in MANUAL:
            dec, reason = MANUAL[prefix]
            stage = "manual"
        else:
            a = auto_reason(r)
            if a:
                dec, stage, reason = a
            else:
                dec, stage = "reject", "auto"
                reason = "passed automatic filters; diff not reviewed by hand (per-pair quota reached)"
        rows.append([r["pair"], r["repo"], sha, f"https://github.com/{r['repo']}/commit/{sha}", source,
                     stage, dec, reason, r["title"]])
    # 2. title-stage rejects from searches
    for f in sorted(glob.glob(os.path.join(C, "search", "*.tsv"))):
        q = os.path.basename(f)[:-4]
        pair = QUERY_PAIR.get(q)
        for line in open(f):
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 4 or parts[1] in seen:
                continue
            seen.add(parts[1])
            rows.append([pair, parts[0], parts[1], f"https://github.com/{parts[0]}/commit/{parts[1]}",
                         f"github-search:{q}", "title", "reject",
                         "title not a forward migration for this pair (reverse direction, version upgrade, or unrelated)",
                         parts[3]])
    order = {"keep": 0, "reserve": 1, "reject": 2}
    stage_order = {"manual": 0, "auto": 1, "title": 2}
    rows.sort(key=lambda x: (x[0] or "", order[x[6]], stage_order[x[5]], x[1]))
    with open(os.path.join(ROOT, "candidates.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["pair", "repo", "commit_sha", "commit_url", "source", "stage", "decision", "reason", "title"])
        w.writerows(rows)
    from collections import Counter
    print(Counter((x[0], x[5], x[6]) for x in rows))
    print("auto reasons:", Counter(x[7][:40] for x in rows if x[5] == "auto"))


if __name__ == "__main__":
    main()
