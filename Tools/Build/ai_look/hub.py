#!/usr/bin/env python3
"""ai_look/hub.py: the AI-look hub, one page that shows the audit instead of making anyone read a long report.

    python3 Tools/Build/ai_look/audit.py ... --json Logs/AiLook/website.json
    python3 Tools/Build/ai_look/audit.py ... --json Logs/AiLook/windrift.json
    python3 Tools/Build/ai_look/hub.py "Website=Logs/AiLook/website.json" "Windrift=Logs/AiLook/windrift.json" \
        --out Logs/AiLook/hub.html

Each target gets a tab: its score, a bar for every area (measured or judged by eye), the page-by-page scores with a
thumbnail of each page, and the findings as rows that open to show why, the fix and the places. Click an area to see
only its findings. The page is self-contained (its data and thumbnails are inside it) and is published as the claude.ai
artifact named in Docs/UI/AI_LOOK_AUDIT.md by the /ai-look skill. Drawn on the Froglet style guide, and it passes its
own audit (`audit.py <hub.html>`).
"""
import argparse
import base64
import io
import json
import os
import sys
from datetime import date

PLACES = 10  # places kept per finding; the full list stays in the Markdown report


def thumb(path, width=360, height=225):
    try:
        from PIL import Image
        im = Image.open(path).convert("RGB")
    except Exception:
        return ""
    w, h = im.size
    crop_h = min(h, int(w * height / width))
    im = im.crop((0, 0, w, crop_h)).resize((width, height))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=62)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def slim(name, r):
    pages = []
    for p in r.get("pages", []):
        shot = next((s for s in p.get("screenshots", []) if s.endswith("-desktop.png")), "")
        pages.append({"page": p["page"], "score": p["score"], "worst": p["worst"],
                      "img": thumb(shot) if shot and os.path.exists(shot) else ""})
    return {
        "name": name, "overall": r["overall"], "band": r["band"], "profile": r["profile"], "mode": r["mode"],
        "sources": r["sources"], "rules": r["rules"], "words": r["words"],
        "areas": [{"name": k, "score": a["score"], "kind": a["kind"], "saw": a.get("saw", ""),
                   "fixes": a.get("fixes", [])} for k, a in r["areas"].items()],
        "not_judged": r.get("not_judged", []),
        "findings": [{"id": f["id"], "area": f["area"], "title": f["title"], "lost": f["lost"], "hits": f["hits"],
                      "why": f["why"], "fix": f["fix"], "note": f["note"],
                      "places": [[p["src"], p["line"], p["text"][:140]] for p in f["places"][:PLACES]],
                      "more": max(0, len(f["places"]) - PLACES)} for f in r["findings"]],
        "pages": pages, "notes": (r.get("eye") or {}).get("notes") or [],
    }


PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI-look hub</title>
<meta name="claude:search" content="Froglet's AI-look hub: a scorecard of how much each Froglet UI reads as generated and unedited. Pick a target, see its score out of 100, a bar for each area, page-by-page scores with thumbnails, and every finding with its fix. Also called the AI authenticity audit or the UI audit dashboard.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Aldrich&family=Chakra+Petch:wght@600&display=swap" rel="stylesheet">
<style>
/* Froglet Deep Sea, one theme by choice. Layout: a left rail with the score and the areas, findings on the right. */
:root {
  color-scheme: dark;
  --ground: #00041F; --deep: #00010A; --surface: #222645; --line: #434C89;
  --text: #E6E9FF; --soft: #9BA1CC; --control: #00D4FF;
  --good: #99FF80; --mid: #FFAE00; --low: #FF4B3A;
  --read: 'Aldrich', 'Trebuchet MS', sans-serif; --press: 'Chakra Petch', 'Trebuchet MS', sans-serif;
}
* { box-sizing: border-box; }
html, body { margin: 0; }
body { background: var(--ground); color: var(--text); font-family: var(--read); font-size: 15px; line-height: 1.5; }
h1, h2, h3, p { margin: 0; }
h1 { font-size: 28px; }
h2 { font-size: 22px; }
h3 { font-size: 18px; }
button { font: inherit; color: inherit; }
.wrap { max-width: 1240px; margin: 0 auto; padding: 24px 16px 64px; display: grid; gap: 24px; }
.top { display: flex; flex-wrap: wrap; gap: 16px; align-items: flex-end; justify-content: space-between; }
.top p { color: var(--soft); max-width: 62ch; }
.cut { clip-path: polygon(14px 0, 100% 0, 100% calc(100% - 14px), calc(100% - 14px) 100%, 0 100%, 0 14px); }
.cut-s { clip-path: polygon(10px 0, 100% 0, 100% calc(100% - 10px), calc(100% - 10px) 100%, 0 100%, 0 10px); }
.tabs { display: flex; flex-wrap: wrap; gap: 8px; }
.tab { font-family: var(--press); font-size: 14px; text-transform: uppercase; background: var(--surface);
  border: 0; padding: 12px 24px; cursor: pointer; transition: background-color 120ms; }
.tab b { font-weight: 600; margin-left: 8px; }
.tab:hover { background: var(--line); }
.tab[aria-selected="true"] { background: var(--control); color: var(--ground); }
.tab:focus-visible, .area:focus-visible, summary:focus-visible { outline: 2px solid var(--control); outline-offset: 2px; }
.grid { display: grid; grid-template-columns: minmax(0, 380px) minmax(0, 1fr); gap: 24px; align-items: start; }
.panel { background: var(--surface); padding: 24px; display: grid; gap: 16px; }
.score { display: flex; align-items: baseline; gap: 12px; }
.score strong { font-size: 96px; line-height: 1; font-weight: 400; font-variant-numeric: tabular-nums; }
.score span { color: var(--soft); }
.band { font-family: var(--press); text-transform: uppercase; font-size: 14px; }
.meta { color: var(--soft); font-size: 12px; }
.areas { display: grid; gap: 8px; }
.area { display: grid; grid-template-columns: minmax(0, 1fr) 48px; gap: 4px 12px; text-align: left; width: 100%;
  background: none; border: 0; border-left: 2px solid transparent; padding: 4px 0 4px 12px; cursor: pointer; }
.area[aria-pressed="true"] { border-left-color: var(--control); }
.area .n { font-variant-numeric: tabular-nums; text-align: right; }
.area small { color: var(--soft); font-size: 12px; }
.bar { grid-column: 1 / -1; height: 8px; background: var(--deep); }
.bar i { display: block; height: 100%; }
.eye .bar i { background-image: repeating-linear-gradient(135deg, transparent 0 4px, var(--deep) 4px 6px); }
.key { display: flex; flex-wrap: wrap; gap: 16px; color: var(--soft); font-size: 12px; }
.key i { display: inline-block; width: 24px; height: 8px; margin-right: 8px; background: var(--soft); }
.key .e i { background-image: repeating-linear-gradient(135deg, transparent 0 4px, var(--deep) 4px 6px); }
.main { display: grid; gap: 24px; min-width: 0; }
.head { display: flex; flex-wrap: wrap; gap: 8px 16px; align-items: baseline; justify-content: space-between; }
.head p { color: var(--soft); }
.pages { display: grid; grid-template-columns: repeat(auto-fill, minmax(168px, 1fr)); gap: 12px; }
.pg { background: var(--surface); display: grid; }
.pg img { display: block; width: 100%; height: auto; }
.pg > div { padding: 8px 12px 12px; display: grid; gap: 4px; }
.pg b { font-weight: 400; display: flex; justify-content: space-between; font-variant-numeric: tabular-nums; }
.pg small { color: var(--soft); font-size: 12px; }
.finds { display: grid; gap: 8px; }
details { background: var(--surface); }
summary { list-style: none; cursor: pointer; padding: 12px 16px; display: grid;
  grid-template-columns: 64px minmax(0, 1fr) minmax(64px, 160px); gap: 4px 16px; align-items: center; }
summary::-webkit-details-marker { display: none; }
summary .lost { font-size: 22px; font-variant-numeric: tabular-nums; }
summary small { color: var(--soft); font-size: 12px; display: block; }
summary .bar { grid-column: auto; }
details[open] summary { border-bottom: 1px solid var(--line); }
.body { padding: 16px; display: grid; gap: 12px; }
.body p { max-width: 70ch; }
.fix { border-left: 2px solid var(--good); padding-left: 12px; }
.fix b { font-family: var(--press); font-size: 12px; text-transform: uppercase; color: var(--good); display: block; }
.places { margin: 0; padding: 0; list-style: none; display: grid; gap: 4px; font-size: 12px; overflow-x: auto; }
.places code { font-family: ui-monospace, Consolas, monospace; color: var(--control); margin-right: 8px; white-space: nowrap; }
.places span { color: var(--soft); }
.eyebox { display: grid; gap: 12px; }
.eyebox ul { margin: 0; padding-left: 16px; display: grid; gap: 4px; }
.note { color: var(--soft); font-size: 12px; max-width: 80ch; }
@media (max-width: 860px) { .grid { grid-template-columns: minmax(0, 1fr); } .score strong { font-size: 64px; } }
@media (prefers-reduced-motion: reduce) { .tab { transition: none; } }
</style>
</head>
<body>
<div class="wrap">
  <header class="top">
    <div>
      <h1>AI-look hub</h1>
      <p>How much each Froglet screen reads as generated and unedited. 100 means no known tell was found. The score counts habits readers notice; it cannot say who made a screen.</p>
    </div>
    <div class="tabs" role="tablist" id="tabs"></div>
  </header>
  <div class="grid">
    <aside class="panel cut" id="rail"></aside>
    <section class="main" id="main"></section>
  </div>
  <p class="note" id="foot"></p>
</div>
<script id="data" type="application/json">__DATA__</script>
<script>
const DATA = JSON.parse(document.getElementById('data').textContent);
const $ = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
const tone = (s) => (s >= 85 ? 'var(--good)' : s >= 70 ? 'var(--control)' : s >= 50 ? 'var(--mid)' : 'var(--low)');
const slug = (s) => s.toLowerCase().replace(/[^a-z0-9]+/g, '-');
let current = 0, areaFilter = null;

function bar(pct, colour) { const b = $('div', 'bar'); const i = $('i'); i.style.width = Math.max(0, Math.min(100, pct)) + '%'; i.style.background = colour; b.append(i); return b; }

function drawTabs() {
  const tabs = document.getElementById('tabs'); tabs.replaceChildren();
  DATA.targets.forEach((t, k) => {
    const b = $('button', 'tab cut-s', t.name); b.type = 'button'; b.setAttribute('role', 'tab'); b.setAttribute('aria-selected', k === current);
    b.append($('b', '', String(t.overall)));
    b.onclick = () => { location.hash = slug(t.name); };
    tabs.append(b);
  });
}

function drawRail(t) {
  const rail = document.getElementById('rail'); rail.replaceChildren();
  const sc = $('div', 'score'); const n = $('strong', '', String(t.overall)); n.style.color = tone(t.overall); sc.append(n, $('span', '', 'out of 100'));
  const band = $('div', 'band', t.band); band.style.color = tone(t.overall);
  const meta = $('div', 'meta', (t.mode === 'browser' ? 'Read from a real browser' : 'Read from source') + ': ' + t.sources + (t.mode === 'browser' ? ' pages, ' : ' files, ') + t.rules + ' style rules, about ' + t.words + ' words.');
  const areas = $('div', 'areas');
  t.areas.forEach((a) => {
    const eye = a.kind !== 'measured';
    const b = $('button', 'area' + (eye ? ' eye' : '')); b.type = 'button'; b.setAttribute('aria-pressed', areaFilter === a.name);
    const label = $('span', '', a.name); label.append($('small', '', eye ? '  judged by eye' : ''));
    b.append(label, $('span', 'n', String(a.score)), bar(a.score, tone(a.score)));
    b.onclick = () => { areaFilter = areaFilter === a.name ? null : a.name; draw(); };
    areas.append(b);
  });
  t.not_judged.forEach((name) => { const d = $('div', 'area'); const l = $('span', '', name); l.append($('small', '', '  not judged yet')); d.append(l, $('span', 'n', '-'), bar(0, 'var(--line)')); areas.append(d); });
  const key = $('div', 'key'); const k1 = $('span'); k1.append($('i'), 'measured'); const k2 = $('span', 'e'); k2.append($('i'), 'judged by eye'); key.append(k1, k2);
  rail.append(sc, band, meta, $('h3', '', 'Areas'), areas, key, $('div', 'meta', 'Choose an area to see only its findings.'));
}

function drawMain(t) {
  const main = document.getElementById('main'); main.replaceChildren();
  if (t.pages.length) {
    const sec = $('div', 'main'); const head = $('div', 'head'); head.append($('h2', '', 'Page by page'), $('p', '', 'Worst first'));
    const grid = $('div', 'pages');
    t.pages.forEach((p) => {
      const c = $('div', 'pg cut-s');
      if (p.img) { const im = $('img'); im.src = p.img; im.alt = 'The ' + p.page + ' page'; im.width = 360; im.height = 225; c.append(im); }
      const d = $('div'); const b = $('b'); const s = $('span', '', String(p.score)); s.style.color = tone(p.score); b.append($('span', '', p.page), s);
      d.append(b, bar(p.score, tone(p.score)), $('small', '', p.worst.join(', '))); c.append(d); grid.append(c);
    });
    sec.append(head, grid); main.append(sec);
  }
  const eyes = t.areas.filter((a) => a.kind !== 'measured' && (!areaFilter || areaFilter === a.name));
  const list = t.findings.filter((f) => !areaFilter || f.area === areaFilter);
  const head = $('div', 'head'); head.append($('h2', '', areaFilter ? areaFilter : 'What to fix first'), $('p', '', list.length + ' findings, costliest first. Open one for the fix and the places.'));
  const finds = $('div', 'finds');
  const top = Math.max(1, ...t.findings.map((f) => f.lost));
  list.forEach((f) => {
    const d = $('details', 'cut-s'); const s = $('summary');
    const mid = $('div'); mid.append($('span', '', f.title), $('small', '', f.area + ' · ' + f.hits + ' found'));
    s.append($('span', 'lost', '-' + f.lost), mid, bar(100 * f.lost / top, 'var(--low)'));
    const body = $('div', 'body'); body.append($('p', '', f.why + (f.note ? ' ' + f.note : '')));
    const fix = $('p', 'fix'); fix.append($('b', '', 'Fix'), f.fix); body.append(fix);
    if (f.places.length) {
      const ul = $('ul', 'places');
      f.places.forEach((p) => { const li = $('li'); li.append($('code', '', p[0] + (p[1] ? ':' + p[1] : '')), $('span', '', p[2])); ul.append(li); });
      if (f.more) ul.append($('li', '', 'and ' + f.more + ' more in the full report'));
      body.append(ul);
    }
    d.append(s, body); finds.append(d);
  });
  const block = $('div', 'main'); block.append(head, finds); main.append(block);
  if (eyes.length) {
    const sec = $('div', 'main'); sec.append($('h2', '', 'Seen by eye'));
    eyes.forEach((a) => {
      const p = $('div', 'panel cut-s eyebox'); const h = $('h3'); const n = $('span', '', '  ' + a.score); n.style.color = tone(a.score); h.append(a.name, n);
      p.append(h, $('p', '', a.saw)); const ul = $('ul'); a.fixes.forEach((x) => ul.append($('li', '', x))); p.append(ul); sec.append(p);
    });
    main.append(sec);
  }
  if (!list.length && !eyes.length) main.append($('p', 'note', 'Nothing found in this area.'));
  document.getElementById('foot').textContent = (t.notes.length ? t.notes.join(' ') + ' ' : '') + 'Made ' + DATA.made + ' by Tools/Build/ai_look in Cosmic Shore. Run /ai-look in a Claude session for a fresh score.';
}

function draw() { const t = DATA.targets[current]; drawTabs(); drawRail(t); drawMain(t); }
function route() { const k = DATA.targets.findIndex((t) => slug(t.name) === location.hash.slice(1)); current = k < 0 ? 0 : k; areaFilter = null; draw(); }
window.addEventListener('hashchange', route);
route();
</script>
</body>
</html>
"""


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build the AI-look hub page from audit JSON reports.")
    ap.add_argument("targets", nargs="+", help='"Name=report.json", one per target, in tab order')
    ap.add_argument("--out", default="Logs/AiLook/hub.html")
    a = ap.parse_args(argv)
    targets = []
    for t in a.targets:
        if "=" not in t:
            ap.error(f'"{t}" is not Name=report.json')
        name, path = t.split("=", 1)
        with open(path, encoding="utf-8") as fh:
            targets.append(slim(name, json.load(fh)))
    data = json.dumps({"made": date.today().isoformat(), "targets": targets}, ensure_ascii=False).replace("</", "<\\/")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as fh:
        fh.write(PAGE.replace("__DATA__", data))
    print(f"hub: {a.out} ({os.path.getsize(a.out) // 1024} KB, {len(targets)} targets)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
