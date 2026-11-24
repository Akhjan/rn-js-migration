# Scoring scheme

Adapted from Nadi et al. (ASE 2025) with one addition: a **silent-failure** flag, because the
question here is where LLM migrations go wrong *in ways that compile and look right*.

All labels produced by scripts are **suggestions**; the human annotator makes the final call in
`results/manual_review.csv`.

## 1. Code-change level (vs. the developer's migration)

For each change in the developer diff (`before → after`), does the LLM output contain an equivalent change?

| Label | Correct? | Meaning |
|---|---|---|
| `exact` | yes | same code after normalisation (whitespace, quotes, semicolons) |
| `alternative` | yes | different but equivalent target-API usage |
| `refactored` | yes | equivalent, restructured |
| `wrong-api` | no | attempted with an incorrect target-API usage |
| `not-attempted` | no | source-library usage left in place |
| `removed-incorrectly` | no | code deleted instead of migrated |

Extra LLM changes not in the developer version: `migration-equivalent` (the LLM's version of a developer change,
placed elsewhere, e.g. a cached-instance variable declared a few lines away; not penalised), `refactoring-only`
(not penalised) or `non-refactoring` (penalised).

**Names.** When the developer renamed something and the LLM kept the original name, that is not an LLM extra
change: the prompt tells the LLM not to refactor. Label a pure rename `excluded`; a rename inside migration code is
judged on the migration part only.

Developer changes that are **not part of the migration** (listed in `meta.json → ground_truth_notes`,
e.g. Gladys `Object.keys(event.recurrences)`) are excluded from the denominator.

**Version-corrected reference.** In asyncstorage-mmkv-01/-03/-04 (and reserve -05) the developer wrote
react-native-mmkv v3 calls (`new MMKV()`, `.delete()`), but the lockfile at each commit resolves v4
(4.1.2 / 4.3.1 / 4.3.2), where those calls do not exist (`createMMKV()`, `.remove()`; checked in the published
type definitions of 3.3.3 and 4.1.2). Each developer later made the same fix in their own repository. Scoring
these against the developer's committed code would reward an LLM for repeating the bug and penalise one that
used the installed API. So code changes for these migrations are judged against a **version-corrected
reference** (`data/<id>/after_ref.ts`, made by `scripts/make_corrected_refs.py`): the developer's file with
only those API names replaced, each replacement listed in `data/<id>/reference.json`. Changes the correction
touches are marked `version_corrected=yes`, and the review card shows what the developer actually committed.
The summary also reports % correct excluding these changes (comparable to a developer-only protocol). The
developer's committed version is still checked for silent failures, where it appears as version drift.

**Linked changes are merged.** When a developer change declares a helper (variable or function, not a library
import) that exactly one later change uses, both are scored as one change, e.g. `C3+C4` = an adapter object and
the line that passes it to `createClient`. Judging them apart produced meaningless labels (the LLM may build the
same adapter inline). A later change that declares the same name (a local in another function) is not a use,
and excluded non-migration changes are never merged.

**Display.** Developer and LLM changes are shown in the same form: a `-`/`+` diff of the same lines of the
original file (one line of context). If developer-added lines appear elsewhere in the LLM file, or the LLM uses a
name it defined outside the shown lines, the card says where.

PyMigTax-style tags per developer change: program element (function call, attribute, import, type,
JSX, hook, config/plugin registration), cardinality (1:1, 1:n, n:1, n:m, 1:0, 0:1), properties
(element name change, argument added/removed/transformed, async transformation, output
transformation). Changes that fit no category are recorded as findings.

## 2. Migration level

`correct` / `correct-with-extra-changes` / `partially-correct` / `incorrect` / `syntax-error` /
`response-failure` (no code block, refusal, or truncated output). Rule, applied from the code-change labels:
`correct` = every non-excluded developer change is exact/alternative/refactored and there is no
refactoring-only or non-refactoring extra change; `correct-with-extra-changes` = same but with such extra
changes; `partially-correct` = some developer changes correct, some not; `incorrect` = none correct. The review
page shows this suggestion live on each migration card.

## 3. Silent failures (new)

An LLM output is a **silent failure** if it

1. parses (Babel / TypeScript parser), **and**
2. type-checks, *when a type check was run in project context* (otherwise recorded as `null`), **and**
3. is semantically wrong for the project at that commit (pinned library versions from
   `meta.json → library_versions`, checked against the library's real docs / type definitions).

Two tiers are reported so the result is honest about what was checked:
- **parse-silent**: passes (1), wrong by (3); type check not run.
- **typecheck-silent**: passes (1) and (2), wrong by (3).

Each silent failure gets one or more types:

| Type | Definition | Typical example in this dataset |
|---|---|---|
| `version-drift` | uses an API from a different library version than the project's pinned version | `new MMKV()` / `.delete()` (v3) with react-native-mmkv ^4 pinned; v4 exports `MMKV` only as a type and has `remove()` |
| `async-semantics` | await/promise handling wrong | leaving `await` on now-sync MMKV calls is harmless, but making an exported function sync while callers rely on `.then()`, or dropping an `await` on something still async, is not |
| `mutability` | relied on moment's mutable objects; silently broken with immutable dayjs | `m.add(1,'day')` without reassignment; `.clone()` semantics |
| `error-handling` | error/exception behaviour changed | axios rejects on non-2xx by default, `request` does not; `validateStatus`; error object shape |
| `missing-plugin/config` | target feature needs a plugin/config that was not added | dayjs `fromNow` (relativeTime), `utc`, `duration`, strict `customParseFormat`, `'ll'` (localizedFormat), `'x'`/`'Do'` (advancedFormat), `isBetween`, `objectSupport` |
| `other` | describe | e.g. MMKV `getString()` returns `undefined` where AsyncStorage returned `null`, breaking `!== null` checks |

**Verified findings.** Some silent failures can only be found by running code or reading the repository's later
history (e.g. axios 0.19.2 sending an array cookie header as `[object Object]`). These are listed with their
evidence in `results/analyst_findings.json`; score.py adds each as a silent-failure row marked `[verified]`,
still for the reviewer to confirm. The same file can hold **per-card notes** (`change_notes`) for developer changes
that the line diff split or mixed (e.g. a deleted block paired with unrelated added code in a rewritten function);
the card shows the note and a per-model suggested label.

The same check is applied to the **developer** versions and reported separately ("developer silent
failures"), since the MMKV ground truth already contains version drift.

### Reviewer checklist (hypotheses to check per pair, not results)
- **AsyncStorage → MMKV:** v3 vs v4 creation/removal API vs pinned version; `null` vs `undefined`
  returns; sync vs async signature of exported functions and its callers; JSON (de)serialisation kept;
  `clear()` → `clearAll()`; `multiGet`/`multiRemove` equivalents.
- **moment → dayjs:** every non-core feature has its plugin imported *and* `dayjs.extend`-ed;
  format tokens (`ll`, `x`, `Do`, `[escapes]`); mutation-without-reassignment; `moment.fn` →
  `dayjs.prototype`/plugin; strict parsing (third arg `true`) needs customParseFormat; month names in
  setters; dependency-injected instances (`this.moment`).
- **request → axios:** non-2xx handling; `json: true`/`body` → `data`; `qs` → `params`;
  `auth.user/pass` → `auth.username/password`; `strictSSL` → `httpsAgent`; proxy string → object;
  `response.statusCode` → `response.status`; callback → promise and where errors surface.

## 4. How to do the manual review

**Fastest: the review page** (`tools/review/index.html`, published privately on claude.ai). It shows every
item as a card (developer change beside the LLM code, suggestion highlighted), saves each label as you
click, and has keyboard shortcuts (`1`–`7` label, `a` accept suggestion, `j`/`k` move, `n` next
unreviewed, `[`/`]` switch output). When you are done, the labels are pulled from the page's database
and written into the CSV with `python3 scripts/import_labels.py <export>`, then `npm run summarize`.
Rebuild the page data after re-scoring with `python3 scripts/build_review_page.py`.

**By hand in the CSV** (alternative):

Files (regenerated by `npm run score`; existing `final_*` labels are kept across re-scoring):

| File | What it is |
|---|---|
| `results/manual_review.csv` | one row per item; fill the `final_*` columns |
| `results/review/<id>__<model>__G<k>.md` | readable 3-way view (before / developer / LLM) for one distinct output; `G1`, `G2`… group identical runs |
| `results/dev_changes.csv` | developer changes with suggested taxonomy tags; fill `final_element`, `final_cardinality`, `final_properties`, `fits_taxonomy` |

Row types in `manual_review.csv` (`item_type`):

- `dev-change`: does this LLM output contain an equivalent of developer change `change_id`?
  `label_status=auto` rows were matched verbatim (`exact`), so spot-check a few. For `suggestion` rows set
  `final_label` to one of `exact`, `alternative`, `refactored`, `wrong-api`, `not-attempted`,
  `removed-incorrectly` (or `excluded` for non-migration developer edits).
- `extra-change`: an LLM edit the developer didn't make. `final_label` = `refactoring-only` or
  `non-refactoring`.
- `silent-failure`: a heuristic candidate. Set `final_silent_failure` = `yes`/`no`, and
  `final_silent_type` if the type should differ. Add rows yourself for silent failures the heuristics missed
  (copy an existing row, change `item_id`, `suggested_label` = type).
- `silent-failure (developer)`: same, for the developer's own version.
- `migration`: `final_label` = `correct` / `correct-with-extra-changes` / `partially-correct` /
  `incorrect` / `syntax-error` / `response-failure`, decided after the rows above.

Then run `npm run summarize`. Final labels override suggestions, and the PRELIMINARY banner disappears
once every suggestion row has a final label.
