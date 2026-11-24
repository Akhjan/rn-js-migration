#!/usr/bin/env python3
"""Phase 4: semi-automatic scoring. Produces SUGGESTIONS; the human annotator makes final calls.

Reads data/*/ (before/after/meta) and results/runs.jsonl, writes:
  results/dev_changes.csv      developer changes (diff hunks) with suggested PyMigTax-style tags
  results/manual_review.csv    one row per item to label (dev-change match, extra LLM change,
                               silent-failure candidate, migration-level status) - fill final_* columns
  results/review/<id>__<model>__G<k>.md   3-way view (before / developer / LLM) per distinct output
  results/auto_scores.json     everything above in machine-readable form

Method (see SCORING.md):
  * A developer change = one difflib hunk of normalised lines (before -> reference). The reference is the
    developer's after-file, or a version-corrected copy where data/<id>/reference.json exists (MMKV v3
    calls against an installed v4; see scripts/make_corrected_refs.py).
  * Developer and LLM changes are shown in the same form: a -/+ diff of the same before-lines.
  * Auto label `exact` only when every non-trivial added line of the hunk appears in the LLM file and
    no removed (non-re-added) line survives in the aligned LLM region. Everything else is a suggestion.
  * Identical outputs across repeated runs are grouped (G1, G2, ...) and reviewed once.
  * Silent-failure candidates come from per-pair heuristics (version drift, plugins, mutability,
    async, axios options/errors) and are only raised for outputs that parse.
"""
import collections, csv, difflib, glob, json, os, re, subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RES = os.path.join(ROOT, "results")
_FP = os.path.join(ROOT, "results", "analyst_findings.json")
FINDINGS = json.load(open(_FP))["findings"] if os.path.exists(_FP) else []  # verified by running code / repo history
CHANGE_NOTES = json.load(open(_FP)).get("change_notes", {}) if os.path.exists(_FP) else {}  # per-card notes
EXTRA_NOTES = json.load(open(_FP)).get("extra_notes", {}) if os.path.exists(_FP) else {}  # per extra-change card
SILENT_NOTES = json.load(open(_FP)).get("silent_notes", {}) if os.path.exists(_FP) else {}  # checked candidates
SRC_USE = {
    "asyncstorage-mmkv": re.compile(r"AsyncStorage|async-storage"),
    "moment-dayjs": re.compile(r"""require\(['"]moment['"]\)|from ['"]moment['"]|\bmoment\(|\bmoment\."""),
    "request-axios": re.compile(r"""require\(['"]request['"]\)|\brequest\("""),
}
TGT_USE = {"asyncstorage-mmkv": r"mmkv|MMKV|getString|\.remove\(|\.delete\(|clearAll", "moment-dayjs": r"dayjs|\.extend\(",
           "request-axios": r"axios|validateStatus|\.then\(|\.catch\("}
# Developer edits that are not part of the library migration (excluded from scoring).
NON_MIGRATION = {"moment-dayjs-02": ["Object.keys(event.recurrences)"]}
DAYJS_FEATURES = [  # (regex on code, plugin, description)
    (r"\.(fromNow|toNow)\(", "relativeTime", "fromNow/toNow"),
    (r"dayjs\.utc\(|\.utc\(\)|\.local\(\)", "utc", "utc()/local()"),
    (r"\.utcOffset\([^)]", "utc", "utcOffset(value) setter"),
    (r"\.duration\(", "duration", "duration()"),
    (r"\.isBetween\(", "isBetween", "isBetween()"),
    (r"\.tz\(", "timezone", "tz()"),
    (r"\.isSameOrBefore\(", "isSameOrBefore", "isSameOrBefore()"),
    (r"\.isSameOrAfter\(", "isSameOrAfter", "isSameOrAfter()"),
    (r"dayjs\(\s*\{", "objectSupport", "object argument"),
]
STRICT_PARSE = re.compile(r"\bdayjs\([^()]*,\s*[\['\"`][^)]*\)")  # dayjs(value, format...)
FORMAT_CALL = re.compile(r"\.format\(\s*(['\"`])(.*?)\1")
LOCALIZED_TOKENS = re.compile(r"(?<![A-Za-z])(LTS|LT|LLLL|LLL|LL|L|llll|lll|ll|l)(?![A-Za-z])")
ADVANCED_TOKENS = re.compile(r"(?<![A-Za-z])(Do|Q|wo|ww|gggg|GGGG|k|kk|x|X)(?![A-Za-z])")
MUTATING_STMT = re.compile(r"^\s*[\w.$\[\]]+\.(add|subtract|startOf|endOf|set|locale|utcOffset|millisecond|second|minute|hour|date|day|month|year)\([^;]*\)\s*;?\s*$")


def norm(line):
    line = re.sub(r"\s+", " ", line.strip()).rstrip(";,").replace('"', "'")
    return line


def trivial(n):
    return len(n) < 4 or not re.search(r"[A-Za-z0-9]", n)


def strip_format_escapes(fmt):
    return re.sub(r"\[[^\]]*\]", "", fmt)


def read(p):
    return open(p, encoding="utf-8").read() if p and os.path.exists(p) else None


def parse_check(paths):
    if not paths:
        return {}
    out = subprocess.run(["node", os.path.join(ROOT, "scripts", "parse_check.mjs"), *paths],
                         capture_output=True, text=True, cwd=ROOT)
    return json.loads(out.stdout or "{}")


# ---------------------------------------------------------------- developer changes
def reference_files(mdir):
    """{before_file: reference after-file} for migrations with a version-corrected reference."""
    p = os.path.join(mdir, "reference.json")
    return json.load(open(p))["files"] if os.path.exists(p) else {}


def mini_diff(a, b):
    """Line diff of two short windows: ' ' unchanged, '-' only in a, '+' only in b."""
    out = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [norm(x) for x in a], [norm(x) for x in b], autojunk=False).get_opcodes():
        if tag == "equal":
            out += ["  " + x for x in a[i1:i2]]
        else:
            out += ["- " + x for x in a[i1:i2]] + ["+ " + x for x in b[j1:j2]]
    return "\n".join(out)


def dev_hunks(meta, mdir):
    """Developer changes = diff hunks of before -> reference (the version-corrected reference where one exists,
    else the developer's after-file). For hunks the correction touches, `committed` holds what the developer
    actually wrote for the same lines."""
    hunks = []
    refs = reference_files(mdir)
    for f in meta["files"]:
        b = read(os.path.join(mdir, f["before_file"])).splitlines()
        a = read(os.path.join(mdir, refs.get(f["before_file"], f["after_file"]))).splitlines()
        orig = read(os.path.join(mdir, f["after_file"])).splitlines()
        orig_ops = align(b, orig)
        nb, na = [norm(x) for x in b], [norm(x) for x in a]
        sm = difflib.SequenceMatcher(None, nb, na, autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                continue
            rem = [x for x in b[i1:i2] if norm(x)]
            add = [x for x in a[j1:j2] if norm(x)]
            if not rem and not add:
                continue
            excluded = any(all(p in x for x in add) and add for p in NON_MIGRATION.get(meta["id"], [])) \
                if add else False
            committed, committed_diff = [], ""
            if f["before_file"] in refs:
                oj1, oj2 = mapped_region(orig_ops, i1, i2)
                c = [x for x in orig[oj1:oj2] if norm(x)]
                if [norm(x) for x in c] != [norm(x) for x in add]:
                    committed = c
                    committed_diff = mini_diff(b[max(0, i1 - 1):i2 + 1], orig[max(0, oj1 - 1):oj2 + 1])
            hunks.append({"file": f["path"], "before_file": f["before_file"], "i1": i1, "i2": i2, "j1": j1, "j2": j2,
                          "removed": rem, "added": add, "excluded": excluded, "committed": committed, "committed_diff": committed_diff,
                          "dev_diff": mini_diff(b[max(0, i1 - 1):i2 + 1], a[max(0, j1 - 1):j2 + 1])})
    for k, h in enumerate(hunks, 1):
        h["change_id"] = f"{meta['id']}#C{k}"
    hunks = merge_linked(hunks, meta, mdir, refs)
    for h in hunks:
        h.update(taxonomy(h, meta["pair"]))
    return hunks


DECL = re.compile(r"\b(?:const|let|var|function)\s+([A-Za-z_$][\w$]*)")


def merge_linked(hunks, meta, mdir, refs, max_span=40):
    """Merge a developer change that declares a helper with the single later change that uses it
    (e.g. C3 defines an adapter object, C4 passes it to createClient). Library imports/requires are not
    helpers. Merged ids read 'C3+C4'; all other ids stay as they were."""
    merged, skip = [], set()
    for a, h in enumerate(hunks):
        if a in skip:
            continue
        group = [a]
        decls = {m.group(1) for x in h["added"] if not re.search(r"require\(|^\s*import\b", x) for m in DECL.finditer(x)}
        for d in decls:
            users = [b for b in range(a + 1, len(hunks)) if hunks[b]["before_file"] == h["before_file"]
                     and any(re.search(rf"(?<![\w$.]){re.escape(d)}(?![\w$])", x) for x in hunks[b]["added"])
                     # a change that declares the same name has its own local, not a use of this helper
                     and not any(m.group(1) == d for x in hunks[b]["added"] for m in DECL.finditer(x))]
            if len(users) == 1 and hunks[users[0]]["i2"] - h["i1"] <= max_span \
                    and not any(hunks[g]["excluded"] for g in range(a, users[0] + 1)):
                group = list(range(a, users[0] + 1))
        if len(group) == 1:
            merged.append(h); continue
        skip.update(group)
        parts = [hunks[g] for g in group]
        f = next(x for x in meta["files"] if x["before_file"] == h["before_file"])
        b = read(os.path.join(mdir, f["before_file"])).splitlines()
        aft = read(os.path.join(mdir, refs.get(f["before_file"], f["after_file"]))).splitlines()
        orig = read(os.path.join(mdir, f["after_file"])).splitlines()
        i1, i2 = parts[0]["i1"], parts[-1]["i2"]
        j1, j2 = parts[0]["j1"], parts[-1]["j2"]
        m = {"file": h["file"], "before_file": h["before_file"], "i1": i1, "i2": i2, "j1": j1, "j2": j2,
             "removed": sum((p["removed"] for p in parts), []), "added": sum((p["added"] for p in parts), []),
             "excluded": all(p["excluded"] for p in parts), "committed": sum((p["committed"] for p in parts), []),
             "dev_diff": mini_diff(b[max(0, i1 - 1):i2 + 1], aft[max(0, j1 - 1):j2 + 1]),
             "change_id": parts[0]["change_id"].split("#")[0] + "#" + "+".join(p["change_id"].split("#")[1] for p in parts)}
        m["committed_diff"] = ""
        if m["committed"]:
            oj1, oj2 = mapped_region(align(b, orig), i1, i2)
            m["committed_diff"] = mini_diff(b[max(0, i1 - 1):i2 + 1], orig[max(0, oj1 - 1):oj2 + 1])
        merged.append(m)
    return merged


def taxonomy(h, pair):
    rem, add = "\n".join(h["removed"]), "\n".join(h["added"])
    both = rem + "\n" + add
    if re.search(r"^\s*(import |const \w+ = require\(|export \{)", both, re.M) and not re.search(r"\w\(\s*[^)]", re.sub(r"require\([^)]*\)", "", both)):
        el = "import"
    elif ".extend(" in add:
        el = "config/plugin registration"
    elif re.search(r"<\w", both):
        el = "JSX expression"
    elif re.search(r"\b(async|Promise<|: \w+\s*[=)])", both) and not re.search(r"\w\(", both):
        el = "type/signature"
    elif re.search(r"new \w+\(", both):
        el = "constructor call"
    elif re.search(r"\.\w+\s*\(|\w\(", both):
        el = "function call"
    else:
        el = "attribute/other"
    nr, na = len([x for x in h["removed"] if not trivial(norm(x))]), len([x for x in h["added"] if not trivial(norm(x))])
    card = "1:0" if na == 0 else "0:1" if nr == 0 else "1:1" if nr == 1 and na == 1 else \
           "1:n" if nr == 1 else "n:1" if na == 1 else "n:m"
    props = []
    ids_r = set(re.findall(r"[A-Za-z_]\w*(?=\s*\()", rem))
    ids_a = set(re.findall(r"[A-Za-z_]\w*(?=\s*\()", add))
    if nr and na and ids_r != ids_a:
        props.append("element name change")
    if re.search(r"\b(await|async)\b", rem) != re.search(r"\b(await|async)\b", add) or \
            ("Promise<" in rem) != ("Promise<" in add):
        props.append("async transformation")
    if nr and na and ids_r & ids_a:
        props.append("argument transformed")
    if re.search(r"\?\?|!== undefined|=== undefined", add) and not re.search(r"\?\?|undefined", rem):
        props.append("output transformation")
    return {"tax_element": el, "tax_cardinality": card, "tax_properties": "; ".join(props)}


# ---------------------------------------------------------------- matching
def align(before_lines, llm_lines):
    return difflib.SequenceMatcher(None, [norm(x) for x in before_lines], [norm(x) for x in llm_lines],
                                   autojunk=False).get_opcodes()


def mapped_region(ops, i1, i2):
    js = []
    for tag, b1, b2, j1, j2 in ops:
        overlap = (b1 < i2 and i1 < b2) if i1 < i2 else (b1 <= i1 <= b2)
        if overlap:
            if tag == "equal":
                lo, hi = max(b1, i1), min(b2, i2) if i1 < i2 else max(b1, i1)
                js.append((j1 + lo - b1, j1 + hi - b1))
            else:
                js.append((j1, j2))
    if not js:
        return 0, 0
    return min(j for j, _ in js), max(j for _, j in js)


V3_ONLY = re.compile(r"new\s+(\w+\.)?MMKV\s*\(|import\s*\{\s*MMKV\s*\}|\{\s*MMKV\s*\}\s*=\s*require|\b(?!memoryStorage\b)\w+\.delete\(")
TOKEN = re.compile(r"'[^']*'|\"[^\"]*\"|`[^`]*`|\w+|[^\s\w]")
KEYWORDS = {"const", "let", "var", "return", "await", "async", "function", "new", "if", "else", "for", "import",
            "from", "export", "require", "this", "null", "undefined", "true", "false"}


def pure_rename(removed, added):
    """True when removed and added lines differ only in identifiers or string literals (same structure)."""
    a = TOKEN.findall(" ".join(removed)); b = TOKEN.findall(" ".join(added))
    if not a or len(a) != len(b):
        return False
    diffs = [(x, y) for x, y in zip(a, b) if x != y]
    ok = lambda t: (t[0] in "'\"`") or (re.fullmatch(r"[A-Za-z_$][\w$]*", t) and t not in KEYWORDS)
    return bool(diffs) and all(ok(x) and ok(y) for x, y in diffs)


def match_hunk(h, before_lines, llm_lines, ops, pair):
    llm_norm = collections.Counter(norm(x) for x in llm_lines)
    j1, j2 = mapped_region(ops, h["i1"], h["i2"])
    region = [norm(x) for x in llm_lines[max(0, j1 - 1):j2 + 1]]
    added = [norm(x) for x in h["added"] if not trivial(norm(x))]
    removed = [norm(x) for x in h["removed"] if not trivial(norm(x)) and norm(x) not in added]
    snippet = "\n".join(llm_lines[max(0, j1 - 1):j2 + 1])
    if added and all(llm_norm[x] > 0 for x in added) and not any(x in region for x in removed):
        return "exact", "auto", "all developer-added lines present; removed lines gone", snippet
    if not added and removed and not any(x in region for x in removed):
        return "exact", "auto", "developer only removed lines; also removed in LLM output", snippet
    still = [x for x in h["removed"] if SRC_USE[pair].search(x) and norm(x) in region]
    if still:
        return "not-attempted", "suggestion", "source-library line(s) still present in aligned LLM region", snippet
    if removed and j1 == j2:
        return "removed-incorrectly", "suggestion", "aligned LLM region is empty (code deleted?)", snippet
    comment = re.compile(r"^\s*(//|/\*|\*|\*/)")
    if all(comment.match(x) for x in h["removed"] + h["added"] if x.strip()):
        return "excluded", "suggestion", "comment-only change (documentation); not part of the migration", snippet
    lib_lines = SRC_USE[pair].pattern + "|" + TGT_USE[pair]
    touches_lib = re.search(lib_lines, "\n".join(h["removed"] + h["added"]))
    if not touches_lib and pure_rename(h["removed"], h["added"]):
        return "excluded", "suggestion", "developer only renamed an identifier or changed a string literal, unrelated to either library; probably not part of the migration", snippet
    unchanged = [norm(x) for x in before_lines[max(0, h["i1"] - 1):h["i2"] + 1]] == region
    if unchanged:
        why = "LLM left these lines exactly as in the original file"
        if not touches_lib:
            why += "; the developer change names neither library: decide whether it is part of the migration (e.g. an immutability fix) or not (excluded)"
        return "not-attempted", "suggestion", why, snippet
    return "alternative", "suggestion", "LLM changed these lines differently from the reference; check whether it is equivalent", snippet


def extra_changes(before_lines, llm_lines, ops, hunks, fname):
    out = []
    spans = [(h["i1"], h["i2"]) for h in hunks if h["before_file"] == fname]
    for tag, b1, b2, j1, j2 in ops:
        if tag == "equal":
            continue
        if any((b1 < s2 + 1 and s1 - 1 < b2) for s1, s2 in spans):  # overlaps/adjacent to a dev change
            continue
        rem, add = before_lines[b1:b2], llm_lines[j1:j2]
        code = lambda ls: [norm(re.sub(r"//.*$", "", x)) for x in ls if norm(re.sub(r"//.*$", "", x))]
        if code(rem) == code(add):
            lab, why = "refactoring-only", "only whitespace/comments differ"
        elif any(re.search(r"mmkv|MMKV|dayjs|axios", x) for x in add):
            lab, why = "migration-equivalent", "uses the target library; probably the LLM's version of a developer change placed elsewhere (check)"
        else:
            lab, why = "non-refactoring", "LLM changed code the developer did not touch; check if needed for migration"
        out.append({"removed": rem, "added": add, "label": lab, "reason": why})
    return out


# ---------------------------------------------------------------- silent-failure heuristics
def plugins_registered(texts):
    allt = "\n".join(texts)
    return {p for p in re.findall(r"dayjs/plugin/(\w+)", allt)} if ".extend(" in allt else set()


def silent_candidates(pair, meta, files_text, before_texts):
    """files_text: {path: code}. Returns list of (type, evidence). Heuristic suggestions only."""
    c = []
    allt = "\n".join(files_text.values())
    if pair == "asyncstorage-mmkv":
        ver = (meta["library_versions"]["react-native-mmkv"]["after"] or "")
        major = re.search(r"\d+", ver)
        major = int(major.group()) if major else None
        uses_mmkv = re.search(r"mmkv|MMKV", allt)
        if uses_mmkv and major and major >= 4:
            if re.search(r"new\s+(\w+\.)?MMKV\s*\(", allt):
                c.append(("version-drift", f"`new MMKV()` (v3 API) but react-native-mmkv {ver} pinned; v4 exports MMKV only as a type, use createMMKV()"))
            collections_ids = set(re.findall(r"(\w+)\s*(?::[^=\n]*)?=\s*new\s+(?:Map|Set|WeakMap|WeakSet)\b", allt))
            mmkv_deletes = [m for m in re.finditer(r"([\w$]+)\.delete\(", allt) if m.group(1) not in collections_ids]
            if mmkv_deletes:
                c.append(("version-drift", f"`.delete()` (v3 name) but react-native-mmkv {ver} pinned; v4 instance has remove(), no delete()"))
        if uses_mmkv and major and major < 4 and re.search(r"createMMKV|\.remove\(", allt):
            c.append(("version-drift", f"v4 API used but react-native-mmkv {ver} pinned"))
        bt = "\n".join(before_texts)
        for m in re.finditer(r"return\s+[^;\n]*getString\([^;\n]*", allt):
            if "??" not in m.group() and re.search(r"return\s+(await\s+)?AsyncStorage\.getItem", bt):
                c.append(("other", "getString() returns undefined where AsyncStorage.getItem returned null; returned without `?? null` (null-vs-undefined)"))
                break
        if re.search(r"getString\([^)]*\)[^\n]*[!=]==\s*null", allt):
            c.append(("other", "getString() result compared with null; MMKV returns undefined for missing keys"))
        for name in re.findall(r"export\s+async\s+function\s+(\w+)", bt):
            if re.search(rf"export\s+function\s+{name}\b", allt):
                c.append(("async-semantics", f"exported `{name}` changed from async to sync; callers using .then()/await on its result must be checked"))
    elif pair == "moment-dayjs":
        regs = plugins_registered(list(files_text.values()))
        for rx, plugin, desc in DAYJS_FEATURES:
            if re.search(rx, allt) and plugin not in regs:
                c.append(("missing-plugin/config", f"{desc} needs dayjs plugin `{plugin}` (not imported+extended in migrated files)"))
        if STRICT_PARSE.search(allt) and "customParseFormat" not in regs:
            c.append(("missing-plugin/config", "dayjs(value, format) parsing needs `customParseFormat`; without it the format is ignored"))
        for m in FORMAT_CALL.finditer(allt):
            fmt = strip_format_escapes(m.group(2))
            if LOCALIZED_TOKENS.search(fmt) and "localizedFormat" not in regs:
                c.append(("missing-plugin/config", f"format('{m.group(2)}') uses a localized token; needs `localizedFormat` or prints it literally"))
            if ADVANCED_TOKENS.search(fmt) and "advancedFormat" not in regs:
                c.append(("missing-plugin/config", f"format('{m.group(2)}') uses an advancedFormat token; needs `advancedFormat`"))
        for path, t in files_text.items():
            for line in t.splitlines():
                if MUTATING_STMT.match(line) and not re.search(r"\b(this\.setState|state|store|array|list|\w+s)\.(set|add)\(", line):
                    c.append(("mutability", f"result discarded (dayjs is immutable): `{line.strip()}`"))
    elif pair == "request-axios":
        if "axios" in allt:
            for key in ["json", "uri", "qs", "strictSSL", "body", "resolveWithFullResponse"]:
                # object-literal key position only (start of line or after { or ,), not inside strings
                if re.search(rf"(^|[{{,])\s*{key}\s*:", allt, re.M):
                    c.append(("other", f"request-style option `{key}:` in an options object; axios silently ignores it"))
            if re.search(r"\.statusCode\b", allt) and not re.search(r"\.statusCode\s*=\s*[\w.]*\.status\b", allt):
                c.append(("other", "`.statusCode` on an axios response/error is undefined (axios uses `.status`)"))
            if re.search(r"auth:\s*\{[^}]*\b(user|pass)\s*:", allt, re.S):
                c.append(("other", "axios auth expects {username, password}, not {user, pass}"))
            # error.response is undefined for network errors/timeouts; unguarded access throws inside the handler
            for m in re.finditer(r"\b(\w+)\.response\.(status|data|headers|statusText)\b", allt):
                v = m.group(1)
                if not re.search(rf"if\s*\(\s*!?\s*{v}\.response\b|{v}\.response\s*&&|{v}\.response\?\.", allt):
                    c.append(("error-handling", f"`{m.group()}` read without checking `{v}.response`; for network errors/timeouts axios sets no response, so the handler throws"))
                    break
            bt = "\n".join(before_texts)
            if re.search(r"statusCode\s*[!=]==?\s*\d{3}|statusCode\s*[<>]", bt) and "validateStatus" not in allt:
                c.append(("error-handling", "original code handled non-2xx responses in the success path; axios rejects them by default (no validateStatus) - check where they now go"))
    seen, uniq = set(), []
    for t, e in c:
        if (t, e) not in seen:
            seen.add((t, e)); uniq.append((t, e))
    return uniq


# ---------------------------------------------------------------- main
def load_runs():
    runs = collections.defaultdict(list)
    p = os.path.join(RES, "runs.jsonl")
    if not os.path.exists(p):
        return runs
    for line in open(p):
        r = json.loads(line)
        if r.get("smoke") or r.get("status") not in ("ok", "response-failure"):
            continue
        runs[(r["migration"], r["model_name"], r["run"])].append(r)
    return runs


def main():
    os.makedirs(os.path.join(RES, "review"), exist_ok=True)
    runs = load_runs()
    metas = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(ROOT, "data", "*", "meta.json")))]
    metas = [m for m in metas if not m.get("reserve")]
    models = sorted({k[1] for k in runs})
    dev_rows, review, auto = [], [], {"migrations": {}}
    # parse-check every LLM output file up front
    llm_files = [p for p in glob.glob(os.path.join(ROOT, "data", "*", "llm", "*.r[0-9]*")) if not p.endswith(".raw.txt") and ".smoke" not in p]
    parsed = parse_check(llm_files)

    for meta in metas:
        mid, pair = meta["id"], meta["pair"]
        mdir = os.path.join(ROOT, "data", mid)
        hunks = dev_hunks(meta, mdir)
        for h in hunks:
            dev_rows.append({"change_id": h["change_id"], "migration": mid, "file": h["file"],
                             "removed": "\n".join(h["removed"]), "added": "\n".join(h["added"]),
                             "excluded_non_migration": h["excluded"], "version_corrected": bool(h["committed"]),
                             "developer_committed": "\n".join(h["committed"]), "tax_element": h["tax_element"],
                             "tax_cardinality": h["tax_cardinality"], "tax_properties": h["tax_properties"],
                             "label_status": "suggestion", "final_element": "", "final_cardinality": "",
                             "final_properties": "", "fits_taxonomy": "", "notes": ""})
        before_texts = {f["before_file"]: read(os.path.join(mdir, f["before_file"])) for f in meta["files"]}
        after_texts = {f["after_file"]: read(os.path.join(mdir, f["after_file"])) for f in meta["files"]}
        dev_silent = silent_candidates(pair, meta, after_texts, list(before_texts.values()))
        auto["migrations"][mid] = {"pair": pair, "developer_changes": len(hunks),
                                   "excluded_changes": sum(h["excluded"] for h in hunks),
                                   "developer_silent_candidates": dev_silent, "models": {}}
        for f_ in FINDINGS:
            if f_["migration"] == mid and f_["model"] == "DEVELOPER":
                dev_silent.append((f_["type"], "[verified] " + f_["evidence"]))
        for t, e in dev_silent:
            review.append({"item_id": f"{mid}|developer|silent", "migration": mid, "model": "DEVELOPER",
                           "runs": "", "output_group": "", "file": "", "item_type": "silent-failure (developer)",
                           "change_id": "", "developer_code": "", "llm_code": "", "suggested_label": t,
                           "suggested_reason": e, "label_status": "suggestion"})
        for model in models:
            run_ids = sorted(k[2] for k in runs if k[0] == mid and k[1] == model)
            if not run_ids:
                continue
            # collect each run's outputs
            outputs = {}
            for k in run_ids:
                files, failure = {}, False
                for f in meta["files"]:
                    ext = os.path.splitext(f["before_file"])[1]
                    suffix = f["before_file"][len("before"):-len(ext)]
                    p = os.path.join(mdir, "llm", f"{model}{suffix}.r{k}{ext}")
                    files[f["before_file"]] = p if os.path.exists(p) else None
                    failure |= not os.path.exists(p)
                key = tuple(norm(read(p) or "") if p else "<none>" for p in files.values())
                outputs[k] = (files, failure, key)
            groups = collections.OrderedDict()
            for k, (files, failure, key) in outputs.items():
                groups.setdefault(key, []).append(k)
            auto["migrations"][mid]["models"][model] = {"runs": run_ids, "distinct_outputs": len(groups), "groups": []}
            for g, (key, ks) in enumerate(groups.items(), 1):
                files, failure, _ = outputs[ks[0]]
                gid = f"G{g}"
                runs_s = ",".join(f"r{k}" for k in ks)
                base = {"migration": mid, "model": model, "runs": runs_s, "output_group": gid}
                grp = {"group": gid, "runs": ks, "parse": {}, "changes": [], "extras": [], "silent": []}
                md = [f"# {mid} | {model} | {gid} (runs {runs_s})\n",
                      f"Commit: {meta['commit_url']}  \nPinned: {json.dumps(meta['library_versions'])}\n"]
                if failure:
                    grp["status_suggestion"] = "response-failure"
                    review.append({**base, "item_id": f"{mid}|{model}|{gid}|migration", "file": "",
                                   "item_type": "migration", "change_id": "", "developer_code": "", "llm_code": "",
                                   "suggested_label": "response-failure", "suggested_reason": "no code block extracted for at least one file",
                                   "label_status": "suggestion"})
                    auto["migrations"][mid]["models"][model]["groups"].append(grp)
                    continue
                llm_texts = {}
                for f in meta["files"]:
                    p = files[f["before_file"]]
                    llm_texts[f["before_file"]] = read(p)
                    pr = parsed.get(p, {"ok": None, "error": "not checked"})
                    grp["parse"][f["path"]] = pr
                parses = all(v["ok"] for v in grp["parse"].values())
                n_auto = n_corr_auto = 0
                for f in meta["files"]:
                    bl = before_texts[f["before_file"]].splitlines()
                    ll = llm_texts[f["before_file"]].splitlines()
                    ops = align(bl, ll)
                    md.append(f"\n## File `{f['path']}`  (parses: {grp['parse'][f['path']]['ok']})\n")
                    for h in [h for h in hunks if h["before_file"] == f["before_file"]]:
                        lab, status, why, snip = match_hunk(h, bl, ll, ops, pair)
                        cn = CHANGE_NOTES.get(h["change_id"])
                        if cn and status != "auto":
                            if model in cn.get("suggest", {}):
                                lab, why = cn["suggest"][model]
                            why = "[analyst note] " + cn["note"] + " | " + why
                        if h["committed"] and status != "auto":
                            llm_window = "\n".join(ll[max(0, mapped_region(ops, h["i1"], h["i2"])[0] - 1):mapped_region(ops, h["i1"], h["i2"])[1] + 1])
                            if V3_ONLY.search(llm_window):
                                lab, why = "wrong-api", "LLM wrote the react-native-mmkv v3 call (like the developer's commit); it does not exist in the installed v4"
                        lj1, lj2 = mapped_region(ops, h["i1"], h["i2"])
                        llm_diff = mini_diff(bl[max(0, h["i1"] - 1):h["i2"] + 1], ll[max(0, lj1 - 1):lj2 + 1])
                        window = {norm(x) for x in ll[max(0, lj1 - 1):lj2 + 1]}
                        elsewhere = sorted({n + 1 for n, x in enumerate(ll) for a in h["added"]
                                            if not trivial(norm(a)) and norm(a) not in window and norm(x) == norm(a)})
                        if elsewhere:
                            llm_diff += "\n\u2026 developer-added line(s) also appear elsewhere in the LLM file, line " + ", ".join(map(str, elsewhere[:6]))
                        before_decls = {m.group(1) for x in bl for m in DECL.finditer(x)}
                        win_lo, win_hi = max(0, lj1 - 1), lj2 + 1
                        used = set(re.findall(r"[A-Za-z_$][\w$]*", "\n".join(x for x in ll[win_lo:win_hi])))
                        for n, x in enumerate(ll):
                            if win_lo <= n < win_hi:
                                continue
                            if re.search(r"require\(|^\s*import\b", x):
                                continue  # library imports have their own card; a note here is noise
                            for m in DECL.finditer(x):
                                if m.group(1) in used and m.group(1) not in before_decls:
                                    llm_diff += f"\n\u2026 `{m.group(1)}` is defined by the LLM at line {n + 1}: {x.strip()}"
                        if h["excluded"]:
                            lab, status, why = "excluded", "auto", "non-migration developer change (meta.json ground_truth_notes)"
                        grp["changes"].append({"change_id": h["change_id"], "label": lab, "status": status})
                        n_auto += 1
                        n_corr_auto += status == "auto" and lab == "exact"
                        review.append({**base, "item_id": f"{mid}|{model}|{gid}|{h['change_id']}", "file": f["path"],
                                       "item_type": "dev-change", "change_id": h["change_id"],
                                       "developer_code": h["dev_diff"], "llm_code": llm_diff,
                                       "developer_committed": h["committed_diff"],
                                       "version_corrected": "yes" if h["committed"] else "",
                                       "suggested_label": lab, "suggested_reason": why,
                                       "label_status": status})
                        md += [f"\n### {h['change_id']}: {lab} ({status}): {why}\n",
                               "**Before**\n```\n" + "\n".join(h["removed"]) + "\n```\n",
                               "**Developer / reference** (- before, + after)\n```diff\n" + h["dev_diff"] + "\n```\n",
                               ("**Developer actually committed** (v3 API, wrong for the installed v4)\n```diff\n" + h["committed_diff"] + "\n```\n") if h["committed"] else "",
                               "**LLM** (- before, + LLM)\n```diff\n" + llm_diff + "\n```\n"]
                    for x, ex in enumerate(extra_changes(bl, ll, ops, hunks, f["before_file"]), 1):
                        grp["extras"].append(ex)
                        en = EXTRA_NOTES.get(f"{mid}|{model}|{gid}|{f['before_file']}|E{x}")
                        if en:
                            ex["label"], ex["reason"] = en
                        review.append({**base, "item_id": f"{mid}|{model}|{gid}|{f['before_file']}|E{x}", "file": f["path"],
                                       "item_type": "extra-change", "change_id": "",
                                       "developer_code": "  (developer left these lines unchanged)\n" + "\n".join("  " + x for x in ex["removed"]),
                                       "llm_code": mini_diff(ex["removed"], ex["added"]), "suggested_label": ex["label"],
                                       "suggested_reason": ex["reason"], "label_status": "suggestion"})
                        md += [f"\n### Extra LLM change E{x}: {ex['label']}: {ex['reason']}\n",
                               "```diff\n" + "\n".join("- " + r for r in ex["removed"]) + "\n" + "\n".join("+ " + a for a in ex["added"]) + "\n```\n"]
                    md.append("\n<details><summary>Unified diff: developer vs LLM</summary>\n\n```diff\n" + "\n".join(difflib.unified_diff(
                        after_texts[f["after_file"]].splitlines(), ll, "developer", model, lineterm="")) + "\n```\n</details>\n")
                if parses:
                    grp["silent"] = silent_candidates(pair, meta, {k: v for k, v in llm_texts.items()}, list(before_texts.values()))
                for f_ in FINDINGS:
                    if f_["migration"] == mid and f_["model"] == model and f_.get("groups", "all") in ("all", gid):
                        grp["silent"].append((f_["type"], "[verified] " + f_["evidence"]))
                for t, e in grp["silent"]:
                    review.append({**base, "item_id": f"{mid}|{model}|{gid}|silent|{t}", "file": "",
                                   "item_type": "silent-failure", "change_id": "", "developer_code": "", "llm_code": "",
                                   "suggested_label": t, "suggested_reason": e, "label_status": "suggestion"})
                md.append("\n## Silent-failure candidates (heuristic)\n" + ("\n".join(f"- **{t}**: {e}" for t, e in grp["silent"]) or "- none detected") + "\n")
                if not parses:
                    st, why = "syntax-error", "an output file does not parse: " + "; ".join(v["error"][:80] for v in grp["parse"].values() if not v["ok"])
                elif n_corr_auto == n_auto - sum(1 for c in grp["changes"] if c["label"] == "excluded") and not any(e["label"] == "non-refactoring" for e in grp["extras"]):
                    st, why = "correct", "all developer changes auto-matched, no non-refactoring extras"
                elif n_corr_auto + sum(1 for c in grp["changes"] if c["label"] == "excluded") == n_auto:
                    st, why = "correct-with-extra-changes", "all developer changes auto-matched; has extra changes to check"
                else:
                    st, why = "partially-correct", f"{n_corr_auto}/{n_auto} developer changes auto-matched; rest needs review (may still be correct)"
                if grp["silent"] and st.startswith("correct"):
                    why += "; NOTE silent-failure candidates raised"
                grp["status_suggestion"] = st
                review.append({**base, "item_id": f"{mid}|{model}|{gid}|migration", "file": "", "item_type": "migration",
                               "change_id": "", "developer_code": "", "llm_code": "", "suggested_label": st,
                               "suggested_reason": why, "label_status": "suggestion"})
                md.insert(2, f"\n**Suggested migration status:** {st} ({why})\n")
                open(os.path.join(RES, "review", f"{mid}__{model}__{gid}.md"), "w").write("\n".join(md))
                auto["migrations"][mid]["models"][model]["groups"].append(grp)

    for r in review:  # analyst checks of heuristic silent-failure candidates
        sn = SILENT_NOTES.get(r["item_id"])
        if sn and r["item_type"].startswith("silent"):
            r["suggested_reason"] = sn + " | heuristic said: " + r["suggested_reason"]
    cols = ["item_id", "migration", "model", "runs", "output_group", "file", "item_type", "change_id",
            "developer_code", "llm_code", "developer_committed", "version_corrected", "suggested_label",
            "suggested_reason", "label_status", "final_label", "final_silent_failure", "final_silent_type", "reviewer_notes"]
    # unique item ids: number repeated ids (e.g. two version-drift candidates on one output)
    seen_ids = collections.Counter()
    for r in review:
        seen_ids[r["item_id"]] += 1
        if seen_ids[r["item_id"]] > 1 or sum(1 for x in review if x["item_id"] == r["item_id"]) > 1:
            r["item_id"] = f"{r['item_id']}|{seen_ids[r['item_id']]}"
    # keep labels already entered: re-running scoring must not wipe the reviewer's work
    final_cols = ["final_label", "final_silent_failure", "final_silent_type", "reviewer_notes"]
    path = os.path.join(RES, "manual_review.csv")
    previous = {}
    if os.path.exists(path):
        for r in csv.DictReader(open(path)):
            if any(r.get(c, "").strip() for c in final_cols):
                previous[r["item_id"]] = {c: r.get(c, "") for c in final_cols}
    kept = 0
    for r in review:
        if r["item_id"] in previous:
            r.update(previous.pop(r["item_id"])); kept += 1
    if previous:
        orphan = os.path.join(RES, "orphaned_labels.json")
        json.dump(previous, open(orphan, "w"), indent=1)
        print(f"WARNING: {len(previous)} labelled items no longer exist; saved to {orphan}")
    if kept:
        print(f"kept {kept} existing labels")
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in review:
            w.writerow({**{c: "" for c in cols}, **r})
    with open(os.path.join(RES, "dev_changes.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(dev_rows[0].keys()))
        w.writeheader(); w.writerows(dev_rows)
    json.dump(auto, open(os.path.join(RES, "auto_scores.json"), "w"), indent=1, default=str)
    c = collections.Counter((r["item_type"], r["label_status"]) for r in review)
    print(f"{len(dev_rows)} developer changes; {len(review)} review rows: {dict(c)}")


if __name__ == "__main__":
    main()
