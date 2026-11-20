# Log

## 2026-11-20 — Phase 1

- Created scaffold (data/, scripts/, results/, prompts/), .gitignore (.env, node_modules).
- Prompt saved verbatim to `prompts/migration_prompt.txt`.
- **Tooling problem:** `gh` CLI is not installed and there is no GitHub token in the
  environment. Collection uses the unauthenticated GitHub REST API via `curl`
  (search API ≈ 10 req/min, core API 60 req/hr) and blobless `git clone` for extraction.
  This limits how many search queries we can run, not data quality.

## 2026-11-20 — Phase 2: collection

### Sources
- **GitHub commit search** (unauthenticated REST API, `scripts/gh_search.py`), 9 queries:
  "AsyncStorage mmkv", "migrate to react-native-mmkv", "replace AsyncStorage with MMKV",
  "async-storage mmkv", "replace moment with dayjs", "migrate moment to dayjs", "moment to dayjs",
  "replace request with axios", "request to axios" (top 100 results each, sorted by best match).
  Raw results cached in `.cache/search/` (gitignored).
- **SALMC** (github.com/guhaiqiao/SALMC), `migration/js_migration.csv`. Real columns:
  `repo_name, commit_sha, time_stamp, add_lib, rem_lib, commit_message, pattern, possible_reason, num, domain`.
  Exact-match rows: `rem_lib=moment, add_lib=dayjs` → 14; `rem_lib=request, add_lib=axios` → 6;
  `@react-native-async-storage/async-storage → react-native-mmkv` → 0 (SALMC predates most MMKV adoption;
  the only async-storage package in it is the older `@react-native-community/async-storage`, never → mmkv).

### Pipeline
1. Title filter (forward direction only). Many MMKV hits are the *reverse* migration
   (MMKV → AsyncStorage "for Expo Go compatibility") or MMKV v3 → v4 upgrades; rejected at title stage.
2. `scripts/screen.py` fetches `github.com/<repo>/commit/<sha>.patch` (not API-rate-limited, but
   returned HTTP 503 under load; added retry/backoff, 4 still failed) and computes: # non-test JS/TS source
   files, # that remove a source-library usage, # that don't (mixed), AI authorship.
3. Manual reading of diffs (`scripts/show_candidate.py`) for those passing filters, checking
   "mostly migration", ≤ 300 lines/file (via raw.githubusercontent.com), and repo type.
4. Fork check: GitHub REST quota (60/h) ran out, so `isFork` was read from the repo HTML page payload;
   validated against a known fork (3yatsu/Spoon-Knife → `isFork:true`). An earlier "forked from" text grep
   was found NOT to work and was discarded.
5. `scripts/extract.py` blobless-clones each kept repo, writes before/after + meta.json, reads the nearest
   package.json at parent and commit for library versions.

### Counts (candidates.csv, 717 commits)
- title-stage rejects: 492; automatic rejects: 178 (+24 that passed filters but were not hand-reviewed
  because the per-pair quota was reached); hand-reviewed: 23 → 10 kept, 2 reserve, 11 rejected.
- Pair 3 (request → axios) has only **2** kept migrations (target was 4; flagged optional).

### Findings during collection (worth reporting)
1. **AI-authored "ground truth" is common in 2026 commits.** 51/187 screened 2026 commits (27%) have an
   explicit AI marker (author `Claude <noreply@anthropic.com>`, `Co-Authored-By: Claude/Copilot`,
   claude.ai/code session link, `AGENT-RUN`, …); 0/38 pre-2026 (SALMC) commits do. This is a lower bound
   (only explicit markers; the regex also matches the word "copilot" anywhere in the message, so a few could
   be false positives). The initial filter only checked trailers; two commits authored *as* Claude
   (zapalote/TapTapSudoku, rili-live/therr-app) were caught only after extending the check to the
   `From:` line. All AI-marked commits are excluded. Several remaining commit messages read as possibly
   AI-assisted but carry no marker; they were kept (unverifiable) — threat to validity.
2. **Developer migrations target the wrong MMKV API.** react-native-mmkv v4 (released 2025-10-20) replaced
   `new MMKV()` with `createMMKV()` and `.delete()` with `.remove()`. Verified in the published
   react-native-mmkv@4.3.1 type definitions: `MMKV` is exported only as a *type*, and the instance has
   `remove()` but no `delete()`. In 3 of 4 kept MMKV migrations (-01, -03, -04) and the reserve (-05), the
   developer declared `react-native-mmkv ^4.x` in package.json but wrote v3 calls. All four repos later
   switched to `createMMKV`/`remove` (RapidCapsuleMobile- even downgraded to v2.12.2 in between). In -04 the
   v3 call is inside try/catch, so under v4 it would silently fall back to in-memory storage. Only -02 uses
   v4 correctly. → The developer version cannot be treated as unconditionally correct ground truth for
   these. Decision needed before scoring (see README / checkpoint).
3. MMKV migrations come from small apps (0–2 stars); moment/request ones include established projects
   (Gladys 3.3k★, appium-xcuitest-driver 905★, sw-exporter 456★). Representativeness differs by pair.
4. moment→dayjs-02 (Gladys) passes `moment` via constructor injection (`this.moment`) into files that never
   import it — a cross-file migration the per-file prompt protocol will handle poorly by design.
5. Recency/memorization split: moment-dayjs-01/-02 and request-axios-01 are 2020–2021 (SALMC; before any
   current model's cutoff). All other kept commits are 2026-03 … 2026-10; whether they post-date a given
   model's training cutoff will be recorded per model in Phase 3.

### Skipped / not done
- `gh` CLI unavailable; GitHub PR search not used (commit search + SALMC only).
- Vue SFC (.vue) migrations treated as out of scope (prompt says JS/TS).
- request → axios: stopped at 2 (optional pair).
