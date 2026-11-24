# request-axios-02 | gpt-6-luna | G1 (runs r1)

Commit: https://github.com/Xzandro/sw-exporter/commit/95bfbf9c6b80a80ae69af76f9b11e632c4c06132  
Pinned: {"request": {"before": "^2.88.2", "after": null}, "axios": {"before": "^1.6.7", "after": "^1.20.0"}, "backoff": {"before": null, "after": null}, "retry-axios": {"before": null, "after": null}}


**Suggested migration status:** partially-correct (2/10 developer changes auto-matched; rest needs review (may still be correct))


## File `app/plugins/swag-logger.js`  (parses: True)


### request-axios-02#C1: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
const request = require('request');
```

**Developer / reference** (- before, + after)
```diff
- const request = require('request');
+ const axios = require('axios');
  
```


**LLM** (- before, + LLM)
```diff
- const request = require('request');
+ const axios = require('axios');
  
```


### request-axios-02#C2+C3: alternative (suggestion): [analyst note] Two valid strategies (both run against axios 1.20.0, scripts/swag_harness.cjs): the developer moves the status check into axios (validateStatus: status === 200, maxRedirects: 0), so any non-200 or redirect goes to .catch and is logged with axios's message. Astra keeps request's model (validateStatus: () => true; the original if (status === 200) / else stays in .then); Luna keeps axios's default (non-2xx rejects) and repeats the original messages in .catch. Astra and Luna reproduce the original log messages and redirect behaviour exactly; the developer's version logs different text for non-200 and treats redirects as errors, on purpose. This card: options + the axios call. | axios.post(url, resp); errors handled in .catch

**Before**
```
    let options = {
      method: 'post',
      uri: this.log_url,
      json: true,
      body: resp,
    request(options, (error, response) => {
      if (error) {
```

**Developer / reference** (- before, + after)
```diff
      const { command } = req;
- 
-     let options = {
-       method: 'post',
-       uri: this.log_url,
-       json: true,
-       body: resp,
+     const options = {
+       validateStatus: (status) => status === 200,
+       maxRedirects: 0,
      };
  
-     request(options, (error, response) => {
-       if (error) {
+     axios
+       .post(this.log_url, resp, options)
+       .then(() => {
+         proxy.log({ type: 'success', source: 'plugin', name: this.pluginName, message: `${command} logged successfully` });
+       })
+       .catch((error) => {
          proxy.log({ type: 'error', source: 'plugin', name: this.pluginName, message: `Error: ${error.message}` });
```


**LLM** (- before, + LLM)
```diff
      const { command } = req;
  
-     let options = {
-       method: 'post',
-       uri: this.log_url,
-       json: true,
-       body: resp,
-     };
- 
-     request(options, (error, response) => {
-       if (error) {
-         proxy.log({ type: 'error', source: 'plugin', name: this.pluginName, message: `Error: ${error.message}` });
+     axios.post(this.log_url, resp)
+       .then((response) => {
+         if (response.status === 200) {
+           proxy.log({ type: 'success', source: 'plugin', name: this.pluginName, message: `${command} logged successfully` });
… developer-added line(s) also appear elsewhere in the LLM file, line 39
```


### request-axios-02#C4: alternative (suggestion): [analyst note] Two valid strategies (both run against axios 1.20.0, scripts/swag_harness.cjs): the developer moves the status check into axios (validateStatus: status === 200, maxRedirects: 0), so any non-200 or redirect goes to .catch and is logged with axios's message. Astra keeps request's model (validateStatus: () => true; the original if (status === 200) / else stays in .then); Luna keeps axios's default (non-2xx rejects) and repeats the original messages in .catch. Astra and Luna reproduce the original log messages and redirect behaviour exactly; the developer's version logs different text for non-200 and treats redirects as errors, on purpose. This card: the developer deletes the status if/else because validateStatus now does that job. | keeps the if/else in .then and repeats the error message in .catch

**Before**
```
        return;
      }
      if (response.statusCode === 200) {
        proxy.log({ type: 'success', source: 'plugin', name: this.pluginName, message: `${command} logged successfully` });
      } else {
        proxy.log({
          type: 'error',
          source: 'plugin',
          name: this.pluginName,
          message: `Request failed: Server responded with code: ${response.statusCode}`,
        });
      }
```

**Developer / reference** (- before, + after)
```diff
          proxy.log({ type: 'error', source: 'plugin', name: this.pluginName, message: `Error: ${error.message}` });
-         return;
-       }
- 
-       if (response.statusCode === 200) {
-         proxy.log({ type: 'success', source: 'plugin', name: this.pluginName, message: `${command} logged successfully` });
-       } else {
-         proxy.log({
-           type: 'error',
-           source: 'plugin',
-           name: this.pluginName,
-           message: `Request failed: Server responded with code: ${response.statusCode}`,
          });
-       }
-     });
```


**LLM** (- before, + LLM)
```diff
-         proxy.log({ type: 'error', source: 'plugin', name: this.pluginName, message: `Error: ${error.message}` });
-         return;
-       }
  
-       if (response.statusCode === 200) {
+     axios.post(this.log_url, resp)
+       .then((response) => {
+         if (response.status === 200) {
          proxy.log({ type: 'success', source: 'plugin', name: this.pluginName, message: `${command} logged successfully` });
        } else {
          proxy.log({
            type: 'error',
            source: 'plugin',
            name: this.pluginName,
-           message: `Request failed: Server responded with code: ${response.statusCode}`,
+             message: `Request failed: Server responded with code: ${response.status}`,
          });
        }
      });
+       .catch((error) => {
+         if (error.response) {
+           proxy.log({
+             type: 'error',
+             source: 'plugin',
+             name: this.pluginName,
+             message: `Request failed: Server responded with code: ${error.response.status}`,
+           });
+         } else {
+           proxy.log({ type: 'error', source: 'plugin', name: this.pluginName, message: `Error: ${error.message}` });
+         }
+       });
```


<details><summary>Unified diff: developer vs LLM</summary>

```diff
--- developer
+++ gpt-6-luna
@@ -22,18 +22,31 @@
 
   log(proxy, req, resp) {
     const { command } = req;
-    const options = {
-      validateStatus: (status) => status === 200,
-      maxRedirects: 0,
-    };
 
-    axios
-      .post(this.log_url, resp, options)
-      .then(() => {
-        proxy.log({ type: 'success', source: 'plugin', name: this.pluginName, message: `${command} logged successfully` });
+    axios.post(this.log_url, resp)
+      .then((response) => {
+        if (response.status === 200) {
+          proxy.log({ type: 'success', source: 'plugin', name: this.pluginName, message: `${command} logged successfully` });
+        } else {
+          proxy.log({
+            type: 'error',
+            source: 'plugin',
+            name: this.pluginName,
+            message: `Request failed: Server responded with code: ${response.status}`,
+          });
+        }
       })
       .catch((error) => {
-        proxy.log({ type: 'error', source: 'plugin', name: this.pluginName, message: `Error: ${error.message}` });
+        if (error.response) {
+          proxy.log({
+            type: 'error',
+            source: 'plugin',
+            name: this.pluginName,
+            message: `Request failed: Server responded with code: ${error.response.status}`,
+          });
+        } else {
+          proxy.log({ type: 'error', source: 'plugin', name: this.pluginName, message: `Error: ${error.message}` });
+        }
       });
   },
 };
```
</details>


## File `app/plugins/version-checker.js`  (parses: True)


### request-axios-02#C5: exact (auto): all developer-added lines present; removed lines gone

**Before**
```
const request = require('request');
```

**Developer / reference** (- before, + after)
```diff
- const request = require('request');
+ const axios = require('axios');
  const RELEASES_URL = 'https://api.github.com/repos/Xzandro/sw-exporter/releases/latest';
```


**LLM** (- before, + LLM)
```diff
- const request = require('request');
+ const axios = require('axios');
  const RELEASES_URL = 'https://api.github.com/repos/Xzandro/sw-exporter/releases/latest';
```


### request-axios-02#C6+C7+C8: alternative (suggestion): [analyst note] Two valid strategies (scripts/version_checker_harness.cjs, axios 1.20.0): the developer uses validateStatus === 200, .then/.catch and .finally to disable the plugin, and drops the now-useless try/catch; Astra turns every failure into null (.catch(() => null)) and keeps the original if/else; Luna puts the error branch in .catch. Same logs, same User-Agent and plugin disabled in all versions for same/newer version, 404 and network error. Only for a 200 without tag_name does it differ: the original crashes and leaves the plugin enabled, Astra reproduces that crash, the developer and Luna catch it and log an error. This card: options + the axios call. | axios(options) with url, default validateStatus

**Before**
```
      let options = {
        method: 'get',
        uri: `${RELEASES_URL}`,
      try {
        request(options, (error, response, body) => {
          if (!error && response.statusCode === 200) {
            let json_body = JSON.parse(body);
```

**Developer / reference** (- before, + after)
```diff
        this.proxy = proxy;
-       let options = {
-         method: 'get',
-         uri: `${RELEASES_URL}`,
+       const options = {
          headers: {
            'User-Agent': 'SW Exporter',
          },
+         validateStatus: (status) => status === 200,
        };
        proxy.log({
          type: 'debug',
          source: 'plugin',
          name: this.pluginName,
          message: `You have app version ${global.appVersion}.  Checking against latest release version...`,
        });
        let errorMessage = `Unable to check for the latest version automatically.  You can manually check by going to ${LATEST_DOWNLOAD_URL} and checking against your version number.`;
-       try {
-         request(options, (error, response, body) => {
-           if (!error && response.statusCode === 200) {
-             let json_body = JSON.parse(body);
+       axios
+         .get(RELEASES_URL, options)
+         .then(({ data: json_body }) => {
              let message;
```


**LLM** (- before, + LLM)
```diff
        this.proxy = proxy;
        let options = {
          method: 'get',
-         uri: `${RELEASES_URL}`,
+         url: `${RELEASES_URL}`,
          headers: {
            'User-Agent': 'SW Exporter',
          },
        };
        proxy.log({
          type: 'debug',
          source: 'plugin',
          name: this.pluginName,
          message: `You have app version ${global.appVersion}.  Checking against latest release version...`,
        });
        let errorMessage = `Unable to check for the latest version automatically.  You can manually check by going to ${LATEST_DOWNLOAD_URL} and checking against your version number.`;
        try {
-         request(options, (error, response, body) => {
-           if (!error && response.statusCode === 200) {
-             let json_body = JSON.parse(body);
+         axios(options)
+           .then((response) => {
+             let json_body = response.data;
              let message;
```


### request-axios-02#C9: alternative (suggestion): [analyst note] Two valid strategies (scripts/version_checker_harness.cjs, axios 1.20.0): the developer uses validateStatus === 200, .then/.catch and .finally to disable the plugin, and drops the now-useless try/catch; Astra turns every failure into null (.catch(() => null)) and keeps the original if/else; Luna puts the error branch in .catch. Same logs, same User-Agent and plugin disabled in all versions for same/newer version, 404 and network error. Only for a 200 without tag_name does it differ: the original crashes and leaves the plugin enabled, Astra reproduces that crash, the developer and Luna catch it and log an error. This card: where the error branch goes. | error branch moved into .catch

**Before**
```
          } else {
```

**Developer / reference** (- before, + after)
```diff
              });
-           } else {
+         })
+         .catch((error) => {
              proxy.log({
```


**LLM** (- before, + LLM)
```diff
              });
-           } else {
+             config.Config.Plugins[this.pluginName].enabled = false;
+           })
+           .catch(() => {
              proxy.log({
```


### request-axios-02#C10: excluded (suggestion): [analyst note] The developer appends the axios error message to the log text. An enhancement, not needed for the migration. | not required

**Before**
```
              message: `${errorMessage}`,
```

**Developer / reference** (- before, + after)
```diff
                name: this.pluginName,
-               message: `${errorMessage}`,
+             message: `${errorMessage} (${error.message})`,
              });
```


**LLM** (- before, + LLM)
```diff
                name: this.pluginName,
                message: `${errorMessage}`,
              });
```


### request-axios-02#C11: alternative (suggestion): [analyst note] Two valid strategies (scripts/version_checker_harness.cjs, axios 1.20.0): the developer uses validateStatus === 200, .then/.catch and .finally to disable the plugin, and drops the now-useless try/catch; Astra turns every failure into null (.catch(() => null)) and keeps the original if/else; Luna puts the error branch in .catch. Same logs, same User-Agent and plugin disabled in all versions for same/newer version, 404 and network error. Only for a 200 without tag_name does it differ: the original crashes and leaves the plugin enabled, Astra reproduces that crash, the developer and Luna catch it and log an error. This card: disabling the plugin after the check (developer: .finally). | disables the plugin in both .then and .catch

**Before**
```
          }
```

**Developer / reference** (- before, + after)
```diff
              });
-           }
+         })
+         .finally(() => {
            config.Config.Plugins[this.pluginName].enabled = false;
```


**LLM** (- before, + LLM)
```diff
              });
-           }
            config.Config.Plugins[this.pluginName].enabled = false;
```


### request-axios-02#C12: excluded (suggestion): [analyst note] The developer deletes the try/catch around the call. It never caught anything (the callback/promise runs later), so removing it is cleanup; keeping it is harmless. | keeps the harmless try/catch

**Before**
```
      } catch (error) {
        proxy.log({
          type: 'error',
          source: 'plugin',
          name: this.pluginName,
          message: `Got this error: ${error.message}`,
        });
        config.Config.Plugins[this.pluginName].enabled = false;
```

**Developer / reference** (- before, + after)
```diff
          });
-       } catch (error) {
-         proxy.log({
-           type: 'error',
-           source: 'plugin',
-           name: this.pluginName,
-           message: `Got this error: ${error.message}`,
-         });
-         config.Config.Plugins[this.pluginName].enabled = false;
        }
```


**LLM** (- before, + LLM)
```diff
          });
        } catch (error) {
          proxy.log({
            type: 'error',
            source: 'plugin',
            name: this.pluginName,
            message: `Got this error: ${error.message}`,
          });
          config.Config.Plugins[this.pluginName].enabled = false;
        }
```


### request-axios-02#C13: excluded (suggestion): [analyst note] A closing brace that goes with the developer's restructuring (C12). | follows C12

**Before**
```
};
```

**Developer / reference** (- before, + after)
```diff
    },
- };
```


**LLM** (- before, + LLM)
```diff
    },
  };
```


<details><summary>Unified diff: developer vs LLM</summary>

```diff
--- developer
+++ gpt-6-luna
@@ -11,11 +11,12 @@
   init(proxy, config) {
     if (config.Config.Plugins[this.pluginName].enabled) {
       this.proxy = proxy;
-      const options = {
+      let options = {
+        method: 'get',
+        url: `${RELEASES_URL}`,
         headers: {
           'User-Agent': 'SW Exporter',
         },
-        validateStatus: (status) => status === 200,
       };
       proxy.log({
         type: 'debug',
@@ -24,33 +25,42 @@
         message: `You have app version ${global.appVersion}.  Checking against latest release version...`,
       });
       let errorMessage = `Unable to check for the latest version automatically.  You can manually check by going to ${LATEST_DOWNLOAD_URL} and checking against your version number.`;
-      axios
-        .get(RELEASES_URL, options)
-        .then(({ data: json_body }) => {
-          let message;
-          if (json_body.tag_name.substring(1) === global.appVersion) {
-            message = 'You have the latest version!';
-          } else {
-            message = `You have ${global.appVersion} and ${json_body.tag_name} is the latest version.  Go to ${LATEST_DOWNLOAD_URL} to download the latest version of the app.`;
-          }
-          proxy.log({
-            type: 'success',
-            source: 'plugin',
-            name: this.pluginName,
-            message: `${message}`,
+      try {
+        axios(options)
+          .then((response) => {
+            let json_body = response.data;
+            let message;
+            if (json_body.tag_name.substring(1) === global.appVersion) {
+              message = 'You have the latest version!';
+            } else {
+              message = `You have ${global.appVersion} and ${json_body.tag_name} is the latest version.  Go to ${LATEST_DOWNLOAD_URL} to download the latest version of the app.`;
+            }
+            proxy.log({
+              type: 'success',
+              source: 'plugin',
+              name: this.pluginName,
+              message: `${message}`,
+            });
+            config.Config.Plugins[this.pluginName].enabled = false;
+          })
+          .catch(() => {
+            proxy.log({
+              type: 'error',
+              source: 'plugin',
+              name: this.pluginName,
+              message: `${errorMessage}`,
+            });
+            config.Config.Plugins[this.pluginName].enabled = false;
           });
-        })
-        .catch((error) => {
-          proxy.log({
-            type: 'error',
-            source: 'plugin',
-            name: this.pluginName,
-            message: `${errorMessage} (${error.message})`,
-          });
-        })
-        .finally(() => {
-          config.Config.Plugins[this.pluginName].enabled = false;
+      } catch (error) {
+        proxy.log({
+          type: 'error',
+          source: 'plugin',
+          name: this.pluginName,
+          message: `Got this error: ${error.message}`,
         });
+        config.Config.Plugins[this.pluginName].enabled = false;
+      }
     }
   },
 };
```
</details>


## Silent-failure candidates (heuristic)
- **error-handling**: original code handled non-2xx responses in the success path; axios rejects them by default (no validateStatus) - check where they now go
