// Syntax check with @babel/parser. Usage: node scripts/parse_check.mjs file1 file2 ...
// Prints JSON {path: {ok: bool, error: string|null}}. .ts/.tsx use the typescript plugin; .js/.jsx use jsx.
import { readFileSync } from 'node:fs';
import { parse } from '@babel/parser';

const out = {};
for (const path of process.argv.slice(2)) {
  const ext = path.split('.').pop();
  const plugins = ext === 'ts' ? ['typescript'] : ext === 'tsx' ? ['typescript', 'jsx'] : ['jsx'];
  try {
    parse(readFileSync(path, 'utf8'), { sourceType: 'unambiguous', plugins, errorRecovery: false });
    out[path] = { ok: true, error: null };
  } catch (e) {
    out[path] = { ok: false, error: `${e.message}` };
  }
}
process.stdout.write(JSON.stringify(out));
