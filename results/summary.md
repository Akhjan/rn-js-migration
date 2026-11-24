# Results: silent failures in LLM library migrations (JS/TS, React Native)

Models: `gpt-6.2-astra` (frontier, effort medium, temperature not supported), `gpt-6-luna` (small, effort none, temperature 0)
  
Run dates: 2026-11-22 to 2026-11-22. Migrations: 10 (10 main). Counting unit: one LLM run = one migration attempt.

## (a) Code changes correct

Confirmed = automatic `exact` match or a human `final_label`. Rows that still carry only a suggestion are counted as *pending*, never as correct.

For MMKV -01/-03/-04 the reference is version-corrected (the developer's v3 calls replaced by the v4 API installed at the commit; see SCORING.md). The last column leaves those changes out, which keeps the number comparable to a developer-only protocol.

| model | correct (confirmed) | incorrect (confirmed) | pending review | migrations fully correct (confirmed)* | correct, excluding version-corrected changes |
|---|---|---|---|---|---|
| `gpt-6.2-astra` | 99% (231/234) | 1% (3/234) | 0% (0/234) | 90% (27/30) | 99% (210/213) |
| `gpt-6-luna` | 78% (62/80) | 22% (18/80) | 0% (0/80) | 40% (4/10) | 82% (60/73) |

**Version-corrected changes** (where the developer's committed code would not run on the installed library):

| model | confirmed correct vs the corrected (v4) reference | LLM wrote a v3-only call | other / pending |
|---|---|---|---|
| `gpt-6.2-astra` | 21 | 0 | 0 |
| `gpt-6-luna` | 2 | 5 | 0 |

\* `correct` or `correct-with-extra-changes`. Paper reference (GPT-4o, Python, 2024 models): ~94% of code changes and ~57% of migrations correct.

## (b) Silent failures

An output is a silent failure if it parses (type check not run in project context, so these are *parse-silent*), yet is wrong for the project's pinned library versions. See SCORING.md.

| model | runs with ≥1 silent failure | silent failures (migration × type) | by type |
|---|---|---|---|
| `gpt-6.2-astra` | 10% (3/30) | 1 | other: 1 |
| `gpt-6-luna` | 60% (6/10) | 7 | version-drift: 3, other: 2, error-handling: 1, missing-plugin/config: 1 |

**By pair** (migration × type, counted once per model):

| pair | `gpt-6.2-astra` | `gpt-6-luna` | developer |
|---|---|---|---|
| asyncstorage-mmkv | 0 | version-drift ×3 | version-drift ×3 |
| moment-dayjs | 0 | other ×1, missing-plugin/config ×1 | 0 |
| request-axios | other ×1 | error-handling ×1, other ×1 | error-handling ×1, other ×1 |

**Per migration** (confirmed silent failures by type; runs in brackets):

| migration | `gpt-6.2-astra` | `gpt-6-luna` | developer |
|---|---|---|---|
| asyncstorage-mmkv-01 | – | version-drift [r1] | version-drift |
| asyncstorage-mmkv-02 | – | version-drift [r1] | – |
| asyncstorage-mmkv-03 | – | – | version-drift |
| asyncstorage-mmkv-04 | – | version-drift [r1] | version-drift |
| moment-dayjs-01 | – | – | – |
| moment-dayjs-02 | – | missing-plugin/config [r1] | – |
| moment-dayjs-03 | – | – | – |
| moment-dayjs-04 | – | other [r1] | – |
| request-axios-01 | other [r1]<br>other [r2]<br>other [r3] | error-handling [r1]<br>other [r1] | error-handling, other |
| request-axios-02 | – | – | – |

## (c) Silent-failure examples

Three confirmed silent failures. In each diff, `-` lines are the developer's (reference) code and `+` lines the LLM's; every line is copied from the file named, line number in brackets.

### moment-dayjs-02 (Gladys) · `gpt-6-luna` · missing-plugin/config

The developer registers the dayjs plugins the code needs; Luna registers none in any of the three files but keeps the calls that need them.

```diff
# developer, caldav/index.js (moment-dayjs-02/after_caldav-index.js)
- dayjs.extend(duration);    [17]
- dayjs.extend(advancedFormat);    [18]
# gpt-6-luna, calendar.formaters.js (no dayjs.extend in any Luna file) (moment-dayjs-02/llm/gpt-6-luna_calendar.formaters.r1.js)
+ endDate = this.dayjs(event.start).add(this.dayjs.duration(event.duration));    [17]
+ const duration = parseInt(endDate.format('x'), 10) - parseInt(startDate.format('x'), 10);    [23]
```

Wired as in the app, 5 of 6 project tests fail (`this.dayjs.duration is not a function`, `isBetween is not a function`, `Invalid time value` from `format('x')` returning "x"); the project's own test suite passes because the test file registers the plugins itself (scripts/run_gladys_tests.sh).

### asyncstorage-mmkv-02 · `gpt-6-luna` · version-drift

react-native-mmkv 4.3.1 is installed. The developer uses the v4 API throughout; Luna creates the instance with v4's createMMKV() but removes keys with v3's delete().

```diff
# developer (asyncstorage-mmkv-02/after.ts)
- const supabaseStorage = createMMKV({ id: 'supabase-auth' });    [21]
- supabaseStorage.remove(key);    [30]
# gpt-6-luna (asyncstorage-mmkv-02/llm/gpt-6-luna.r1.ts)
+ const storage = createMMKV();    [7]
+ storage.delete(key);    [15]
```

Per the react-native-mmkv 4.x type definitions the instance has remove() and no delete(), so this line throws a TypeError whenever Supabase removes a stored key (e.g. on sign-out). Parses fine. (Not executed; based on the published types.)

### request-axios-01 · `gpt-6.2-astra` (all 3 runs) · other

With request, an array cookie header worked. axios 0.19.2 merges an array header into an object. The developer joins the cookies into one string; Astra keeps the array.

```diff
# developer (request-axios-01/after.js)
- this._sSAPCookie = "";    [78]
- this._sSAPCookie += oResponse.headers["set-cookie"][i] + ";";    [80]
# gpt-6.2-astra (request-axios-01/llm/gpt-6.2-astra.r1.js)
+ this._sSAPCookie = oResponse.headers["set-cookie"];    [79]
+ oMutableRequestOptions.headers["cookie"] = this._sSAPCookie;    [152]
```

Against a local server the request carries `cookie: [object Object]` (scripts/run_adt_harness.sh), so the SAP session is lost and CSRF-protected uploads would be rejected. The only silent failure found in Astra's output.

## Migration-level status

| model | correct | correct-with-extra-changes | partially-correct | incorrect | syntax-error | response-failure | pending |
|---|---|---|---|---|---|---|---|
| `gpt-6.2-astra` | 23 | 4 | 3 | 0 | 0 | 0 | 0 |
| `gpt-6-luna` | 4 | 0 | 6 | 0 | 0 | 0 | 0 |

## Code changes correct by pair (confirmed only)

| pair | `gpt-6.2-astra` | `gpt-6-luna` |
|---|---|---|
| asyncstorage-mmkv | 100% (51/51), 0 pending | 53% (10/19), 0 pending |
| moment-dayjs | 100% (135/135), 0 pending | 96% (43/45), 0 pending |
| request-axios | 94% (45/48), 0 pending | 56% (9/16), 0 pending |

## Code changes correct by PyMigTax-style category

_Tags are automatic suggestions from score.py; 0 of 93 developer changes have reviewer-confirmed tags. Excluded (non-migration) changes are left out._


**program element**

| program element | `gpt-6.2-astra` correct | `gpt-6-luna` correct |
|---|---|---|
| function call | 100% (168/168) | 84% (47/56) |
| attribute/other | 75% (9/12) | 17% (1/6) |
| import | 100% (30/30) | 90% (9/10) |
| config/plugin registration | 100% (12/12) | 75% (3/4) |
| JSX expression | 100% (6/6) | 50% (1/2) |
| constructor call | 100% (6/6) | 50% (1/2) |

**cardinality**

| cardinality | `gpt-6.2-astra` correct | `gpt-6-luna` correct |
|---|---|---|
| 1:1 | 100% (129/129) | 98% (42/43) |
| n:m | 100% (54/54) | 56% (10/18) |
| 1:n | 90% (27/30) | 40% (4/10) |
| 1:0 | 100% (12/12) | 50% (3/6) |
| 0:1 | 100% (9/9) | 100% (3/3) |

**property**

| property | `gpt-6.2-astra` correct | `gpt-6-luna` correct |
|---|---|---|
| element name change | 98% (141/144) | 71% (34/48) |
| argument transformed | 100% (132/132) | 86% (38/44) |
| (none) | 100% (27/27) | 73% (8/11) |
| async transformation | 100% (42/42) | 50% (7/14) |
| output transformation | 100% (12/12) | 75% (3/4) |

## Changes that don't fit PyMigTax

**Reviewer-tagged: none.** The `fits_taxonomy` column in results/dev_changes.csv is empty for all 93 developer changes (the review page did not ask for taxonomy tags), so there is no reviewer-tagged list.


Analyst observations (not reviewer-tagged), change kinds the taxonomy's element/cardinality/property axes describe poorly:

- **Target-library version drift**: asyncstorage-mmkv-01/-03/-04 (23 version-corrected rows): the needed change depends on which version of the *target* library is installed (v3 `new MMKV`/`delete` vs v4 `createMMKV`/`remove`). The taxonomy maps source to target APIs and has no axis for the target's own version.
- **Plugin registration as a prerequisite**: moment-dayjs (e.g. -02 C1/C2, -01 C1): `dayjs.extend(plugin)` adds no call-site mapping; it enables other mapped calls elsewhere (even in another file). It fits no element type well (closest: config), and its absence only shows at the call sites.
- **Behavioural defaults**: request-axios-01 C19 / -02 C2+C3: `validateStatus` exists because request resolves on every HTTP status and axios rejects non-2xx. It is a 0:1 configuration change that encodes an error-handling difference, not an API replacement.
- **Data-representation differences**: request-axios-01 C5: joining `set-cookie` into a string is needed because axios 0.19.2 serialises array headers differently; no API element changes.
- **Immutability**: moment-dayjs-02 C13: `startDate.set(...)` becomes `startDate = startDate.set(...)`. Same API name and arguments; the change is a new assignment because dayjs objects are immutable.


## Run-to-run consistency

- `gpt-6.2-astra`: distinct outputs per migration: asyncstorage-mmkv-01 1/3, asyncstorage-mmkv-02 3/3, asyncstorage-mmkv-03 2/3, asyncstorage-mmkv-04 3/3, moment-dayjs-01 1/3, moment-dayjs-02 1/3, moment-dayjs-03 1/3, moment-dayjs-04 1/3, request-axios-01 3/3, request-axios-02 1/3
- `gpt-6-luna`: distinct outputs per migration: asyncstorage-mmkv-01 1/1, asyncstorage-mmkv-02 1/1, asyncstorage-mmkv-03 1/1, asyncstorage-mmkv-04 1/1, moment-dayjs-01 1/1, moment-dayjs-02 1/1, moment-dayjs-03 1/1, moment-dayjs-04 1/1, request-axios-01 1/1, request-axios-02 1/1

## Before vs after training cutoff

| model | cutoff | confirmed-correct code changes, commits before cutoff | after cutoff |
|---|---|---|---|
| `gpt-6.2-astra` | 2026-05-18 | 98% (153/156) | 100% (78/78) |
| `gpt-6-luna` | 2026-05-18 | 75% (39/52) | 82% (23/28) |

## API usage and cost

| model (returned ID) | calls | input tokens | output tokens | reasoning tokens | cost (USD) |
|---|---|---|---|---|---|
| `gpt-6.2-astra` (gpt-6.2-astra) | 45 | 30846 | 31407 | 614 | 1.5031 |
| `gpt-6-luna` (gpt-6-luna) | 15 | 10282 | 10121 | 0 | 0.0061 |

Total: $1.5091. Per-call records: `results/runs.jsonl`.

## Threats to validity

- **Small n:** 10 migrations (4 React Native/MMKV, 4 moment→dayjs, 2 request→axios; 15 files), 2 models. A pilot; no statistical claims.
- **Memorization:** 7 of 10 commits predate both models' training cutoff (2026-05-18) and may be in their training data; post-cutoff: asyncstorage-mmkv-04, moment-dayjs-03, request-axios-02 (see the before/after-cutoff table).
- **Single annotator:** all 231 non-automatic labels are one reviewer's. The review page showed suggested labels, which can anchor judgement; one suggestion was found to be wrong during the consistency check (Luna's `dayjs/plugin/diff`) and 17 labels were revised by the reviewer after that check (results/label_corrections.json).
- **Ground truth:** 3 of 4 MMKV developer migrations use the v3 API against an installed v4. Code changes there are judged against a version-corrected reference (only the API names changed); the developer's versions are reported as developer silent failures. Without the correction, an LLM repeating the developer's bug would have scored as correct.
- **What 'silent' was checked against:** parsing for all outputs; no type check in project context. Behaviour was executed for 3 migrations only (Gladys tests, request-axios-01 and -02 harnesses); other silent failures come from heuristics, published type definitions and repository history, so some may be missed.
- **One file per prompt** (as in the original protocol): models cannot see callers in other files (e.g. Luna updated the caller inside AdtClient.js, but 8 callers elsewhere still read `statusCode`). This penalises cross-file migrations.
- **Taxonomy tags are automatic**, not reviewer-confirmed; category breakdowns are indicative only.
- **Sampling:** the small model ran at temperature 0 (1 run); the frontier model accepts no temperature, so it ran 3 times per file (run-to-run consistency reported).
- **Dataset:** commits explicitly marked as AI-written were excluded, but unmarked AI-assisted commits may remain; library versions at commit time differ from what each model knows best.
