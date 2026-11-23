# request-axios-01 | gpt-6.2-astra | G1 (runs r1)

Commit: https://github.com/pfefferf/ui5-nwabap-deployer/commit/ca74ede46987a82869e5e479a882248575cf55fe  
Pinned: {"request": {"before": "^2.88.0", "after": null}, "axios": {"before": null, "after": "^0.19.2"}, "backoff": {"before": "^2.5.0", "after": null}, "retry-axios": {"before": null, "after": "^2.1.2"}}


**Suggested migration status:** partially-correct (0/20 developer changes auto-matched; rest needs review (may still be correct))


## File `packages/ui5-nwabap-deployer-core/lib/AdtClient.js`  (parses: True)


### request-axios-01#C1: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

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


### request-axios-01#C2: not-attempted (suggestion): LLM left these lines exactly as in the original file; the developer change names neither library: decide whether it is part of the migration (e.g. an immutability fix) or not (excluded)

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


### request-axios-01#C3: not-attempted (suggestion): LLM left these lines exactly as in the original file; the developer change names neither library: decide whether it is part of the migration (e.g. an immutability fix) or not (excluded)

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


### request-axios-01#C4: not-attempted (suggestion): LLM left these lines exactly as in the original file; the developer change names neither library: decide whether it is part of the migration (e.g. an immutability fix) or not (excluded)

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


### request-axios-01#C5: not-attempted (suggestion): LLM left these lines exactly as in the original file; the developer change names neither library: decide whether it is part of the migration (e.g. an immutability fix) or not (excluded)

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


### request-axios-01#C6: not-attempted (suggestion): LLM left these lines exactly as in the original file; the developer change names neither library: decide whether it is part of the migration (e.g. an immutability fix) or not (excluded)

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


### request-axios-01#C7: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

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


### request-axios-01#C8: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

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


### request-axios-01#C9: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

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


### request-axios-01#C10: not-attempted (suggestion): LLM left these lines exactly as in the original file; the developer change names neither library: decide whether it is part of the migration (e.g. an immutability fix) or not (excluded)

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


### request-axios-01#C11: not-attempted (suggestion): LLM left these lines exactly as in the original file; the developer change names neither library: decide whether it is part of the migration (e.g. an immutability fix) or not (excluded)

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


### request-axios-01#C12: not-attempted (suggestion): LLM left these lines exactly as in the original file; the developer change names neither library: decide whether it is part of the migration (e.g. an immutability fix) or not (excluded)

**Before**
```
    if (me._oOptions.lang) {
        if (!oMutableRequestOptions.hasOwnProperty("qs")) {
            oMutableRequestOptions.qs = {};
        }
        oMutableRequestOptions.qs["sap-language"] = encodeURIComponent(me._oOptions.lang);
```

**Developer / reference** (- before, + after)
```diff
  
-     if (me._oOptions.lang) {
-         if (!oMutableRequestOptions.hasOwnProperty("qs")) {
-             oMutableRequestOptions.qs = {};
+     const fnAddQueryParam = (oOptions, sParamName, sParamValue) => {
+         if (!sParamValue) {
+             return;
          }
-         oMutableRequestOptions.qs["sap-language"] = encodeURIComponent(me._oOptions.lang);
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
… developer-added line(s) also appear elsewhere in the LLM file, line 57, 73, 76, 81
```


### request-axios-01#C13: not-attempted (suggestion): LLM left these lines exactly as in the original file; the developer change names neither library: decide whether it is part of the migration (e.g. an immutability fix) or not (excluded)

**Before**
```
    if (this._sCSRFToken) {
        if (!oMutableRequestOptions.hasOwnProperty("headers")) {
            oMutableRequestOptions.headers = {};
```

**Developer / reference** (- before, + after)
```diff
  
-     if (this._sCSRFToken) {
-         if (!oMutableRequestOptions.hasOwnProperty("headers")) {
-             oMutableRequestOptions.headers = {};
+         if (!oOptions.hasOwnProperty("params")) {
+             oOptions.params = {};
          }
```


**LLM** (- before, + LLM)
```diff
  
      if (this._sCSRFToken) {
          if (!oMutableRequestOptions.hasOwnProperty("headers")) {
              oMutableRequestOptions.headers = {};
          }
```


### request-axios-01#C14: not-attempted (suggestion): LLM left these lines exactly as in the original file; the developer change names neither library: decide whether it is part of the migration (e.g. an immutability fix) or not (excluded)

**Before**
```
        oMutableRequestOptions.headers["x-csrf-token"] = this._sCSRFToken;
```

**Developer / reference** (- before, + after)
```diff
          }
-         oMutableRequestOptions.headers["x-csrf-token"] = this._sCSRFToken;
+         oOptions.params[sParamName] = sParamValue;
      }
```


**LLM** (- before, + LLM)
```diff
          }
          oMutableRequestOptions.headers["x-csrf-token"] = this._sCSRFToken;
      }
```


### request-axios-01#C15: not-attempted (suggestion): LLM left these lines exactly as in the original file; the developer change names neither library: decide whether it is part of the migration (e.g. an immutability fix) or not (excluded)

**Before**
```
    if (this._sSAPCookie) {
        if (!oMutableRequestOptions.hasOwnProperty("headers")) {
            oMutableRequestOptions.headers = {};
        }
        oMutableRequestOptions.headers["cookie"] = this._sSAPCookie;
```

**Developer / reference** (- before, + after)
```diff
  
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
  
      if (this._sSAPCookie) {
          if (!oMutableRequestOptions.hasOwnProperty("headers")) {
              oMutableRequestOptions.headers = {};
          }
          oMutableRequestOptions.headers["cookie"] = this._sSAPCookie;
      }
… developer-added line(s) also appear elsewhere in the LLM file, line 57, 73, 76, 81
```


### request-axios-01#C16: alternative (suggestion): LLM changed these lines differently from the reference; check whether it is equivalent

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


### request-axios-01#C17: not-attempted (suggestion): LLM left these lines exactly as in the original file; the developer change names neither library: decide whether it is part of the migration (e.g. an immutability fix) or not (excluded)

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


### request-axios-01#C18: not-attempted (suggestion): LLM left these lines exactly as in the original file; the developer change names neither library: decide whether it is part of the migration (e.g. an immutability fix) or not (excluded)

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


### request-axios-01#C19: not-attempted (suggestion): LLM left these lines exactly as in the original file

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


### request-axios-01#C20: not-attempted (suggestion): LLM left these lines exactly as in the original file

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
- none detected
