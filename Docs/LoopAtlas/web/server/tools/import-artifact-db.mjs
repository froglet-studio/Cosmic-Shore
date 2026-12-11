#!/usr/bin/env node
// Move the claude.ai map's database into the atlas server (Docs/LoopAtlas/web/PORT.md, step "Move the data").
//
//   node Docs/LoopAtlas/web/server/tools/import-artifact-db.mjs <export.json> --access <views/access.json> \
//        --to https://froglet-atlas.<account>.workers.dev [--dry-run]
//   (ATLAS_STEWARD_SECRET in the environment)
//
// <export.json> is { rows: [{ path: "<collection>/<id>", data }] }: every document of every collection of the map
// artifact (a Claude session writes it with the claude-artifacts connector's db_list, one call per collection:
// notes requests decisions verdicts applied pins passes moves runs tasks taskcomments calls triage taskmeta).
// On claude.ai people are known by their claude.ai ids; on the website by their Froglet account ids. Every `by`,
// every id in a `log`, and a document keyed by a person (passes/<id>, moves/<id>, prefs/<id>) is moved to that
// person's website id from access.json (ids.claude -> ids.froglet). An id with no website id yet stays as it is and
// is listed, so the import can be run again once people have signed in and access.yaml has their ids.
import { readFileSync } from 'node:fs';

const args = process.argv.slice(2);
const file = args.find((a) => !a.startsWith('--') && !['--access', '--to'].includes(args[args.indexOf(a) - 1]));
const opt = (k) => (args.includes(k) ? args[args.indexOf(k) + 1] : null);
if (!file || !opt('--access')) {
  console.error('usage: import-artifact-db.mjs <export.json> --access <access.json> --to <atlas url> [--dry-run]');
  process.exit(2);
}
const access = JSON.parse(readFileSync(opt('--access'), 'utf8'));
const map = new Map();
for (const p of access.people || []) if (p.ids && p.ids.claude && p.ids.froglet) map.set(p.ids.claude, p.ids.froglet);

const unmapped = new Set();
const swap = (id) => {
  if (typeof id !== 'string') return id;
  if (map.has(id)) return map.get(id);
  if (/^u_[A-Za-z0-9]{12,}$/.test(id)) unmapped.add(id);
  return id;
};
/** Every `by` (at any depth) and every person-id value moved to the website's ids. */
function remap(v) {
  if (Array.isArray(v)) return v.map(remap);
  if (!v || typeof v !== 'object') return typeof v === 'string' && map.has(v) ? map.get(v) : v;
  const out = {};
  for (const [k, x] of Object.entries(v)) out[k] = k === 'by' ? swap(x) : remap(x);
  return out;
}
const PERSONAL = new Set(['passes', 'moves', 'prefs']);
const src = JSON.parse(readFileSync(file, 'utf8'));
const rows = (src.rows || []).map(({ path, data }) => {
  const [c, id] = path.split('/');
  return { path: c + '/' + (PERSONAL.has(c) ? swap(id) : id), data: remap(data) };
});

console.log(`${rows.length} documents; ${map.size} people have both ids.`);
if (unmapped.size) console.log(`No website id yet for: ${[...unmapped].join(', ')} (their rows keep the claude.ai id; run again later).`);
if (args.includes('--dry-run')) {
  console.log(JSON.stringify(rows.slice(0, 3), null, 1));
  process.exit(0);
}
const to = opt('--to');
const secret = process.env.ATLAS_STEWARD_SECRET;
if (!to || !secret) {
  console.error('--to and ATLAS_STEWARD_SECRET are needed to import');
  process.exit(2);
}
const res = await fetch(to.replace(/\/$/, '') + '/api/import', {
  method: 'POST',
  headers: { Authorization: 'Bearer ' + secret, 'Content-Type': 'application/json' },
  body: JSON.stringify({ rows }),
});
console.log(res.status, await res.text());
process.exit(res.ok ? 0 : 1);
