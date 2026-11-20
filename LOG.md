# Log

## 2026-11-20 — Phase 1

- Created scaffold (data/, scripts/, results/, prompts/), .gitignore (.env, node_modules).
- Prompt saved verbatim to `prompts/migration_prompt.txt`.
- **Tooling problem:** `gh` CLI is not installed and there is no GitHub token in the
  environment. Collection uses the unauthenticated GitHub REST API via `curl`
  (search API ≈ 10 req/min, core API 60 req/hr) and blobless `git clone` for extraction.
  This limits how many search queries we can run, not data quality.
