# moment-dayjs-03 | gpt-6-luna | G1 (runs r1)

Commit: https://github.com/fsp-world/FSP-exam-vue/commit/fe32202c06910f835a68ea5433ed71b96bd32bba  
Pinned: {"moment": {"before": "^2.30.1", "after": null}, "dayjs": {"before": null, "after": "^1.11.21"}, "moment-timezone": {"before": null, "after": null}}


**Suggested migration status:** partially-correct (9/14 developer changes auto-matched; rest needs review (may still be correct))


## File `src/utils/date.ts`  (parses: True)


### moment-dayjs-03#C1: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
import moment from 'moment';
```

**Developer / reference** (- before, + after)
```diff
- import moment from 'moment';
+ import dayjs from 'dayjs';
+ import utc from 'dayjs/plugin/utc';
+ import duration from 'dayjs/plugin/duration';
  
+ dayjs.extend(utc);
+ dayjs.extend(duration);
+ 
```


**LLM** (- before, + LLM)
```diff
- import moment from 'moment';
+ import dayjs from 'dayjs';
+ import utc from 'dayjs/plugin/utc';
+ import duration from 'dayjs/plugin/duration';
+ import customParseFormat from 'dayjs/plugin/customParseFormat';
  
+ dayjs.extend(utc);
+ dayjs.extend(duration);
+ dayjs.extend(customParseFormat);
+ 
```


### moment-dayjs-03#C2: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
  moment.utc(date).local().format('YYYY年MM月DD日 HH:mm');
```

**Developer / reference** (- before, + after)
```diff
  export const dateFormatYYYYMMDDHHmm = (date: string) =>
-   moment.utc(date).local().format('YYYY年MM月DD日 HH:mm');
+   dayjs.utc(date).local().format('YYYY年MM月DD日 HH:mm');
  export const dateFormatYYYYMMDDHH = (date: string) =>
```


**LLM** (- before, + LLM)
```diff
  export const dateFormatYYYYMMDDHHmm = (date: string) =>
-   moment.utc(date).local().format('YYYY年MM月DD日 HH:mm');
+   dayjs.utc(date).local().format('YYYY年MM月DD日 HH:mm');
  export const dateFormatYYYYMMDDHH = (date: string) =>
```


### moment-dayjs-03#C3: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
  moment.utc(date).local().format('YYYY年MM月DD日 HH时');
```

**Developer / reference** (- before, + after)
```diff
  export const dateFormatYYYYMMDDHH = (date: string) =>
-   moment.utc(date).local().format('YYYY年MM月DD日 HH时');
+   dayjs.utc(date).local().format('YYYY年MM月DD日 HH时');
  export const dateFormatYYYYMMDD = (date: string) =>
```


**LLM** (- before, + LLM)
```diff
  export const dateFormatYYYYMMDDHH = (date: string) =>
-   moment.utc(date).local().format('YYYY年MM月DD日 HH时');
+   dayjs.utc(date).local().format('YYYY年MM月DD日 HH时');
  export const dateFormatYYYYMMDD = (date: string) =>
```


### moment-dayjs-03#C4: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
  moment.utc(date).local().format('YYYY年MM月DD日');
```

**Developer / reference** (- before, + after)
```diff
  export const dateFormatYYYYMMDD = (date: string) =>
-   moment.utc(date).local().format('YYYY年MM月DD日');
+   dayjs.utc(date).local().format('YYYY年MM月DD日');
  export const dateFormatHHMMSS = (date: string) =>
```


**LLM** (- before, + LLM)
```diff
  export const dateFormatYYYYMMDD = (date: string) =>
-   moment.utc(date).local().format('YYYY年MM月DD日');
+   dayjs.utc(date).local().format('YYYY年MM月DD日');
  export const dateFormatHHMMSS = (date: string) =>
```


### moment-dayjs-03#C5: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
  moment.utc(date).local().format('HH时 mm分 ss秒');
```

**Developer / reference** (- before, + after)
```diff
  export const dateFormatHHMMSS = (date: string) =>
-   moment.utc(date).local().format('HH时 mm分 ss秒');
+   dayjs.utc(date).local().format('HH时 mm分 ss秒');
  export const dateFormatMMDDHHmm = (date: string) =>
```


**LLM** (- before, + LLM)
```diff
  export const dateFormatHHMMSS = (date: string) =>
-   moment.utc(date).local().format('HH时 mm分 ss秒');
+   dayjs.utc(date).local().format('HH时 mm分 ss秒');
  export const dateFormatMMDDHHmm = (date: string) =>
```


### moment-dayjs-03#C6: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
  moment.utc(date).local().format('MM月DD日 HH时mm分');
```

**Developer / reference** (- before, + after)
```diff
  export const dateFormatMMDDHHmm = (date: string) =>
-   moment.utc(date).local().format('MM月DD日 HH时mm分');
+   dayjs.utc(date).local().format('MM月DD日 HH时mm分');
  export const dateFormatHHmm = (date: string) =>
```


**LLM** (- before, + LLM)
```diff
  export const dateFormatMMDDHHmm = (date: string) =>
-   moment.utc(date).local().format('MM月DD日 HH时mm分');
+   dayjs.utc(date).local().format('MM月DD日 HH时mm分');
  export const dateFormatHHmm = (date: string) =>
```


### moment-dayjs-03#C7: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
  moment.utc(date).local().format('HH时 mm分');
```

**Developer / reference** (- before, + after)
```diff
  export const dateFormatHHmm = (date: string) =>
-   moment.utc(date).local().format('HH时 mm分');
+   dayjs.utc(date).local().format('HH时 mm分');
  export const dateFormatDDHHmm = (date: string) =>
```


**LLM** (- before, + LLM)
```diff
  export const dateFormatHHmm = (date: string) =>
-   moment.utc(date).local().format('HH时 mm分');
+   dayjs.utc(date).local().format('HH时 mm分');
  export const dateFormatDDHHmm = (date: string) =>
```


### moment-dayjs-03#C8: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
  moment.utc(date).local().format('DD日HH时mm分');
```

**Developer / reference** (- before, + after)
```diff
  export const dateFormatDDHHmm = (date: string) =>
-   moment.utc(date).local().format('DD日HH时mm分');
+   dayjs.utc(date).local().format('DD日HH时mm分');
  
```


**LLM** (- before, + LLM)
```diff
  export const dateFormatDDHHmm = (date: string) =>
-   moment.utc(date).local().format('DD日HH时mm分');
+   dayjs.utc(date).local().format('DD日HH时mm分');
  
```


### moment-dayjs-03#C9: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

**Before**
```
  const m = moment.utc(date).local();
```

**Developer / reference** (- before, + after)
```diff
  export const dateFormatBySpan = (date: string, spanMs: number) => {
-   const m = moment.utc(date).local();
+   const d = dayjs.utc(date).local();
    const spanHours = spanMs / (1000 * 60 * 60);
```


**LLM** (- before, + LLM)
```diff
  export const dateFormatBySpan = (date: string, spanMs: number) => {
-   const m = moment.utc(date).local();
+   const m = dayjs.utc(date).local();
    const spanHours = spanMs / (1000 * 60 * 60);
```


### moment-dayjs-03#C10: excluded (suggestion): developer only renamed an identifier or changed a string literal, unrelated to either library; probably not part of the migration

**Before**
```
    return m.format('HH:mm');
```

**Developer / reference** (- before, + after)
```diff
      // 最近1小时
-     return m.format('HH:mm');
+     return d.format('HH:mm');
    } else if (spanHours <= 24) {
```


**LLM** (- before, + LLM)
```diff
      // 最近1小时
      return m.format('HH:mm');
    } else if (spanHours <= 24) {
```


### moment-dayjs-03#C11: excluded (suggestion): developer only renamed an identifier or changed a string literal, unrelated to either library; probably not part of the migration

**Before**
```
    return m.format('DD日 HH:mm');
```

**Developer / reference** (- before, + after)
```diff
      // 最近24小时
-     return m.format('DD日 HH:mm');
+     return d.format('DD日 HH:mm');
    } else if (spanHours <= 24 * 7) {
```


**LLM** (- before, + LLM)
```diff
      // 最近24小时
      return m.format('DD日 HH:mm');
    } else if (spanHours <= 24 * 7) {
```


### moment-dayjs-03#C12: excluded (suggestion): developer only renamed an identifier or changed a string literal, unrelated to either library; probably not part of the migration

**Before**
```
    return m.format('MM月DD日 HH时');
```

**Developer / reference** (- before, + after)
```diff
      // 最近7天
-     return m.format('MM月DD日 HH时');
+     return d.format('MM月DD日 HH时');
    } else {
```


**LLM** (- before, + LLM)
```diff
      // 最近7天
      return m.format('MM月DD日 HH时');
    } else {
```


### moment-dayjs-03#C13: excluded (suggestion): developer only renamed an identifier or changed a string literal, unrelated to either library; probably not part of the migration

**Before**
```
    return m.format('YYYY年MM月DD日');
```

**Developer / reference** (- before, + after)
```diff
      // 更久
-     return m.format('YYYY年MM月DD日');
+     return d.format('YYYY年MM月DD日');
    }
```


**LLM** (- before, + LLM)
```diff
      // 更久
      return m.format('YYYY年MM月DD日');
    }
```


### moment-dayjs-03#C14: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
  const dur = moment.duration(remainingTimeMs); // 把毫秒数转成一个时长对象
```

**Developer / reference** (- before, + after)
```diff
  export const formatRemainingTimeToHHmmss = (remainingTimeMs: number) => {
-   const dur = moment.duration(remainingTimeMs); // 把毫秒数转成一个时长对象
+   const dur = dayjs.duration(remainingTimeMs); // 把毫秒数转成一个时长对象
    const hours = String(Math.floor(dur.asHours())).padStart(2, '0');
```


**LLM** (- before, + LLM)
```diff
  export const formatRemainingTimeToHHmmss = (remainingTimeMs: number) => {
-   const dur = moment.duration(remainingTimeMs); // 把毫秒数转成一个时长对象
+   const dur = dayjs.duration(remainingTimeMs); // 把毫秒数转成一个时长对象
    const hours = String(Math.floor(dur.asHours())).padStart(2, '0');
```


<details><summary>Unified diff: developer vs LLM</summary>

```diff
--- developer
+++ gpt-6-luna
@@ -1,9 +1,11 @@
 import dayjs from 'dayjs';
 import utc from 'dayjs/plugin/utc';
 import duration from 'dayjs/plugin/duration';
+import customParseFormat from 'dayjs/plugin/customParseFormat';
 
 dayjs.extend(utc);
 dayjs.extend(duration);
+dayjs.extend(customParseFormat);
 
 export const dateFormatYYYYMMDDHHmm = (date: string) =>
   dayjs.utc(date).local().format('YYYY年MM月DD日 HH:mm');
@@ -27,20 +29,20 @@
  * @returns 格式化后的时间字符串
  */
 export const dateFormatBySpan = (date: string, spanMs: number) => {
-  const d = dayjs.utc(date).local();
+  const m = dayjs.utc(date).local();
   const spanHours = spanMs / (1000 * 60 * 60);
   if (spanHours <= 1) {
     // 最近1小时
-    return d.format('HH:mm');
+    return m.format('HH:mm');
   } else if (spanHours <= 24) {
     // 最近24小时
-    return d.format('DD日 HH:mm');
+    return m.format('DD日 HH:mm');
   } else if (spanHours <= 24 * 7) {
     // 最近7天
-    return d.format('MM月DD日 HH时');
+    return m.format('MM月DD日 HH时');
   } else {
     // 更久
-    return d.format('YYYY年MM月DD日');
+    return m.format('YYYY年MM月DD日');
   }
 };
 
```
</details>


## Silent-failure candidates (heuristic)
- none detected
