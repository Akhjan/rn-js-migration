# asyncstorage-mmkv-01 | gpt-6-luna | G1 (runs r1)

Commit: https://github.com/eyobassey/RapidCapsuleMobile-/commit/f7c480567ad22100a1964cd1398d6ed95b29ad14  
Pinned: {"@react-native-async-storage/async-storage": {"before": "^2.2.0", "after": null}, "react-native-mmkv": {"before": null, "after": "^4.1.2"}, "react-native-nitro-modules": {"before": null, "after": null}}


**Suggested migration status:** partially-correct (0/8 developer changes auto-matched; rest needs review (may still be correct))


## File `src/utils/storage.ts`  (parses: True)


### asyncstorage-mmkv-01#C1: wrong-api (suggestion): LLM wrote the react-native-mmkv v3 call (like the developer's commit); it does not exist in the installed v4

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
+ import { MMKV } from 'react-native-mmkv';
  
+ const storageInstance = new MMKV();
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


### asyncstorage-mmkv-01#C3: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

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
+     return storageInstance.getString(KEYS.TOKEN) ?? null;
    },
… `storageInstance` is defined by the LLM at line 3: const storageInstance = new MMKV();
```


### asyncstorage-mmkv-01#C4: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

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
+     storageInstance.set(KEYS.TOKEN, token);
    },
… `storageInstance` is defined by the LLM at line 3: const storageInstance = new MMKV();
```


### asyncstorage-mmkv-01#C5: wrong-api (suggestion): LLM wrote the react-native-mmkv v3 call (like the developer's commit); it does not exist in the installed v4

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
+     storageInstance.delete(KEYS.TOKEN);
    },
… `storageInstance` is defined by the LLM at line 3: const storageInstance = new MMKV();
```


### asyncstorage-mmkv-01#C6: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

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
+     const data = storageInstance.getString(KEYS.USER);
      return data ? JSON.parse(data) : null;
… `storageInstance` is defined by the LLM at line 3: const storageInstance = new MMKV();
```


### asyncstorage-mmkv-01#C7: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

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
+     storageInstance.set(KEYS.USER, JSON.stringify(user));
    },
… `storageInstance` is defined by the LLM at line 3: const storageInstance = new MMKV();
```


### asyncstorage-mmkv-01#C8: wrong-api (suggestion): LLM wrote the react-native-mmkv v3 call (like the developer's commit); it does not exist in the installed v4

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
+     storageInstance.delete(KEYS.TOKEN);
+     storageInstance.delete(KEYS.USER);
+     storageInstance.delete(KEYS.REMEMBER_ME);
    },
… `storageInstance` is defined by the LLM at line 3: const storageInstance = new MMKV();
```


<details><summary>Unified diff: developer vs LLM</summary>

```diff
--- developer
+++ gpt-6-luna
@@ -1,38 +1,38 @@
-import {MMKV} from 'react-native-mmkv';
+import { MMKV } from 'react-native-mmkv';
 
-const mmkv = new MMKV({id: 'rc-storage'});
+const storageInstance = new MMKV();
 
 const KEYS = {
-  TOKEN: 'rc_token',
-  USER: 'rc_user',
-  REMEMBER_ME: 'rc_remember',
+  TOKEN: '@rc_token',
+  USER: '@rc_user',
+  REMEMBER_ME: '@rc_remember',
 } as const;
 
 export const storage = {
   async getToken(): Promise<string | null> {
-    return mmkv.getString(KEYS.TOKEN) ?? null;
+    return storageInstance.getString(KEYS.TOKEN) ?? null;
   },
 
   async setToken(token: string): Promise<void> {
-    mmkv.set(KEYS.TOKEN, token);
+    storageInstance.set(KEYS.TOKEN, token);
   },
 
   async removeToken(): Promise<void> {
-    mmkv.delete(KEYS.TOKEN);
+    storageInstance.delete(KEYS.TOKEN);
   },
 
   async getUser(): Promise<any | null> {
-    const data = mmkv.getString(KEYS.USER);
+    const data = storageInstance.getString(KEYS.USER);
     return data ? JSON.parse(data) : null;
   },
 
   async setUser(user: any): Promise<void> {
-    mmkv.set(KEYS.USER, JSON.stringify(user));
+    storageInstance.set(KEYS.USER, JSON.stringify(user));
   },
 
   async clear(): Promise<void> {
-    mmkv.delete(KEYS.TOKEN);
-    mmkv.delete(KEYS.USER);
-    mmkv.delete(KEYS.REMEMBER_ME);
+    storageInstance.delete(KEYS.TOKEN);
+    storageInstance.delete(KEYS.USER);
+    storageInstance.delete(KEYS.REMEMBER_ME);
   },
 };
```
</details>


## Silent-failure candidates (heuristic)
- **version-drift**: `new MMKV()` (v3 API) but react-native-mmkv ^4.1.2 pinned; v4 exports MMKV only as a type, use createMMKV()
- **version-drift**: `.delete()` (v3 name) but react-native-mmkv ^4.1.2 pinned; v4 instance has remove(), no delete()
