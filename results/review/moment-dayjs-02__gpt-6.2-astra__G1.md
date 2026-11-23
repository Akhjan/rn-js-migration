# moment-dayjs-02 | gpt-6.2-astra | G1 (runs r1,r2,r3)

Commit: https://github.com/GladysAssistant/Gladys/commit/8de2652c04b5c8d9c8ba34af741623f9ce5d17dd  
Pinned: {"moment": {"before": "^2.24.0", "after": null}, "dayjs": {"before": null, "after": "^1.10.4"}, "moment-timezone": {"before": null, "after": null}}


**Suggested migration status:** partially-correct (2/16 developer changes auto-matched; rest needs review (may still be correct))


## File `server/services/caldav/index.js`  (parses: True)


### moment-dayjs-02#C1: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

**Before**
```
  const moment = require('moment');
```

**Developer / reference** (- before, + after)
```diff
    const dav = require('dav-request');
-   const moment = require('moment');
+   const dayjs = require('dayjs');
+   const objectSupport = require('dayjs/plugin/objectSupport');
+   const duration = require('dayjs/plugin/duration');
+   const advancedFormat = require('dayjs/plugin/advancedFormat');
+   const isBetween = require('dayjs/plugin/isBetween');
    const xmlDom = require('xmldom');
```


**LLM** (- before, + LLM)
```diff
    const dav = require('dav-request');
-   const moment = require('moment');
+   const dayjs = require('dayjs');
    const xmlDom = require('xmldom');
```


### moment-dayjs-02#C2: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

**Before**
```
  const calDavHandler = new CalDAVHandler(gladys, serviceId, ical, dav, moment, xmlDom);
```

**Developer / reference** (- before, + after)
```diff
  
-   const calDavHandler = new CalDAVHandler(gladys, serviceId, ical, dav, moment, xmlDom);
+   dayjs.extend(objectSupport);
+   dayjs.extend(duration);
+   dayjs.extend(advancedFormat);
+   dayjs.extend(isBetween);
  
+   const calDavHandler = new CalDAVHandler(gladys, serviceId, ical, dav, dayjs, xmlDom);
+ 
```


**LLM** (- before, + LLM)
```diff
  
-   const calDavHandler = new CalDAVHandler(gladys, serviceId, ical, dav, moment, xmlDom);
+   const calDavHandler = new CalDAVHandler(gladys, serviceId, ical, dav, dayjs, xmlDom);
  
… `dayjs` is defined by the LLM at line 9: const dayjs = require('dayjs');
```


<details><summary>Unified diff: developer vs LLM</summary>

```diff
--- developer
+++ gpt-6.2-astra
@@ -7,16 +7,7 @@
   const ical = require('ical');
   const dav = require('dav-request');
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
 
   const calDavHandler = new CalDAVHandler(gladys, serviceId, ical, dav, dayjs, xmlDom);
 
```
</details>


## File `server/services/caldav/lib/calendar/calendar.formaters.js`  (parses: True)


### moment-dayjs-02#C3: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

**Before**
```
  let startDate = this.moment(event.start);
```

**Developer / reference** (- before, + after)
```diff
  function formatRecurringEvents(event, gladysCalendar) {
-   let startDate = this.moment(event.start);
+   let startDate = this.dayjs(event.start);
    let endDate;
```


**LLM** (- before, + LLM)
```diff
  function formatRecurringEvents(event, gladysCalendar) {
-   let startDate = this.moment(event.start);
+   let startDate = dayjs(event.start);
    let endDate;
… `dayjs` is defined by the LLM at line 1: const dayjs = require('dayjs');
```


### moment-dayjs-02#C4: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

**Before**
```
    endDate = this.moment(event.end);
```

**Developer / reference** (- before, + after)
```diff
    if (event.end) {
-     endDate = this.moment(event.end);
+     endDate = this.dayjs(event.end);
    } else if (event.duration) {
```


**LLM** (- before, + LLM)
```diff
    if (event.end) {
-     endDate = this.moment(event.end);
+     endDate = dayjs(event.end);
    } else if (event.duration) {
… `dayjs` is defined by the LLM at line 1: const dayjs = require('dayjs');
```


### moment-dayjs-02#C5: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

**Before**
```
    endDate = this.moment(event.start).add(this.moment.duration(event.duration));
```

**Developer / reference** (- before, + after)
```diff
    } else if (event.duration) {
-     endDate = this.moment(event.start).add(this.moment.duration(event.duration));
+     endDate = this.dayjs(event.start).add(this.dayjs.duration(event.duration));
    } else {
```


**LLM** (- before, + LLM)
```diff
    } else if (event.duration) {
-     endDate = this.moment(event.start).add(this.moment.duration(event.duration));
+     endDate = dayjs(event.start).add(dayjs.duration(event.duration));
    } else {
… `dayjs` is defined by the LLM at line 1: const dayjs = require('dayjs');
```


### moment-dayjs-02#C6: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

**Before**
```
    endDate = this.moment(event.start).add(1, 'days');
```

**Developer / reference** (- before, + after)
```diff
    } else {
-     endDate = this.moment(event.start).add(1, 'days');
+     endDate = this.dayjs(event.start).add(1, 'days');
    }
```


**LLM** (- before, + LLM)
```diff
    } else {
-     endDate = this.moment(event.start).add(1, 'days');
+     endDate = dayjs(event.start).add(1, 'days');
    }
… `dayjs` is defined by the LLM at line 1: const dayjs = require('dayjs');
```


### moment-dayjs-02#C7: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

**Before**
```
  const rangeStart = this.moment().subtract(1, 'years');
  const rangeEnd = this.moment().add(2, 'years');
```

**Developer / reference** (- before, + after)
```diff
  
-   const rangeStart = this.moment().subtract(1, 'years');
-   const rangeEnd = this.moment().add(2, 'years');
+   const rangeStart = this.dayjs().subtract(1, 'years');
+   const rangeEnd = this.dayjs().add(2, 'years');
  
```


**LLM** (- before, + LLM)
```diff
  
-   const rangeStart = this.moment().subtract(1, 'years');
-   const rangeEnd = this.moment().add(2, 'years');
+   const rangeStart = dayjs().subtract(1, 'years');
+   const rangeEnd = dayjs().add(2, 'years');
  
… `dayjs` is defined by the LLM at line 1: const dayjs = require('dayjs');
```


### moment-dayjs-02#C8: excluded (auto): non-migration developer change (meta.json ground_truth_notes)

**Before**
```
    event.recurrences.forEach((r) => {
```

**Developer / reference** (- before, + after)
```diff
    if (event.recurrences !== undefined) {
-     event.recurrences.forEach((r) => {
+     Object.keys(event.recurrences).forEach((r) => {
        // Only add dates that weren't already in the range we added from the rrule so that
```


**LLM** (- before, + LLM)
```diff
    if (event.recurrences !== undefined) {
      event.recurrences.forEach((r) => {
        // Only add dates that weren't already in the range we added from the rrule so that
```


### moment-dayjs-02#C9: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

**Before**
```
      if (this.moment(new Date(r)).isBetween(rangeStart, rangeEnd) !== true) {
```

**Developer / reference** (- before, + after)
```diff
        // we don't double-add those events.
-       if (this.moment(new Date(r)).isBetween(rangeStart, rangeEnd) !== true) {
+       if (this.dayjs(new Date(r)).isBetween(rangeStart, rangeEnd) !== true) {
          dates.push(new Date(r));
```


**LLM** (- before, + LLM)
```diff
        // we don't double-add those events.
-       if (this.moment(new Date(r)).isBetween(rangeStart, rangeEnd) !== true) {
+       if (dayjs(new Date(r)).isBetween(rangeStart, rangeEnd) !== true) {
          dates.push(new Date(r));
… `dayjs` is defined by the LLM at line 1: const dayjs = require('dayjs');
… `isBetween` is defined by the LLM at line 3: const isBetween = require('dayjs/plugin/isBetween');
```


### moment-dayjs-02#C10: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

**Before**
```
    startDate = this.moment(date);
```

**Developer / reference** (- before, + after)
```diff
  
-     startDate = this.moment(date);
+     startDate = this.dayjs(date);
  
```


**LLM** (- before, + LLM)
```diff
  
-     startDate = this.moment(date);
+     startDate = dayjs(date);
  
… `dayjs` is defined by the LLM at line 1: const dayjs = require('dayjs');
```


### moment-dayjs-02#C11: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

**Before**
```
      startDate = this.moment(curEvent.start);
      curDuration = parseInt(this.moment(curEvent.end).format('x'), 10) - parseInt(startDate.format('x'), 10);
```

**Developer / reference** (- before, + after)
```diff
        curEvent = curEvent.recurrences[dateLookupKey];
-       startDate = this.moment(curEvent.start);
-       curDuration = parseInt(this.moment(curEvent.end).format('x'), 10) - parseInt(startDate.format('x'), 10);
+       startDate = this.dayjs(curEvent.start);
+       curDuration = parseInt(this.dayjs(curEvent.end).format('x'), 10) - parseInt(startDate.format('x'), 10);
        if (curEvent.status === 'CANCELLED') {
```


**LLM** (- before, + LLM)
```diff
        curEvent = curEvent.recurrences[dateLookupKey];
-       startDate = this.moment(curEvent.start);
-       curDuration = parseInt(this.moment(curEvent.end).format('x'), 10) - parseInt(startDate.format('x'), 10);
+       startDate = dayjs(curEvent.start);
+       curDuration = dayjs(curEvent.end).valueOf() - startDate.valueOf();
        if (curEvent.status === 'CANCELLED') {
… `dayjs` is defined by the LLM at line 1: const dayjs = require('dayjs');
```


### moment-dayjs-02#C12: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

**Before**
```
    endDate = this.moment(parseInt(startDate.format('x'), 10) + curDuration, 'x');
```

**Developer / reference** (- before, + after)
```diff
      const recurrenceTitle = curEvent.summary;
-     endDate = this.moment(parseInt(startDate.format('x'), 10) + curDuration, 'x');
+     endDate = this.dayjs(parseInt(startDate.format('x'), 10) + curDuration, 'x');
  
```


**LLM** (- before, + LLM)
```diff
      const recurrenceTitle = curEvent.summary;
-     endDate = this.moment(parseInt(startDate.format('x'), 10) + curDuration, 'x');
+     endDate = dayjs(startDate.valueOf() + curDuration);
  
… `dayjs` is defined by the LLM at line 1: const dayjs = require('dayjs');
```


### moment-dayjs-02#C13: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

**Before**
```
        startDate.set({ hour: 0, minute: 0, second: 0, millisecond: 0 });
        endDate.set({ hour: 0, minute: 0, second: 0, millisecond: 0 });
```

**Developer / reference** (- before, + after)
```diff
        if (newEvent.full_day) {
-         startDate.set({ hour: 0, minute: 0, second: 0, millisecond: 0 });
-         endDate.set({ hour: 0, minute: 0, second: 0, millisecond: 0 });
+         startDate = startDate.set({ hour: 0, minute: 0, second: 0, millisecond: 0 });
+         endDate = endDate.set({ hour: 0, minute: 0, second: 0, millisecond: 0 });
        }
```


**LLM** (- before, + LLM)
```diff
        if (newEvent.full_day) {
-         startDate.set({ hour: 0, minute: 0, second: 0, millisecond: 0 });
-         endDate.set({ hour: 0, minute: 0, second: 0, millisecond: 0 });
+         startDate = startDate.startOf('day');
+         endDate = endDate.startOf('day');
        }
```


### moment-dayjs-02#C14: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

**Before**
```
        Number.isInteger(this.moment(caldavEvent.end).diff(this.moment(caldavEvent.start), 'days', true))
```

**Developer / reference** (- before, + after)
```diff
          caldavEvent.start.tz === undefined &&
-         Number.isInteger(this.moment(caldavEvent.end).diff(this.moment(caldavEvent.start), 'days', true))
+         Number.isInteger(this.dayjs(caldavEvent.end).diff(this.dayjs(caldavEvent.start), 'days', true))
        ) {
```


**LLM** (- before, + LLM)
```diff
          caldavEvent.start.tz === undefined &&
-         Number.isInteger(this.moment(caldavEvent.end).diff(this.moment(caldavEvent.start), 'days', true))
+         Number.isInteger(dayjs(caldavEvent.end).diff(dayjs(caldavEvent.start), 'days', true))
        ) {
… `dayjs` is defined by the LLM at line 1: const dayjs = require('dayjs');
```


### Extra LLM change E1: migration-equivalent: uses the target library; probably the LLM's version of a developer change placed elsewhere (check)

```diff

+ const dayjs = require('dayjs');
+ const duration = require('dayjs/plugin/duration');
+ const isBetween = require('dayjs/plugin/isBetween');
+ 
+ dayjs.extend(duration);
+ dayjs.extend(isBetween);
+ 
```


### Extra LLM change E2: non-refactoring: LLM changed code the developer did not touch; check if needed for migration

```diff
-   const duration = parseInt(endDate.format('x'), 10) - parseInt(startDate.format('x'), 10);
+   const duration = endDate.valueOf() - startDate.valueOf();
```


<details><summary>Unified diff: developer vs LLM</summary>

```diff
--- developer
+++ gpt-6.2-astra
@@ -1,3 +1,10 @@
+const dayjs = require('dayjs');
+const duration = require('dayjs/plugin/duration');
+const isBetween = require('dayjs/plugin/isBetween');
+
+dayjs.extend(duration);
+dayjs.extend(isBetween);
+
 // From : https://github.com/peterbraden/ical.js/blob/master/example_rrule.js
 /**
  * @description Format recurring events.
@@ -8,22 +15,22 @@
  * formatRecurringEvents(event, gladysCalendar)
  */
 function formatRecurringEvents(event, gladysCalendar) {
-  let startDate = this.dayjs(event.start);
+  let startDate = dayjs(event.start);
   let endDate;
 
   if (event.end) {
-    endDate = this.dayjs(event.end);
+    endDate = dayjs(event.end);
   } else if (event.duration) {
-    endDate = this.dayjs(event.start).add(this.dayjs.duration(event.duration));
+    endDate = dayjs(event.start).add(dayjs.duration(event.duration));
   } else {
-    endDate = this.dayjs(event.start).add(1, 'days');
+    endDate = dayjs(event.start).add(1, 'days');
   }
 
   // Calculate the duration of the event for use with recurring events.
-  const duration = parseInt(endDate.format('x'), 10) - parseInt(startDate.format('x'), 10);
-
-  const rangeStart = this.dayjs().subtract(1, 'years');
-  const rangeEnd = this.dayjs().add(2, 'years');
+  const duration = endDate.valueOf() - startDate.valueOf();
+
+  const rangeStart = dayjs().subtract(1, 'years');
+  const rangeEnd = dayjs().add(2, 'years');
 
   // For recurring events, get the set of event start dates that fall within the range
   // of dates we're looking for.
@@ -35,10 +42,10 @@
   // to add *all* recurrence override entries into the set of dates that we check, and then later
   // filter out any recurrences that don't actually belong within our range.
   if (event.recurrences !== undefined) {
-    Object.keys(event.recurrences).forEach((r) => {
+    event.recurrences.forEach((r) => {
       // Only add dates that weren't already in the range we added from the rrule so that
       // we don't double-add those events.
-      if (this.dayjs(new Date(r)).isBetween(rangeStart, rangeEnd) !== true) {
+      if (dayjs(new Date(r)).isBetween(rangeStart, rangeEnd) !== true) {
         dates.push(new Date(r));
       }
     });
@@ -50,7 +57,7 @@
     let showRecurrence = true;
     let curDuration = duration;
 
-    startDate = this.dayjs(date);
+    startDate = dayjs(date);
 
     // Use just the date of the recurrence to look up overrides and exceptions (i.e. chop off time information)
     const dateLookupKey = date.toISOString().substring(0, 10);
@@ -60,8 +67,8 @@
       // We found an override, so for this recurrence, use a potentially different title,
       // start date, and duration.
       curEvent = curEvent.recurrences[dateLookupKey];
-      startDate = this.dayjs(curEvent.start);
-      curDuration = parseInt(this.dayjs(curEvent.end).format('x'), 10) - parseInt(startDate.format('x'), 10);
+      startDate = dayjs(curEvent.start);
+      curDuration = dayjs(curEvent.end).valueOf() - startDate.valueOf();
       if (curEvent.status === 'CANCELLED') {
         showRecurrence = false;
       }
@@ -74,7 +81,7 @@
 
     // Set the the title and the end date from either the regular event or the recurrence override.
     const recurrenceTitle = curEvent.summary;
-    endDate = this.dayjs(parseInt(startDate.format('x'), 10) + curDuration, 'x');
+    endDate = dayjs(startDate.valueOf() + curDuration);
 
     // If this recurrence ends before the start of the date range, or starts after the end of the date range,
     // don't process it.
@@ -97,8 +104,8 @@
       }
 
       if (newEvent.full_day) {
-        startDate = startDate.set({ hour: 0, minute: 0, second: 0, millisecond: 0 });
-        endDate = endDate.set({ hour: 0, minute: 0, second: 0, millisecond: 0 });
+        startDate = startDate.startOf('day');
+        endDate = endDate.startOf('day');
       }
 
       newEvent.start = startDate.toISOString();
@@ -148,7 +155,7 @@
       if (
         caldavEvent.start &&
         caldavEvent.start.tz === undefined &&
-        Number.isInteger(this.dayjs(caldavEvent.end).diff(this.dayjs(caldavEvent.start), 'days', true))
+        Number.isInteger(dayjs(caldavEvent.end).diff(dayjs(caldavEvent.start), 'days', true))
       ) {
         newEvent.full_day = true;
       }
```
</details>


## File `server/services/caldav/lib/index.js`  (parses: True)


### moment-dayjs-02#C15: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
const CalDAVHandler = function CalDAVHandler(gladys, serviceId, ical, dav, moment, xmlDom) {
```

**Developer / reference** (- before, + after)
```diff
  
- const CalDAVHandler = function CalDAVHandler(gladys, serviceId, ical, dav, moment, xmlDom) {
+ const CalDAVHandler = function CalDAVHandler(gladys, serviceId, ical, dav, dayjs, xmlDom) {
    this.gladys = gladys;
```


**LLM** (- before, + LLM)
```diff
  
- const CalDAVHandler = function CalDAVHandler(gladys, serviceId, ical, dav, moment, xmlDom) {
+ const CalDAVHandler = function CalDAVHandler(gladys, serviceId, ical, dav, dayjs, xmlDom) {
    this.gladys = gladys;
```


### moment-dayjs-02#C16: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
  this.moment = moment;
```

**Developer / reference** (- before, + after)
```diff
    this.dav = dav;
-   this.moment = moment;
+   this.dayjs = dayjs;
    this.xmlDom = xmlDom;
```


**LLM** (- before, + LLM)
```diff
    this.dav = dav;
-   this.moment = moment;
+   this.dayjs = dayjs;
    this.xmlDom = xmlDom;
```


<details><summary>Unified diff: developer vs LLM</summary>

```diff

```
</details>


## Silent-failure candidates (heuristic)
- none detected
