#!/usr/bin/env bash
# Test-based check for moment-dayjs-02 (Gladys), the only migration whose migrated code has project tests.
#
# Runs the Gladys CalDAV formatter tests from the migration commit against the developer's version and each
# LLM output, in three ways:
#   suite      the project's test file as-is (it registers duration/advancedFormat/isBetween globally itself and
#              injects a UTC dayjs through this.dayjs), TZ=UTC and TZ=America/New_York
#   production the same fixtures and assertions, but the test's own plugin registrations are removed and plain
#              dayjs is registered exactly as the version's caldav/index.js does (what the app does at runtime)
#   compare    production wiring, recording each formatter's actual output, developer vs LLM, in 3 timezones
# Setup notes, applied to every version alike:
#   * the developer's unrelated fix (event.recurrences.forEach -> Object.keys(event.recurrences).forEach, which the
#     tests were updated for) is applied to LLM outputs, so failures reflect the migration only;
#   * the test's UTC helper calls dayjs.utc(), and nothing in Gladys registers the utc plugin at this commit, so a
#     shim registers it (only the test helper uses it, not the code under test).
# Pinned versions: dayjs 1.10.4 (lockfile), chai 4.2.0, sinon 7.2.4, mocha 8.3.2.
# Usage: bash scripts/run_gladys_tests.sh     (writes results/gladys_tests.txt)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
D="$ROOT/data/moment-dayjs-02"
G="$ROOT/.cache/repos/GladysAssistant__Gladys"
C=8de2652c04b5c8d9c8ba34af741623f9ce5d17dd
W="$ROOT/.cache/gladys-run"
OUT="$ROOT/results/gladys_tests.txt"

[ -d "$G" ] || git clone -q --filter=blob:none --no-checkout https://github.com/GladysAssistant/Gladys.git "$G"
mkdir -p "$W" && cd "$W"
[ -d node_modules/dayjs ] || { npm init -y >/dev/null; npm install --save-exact dayjs@1.10.4 chai@4.2.0 sinon@7.2.4 mocha@8.3.2 >/dev/null 2>&1; }
mkdir -p test/suite/caldav/lib/calendar test/prod/caldav/lib/calendar services/caldav/lib/calendar
git -C "$G" show "${C}:server/test/services/caldav/lib/calendar/formaters.test.js" > template.test.js
printf "const dayjs = require('dayjs'); dayjs.extend(require('dayjs/plugin/utc'));\n" > shim.js
python3 - "$W" <<'EOF'
import re, sys
W = sys.argv[1]; t = open(W + "/template.test.js").read()
open(W + "/test/suite/caldav/lib/calendar/formaters.test.js", "w").write(t)
p = re.sub(r"^dayjs\.extend\(.*\);\n", "", t, flags=re.M).replace("dayjs: dayjsUTCOverride,", "dayjs: require('../../../../../wiring.js'),")
open(W + "/test/prod/caldav/lib/calendar/formaters.test.js", "w").write(p)
r = p.replace("const { expect } = require('chai');",
              "const records = [];\nconst expect = (v) => { records.push(v); const n = { eql() {}, equal() {} }; return { to: { ...n, deep: n, be: n } }; };\n"
              "after(() => require('fs').writeFileSync(process.env.REC, JSON.stringify(records)));")
open(W + "/test/prod/caldav/lib/calendar/record.test.js", "w").write(r)
EOF

use() {  # use <formaters file> <caldav-index file> <apply-unrelated-fix 0|1>
  if [ "$3" = 1 ]; then sed 's/event\.recurrences\.forEach(/Object.keys(event.recurrences).forEach(/' "$1"; else cat "$1"; fi \
    > services/caldav/lib/calendar/calendar.formaters.js
  { echo "const dayjs = require('dayjs');"; grep -E "require\('dayjs/plugin/[A-Za-z]+'\)|^\s*dayjs\.extend\(" "$2" | sed 's/^ *//' || true; echo "module.exports = dayjs;"; } > wiring.js
}
summary() { grep -E '^\s+[0-9]+ (passing|failing)' | tr -s ' ' | tr '\n' ' '; }

{
  echo "Gladys CalDAV formatter tests (commit $C), run $(date -u +%Y-%m-%dT%H:%MZ)"
  for name in developer gpt-6.2-astra.r1 gpt-6.2-astra.r2 gpt-6.2-astra.r3 gpt-6-luna.r1; do
    if [ $name = developer ]; then F=$D/after_calendar.formaters.js; I=$D/after_caldav-index.js; fix=0
    else m=${name%.r*}; r=${name##*.}; F=$D/llm/${m}_calendar.formaters.$r.js; I=$D/llm/${m}_caldav-index.$r.js; fix=1; fi
    use "$F" "$I" $fix
    for tz in UTC America/New_York; do
      echo "$name | suite | TZ=$tz | $(TZ=$tz npx mocha --require ./shim.js test/suite 2>&1 --recursive | summary)"
    done
    res=$(TZ=UTC npx mocha test/prod/caldav/lib/calendar/formaters.test.js 2>&1 || true)
    echo "$name | production (index.js registers $(grep -c extend wiring.js) plugins) | TZ=UTC | $(echo "$res" | summary)"
    echo "$res" | grep -E "TypeError|RangeError|AssertionError" | sed 's/^ */    /' | sort | uniq -c || true
  done
  for name in gpt-6.2-astra.r1 gpt-6-luna.r1; do
    m=${name%.r*}; r=${name##*.}
    for tz in UTC America/New_York Asia/Tokyo; do
      use "$D/after_calendar.formaters.js" "$D/after_caldav-index.js" 0; REC=$W/dev.json TZ=$tz npx mocha test/prod/caldav/lib/calendar/record.test.js >/dev/null 2>&1 || true
      use "$D/llm/${m}_calendar.formaters.$r.js" "$D/llm/${m}_caldav-index.$r.js" 1; rm -f llm.json; REC=$W/llm.json TZ=$tz npx mocha test/prod/caldav/lib/calendar/record.test.js >/dev/null 2>&1 || true
      if [ -s llm.json ] && cmp -s dev.json llm.json; then v="identical to developer"; else v="differs from developer (or throws)"; fi
      echo "$name | compare (production wiring) | TZ=$tz | $v"
    done
  done
} | tee "$OUT"
