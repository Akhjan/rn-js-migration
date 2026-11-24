// Behaviour check for request-axios-02 version-checker.js (axios 1.20.0 = lockfile, request 2.88.2). Setup as for swag_harness.cjs; run: node version_checker_harness.cjs <version-checker file>
// Calls version-checker init() against a local "GitHub releases" server. Scenarios: same version, newer version,
// 404, 200 with a body lacking tag_name, network error. Records logs, whether the plugin disabled itself, the
// User-Agent the server saw, and any unhandled error.
const http = require('http'); const fs = require('fs'); const path = require('path');
const src = fs.readFileSync(process.argv[2], 'utf8');
const scen = { same: [200, '{"tag_name":"v1.0.0"}'], newer: [200, '{"tag_name":"v2.0.0"}'], notfound: [404, 'nope'], badbody: [200, '{}'] };
let unhandled = [];
process.on('unhandledRejection', e => unhandled.push('unhandledRejection: ' + (e && e.message)));
process.on('uncaughtException', e => unhandled.push('uncaughtException: ' + (e && e.message)));
let current = 'same', ua = null;
const server = http.createServer((req, res) => { ua = req.headers['user-agent']; const [s, b] = scen[current]; res.writeHead(s, { 'content-type': 'application/json' }); res.end(b); });
server.listen(0, async () => {
  const port = server.address().port; const out = {};
  global.appVersion = '1.0.0';
  const closed = http.createServer(); await new Promise(r => closed.listen(0, r)); const dead = closed.address().port; closed.close();
  for (const name of [...Object.keys(scen), 'netfail']) {
    current = name === 'netfail' ? 'same' : name; ua = null; unhandled = [];
    const url = name === 'netfail' ? `http://localhost:${dead}/releases/latest` : `http://localhost:${port}/releases/latest`;
    const file = path.join(__dirname, 'vc_variant.js');
    fs.writeFileSync(file, src.replace(/const RELEASES_URL = [^;]+;/, `const RELEASES_URL = '${url}';`));
    delete require.cache[file]; const plugin = require(file);
    const logs = []; const config = { Config: { Plugins: { [plugin.pluginName]: { enabled: true } } } };
    plugin.init({ log: m => { if (m.type !== 'debug') logs.push(`${m.type}: ${m.message.replace(/Go to .*$/, '…').replace(/You can manually.*?(\(|$)/, '… $1')}`); } }, config);
    await new Promise(r => setTimeout(r, 500));
    out[name] = { logged: logs, disabled: config.Config.Plugins[plugin.pluginName].enabled === false, ua, unhandled };
  }
  console.log(JSON.stringify(out)); process.exit(0);
});
