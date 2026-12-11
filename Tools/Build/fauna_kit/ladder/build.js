#!/usr/bin/env node
/* node Tools/Build/fauna_kit/ladder/build.js <out.html> [ladder.json] [colony.json] [nca.json]
   One self-contained page: page.html with wire.js and the data inlined. colony.json and nca.json are optional. */
const fs = require('fs'), path = require('path'), d = __dirname;
const out = process.argv[2] || '/tmp/ladder/out/ladder.html';
const read = (p) => (p && fs.existsSync(p) ? fs.readFileSync(p, 'utf8') : null);
let ladder = read(process.argv[3] || '/tmp/ladder/out/ladder.json');
if (!ladder) { console.error('no ladder.json: run export.py first'); process.exit(1); }
/* the wire-builder parity the test measured, if it has run: the page prints it and never a number of its own */
const par = read('/tmp/ladder/test/parity_result.json'), cho = read('/tmp/ladder/test/choreo_result.json');
/* the outline scores outline.py wrote, if it has run: how unlike every other body each rung's body looks (the page shows them, it never scores) */
const outl = read('/tmp/ladder/out/outline.json');
if (par || cho || outl) { const o = JSON.parse(ladder); if (par) o.parity = JSON.parse(par); if (cho) o.choreo = JSON.parse(cho);
  if (outl) { try { const q = JSON.parse(outl); o.outline = { bar: q.bar, bodies: q.bodies, rows: (q.rows || []).map((r) => ({ key: r.key, all: r.all, near: r.all_near, result: r.result })) }; } catch (e) { /* a half-written file: leave it out */ } }
  ladder = JSON.stringify(o); }
const colony = read(process.argv[4] || '/tmp/ladder/out/colony.json'), nca = read(process.argv[5] || '/tmp/ladder/out/nca.json');
const ncaJs = nca ? read(path.join(d, 'nca', 'nca_runtime.js')) : null;
const safe = (s) => s.replace(/<\/script/gi, '<\\/script').replace(/\u2028|\u2029/g, '');
let html = fs.readFileSync(path.join(d, 'page.html'), 'utf8');
const put = (mark, text) => { if (!html.includes(mark)) { console.error('page.html has no ' + mark); process.exit(1); } html = html.split(mark).join(text); };
put('/*WIRE_JS*/', safe(fs.readFileSync(path.join(d, 'wire.js'), 'utf8')));
put('/*NCA_JS*/', ncaJs ? safe(ncaJs) : '');
put('/*COLONY_JS*/', safe(fs.readFileSync(path.join(d, 'colony_view.js'), 'utf8')));
put('/*LADDER_DATA*/null', safe(ladder));
put('/*COLONY_DATA*/null', colony ? safe(colony) : 'null');
put('/*NCA_DATA*/null', nca ? safe(nca) : 'null');
fs.writeFileSync(out, html);
console.log(`wrote ${out}: ${(html.length / 1e6).toFixed(2)} MB` + (colony ? ', with colonies' : ', no colony.json yet') + (nca ? ', with the learned ladder' : ', no nca.json yet'));
