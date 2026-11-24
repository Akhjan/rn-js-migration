# moment-dayjs-04 | gpt-6-luna | G1 (runs r1)

Commit: https://github.com/e-gautier/githunt/commit/738589417982c997cd9ce3cacf6f65670eb33849  
Pinned: {"moment": {"before": "^2.29.4", "after": null}, "dayjs": {"before": null, "after": "^1.11.20"}, "moment-timezone": {"before": null, "after": null}}


**Suggested migration status:** partially-correct (8/13 developer changes auto-matched; rest needs review (may still be correct))


## File `src/components/app.js`  (parses: True)


### moment-dayjs-04#C1: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
import moment from 'moment';
```

**Developer / reference** (- before, + after)
```diff
  import ErrorBoundary from './errorBoundary';
- import moment from 'moment';
+ import dayjs from 'dayjs';
  import { Helmet, HelmetProvider } from 'react-helmet-async';
```


**LLM** (- before, + LLM)
```diff
  import ErrorBoundary from './errorBoundary';
- import moment from 'moment';
+ import dayjs from 'dayjs';
+ import diff from 'dayjs/plugin/diff';
  import { Helmet, HelmetProvider } from 'react-helmet-async';
```


### moment-dayjs-04#C2: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

**Before**
```
    if (moment(props.repos.cacheDate).diff(moment(), 'hours') < -12) {
```

**Developer / reference** (- before, + after)
```diff
  
-     if (moment(props.repos.cacheDate).diff(moment(), 'hours') < -12) {
+     if (dayjs(props.repos.cacheDate).diff(dayjs(), 'hour') < -12) {
        props.setRepos([]);
```


**LLM** (- before, + LLM)
```diff
  
-     if (moment(props.repos.cacheDate).diff(moment(), 'hours') < -12) {
+     if (dayjs(props.repos.cacheDate).diff(dayjs(), 'hours') < -12) {
        props.setRepos([]);
```


### moment-dayjs-04#C3: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
      props.setToDate(moment());
```

**Developer / reference** (- before, + after)
```diff
        props.setRepos([]);
-       props.setToDate(moment());
+       props.setToDate(dayjs());
      }
```


**LLM** (- before, + LLM)
```diff
        props.setRepos([]);
-       props.setToDate(moment());
+       props.setToDate(dayjs());
      }
```


### moment-dayjs-04#C4: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
    const to = lastRepo ? moment(lastRepo.since) : moment();
```

**Developer / reference** (- before, + after)
```diff
      const lastRepo = this.props.repos.repos[this.props.repos.repos.length - 1];
-     const to = lastRepo ? moment(lastRepo.since) : moment();
+     const to = lastRepo ? dayjs(lastRepo.since) : dayjs();
  
```


**LLM** (- before, + LLM)
```diff
      const lastRepo = this.props.repos.repos[this.props.repos.repos.length - 1];
-     const to = lastRepo ? moment(lastRepo.since) : moment();
+     const to = lastRepo ? dayjs(lastRepo.since) : dayjs();
  
```


### moment-dayjs-04#C5: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

**Before**
```
          return to.clone().subtract(1, 'days');
```

**Developer / reference** (- before, + after)
```diff
          case PERIOD.DAILY:
-           return to.clone().subtract(1, 'days');
+           return to.subtract(1, 'day');
          case PERIOD.WEEKLY:
```


**LLM** (- before, + LLM)
```diff
          case PERIOD.DAILY:
-           return to.clone().subtract(1, 'days');
+           return to.subtract(1, 'days');
          case PERIOD.WEEKLY:
```


### moment-dayjs-04#C6: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

**Before**
```
          return to.clone().subtract(1, 'weeks');
```

**Developer / reference** (- before, + after)
```diff
          case PERIOD.WEEKLY:
-           return to.clone().subtract(1, 'weeks');
+           return to.subtract(1, 'week');
          case PERIOD.MONTHLY:
```


**LLM** (- before, + LLM)
```diff
          case PERIOD.WEEKLY:
-           return to.clone().subtract(1, 'weeks');
+           return to.subtract(1, 'weeks');
          case PERIOD.MONTHLY:
```


### moment-dayjs-04#C7: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

**Before**
```
          return to.clone().subtract(1, 'months');
```

**Developer / reference** (- before, + after)
```diff
          case PERIOD.MONTHLY:
-           return to.clone().subtract(1, 'months');
+           return to.subtract(1, 'month');
          case PERIOD.YEARLY:
```


**LLM** (- before, + LLM)
```diff
          case PERIOD.MONTHLY:
-           return to.clone().subtract(1, 'months');
+           return to.subtract(1, 'months');
          case PERIOD.YEARLY:
```


### moment-dayjs-04#C8: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

**Before**
```
          return to.clone().subtract(1, 'years');
```

**Developer / reference** (- before, + after)
```diff
          case PERIOD.YEARLY:
-           return to.clone().subtract(1, 'years');
+           return to.subtract(1, 'year');
          default:
```


**LLM** (- before, + LLM)
```diff
          case PERIOD.YEARLY:
-           return to.clone().subtract(1, 'years');
+           return to.subtract(1, 'years');
          default:
```


### moment-dayjs-04#C9: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
          return moment();
```

**Developer / reference** (- before, + after)
```diff
          default:
-           return moment();
+           return dayjs();
        }
```


**LLM** (- before, + LLM)
```diff
          default:
-           return moment();
+           return dayjs();
        }
```


### Extra LLM change E1: non-refactoring: [analyst note] Imports and extends 'dayjs/plugin/diff', which does not exist in dayjs (MODULE_NOT_FOUND on 1.11.20); diff() is built in. Breaks the build.

```diff

+ dayjs.extend(diff);
+ 
```


<details><summary>Unified diff: developer vs LLM</summary>

```diff
--- developer
+++ gpt-6-luna
@@ -5,6 +5,7 @@
 import Header from './header';
 import ErrorBoundary from './errorBoundary';
 import dayjs from 'dayjs';
+import diff from 'dayjs/plugin/diff';
 import { Helmet, HelmetProvider } from 'react-helmet-async';
 import app from '../../package.json';
 import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
@@ -17,11 +18,13 @@
 import { fetchRepos, setRepos, setToDate, tryAgain } from '../actions/repos';
 import { PERIOD } from '../actions/settings';
 
+dayjs.extend(diff);
+
 class App extends Component {
   constructor(props) {
     super(props);
 
-    if (dayjs(props.repos.cacheDate).diff(dayjs(), 'hour') < -12) {
+    if (dayjs(props.repos.cacheDate).diff(dayjs(), 'hours') < -12) {
       props.setRepos([]);
       props.setToDate(dayjs());
     }
@@ -34,13 +37,13 @@
     const since = ((period) => {
       switch (period) {
         case PERIOD.DAILY:
-          return to.subtract(1, 'day');
+          return to.subtract(1, 'days');
         case PERIOD.WEEKLY:
-          return to.subtract(1, 'week');
+          return to.subtract(1, 'weeks');
         case PERIOD.MONTHLY:
-          return to.subtract(1, 'month');
+          return to.subtract(1, 'months');
         case PERIOD.YEARLY:
-          return to.subtract(1, 'year');
+          return to.subtract(1, 'years');
         default:
           return dayjs();
       }
```
</details>


## File `src/components/date.js`  (parses: True)


### moment-dayjs-04#C10: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
import moment from 'moment';
```

**Developer / reference** (- before, + after)
```diff
  import '../assets/scss/date.css';
- import moment from 'moment';
+ import dayjs from 'dayjs';
+ import relativeTime from 'dayjs/plugin/relativeTime';
  
+ dayjs.extend(relativeTime);
+ 
```


**LLM** (- before, + LLM)
```diff
  import '../assets/scss/date.css';
- import moment from 'moment';
+ import dayjs from 'dayjs';
+ import relativeTime from 'dayjs/plugin/relativeTime';
  
+ dayjs.extend(relativeTime);
+ 
```


### moment-dayjs-04#C11: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
      {moment(props.since).fromNow()} - {moment(props.since).format('MMM DD, YYYY')} –{' '}
      {moment(props.to).format('MMM DD, YYYY')}
```

**Developer / reference** (- before, + after)
```diff
      <div className="date">
-       {moment(props.since).fromNow()} - {moment(props.since).format('MMM DD, YYYY')} –{' '}
-       {moment(props.to).format('MMM DD, YYYY')}
+       {dayjs(props.since).fromNow()} - {dayjs(props.since).format('MMM DD, YYYY')} –{' '}
+       {dayjs(props.to).format('MMM DD, YYYY')}
      </div>
```


**LLM** (- before, + LLM)
```diff
      <div className="date">
-       {moment(props.since).fromNow()} - {moment(props.since).format('MMM DD, YYYY')} –{' '}
-       {moment(props.to).format('MMM DD, YYYY')}
+       {dayjs(props.since).fromNow()} - {dayjs(props.since).format('MMM DD, YYYY')} –{' '}
+       {dayjs(props.to).format('MMM DD, YYYY')}
      </div>
```


<details><summary>Unified diff: developer vs LLM</summary>

```diff

```
</details>


## File `src/reducers/repos.js`  (parses: True)


### moment-dayjs-04#C12: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
import moment from 'moment';
```

**Developer / reference** (- before, + after)
```diff
  import { requestRepos, setRepos, receiveRepos, tryAgain, setToDate, throwError } from '../actions/repos';
- import moment from 'moment';
+ import dayjs from 'dayjs';
  import { handleActions } from 'redux-actions';
```


**LLM** (- before, + LLM)
```diff
  import { requestRepos, setRepos, receiveRepos, tryAgain, setToDate, throwError } from '../actions/repos';
- import moment from 'moment';
+ import dayjs from 'dayjs';
  import { handleActions } from 'redux-actions';
```


### moment-dayjs-04#C13: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
  cacheDate: moment(),
```

**Developer / reference** (- before, + after)
```diff
    repos: [],
-   cacheDate: moment(),
+   cacheDate: dayjs(),
  };
```


**LLM** (- before, + LLM)
```diff
    repos: [],
-   cacheDate: moment(),
+   cacheDate: dayjs(),
  };
```


<details><summary>Unified diff: developer vs LLM</summary>

```diff

```
</details>


## Silent-failure candidates (heuristic)
- **other**: [verified] Hallucinated plugin import: `import diff from 'dayjs/plugin/diff'` and `dayjs.extend(diff)`. dayjs has no diff plugin (diff() is built in); require('dayjs/plugin/diff') fails with MODULE_NOT_FOUND on dayjs 1.11.20 (lockfile), so app.js cannot be bundled. Parses fine; fails at build time.
