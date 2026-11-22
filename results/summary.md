# Results: silent failures in LLM library migrations (JS/TS, React Native)

> **PRELIMINARY: 253 of 253 items still carry automatic suggestions, not human labels.** Numbers below will change after manual review of `results/manual_review.csv`. Only `exact` matches (identical normalised code) are automatic; every other label is a suggestion.

Models: `gpt-6.2-astra` (frontier, effort medium, temperature not supported), `gpt-6-luna` (small, effort none, temperature 0)
  
Run dates: 2026-11-22 to 2026-11-22. Migrations: 10 (10 main). Counting unit: one LLM run = one migration attempt.

## (a) Code changes correct

Confirmed = automatic `exact` match or a human `final_label`. Rows that still carry only a suggestion are counted as *pending*, never as correct.

| model | correct (confirmed) | incorrect (confirmed) | pending review | migrations fully correct (confirmed)* |
|---|---|---|---|---|
| `gpt-6.2-astra` | 29% (87/303) | 0% (0/303) | 71% (216/303) | 0% (0/30) |
| `gpt-6-luna` | 34% (34/101) | 0% (0/101) | 66% (67/101) | 0% (0/10) |

\* `correct` or `correct-with-extra-changes`. Paper reference (GPT-4o, Python, 2024 models): ~94% of code changes and ~57% of migrations correct.

## (b) Silent failures

An output is a silent failure if it parses (type check not run in project context, so these are *parse-silent*), yet is wrong for the project's pinned library versions. See SCORING.md.

_16 silent-failure rows are heuristic **candidates** not yet confirmed by the reviewer; they are counted below until marked `no`._

| model | runs with ≥1 silent failure | silent failures (migration × type) | by type |
|---|---|---|---|
| `gpt-6.2-astra` | 0% (0/30) | 0 |  |
| `gpt-6-luna` | 50% (5/10) | 5 | version-drift: 3, missing-plugin/config: 1, error-handling: 1 |

**By pair** (migration × type, counted once per model):

| pair | `gpt-6.2-astra` | `gpt-6-luna` | developer |
|---|---|---|---|
| asyncstorage-mmkv | 0 | version-drift ×3 | version-drift ×3 |
| moment-dayjs | 0 | missing-plugin/config ×1 | 0 |
| request-axios | 0 | error-handling ×1 | error-handling ×1 |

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
| request-axios-01 | – | – | error-handling |
| request-axios-02 | – | error-handling [r1] | – |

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

### request-axios-02 · `gpt-6-luna` · error-handling (runs r1)

original code handled non-2xx responses in the success path; axios rejects them by default (no validateStatus) - check where they now go

`app/plugins/swag-logger.js`: developer vs LLM
```diff
--- developer
+++ gpt-6-luna
@@ -24,14 +24,27 @@
     const { command } = req;
-    const options = {
-      validateStatus: (status) => status === 200,
-      maxRedirects: 0,
-    };
 
-    axios
-      .post(this.log_url, resp, options)
-      .then(() => {
-        proxy.log({ type: 'success', source: 'plugin', name: this.pluginName, message: `${command} logged successfully` });
+    axios.post(this.log_url, resp)
+      .then((response) => {
+        if (response.status === 200) {
+          proxy.log({ type: 'success', source: 'plugin', name: this.pluginName, message: `${command} logged successfully` });
+        } else {
+          proxy.log({
+            type: 'error',
+            source: 'plugin',
+            name: this.pluginName,
+            message: `Request failed: Server responded with code: ${response.status}`,
+          });
+        }
       })
       .catch((error) => {
-        proxy.log({ type: 'error', source: 'plugin', name: this.pluginName, message: `Error: ${error.message}` });
+        if (error.response) {
+          proxy.log({
+            type: 'error',
+            source: 'plugin',
+            name: this.pluginName,
+            message: `Request failed: Server responded with code: ${error.response.status}`,
+          });
+        } else {
+          proxy.log({ type: 'error', source: 'plugin', name: this.pluginName, message: `Error: ${error.message}` });
+        }
       });
```

`app/plugins/version-checker.js`: developer vs LLM
```diff
--- developer
+++ gpt-6-luna
@@ -13,3 +13,5 @@
       this.proxy = proxy;
-      const options = {
+      let options = {
+        method: 'get',
+        url: `${RELEASES_URL}`,
         headers: {
@@ -17,3 +19,2 @@
         },
-        validateStatus: (status) => status === 200,
       };
@@ -26,29 +27,38 @@
       let errorMessage = `Unable to check for the latest version automatically.  You can manually check by going to ${LATEST_DOWNLOAD_URL} and checking against your version number.`;
-      axios
-        .get(RELEASES_URL, options)
-        .then(({ data: json_body }) => {
-          let message;
-          if (json_body.tag_name.substring(1) === global.appVersion) {
-            message = 'You have the latest version!';
-          } else {
-            message = `You have ${global.appVersion} and ${json_body.tag_name} is the latest version.  Go to ${LATEST_DOWNLOAD_URL} to download the latest version of the app.`;
-          }
-          proxy.log({
-            type: 'success',
-            source: 'plugin',
-            name: this.pluginName,
-            message: `${message}`,
+      try {
+        axios(options)
+          .then((response) => {
+            let json_body = response.data;
+            let message;
+            if (json_body.tag_name.substring(1) === global.appVersion) {
+              message = 'You have the latest version!';
+            } else {
+              message = `You have ${global.appVersion} and ${json_body.tag_name} is the latest version.  Go to ${LATEST_DOWNLOAD_URL} to download the latest version of the app.`;
+            }
+            proxy.log({
…
```

## Migration-level status

| model | correct | correct-with-extra-changes | partially-correct | incorrect | syntax-error | response-failure | pending |
|---|---|---|---|---|---|---|---|
| `gpt-6.2-astra` | 0 | 0 | 0 | 0 | 0 | 0 | 30 |
| `gpt-6-luna` | 0 | 0 | 0 | 0 | 0 | 0 | 10 |

## Code changes correct by pair (confirmed only)

| pair | `gpt-6.2-astra` | `gpt-6-luna` |
|---|---|---|
| asyncstorage-mmkv | 26% (18/69), 51 pending | 9% (2/23), 21 pending |
| moment-dayjs | 47% (63/135), 72 pending | 67% (30/45), 15 pending |
| request-axios | 6% (6/99), 93 pending | 6% (2/33), 31 pending |

## Code changes correct by PyMigTax-style category (suggested tags; confirmed-correct only)


**program element**

| program element | n changes | `gpt-6.2-astra` | `gpt-6-luna` |
|---|---|---|---|
| function call | 62 | 29% (54/186) | 35% (22/62) |
| attribute/other | 17 | 6% (3/51) | 6% (1/17) |
| import | 11 | 64% (21/33) | 64% (7/11) |
| constructor call | 5 | 0% (0/15) | 20% (1/5) |
| config/plugin registration | 4 | 75% (9/12) | 75% (3/4) |
| JSX expression | 2 | 0% (0/6) | 0% (0/2) |

**cardinality**

| cardinality | n changes | `gpt-6.2-astra` | `gpt-6-luna` |
|---|---|---|---|
| 1:1 | 46 | 48% (66/138) | 54% (25/46) |
| n:m | 28 | 4% (3/84) | 11% (3/28) |
| 1:n | 10 | 20% (6/30) | 20% (2/10) |
| 1:0 | 10 | 20% (6/30) | 20% (2/10) |
| 0:1 | 6 | 33% (6/18) | 33% (2/6) |
| n:1 | 1 | 0% (0/3) | 0% (0/1) |

## Run-to-run consistency

- `gpt-6.2-astra`: distinct outputs per migration: asyncstorage-mmkv-01 1/3, asyncstorage-mmkv-02 3/3, asyncstorage-mmkv-03 2/3, asyncstorage-mmkv-04 3/3, moment-dayjs-01 1/3, moment-dayjs-02 1/3, moment-dayjs-03 1/3, moment-dayjs-04 1/3, request-axios-01 3/3, request-axios-02 1/3
- `gpt-6-luna`: distinct outputs per migration: asyncstorage-mmkv-01 1/1, asyncstorage-mmkv-02 1/1, asyncstorage-mmkv-03 1/1, asyncstorage-mmkv-04 1/1, moment-dayjs-01 1/1, moment-dayjs-02 1/1, moment-dayjs-03 1/1, moment-dayjs-04 1/1, request-axios-01 1/1, request-axios-02 1/1

## Before vs after training cutoff

| model | cutoff | confirmed-correct code changes, commits before cutoff | after cutoff |
|---|---|---|---|
| `gpt-6.2-astra` | 2026-05-18 | 27% (54/198) | 31% (33/105) |
| `gpt-6-luna` | 2026-05-18 | 35% (23/66) | 31% (11/35) |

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
