#!/usr/bin/env python3
"""Build tools/review/data.json for the interactive review page (tools/review/index.html).

Packs results/manual_review.csv plus, per distinct output, metadata and full unified diffs
(before -> developer, developer -> LLM) so the reviewer never has to open files.
Run after scripts/score.py:  python3 scripts/build_review_page.py
"""
import csv, difflib, json, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "tools", "review", "data.json")


def read(p):
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""


def udiff(a, b, la, lb):
    return "\n".join(difflib.unified_diff(a.splitlines(), b.splitlines(), la, lb, n=3, lineterm=""))


def reference(mid):
    p = os.path.join(ROOT, "data", mid, "reference.json")
    if not os.path.exists(p):
        return ""
    r = json.load(open(p))
    return f"Scored against a version-corrected reference. {r['reason']} {r['evidence']}"


def main():
    rows = list(csv.DictReader(open(os.path.join(ROOT, "results", "manual_review.csv"))))
    auto = json.load(open(os.path.join(ROOT, "results", "auto_scores.json")))
    metas = {}
    for mid in auto["migrations"]:
        metas[mid] = json.load(open(os.path.join(ROOT, "data", mid, "meta.json")))
    groups = {}
    for mid, v in auto["migrations"].items():
        m = metas[mid]
        base = {"migration": mid, "pair": v["pair"], "repo": m["repo"], "commit_url": m["commit_url"],
                "commit_date": m["commit_date"][:10], "description": m["description"],
                "ground_truth_notes": m.get("ground_truth_notes") or "",
                "reference": reference(mid),
                "versions": {k: x for k, x in m["library_versions"].items() if x["before"] or x["after"]}}
        dev_diffs = [{"file": f["path"], "diff": udiff(read(os.path.join(ROOT, "data", mid, f["before_file"])),
                                                       read(os.path.join(ROOT, "data", mid, f["after_file"])),
                                                       "before", "developer")} for f in m["files"]]
        groups[f"{mid}|DEVELOPER"] = {**base, "key": f"{mid}|DEVELOPER", "model": "DEVELOPER", "group": "",
                                      "runs": "", "diffs": [{"title": "before → developer", **d} for d in dev_diffs]}
        for model, mv in v["models"].items():
            for g in mv["groups"]:
                k = g["runs"][0]
                diffs = []
                for f in m["files"]:
                    ext = os.path.splitext(f["before_file"])[1]
                    suffix = f["before_file"][len("before"):-len(ext)]
                    llm = read(os.path.join(ROOT, "data", mid, "llm", f"{model}{suffix}.r{k}{ext}"))
                    diffs.append({"title": f"developer → {model}", "file": f["path"],
                                  "diff": udiff(read(os.path.join(ROOT, "data", mid, f["after_file"])), llm, "developer", model)})
                    diffs.append({"title": f"before → {model}", "file": f["path"],
                                  "diff": udiff(read(os.path.join(ROOT, "data", mid, f["before_file"])), llm, "before", model)})
                key = f"{mid}|{model}|{g['group']}"
                groups[key] = {**base, "key": key, "model": model, "group": g["group"],
                               "runs": ",".join(f"r{x}" for x in g["runs"]), "n_runs_total": len(mv["runs"]),
                               "parse_ok": all(p.get("ok") for p in g["parse"].values()), "diffs": diffs}
    items = []
    for r in rows:
        gk = f"{r['migration']}|DEVELOPER" if r["model"] == "DEVELOPER" else f"{r['migration']}|{r['model']}|{r['output_group']}"
        items.append({k: r[k] for k in ["item_id", "item_type", "change_id", "file", "developer_code", "llm_code",
                                        "developer_committed", "version_corrected",
                                        "suggested_label", "suggested_reason", "label_status", "final_label",
                                        "final_silent_failure", "final_silent_type", "reviewer_notes"]} | {"group": gk})
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({"generated_from": "results/manual_review.csv", "groups": list(groups.values()), "items": items},
              open(OUT, "w"), separators=(",", ":"))
    print(f"wrote {OUT}: {len(groups)} views, {len(items)} items, {os.path.getsize(OUT) // 1024} KB")


if __name__ == "__main__":
    main()
