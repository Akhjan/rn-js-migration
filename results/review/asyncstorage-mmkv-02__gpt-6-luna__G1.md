# asyncstorage-mmkv-02 | gpt-6-luna | G1 (runs r1)

Commit: https://github.com/zephyr128/sweat-drop/commit/51e7be13aa7ff127dcb0f219cfbb5602690bbb70  
Pinned: {"@react-native-async-storage/async-storage": {"before": "^2.2.0", "after": "^2.2.0"}, "react-native-mmkv": {"before": null, "after": "^4.3.1"}, "react-native-nitro-modules": {"before": null, "after": "^0.35.5"}}


**Suggested migration status:** partially-correct (2/3 developer changes auto-matched; rest needs review (may still be correct))


## File `apps/mobile-app/lib/supabase.ts`  (parses: True)


### asyncstorage-mmkv-02#C1: exact (auto): developer only removed lines; also removed in LLM output

**Before**
```
import AsyncStorage from '@react-native-async-storage/async-storage';
```

**Developer / reference** (- before, + after)
```diff
  import { createClient } from '@supabase/supabase-js';
- import AsyncStorage from '@react-native-async-storage/async-storage';
  import Constants from 'expo-constants';
```


**LLM** (- before, + LLM)
```diff
  import { createClient } from '@supabase/supabase-js';
- import AsyncStorage from '@react-native-async-storage/async-storage';
+ import { createMMKV } from 'react-native-mmkv';
  import Constants from 'expo-constants';
```


### asyncstorage-mmkv-02#C2: exact (auto): all developer-added lines present; removed lines gone

**Before**
```

```

**Developer / reference** (- before, + after)
```diff
  import Constants from 'expo-constants';
+ import { createMMKV } from 'react-native-mmkv';
  import { getDeviceFingerprintHash } from '@/lib/security/deviceFingerprint';
```


**LLM** (- before, + LLM)
```diff
  import Constants from 'expo-constants';
  import { getDeviceFingerprintHash } from '@/lib/security/deviceFingerprint';
… developer-added line(s) also appear elsewhere in the LLM file, line 3
```


### asyncstorage-mmkv-02#C3+C4: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

**Before**
```
    storage: AsyncStorage,
```

**Developer / reference** (- before, + after)
```diff
  const finalSupabaseAnonKey = supabaseAnonKey || 'placeholder-anon-key';
+ const supabaseStorage = createMMKV({ id: 'supabase-auth' });
+ 
+ const supabaseMmkvStorage = {
+   getItem: async (key: string) => {
+     const value = supabaseStorage.getString(key);
+     return value ?? null;
+   },
+   setItem: async (key: string, value: string) => {
+     if (value == null) {
+       supabaseStorage.remove(key);
+       return;
+     }
+     supabaseStorage.set(key, value);
+   },
+   removeItem: async (key: string) => {
+     supabaseStorage.remove(key);
+   },
+ };
  
  export const supabase = createClient(finalSupabaseUrl, finalSupabaseAnonKey, {
    auth: {
-     storage: AsyncStorage,
+     storage: supabaseMmkvStorage,
      autoRefreshToken: true,
```


**LLM** (- before, + LLM)
```diff
  const finalSupabaseAnonKey = supabaseAnonKey || 'placeholder-anon-key';
  
  export const supabase = createClient(finalSupabaseUrl, finalSupabaseAnonKey, {
    auth: {
-     storage: AsyncStorage,
+     storage: supabaseStorage,
      autoRefreshToken: true,
… developer-added line(s) also appear elsewhere in the LLM file, line 11, 14
… `storage` is defined by the LLM at line 7: const storage = createMMKV();
… `supabaseStorage` is defined by the LLM at line 9: const supabaseStorage = {
```


### Extra LLM change E1: migration-equivalent: uses the target library; probably the LLM's version of a developer change placed elsewhere (check)

```diff

+ 
+ const storage = createMMKV();
+ 
+ const supabaseStorage = {
+   getItem: async (key: string) => storage.getString(key) ?? null,
+   setItem: async (key: string, value: string) => {
+     storage.set(key, value);
+   },
+   removeItem: async (key: string) => {
+     storage.delete(key);
+   },
+ };
```


<details><summary>Unified diff: developer vs LLM</summary>

```diff
--- developer
+++ gpt-6-luna
@@ -1,8 +1,20 @@
 import 'react-native-url-polyfill/auto';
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
 
 const supabaseUrl = Constants.expoConfig?.extra?.supabaseUrl || process.env.EXPO_PUBLIC_SUPABASE_URL || '';
 const supabaseAnonKey = Constants.expoConfig?.extra?.supabaseAnonKey || process.env.EXPO_PUBLIC_SUPABASE_ANON_KEY || '';
@@ -18,28 +30,10 @@
 }
 const finalSupabaseUrl = supabaseUrl || 'https://placeholder.supabase.co';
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
-};
 
 export const supabase = createClient(finalSupabaseUrl, finalSupabaseAnonKey, {
   auth: {
-    storage: supabaseMmkvStorage,
+    storage: supabaseStorage,
     autoRefreshToken: true,
     persistSession: true,
     detectSessionInUrl: false,
```
</details>


## Silent-failure candidates (heuristic)
- **version-drift**: `.delete()` (v3 name) but react-native-mmkv ^4.3.1 pinned; v4 instance has remove(), no delete()
