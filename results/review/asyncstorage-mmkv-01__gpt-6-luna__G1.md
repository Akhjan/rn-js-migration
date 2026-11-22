# asyncstorage-mmkv-01 | gpt-6-luna | G1 (runs r1)

Commit: https://github.com/eyobassey/RapidCapsuleMobile-/commit/f7c480567ad22100a1964cd1398d6ed95b29ad14  
Pinned: {"@react-native-async-storage/async-storage": {"before": "^2.2.0", "after": null}, "react-native-mmkv": {"before": null, "after": "^4.1.2"}, "react-native-nitro-modules": {"before": null, "after": null}}


**Suggested migration status:** partially-correct (0/8 developer changes auto-matched; rest needs review (may still be correct))


## File `src/utils/storage.ts`  (parses: True)


### asyncstorage-mmkv-01#C1: alternative (suggestion): developer lines not found verbatim; check whether LLM code is equivalent

**Before**
```
import AsyncStorage from '@react-native-async-storage/async-storage';
```

**Developer**
```
import {MMKV} from 'react-native-mmkv';
const mmkv = new MMKV({id: 'rc-storage'});
```

**LLM (aligned region)**
```
import { MMKV } from 'react-native-mmkv';

const storageInstance = new MMKV();

```


### asyncstorage-mmkv-01#C2: alternative (suggestion): developer lines not found verbatim; check whether LLM code is equivalent

**Before**
```
  TOKEN: '@rc_token',
  USER: '@rc_user',
  REMEMBER_ME: '@rc_remember',
```

**Developer**
```
  TOKEN: 'rc_token',
  USER: 'rc_user',
  REMEMBER_ME: 'rc_remember',
```

**LLM (aligned region)**
```
const KEYS = {
  TOKEN: '@rc_token',
  USER: '@rc_user',
  REMEMBER_ME: '@rc_remember',
} as const;
```


### asyncstorage-mmkv-01#C3: alternative (suggestion): developer lines not found verbatim; check whether LLM code is equivalent

**Before**
```
    return AsyncStorage.getItem(KEYS.TOKEN);
```

**Developer**
```
    return mmkv.getString(KEYS.TOKEN) ?? null;
```

**LLM (aligned region)**
```
  async getToken(): Promise<string | null> {
    return storageInstance.getString(KEYS.TOKEN) ?? null;
  },
```


### asyncstorage-mmkv-01#C4: alternative (suggestion): developer lines not found verbatim; check whether LLM code is equivalent

**Before**
```
    await AsyncStorage.setItem(KEYS.TOKEN, token);
```

**Developer**
```
    mmkv.set(KEYS.TOKEN, token);
```

**LLM (aligned region)**
```
  async setToken(token: string): Promise<void> {
    storageInstance.set(KEYS.TOKEN, token);
  },
```


### asyncstorage-mmkv-01#C5: alternative (suggestion): developer lines not found verbatim; check whether LLM code is equivalent

**Before**
```
    await AsyncStorage.removeItem(KEYS.TOKEN);
```

**Developer**
```
    mmkv.delete(KEYS.TOKEN);
```

**LLM (aligned region)**
```
  async removeToken(): Promise<void> {
    storageInstance.delete(KEYS.TOKEN);
  },
```


### asyncstorage-mmkv-01#C6: alternative (suggestion): developer lines not found verbatim; check whether LLM code is equivalent

**Before**
```
    const data = await AsyncStorage.getItem(KEYS.USER);
```

**Developer**
```
    const data = mmkv.getString(KEYS.USER);
```

**LLM (aligned region)**
```
  async getUser(): Promise<any | null> {
    const data = storageInstance.getString(KEYS.USER);
    return data ? JSON.parse(data) : null;
```


### asyncstorage-mmkv-01#C7: alternative (suggestion): developer lines not found verbatim; check whether LLM code is equivalent

**Before**
```
    await AsyncStorage.setItem(KEYS.USER, JSON.stringify(user));
```

**Developer**
```
    mmkv.set(KEYS.USER, JSON.stringify(user));
```

**LLM (aligned region)**
```
  async setUser(user: any): Promise<void> {
    storageInstance.set(KEYS.USER, JSON.stringify(user));
  },
```


### asyncstorage-mmkv-01#C8: alternative (suggestion): developer lines not found verbatim; check whether LLM code is equivalent

**Before**
```
    await AsyncStorage.removeItem(KEYS.TOKEN);
    await AsyncStorage.removeItem(KEYS.USER);
    await AsyncStorage.removeItem(KEYS.REMEMBER_ME);
```

**Developer**
```
    mmkv.delete(KEYS.TOKEN);
    mmkv.delete(KEYS.USER);
    mmkv.delete(KEYS.REMEMBER_ME);
```

**LLM (aligned region)**
```
  async clear(): Promise<void> {
    storageInstance.delete(KEYS.TOKEN);
    storageInstance.delete(KEYS.USER);
    storageInstance.delete(KEYS.REMEMBER_ME);
  },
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
