#!/usr/bin/env python3
"""Phase 5: build results/summary.md from results/manual_review.csv (+ runs.jsonl, dev_changes.csv).

Final human labels (final_label / final_silent_failure / final_silent_type) take precedence. Where a row
needing review has no final label, the suggested label is used and the report is marked PRELIMINARY.
Counting unit: each LLM run is one migration attempt; identical outputs across runs share labels.
"""
import collections, csv, json, os, re, difflib, glob

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RES = os.path.join(ROOT, "results")
CORRECT = {"exact", "alternative", "refactored"}
INCORRECT = {"wrong-api", "not-attempted", "removed-incorrectly"}
PAIRS = ["asyncstorage-mmkv", "moment-dayjs", "request-axios"]
D_ = "data/"
EXAMPLES = [
 {"title": "moment-dayjs-02 (Gladys) · `gpt-6-luna` · missing-plugin/config",
  "why": "The developer registers the dayjs plugins the code needs; Luna registers none in any of the three files but keeps the calls that need them.",
  "blocks": [("developer, caldav/index.js", D_ + "moment-dayjs-02/after_caldav-index.js", ["dayjs.extend(duration);", "dayjs.extend(advancedFormat);"], "-"),
             ("gpt-6-luna, calendar.formaters.js (no dayjs.extend in any Luna file)", D_ + "moment-dayjs-02/llm/gpt-6-luna_calendar.formaters.r1.js",
              ["this.dayjs.duration(event.duration)", "parseInt(endDate.format('x'), 10)"], "+")],
  "evidence": "Wired as in the app, 5 of 6 project tests fail (`this.dayjs.duration is not a function`, `isBetween is not a function`, `Invalid time value` from `format('x')` returning \"x\"); the project's own test suite passes because the test file registers the plugins itself (scripts/run_gladys_tests.sh)."},
 {"title": "asyncstorage-mmkv-02 · `gpt-6-luna` · version-drift",
  "why": "react-native-mmkv 4.3.1 is installed. The developer uses the v4 API throughout; Luna creates the instance with v4's createMMKV() but removes keys with v3's delete().",
  "blocks": [("developer", D_ + "asyncstorage-mmkv-02/after.ts", ["createMMKV({ id: 'supabase-auth' })", "supabaseStorage.remove(key);"], "-"),
             ("gpt-6-luna", D_ + "asyncstorage-mmkv-02/llm/gpt-6-luna.r1.ts", ["const storage = createMMKV();", "storage.delete(key);"], "+")],
  "evidence": "Per the react-native-mmkv 4.x type definitions the instance has remove() and no delete(), so this line throws a TypeError whenever Supabase removes a stored key (e.g. on sign-out). Parses fine. (Not executed; based on the published types.)"},
 {"title": "request-axios-01 · `gpt-6.2-astra` (all 3 runs) · other",
  "why": "With request, an array cookie header worked. axios 0.19.2 merges an array header into an object. The developer joins the cookies into one string; Astra keeps the array.",
  "blocks": [("developer", D_ + "request-axios-01/after.js", ['this._sSAPCookie = "";', 'this._sSAPCookie += oResponse.headers["set-cookie"][i] + ";";'], "-"),
             ("gpt-6.2-astra", D_ + "request-axios-01/llm/gpt-6.2-astra.r1.js", ['this._sSAPCookie = oResponse.headers["set-cookie"];', 'headers["cookie"] = this._sSAPCookie;'], "+")],
  "evidence": "Against a local server the request carries `cookie: [object Object]` (scripts/run_adt_harness.sh), so the SAP session is lost and CSRF-protected uploads would be rejected. The only silent failure found in Astra's output."},
]
UNFIT_OBSERVATIONS = [
 ("Target-library version drift", "asyncstorage-mmkv-01/-03/-04 (23 version-corrected rows): the needed change depends on which version of the *target* library is installed (v3 `new MMKV`/`delete` vs v4 `createMMKV`/`remove`). The taxonomy maps source to target APIs and has no axis for the target's own version."),
 ("Plugin registration as a prerequisite", "moment-dayjs (e.g. -02 C1/C2, -01 C1): `dayjs.extend(plugin)` adds no call-site mapping; it enables other mapped calls elsewhere (even in another file). It fits no element type well (closest: config), and its absence only shows at the call sites."),
 ("Behavioural defaults", "request-axios-01 C19 / -02 C2+C3: `validateStatus` exists because request resolves on every HTTP status and axios rejects non-2xx. It is a 0:1 configuration change that encodes an error-handling difference, not an API replacement."),
 ("Data-representation differences", "request-axios-01 C5: joining `set-cookie` into a string is needed because axios 0.19.2 serialises array headers differently; no API element changes."),
 ("Immutability", "moment-dayjs-02 C13: `startDate.set(...)` becomes `startDate = startDate.set(...)`. Same API name and arguments; the change is a new assignment because dayjs objects are immutable."),
]


def rows():
    return list(csv.DictReader(open(os.path.join(RES, "manual_review.csv"))))


def label(r):
    if r["final_label"].strip():
        return r["final_label"].strip(), True
    return r["suggested_label"], r["label_status"] == "auto"


def silent_final(r):
    """(is_silent, type, reviewed)"""
    if r["final_silent_failure"].strip():
        yes = r["final_silent_failure"].strip().lower() in ("yes", "y", "true", "1")
        return yes, (r["final_silent_type"].strip() or r["suggested_label"]), True
    return True, r["suggested_label"], False


def pct(a, b):
    return f"{100 * a / b:.0f}% ({a}/{b})" if b else "n/a"


def main():
    R = rows()
    runs = [json.loads(l) for l in open(os.path.join(RES, "runs.jsonl"))]
    real = [r for r in runs if not r.get("smoke")]
    metas = {json.load(open(p))["id"]: json.load(open(p)) for p in glob.glob(os.path.join(ROOT, "data", "*", "meta.json"))}
    cfg = {m["name"]: m for m in json.load(open(os.path.join(ROOT, "scripts", "models.json")))["models"]}
    models = sorted({r["model"] for r in R if r["model"] != "DEVELOPER"},
                    key=lambda m: 0 if cfg.get(m, {}).get("role") == "frontier" else 1)
    nruns = lambda r: len([x for x in r["runs"].split(",") if x]) or 1
    unreviewed = sum(1 for r in R if r["label_status"] == "suggestion" and not (r["final_label"].strip() or r["final_silent_failure"].strip()))
    total_review = sum(1 for r in R if r["label_status"] == "suggestion")
    out = []
    w = out.append
    w("# Results: silent failures in LLM library migrations (JS/TS, React Native)\n")
    if unreviewed:
        w(f"> **PRELIMINARY: {unreviewed} of {total_review} items still carry automatic suggestions, not human "
          f"labels.** Numbers below will change after manual review of `results/manual_review.csv`. "
          f"Only `exact` matches (identical normalised code) are automatic; every other label is a suggestion.\n")
    w(f"Models: " + ", ".join(f"`{m}` ({cfg[m]['role']}, effort {cfg[m]['effort']}, temperature "
                               f"{cfg[m]['temperature'] if cfg[m]['temperature'] is not None else 'not supported'})" for m in models))
    dates = sorted(r["date"][:10] for r in real)
    w(f"  \nRun dates: {dates[0]} to {dates[-1]}. Migrations: {len({r['migration'] for r in R})} (10 main). "
      f"Counting unit: one LLM run = one migration attempt.\n")

    # (a) code changes correct
    w("## (a) Code changes correct\n")
    w("Confirmed = automatic `exact` match or a human `final_label`. Rows that still carry only a suggestion "
      "are counted as *pending*, never as correct.\n")
    w("For MMKV -01/-03/-04 the reference is version-corrected (the developer's v3 calls replaced by the v4 API "
      "installed at the commit; see SCORING.md). The last column leaves those changes out, which keeps the number "
      "comparable to a developer-only protocol.\n")
    w("| model | correct (confirmed) | incorrect (confirmed) | pending review | migrations fully correct (confirmed)* | correct, excluding version-corrected changes |\n|---|---|---|---|---|---|")
    mig_status = collections.defaultdict(collections.Counter)
    for m in models:
        cc = [r for r in R if r["model"] == m and r["item_type"] == "dev-change" and label(r)[0] != "excluded"]
        tot = sum(nruns(r) for r in cc)
        conf = [r for r in cc if label(r)[1]]
        ok = sum(nruns(r) for r in conf if label(r)[0] in CORRECT)
        bad = sum(nruns(r) for r in conf if label(r)[0] in INCORRECT)
        pend = sum(nruns(r) for r in cc if not label(r)[1])
        mr = [r for r in R if r["model"] == m and r["item_type"] == "migration"]
        for r in mr:
            mig_status[m][label(r)[0] if label(r)[1] else "pending"] += nruns(r)
        full = sum(n for st, n in mig_status[m].items() if st in ("correct", "correct-with-extra-changes"))
        nv = [r for r in cc if r.get("version_corrected") != "yes"]
        okv = sum(nruns(r) for r in nv if label(r)[1] and label(r)[0] in CORRECT)
        w(f"| `{m}` | {pct(ok, tot)} | {pct(bad, tot)} | {pct(pend, tot)} | {pct(full, sum(mig_status[m].values()))} | {pct(okv, sum(nruns(r) for r in nv))} |")
    w("")
    w("**Version-corrected changes** (where the developer's committed code would not run on the installed library):\n")
    w("| model | confirmed correct vs the corrected (v4) reference | LLM wrote a v3-only call | other / pending |\n|---|---|---|---|")
    for m in models:
        vc = [r for r in R if r["model"] == m and r["item_type"] == "dev-change" and r.get("version_corrected") == "yes"]
        v4 = sum(nruns(r) for r in vc if label(r)[1] and label(r)[0] in CORRECT)
        # an LLM-added line with a v3-only construct (new MMKV, MMKV import/require, .delete on an MMKV instance)
        v3call = re.compile(r"new\s*(\w+\.)?MMKV\(|\b(mmkv|storage|storageInstance|native|_mmkv|instance)\.delete\(|import\s*\{\s*MMKV\s*\}|\{\s*MMKV\s*\}\s*=\s*require")
        v3 = sum(nruns(r) for r in vc if not (label(r)[1] and label(r)[0] in CORRECT) and
                 v3call.search("\n".join(l[2:] for l in r["llm_code"].splitlines() if l.startswith("+ "))))
        w(f"| `{m}` | {v4} | {v3} | {sum(nruns(r) for r in vc) - v4 - v3} |")
    w("\n\\* `correct` or `correct-with-extra-changes`. Paper reference (GPT-4o, Python, 2024 models): ~94% of code "
      "changes and ~57% of migrations correct.\n")

    # (b) silent failures
    w("## (b) Silent failures\n")
    w("An output is a silent failure if it parses (type check not run in project context, so these are "
      "*parse-silent*), yet is wrong for the project's pinned library versions. See SCORING.md.\n")
    n_unconf = sum(1 for r in R if r["item_type"].startswith("silent-failure") and not r["final_silent_failure"].strip())
    if n_unconf:
        w(f"_{n_unconf} silent-failure rows are heuristic **candidates** not yet confirmed by the reviewer; "
          "they are counted below until marked `no`._\n")
    sil = [r for r in R if r["item_type"] == "silent-failure"]
    w("| model | runs with ≥1 silent failure | silent failures (migration × type) | by type |\n|---|---|---|---|")
    for m in models:
        mine = [r for r in sil if r["model"] == m and silent_final(r)[0]]
        all_runs = sum(nruns(r) for r in R if r["model"] == m and r["item_type"] == "migration")
        run_keys = set()
        for r in mine:
            for k in r["runs"].split(","):
                run_keys.add((r["migration"], k))
        mt = {(r["migration"], silent_final(r)[1]) for r in mine}
        bytype = collections.Counter(t for _, t in mt)
        w(f"| `{m}` | {pct(len(run_keys), all_runs)} | {len(mt)} | " + ", ".join(f"{t}: {n}" for t, n in bytype.most_common()) + " |")
    w("\n**By pair** (migration × type, counted once per model):\n")
    w("| pair | " + " | ".join(f"`{m}`" for m in models) + " | developer |\n|---|" + "---|" * (len(models) + 1))
    dev_sil = [r for r in R if r["item_type"] == "silent-failure (developer)"]
    for p in PAIRS:
        cells = []
        for m in models:
            mt = {(r["migration"], silent_final(r)[1]) for r in sil if r["model"] == m and silent_final(r)[0] and r["migration"].startswith(p)}
            cells.append(", ".join(f"{t} ×{n}" for t, n in collections.Counter(t for _, t in mt).items()) or "0")
        dmt = {(r["migration"], silent_final(r)[1]) for r in dev_sil if silent_final(r)[0] and r["migration"].startswith(p)}
        cells.append(", ".join(f"{t} ×{n}" for t, n in collections.Counter(t for _, t in dmt).items()) or "0")
        w(f"| {p} | " + " | ".join(cells) + " |")
    w("\n**Per migration** (confirmed silent failures by type; runs in brackets):\n")
    w("| migration | " + " | ".join(f"`{m}`" for m in models) + " | developer |\n|---|" + "---|" * (len(models) + 1))
    for mid in sorted({r["migration"] for r in R}):
        cells = []
        for m in models:
            xs = sorted({f"{silent_final(r)[1]} [{r['runs']}]" for r in sil if r["model"] == m and r["migration"] == mid and silent_final(r)[0]})
            cells.append("<br>".join(xs) or "–")
        ds = sorted({silent_final(r)[1] for r in dev_sil if r["migration"] == mid and silent_final(r)[0]})
        cells.append(", ".join(ds) or "–")
        w(f"| {mid} | " + " | ".join(cells) + " |")

    # (c) examples: curated; every code line is read from the data files, never typed here
    w("\n## (c) Silent-failure examples\n")
    w("Three confirmed silent failures. In each diff, `-` lines are the developer's (reference) code and `+` lines the LLM's; "
      "every line is copied from the file named, line number in brackets.\n")
    for ex in EXAMPLES:
        w(f"### {ex['title']}\n")
        w(ex["why"] + "\n")
        lines = []
        for blabel, path, needles, sign in ex["blocks"]:
            src = open(os.path.join(ROOT, path)).read().splitlines()
            lines.append(f"# {blabel} ({path.split('data/')[-1]})")
            for nd in needles:
                hit = next(((i, l) for i, l in enumerate(src, 1) if nd in l), None)
                if hit is None:
                    raise SystemExit(f"example line not found: {nd!r} in {path}")
                lines.append(f"{sign} {hit[1].strip()}    [{hit[0]}]")
        w("```diff\n" + "\n".join(lines) + "\n```\n")
        w(ex["evidence"] + "\n")

    # migration-level status
    w("## Migration-level status\n")
    statuses = ["correct", "correct-with-extra-changes", "partially-correct", "incorrect", "syntax-error", "response-failure", "pending"]
    w("| model | " + " | ".join(statuses) + " |\n|---|" + "---|" * len(statuses))
    for m in models:
        w(f"| `{m}` | " + " | ".join(str(mig_status[m].get(s, 0)) for s in statuses) + " |")

    # by pair
    w("\n## Code changes correct by pair (confirmed only)\n")
    w("| pair | " + " | ".join(f"`{m}`" for m in models) + " |\n|---|" + "---|" * len(models))
    for p in PAIRS:
        cells = []
        for m in models:
            cc = [r for r in R if r["model"] == m and r["item_type"] == "dev-change" and r["migration"].startswith(p) and label(r)[0] != "excluded"]
            cells.append(pct(sum(nruns(r) for r in cc if label(r)[1] and label(r)[0] in CORRECT), sum(nruns(r) for r in cc))
                         + f", {sum(nruns(r) for r in cc if not label(r)[1])} pending")
        w(f"| {p} | " + " | ".join(cells) + " |")

    # by taxonomy (automatic tags; the reviewer did not confirm taxonomy tags)
    dev = {d["change_id"]: d for d in csv.DictReader(open(os.path.join(RES, "dev_changes.csv")))}
    reviewed_tags = sum(1 for d in dev.values() if d["final_element"] or d["final_cardinality"] or d["final_properties"] or d["fits_taxonomy"])
    w("\n## Code changes correct by PyMigTax-style category\n")
    w(f"_Tags are automatic suggestions from score.py; {reviewed_tags} of {len(dev)} developer changes have reviewer-confirmed tags. "
      "Excluded (non-migration) changes are left out._\n")
    tag = lambda c, col: dev[c].get("final_" + col.split("_")[1]) or dev[c][col]
    for dim, col in [("program element", "tax_element"), ("cardinality", "tax_cardinality"), ("property", "tax_properties")]:
        w(f"\n**{dim}**\n\n| {dim} | " + " | ".join(f"`{m}` correct" for m in models) + " |\n|---|" + "---|" * len(models))
        cats = collections.Counter()
        for c in dev:
            for t in (tag(c, col).split("; ") if col == "tax_properties" else [tag(c, col)]):
                cats[t or "(none)"] += 1
        for cat, n in cats.most_common():
            cells = []
            for m in models:
                cc = [r for r in R if r["model"] == m and r["item_type"] == "dev-change" and r["change_id"] in dev and label(r)[0] != "excluded"
                      and cat in ((tag(r["change_id"], col).split("; ") or ["(none)"]) if col == "tax_properties" else [tag(r["change_id"], col)])
                      or (r["model"] == m and r["item_type"] == "dev-change" and r["change_id"] in dev and label(r)[0] != "excluded"
                          and cat == "(none)" and not tag(r["change_id"], col))]
                cells.append(pct(sum(nruns(r) for r in cc if label(r)[1] and label(r)[0] in CORRECT), sum(nruns(r) for r in cc)))
            w(f"| {cat} | " + " | ".join(cells) + " |")

    # doesn't fit PyMigTax
    w("\n## Changes that don't fit PyMigTax\n")
    unfit = [d for d in dev.values() if d["fits_taxonomy"].strip().lower() in ("no", "n", "false", "0")]
    if unfit:
        w("Tagged by the reviewer as not fitting:\n")
        for d in unfit:
            w(f"- `{d['change_id']}` ({d['file']}): {d['notes'] or 'no note'}")
    else:
        w(f"**Reviewer-tagged: none.** The `fits_taxonomy` column in results/dev_changes.csv is empty for all {len(dev)} "
          "developer changes (the review page did not ask for taxonomy tags), so there is no reviewer-tagged list.\n")
    w("\nAnalyst observations (not reviewer-tagged), change kinds the taxonomy's element/cardinality/property axes "
      "describe poorly:\n")
    for o in UNFIT_OBSERVATIONS:
        w(f"- **{o[0]}**: {o[1]}")
    w("")

    # consistency
    w("\n## Run-to-run consistency\n")
    auto = json.load(open(os.path.join(RES, "auto_scores.json")))
    for m in models:
        d = [(mid, v["models"][m]["distinct_outputs"], len(v["models"][m]["runs"])) for mid, v in auto["migrations"].items() if m in v["models"]]
        w(f"- `{m}`: distinct outputs per migration: " + ", ".join(f"{mid.split('-', 1)[1] if False else mid} {a}/{b}" for mid, a, b in d))

    # memorization split
    w("\n## Before vs after training cutoff\n")
    w("| model | cutoff | confirmed-correct code changes, commits before cutoff | after cutoff |\n|---|---|---|---|")
    for m in models:
        cut = cfg[m]["knowledge_cutoff"]
        pre, post = [], []
        for r in R:
            if r["model"] == m and r["item_type"] == "dev-change" and label(r)[0] != "excluded":
                (pre if metas[r["migration"]]["commit_date"][:10] <= cut else post).append(r)
        f = lambda xs: pct(sum(nruns(r) for r in xs if label(r)[1] and label(r)[0] in CORRECT), sum(nruns(r) for r in xs))
        w(f"| `{m}` | {cut} | {f(pre)} | {f(post)} |")

    # cost
    w("\n## API usage and cost\n")
    w("| model (returned ID) | calls | input tokens | output tokens | reasoning tokens | cost (USD) |\n|---|---|---|---|---|---|")
    agg = collections.defaultdict(lambda: collections.Counter())
    for r in real:
        a = agg[(r["model_requested"], r.get("model_returned"))]
        a["calls"] += 1; a["in"] += r.get("input_tokens") or 0; a["out"] += r.get("output_tokens") or 0
        a["reason"] += r.get("reasoning_tokens") or 0; a["cost"] += r.get("cost_usd") or 0
    for (req, ret), a in agg.items():
        w(f"| `{req}` ({ret}) | {a['calls']} | {a['in']} | {a['out']} | {a['reason']} | {a['cost']:.4f} |")
    w(f"\nTotal: ${sum(a['cost'] for a in agg.values()):.4f}. Per-call records: `results/runs.jsonl`.\n")

    # threats
    w("## Threats to validity\n")
    w("- **Small n:** 10 migrations (4 React Native/MMKV, 4 moment→dayjs, 2 request→axios; 15 files), 2 models. A pilot; "
      "no statistical claims.\n"
      "- **Memorization:** 7 of 10 commits predate both models' training cutoff (2026-05-18) and may be in their training data; "
      "post-cutoff: asyncstorage-mmkv-04, moment-dayjs-03, request-axios-02 (see the before/after-cutoff table).\n"
      "- **Single annotator:** all 231 non-automatic labels are one reviewer's. The review page showed suggested labels, which "
      "can anchor judgement; one suggestion was found to be wrong during the consistency check (Luna's `dayjs/plugin/diff`) "
      "and 17 labels were revised by the reviewer after that check (results/label_corrections.json).\n"
      "- **Ground truth:** 3 of 4 MMKV developer migrations use the v3 API against an installed v4. Code changes there are judged "
      "against a version-corrected reference (only the API names changed); the developer's versions are reported as developer "
      "silent failures. Without the correction, an LLM repeating the developer's bug would have scored as correct.\n"
      "- **What 'silent' was checked against:** parsing for all outputs; no type check in project context. Behaviour was "
      "executed for 3 migrations only (Gladys tests, request-axios-01 and -02 harnesses); other silent failures come from "
      "heuristics, published type definitions and repository history, so some may be missed.\n"
      "- **One file per prompt** (as in the original protocol): models cannot see callers in other files (e.g. Luna updated the "
      "caller inside AdtClient.js, but 8 callers elsewhere still read `statusCode`). This penalises cross-file migrations.\n"
      "- **Taxonomy tags are automatic**, not reviewer-confirmed; category breakdowns are indicative only.\n"
      "- **Sampling:** the small model ran at temperature 0 (1 run); the frontier model accepts no temperature, so it ran 3 times "
      "per file (run-to-run consistency reported).\n"
      "- **Dataset:** commits explicitly marked as AI-written were excluded, but unmarked AI-assisted commits may remain; library "
      "versions at commit time differ from what each model knows best.\n")
    open(os.path.join(RES, "summary.md"), "w").write("\n".join(out))
    sanity(R, metas)
    print("wrote results/summary.md" + (f" (PRELIMINARY: {unreviewed} unreviewed items)" if unreviewed else ""))


def sanity(R, metas):
    lines = ["SANITY CHECK (results/manual_review.csv)"]
    main = sorted(m for m, v in metas.items() if not v.get("reserve"))
    devc = list(csv.DictReader(open(os.path.join(RES, "dev_changes.csv"))))
    lines.append(f"migrations: {len(main)} (reserves not scored: {sorted(m for m, v in metas.items() if v.get('reserve'))})")
    lines.append(f"developer code changes: {len(devc)} ({sum(d['excluded_non_migration'] == 'True' for d in devc)} pre-excluded as non-migration)")
    lines.append(f"review rows: {len(R)}  (needed a human label: {sum(r['label_status'] == 'suggestion' for r in R)}, "
                 f"auto-matched exact: {sum(r['label_status'] == 'auto' for r in R)}, of which human-checked: "
                 f"{sum(r['label_status'] == 'auto' and bool(r['final_label'].strip()) for r in R)})")
    by = collections.Counter()
    for r in R:
        v = r["final_silent_failure"] if r["item_type"].startswith("silent") else (r["final_label"] or (r["suggested_label"] + " [auto]" if r["label_status"] == "auto" else ""))
        by[(r["item_type"], v or "MISSING")] += 1
    lines.append("labels per category:")
    for (t, v), n in sorted(by.items()):
        lines.append(f"  {t:28} {v:30} {n}")
    missing = [r["item_id"] for r in R if r["label_status"] == "suggestion" and not (r["final_label"].strip() or r["final_silent_failure"].strip())]
    lines.append(f"rows with missing labels: {len(missing)}" + ("" if not missing else "\n  " + "\n  ".join(missing)))
    bad = [r["item_id"] for r in R if r["item_type"].startswith("silent") and r["final_silent_failure"] == "yes" and not (r["final_silent_type"] or r["suggested_label"])]
    lines.append(f"silent failures marked yes without a type: {len(bad)}")
    txt = "\n".join(lines)
    print(txt)
    open(os.path.join(RES, "sanity_check.txt"), "w").write(txt + "\n")


if __name__ == "__main__":
    main()
