# Results: silent failures in LLM library migrations (JS/TS, React Native)

Models: `gpt-6.2-astra` (frontier, effort medium, temperature not supported), `gpt-6-luna` (small, effort none, temperature 0)
  
Run dates: 2026-11-22 to 2026-11-22. Migrations: 10 (10 main). Counting unit: one LLM run = one migration attempt.

## (a) Code changes correct

Confirmed = automatic `exact` match or a human `final_label`. Rows that still carry only a suggestion are counted as *pending*, never as correct.

For MMKV -01/-03/-04 the reference is version-corrected (the developer's v3 calls replaced by the v4 API installed at the commit; see SCORING.md). The last column leaves those changes out, which keeps the number comparable to a developer-only protocol.

| model | correct (confirmed) | incorrect (confirmed) | pending review | migrations fully correct (confirmed)* | correct, excluding version-corrected changes |
|---|---|---|---|---|---|
| `gpt-6.2-astra` | 91% (219/240) | 9% (21/240) | 0% (0/240) | 90% (27/30) | 90% (198/219) |
| `gpt-6-luna` | 80% (64/80) | 20% (16/80) | 0% (0/80) | 40% (4/10) | 85% (62/73) |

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
| `gpt-6-luna` | 50% (5/10) | 6 | version-drift: 3, missing-plugin/config: 1, other: 1, error-handling: 1 |

**By pair** (migration × type, counted once per model):

| pair | `gpt-6.2-astra` | `gpt-6-luna` | developer |
|---|---|---|---|
| asyncstorage-mmkv | 0 | version-drift ×3 | version-drift ×3 |
| moment-dayjs | 0 | missing-plugin/config ×1 | 0 |
| request-axios | other ×1 | error-handling ×1, other ×1 | error-handling ×1, other ×1 |

**Per migration** (✓ = silent-failure candidate in that output; runs in brackets):

| migration | `gpt-6.2-astra` | `gpt-6-luna` | developer |
|---|---|---|---|
| asyncstorage-mmkv-01 | – | version-drift [r1] | version-drift |
| asyncstorage-mmkv-02 | – | version-drift [r1] | – |
| asyncstorage-mmkv-03 | – | – | version-drift |
| asyncstorage-mmkv-04 | – | version-drift [r1] | version-drift |
| moment-dayjs-01 | – | – | – |
| moment-dayjs-02 | – | missing-plugin/config [r1] | – |
| moment-dayjs-03 | – | – | – |
| moment-dayjs-04 | – | – | – |
| request-axios-01 | other [r1]<br>other [r2]<br>other [r3] | error-handling [r1]<br>other [r1] | error-handling, other |
| request-axios-02 | – | – | – |

## (c) Silent-failure examples

_Auto-selected (one per type where possible); replace with the clearest cases after manual review._

### asyncstorage-mmkv-02 · `gpt-6-luna` · version-drift (runs r1)

`.delete()` (v3 name) but react-native-mmkv ^4.3.1 pinned; v4 instance has remove(), no delete()

`apps/mobile-app/lib/supabase.ts`: developer vs LLM
```diff
--- developer
+++ gpt-6-luna
@@ -2,5 +2,17 @@
 import { createClient } from '@supabase/supabase-js';
+import { createMMKV } from 'react-native-mmkv';
 import Constants from 'expo-constants';
-import { createMMKV } from 'react-native-mmkv';
 import { getDeviceFingerprintHash } from '@/lib/security/deviceFingerprint';
+
+const storage = createMMKV();
+
+const supabaseStorage = {
+  getItem: async (key: string) => storage.getString(key) ?? null,
+  setItem: async (key: string, value: string) => {
+    storage.set(key, value);
+  },
+  removeItem: async (key: string) => {
+    storage.delete(key);
+  },
+};
 
@@ -20,20 +32,2 @@
 const finalSupabaseAnonKey = supabaseAnonKey || 'placeholder-anon-key';
-const supabaseStorage = createMMKV({ id: 'supabase-auth' });
-
-const supabaseMmkvStorage = {
-  getItem: async (key: string) => {
-    const value = supabaseStorage.getString(key);
-    return value ?? null;
-  },
-  setItem: async (key: string, value: string) => {
-    if (value == null) {
-      supabaseStorage.remove(key);
-      return;
-    }
-    supabaseStorage.set(key, value);
-  },
-  removeItem: async (key: string) => {
-    supabaseStorage.remove(key);
-  },
…
```

### moment-dayjs-02 · `gpt-6-luna` · missing-plugin/config (runs r1)

duration() needs dayjs plugin `duration` (not imported+extended in migrated files)

`server/services/caldav/index.js`: developer vs LLM
```diff
--- developer
+++ gpt-6-luna
@@ -9,12 +9,3 @@
   const dayjs = require('dayjs');
-  const objectSupport = require('dayjs/plugin/objectSupport');
-  const duration = require('dayjs/plugin/duration');
-  const advancedFormat = require('dayjs/plugin/advancedFormat');
-  const isBetween = require('dayjs/plugin/isBetween');
   const xmlDom = require('xmldom');
-
-  dayjs.extend(objectSupport);
-  dayjs.extend(duration);
-  dayjs.extend(advancedFormat);
-  dayjs.extend(isBetween);
 
```

`server/services/caldav/lib/calendar/calendar.formaters.js`: developer vs LLM
```diff
--- developer
+++ gpt-6-luna
@@ -37,3 +37,3 @@
   if (event.recurrences !== undefined) {
-    Object.keys(event.recurrences).forEach((r) => {
+    event.recurrences.forEach((r) => {
       // Only add dates that weren't already in the range we added from the rrule so that
@@ -76,3 +76,3 @@
     const recurrenceTitle = curEvent.summary;
-    endDate = this.dayjs(parseInt(startDate.format('x'), 10) + curDuration, 'x');
+    endDate = this.dayjs(parseInt(startDate.format('x'), 10) + curDuration);
 
@@ -99,4 +99,4 @@
       if (newEvent.full_day) {
-        startDate = startDate.set({ hour: 0, minute: 0, second: 0, millisecond: 0 });
-        endDate = endDate.set({ hour: 0, minute: 0, second: 0, millisecond: 0 });
+        startDate = startDate.startOf('day');
+        endDate = endDate.startOf('day');
       }
```

### request-axios-01 · `gpt-6.2-astra` · other (runs r1)

[verified] Session cookie lost: determineCSRFToken keeps this._sSAPCookie = headers['set-cookie'] (an array). request accepted an array header; axios 0.19.2 mergeConfig turns it into an object, sent as 'cookie: [object Object]' (harness). A real SAP backend then rejects CSRF-protected PUT/POST. The developer's join loop was required by axios, not a refactoring.

`packages/ui5-nwabap-deployer-core/lib/AdtClient.js`: developer vs LLM
```diff
--- developer
+++ gpt-6.2-astra
@@ -3,6 +3,7 @@
 const axios = require("axios");
-const rax = require("retry-axios");
 const https = require("https");
 const util = require("./FileStoreUtil");
+const backoff = require("backoff");
 const ADT_BASE_URL = "/sap/bc/adt/";
+
 
@@ -11,11 +12,11 @@
  * @param {object} oConnection
- * @param {string} oConnection.server NW server
- * @param {string} oConnection.client NW Client
- * @param {boolean} oConnection.useStrictSSL use strict SSL connection
- * @param {string} oConnection.proxy proxy
+ * @param {string} oConnection.server
+ * @param {string} oConnection.client
+ * @param {boolean} oConnection.useStrictSSL
+ * @param {string} oConnection.proxy
  * @param {object} oAuth
- * @param {string} oAuth.user user
- * @param {string} oAuth.pwd password
- * @param {string} sLanguage language
- * @param {Logger} oLogger logger
+ * @param {string} oAuth.user
+ * @param {string} oAuth.pwd
+ * @param {string} [sLanguage]
+ * @param {Logger} [oLogger]
  * @constructor
@@ -77,7 +78,3 @@
             this._sCSRFToken = oResponse.headers["x-csrf-token"];
-            this._sSAPCookie = "";
-            for (let i = 0; i < oResponse.headers["set-cookie"].length; i++) {
-                this._sSAPCookie += oResponse.headers["set-cookie"][i] + ";";
-            }
-
+            this._sSAPCookie = oResponse.headers["set-cookie"];
             fnCallback(null);
…
```

## Migration-level status

| model | correct | correct-with-extra-changes | partially-correct | incorrect | syntax-error | response-failure | pending |
|---|---|---|---|---|---|---|---|
| `gpt-6.2-astra` | 18 | 9 | 3 | 0 | 0 | 0 | 0 |
| `gpt-6-luna` | 4 | 0 | 6 | 0 | 0 | 0 | 0 |

## Code changes correct by pair (confirmed only)

| pair | `gpt-6.2-astra` | `gpt-6-luna` |
|---|---|---|
| asyncstorage-mmkv | 89% (51/57), 0 pending | 53% (10/19), 0 pending |
| moment-dayjs | 91% (123/135), 0 pending | 100% (45/45), 0 pending |
| request-axios | 94% (45/48), 0 pending | 56% (9/16), 0 pending |

## Code changes correct by PyMigTax-style category (suggested tags; confirmed-correct only)


**program element**

| program element | n changes | `gpt-6.2-astra` | `gpt-6-luna` |
|---|---|---|---|
| function call | 61 | 93% (156/168) | 84% (47/56) |
| attribute/other | 12 | 50% (9/18) | 17% (1/6) |
| import | 11 | 100% (30/30) | 100% (10/10) |
| config/plugin registration | 4 | 100% (12/12) | 100% (4/4) |
| JSX expression | 2 | 100% (6/6) | 50% (1/2) |
| constructor call | 2 | 100% (6/6) | 50% (1/2) |

**cardinality**

| cardinality | n changes | `gpt-6.2-astra` | `gpt-6-luna` |
|---|---|---|---|
| 1:1 | 44 | 91% (117/129) | 98% (42/43) |
| n:m | 24 | 100% (54/54) | 56% (10/18) |
| 1:n | 11 | 90% (27/30) | 60% (6/10) |
| 1:0 | 10 | 67% (12/18) | 50% (3/6) |
| 0:1 | 3 | 100% (9/9) | 100% (3/3) |

## Run-to-run consistency

- `gpt-6.2-astra`: distinct outputs per migration: asyncstorage-mmkv-01 1/3, asyncstorage-mmkv-02 3/3, asyncstorage-mmkv-03 2/3, asyncstorage-mmkv-04 3/3, moment-dayjs-01 1/3, moment-dayjs-02 1/3, moment-dayjs-03 1/3, moment-dayjs-04 1/3, request-axios-01 3/3, request-axios-02 1/3
- `gpt-6-luna`: distinct outputs per migration: asyncstorage-mmkv-01 1/1, asyncstorage-mmkv-02 1/1, asyncstorage-mmkv-03 1/1, asyncstorage-mmkv-04 1/1, moment-dayjs-01 1/1, moment-dayjs-02 1/1, moment-dayjs-03 1/1, moment-dayjs-04 1/1, request-axios-01 1/1, request-axios-02 1/1

## Before vs after training cutoff

| model | cutoff | confirmed-correct code changes, commits before cutoff | after cutoff |
|---|---|---|---|
| `gpt-6.2-astra` | 2026-05-18 | 90% (141/156) | 93% (78/84) |
| `gpt-6-luna` | 2026-05-18 | 79% (41/52) | 82% (23/28) |

## API usage and cost

| model (returned ID) | calls | input tokens | output tokens | reasoning tokens | cost (USD) |
|---|---|---|---|---|---|
| `gpt-6.2-astra` (gpt-6.2-astra) | 45 | 30846 | 31407 | 614 | 1.5031 |
| `gpt-6-luna` (gpt-6-luna) | 15 | 10282 | 10121 | 0 | 0.0061 |

Total: $1.5091. Per-call records: `results/runs.jsonl`.

## Threats to validity

- **Small n:** 10 migrations (4 RN/MMKV, 4 moment→dayjs, 2 request→axios); 15 files. Pilot only.
- **Memorization:** commits dated before a model's training cutoff (7 of 10) may be in its training data; see the before/after-cutoff table. Post-cutoff: asyncstorage-mmkv-04, moment-dayjs-03, request-axios-02.
- **Single annotator;** labels other than `exact` start as heuristic suggestions.
- **Silent failures are parse-silent only:** no type check or tests in project context (only Gladys has relevant tests). Heuristics can miss failures and raise false candidates.
- **Ground truth:** 3 of 4 MMKV developer migrations use the v3 API against a pinned v4 (developer silent failures); code-change labels are still relative to the developer version.
- **Sampling:** temperature 0 only for the small model; the frontier model has no temperature control (3 runs each, consistency reported).
- **Library version drift** between commit time and model knowledge; **unmarked AI-assisted commits** may remain in the dataset.
