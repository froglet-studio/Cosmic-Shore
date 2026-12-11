// Renders each hull's Squads flipbook from its own model (Docs/MENU_REDESIGN_B.md section 248.3).
//   cd Tools/Build/ark_squad_flipbooks && npm pack three@0.160.0 && tar xzf three-0.160.0.tgz   (once; ignored by git)
//   node flip.js fleet.json [names...]   -> out/<Name>_hull.png, out/<Name>_domain.png  (about 3 s a hull, software GL)
// then: python3 Tools/Build/author_ark_squad_flipbooks.py --from Tools/Build/ark_squad_flipbooks/out
const {chromium} = require('playwright'); const fs = require('fs'), path = require('path');
const spec = JSON.parse(fs.readFileSync(process.argv[2]));
const only = process.argv.slice(3);
(async () => {
  const b = await chromium.launch({args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const p = await b.newPage(); p.on('pageerror', e => console.log('ERR', e.message));
  const REPO = path.join(__dirname, '..', '..', '..');
  await p.route('http://local/**', r => { const u = decodeURIComponent(new URL(r.request().url()).pathname);
    const m = u.match(/^\/models\/(.+)\.fbx$/);
    const f = m ? path.join(REPO, spec[m[1]].model) : path.join(__dirname, u);
    r.fulfill({body: fs.readFileSync(f), contentType: f.endsWith('.js') ? 'text/javascript' : f.endsWith('.html') ? 'text/html' : 'application/octet-stream'}); });
  await p.goto('http://local/flip.html'); await p.waitForFunction(() => window.ready);
  fs.mkdirSync(path.join(__dirname, 'out'), {recursive: true});
  for (const [name, o] of Object.entries(spec)) {
    if (only.length && !only.includes(name)) continue;
    const t = Date.now();
    try {
      const r = await p.evaluate(([u, o]) => flip(u, o), ['models/' + name + '.fbx', o]);
      for (const k of ['hull', 'dom']) fs.writeFileSync(path.join(__dirname, 'out', `${name}_${k === 'dom' ? 'domain' : 'hull'}.png`), Buffer.from(r[k].split(',')[1], 'base64'));
      console.log(name, r.frames, 'frames', ((Date.now() - t) / 1000).toFixed(1) + 's', 'morphs', r.morphs.join(','));
    } catch (e) { console.log(name, 'FAIL', e.message.slice(0, 300)); }
  }
  await b.close();
})();
