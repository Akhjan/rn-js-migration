# asyncstorage-mmkv-04 | gpt-6.2-astra | G1 (runs r1)

Commit: https://github.com/IntegerAlex/muzix/commit/f7367b885e97859164b57151d2f6c066c01f074c  
Pinned: {"@react-native-async-storage/async-storage": {"before": "^3.1.1", "after": null}, "react-native-mmkv": {"before": null, "after": "^4.3.2"}, "react-native-nitro-modules": {"before": null, "after": "^0.36.4"}}


**Suggested migration status:** partially-correct (0/8 developer changes auto-matched; rest needs review (may still be correct))


## File `web/muzix/store/storage.ts`  (parses: True)


### asyncstorage-mmkv-04#C1: alternative (suggestion): developer lines not found verbatim; check whether LLM code is equivalent

**Before**
```
function getNativeStorage(): {
  getItem: (key: string) => Promise<string | null>;
  setItem: (key: string, value: string) => Promise<void>;
  removeItem: (key: string) => Promise<void>;
} | null {
```

**Developer**
```
let _mmkv: any = null;
function getMMKV(): any {
  if (_mmkv) return _mmkv;
```

**LLM (aligned region)**
```

function getNativeStorage(): typeof nativeStorage {
  try {
```


### asyncstorage-mmkv-04#C2: alternative (suggestion): developer lines not found verbatim; check whether LLM code is equivalent

**Before**
```
    const AsyncStorage = require('@react-native-async-storage/async-storage').default;
    if (AsyncStorage?.getItem) {
      return AsyncStorage;
```

**Developer**
```
    const { MMKV } = require('react-native-mmkv');
    _mmkv = new MMKV({ id: 'muzix' });
    return _mmkv;
  } catch {
    return null;
```

**LLM (aligned region)**
```
  try {
    if (!nativeStorage) {
      const { createMMKV } = require('react-native-mmkv');
      nativeStorage = createMMKV();
    }
```


### asyncstorage-mmkv-04#C3: alternative (suggestion): developer lines not found verbatim; check whether LLM code is equivalent

**Before**
```
  } catch {}
  return null;
```

**Developer**
```

```

**LLM (aligned region)**
```
    return nativeStorage;
  } catch {}
  return null;
}
```


### asyncstorage-mmkv-04#C4: alternative (suggestion): developer lines not found verbatim; check whether LLM code is equivalent

**Before**
```
    const native = getNativeStorage();
    if (native) {
      try {
        return await native.getItem(key);
      } catch {}
```

**Developer**
```
    const mmkv = getMMKV();
    if (mmkv) {
      return mmkv.getString(key) ?? null;
```

**LLM (aligned region)**
```
    }
    const native = getNativeStorage();
    if (native) {
      try {
        return native.getString(key) ?? null;
      } catch {}
    }
```


### asyncstorage-mmkv-04#C5: alternative (suggestion): developer lines not found verbatim; check whether LLM code is equivalent

**Before**
```
    const native = getNativeStorage();
    if (native) {
      try {
        await native.setItem(key, value);
```

**Developer**
```
    const mmkv = getMMKV();
    if (mmkv) {
      mmkv.set(key, value);
```

**LLM (aligned region)**
```
    }
    const native = getNativeStorage();
    if (native) {
      try {
        native.set(key, value);
        return;
```


### asyncstorage-mmkv-04#C6: alternative (suggestion): developer lines not found verbatim; check whether LLM code is equivalent

**Before**
```
      } catch {}
```

**Developer**
```

```

**LLM (aligned region)**
```
        return;
      } catch {}
    }
```


### asyncstorage-mmkv-04#C7: alternative (suggestion): developer lines not found verbatim; check whether LLM code is equivalent

**Before**
```
    const native = getNativeStorage();
    if (native) {
      try {
        await native.removeItem(key);
```

**Developer**
```
    const mmkv = getMMKV();
    if (mmkv) {
      mmkv.delete(key);
```

**LLM (aligned region)**
```
    }
    const native = getNativeStorage();
    if (native) {
      try {
        native.remove(key);
        return;
```


### asyncstorage-mmkv-04#C8: alternative (suggestion): developer lines not found verbatim; check whether LLM code is equivalent

**Before**
```
      } catch {}
```

**Developer**
```

```

**LLM (aligned region)**
```
        return;
      } catch {}
    }
```


### Extra LLM change E1: non-refactoring: LLM changed code the developer did not touch; check if needed for migration

```diff

+ let nativeStorage: ReturnType<typeof import('react-native-mmkv').createMMKV> | null = null;
```


<details><summary>Unified diff: developer vs LLM</summary>

```diff
--- developer
+++ gpt-6.2-astra
@@ -1,6 +1,7 @@
 import { Platform } from 'react-native';
 
 const memoryStorage = new Map<string, string>();
+let nativeStorage: ReturnType<typeof import('react-native-mmkv').createMMKV> | null = null;
 
 function getWebStorage(): Storage | null {
   try {
@@ -11,16 +12,15 @@
   return null;
 }
 
-let _mmkv: any = null;
-function getMMKV(): any {
-  if (_mmkv) return _mmkv;
+function getNativeStorage(): typeof nativeStorage {
   try {
-    const { MMKV } = require('react-native-mmkv');
-    _mmkv = new MMKV({ id: 'muzix' });
-    return _mmkv;
-  } catch {
-    return null;
-  }
+    if (!nativeStorage) {
+      const { createMMKV } = require('react-native-mmkv');
+      nativeStorage = createMMKV();
+    }
+    return nativeStorage;
+  } catch {}
+  return null;
 }
 
 export const safeStorage = {
@@ -30,9 +30,11 @@
       if (w) return w.getItem(key);
       return memoryStorage.get(key) ?? null;
     }
-    const mmkv = getMMKV();
-    if (mmkv) {
-      return mmkv.getString(key) ?? null;
+    const native = getNativeStorage();
+    if (native) {
+      try {
+        return native.getString(key) ?? null;
+      } catch {}
     }
     return memoryStorage.get(key) ?? null;
   },
@@ -44,10 +46,12 @@
       memoryStorage.set(key, value);
       return;
     }
-    const mmkv = getMMKV();
-    if (mmkv) {
-      mmkv.set(key, value);
-      return;
+    const native = getNativeStorage();
+    if (native) {
+      try {
+        native.set(key, value);
+        return;
+      } catch {}
     }
     memoryStorage.set(key, value);
   },
@@ -59,10 +63,12 @@
       memoryStorage.delete(key);
       return;
     }
-    const mmkv = getMMKV();
-    if (mmkv) {
-      mmkv.delete(key);
-      return;
+    const native = getNativeStorage();
+    if (native) {
+      try {
+        native.remove(key);
+        return;
+      } catch {}
     }
     memoryStorage.delete(key);
   },
```
</details>


## Silent-failure candidates (heuristic)
- none detected
