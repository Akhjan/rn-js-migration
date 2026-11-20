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
- [ ] Phase 2: collection (awaiting approval of kept migrations)
- [ ] Phase 3: LLM runs
- [ ] Phase 4: scoring
- [ ] Phase 5: results

See [LOG.md](LOG.md) for decisions and problems.

## How to re-run

_To be filled in Phase 3._
