# asyncstorage-mmkv-02 | gpt-6.2-astra | G2 (runs r2)

Commit: https://github.com/zephyr128/sweat-drop/commit/51e7be13aa7ff127dcb0f219cfbb5602690bbb70  
Pinned: {"@react-native-async-storage/async-storage": {"before": "^2.2.0", "after": "^2.2.0"}, "react-native-mmkv": {"before": null, "after": "^4.3.1"}, "react-native-nitro-modules": {"before": null, "after": "^0.35.5"}}


**Suggested migration status:** partially-correct (2/4 developer changes auto-matched; rest needs review (may still be correct))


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


### asyncstorage-mmkv-02#C3: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

**Before**
```

```

**Developer / reference** (- before, + after)
```diff
  const finalSupabaseAnonKey = supabaseAnonKey || 'placeholder-anon-key';
+ const supabaseStorage = createMMKV({ id: 'supabase-auth' });
  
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
+ 
```


**LLM** (- before, + LLM)
```diff
  const finalSupabaseAnonKey = supabaseAnonKey || 'placeholder-anon-key';
+ const mmkv = createMMKV();
  
```


### asyncstorage-mmkv-02#C4: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

**Before**
```
    storage: AsyncStorage,
```

**Developer / reference** (- before, + after)
```diff
    auth: {
-     storage: AsyncStorage,
+     storage: supabaseMmkvStorage,
      autoRefreshToken: true,
```


**LLM** (- before, + LLM)
```diff
    auth: {
-     storage: AsyncStorage,
+     storage: {
+       getItem: (key: string) => mmkv.getString(key) ?? null,
+       setItem: (key: string, value: string) => mmkv.set(key, value),
+       removeItem: (key: string) => {
+         mmkv.remove(key);
+       },
+     },
      autoRefreshToken: true,
```


<details><summary>Unified diff: developer vs LLM</summary>

```diff
--- developer
+++ gpt-6.2-astra
@@ -1,7 +1,7 @@
 import 'react-native-url-polyfill/auto';
 import { createClient } from '@supabase/supabase-js';
+import { createMMKV } from 'react-native-mmkv';
 import Constants from 'expo-constants';
-import { createMMKV } from 'react-native-mmkv';
 import { getDeviceFingerprintHash } from '@/lib/security/deviceFingerprint';
 
 const supabaseUrl = Constants.expoConfig?.extra?.supabaseUrl || process.env.EXPO_PUBLIC_SUPABASE_URL || '';
@@ -18,28 +18,17 @@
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
+const mmkv = createMMKV();
 
 export const supabase = createClient(finalSupabaseUrl, finalSupabaseAnonKey, {
   auth: {
-    storage: supabaseMmkvStorage,
+    storage: {
+      getItem: (key: string) => mmkv.getString(key) ?? null,
+      setItem: (key: string, value: string) => mmkv.set(key, value),
+      removeItem: (key: string) => {
+        mmkv.remove(key);
+      },
+    },
     autoRefreshToken: true,
     persistSession: true,
     detectSessionInUrl: false,
```
</details>


## Silent-failure candidates (heuristic)
- none detected
