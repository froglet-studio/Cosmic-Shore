#!/usr/bin/env node
/* ai_look/render.js: open pages in a real browser and write down what it actually showed.

     node Tools/Build/ai_look/render.js --out Logs/AiLook https://www.froglet.games/ https://www.froglet.games/vessels/
     node Tools/Build/ai_look/render.js --out Logs/AiLook --base http://localhost:4000 / /vessels/ /tumult/
     node Tools/Build/ai_look/render.js --out Logs/AiLook ../TumultTTG/dist/TUMULT.html
     node Tools/Build/ai_look/render.js --out Logs/AiLook --click "[data-act=play]" --wait 1500 game.html

   For each page: a desktop and a phone screenshot (the eye review reads them), the style rules that matched something
   on the page (so dead CSS costs nothing), the text a visitor reads, and a few measures the source cannot give (how
   much of the text is centred, which fonts the text is really set in, how many things are moving on a loop).
   Writes <out>/render.json for:  python3 Tools/Build/ai_look/audit.py --rendered <out>/render.json --src <site folder>

   Needs the `playwright` package and its Chromium (not a dependency of this repo: `npm i -g playwright`, or run from a
   project that has it). Nothing is sent anywhere but the pages you name. */
const fs = require('fs');
const path = require('path');
const { pathToFileURL } = require('url');

function args(argv) {
  const a = { out: 'Logs/AiLook', base: '', pages: [], click: [], wait: 800, phone: true, full: true };
  for (let i = 0; i < argv.length; i++) {
    const v = argv[i];
    if (v === '--out') a.out = argv[++i];
    else if (v === '--base') a.base = argv[++i].replace(/\/$/, '');
    else if (v === '--click') a.click.push(argv[++i]);
    else if (v === '--wait') a.wait = +argv[++i];
    else if (v === '--no-phone') a.phone = false;
    else if (v === '--fold') a.full = false;
    else a.pages.push(v);
  }
  return a;
}

// Runs in the page. Plain DOM reads only.
function measure() {
  const used = [];
  let reducedMotionRule = false;
  const walk = (rules, href, at) => {
    for (const r of rules) {
      if (r.type === 1) {
        let n = 0;
        try { n = document.querySelectorAll(r.selectorText.replace(/::?(before|after|placeholder|selection|marker|backdrop|-webkit-[\w-]+)/g, '').replace(/:(hover|focus|focus-visible|focus-within|active|visited|checked|disabled)/g, '') || '*').length; } catch (e) { n = 0; }
        if (n) used.push({ href, selector: r.selectorText, css: r.cssText, at });
      } else if (r.type === 7) {
        used.push({ href, selector: '', css: r.cssText, at });
      } else if (r.cssRules) {
        const cond = (r.conditionText || (r.media && r.media.mediaText) || '');
        if (/prefers-reduced-motion/.test(cond)) reducedMotionRule = true;
        if (r.type === 4 && !window.matchMedia(cond).matches && !/hover|prefers-reduced-motion/.test(cond)) continue;
        walk(r.cssRules, href, at.concat(cond ? ['@media ' + cond] : []));
      }
    }
  };
  for (const sheet of document.styleSheets) {
    let rules;
    try { rules = sheet.cssRules; } catch (e) { continue; } // another site's stylesheet (a font host)
    walk(rules, sheet.href || location.pathname, []);
  }
  const fontChars = {};
  let textChars = 0, centredChars = 0, loopingEls = 0;
  const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (tw.nextNode()) {
    const t = tw.currentNode.nodeValue.replace(/\s+/g, ' ').trim();
    const el = tw.currentNode.parentElement;
    if (!t || !el || /^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE)$/.test(el.tagName)) continue;
    const cs = getComputedStyle(el);
    const box = el.getBoundingClientRect();
    if (cs.visibility === 'hidden' || cs.display === 'none' || !box.width || !box.height) continue;
    textChars += t.length;
    // centred counts when the line is set centred and is more than a button's worth of words
    if (cs.textAlign === 'center' && t.length > 24 && !el.closest('a,button,nav,th,td')) centredChars += t.length;
    const fam = cs.fontFamily.split(',')[0].trim().replace(/^["']|["']$/g, '');
    fontChars[fam] = (fontChars[fam] || 0) + t.length;
  }
  for (const el of document.querySelectorAll('body *')) {
    const cs = getComputedStyle(el);
    if (cs.animationName !== 'none' && cs.animationIterationCount.includes('infinite') && cs.animationPlayState !== 'paused') {
      const b = el.getBoundingClientRect();
      if (b.width && b.height) loopingEls++;
    }
  }
  const clone = document.documentElement.cloneNode(true);
  clone.querySelectorAll('script,style,svg,canvas,noscript,link').forEach((n) => n.remove());
  clone.querySelectorAll('img').forEach((n) => { n.removeAttribute('src'); n.removeAttribute('srcset'); });
  let html = clone.outerHTML.replace(/\sstyle="[^"]{200,}"/g, '');
  if (html.length > 1500000) html = html.slice(0, 1500000);
  return { usedRules: used, reducedMotionRule, text: document.body.innerText, html,
    dom: { textChars, centredChars, fontChars, loopingEls } };
}

(async () => {
  const a = args(process.argv.slice(2));
  if (!a.pages.length) { console.error('render.js: name at least one page (a URL, a path with --base, or an .html file)'); process.exit(2); }
  let chromium;
  try { ({ chromium } = require('playwright')); } catch (e) {
    console.error('render.js: the `playwright` package is not installed here. `npm i -g playwright` (and `npx playwright install chromium`), or audit from source instead.');
    process.exit(2);
  }
  fs.mkdirSync(a.out, { recursive: true });
  const browser = await chromium.launch();
  const out = { made: new Date().toISOString(), pages: [] };
  for (const p of a.pages) {
    const url = /^https?:/.test(p) ? p : a.base ? a.base + (p.startsWith('/') ? p : '/' + p) : pathToFileURL(path.resolve(p)).href;
    const u = new URL(url);
    const name = (u.protocol === 'file:' ? path.basename(u.pathname) : (u.pathname.replace(/^\/|\/$/g, '') || 'home')).replace(/[^\w.-]+/g, '_');
    const page = { url, name, screenshots: [] };
    const views = [['desktop', { width: 1440, height: 900 }, 1]].concat(a.phone ? [['phone', { width: 390, height: 844 }, 2]] : []);
    for (const [label, viewport, scale] of views) {
      const ctx = await browser.newContext({ viewport, deviceScaleFactor: scale, isMobile: label === 'phone', hasTouch: label === 'phone' });
      const tab = await ctx.newPage();
      try {
        await tab.goto(url, { waitUntil: 'load', timeout: 60000 });
        await tab.waitForTimeout(a.wait);
        for (const sel of a.click) { try { await tab.click(sel, { timeout: 3000 }); await tab.waitForTimeout(a.wait); } catch (e) { console.error(`render.js: could not click ${sel} on ${name}`); } }
        // walk the page once so anything that appears on scroll is on screen for the capture
        if (a.full) await tab.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 600) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 60)); } window.scrollTo(0, 0); });
        await tab.waitForTimeout(300);
        if (label === 'desktop') Object.assign(page, await tab.evaluate(measure));
        const fold = path.join(a.out, `${name}-${label}.png`);
        await tab.screenshot({ path: fold });
        page.screenshots.push(fold);
        if (a.full && label === 'desktop') {
          const whole = path.join(a.out, `${name}-${label}-full.jpg`);
          await tab.screenshot({ path: whole, fullPage: true, type: 'jpeg', quality: 70 });
          page.screenshots.push(whole);
        }
      } catch (e) {
        console.error(`render.js: ${name} (${label}): ${String(e.message).split('\n')[0]}`);
      }
      await ctx.close();
    }
    out.pages.push(page);
    console.log(`${name}: ${(page.usedRules || []).length} rules in use, ${(page.dom || {}).textChars || 0} characters of text`);
  }
  await browser.close();
  fs.writeFileSync(path.join(a.out, 'render.json'), JSON.stringify(out));
  console.log(`wrote ${path.join(a.out, 'render.json')}`);
})();
