# Can LLMs migrate JavaScript/TypeScript & React Native libraries? (pilot)

A small pilot study (n ≈ 6–12) that replicates, at small scale, the protocol of
*An Empirical Study of Python Library Migration Using Large Language Models*
(Nadi et al., ASE 2025, [arXiv 2504.13272](https://arxiv.org/abs/2504.13272)) on JS/TS and
React Native library migrations.

**Research question.** How well do LLMs migrate JS/TS/React Native code between libraries,
compared with the real developer migration?

## Library pairs

| # | Source → target | Why it is interesting |
|---|---|---|
| 1 | `@react-native-async-storage/async-storage` → `react-native-mmkv` | async → synchronous API |
| 2 | `moment` → `dayjs` | immutability, plugins, format tokens |
| 3 | `request` → `axios` (optional) | callbacks → promises |

## Data source

Real migration commits from public GitHub projects, found via the GitHub search API
(and the SALMC dataset where it helps). Every commit we looked at is in
[candidates.csv](candidates.csv) with a keep/reject reason; kept migrations are in
[migrations.csv](migrations.csv). Each migration folder in `data/<pair>-<nn>/` holds
the file before the commit (`before.*`, the LLM input), the developer's version
(`after.*`, ground truth), and `meta.json`.

## Prompt

Identical for all runs: [prompts/migration_prompt.txt](prompts/migration_prompt.txt)
(zero-shot, temperature 0, one call per file).

## Status

- [x] Phase 1: scaffold
- [x] Phase 2: collection — 10 migrations kept + 2 reserve (awaiting approval)
- [ ] Phase 3: LLM runs
- [ ] Phase 4: scoring
- [ ] Phase 5: results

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

Collection scripts: `scripts/gh_search.py` → `scripts/screen.py` → `scripts/show_candidate.py` (manual) →
`scripts/selection.json` → `scripts/extract.py` → `scripts/build_candidates.py`.

## How to re-run

_To be filled in Phase 3._
