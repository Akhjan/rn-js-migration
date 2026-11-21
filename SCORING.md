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

Extra LLM changes not in the developer version: `refactoring-only` (not penalised) or
`non-refactoring` (penalised).

Developer changes that are **not part of the migration** (listed in `meta.json → ground_truth_notes`,
e.g. Gladys `Object.keys(event.recurrences)`) are excluded from the denominator.

**Developer ground truth with version drift.** In asyncstorage-mmkv-01/-03/-04 (and reserve -05) the
developer wrote react-native-mmkv v3 calls against a pinned v4. Code-change labels are still judged
against the developer version (as in the paper), so an LLM that reproduces `new MMKV()` scores
`exact`. Correctness against the pinned version is captured separately by the silent-failure flag
(§3), and an LLM that writes the correct v4 call (`createMMKV()`/`.remove()`) is labelled
`alternative` with note `version-correct-where-developer-was-not`.

PyMigTax-style tags per developer change: program element (function call, attribute, import, type,
JSX, hook, config/plugin registration), cardinality (1:1, 1:n, n:1, n:m, 1:0, 0:1), properties
(element name change, argument added/removed/transformed, async transformation, output
transformation). Changes that fit no category are recorded as findings.

## 2. Migration level

`correct` / `correct-with-extra-changes` / `partially-correct` / `incorrect` / `syntax-error` /
`response-failure` (no code block, refusal, or truncated output).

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
