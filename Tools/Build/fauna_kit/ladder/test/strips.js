/* paths: scripts and the kit are found from this file; data, results and pictures live in $LADDER_WORK
   (default /tmp/ladder); three.js r128 is read from $THREE_JS (the page asks a CDN for it). See README.md. */
const __WORK = process.env.LADDER_WORK || '/tmp/ladder', __LAD = require('path').resolve(__dirname, '..'),
  __THREE = process.env.THREE_JS || '/tmp/three/package/build/three.min.js';
/* node /tmp/ladder/test/strips.js [from:kill|feed ...]   nine frames (t = 0.1 ... 0.9) of a step, as shots/strip_<a>_<b>.png */
const { chromium } = require('playwright'); const fs = require('fs'), { execFileSync } = require('child_process');
const SH = (__WORK + '/test/shots/'), TMP = SH + 'tiles/';
const steps = (process.argv.slice(2).length ? process.argv.slice(2) : ['manta:kill', 'manta:feed', 'nettle:kill']).map((s) => s.split(':'));
(async () => { fs.mkdirSync(TMP, { recursive: true });
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await b.newPage({ viewport: { width: 1360, height: 900 }, deviceScaleFactor: 1 }); const errs = []; page.on('pageerror', (e) => errs.push(e.message));
  await page.route('**/*', (r) => { const u = r.request().url(); if (u.startsWith('file:')) return r.continue(); if (u.includes('three.min.js')) return r.fulfill({ contentType: 'application/javascript', body: fs.readFileSync((__THREE)) }); return r.abort(); });
  await page.goto(('file://' + __WORK + '/out/ladder.html')); await page.waitForTimeout(1200); await page.addStyleTag({ content: '.zoom,.key,.stat{display:none!important}' });
  const tank = await page.$('#tank'); const settle = () => page.evaluate(() => { const v = window.__ladder.view; v.spin = false; v.yaw = 0.95; v.pitch = 0.3; v.dist = v.want; for (let c = 0; c < 3; c++) v.at[c] = v.to[c]; });
  for (const [from, act] of steps) { const to = await page.evaluate(([from, act]) => { const L = window.__ladder; L.st.freezeU = undefined; L.showBody(from); L.st.freezeU = 0; act === 'kill' ? L.killPrism() : L.feed(); return L.st.trans.B.key; }, [from, act]); const files = [];
    for (let k = 1; k <= 9; k++) { await page.evaluate((u) => { window.__ladder.st.freezeU = u; }, k / 10); await page.waitForTimeout(160); await settle(); await page.waitForTimeout(260); const f = TMP + `strip_${from}_${to}_${k}.png`; await tank.screenshot({ path: f }); files.push(f); }
    await page.evaluate(() => { const L = window.__ladder; L.st.freezeU = undefined; L.finishTransition(); });
    const out = SH + `strip_${from}_${to}.png`;
    console.log(execFileSync('python3', ['-c', `
import sys
from PIL import Image, ImageDraw
fs = sys.argv[2:]; w, h = 640, 424
img = Image.new('RGB', (3 * w, 3 * h), (6, 11, 20)); d = ImageDraw.Draw(img)
for i, f in enumerate(fs):
    x, y = (i % 3) * w, (i // 3) * h; img.paste(Image.open(f).convert('RGB').resize((w, h), Image.LANCZOS), (x, y)); d.text((x + 8, y + h - 18), 't = 0.%d' % (i + 1), fill=(255, 210, 122))
img.save(sys.argv[1]); print('wrote', sys.argv[1], img.size)`, out, ...files], { encoding: 'utf8' }).trim()); }
  console.log('page errors: ' + errs.length); await b.close(); })();
