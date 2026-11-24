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

## 2026-11-21: Reframing and Phase 3 preparation

### New research question (from the PI brief)
"With 2026 models, where do LLM library migrations in JS/TS and React Native still go wrong in ways
that compile and look right?" The original paper used 2024 models (GPT-4o, Llama 3.1) on Python only;
the lab has moved to LLM-based tools (MigrateLib, MigMate, Byam) and to detecting wrong LLM code. The
pilot therefore focuses on **silent failures**, not just a success rate. README, SCORING.md, and the
planned summary structure are updated accordingly.

### Scoring change
Added a silent-failure flag with types version-drift / async-semantics / mutability / error-handling /
missing-plugin/config / other, in two tiers (parse-silent, typecheck-silent), applied to LLM outputs
and, separately, to developer versions. This also settles the open MMKV ground-truth question from
Phase 2: code-change labels stay relative to the developer version (as in the paper), and correctness
against the pinned version goes in the silent-failure flag. See SCORING.md.

### Models: frontier + small (mirrors GPT-4o vs GPT-4o-mini)
Candidates and prices (checked 2026-11-21 on the providers' model pages), all in `scripts/models.json`:
claude-opus-5-5 ($4/$20, cutoff Jun 2026), claude-haiku-5-5 ($0.10/$0.50, Jun 2026),
gpt-6.2-astra ($8/$40, 2026-05-18), gpt-6.2-sol ($2/$10, 2026-06-01), gpt-6-luna ($0.10/$0.50,
2026-05-18). Final pair awaiting the PI's choice.

### Deviation: temperature 0 is not available on every current model
- Claude: current models reject temperature/top_p/top_k (sampling parameters removed from the API);
  Opus 5.5 thinking cannot be disabled. Source: Anthropic API docs / Claude API skill reference.
- OpenAI: all current flagships are reasoning models. Their docs pages don't state temperature support;
  community reports (GPT-5.x) say temperature is accepted only at reasoning effort `none`, which only
  Terra and Luna offer. **Unverified for GPT-6.x**; `--smoke` will test it.
- Handling: send temperature=0 wherever the API accepts it (1 run). Where it is not accepted: do not
  send it, fix the effort level and record it, and run each file 3 times so output variance can be
  reported. The run script never silently retries without temperature after a rejection.
- Server-side refusal fallbacks (recommended in Anthropic docs for Opus 5.5) are **disabled**: they
  could substitute a different model and break model attribution. A refusal is recorded as a
  response failure.

### Memorization split (for the threats section)
All candidate models have training cutoffs of May–June 2026. Commits after every candidate's cutoff:
asyncstorage-mmkv-04 (2026-07-31), moment-dayjs-03 (2026-07-24), request-axios-02 (2026-10-04);
plus reserves asyncstorage-mmkv-05 (2026-07-25) and moment-dayjs-05 (2026-07-08). The other 7 kept
commits predate the cutoffs and may be memorized. (This corrects an earlier assumption that the 2026
commits were generally post-cutoff.) The MMKV v4 API (released 2025-10-20) predates every cutoff.

### Phase 3 harness (no API calls made yet)
`scripts/run_all.py` (`--dry-run`, `--smoke`, full; resumable), `scripts/models.json`,
`requirements.txt`, `.env.example`. Logs per call to `results/runs.jsonl`: requested and returned
model ID, UTC date, effort, temperature sent, input/output (and reasoning) tokens, cost, stop reason,
response-failure flag. Offline checks: prompt filling and code-block extraction tested.
**Blocked:** no `.env`, no API keys in the environment, SDKs not yet installed.

## 2026-11-21: Model choice and first API attempt
- PI chose **gpt-6.2-astra** (frontier, effort medium, no temperature, 3 runs/file) and **gpt-6-luna**
  (small, effort none, temperature 0, 1 run/file). Estimated cost ≈ $6.60 (approved over the $5 threshold).
- OpenAI SDK installed in `.venv` (openai 3.57.0, pinned in requirements.txt).
- Smoke test → HTTP 429 "You have no credits remaining": the OpenAI account needs prepaid API credits.
  No tokens were billed. `run_all.py` now stops cleanly on 401/403/429 instead of crashing.
- Email addresses are now redacted from extracted commit messages (one Co-authored-by address in
  moment-dayjs-02). It remains in commit b333dc0 of this repo's history; it is already public in the
  upstream Gladys repository.

## 2026-11-22: Platform and test coverage of the kept migrations
Checked each repo at the migration commit (package.json deps, test framework, test files).
- Platform: all 4 MMKV migrations are React Native apps (3 Expo), TypeScript. moment/request
  migrations are React web (Obojobo JSX, githunt), Node server (Gladys), a Vue app's plain TS util
  (fsp-world), a Node CLI/library (ui5-nwabap-deployer) and an Electron app's Node side (sw-exporter).
- Tests covering the migrated code: only moment-dayjs-02 (Gladys caldav formaters/requests/sync tests,
  which inject moment and were updated in the migration commit). githunt has a single render smoke test.
  Reserve moment-dayjs-05 (appium) has test/unit/commands/general-specs.ts. No React Native migration
  has tests for its storage code.
- Consequence: like the paper, only a subset is test-evaluable, here effectively 1/10. Scoring relies on
  manual review plus parse/type checks; the lack of tests is itself an argument for the silent-failure
  focus.

## 2026-11-22: Phase 3 run and Phase 4 automatic scoring
### Run
- 60 calls (gpt-6.2-astra 3×15 files, gpt-6-luna 1×15 files at temperature 0), all `completed`, all with
  exactly one code block; returned model IDs equal the requested IDs. Cost $1.51 (estimate was $6.60:
  the estimate assumed ~2.5k reasoning tokens/call; Astra used 614 reasoning tokens in total).
- Smoke test: Luna accepted temperature=0 at effort none. Astra outputs differ across runs in 4/10 migrations.
- All 45+15 outputs parse (@babel/parser): **no syntax errors**.

### Automatic scoring (suggestions only)
- 102 developer changes (diff hunks); 69 change×output rows matched verbatim (`exact`, auto); 202 rows,
  8 extra LLM changes, 27 migration-level rows and 16 silent-failure candidates await manual labels.
- Heuristic fixes made after inspecting real outputs (each verified by hand):
  1. MMKV `.delete()` flag fired on a JS `Map` (`memoryStorage.delete`) in Astra's muzix output → now
     ignores receivers created with `new Map/Set`. Astra's muzix output uses `.remove()` on MMKV: no flag.
  2. Added axios check: `error.response.*` read without guarding `error.response` (throws on network
     errors). Flags the developer's request-axios-01 catch block (`oRequestError.response.data`).
     Luna's swag-logger *does* guard it (checked), so no flag there.
- Analyst verification of every candidate (summary for the reviewer, not final labels):
  - Astra: 0 candidates. It used the correct v4 API (`createMMKV`, `.remove`) in all 4 MMKV migrations,
    including -01 and -03 where the developer used v3. In Obojobo it kept `format('ll')` and added
    `localizedFormat` (equivalent; the developer instead rewrote the format string). In Gladys it replaced
    `format('x')` with `.valueOf()` and registered duration/isBetween; note it calls module-level `dayjs(...)`
    in places where the original used the injected `this.moment` (check whether that counts as refactoring).
    In request-axios-02 it used `validateStatus: () => true` to keep request's "resolve on any status".
  - Luna: v3 API in MMKV-01 and -04 (same as developer); MMKV-02 mixes `createMMKV()` (v4) with `.delete()`
    (v3) where the developer was correct; MMKV-03 correct v4. Gladys: no dayjs plugins registered in any file
    → `this.dayjs.duration`/`.isBetween` throw at runtime and `format('x')` returns the literal "x"
    (`parseInt` → NaN), the clearest silent failure found. request-axios-02 flag is **weak**: success now
    means any 2xx instead of exactly 200.
- Reviewer hint: several developer hunks are not migration edits (e.g. MMKV-01 key renames dropping `@`,
  moment-03 variable rename `m`→`d`, trivia/MMKV try/catch removal); mark them `excluded` rather than counting
  an LLM that leaves them alone as wrong.
- summary.md fix: the first draft counted *suggested* `alternative` labels as correct (showing 100%). Now
  unreviewed rows are reported as **pending**, silent failures as **candidates**, and the report is marked
  PRELIMINARY until all suggestion rows have final labels.

## 2026-11-23: Review page for the manual labelling
- `tools/review/index.html` + `tools/review/data.json` (built by `scripts/build_review_page.py`): one card
  per review item, labels saved to the page's database as they are set; published privately on claude.ai.
- `scripts/import_labels.py` writes exported labels into the `final_*` columns of manual_review.csv.
- score.py: item_ids are now unique (6 ids were duplicated, e.g. two version-drift candidates on one output,
  now suffixed `|1`, `|2`), and re-running scoring keeps existing final labels (tested by round trip).
- Storage check: wrote, listed and deleted one probe document in the page's `labels` collection.

## 2026-11-23: Version-corrected reference, matching diffs, label reset
- PI question: why does the LLM use `.remove()` where the developer used `.delete()`; is the 1:1 comparison
  broken? Checked: the lockfile at every MMKV commit resolves **v4** (4.1.2, 4.3.1, 4.3.1, 4.3.2; reserve 4.3.2).
  Published types: 3.3.3 has `class MMKV` + `delete(key)`; 4.1.2 exports `MMKV` as a type only, `createMMKV()`
  and `remove(key)`. The developers wrote v3 code against v4; RapidCapsule's same-day history shows
  migration → add nitro-modules → downgrade to v2.12.2 → "Use MMKV v4" (new MMKV→createMMKV, delete→remove);
  muzix's fix 753ecf9 comments "v4 renamed delete(key) to remove(key)". So the LLM was not using another
  version; the developer was. The prompt (as in the paper) gives no version, so each model guesses.
- Consequence: scoring against the committed code auto-labelled Luna's `.delete()` as `exact` and could only
  label Astra's `.remove()` `alternative`. Fix: version-corrected reference files (scripts/make_corrected_refs.py,
  data/<id>/after_ref.ts + reference.json) for MMKV -01/-03/-04/-05; 23 review rows are `version_corrected`.
  Summary adds "% correct excluding version-corrected changes" and a v4-vs-v3 count per model.
- Review UI: LLM side now shown as the same `-`/`+` diff over the same before-lines as the developer side
  (PI feedback: "aligned region" was hard to compare). Notes where developer-added lines appear elsewhere.
- Suggestions: `excluded` only for pure renames (identifier/string-literal changes that name neither library),
  e.g. moment-03 `m`→`d`, MMKV-01 key renames. A first broader rule ("names neither library") wrongly suggested
  `excluded` for Gladys C13 (`startDate = startDate.set(...)`, an immutability fix) and was replaced.
  `not-attempted` when the LLM left the lines unchanged.
- Labels reset at the PI's request: 2 saved labels deleted from the page database (copy kept outside the repo);
  page backup key bumped to v2 so older browser backups are ignored.
- Follow-up (PI screenshot): the PI read the left pane (our v4 correction, `mmkv.remove`) as the developer's
  change and the amber box as an afterthought, i.e. the card suggested the developer fixed delete→remove while
  the LLM regressed. In fact the developer committed `mmkv.delete` (v3) and Luna wrote `.delete` too. Fixed the
  card: version-corrected changes now show three named panes (developer committed | our v4 correction | LLM),
  all as diffs of the same original lines; fixed an uppercase CSS leak and blank lines between diff lines.
  Suggestion for an LLM v3-only call on a version-corrected change is now `wrong-api`.
- PI screenshot 2 (MMKV-02, Astra r1): "where did `storage` come from, and is the inline adapter right?"
  `storage` is `const storage = createMMKV();` at line 7 of the LLM file, outside the shown lines. Equivalence
  checked against @supabase/auth-js 2.98.0 (resolved in the lockfile): `SupportedStorage` methods may return
  `T | Promise<T>` and the library awaits every call, so Astra's synchronous inline adapter works; setItem is only
  called with `JSON.stringify(data)`, so the developer's `value == null` branch never runs. One difference: the
  developer used a separate MMKV instance (`id: 'supabase-auth'`), Astra the default instance (like AsyncStorage,
  one shared store). Suggested label: alternative.
- Merged linked developer changes (helper declared in one change, used by exactly one later change): 6 merges
  (MMKV-02 C3+C4, MMKV-03 C2+C3, MMKV-04 C1+C2, request-axios-01 C12–C15, request-axios-02 C2+C3, C6–C8).
  Two wrong merges in a first pass were fixed (same-named locals in different methods in MMKV-04; a merge
  swallowing Gladys' excluded non-migration change). Cards now note when the LLM uses a name it defined elsewhere.
- Labels: 22 of the PI's 23 saved labels still match; the one on MMKV-02 Astra C3 (now C3+C4) was removed.
- Migration-status rule agreed with the PI (written into SCORING.md): names the developer changed but the LLM
  kept are not LLM extra changes (the prompt forbids refactoring). New extra-change label
  `migration-equivalent` (the LLM's version of a developer change placed elsewhere, e.g. MMKV-04 Astra's
  `let nativeStorage = null` ≙ developer's `let _mmkv = null`); not penalised. The review page now shows a live
  suggested status on each migration card, computed from the reviewer's own labels in that view.
- PI question (Obojobo C3): why did the LLM keep `format('ll')`? Checked dayjs 1.8.22 (lockfile):
  localizedFormat supports `l{1,4}`; `ll` = `LL` with the month shortened = `MMM D, YYYY`, identical to the
  developer's hand-written format in English. Both models import and extend localizedFormat → `alternative`
  (locale-aware like moment; the developer's choice avoids the plugin, matching the commit's bundle-size goal).
  Removed noisy "defined by the LLM" notes for import/require lines.

## 2026-11-23: Test-based check for moment-dayjs-02 (Gladys) — `scripts/run_gladys_tests.sh`
PI questions: why did the developer import and extend four plugins when the LLM didn't, and why `this.dayjs` vs
`dayjs`? Does it matter at runtime?
- Plugins: the developer's four extends each serve a call they kept: duration (`this.dayjs.duration`),
  advancedFormat (`format('x')`), isBetween, objectSupport (`.set({hour: 0, …})`). Astra registered only duration and
  isBetween (in formaters.js) and rewrote the other two calls so no plugin is needed: `format('x')` → `.valueOf()`,
  `.set({hour:0,…})` → `.startOf('day')`. Luna kept `this.dayjs.duration`, `.isBetween`, `format('x')` and
  registered **no plugin anywhere**.
- `this.dayjs`: Gladys injects dayjs into the handler (`new CalDAVHandler(…, dayjs, …)` → `this.dayjs`). Astra
  requires dayjs itself in formaters.js and ignores the injected one; Luna keeps the injection.
- Ran the project's formatter tests (migration commit; dayjs 1.10.4, chai 4.2.0, sinon 7.2.4, mocha 8.3.2), with
  the developer's unrelated `Object.keys(event.recurrences)` fix applied to LLM outputs (otherwise 2 tests fail for
  every model for a non-migration reason) and a utc shim for the test's own UTC helper:
  - developer: 6/6 everywhere.
  - Astra (r1–r3 identical): 6/6 in production wiring and in the suite at TZ=UTC; **1/6 in the suite at
    TZ=America/New_York**, because the tests inject a UTC dayjs through `this.dayjs` and Astra bypasses it. Under
    production wiring its recorded output is **byte-identical to the developer's** in UTC, New York and Tokyo:
    no runtime difference; it breaks the tests' injection seam (tests become timezone-dependent).
  - Luna: **6/6 in the project's test suite** (the test file registers duration/advancedFormat/isBetween globally,
    masking the missing registrations), but **1/6 under production wiring**: `this.dayjs.duration is not a function`,
    `isBetween is not a function`, `RangeError: Invalid time value` (from `format('x')` → "x" → NaN).
- Finding: the existing tests would pass Luna's broken migration. A silent failure that type-checks *and* passes
  the project's tests, caught only by running with production wiring.
- PI question (moment-dayjs-04 githunt): developer removed `.clone()`, Astra kept it. Ran all three forms against
  dayjs 1.11.20 (lockfile): developer `to.subtract(1,'day')`, Astra `to.clone().subtract(1,'days')` (r1–r3 identical),
  Luna `to.subtract(1,'days')` give identical results for day/week/month/year; `to` stays unchanged in all; dayjs
  keeps `clone()` for moment compatibility and accepts plural units; `diff(…,'hours')` = `diff(…,'hour')`. In moment,
  `.clone()` was needed because `subtract` mutates; in dayjs every operation returns a new object, so it is
  redundant but harmless. Astra kept it per the "do not refactor" instruction; the developer's commit message says it
  removed clone because "dayjs is immutable by default". Label: alternative. (The dangerous direction is the reverse:
  moment code that relied on mutation without reassignment, e.g. Gladys C13 `startDate.set(...)`.)

## 2026-11-24: request-axios-01 (ui5-nwabap-deployer) — behaviour harness `scripts/run_adt_harness.sh`
PI: developer and LLMs went in completely different directions; how to review them?
- Developer: rewrote sendRequest around axios + retry-axios (replaced the `backoff` library, n:m), new option
  translation (httpsAgent, proxy URL parsing, params, auth username/password), joined set-cookie into a string,
  validateStatus `< 999`, statusCode/body aliases. Astra (3 runs, ≤4 lines apart) and Luna: minimal — kept `backoff`
  and the request-style option object, swapped the call to axios.
- Harness (local HTTP server; axios 0.19.2, retry-axios 2.1.2, backoff 2.5.0, request 2.88.2 = ^ranges at the
  commit date, no lockfile): CSRF fetch, PUT with body, 404, network error. Results (results/adt_harness.txt):
  - original: query `sap-client=100&sap-language=EN`, cookie joined, 404 returned normally, network errors retried.
  - developer: **sap-client missing**; network error → TypeError in catch (`response.data` of undefined),
    callback never called; only 1 retry. Code reading + repo history: useStrictSSL and proxy read from the wrong
    object (ignored). All four fixed later by the developer (c8d2739, 3387683, 496629b, 61c9732).
  - Astra: everything as original **except the session cookie, sent as `[object Object]`**: axios 0.19.2
    mergeConfig turns an array header into an object. The developer's cookie-join loop was required by axios.
  - Luna: same cookie bug; **PUT body empty** (`body` not mapped to `data`); 404 rejected and retried by backoff;
    no statusCode/body aliases (callers see undefined status); proxy passed as string.
- New mechanism: `results/analyst_findings.json` (verified findings with evidence) → score.py adds them as
  `[verified]` silent-failure rows. 9 findings (4 developer, 1 Astra ×3 groups, 4 Luna). All 133 existing labels
  still match.
- Comment-only developer changes (only JSDoc or // comment lines) are now suggested `excluded` (PI question on request-axios-01 C3/C4: JSDoc @param descriptions added by the developer).
- request-axios-01 C10 (PI screenshot): the line diff paired the developer's deletion of the sap-client block (their
  bug) with unrelated added proxy-auth lines. Because the developer rewrote the whole function, most cards in this
  migration mix "removed old request/backoff code" with "unrelated new axios code". Added per-card analyst notes
  (`change_notes` in results/analyst_findings.json; score.py prefixes the reason with "[analyst note]" and applies
  a per-model suggestion) for 15 developer changes, based on the harness and code reading: backoff -> retry-axios swap,
  async signature, header helpers and the sap-client deletion -> excluded; auth, strictSSL agent, proxy object, qs ->
  params, validateStatus, statusCode/body aliases -> judged per model (Luna wrong-api on proxy, validateStatus,
  aliases); cookie join -> not-attempted for both.
- Re-check of Luna on request-axios-01 (PI request): C7 corrected to wrong-api for Luna (the card also holds
  `data = oRequestOptions.body`; Luna never maps body -> data, verified empty PUT bodies), earlier table said
  alternative. Luna changed the in-file caller (determineCSRFToken) to read status/data instead of adding
  statusCode/body aliases: works in this file, but the 8 callers in FileStore.js/TransportManager.js (not shown to
  the model, one file per prompt) still read statusCode/body; C20 stays wrong-api with that caveat; the caller edit
  is suggested migration-equivalent (new `extra_notes` in analyst_findings.json). By the agreed rule Luna's status
  is partially-correct (3 required changes correct, 6 not), not incorrect as I said earlier.
- request-axios-02 swag-logger (PI question: library difference?). No: axios 1.20.0 (lockfile). Ran original,
  developer, Astra r1, Luna r1 against 200/500/302 (scripts/swag_harness.cjs). Astra and Luna reproduce the
  original's log messages and redirect behaviour (validateStatus: () => true, status check kept in .then); the
  developer moved the check into validateStatus === 200 and added maxRedirects: 0, so 500 logs axios's message and a
  302 logs an error. Both are valid translations; the developer's version changes behaviour on purpose. Label: alternative.
- request-axios-02 full review (PI request). Ran version-checker too (scripts/version_checker_harness.cjs): same logs,
  User-Agent and plugin disabling in all versions for same/newer version, 404, network error; for a 200 without
  tag_name the original crashes (uncaught, plugin stays enabled), Astra reproduces that, developer and Luna log an
  error. Per-card notes explain the strategies (developer: validateStatus === 200 + .catch/.finally; Astra: request's
  model, every status resolves / failures become null, original if/else kept; Luna: axios default, error branch in
  .catch). Fixed suggestions: Astra C9/C11 not-attempted -> alternative; C12/C13 (try/catch removal) -> excluded.
  New `silent_notes`: checked heuristic candidates; Luna's error-handling candidate marked "not a failure" (the page
  now suggests "no" for such cards).

## 2026-11-24: Manual review imported
- 236 labels exported from the review page (results/labels_export.json) and imported: 230/230 suggestion rows
  labelled (+6 auto rows spot-checked). summary.md regenerated without the PRELIMINARY banner.
- Consistency check (reviewer's migration status vs the agreed rule applied to their own card labels): 18/27 agree.
  The 9 differences, to be resolved with the PI (no labels changed by me):
  - moment-dayjs-04 Astra C5–C8 labelled not-attempted (kept .clone()/plural units; shown equivalent) while status
    is correct; asyncstorage-mmkv-04 Astra C6/C8 ×3 runs labelled not-attempted (developer removed a harmless
    try/catch) while status is correct.
  - moment-dayjs-02 Luna C1/C2 labelled alternative although Luna registers no plugins (the 3 silent failures are
    confirmed yes and the status is partially-correct).
  - moment-dayjs-04 Luna status partially-correct with all cards correct; new finding: Luna imports
    `dayjs/plugin/diff`, which does not exist in dayjs 1.11.20 (MODULE_NOT_FOUND), so app.js fails to build. My
    extra-change heuristic suggested `migration-equivalent` for it (it names dayjs), which was wrong.
  - asyncstorage-mmkv-01 Astra and asyncstorage-mmkv-02 Astra G2/G3: status correct-with-extra-changes with no
    extra change labelled (rule gives correct).
- Consistency decisions (PI, 2026-11-24), recorded in results/label_corrections.json (17 labels, each with a
  reviewer note) and written back to the review page database: moment-dayjs-04 Astra C5–C8 -> alternative;
  asyncstorage-mmkv-04 Astra C6/C8 (G1–G3) -> excluded; moment-dayjs-02 Luna C1/C2 -> not-attempted; moment-dayjs-04
  Luna extra change -> non-refactoring plus a new verified silent failure (other: hallucinated `dayjs/plugin/diff`,
  MODULE_NOT_FOUND); asyncstorage-mmkv-01 Astra and -02 Astra G2/G3 status -> correct.
- Remaining status/rule differences, kept as the PI's judgement: asyncstorage-mmkv-04 Astra G1/G3 (extra
  `let nativeStorage` labelled refactoring-only, status correct) and moment-dayjs-04 Luna (status partially-correct
  because its extra change breaks the build, which the rule does not capture).
- Final headline numbers (results/summary.md): code changes correct Astra 99% (231/234), Luna 78% (62/80); migrations
  correct or correct-with-extra-changes Astra 90% (27/30 runs), Luna 40% (4/10); runs with >=1 confirmed silent
  failure Astra 10% (3/30, all the request-axios-01 cookie), Luna 60% (6/10). Developer versions: 7 confirmed
  silent failures across 4 migrations.

## 2026-11-24: Phase 5 (final)
- summary.md recomputed from the reviewer's final labels only (no labels changed in this step; automatic `exact`
  rows count as correct per the protocol). Added: curated silent-failure examples (lines copied from the data
  files, 4 code lines each), property breakdown, "doesn't fit PyMigTax" section (reviewer-tagged: none, the
  fits_taxonomy column is empty for all 93 changes; analyst observations listed separately), updated threats.
- Sanity check (results/sanity_check.txt): 10 migrations, 93 developer changes, 305 review rows (231 human-labelled,
  74 automatic exact of which 6 human-checked), 0 rows with missing labels, 0 silent failures without a type.
- Example 2 (MMKV-02 Luna `.delete()`) is based on the published v4 types, not executed; stated in the summary.
- README rewritten with results, "How this was built" and full re-run steps.
