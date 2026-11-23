# asyncstorage-mmkv-04 | gpt-6-luna | G1 (runs r1)

Commit: https://github.com/IntegerAlex/muzix/commit/f7367b885e97859164b57151d2f6c066c01f074c  
Pinned: {"@react-native-async-storage/async-storage": {"before": "^3.1.1", "after": null}, "react-native-mmkv": {"before": null, "after": "^4.3.2"}, "react-native-nitro-modules": {"before": null, "after": "^0.36.4"}}


**Suggested migration status:** partially-correct (0/7 developer changes auto-matched; rest needs review (may still be correct))


## File `web/muzix/store/storage.ts`  (parses: True)


### asyncstorage-mmkv-04#C1+C2: wrong-api (suggestion): LLM wrote the react-native-mmkv v3 call (like the developer's commit); it does not exist in the installed v4

**Before**
```
function getNativeStorage(): {
  getItem: (key: string) => Promise<string | null>;
  setItem: (key: string, value: string) => Promise<void>;
  removeItem: (key: string) => Promise<void>;
} | null {
    const AsyncStorage = require('@react-native-async-storage/async-storage').default;
    if (AsyncStorage?.getItem) {
      return AsyncStorage;
```

**Developer / reference** (- before, + after)
```diff
  
- function getNativeStorage(): {
-   getItem: (key: string) => Promise<string | null>;
-   setItem: (key: string, value: string) => Promise<void>;
-   removeItem: (key: string) => Promise<void>;
- } | null {
+ let _mmkv: any = null;
+ function getMMKV(): any {
+   if (_mmkv) return _mmkv;
    try {
-     const AsyncStorage = require('@react-native-async-storage/async-storage').default;
-     if (AsyncStorage?.getItem) {
-       return AsyncStorage;
+     const { createMMKV } = require('react-native-mmkv');
+     _mmkv = createMMKV({ id: 'muzix' });
+     return _mmkv;
+   } catch {
+     return null;
      }
```

**Developer actually committed** (v3 API, wrong for the installed v4)
```diff
  
- function getNativeStorage(): {
-   getItem: (key: string) => Promise<string | null>;
-   setItem: (key: string, value: string) => Promise<void>;
-   removeItem: (key: string) => Promise<void>;
- } | null {
+ let _mmkv: any = null;
+ function getMMKV(): any {
+   if (_mmkv) return _mmkv;
    try {
-     const AsyncStorage = require('@react-native-async-storage/async-storage').default;
-     if (AsyncStorage?.getItem) {
-       return AsyncStorage;
+     const { MMKV } = require('react-native-mmkv');
+     _mmkv = new MMKV({ id: 'muzix' });
+     return _mmkv;
+   } catch {
+     return null;
      }
```

**LLM** (- before, + LLM)
```diff
  
  function getNativeStorage(): {
-   getItem: (key: string) => Promise<string | null>;
-   setItem: (key: string, value: string) => Promise<void>;
-   removeItem: (key: string) => Promise<void>;
+   getString: (key: string) => string | undefined;
+   set: (key: string, value: string) => void;
+   delete: (key: string) => void;
  } | null {
    try {
-     const AsyncStorage = require('@react-native-async-storage/async-storage').default;
-     if (AsyncStorage?.getItem) {
-       return AsyncStorage;
+     const { MMKV } = require('react-native-mmkv');
+     const storage = new MMKV();
+     if (storage?.getString) {
+       return storage;
      }
… developer-added line(s) also appear elsewhere in the LLM file, line 11, 26
```


### asyncstorage-mmkv-04#C3: not-attempted (suggestion): LLM left these lines exactly as in the original file; the developer change names neither library: decide whether it is part of the migration (e.g. an immutability fix) or not (excluded)

**Before**
```
  } catch {}
  return null;
```

**Developer / reference** (- before, + after)
```diff
      }
-   } catch {}
-   return null;
  }
```


**LLM** (- before, + LLM)
```diff
      }
    } catch {}
    return null;
  }
```


### asyncstorage-mmkv-04#C4: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

**Before**
```
    const native = getNativeStorage();
    if (native) {
      try {
        return await native.getItem(key);
      } catch {}
```

**Developer / reference** (- before, + after)
```diff
      }
-     const native = getNativeStorage();
-     if (native) {
-       try {
-         return await native.getItem(key);
-       } catch {}
+     const mmkv = getMMKV();
+     if (mmkv) {
+       return mmkv.getString(key) ?? null;
      }
```


**LLM** (- before, + LLM)
```diff
      }
      const native = getNativeStorage();
      if (native) {
        try {
-         return await native.getItem(key);
+         return native.getString(key) ?? null;
        } catch {}
      }
```


### asyncstorage-mmkv-04#C5: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

**Before**
```
    const native = getNativeStorage();
    if (native) {
      try {
        await native.setItem(key, value);
```

**Developer / reference** (- before, + after)
```diff
      }
-     const native = getNativeStorage();
-     if (native) {
-       try {
-         await native.setItem(key, value);
+     const mmkv = getMMKV();
+     if (mmkv) {
+       mmkv.set(key, value);
          return;
```


**LLM** (- before, + LLM)
```diff
      }
      const native = getNativeStorage();
      if (native) {
        try {
-         await native.setItem(key, value);
+         native.set(key, value);
          return;
```


### asyncstorage-mmkv-04#C6: not-attempted (suggestion): LLM left these lines exactly as in the original file; the developer change names neither library: decide whether it is part of the migration (e.g. an immutability fix) or not (excluded)

**Before**
```
      } catch {}
```

**Developer / reference** (- before, + after)
```diff
          return;
-       } catch {}
      }
```


**LLM** (- before, + LLM)
```diff
          return;
        } catch {}
      }
```


### asyncstorage-mmkv-04#C7: wrong-api (suggestion): LLM wrote the react-native-mmkv v3 call (like the developer's commit); it does not exist in the installed v4

**Before**
```
    const native = getNativeStorage();
    if (native) {
      try {
        await native.removeItem(key);
```

**Developer / reference** (- before, + after)
```diff
      }
-     const native = getNativeStorage();
-     if (native) {
-       try {
-         await native.removeItem(key);
+     const mmkv = getMMKV();
+     if (mmkv) {
+       mmkv.remove(key);
          return;
```

**Developer actually committed** (v3 API, wrong for the installed v4)
```diff
      }
-     const native = getNativeStorage();
-     if (native) {
-       try {
-         await native.removeItem(key);
+     const mmkv = getMMKV();
+     if (mmkv) {
+       mmkv.delete(key);
          return;
```

**LLM** (- before, + LLM)
```diff
      }
      const native = getNativeStorage();
      if (native) {
        try {
-         await native.removeItem(key);
+         native.delete(key);
          return;
```


### asyncstorage-mmkv-04#C8: not-attempted (suggestion): LLM left these lines exactly as in the original file; the developer change names neither library: decide whether it is part of the migration (e.g. an immutability fix) or not (excluded)

**Before**
```
      } catch {}
```

**Developer / reference** (- before, + after)
```diff
          return;
-       } catch {}
      }
```


**LLM** (- before, + LLM)
```diff
          return;
        } catch {}
      }
```


<details><summary>Unified diff: developer vs LLM</summary>

```diff
--- developer
+++ gpt-6-luna
@@ -11,16 +11,19 @@
   return null;
 }
 
-let _mmkv: any = null;
-function getMMKV(): any {
-  if (_mmkv) return _mmkv;
+function getNativeStorage(): {
+  getString: (key: string) => string | undefined;
+  set: (key: string, value: string) => void;
+  delete: (key: string) => void;
+} | null {
   try {
     const { MMKV } = require('react-native-mmkv');
-    _mmkv = new MMKV({ id: 'muzix' });
-    return _mmkv;
-  } catch {
-    return null;
-  }
+    const storage = new MMKV();
+    if (storage?.getString) {
+      return storage;
+    }
+  } catch {}
+  return null;
 }
 
 export const safeStorage = {
@@ -30,9 +33,11 @@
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
@@ -44,10 +49,12 @@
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
@@ -59,10 +66,12 @@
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
+        native.delete(key);
+        return;
+      } catch {}
     }
     memoryStorage.delete(key);
   },
```
</details>


## Silent-failure candidates (heuristic)
- **version-drift**: `new MMKV()` (v3 API) but react-native-mmkv ^4.3.2 pinned; v4 exports MMKV only as a type, use createMMKV()
- **version-drift**: `.delete()` (v3 name) but react-native-mmkv ^4.3.2 pinned; v4 instance has remove(), no delete()
