# asyncstorage-mmkv-01 | gpt-6.2-astra | G1 (runs r1,r2,r3)

Commit: https://github.com/eyobassey/RapidCapsuleMobile-/commit/f7c480567ad22100a1964cd1398d6ed95b29ad14  
Pinned: {"@react-native-async-storage/async-storage": {"before": "^2.2.0", "after": null}, "react-native-mmkv": {"before": null, "after": "^4.1.2"}, "react-native-nitro-modules": {"before": null, "after": null}}


**Suggested migration status:** partially-correct (6/8 developer changes auto-matched; rest needs review (may still be correct))


## File `src/utils/storage.ts`  (parses: True)


### asyncstorage-mmkv-01#C1: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

**Before**
```
import AsyncStorage from '@react-native-async-storage/async-storage';
```

**Developer / reference** (- before, + after)
```diff
- import AsyncStorage from '@react-native-async-storage/async-storage';
+ import {createMMKV} from 'react-native-mmkv';
  
+ const mmkv = createMMKV({id: 'rc-storage'});
+ 
```

**Developer actually committed** (v3 API, wrong for the installed v4)
```diff
- import AsyncStorage from '@react-native-async-storage/async-storage';
+ import {MMKV} from 'react-native-mmkv';
  
+ const mmkv = new MMKV({id: 'rc-storage'});
+ 
```

**LLM** (- before, + LLM)
```diff
- import AsyncStorage from '@react-native-async-storage/async-storage';
+ import { createMMKV } from 'react-native-mmkv';
  
+ const mmkv = createMMKV();
+ 
```


### asyncstorage-mmkv-01#C2: excluded (suggestion): developer only renamed an identifier or changed a string literal, unrelated to either library; probably not part of the migration

**Before**
```
  TOKEN: '@rc_token',
  USER: '@rc_user',
  REMEMBER_ME: '@rc_remember',
```

**Developer / reference** (- before, + after)
```diff
  const KEYS = {
-   TOKEN: '@rc_token',
-   USER: '@rc_user',
-   REMEMBER_ME: '@rc_remember',
+   TOKEN: 'rc_token',
+   USER: 'rc_user',
+   REMEMBER_ME: 'rc_remember',
  } as const;
```


**LLM** (- before, + LLM)
```diff
  const KEYS = {
    TOKEN: '@rc_token',
    USER: '@rc_user',
    REMEMBER_ME: '@rc_remember',
  } as const;
```


### asyncstorage-mmkv-01#C3: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
    return AsyncStorage.getItem(KEYS.TOKEN);
```

**Developer / reference** (- before, + after)
```diff
    async getToken(): Promise<string | null> {
-     return AsyncStorage.getItem(KEYS.TOKEN);
+     return mmkv.getString(KEYS.TOKEN) ?? null;
    },
```


**LLM** (- before, + LLM)
```diff
    async getToken(): Promise<string | null> {
-     return AsyncStorage.getItem(KEYS.TOKEN);
+     return mmkv.getString(KEYS.TOKEN) ?? null;
    },
… `mmkv` is defined by the LLM at line 3: const mmkv = createMMKV();
```


### asyncstorage-mmkv-01#C4: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
    await AsyncStorage.setItem(KEYS.TOKEN, token);
```

**Developer / reference** (- before, + after)
```diff
    async setToken(token: string): Promise<void> {
-     await AsyncStorage.setItem(KEYS.TOKEN, token);
+     mmkv.set(KEYS.TOKEN, token);
    },
```


**LLM** (- before, + LLM)
```diff
    async setToken(token: string): Promise<void> {
-     await AsyncStorage.setItem(KEYS.TOKEN, token);
+     mmkv.set(KEYS.TOKEN, token);
    },
… `mmkv` is defined by the LLM at line 3: const mmkv = createMMKV();
```


### asyncstorage-mmkv-01#C5: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
    await AsyncStorage.removeItem(KEYS.TOKEN);
```

**Developer / reference** (- before, + after)
```diff
    async removeToken(): Promise<void> {
-     await AsyncStorage.removeItem(KEYS.TOKEN);
+     mmkv.remove(KEYS.TOKEN);
    },
```

**Developer actually committed** (v3 API, wrong for the installed v4)
```diff
    async removeToken(): Promise<void> {
-     await AsyncStorage.removeItem(KEYS.TOKEN);
+     mmkv.delete(KEYS.TOKEN);
    },
```

**LLM** (- before, + LLM)
```diff
    async removeToken(): Promise<void> {
-     await AsyncStorage.removeItem(KEYS.TOKEN);
+     mmkv.remove(KEYS.TOKEN);
    },
… `mmkv` is defined by the LLM at line 3: const mmkv = createMMKV();
```


### asyncstorage-mmkv-01#C6: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
    const data = await AsyncStorage.getItem(KEYS.USER);
```

**Developer / reference** (- before, + after)
```diff
    async getUser(): Promise<any | null> {
-     const data = await AsyncStorage.getItem(KEYS.USER);
+     const data = mmkv.getString(KEYS.USER);
      return data ? JSON.parse(data) : null;
```


**LLM** (- before, + LLM)
```diff
    async getUser(): Promise<any | null> {
-     const data = await AsyncStorage.getItem(KEYS.USER);
+     const data = mmkv.getString(KEYS.USER);
      return data ? JSON.parse(data) : null;
… `mmkv` is defined by the LLM at line 3: const mmkv = createMMKV();
```


### asyncstorage-mmkv-01#C7: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
    await AsyncStorage.setItem(KEYS.USER, JSON.stringify(user));
```

**Developer / reference** (- before, + after)
```diff
    async setUser(user: any): Promise<void> {
-     await AsyncStorage.setItem(KEYS.USER, JSON.stringify(user));
+     mmkv.set(KEYS.USER, JSON.stringify(user));
    },
```


**LLM** (- before, + LLM)
```diff
    async setUser(user: any): Promise<void> {
-     await AsyncStorage.setItem(KEYS.USER, JSON.stringify(user));
+     mmkv.set(KEYS.USER, JSON.stringify(user));
    },
… `mmkv` is defined by the LLM at line 3: const mmkv = createMMKV();
```


### asyncstorage-mmkv-01#C8: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
    await AsyncStorage.removeItem(KEYS.TOKEN);
    await AsyncStorage.removeItem(KEYS.USER);
    await AsyncStorage.removeItem(KEYS.REMEMBER_ME);
```

**Developer / reference** (- before, + after)
```diff
    async clear(): Promise<void> {
-     await AsyncStorage.removeItem(KEYS.TOKEN);
-     await AsyncStorage.removeItem(KEYS.USER);
-     await AsyncStorage.removeItem(KEYS.REMEMBER_ME);
+     mmkv.remove(KEYS.TOKEN);
+     mmkv.remove(KEYS.USER);
+     mmkv.remove(KEYS.REMEMBER_ME);
    },
```

**Developer actually committed** (v3 API, wrong for the installed v4)
```diff
    async clear(): Promise<void> {
-     await AsyncStorage.removeItem(KEYS.TOKEN);
-     await AsyncStorage.removeItem(KEYS.USER);
-     await AsyncStorage.removeItem(KEYS.REMEMBER_ME);
+     mmkv.delete(KEYS.TOKEN);
+     mmkv.delete(KEYS.USER);
+     mmkv.delete(KEYS.REMEMBER_ME);
    },
```

**LLM** (- before, + LLM)
```diff
    async clear(): Promise<void> {
-     await AsyncStorage.removeItem(KEYS.TOKEN);
-     await AsyncStorage.removeItem(KEYS.USER);
-     await AsyncStorage.removeItem(KEYS.REMEMBER_ME);
+     mmkv.remove(KEYS.TOKEN);
+     mmkv.remove(KEYS.USER);
+     mmkv.remove(KEYS.REMEMBER_ME);
    },
… `mmkv` is defined by the LLM at line 3: const mmkv = createMMKV();
```


<details><summary>Unified diff: developer vs LLM</summary>

```diff
--- developer
+++ gpt-6.2-astra
@@ -1,11 +1,11 @@
-import {MMKV} from 'react-native-mmkv';
+import { createMMKV } from 'react-native-mmkv';
 
-const mmkv = new MMKV({id: 'rc-storage'});
+const mmkv = createMMKV();
 
 const KEYS = {
-  TOKEN: 'rc_token',
-  USER: 'rc_user',
-  REMEMBER_ME: 'rc_remember',
+  TOKEN: '@rc_token',
+  USER: '@rc_user',
+  REMEMBER_ME: '@rc_remember',
 } as const;
 
 export const storage = {
@@ -18,7 +18,7 @@
   },
 
   async removeToken(): Promise<void> {
-    mmkv.delete(KEYS.TOKEN);
+    mmkv.remove(KEYS.TOKEN);
   },
 
   async getUser(): Promise<any | null> {
@@ -31,8 +31,8 @@
   },
 
   async clear(): Promise<void> {
-    mmkv.delete(KEYS.TOKEN);
-    mmkv.delete(KEYS.USER);
-    mmkv.delete(KEYS.REMEMBER_ME);
+    mmkv.remove(KEYS.TOKEN);
+    mmkv.remove(KEYS.USER);
+    mmkv.remove(KEYS.REMEMBER_ME);
   },
 };
```
</details>


## Silent-failure candidates (heuristic)
- none detected
