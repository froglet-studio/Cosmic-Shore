#!/usr/bin/env node
/* node Tools/Build/fauna_kit/shapeshifter/build.js <out.html> [shapeshifter.json] [swarm.json] [tests.json]
   One self-contained page: page.html with the wire builder, the swarm runtime, the page's code and its data inlined. */
const fs = require('fs'), path = require('path'), d = __dirname;
const out = process.argv[2] || '/tmp/ss/out/shapeshifters.html';
const read = (p) => (p && fs.existsSync(p) ? fs.readFileSync(p, 'utf8') : null);
const ss = read(process.argv[3] || '/tmp/ss/out/shapeshifter.json');
if (!ss) { console.error('no shapeshifter.json: run shapeshifter.py export first'); process.exit(1); }
const sw = read(process.argv[4] || '/tmp/ss/out/swarm.json'), tests = read(process.argv[5] || '/tmp/ss/test/page_bars.json');
const safe = (s) => s.replace(/<\/script/gi, '<\\/script').replace(new RegExp('[' + String.fromCharCode(0x2028, 0x2029) + ']', 'g'), '');
let html = fs.readFileSync(path.join(d, 'page.html'), 'utf8');
const put = (mark, text) => { if (!html.includes(mark)) { console.error('page.html has no ' + mark); process.exit(1); } html = html.split(mark).join(text); };
put('/*WIRE_JS*/', safe(fs.readFileSync(path.join(d, '..', 'ladder', 'wire.js'), 'utf8')));
put('/*SWARM_JS*/', safe(fs.readFileSync(path.join(d, 'swarm_runtime.js'), 'utf8')));
put('/*PAGE_JS*/', safe(['page_core.js', 'page_hero.js', 'page_swarm.js', 'page_rest.js'].map((f) => fs.readFileSync(path.join(d, f), 'utf8')).join('\n')));
put('/*SS_DATA*/null', safe(ss));
put('/*SWARM_DATA*/null', sw ? safe(sw) : 'null');
put('/*TEST_DATA*/null', tests ? safe(tests) : 'null');
fs.writeFileSync(out, html);
console.log(`wrote ${out}: ${(html.length / 1e6).toFixed(2)} MB` + (sw ? ', with the swarm' : ', no swarm.json') + (tests ? ', with page checks' : ', page checks not run'));
