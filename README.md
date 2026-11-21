# Where do 2026 LLMs still get JS/TS & React Native library migrations silently wrong? (pilot)

A small pilot study (n ≈ 10 migrations) building on
*An Empirical Study of Python Library Migration Using Large Language Models*
(Nadi et al., ASE 2025, [arXiv 2504.13272](https://arxiv.org/abs/2504.13272)).

**Research question.** With 2026 models, where do LLM library migrations in JS/TS and React Native
still go wrong in ways that compile and look right?

**Why this framing.** The original study used 2024 models (GPT-4o, Llama 3.1) on Python only and
reported success rates (e.g. ~94% of code changes correct, ~57% of migrations fully correct for
GPT-4o). Since then the work has moved towards tools built around LLMs (MigrateLib, MigMate, Byam) and
towards detecting when LLM-generated code is wrong. So this pilot reports the success rate but focuses
on **silent failures**: outputs that parse (and type-check, where checked) yet are semantically wrong
for the project, typed as version drift, async semantics, mutability, error handling, missing
plugin/config, or other. See [SCORING.md](SCORING.md).

## Library pairs

| # | Source → target | Expected silent-failure risks |
|---|---|---|
| 1 | `@react-native-async-storage/async-storage` → `react-native-mmkv` | async → sync API; v3 vs v4 API drift; `null` vs `undefined` |
| 2 | `moment` → `dayjs` | immutability, plugins, format tokens |
| 3 | `request` → `axios` (2 migrations only) | callbacks → promises; non-2xx error behaviour |

## Models

One current frontier model and one small/cheap model (mirroring the paper's GPT-4o vs GPT-4o-mini),
called through the provider APIs with the fixed prompt, zero-shot, one call per file. Claude Code is
**not** used to perform migrations. Exact model IDs, run date, and token usage/cost per call are
recorded in `results/runs.jsonl`. Model choice and the temperature caveat are in [LOG.md](LOG.md).

## Data source

Real migration commits from public GitHub projects, found via the GitHub commit-search API and the
SALMC dataset. Every commit looked at is in [candidates.csv](candidates.csv) with a keep/reject
reason; kept migrations are in [migrations.csv](migrations.csv). Each `data/<pair>-<nn>/` holds the file
before the commit (`before.*`, the LLM input), the developer's version (`after.*`), and `meta.json`
(commit, versions from package.json, ground-truth notes).

## Prompt

Identical for all runs: [prompts/migration_prompt.txt](prompts/migration_prompt.txt).

## Status

- [x] Phase 1: scaffold
- [x] Phase 2: collection: 10 migrations kept + 2 reserve
- [ ] Phase 3: LLM runs (awaiting model choice, API keys, cost approval)
- [ ] Phase 4: scoring (code-change, migration, silent-failure)
- [ ] Phase 5: results (`results/summary.md` leads with % code changes correct, silent failures by
      model/pair/type, and 2–3 silent-failure examples)

See [LOG.md](LOG.md) for decisions and problems.

## Collected migrations

| id | repo | commit date | files | lines changed | versions (src → tgt) |
|---|---|---|---|---|---|
| asyncstorage-mmkv-01 | eyobassey/RapidCapsuleMobile- | 2026-03-04 | 1 | 26 | async-storage ^2.2.0 → mmkv ^4.1.2 |
| asyncstorage-mmkv-02 | zephyr128/sweat-drop | 2026-04-27 | 1 | 22 | ^2.2.0 → ^4.3.1 |
| asyncstorage-mmkv-03 | sejarparvez/italian-bridge | 2026-04-25 | 1 | 17 | ^3.0.2 → ^4.3.1 |
| asyncstorage-mmkv-04 | IntegerAlex/muzix | 2026-07-31 | 1 | 48 | ^3.1.1 → ^4.3.2 |
| moment-dayjs-01 | ucfopen/Obojobo | 2020-03-12 | 1 | 9 | moment 2.24.0 → dayjs 1.8.22 |
| moment-dayjs-02 | GladysAssistant/Gladys | 2021-05-03 | 3 | 47 | ^2.24.0 → ^1.10.4 |
| moment-dayjs-03 | fsp-world/FSP-exam-vue | 2026-07-24 | 1 | 33 | ^2.30.1 → ^1.11.21 |
| moment-dayjs-04 | e-gautier/githunt | 2026-04-06 | 3 | 31 | ^2.29.4 → ^1.11.20 |
| request-axios-01 | pfefferf/ui5-nwabap-deployer | 2020-03-17 | 1 | 149 | request ^2.88.0 → axios ^0.19.2 |
| request-axios-02 | Xzandro/sw-exporter | 2026-10-04 | 2 | 95 | ^2.88.2 → ^1.20.0 |

Reserves (in `data/`, marked `"reserve": true`): asyncstorage-mmkv-05 (damla-bortucen/trivia-app),
moment-dayjs-05 (appium/appium-xcuitest-driver, source lib is moment-timezone).

Note: in asyncstorage-mmkv-01/-03/-04 the *developer's* migration already uses the v3 MMKV API
against a pinned v4. These are kept and reported as developer silent failures (see SCORING.md).

Collection scripts: `scripts/gh_search.py` → `scripts/screen.py` → `scripts/show_candidate.py` (manual) →
`scripts/selection.json` → `scripts/extract.py` → `scripts/build_candidates.py`.

## How to re-run

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cp .env.example .env            # add ANTHROPIC_API_KEY and/or OPENAI_API_KEY
.venv/bin/python scripts/run_all.py --dry-run   # planned calls + cost estimate, no API calls
.venv/bin/python scripts/run_all.py --smoke     # one call per model, checks parameters
.venv/bin/python scripts/run_all.py             # full run (resumable; skips existing outputs)
```

## Threats to validity (running list)

- Small n (10 migrations, 2 for request→axios), single annotator.
- **Memorization:** commits dated before a model's training cutoff may be in its training data. Per
  model, results will be split into pre- and post-cutoff commits.
- Temperature 0 is not available on every current model (see LOG.md); runs are repeated where it isn't.
- AI-authored commits were excluded only when explicitly marked; unmarked AI assistance is possible.
- Library version drift between commit time and model knowledge.
