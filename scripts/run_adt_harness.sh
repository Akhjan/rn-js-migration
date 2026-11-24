#!/usr/bin/env bash
# Runs scripts/adt_harness.cjs against the original (request), developer and LLM versions of request-axios-01.
# Library versions pinned to what ^ranges resolved to at the commit date (2020-03-17; no lockfile in the repo):
# axios 0.19.2, retry-axios 2.1.2, backoff 2.5.0, request 2.88.2.
# Usage: bash scripts/run_adt_harness.sh      (writes results/adt_harness.txt)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
D="$ROOT/data/request-axios-01"
R="$ROOT/.cache/repos/pfefferf__ui5-nwabap-deployer"
C=ca74ede46987a82869e5e479a882248575cf55fe
W="$ROOT/.cache/adt-run"
mkdir -p "$W/lib" && cd "$W"
[ -d node_modules/axios ] || { npm init -y >/dev/null; npm install --save-exact axios@0.19.2 retry-axios@2.1.2 backoff@2.5.0 request@2.88.2 >/dev/null 2>&1; }
git -C "$R" show "${C}:packages/ui5-nwabap-deployer-core/lib/FileStoreUtil.js" > lib/FileStoreUtil.js
{
  echo "request-axios-01 behaviour harness, run $(date -u +%Y-%m-%dT%H:%MZ)"
  for v in "original:$D/before.js" "developer:$D/after.js" "gpt-6.2-astra.r1:$D/llm/gpt-6.2-astra.r1.js" \
           "gpt-6.2-astra.r2:$D/llm/gpt-6.2-astra.r2.js" "gpt-6.2-astra.r3:$D/llm/gpt-6.2-astra.r3.js" "gpt-6-luna.r1:$D/llm/gpt-6-luna.r1.js"; do
    cp "${v#*:}" lib/AdtClient.js
    echo "${v%%:*} $(node "$ROOT/scripts/adt_harness.cjs" lib/AdtClient.js 2>&1 | tail -1)"
  done
} | tee "$ROOT/results/adt_harness.txt"
