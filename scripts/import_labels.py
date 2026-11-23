#!/usr/bin/env python3
"""Write labels from the review page into results/manual_review.csv (final_* columns).

Usage:
  python3 scripts/import_labels.py <path>
<path> is either
  - a directory of JSON documents exported from the page's database (one file per label, as written by
    the ArtifactData tool's out_dir option), or
  - a JSON file containing a list of {item_id, final_label, final_silent_failure, final_silent_type,
    reviewer_notes} objects (the page's "Copy labels" output, saved to a file).
Unknown item_ids are reported and skipped. Existing CSV labels are overwritten by imported ones.
"""
import csv, glob, json, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CSV = os.path.join(ROOT, "results", "manual_review.csv")
FIELDS = ["final_label", "final_silent_failure", "final_silent_type", "reviewer_notes"]


def load(path):
    records = []
    files = sorted(glob.glob(os.path.join(path, "**", "*.json"), recursive=True)) if os.path.isdir(path) else [path]
    for f in files:
        obj = json.load(open(f))
        stack = [obj]
        while stack:  # find every dict carrying an item_id, whatever the wrapper shape
            x = stack.pop()
            if isinstance(x, dict):
                if "item_id" in x:
                    records.append(x)
                else:
                    stack.extend(x.values())
            elif isinstance(x, list):
                stack.extend(x)
    return records


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    recs = load(sys.argv[1])
    rows = list(csv.DictReader(open(CSV)))
    cols = list(rows[0].keys())
    by_id = {r["item_id"]: r for r in rows}
    applied, unknown = 0, []
    for rec in recs:
        r = by_id.get(rec["item_id"])
        if r is None:
            unknown.append(rec["item_id"]); continue
        for f in FIELDS:
            if f in rec and rec[f] is not None:
                r[f] = str(rec[f])
        applied += 1
    with open(CSV, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader(); w.writerows(rows)
    need = [r for r in rows if r["label_status"] == "suggestion"]
    done = sum(1 for r in need if r["final_label"].strip() or r["final_silent_failure"].strip())
    print(f"applied {applied} labels; {done}/{len(need)} suggestion rows now labelled")
    if unknown:
        print(f"skipped {len(unknown)} unknown item_ids, e.g. {unknown[:3]}")


if __name__ == "__main__":
    main()
