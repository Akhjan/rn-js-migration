#!/usr/bin/env python3
"""Extract before/after files + metadata for each selected migration.

Usage: python3 scripts/extract.py [--include-reserve]
Reads scripts/selection.json. For each entry:
  - blobless clone into .cache/repos/<owner>__<name> (reused if present)
  - git show SHA^:path > before[_<name>].<ext>, git show SHA:path > after[_<name>].<ext>
  - finds the nearest package.json above each file, records source/target library versions
    at parent and commit
  - writes data/<id>/meta.json and rewrites migrations.csv
"""
import csv, json, os, posixpath, re, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
REPOS = os.path.join(ROOT, ".cache", "repos")
LIBS = {
    "asyncstorage-mmkv": ("@react-native-async-storage/async-storage", "react-native-mmkv"),
    "moment-dayjs": ("moment", "dayjs"),
    "request-axios": ("request", "axios"),
}
EXTRA_SRC = {"moment-dayjs": ["moment-timezone"], "request-axios": ["backoff"]}
EXTRA_TGT = {"asyncstorage-mmkv": ["react-native-nitro-modules"], "request-axios": ["retry-axios"]}


def git(repo_dir, *args, check=True):
    r = subprocess.run(["git", "-C", repo_dir, *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout if r.returncode == 0 else None


def clone(repo):
    d = os.path.join(REPOS, repo.replace("/", "__"))
    if not os.path.isdir(d):
        os.makedirs(REPOS, exist_ok=True)
        subprocess.run(["git", "clone", "-q", "--filter=blob:none", "--no-checkout",
                        f"https://github.com/{repo}.git", d], check=True)
    return d


def find_pkg(repo_dir, rev, path):
    """Nearest package.json at rev walking up from path's directory."""
    d = posixpath.dirname(path)
    while True:
        cand = posixpath.join(d, "package.json") if d else "package.json"
        txt = git(repo_dir, "show", f"{rev}:{cand}", check=False)
        if txt is not None:
            try:
                return cand, json.loads(txt)
            except json.JSONDecodeError:
                return cand, {}
        if not d:
            return None, {}
        d = posixpath.dirname(d)


def dep(pkg, name):
    for k in ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies"):
        if name in pkg.get(k, {}):
            return pkg[k][name]
    return None


def main():
    sel = json.load(open(os.path.join(ROOT, "scripts", "selection.json")))
    include_reserve = "--include-reserve" in sys.argv
    rows = []
    for m in sel:
        if m.get("reserve") and not include_reserve:
            continue
        pair = m["id"].rsplit("-", 1)[0]
        src_lib, tgt_lib = LIBS[pair]
        rd = clone(m["repo"])
        sha = m["sha"]
        parent = git(rd, "rev-parse", f"{sha}^").strip()
        date = git(rd, "show", "-s", "--format=%cI", sha).strip()
        author_date = git(rd, "show", "-s", "--format=%aI", sha).strip()
        author = git(rd, "show", "-s", "--format=%an", sha).strip()
        subject = git(rd, "show", "-s", "--format=%s", sha).strip()
        body = git(rd, "show", "-s", "--format=%B", sha)
        out = os.path.join(ROOT, "data", m["id"])
        os.makedirs(out, exist_ok=True)
        multi = len(m["files"]) > 1
        files_meta, total_changed = [], 0
        basenames = [posixpath.basename(p) for p in m["files"]]
        for path in m["files"]:
            base, ext = os.path.splitext(posixpath.basename(path))
            if basenames.count(posixpath.basename(path)) > 1:  # disambiguate e.g. two index.js
                base = posixpath.basename(posixpath.dirname(path)) + "-" + base
            suffix = f"_{base}" if multi else ""
            before = git(rd, "show", f"{parent}:{path}")
            after = git(rd, "show", f"{sha}:{path}")
            open(os.path.join(out, f"before{suffix}{ext}"), "w").write(before)
            open(os.path.join(out, f"after{suffix}{ext}"), "w").write(after)
            ns = git(rd, "diff", "--numstat", parent, sha, "--", path).split()
            added, removed = int(ns[0]), int(ns[1])
            total_changed += added + removed
            files_meta.append({"path": path, "before_file": f"before{suffix}{ext}",
                               "after_file": f"after{suffix}{ext}",
                               "lines_before": before.count("\n"), "lines_after": after.count("\n"),
                               "added": added, "removed": removed})
        pkg_path, pkg_before = find_pkg(rd, parent, m["files"][0])
        _, pkg_after = find_pkg(rd, sha, m["files"][0])
        versions = {}
        for lib in [src_lib, tgt_lib] + EXTRA_SRC.get(pair, []) + EXTRA_TGT.get(pair, []):
            versions[lib] = {"before": dep(pkg_before, lib), "after": dep(pkg_after, lib)}
        meta = {
            "id": m["id"], "pair": pair, "source_lib": src_lib, "target_lib": tgt_lib,
            "repo": m["repo"], "repo_url": f"https://github.com/{m['repo']}",
            "sha": sha, "parent_sha": parent,
            "commit_url": f"https://github.com/{m['repo']}/commit/{sha}",
            "commit_date": date, "author_date": author_date, "author": author,
            "commit_subject": subject,
            "commit_message": re.sub(r"<?[\w.%+-]+@[\w.-]+\.[a-z]{2,}>?", "<email redacted>", body),
            "files": files_meta, "package_json": pkg_path, "library_versions": versions,
            "description": m["desc"], "reserve": bool(m.get("reserve")),
            "ground_truth_notes": m.get("gt_note"),
        }
        json.dump(meta, open(os.path.join(out, "meta.json"), "w"), indent=2)
        rows.append([m["id"], pair, m["repo"], sha, ";".join(m["files"]), date[:10], total_changed,
                     versions[src_lib]["before"], versions[tgt_lib]["after"],
                     ("[RESERVE] " if m.get("reserve") else "") + m["desc"]])
        print(f"{m['id']}: {len(m['files'])} file(s), {total_changed} lines changed, "
              f"{src_lib}={versions[src_lib]['before']} -> {tgt_lib}={versions[tgt_lib]['after']}")
    with open(os.path.join(ROOT, "migrations.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "pair", "repo", "commit_sha", "file", "commit_date", "lines_changed",
                    "src_version", "tgt_version", "notes"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
