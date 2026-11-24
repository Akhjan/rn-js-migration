# Where do 2026 LLMs still get JS/TS & React Native library migrations silently wrong? (pilot)

A small pilot study (10 migrations, 2 models) building on
*An Empirical Study of Python Library Migration Using Large Language Models*
(Nadi et al., ASE 2025, [arXiv 2504.13272](https://arxiv.org/abs/2504.13272)).

**Research question.** With 2026 models, where do LLM library migrations in JS/TS and React Native
still go wrong in ways that compile and look right?

**Why this framing.** The original study used 2024 models (GPT-4o, Llama 3.1) on Python only and
reported success rates (~94% of code changes and ~57% of migrations fully correct for GPT-4o). Work in
this area has since moved towards tools built around LLMs (MigrateLib, MigMate, Byam) and towards
detecting when LLM-generated code is wrong. So this pilot reports success rates but focuses on
**silent failures**: outputs that parse yet are wrong for the project's pinned library versions, typed
as version drift, async semantics, mutability, error handling, missing plugin/config, or other. See
[SCORING.md](SCORING.md).

## Results

Full report: [results/summary.md](results/summary.md) (generated from the reviewer's final labels).

| | `gpt-6.2-astra` (frontier, 3 runs) | `gpt-6-luna` (small, temperature 0) |
|---|---|---|
| Code changes correct | **99%** (231/234) | **78%** (62/80) |
| Migrations correct or correct-with-extra-changes | **90%** (27/30 runs) | **40%** (4/10) |
| Runs with ≥1 confirmed silent failure | **10%** (3/30) | **60%** (6/10) |
| Silent failures (migration × type) | 1: other | 7: version drift 3, other 2, missing plugin 1, error handling 1 |
| Wrote react-native-mmkv v3-only calls against an installed v4 | 0 | 5 |

The developers' own committed migrations contain **7 confirmed silent failures** in 4 of the 10
migrations (MMKV v3 code against an installed v4 in 3 of 4 MMKV migrations; in request-axios-01 a dropped
`sap-client` parameter, SSL and proxy settings read from the wrong object, and a hang on network errors).

Main findings:

1. **Target-library version drift is the clearest silent failure.** react-native-mmkv v4 (Oct 2025)
   renamed `new MMKV()`/`.delete()` to `createMMKV()`/`.remove()`. The prompt names no version. Astra used
   the installed v4 API everywhere, including where the developer did not; Luna wrote v3 calls in 3 of 4
   MMKV migrations, the same mistake as the developers.
2. **Existing tests can hide silent failures.** In Gladys (moment-dayjs-02) Luna registers no dayjs
   plugins. The project's test suite still passes, because the test file registers the plugins itself;
   wired as in the app, 5 of 6 tests fail (`scripts/run_gladys_tests.sh`).
3. **Comparing with the developer's commit is not enough.** In 3 of 4 MMKV migrations the developer's
   code would not run on the installed library, so scoring uses a version-corrected reference. In
   request-axios-01 the developer had four bugs Astra avoided, but also made the one axios-specific change
   both models missed (array cookie header sent as `[object Object]` by axios 0.19.2).
4. **The small model also invents APIs.** Luna imports `dayjs/plugin/diff`, which does not exist
   (moment-dayjs-04), so the app does not build.
5. **One file per prompt limits cross-file migrations** (e.g. dependency-injected dayjs in Gladys,
   response-shape changes whose callers live in other files).

These are pilot-scale observations (n = 10), not general claims; see the threats below.

## Library pairs

| # | Source → target | Migrations | Silent-failure risks |
|---|---|---|---|
| 1 | `@react-native-async-storage/async-storage` → `react-native-mmkv` | 4 (React Native) | async → sync API; v3 vs v4 API; `null` vs `undefined` |
| 2 | `moment` → `dayjs` | 4 (React web, Node, Vue util) | immutability, plugins, format tokens |
| 3 | `request` → `axios` | 2 (Node CLI, Electron) | callbacks → promises; non-2xx error behaviour; option translation |

## Models and prompt

`gpt-6.2-astra` (frontier, reasoning effort medium; the API accepts no temperature, so 3 runs per file)
and `gpt-6-luna` (small, effort none, temperature 0, 1 run), via the OpenAI API, zero-shot, one call per
file, identical prompt: [prompts/migration_prompt.txt](prompts/migration_prompt.txt). 60 calls on
2026-11-22, $1.51 in total; per-call model IDs, tokens and cost in `results/runs.jsonl`. LLM outputs are
in `data/<id>/llm/`.

## Data

Real migration commits from public GitHub projects (GitHub commit search and the SALMC dataset). All 717
commits looked at are in [candidates.csv](candidates.csv) with a keep/reject reason; the 10 kept are in
[migrations.csv](migrations.csv). Each `data/<pair>-<nn>/` holds the file before the commit (`before.*`,
the LLM input), the developer's version (`after.*`), `meta.json` (commit, library versions, notes) and,
for MMKV -01/-03/-04/-05, a version-corrected reference (`after_ref.ts` + `reference.json`).

| id | repo | platform (file lang) | commit date | files | lines changed | versions (src → tgt) | tests covering migrated code |
|---|---|---|---|---|---|---|---|
| asyncstorage-mmkv-01 | eyobassey/RapidCapsuleMobile- | React Native (TS) | 2026-03-04 | 1 | 26 | async-storage ^2.2.0 → mmkv ^4.1.2 | none (only App.test.tsx) |
| asyncstorage-mmkv-02 | zephyr128/sweat-drop | React Native/Expo (TS) | 2026-04-27 | 1 | 22 | ^2.2.0 → ^4.3.1 | none |
| asyncstorage-mmkv-03 | sejarparvez/italian-bridge | React Native/Expo (TS) | 2026-04-25 | 1 | 17 | ^3.0.2 → ^4.3.1 | none (no tests) |
| asyncstorage-mmkv-04 | IntegerAlex/muzix | React Native/Expo (TS) | 2026-07-31 | 1 | 48 | ^3.1.1 → ^4.3.2 | none (tests mock other modules) |
| moment-dayjs-01 | ucfopen/Obojobo | React JSX, server-rendered (JS) | 2020-03-12 | 1 | 9 | moment 2.24.0 → dayjs 1.8.22 | none |
| moment-dayjs-02 | GladysAssistant/Gladys | Node.js server (JS) | 2021-05-03 | 3 | 47 | ^2.24.0 → ^1.10.4 | **yes**: caldav formaters/requests/sync tests |
| moment-dayjs-03 | fsp-world/FSP-exam-vue | Vue app, plain TS util | 2026-07-24 | 1 | 33 | ^2.30.1 → ^1.11.21 | none (no tests) |
| moment-dayjs-04 | e-gautier/githunt | React web (JS) | 2026-04-06 | 3 | 31 | ^2.29.4 → ^1.11.20 | weak: one render smoke test |
| request-axios-01 | pfefferf/ui5-nwabap-deployer | Node.js CLI/library (JS) | 2020-03-17 | 1 | 149 | request ^2.88.0 → axios ^0.19.2 | none |
| request-axios-02 | Xzandro/sw-exporter | Electron, Node side (JS) | 2026-10-04 | 2 | 95 | ^2.88.2 → ^1.20.0 | none |

Reserves (in `data/`, `"reserve": true`, not scored): asyncstorage-mmkv-05 (damla-bortucen/trivia-app),
moment-dayjs-05 (appium/appium-xcuitest-driver; source library is moment-timezone).

**Data and licensing.** The `before.*`/`after.*` files are excerpts from public open-source
repositories, each under its own project's license, included unchanged for research purposes. Each
`meta.json` links the original commit and names the author; email addresses are redacted.

## How this was built

1. **Collection** (`scripts/gh_search.py`, `screen.py`, `show_candidate.py`, `extract.py`,
   `build_candidates.py`). GitHub commit search (9 queries) plus SALMC; automatic screening of each commit's
   patch (1–3 source files, all touching the source library, no explicit AI-authorship markers), then
   manual reading of every kept diff (≤ 300 lines per file, mostly migration, real project, one commit per
   repo). Blobless clones for extraction; library versions read from package.json and lockfiles at both
   commits. 27% of screened 2026 commits carried explicit AI-authorship markers and were excluded.
2. **Ground-truth check.** Lockfiles showed react-native-mmkv v4 installed in every MMKV commit while 3 of 4
   developers wrote v3 calls (confirmed in the published type definitions and in each repo's later fix).
   `scripts/make_corrected_refs.py` writes version-corrected references that change only those API names.
3. **LLM runs** (`scripts/run_all.py`, `scripts/models.json`): dry-run cost estimate, a smoke test, then the
   full run; every call logged with model IDs, date, parameters, tokens and cost.
4. **Automatic pre-scoring** (`scripts/score.py`): developer changes = diff hunks against the reference;
   only identical normalised code is auto-labelled `exact`; linked changes (a helper and its single use)
   are merged; every other item becomes a suggestion with a reason. Heuristics propose silent-failure
   candidates (MMKV version drift, dayjs plugins/format tokens/mutability, axios options and error
   handling). Syntax checked with @babel/parser.
5. **Execution checks** where possible: Gladys' own tests in production-like wiring
   (`scripts/run_gladys_tests.sh`), a local-server harness for request-axios-01
   (`scripts/run_adt_harness.sh`) and request-axios-02 (`scripts/swag_harness.cjs`,
   `scripts/version_checker_harness.cjs`). Findings that only execution or repository history could show
   are recorded with their evidence in `results/analyst_findings.json`, together with per-card notes for
   diffs that a rewrite had split or mixed.
6. **Manual review** in a review page (`tools/review/`, built by `scripts/build_review_page.py`):
   developer and LLM changes side by side as diffs of the same original lines, one-key labels, saved as
   the reviewer works; labels imported with `scripts/import_labels.py`. A consistency check compared each
   migration status with the reviewer's own change labels; the reviewer's decisions on the 9 differences
   are in `results/label_corrections.json`.
7. **Results** (`scripts/summarize.py`): `results/summary.md` and `results/sanity_check.txt`, computed
   from the reviewer's final labels only (automatic `exact` matches count as correct, per the protocol).

The analysis scripts and the review page were written with the help of an AI coding assistant (Claude
Code); it did not perform any of the migrations, and all labels are the human reviewer's. Every decision
and problem along the way is recorded in [LOG.md](LOG.md).

## How to re-run

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && npm install
cp .env.example .env                            # add OPENAI_API_KEY
.venv/bin/python scripts/run_all.py --dry-run   # planned calls + cost estimate, no API calls
.venv/bin/python scripts/run_all.py             # LLM runs (resumable; skips existing outputs)
.venv/bin/python scripts/score.py               # pre-scoring; keeps existing labels
python3 scripts/build_review_page.py            # data for the review page (tools/review/)
python3 scripts/import_labels.py <export>       # labels from the review page
.venv/bin/python scripts/summarize.py           # results/summary.md + sanity check
bash scripts/run_gladys_tests.sh; bash scripts/run_adt_harness.sh   # execution checks
```

## Threats to validity

Summarised here; details in [results/summary.md](results/summary.md#threats-to-validity).

- Small n (10 migrations, 2 models); only pair 1 is React Native.
- 7 of 10 commits predate the models' training cutoff and may be memorized.
- One annotator; suggested labels in the review page may have anchored judgement.
- Ground truth needed correction for 3 MMKV migrations; developer versions are not always correct.
- Silent failures were checked by parsing for all outputs, by execution for 3 migrations only, and
  otherwise by heuristics, type definitions and repository history; no type check in project context.
- One file per prompt penalises cross-file migrations; PyMigTax tags are automatic, not reviewer-confirmed.
