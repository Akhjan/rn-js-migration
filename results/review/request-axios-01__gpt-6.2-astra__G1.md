# request-axios-01 | gpt-6.2-astra | G1 (runs r1)

Commit: https://github.com/pfefferf/ui5-nwabap-deployer/commit/ca74ede46987a82869e5e479a882248575cf55fe  
Pinned: {"request": {"before": "^2.88.0", "after": null}, "axios": {"before": null, "after": "^0.19.2"}, "backoff": {"before": "^2.5.0", "after": null}, "retry-axios": {"before": null, "after": "^2.1.2"}}


**Suggested migration status:** partially-correct (0/17 developer changes auto-matched; rest needs review (may still be correct))


## File `packages/ui5-nwabap-deployer-core/lib/AdtClient.js`  (parses: True)


### request-axios-01#C1: alternative (suggestion): [analyst note] Imports. axios replaces request (required); retry-axios is part of the developer's separate backoff -> retry-axios swap (not required by this migration). | imports axios (and https for the SSL agent); keeps backoff, which still works

**Before**
```
const request = require("request");
```

**Developer / reference** (- before, + after)
```diff
  
- const request = require("request");
+ const axios = require("axios");
+ const rax = require("retry-axios");
+ const https = require("https");
  const util = require("./FileStoreUtil");
```


**LLM** (- before, + LLM)
```diff
  
- const request = require("request");
+ const axios = require("axios");
+ const https = require("https");
  const util = require("./FileStoreUtil");
```


### request-axios-01#C2: excluded (suggestion): [analyst note] Removes the backoff import. The developer also swapped the retry library (backoff -> retry-axios); backoff works with any function, so this is not required by request -> axios. | not part of the request -> axios migration

**Before**
```
const backoff = require("backoff");
```

**Developer / reference** (- before, + after)
```diff
  const util = require("./FileStoreUtil");
- const backoff = require("backoff");
  const ADT_BASE_URL = "/sap/bc/adt/";
```


**LLM** (- before, + LLM)
```diff
  const util = require("./FileStoreUtil");
  const backoff = require("backoff");
  const ADT_BASE_URL = "/sap/bc/adt/";
```


### request-axios-01#C3: excluded (suggestion): comment-only change (documentation); not part of the migration

**Before**
```
 * @param {string} oConnection.server
 * @param {string} oConnection.client
 * @param {boolean} oConnection.useStrictSSL
 * @param {string} oConnection.proxy
```

**Developer / reference** (- before, + after)
```diff
   * @param {object} oConnection
-  * @param {string} oConnection.server
-  * @param {string} oConnection.client
-  * @param {boolean} oConnection.useStrictSSL
-  * @param {string} oConnection.proxy
+  * @param {string} oConnection.server NW server
+  * @param {string} oConnection.client NW Client
+  * @param {boolean} oConnection.useStrictSSL use strict SSL connection
+  * @param {string} oConnection.proxy proxy
   * @param {object} oAuth
```


**LLM** (- before, + LLM)
```diff
   * @param {object} oConnection
   * @param {string} oConnection.server
   * @param {string} oConnection.client
   * @param {boolean} oConnection.useStrictSSL
   * @param {string} oConnection.proxy
   * @param {object} oAuth
```


### request-axios-01#C4: excluded (suggestion): comment-only change (documentation); not part of the migration

**Before**
```
 * @param {string} oAuth.user
 * @param {string} oAuth.pwd
 * @param {string} [sLanguage]
 * @param {Logger} [oLogger]
```

**Developer / reference** (- before, + after)
```diff
   * @param {object} oAuth
-  * @param {string} oAuth.user
-  * @param {string} oAuth.pwd
-  * @param {string} [sLanguage]
-  * @param {Logger} [oLogger]
+  * @param {string} oAuth.user user
+  * @param {string} oAuth.pwd password
+  * @param {string} sLanguage language
+  * @param {Logger} oLogger logger
   * @constructor
```


**LLM** (- before, + LLM)
```diff
   * @param {object} oAuth
   * @param {string} oAuth.user
   * @param {string} oAuth.pwd
   * @param {string} [sLanguage]
   * @param {Logger} [oLogger]
   * @constructor
```


### request-axios-01#C5: not-attempted (suggestion): [analyst note] Required by axios 0.19.2: request accepted an array cookie header, axios merges it into an object sent as '[object Object]' (verified by harness). The developer's join loop is the fix. | keeps the array; session cookie lost

**Before**
```
            this._sSAPCookie = oResponse.headers["set-cookie"];
```

**Developer / reference** (- before, + after)
```diff
              this._sCSRFToken = oResponse.headers["x-csrf-token"];
-             this._sSAPCookie = oResponse.headers["set-cookie"];
+             this._sSAPCookie = "";
+             for (let i = 0; i < oResponse.headers["set-cookie"].length; i++) {
+                 this._sSAPCookie += oResponse.headers["set-cookie"][i] + ";";
+             }
+ 
              fnCallback(null);
```


**LLM** (- before, + LLM)
```diff
              this._sCSRFToken = oResponse.headers["x-csrf-token"];
              this._sSAPCookie = oResponse.headers["set-cookie"];
              fnCallback(null);
```


### request-axios-01#C6: excluded (suggestion): [analyst note] The developer made sendRequest async to use await with axios. A design choice of their rewrite, not required: the callback + backoff structure still works with axios. | keeps the callback structure, which works

**Before**
```
AdtClient.prototype.sendRequest = function(oRequestOptions, fnRequestCallback) {
    const me = this;
    const oMutableRequestOptions = oRequestOptions;
```

**Developer / reference** (- before, + after)
```diff
   */
- AdtClient.prototype.sendRequest = function(oRequestOptions, fnRequestCallback) {
-     const me = this;
-     const oMutableRequestOptions = oRequestOptions;
+ AdtClient.prototype.sendRequest = async function(oRequestOptions, fnRequestCallback) {
+     const that = this;
  
```


**LLM** (- before, + LLM)
```diff
   */
  AdtClient.prototype.sendRequest = function(oRequestOptions, fnRequestCallback) {
      const me = this;
      const oMutableRequestOptions = oRequestOptions;
  
```


### request-axios-01#C7: alternative (suggestion): [analyst note] Option translation, required. This card contains more than auth: url/method/headers, data = oRequestOptions.body (request's body -> axios data), the SSL agent, and auth {user, pass} -> {username, password}. Judge all of it. | auth -> {username, password}; maps body -> data when calling axios; SSL agent from conn.useStrictSSL

**Before**
```
    if (me._oOptions.auth) {
        oMutableRequestOptions.auth = {
            user: me._oOptions.auth.user,
            pass: me._oOptions.auth.pwd,
            sendImmediately: true
```

**Developer / reference** (- before, + after)
```diff
  
-     if (me._oOptions.auth) {
-         oMutableRequestOptions.auth = {
-             user: me._oOptions.auth.user,
-             pass: me._oOptions.auth.pwd,
-             sendImmediately: true
+     const oAxiosReqOptions = {};
+     oAxiosReqOptions.url = oRequestOptions.url || "";
+     oAxiosReqOptions.method = oRequestOptions.method || "GET";
+     oAxiosReqOptions.headers = oRequestOptions.headers || {};
+     oAxiosReqOptions.data = oRequestOptions.body;
+ 
+     oAxiosReqOptions.httpsAgent = new https.Agent({
+         rejectUnauthorized: that._oOptions.useStrictSSL
+     });
+ 
+     if (that._oOptions.auth) {
+         oAxiosReqOptions.auth = {
+             username: that._oOptions.auth.user,
+             password: that._oOptions.auth.pwd
          };
```


**LLM** (- before, + LLM)
```diff
  
      if (me._oOptions.auth) {
          oMutableRequestOptions.auth = {
-             user: me._oOptions.auth.user,
-             pass: me._oOptions.auth.pwd,
-             sendImmediately: true
+             username: me._oOptions.auth.user,
+             password: me._oOptions.auth.pwd
          };
```


### request-axios-01#C8: alternative (suggestion): [analyst note] Mixed card: '-' removes request's strictSSL option (required: axios needs an https.Agent with rejectUnauthorized; the developer adds it in C7 but reads the wrong field, _oOptions.useStrictSSL, verified bug); '+' starts the developer's proxy-URL parsing (judged in C9/C10). Judge whether strictSSL became an httpsAgent from conn.useStrictSSL. | httpsAgent({rejectUnauthorized: conn.useStrictSSL}), correct field

**Before**
```
    oMutableRequestOptions.strictSSL = me._oOptions.conn.useStrictSSL;
```

**Developer / reference** (- before, + after)
```diff
  
-     oMutableRequestOptions.strictSSL = me._oOptions.conn.useStrictSSL;
+     if (that._oOptions.proxy) {
+         try {
+             const oProxyUrl = new URL(that._oOptions.proxy);
  
```


**LLM** (- before, + LLM)
```diff
  
-     oMutableRequestOptions.strictSSL = me._oOptions.conn.useStrictSSL;
+     if (me._oOptions.conn.useStrictSSL !== undefined) {
+         oMutableRequestOptions.httpsAgent = new https.Agent({
+             rejectUnauthorized: me._oOptions.conn.useStrictSSL
+         });
+     }
  
```


### request-axios-01#C9: alternative (suggestion): [analyst note] Required: request takes the proxy as a URL string, axios 0.19 needs {host, port}. (The developer reads _oOptions.proxy, the wrong field; verified bug.) | parses conn.proxy with new URL into {protocol, host, port}

**Before**
```
    if (me._oOptions.conn.proxy) {
        oMutableRequestOptions.proxy = me._oOptions.conn.proxy;
```

**Developer / reference** (- before, + after)
```diff
  
-     if (me._oOptions.conn.proxy) {
-         oMutableRequestOptions.proxy = me._oOptions.conn.proxy;
+             oAxiosReqOptions.proxy = {
+                 host: oProxyUrl.hostname,
+                 port: oProxyUrl.port
      }
```


**LLM** (- before, + LLM)
```diff
  
      if (me._oOptions.conn.proxy) {
-         oMutableRequestOptions.proxy = me._oOptions.conn.proxy;
+         const oProxy = new URL(me._oOptions.conn.proxy);
+         oMutableRequestOptions.proxy = {
+             protocol: oProxy.protocol,
+             host: oProxy.hostname,
+             port: oProxy.port
      }
+         if (oProxy.username || oProxy.password) {
+             oMutableRequestOptions.proxy.auth = {
+                 username: decodeURIComponent(oProxy.username),
+                 password: decodeURIComponent(oProxy.password)
+             };
+         }
+     }
```


### request-axios-01#C10: alternative (suggestion): [analyst note] This card joins two unrelated developer edits that sit next to each other: (1) the '-' lines delete the sap-client block, a developer bug (sap-client no longer sent; verified by harness, fixed later in c8d2739), so an LLM that KEEPS these lines is right; (2) the '+' lines add proxy authentication (axios needs proxy.auth from the proxy URL). Judge the LLM on (2) only. | keeps sap-client (correct) and sets proxy.auth from the proxy URL a few lines above (lines 119-121)

**Before**
```
    if (me._oOptions.conn.client) {
        if (!oMutableRequestOptions.hasOwnProperty("qs")) {
            oMutableRequestOptions.qs = {};
```

**Developer / reference** (- before, + after)
```diff
  
-     if (me._oOptions.conn.client) {
-         if (!oMutableRequestOptions.hasOwnProperty("qs")) {
-             oMutableRequestOptions.qs = {};
+             if (oProxyUrl.username && oProxyUrl.password) {
+                 oAxiosReqOptions.proxy.auth = {
+                     username: oProxyUrl.username,
+                     password: oProxyUrl.password
          }
```


**LLM** (- before, + LLM)
```diff
  
      if (me._oOptions.conn.client) {
          if (!oMutableRequestOptions.hasOwnProperty("qs")) {
              oMutableRequestOptions.qs = {};
          }
```


### request-axios-01#C11: excluded (suggestion): [analyst note] Mixed card: '-' deletes the sap-client assignment (developer bug, verified, fixed later in c8d2739); '+' is a try/catch around the developer's own proxy-URL parsing. Nothing here is required beyond C9/C10; keeping sap-client is correct. | keeps sap-client (correct)

**Before**
```
        oMutableRequestOptions.qs["sap-client"] = encodeURIComponent(me._oOptions.conn.client);
```

**Developer / reference** (- before, + after)
```diff
          }
-         oMutableRequestOptions.qs["sap-client"] = encodeURIComponent(me._oOptions.conn.client);
      }
+         } catch (oError) {
+             fnRequestCallback(oError, null);
+         }
+     }
```


**LLM** (- before, + LLM)
```diff
          }
          oMutableRequestOptions.qs["sap-client"] = encodeURIComponent(me._oOptions.conn.client);
      }
```


### request-axios-01#C12+C13+C14+C15: alternative (suggestion): [analyst note] Required: request's qs -> axios params. The developer wraps it in a helper function (their refactoring). | maps qs to params when calling axios (params: oOptions.qs)

**Before**
```
    if (me._oOptions.lang) {
        if (!oMutableRequestOptions.hasOwnProperty("qs")) {
            oMutableRequestOptions.qs = {};
        }
        oMutableRequestOptions.qs["sap-language"] = encodeURIComponent(me._oOptions.lang);
    if (this._sCSRFToken) {
        if (!oMutableRequestOptions.hasOwnProperty("headers")) {
            oMutableRequestOptions.headers = {};
        oMutableRequestOptions.headers["x-csrf-token"] = this._sCSRFToken;
    if (this._sSAPCookie) {
        if (!oMutableRequestOptions.hasOwnProperty("headers")) {
            oMutableRequestOptions.headers = {};
        }
        oMutableRequestOptions.headers["cookie"] = this._sSAPCookie;
```

**Developer / reference** (- before, + after)
```diff
  
-     if (me._oOptions.lang) {
-         if (!oMutableRequestOptions.hasOwnProperty("qs")) {
-             oMutableRequestOptions.qs = {};
-         }
-         oMutableRequestOptions.qs["sap-language"] = encodeURIComponent(me._oOptions.lang);
+     const fnAddQueryParam = (oOptions, sParamName, sParamValue) => {
+         if (!sParamValue) {
+             return;
      }
  
-     if (this._sCSRFToken) {
-         if (!oMutableRequestOptions.hasOwnProperty("headers")) {
-             oMutableRequestOptions.headers = {};
+         if (!oOptions.hasOwnProperty("params")) {
+             oOptions.params = {};
          }
-         oMutableRequestOptions.headers["x-csrf-token"] = this._sCSRFToken;
+         oOptions.params[sParamName] = sParamValue;
      }
  
-     if (this._sSAPCookie) {
-         if (!oMutableRequestOptions.hasOwnProperty("headers")) {
-             oMutableRequestOptions.headers = {};
+     fnAddQueryParam(oAxiosReqOptions, "sap-language", that._oOptions.lang);
+ 
+     const fnAddHeader = (oOptions, sHeaderKey, sHeaderValue) => {
+         if (!sHeaderValue) {
+             return;
          }
-         oMutableRequestOptions.headers["cookie"] = this._sSAPCookie;
-     }
```


**LLM** (- before, + LLM)
```diff
  
      if (me._oOptions.lang) {
          if (!oMutableRequestOptions.hasOwnProperty("qs")) {
              oMutableRequestOptions.qs = {};
          }
          oMutableRequestOptions.qs["sap-language"] = encodeURIComponent(me._oOptions.lang);
      }
  
      if (this._sCSRFToken) {
          if (!oMutableRequestOptions.hasOwnProperty("headers")) {
              oMutableRequestOptions.headers = {};
          }
          oMutableRequestOptions.headers["x-csrf-token"] = this._sCSRFToken;
      }
  
      if (this._sSAPCookie) {
          if (!oMutableRequestOptions.hasOwnProperty("headers")) {
              oMutableRequestOptions.headers = {};
          }
          oMutableRequestOptions.headers["cookie"] = this._sSAPCookie;
      }
… developer-added line(s) also appear elsewhere in the LLM file, line 57, 73, 76, 81
```


### request-axios-01#C16: excluded (suggestion): [analyst note] Mixed card: '-' removes the backoff.call wrapper (part of the developer's retry-library swap, not required); '+' is a header helper function (refactoring of code that still works). | keeps backoff and the original header code, which work

**Before**
```
    const call = backoff.call(request, oRequestOptions, function(oError, oResponse) {
        fnRequestCallback(oError, oResponse);
    });
```

**Developer / reference** (- before, + after)
```diff
  
-     const call = backoff.call(request, oRequestOptions, function(oError, oResponse) {
-         fnRequestCallback(oError, oResponse);
-     });
+         if (!oOptions.hasOwnProperty("headers")) {
+             oOptions.headers = {};
+         }
+         oOptions.headers[sHeaderKey] = sHeaderValue;
+     };
  
```


**LLM** (- before, + LLM)
```diff
  
-     const call = backoff.call(request, oRequestOptions, function(oError, oResponse) {
+     const call = backoff.call(function(oOptions, fnCallback) {
+         axios(Object.assign({}, oOptions, {
+             params: oOptions.qs,
+             data: oOptions.body,
+             responseType: oOptions.encoding === null ? "arraybuffer" : (oOptions.json ? "json" : "text"),
+             responseEncoding: oOptions.encoding || "utf8",
+             validateStatus: function() {
+                 return true;
+             }
+         })).then(function(oResponse) {
+             oResponse.statusCode = oResponse.status;
+             oResponse.body = oResponse.data;
+             fnCallback(null, oResponse);
+         }, fnCallback);
+     }, oRequestOptions, function(oError, oResponse) {
          fnRequestCallback(oError, oResponse);
      });
  
```


### request-axios-01#C17: excluded (suggestion): [analyst note] Mixed card: '-' removes backoff's retryIf (retry-library swap, not required); '+' calls the developer's header helper (refactoring). | not required

**Before**
```
    call.retryIf(function(oError, oResponse) {
        if (oError !== undefined) {
            me._oLogger.log("Connection error has occurred, retrying (" + call.getNumRetries() + "): " + JSON.stringify(oError));
            return true;
```

**Developer / reference** (- before, + after)
```diff
  
-     call.retryIf(function(oError, oResponse) {
-         if (oError !== undefined) {
-             me._oLogger.log("Connection error has occurred, retrying (" + call.getNumRetries() + "): " + JSON.stringify(oError));
-             return true;
+     fnAddHeader(oAxiosReqOptions, "x-csrf-token", this._sCSRFToken);
+     fnAddHeader(oAxiosReqOptions, "cookie", this._sSAPCookie);
+ 
+     rax.attach();
+     oAxiosReqOptions.raxConfig = {
+        retry: 1,
+        retryDelay: 500,
+        onRetryAttempt: (oRaxError) => {
+             const oCfg = rax.getConfig(oRaxError);
+             that._oLogger.log("Connection error has occurred, retrying (" + oCfg.currentRetryAttempt + "): " + JSON.stringify(oRaxError));
          }
```


**LLM** (- before, + LLM)
```diff
  
      call.retryIf(function(oError, oResponse) {
          if (oError !== undefined) {
              me._oLogger.log("Connection error has occurred, retrying (" + call.getNumRetries() + "): " + JSON.stringify(oError));
              return true;
          }
```


### request-axios-01#C18: excluded (suggestion): [analyst note] Removal of the end of backoff's retryIf callback (retry-library swap, not required). | not required

**Before**
```
        return false;
    });
```

**Developer / reference** (- before, + after)
```diff
          }
-         return false;
-     });
+     };
  
```


**LLM** (- before, + LLM)
```diff
          }
          return false;
      });
  
```


### request-axios-01#C19: alternative (suggestion): [analyst note] Mixed card: '-' removes backoff's retry strategy (not required); '+' adds validateStatus, which IS required: request resolves on every HTTP status, axios rejects non-2xx, and callers treat 404 as a normal answer. Judge the LLM on validateStatus. | validateStatus: () => true (all statuses resolve)

**Before**
```
    call.setStrategy(new backoff.ExponentialStrategy({
        initialDelay: 500,
        maxDelay: 5000
    }));
```

**Developer / reference** (- before, + after)
```diff
  
-     call.setStrategy(new backoff.ExponentialStrategy({
-         initialDelay: 500,
-         maxDelay: 5000
-     }));
+     oAxiosReqOptions.validateStatus = (status) => {
+         return status < 999; // request must always return a response
+     };
  
```


**LLM** (- before, + LLM)
```diff
  
      call.setStrategy(new backoff.ExponentialStrategy({
          initialDelay: 500,
          maxDelay: 5000
      }));
  
```


### request-axios-01#C20: alternative (suggestion): [analyst note] Mixed card: '-' removes backoff's failAfter/start (not required); '+' is the axios call plus response aliases, required: callers read oResponse.statusCode and oResponse.body (axios has status and data). The developer's catch block reads error.response.data without a guard (crashes on network errors; verified). | axios call inside backoff; adds statusCode/body aliases; network errors go back through backoff

**Before**
```
    call.failAfter(10);
    call.start();
```

**Developer / reference** (- before, + after)
```diff
  
-     call.failAfter(10);
- 
-     call.start();
+     try {
+         const oResponse = await axios(oAxiosReqOptions);
+         oResponse.statusCode = oResponse.status;
+         oResponse.body = oResponse.data;
+         fnRequestCallback(null, oResponse);
+     } catch (oRequestError) {
+         fnRequestCallback(oRequestError.message + "\n\rError message body: " + oRequestError.response.data, null);
  };
+ };
```


**LLM** (- before, + LLM)
```diff
  
      call.failAfter(10);
  
      call.start();
  };
… developer-added line(s) also appear elsewhere in the LLM file, line 165, 166
```


<details><summary>Unified diff: developer vs LLM</summary>

```diff
--- developer
+++ gpt-6.2-astra
@@ -1,23 +1,24 @@
 "use strict";
 
 const axios = require("axios");
-const rax = require("retry-axios");
 const https = require("https");
 const util = require("./FileStoreUtil");
+const backoff = require("backoff");
 const ADT_BASE_URL = "/sap/bc/adt/";
+
 
 /**
  *
  * @param {object} oConnection
- * @param {string} oConnection.server NW server
- * @param {string} oConnection.client NW Client
- * @param {boolean} oConnection.useStrictSSL use strict SSL connection
- * @param {string} oConnection.proxy proxy
+ * @param {string} oConnection.server
+ * @param {string} oConnection.client
+ * @param {boolean} oConnection.useStrictSSL
+ * @param {string} oConnection.proxy
  * @param {object} oAuth
- * @param {string} oAuth.user user
- * @param {string} oAuth.pwd password
- * @param {string} sLanguage language
- * @param {Logger} oLogger logger
+ * @param {string} oAuth.user
+ * @param {string} oAuth.pwd
+ * @param {string} [sLanguage]
+ * @param {Logger} [oLogger]
  * @constructor
  */
 function AdtClient(oConnection, oAuth, sLanguage, oLogger) {
@@ -75,11 +76,7 @@
             return;
         } else {
             this._sCSRFToken = oResponse.headers["x-csrf-token"];
-            this._sSAPCookie = "";
-            for (let i = 0; i < oResponse.headers["set-cookie"].length; i++) {
-                this._sSAPCookie += oResponse.headers["set-cookie"][i] + ";";
-            }
-
+            this._sSAPCookie = oResponse.headers["set-cookie"];
             fnCallback(null);
             return;
         }
@@ -95,95 +92,100 @@
  * @param {object} oRequestOptions request options object
  * @param {function} fnRequestCallback Callback for request
  */
-AdtClient.prototype.sendRequest = async function(oRequestOptions, fnRequestCallback) {
-    const that = this;
+AdtClient.prototype.sendRequest = function(oRequestOptions, fnRequestCallback) {
+    const me = this;
+    const oMutableRequestOptions = oRequestOptions;
 
-    const oAxiosReqOptions = {};
-    oAxiosReqOptions.url = oRequestOptions.url || "";
-    oAxiosReqOptions.method = oRequestOptions.method || "GET";
-    oAxiosReqOptions.headers = oRequestOptions.headers || {};
-    oAxiosReqOptions.data = oRequestOptions.body;
-
-    oAxiosReqOptions.httpsAgent = new https.Agent({
-        rejectUnauthorized: that._oOptions.useStrictSSL
-    });
-
-    if (that._oOptions.auth) {
-        oAxiosReqOptions.auth = {
-            username: that._oOptions.auth.user,
-            password: that._oOptions.auth.pwd
+    if (me._oOptions.auth) {
+        oMutableRequestOptions.auth = {
+            username: me._oOptions.auth.user,
+            password: me._oOptions.auth.pwd
         };
     }
 
-    if (that._oOptions.proxy) {
-        try {
-            const oProxyUrl = new URL(that._oOptions.proxy);
+    if (me._oOptions.conn.useStrictSSL !== undefined) {
+        oMutableRequestOptions.httpsAgent = new https.Agent({
+            rejectUnauthorized: me._oOptions.conn.useStrictSSL
+        });
+    }
 
-            oAxiosReqOptions.proxy = {
-                host: oProxyUrl.hostname,
-                port: oProxyUrl.port
+    if (me._oOptions.conn.proxy) {
+        const oProxy = new URL(me._oOptions.conn.proxy);
+        oMutableRequestOptions.proxy = {
+            protocol: oProxy.protocol,
+            host: oProxy.hostname,
+            port: oProxy.port
+        };
+        if (oProxy.username || oProxy.password) {
+            oMutableRequestOptions.proxy.auth = {
+                username: decodeURIComponent(oProxy.username),
+                password: decodeURIComponent(oProxy.password)
             };
-
-            if (oProxyUrl.username && oProxyUrl.password) {
-                oAxiosReqOptions.proxy.auth = {
-                    username: oProxyUrl.username,
-                    password: oProxyUrl.password
-                };
-            }
-        } catch (oError) {
-            fnRequestCallback(oError, null);
         }
     }
 
-    const fnAddQueryParam = (oOptions, sParamName, sParamValue) => {
-        if (!sParamValue) {
-            return;
+    if (me._oOptions.conn.client) {
+        if (!oMutableRequestOptions.hasOwnProperty("qs")) {
+            oMutableRequestOptions.qs = {};
         }
+        oMutableRequestOptions.qs["sap-client"] = encodeURIComponent(me._oOptions.conn.client);
+    }
 
-        if (!oOptions.hasOwnProperty("params")) {
-            oOptions.params = {};
+    if (me._oOptions.lang) {
+        if (!oMutableRequestOptions.hasOwnProperty("qs")) {
+            oMutableRequestOptions.qs = {};
         }
-        oOptions.params[sParamName] = sParamValue;
-    };
+        oMutableRequestOptions.qs["sap-language"] = encodeURIComponent(me._oOptions.lang);
+    }
 
-    fnAddQueryParam(oAxiosReqOptions, "sap-language", that._oOptions.lang);
+    if (this._sCSRFToken) {
+        if (!oMutableRequestOptions.hasOwnProperty("headers")) {
+            oMutableRequestOptions.headers = {};
+        }
+        oMutableRequestOptions.headers["x-csrf-token"] = this._sCSRFToken;
+    }
 
-    const fnAddHeader = (oOptions, sHeaderKey, sHeaderValue) => {
-        if (!sHeaderValue) {
-            return;
+    if (this._sSAPCookie) {
+        if (!oMutableRequestOptions.hasOwnProperty("headers")) {
+            oMutableRequestOptions.headers = {};
         }
+        oMutableRequestOptions.headers["cookie"] = this._sSAPCookie;
+    }
 
-        if (!oOptions.hasOwnProperty("headers")) {
-            oOptions.headers = {};
+    const call = backoff.call(function(oOptions, fnCallback) {
+        axios(Object.assign({}, oOptions, {
+            params: oOptions.qs,
+            data: oOptions.body,
+            responseType: oOptions.encoding === null ? "arraybuffer" : (oOptions.json ? "json" : "text"),
+            responseEncoding: oOptions.encoding || "utf8",
+            validateStatus: function() {
+                return true;
+            }
+        })).then(function(oResponse) {
+            oResponse.statusCode = oResponse.status;
+            oResponse.body = oResponse.data;
+            fnCallback(null, oResponse);
+        }, fnCallback);
+    }, oRequestOptions, function(oError, oResponse) {
+        fnRequestCallback(oError, oResponse);
+    });
+
+    call.retryIf(function(oError, oResponse) {
+        if (oError !== undefined) {
+            me._oLogger.log("Connection error has occurred, retrying (" + call.getNumRetries() + "): " + JSON.stringify(oError));
+            return true;
         }
-        oOptions.headers[sHeaderKey] = sHeaderValue;
-    };
+        return false;
+    });
 
-    fnAddHeader(oAxiosReqOptions, "x-csrf-token", this._sCSRFToken);
-    fnAddHeader(oAxiosReqOptions, "cookie", this._sSAPCookie);
+    call.setStrategy(new backoff.ExponentialStrategy({
+        initialDelay: 500,
+        maxDelay: 5000
+    }));
 
-    rax.attach();
-    oAxiosReqOptions.raxConfig = {
-       retry: 1,
-       retryDelay: 500,
-       onRetryAttempt: (oRaxError) => {
-            const oCfg = rax.getConfig(oRaxError);
-            that._oLogger.log("Connection error has occurred, retrying (" + oCfg.currentRetryAttempt + "): " + JSON.stringify(oRaxError));
-       }
-    };
+    call.failAfter(10);
 
-    oAxiosReqOptions.validateStatus = (status) => {
-        return status < 999; // request must always return a response
-    };
-
-    try {
-        const oResponse = await axios(oAxiosReqOptions);
-        oResponse.statusCode = oResponse.status;
-        oResponse.body = oResponse.data;
-        fnRequestCallback(null, oResponse);
-    } catch (oRequestError) {
-        fnRequestCallback(oRequestError.message + "\n\rError message body: " + oRequestError.response.data, null);
-    }
+    call.start();
 };
 
 module.exports = AdtClient;
```
</details>


## Silent-failure candidates (heuristic)
- **other**: [verified] Session cookie lost: determineCSRFToken keeps this._sSAPCookie = headers['set-cookie'] (an array). request accepted an array header; axios 0.19.2 mergeConfig turns it into an object, sent as 'cookie: [object Object]' (harness). A real SAP backend then rejects CSRF-protected PUT/POST. The developer's join loop was required by axios, not a refactoring.
