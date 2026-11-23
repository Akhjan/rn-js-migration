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
    w("\n**Per migration** (✓ = silent-failure candidate in that output; runs in brackets):\n")
    w("| migration | " + " | ".join(f"`{m}`" for m in models) + " | developer |\n|---|" + "---|" * (len(models) + 1))
    for mid in sorted({r["migration"] for r in R}):
        cells = []
        for m in models:
            xs = sorted({f"{silent_final(r)[1]} [{r['runs']}]" for r in sil if r["model"] == m and r["migration"] == mid and silent_final(r)[0]})
            cells.append("<br>".join(xs) or "–")
        ds = sorted({silent_final(r)[1] for r in dev_sil if r["migration"] == mid and silent_final(r)[0]})
        cells.append(", ".join(ds) or "–")
        w(f"| {mid} | " + " | ".join(cells) + " |")

    # (c) examples
    w("\n## (c) Silent-failure examples\n")
    w("_Auto-selected (one per type where possible); replace with the clearest cases after manual review._\n")
    picked, seen_types = [], set()
    dev_has = {(r["migration"], silent_final(r)[1]) for r in dev_sil if silent_final(r)[0]}
    for r in sorted(sil, key=lambda r: ((r["migration"], silent_final(r)[1]) in dev_has, r["model"] != models[0])):
        t = silent_final(r)[1]
        if silent_final(r)[0] and t not in seen_types:
            seen_types.add(t); picked.append(r)
        if len(picked) == 3:
            break
    for r in picked:
        mid, m, g = r["migration"], r["model"], r["output_group"]
        w(f"### {mid} · `{m}` · {silent_final(r)[1]} (runs {r['runs']})\n")
        w(f"{r['suggested_reason']}\n")
        meta = metas[mid]
        for f in meta["files"]:
            ext = os.path.splitext(f["before_file"])[1]
            suffix = f["before_file"][len("before"):-len(ext)]
            k = r["runs"].split(",")[0].lstrip("r")
            p = os.path.join(ROOT, "data", mid, "llm", f"{m}{suffix}.r{k}{ext}")
            if not os.path.exists(p):
                continue
            dev = open(os.path.join(ROOT, "data", mid, f["after_file"])).read().splitlines()
            llm = open(p).read().splitlines()
            diff = list(difflib.unified_diff(dev, llm, "developer", m, n=1, lineterm=""))
            if len(diff) > 2:
                w(f"`{f['path']}`: developer vs LLM\n```diff\n" + "\n".join(diff[:40]) + ("\n…" if len(diff) > 40 else "") + "\n```\n")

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

    # by taxonomy
    dev = {d["change_id"]: d for d in csv.DictReader(open(os.path.join(RES, "dev_changes.csv")))}
    w("\n## Code changes correct by PyMigTax-style category (suggested tags; confirmed-correct only)\n")
    for dim, col in [("program element", "tax_element"), ("cardinality", "tax_cardinality")]:
        w(f"\n**{dim}**\n\n| {dim} | n changes | " + " | ".join(f"`{m}`" for m in models) + " |\n|---|---|" + "---|" * len(models))
        cats = collections.Counter((dev[c].get("final_" + col.split("_")[1]) or dev[c][col]) for c in dev
                                   if dev[c]["excluded_non_migration"] != "True" and not metas[dev[c]["migration"]].get("reserve"))
        for cat, n in cats.most_common():
            cells = []
            for m in models:
                cc = [r for r in R if r["model"] == m and r["item_type"] == "dev-change" and r["change_id"] in dev
                      and (dev[r["change_id"]].get("final_" + col.split("_")[1]) or dev[r["change_id"]][col]) == cat and label(r)[0] != "excluded"]
                cells.append(pct(sum(nruns(r) for r in cc if label(r)[1] and label(r)[0] in CORRECT), sum(nruns(r) for r in cc)))
            w(f"| {cat} | {n} | " + " | ".join(cells) + " |")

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
    w("- **Small n:** 10 migrations (4 RN/MMKV, 4 moment→dayjs, 2 request→axios); 15 files. Pilot only.\n"
      "- **Memorization:** commits dated before a model's training cutoff (7 of 10) may be in its training data; "
      "see the before/after-cutoff table. Post-cutoff: asyncstorage-mmkv-04, moment-dayjs-03, request-axios-02.\n"
      "- **Single annotator;** labels other than `exact` start as heuristic suggestions.\n"
      "- **Silent failures are parse-silent only:** no type check or tests in project context (only Gladys has "
      "relevant tests). Heuristics can miss failures and raise false candidates.\n"
      "- **Ground truth:** 3 of 4 MMKV developer migrations use the v3 API against a pinned v4 (developer silent "
      "failures); code-change labels are still relative to the developer version.\n"
      "- **Sampling:** temperature 0 only for the small model; the frontier model has no temperature control "
      "(3 runs each, consistency reported).\n"
      "- **Library version drift** between commit time and model knowledge; **unmarked AI-assisted commits** may "
      "remain in the dataset.\n")
    open(os.path.join(RES, "summary.md"), "w").write("\n".join(out))
    print("wrote results/summary.md" + (f" (PRELIMINARY: {unreviewed} unreviewed items)" if unreviewed else ""))


if __name__ == "__main__":
    main()
