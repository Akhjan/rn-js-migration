// Behaviour check for request-axios-02 swag-logger.js (axios 1.20.0 = lockfile, request 2.88.2). Setup: npm i axios@1.20.0 request@2.88.2 in a scratch dir, copy a plugin version there as plugin.js, run: node swag_harness.cjs plugin.js
// Calls the plugin's log() against a local server: /ok -> 200, /fail -> 500, /redir -> 302 to /ok.
const http = require('http'); const path = require('path');
const plugin = require(path.resolve(process.argv[2]));
const seen = [];
const server = http.createServer((req, res) => { let b = ''; req.on('data', c => b += c); req.on('end', () => {
  seen.push(`${req.method} ${req.url} ct=${(req.headers['content-type'] || '').split(';')[0]} body=${b.slice(0, 30)}`);
  if (req.url === '/fail') { res.writeHead(500); return res.end('boom'); }
  if (req.url === '/redir') { res.writeHead(302, { location: '/ok' }); return res.end(); }
  res.writeHead(200); res.end('ok'); }); });
server.listen(0, async () => {
  const port = server.address().port; const out = {};
  for (const p of ['ok', 'fail', 'redir']) {
    seen.length = 0; const logs = [];
    plugin.log_url = `http://localhost:${port}/${p}`; plugin.pluginName = 'SwagLogger';
    plugin.log({ log: (m) => logs.push(`${m.type}: ${m.message}`) }, { command: 'Cmd' }, { a: 1 });
    await new Promise(r => setTimeout(r, 400));
    out[p] = { logged: logs, server_saw: [...seen] };
  }
  console.log(JSON.stringify(out)); process.exit(0);
});
