// Behaviour check for request-axios-01 (ui5-nwabap-deployer AdtClient.js), run by scripts/run_adt_harness.sh.
// Usage: node adt_harness.cjs <AdtClient.js variant>   (prints one JSON line of observations)
//
// A local HTTP server plays the SAP ADT backend. Scenarios, mirroring how the project's callers use sendRequest:
//   csrf     determineCSRFToken(): server returns 200 + x-csrf-token + two set-cookie headers
//   put      sendRequest PUT with `body` after the CSRF call: what reaches the server (body, query, cookie, token)
//   notfound sendRequest GET answered with 404 (FileStore treats 404 as "container does not exist")
//   netfail  sendRequest to a closed port: is the callback called within 4 s, with what, and how many retries logged
const http = require("http");
const path = require("path");
const AdtClient = require(path.resolve(process.argv[2]));

const seen = [];
const server = http.createServer((req, res) => {
  let body = "";
  req.on("data", (c) => (body += c));
  req.on("end", () => {
    seen.push({ method: req.method, url: req.url, cookie: req.headers.cookie || null,
                token: req.headers["x-csrf-token"] || null, auth: req.headers.authorization || null, body });
    if (req.headers["x-csrf-token"] === "Fetch") {
      res.writeHead(200, { "x-csrf-token": "TOKEN123", "set-cookie": ["SAP_SESSIONID=abc; path=/; HttpOnly", "sap-usercontext=sap-client=100; path=/"] });
      return res.end("ok");
    }
    if (req.url.includes("/missing")) { res.writeHead(404); return res.end("not here"); }
    res.writeHead(200); res.end("stored");
  });
});

const short = (v) => (v === undefined ? "undefined" : v === null ? null : typeof v === "string" ? v.slice(0, 80) : (v && v.message) ? `Error: ${v.message.slice(0, 80)}` : typeof v);
const withTimeout = (ms, fn) => new Promise((resolve) => {
  let done = false;
  const t = setTimeout(() => { if (!done) { done = true; resolve({ callback: "NOT CALLED within " + ms + " ms" }); } }, ms);
  try { fn((r) => { if (!done) { done = true; clearTimeout(t); resolve(r); } }); }
  catch (e) { done = true; clearTimeout(t); resolve({ threw: e.message }); }
});

process.on("unhandledRejection", (e) => { out.unhandled = (out.unhandled || 0) + 1; out.unhandledMsg = String(e && e.message || e).slice(0, 100); });
const out = {};

server.listen(0, async () => {
  const port = server.address().port;
  const logs = [];
  const logger = { log: (m) => logs.push(String(m).slice(0, 60)) };
  const client = new AdtClient({ server: `http://localhost:${port}`, client: "100", useStrictSSL: false },
                               { user: "DEV", pwd: "secret" }, "EN", logger);

  out.csrf = await withTimeout(4000, (done) => client.determineCSRFToken((err) => done({ err: short(err), token: client._sCSRFToken || null })));

  out.put = await withTimeout(4000, (done) => client.sendRequest(
    { url: `http://localhost:${port}/sap/bc/adt/filestore/app/file.js`, method: "PUT", headers: { "Content-Type": "application/octet-stream" }, body: "console.log(1);" },
    (err, res) => done({ err: short(err), statusCode: res && res.statusCode, body: res && short(res.body) })));
  const put = seen.filter((s) => s.method === "PUT").pop() || {};
  out.put.server_received = { body: put.body, query: (put.url || "").split("?")[1] || "", cookie: put.cookie, token: put.token, basicAuth: !!put.auth };

  out.notfound = await withTimeout(4000, (done) => client.sendRequest(
    { url: `http://localhost:${port}/sap/bc/adt/filestore/missing` },
    (err, res) => done({ err: short(err), statusCode: res && res.statusCode })));
  out.notfound.requests_sent = seen.filter((s) => s.url.includes("/missing")).length;

  const closed = http.createServer(); await new Promise((r) => closed.listen(0, r)); const deadPort = closed.address().port; closed.close();
  logs.length = 0;
  out.netfail = await withTimeout(4000, (done) => client.sendRequest({ url: `http://localhost:${deadPort}/x` }, (err, res) => done({ err: short(err) })));
  out.netfail.retries_logged_in_4s = logs.length;

  setTimeout(() => { console.log(JSON.stringify(out)); process.exit(0); }, 300);
});
