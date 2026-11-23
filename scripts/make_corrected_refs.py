#!/usr/bin/env python3
"""Create version-corrected reference files where the developer's migration used an API that does not
exist in the library version installed at that commit.

For react-native-mmkv, the lockfile at each commit resolves v4 (4.1.2 / 4.3.1 / 4.3.2), whose public API
(verified in the published type definitions) is `createMMKV()` and `.remove(key)`; v3's `new MMKV()` class
and `.delete(key)` do not exist. Each developer later made this same fix in their own repository.

Only those API names are changed; every other line of the developer's version is kept byte for byte.
Writes data/<id>/after_ref.<ext> and data/<id>/reference.json. Each replacement must match exactly the
expected number of times, or the script stops.
"""
import json, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
V4 = ("react-native-mmkv {ver} is installed at this commit (lockfile). In v4, MMKV is exported only as a "
      "type, instances come from createMMKV(), and keys are removed with remove(); delete() does not exist.")
FIXES = {
    "asyncstorage-mmkv-01": {
        "ver": "4.1.2", "evidence": "Developer's own fix: commit 52552b4 ('Use MMKV v4 with NitroModules') changes new MMKV -> createMMKV and mmkv.delete -> remove.",
        "replace": [("import {MMKV} from 'react-native-mmkv';", "import {createMMKV} from 'react-native-mmkv';", 1),
                    ("const mmkv = new MMKV({id: 'rc-storage'});", "const mmkv = createMMKV({id: 'rc-storage'});", 1),
                    ("mmkv.delete(", "mmkv.remove(", 4)]},
    "asyncstorage-mmkv-03": {
        "ver": "4.3.1", "evidence": "File at the repository's HEAD uses createMMKV() and remove().",
        "replace": [("import { MMKV } from 'react-native-mmkv';", "import { createMMKV } from 'react-native-mmkv';", 1),
                    ("const storage = new MMKV({ id: 'italian-bridge-settings' });", "const storage = createMMKV({ id: 'italian-bridge-settings' });", 1),
                    ("storage.delete(name);", "storage.remove(name);", 1)]},
    "asyncstorage-mmkv-04": {
        "ver": "4.3.2", "evidence": "Developer's own fix: commit 753ecf9 ('MMKV v4') switches to createMMKV() and notes 'v4 renamed delete(key) to remove(key)'.",
        "replace": [("const { MMKV } = require('react-native-mmkv');", "const { createMMKV } = require('react-native-mmkv');", 1),
                    ("_mmkv = new MMKV({ id: 'muzix' });", "_mmkv = createMMKV({ id: 'muzix' });", 1),
                    ("      mmkv.delete(key);", "      mmkv.remove(key);", 1)]},  # memoryStorage.delete (a Map) stays
    "asyncstorage-mmkv-05": {
        "ver": "4.3.2", "evidence": "File at the repository's HEAD uses storage.remove().",
        "replace": [("storage.delete(STORAGE_KEY);", "storage.remove(STORAGE_KEY);", 1)]},
}


def main():
    for mid, fx in FIXES.items():
        d = os.path.join(ROOT, "data", mid)
        meta = json.load(open(os.path.join(d, "meta.json")))
        f = meta["files"][0]
        ext = os.path.splitext(f["after_file"])[1]
        text = open(os.path.join(d, f["after_file"])).read()
        for old, new, n in fx["replace"]:
            found = text.count(old)
            if found != n:
                sys.exit(f"{mid}: expected {n} x {old!r}, found {found}")
            text = text.replace(old, new)
        ref = f"after_ref{ext}"
        open(os.path.join(d, ref), "w").write(text)
        json.dump({"files": {f["before_file"]: ref},
                   "reason": V4.format(ver=fx["ver"]), "evidence": fx["evidence"],
                   "replacements": [{"old": o, "new": nw, "count": n} for o, nw, n in fx["replace"]],
                   "note": "Version-corrected reference made by the study authors; only the listed API names differ from the developer's commit."},
                  open(os.path.join(d, "reference.json"), "w"), indent=1)
        print(f"{mid}: wrote {ref} ({len(fx['replace'])} replacement rules)")


if __name__ == "__main__":
    main()
