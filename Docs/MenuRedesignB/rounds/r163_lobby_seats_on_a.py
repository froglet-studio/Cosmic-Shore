#!/usr/bin/env python3
"""Rev 163 - the lobby built on Rev 162 A: six seat and domain pickers, each for an arcade and an arena card.
Usage: python3 r163_lobby_seats_on_a.py <root> [REV]; writes R<REV>*.dc.html into <root>/project."""
import json, sys, pathlib

ROOT = pathlib.Path(sys.argv[1]) / "project"
REV = sys.argv[2] if len(sys.argv) > 2 else "163"
BOARD = pathlib.Path(__file__).resolve().parent.parent / "board"

src = (BOARD / "R128E.dc.html").read_text()
a = src.index('<img src="/_blob/145c7a945d8bf11923546f179c70f11b"')
FRAME = src[a:src.index('</nav>', a) + len('</nav>')]

B = lambda h: "/_blob/" + h
PILOTS = [("Zeko Mirethorn", "fe1892ef44f9673f76673254239bfdbc"), ("Haradek Anchorkeel", "c6318b978c38aa46362f4e2fb76f81e1"),
          ("Rosh Rusthook", "5bdd6be749a0289b2377c8f42df4aaec"), ("Jorin Gullwing", "74e77ae905dbccda70d65c9099a435c1"),
          ("Ekora Hollowbrook", "a28bb54c507ad51ccc21465ecfc62100"), ("Obelo Stormstone", "dc0cc6561a522a6d1462a8b30aadcd32")]
PILOTS = [{"name": n, "short": n.split()[0], "src": B(h)} for n, h in PILOTS]
HUMANS = [{"name": "Kestrel", "src": B("6234ddf544446ce2d9819ab2c4b3fe2f")},
          {"name": "Marlo", "src": B("33c92039cd60a8bdc4631a11cb3ddaa0")}]
# hull icons (Arena window board) for the vessel picker
VESSELS = [("Squirrel", "d761675724a87ab7c002c5248cd0c403"), ("Sparrow", "32d03160f5c9f1eb982f28c158874e4e"),
           ("Dolphin", "d05ad89614c51dfeefe0624b9a431df2"), ("Manta", "f70b38ac8eda05fd84a2ff8380b6d31e"),
           ("Rhino", "05015b0300fbdf0cd63ca5a8067c9009"), ("Serpent", "a5b0f21d2c0357ec7466eb9c7ce381d9"),
           ("Urchin", "f7b5feac4d6e22dec64ac6d09ba81918")]
VESSELS = [{"name": n, "src": B(h)} for n, h in VESSELS]
DOM = {"Jade": "#00D4FF", "Ruby": "#A600FF", "Gold": "#FFAE00"}

MODES = {
    "arcade": {"label": "Arcade", "name": "Skim Race", "art": B("928c728906e8d6e52f4b6f334c58c749"),
               "desc": "Find the fastest path to the crystal by skimming trails.",
               "sub": "Squirrel · lowest time wins · 1 - 4 pilots · two teams",
               "domains": ["Jade", "Ruby"], "pickVessel": False, "max": 4,
               "seats": [{"k": "you", "h": 0, "dom": "Jade", "v": 0}, {"k": "friend", "h": 1, "dom": "Ruby", "v": 0, "ready": 1},
                         {"k": "ai", "p": 0, "d": 1, "dom": "Jade", "v": 0}, {"k": "open", "dom": "Ruby", "v": 0}]},
    "arena": {"label": "Arena", "name": "Regatta", "art": B("f80e5814d9109aa8b0c6fe15b0a6c6e8"),
              "desc": "Every hull, one circuit, three laps.",
              "sub": "Any vessel · first across the line · 2 - 9 pilots · up to three teams",
              "domains": ["Jade", "Ruby", "Gold"], "pickVessel": True, "max": 9,
              "seats": [{"k": "you", "h": 0, "dom": "Jade", "v": 0}, {"k": "friend", "h": 1, "dom": "Ruby", "v": 1, "ready": 1},
                        {"k": "ai", "p": 0, "d": 1, "dom": "Jade", "v": 2}, {"k": "ai", "p": 1, "d": 2, "dom": "Ruby", "v": 4},
                        {"k": "ai", "p": 2, "d": 1, "dom": "Gold", "v": 3}, {"k": "open", "dom": "Gold", "v": 5}]},
}

HELMET = """<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin="anonymous">
<link href="https://fonts.googleapis.com/css2?family=Aldrich&amp;family=Chakra+Petch:wght@500;600;700&amp;display=swap" rel="stylesheet">
<style>
body{margin:0;background:#00010A}
.abs{position:absolute}
.lab{font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:14px;letter-spacing:.16em;text-transform:uppercase;color:#747BAD}
.cap{font-family:'Chakra Petch',sans-serif;font-weight:600;letter-spacing:.12em;text-transform:uppercase}
.num{font-variant-numeric:tabular-nums}
.sl{clip-path:polygon(14px 0,100% 0,100% calc(100% - 14px),calc(100% - 14px) 100%,0 100%,0 14px)}
.oct{clip-path:polygon(29% 0,71% 0,100% 29%,100% 71%,71% 100%,29% 100%,0 71%,0 29%)}
.kc{display:inline-flex;align-items:center;justify-content:center;min-width:28px;height:24px;padding:0 6px;box-sizing:border-box;border:1px solid #434C89;font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:14px;color:#E6E9FF}
.btn{box-sizing:border-box;display:inline-flex;align-items:center;justify-content:center;gap:12px;height:56px;padding:0 26px;white-space:nowrap;border:0;cursor:pointer;font-family:'Chakra Petch',sans-serif;font-weight:700;font-size:18px;letter-spacing:.14em;text-transform:uppercase;clip-path:polygon(10px 0,100% 0,100% calc(100% - 10px),calc(100% - 10px) 100%,0 100%,0 10px)}
.btn.sm{height:34px;padding:0 14px;font-size:13px}
.commit{background:#A600FF;color:#FFFFFF}
.def{background:rgba(0,4,31,.78);color:#E6E9FF;box-shadow:inset 0 0 0 1px #747BAD}
.btn .kc{border-color:currentColor;color:inherit;height:20px;min-width:22px;font-size:12px}
.pick{background:none;border:0;padding:0;margin:0;cursor:pointer;color:inherit;font:inherit;text-align:left}
.btn:focus-visible,.pick:focus-visible{outline:2px solid #00D4FF;outline-offset:3px}
.panel{background:rgba(0,4,31,.95)}
.ell{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.plate{box-sizing:border-box;height:34px;padding:0 12px;display:inline-flex;align-items:center;justify-content:center;gap:8px;font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:13px;letter-spacing:.1em;text-transform:uppercase;clip-path:polygon(8px 0,100% 0,100% calc(100% - 8px),calc(100% - 8px) 100%,0 100%,0 8px)}
.face{object-fit:cover;object-position:50% 28%}
.rise{animation:rise .32s cubic-bezier(.22,1,.36,1)}
@keyframes rise{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}
.mv{transition:left .3s cubic-bezier(.22,1,.36,1),top .3s cubic-bezier(.22,1,.36,1)}
</style>
</helmet>"""

LOGIC = r"""
class Component extends DCLogic {
  constructor(props) {
    super(props);
    this.state = { seats: JSON.parse(JSON.stringify(D.M.seats)), sel: 2, inten: 1, started: 0, fan: 0 };
  }
  freePilot() {
    const used = this.state.seats.filter(s => s.k === 'ai').map(s => s.p);
    for (let p = 0; p < D.PILOTS.length; p++) if (used.indexOf(p) < 0) return p;
    return 0;
  }
  put(seats, extra) { this.setState(Object.assign({ seats: seats, started: 0 }, extra || {})); }
  patch(i, ch, extra) { this.put(this.state.seats.map((s, j) => (j === i ? Object.assign({}, s, ch) : s)), extra); }
  press(i) {
    const s = this.state.seats[i];
    if (s.k === 'open') this.patch(i, { k: 'ai', p: this.freePilot(), d: 1 }, { sel: i, fan: 0 });
    else this.setState({ sel: i, started: 0, fan: i === this.state.sel ? 1 - this.state.fan : 0 });
  }
  addTo(dom) {
    const i = this.state.seats.findIndex(s => s.k === 'open');
    if (i < 0) return;
    this.patch(i, { k: 'ai', p: this.freePilot(), d: 1, dom: dom }, { sel: i });
  }
  remove(i) { this.patch(i, { k: 'open' }, { sel: 0, fan: 0 }); }
  diff(d) { const i = this.state.sel; if (this.state.seats[i].k === 'ai') this.patch(i, { d: d }); }
  pilot(p) { const i = this.state.sel; if (this.state.seats[i].k === 'ai') this.patch(i, { p: p }); }
  vessel(v) { const i = this.state.sel; if (this.state.seats[i].k !== 'friend') this.patch(i, { v: v }); }
  dom(t) { const i = this.state.sel; if (this.state.seats[i].k !== 'friend') this.patch(i, { dom: t }, { fan: 0 }); }
  preset(k) {
    const ds = D.M.domains;
    let n = 0;
    const seats = this.state.seats.map(s => {
      let dom = s.dom;
      if (k === 0) dom = ds[(n++) % ds.length];
      if (k === 1) dom = s.k === 'ai' || s.k === 'open' ? ds[1] : ds[0];
      if (k === 2) dom = s.k === 'friend' ? ds[1] : (s.k === 'you' ? ds[0] : ds[(n++) % ds.length]);
      return s.k === 'friend' && k !== 1 ? s : Object.assign({}, s, { dom: dom });
    });
    this.put(seats, { preset: k });
  }
  inten(n) { this.setState({ inten: n, started: 0 }); }
  start() { this.setState({ started: 1 }); }
  renderVals() {
    const st = this.state, L = D.L, M = D.M;
    const seats = st.seats.map((s, i) => {
      const on = i === st.sel, col = D.DOM[s.dom];
      const ai = s.k === 'ai', open = s.k === 'open', human = !ai && !open;
      let name = '', role = '', src = '';
      if (human) { name = D.HUMANS[s.h].name; src = D.HUMANS[s.h].src; role = s.k === 'you' ? 'You · Host' : (s.ready ? 'Ready' : 'Choosing'); }
      if (ai) { name = D.PILOTS[s.p].name; src = D.PILOTS[s.p].src; role = 'AI · ' + D.DIFF[s.d]; }
      if (open) { name = 'Open'; role = 'Add an AI'; }
      const v = D.VESSELS[s.v];
      const pos = (L.pos && L.pos[i]) || [0, 0];
      const chips = M.domains.map(t => ({ name: t, col: D.DOM[t], fill: t === s.dom ? D.DOM[t] : 'rgba(0,0,0,0)',
        press: () => { this.setState({ sel: i }); if (s.k !== 'friend') this.patch(i, { dom: t }, { sel: i }); } }));
      return { i: i, name: name, short: name.split(' ')[0], role: role, src: src, dom: s.dom, col: col,
        glow: col + '55', pool: col + '40', ai: ai, open: open, human: human, filled: !open, removable: ai,
        on: on, ring: on ? '#00D4FF' : 'rgba(0,0,0,0)', edge: on ? '#00D4FF' : (open ? '#434C89' : '#222645'),
        lift: on ? '-6px' : '0px', dim: open ? '0.5' : '1', vName: v.name, vSrc: v.src,
        showV: M.pickVessel && !open, x: pos[0] + 'px', y: pos[1] + 'px', chips: chips,
        seatNo: 'Seat ' + (i + 1), press: () => this.press(i), remove: () => this.remove(i) };
    });
    const cur = st.seats[st.sel], cv = seats[st.sel];
    const isAi = cur.k === 'ai';
    const plate = on => ({ bg: on ? 'rgba(0,212,255,.16)' : 'rgba(0,4,31,.78)', edge: on ? '#00D4FF' : '#434C89', text: on ? '#E6E9FF' : '#747BAD' });
    const pilots = D.PILOTS.map((p, j) => {
      const on = isAi && cur.p === j;
      const taken = st.seats.some((s, k) => k !== st.sel && s.k === 'ai' && s.p === j);
      return { name: p.name, short: p.short, src: p.src, edge: on ? '#00D4FF' : '#222645', op: taken ? '0.35' : '1',
        text: on ? '#E6E9FF' : '#747BAD', press: () => this.pilot(j) };
    });
    const vessels = D.VESSELS.map((v, j) => Object.assign({ name: v.name, src: v.src, press: () => this.vessel(j) }, plate(cur.v === j)));
    const diffs = D.DIFF.map((n, j) => Object.assign({ name: n, press: () => this.diff(j) }, plate(isAi && cur.d === j)));
    const domains = M.domains.map((t, j) => {
      const on = cur.dom === t;
      const members = seats.filter(s => s.dom === t);
      const filled = members.filter(s => !s.open).length;
      const b = (L.bases && L.bases[j]) || [0, 0];
      return { name: t, col: D.DOM[t], glow: D.DOM[t] + '55', tint: D.DOM[t] + (on ? '33' : '14'),
        edge: on ? D.DOM[t] : '#434C89', text: on ? '#E6E9FF' : '#C9CDEA', fill: on ? D.DOM[t] : 'rgba(0,0,0,0)',
        count: filled, countLabel: filled + (filled === 1 ? ' pilot' : ' pilots'), members: members,
        bx: b[0] + 'px', by: b[1] + 'px', on: on,
        press: () => this.dom(t), add: () => this.addTo(t) };
    });
    const presets = D.PRESETS.map((n, j) => Object.assign({ name: n, press: () => this.preset(j) }, plate(st.preset === j)));
    const pips = [0, 1, 2, 3].map(n => ({ n: String(n + 1), lit: n <= st.inten ? '#E6E9FF' : '#222645',
      text: n === st.inten ? '#E6E9FF' : '#747BAD', op: n > 2 ? '0.4' : '1', press: () => (n > 2 ? null : this.inten(n)) }));
    const open = st.seats.filter(s => s.k === 'open').length;
    const filled = st.seats.length - open;
    const vs = M.domains.map(t => st.seats.filter(s => s.dom === t && s.k !== 'open').length).join(' v ');
    let line = D.W.ready;
    if (st.started) line = D.W.launching;
    else if (open) line = open + D.W.open;
    // the domain fan sits under the pressed seat (A3)
    const fan = M.domains.map((t, j) => Object.assign({ name: t, col: D.DOM[t], press: () => this.dom(t) }, plate(cur.dom === t)));
    return {
      seats: seats, pilots: pilots, vessels: vessels, diffs: diffs, domains: domains, presets: presets, pips: pips, fan: fan,
      card: { isAi: isAi, isYou: cur.k === 'you', isFriend: cur.k === 'friend', canDom: cur.k !== 'friend',
        name: cv.name, role: cv.role, src: cv.src, col: cv.col, dom: cur.dom, seatNo: cv.seatNo, vName: cv.vName,
        pickVessel: M.pickVessel, remove: () => this.remove(st.sel), x: cv.x, fanOpen: st.fan === 1 && cur.k !== 'friend' },
      count: { filled: filled + ' of ' + M.max, vs: vs },
      inten: { next: D.W.next }, line: line, start: () => this.start(),
      startLabel: st.started ? D.W.launchingBtn : D.W.startBtn
    };
  }
}
"""

W = {"ready": "Marlo is ready. Every seat is set.", "launching": "Launching...", "open": " open: it stays empty unless you add an AI",
     "next": "3 and 4 open when you win at 2", "launchingBtn": "Launching", "startBtn": "Start"}
PRESETS = ["Even teams", "Friends vs AI", "Me and the AI vs friends"]


def page(title, body, mode, L, w=1920, h=1080, logic=True):
    if logic:
        M = MODES[mode]
        data = {"PILOTS": PILOTS, "HUMANS": HUMANS, "VESSELS": VESSELS, "DOM": DOM, "DIFF": ["Easy", "Medium", "Hard", "Legendary"],
                "PRESETS": PRESETS, "W": W, "L": L, "M": {k: M[k] for k in ("domains", "pickVessel", "max", "seats")}}
        js = "const D = " + json.dumps(data) + ";\n" + LOGIC
    else:
        js = "class Component extends DCLogic {\nrenderVals() { return {}; }\n}\n"
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
{HELMET}
<div style="width: {w}px; height: {h}px; position: relative; overflow: hidden; background: #00041F; color: #E6E9FF; font-family: 'Aldrich', 'Chakra Petch', sans-serif">
{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
{js}</script>
</body>
</html>
"""
    return html.replace('hint-yes', 'hint-placeholder-val="{{ true }}"')


# ---------------------------------------------------------------- the A shell every option keeps
PX, PW = 1230, 620          # the right panel
IX = PX + 32                # inner left
IW = PW - 64                # inner width


def shell(mode, inner):
    M = MODES[mode]
    return (FRAME +
            f'<div class="lab abs" style="left:70px;top:112px">{M["label"]}</div><div class="abs" style="left:70px;top:134px;font-size:46px">{M["name"]}</div>'
            '<button class="btn sm def abs" type="button" style="right:70px;top:128px;height:40px"><span class="kc">B</span>Back</button>'
            f'<div class="abs sl" style="left:70px;top:200px;width:1100px;height:620px;background:#434C89;padding:1px;box-sizing:border-box"><div class="sl" style="position:relative;width:100%;height:100%;overflow:hidden;background:#00010A">'
            f'<img src="{M["art"]}" alt="{M["name"]}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">'
            '<div class="abs" style="left:20px;bottom:18px;display:flex;align-items:center;gap:12px"><span class="btn sm def" style="pointer-events:none"><span class="kc">Y</span>Fly</span><span style="font-size:15px;color:#C9CDEA">or double-tap the picture</span></div></div></div>'
            f'<div class="abs" style="left:70px;top:850px;width:1100px"><div style="font-size:24px">{M["desc"]}</div><div style="font-size:16px;color:#747BAD;margin-top:8px">{M["sub"]}</div></div>'
            f'<div class="abs sl" style="left:{PX}px;top:200px;width:{PW}px;height:690px;background:#434C89;padding:1px;box-sizing:border-box"><div class="sl panel" style="width:100%;height:100%"></div></div>'
            # intensity: numbers, never Roman numerals
            f'<div class="abs" style="left:{IX}px;top:224px;width:{IW}px;display:flex;align-items:center;gap:12px"><span class="lab" style="width:110px">Intensity</span><span class="kc">LB</span>'
            '<sc-for list="{{pips}}" as="p" hint-placeholder-count="4"><button class="pick" type="button" onClick="{{p.press}}" aria-label="Intensity {{p.n}}" style="width:40px;height:34px;display:flex;flex-direction:column;align-items:center;gap:4px;opacity:{{p.op}}"><span class="num" style="font-size:16px;color:{{p.text}}">{{p.n}}</span><span style="width:32px;height:4px;background:{{p.lit}}"></span></button></sc-for>'
            '<span class="kc">RB</span></div>'
            f'<div class="abs" style="left:{IX}px;top:274px;width:{IW}px;height:1px;background:#222645"></div>'
            + inner +
            f'<div class="abs" style="left:{PX}px;top:904px;width:{PW}px;font-size:15px;color:#747BAD;text-align:center">{{{{line}}}}</div>'
            f'<button class="btn commit abs" type="button" onClick="{{{{start}}}}" style="left:{PX}px;top:932px;width:{PW}px;height:64px;font-size:22px;letter-spacing:.3em"><span class="kc">A</span>{{{{startLabel}}}}</button>')


def pilots_head(y=292, right="{{count.filled}} · {{count.vs}}"):
    return (f'<div class="lab abs" style="left:{IX}px;top:{y}px">Pilots</div>'
            f'<div class="abs num" style="left:{IX + IW - 260}px;top:{y}px;width:260px;text-align:right;font-size:14px;color:#747BAD">{right}</div>')


def lineup(mode, top, h=None, extra_pool=""):
    """Pedestals as in Rev 162 A, scaled to the seat count (four for arcade, six for arena)."""
    n = len(MODES[mode]["seats"])
    h = h or (200 if n <= 4 else 160)
    sw = IW // n
    face = 88 if n <= 4 else 62
    fx = (sw - face) // 2
    ny = face + 46
    return (
        f'<div class="abs" style="left:{IX}px;top:{top}px;width:{IW}px;height:{h}px">'
        '<sc-for list="{{seats}}" as="s" hint-placeholder-count="4">'
        f'<div class="abs" style="left:{{{{s.x}}}};top:0;width:{sw}px;height:{h}px;transform:translateY({{{{s.lift}}}});transition:transform .2s">'
        f'<button class="pick abs" type="button" onClick="{{{{s.press}}}}" aria-label="{{{{s.seatNo}}}}" style="inset:0"></button>'
        f'<span class="abs" style="left:{fx - 10}px;top:{face + 8}px;width:{face + 20}px;height:{face // 3}px;border-radius:50%;background:radial-gradient(ellipse,{{{{s.pool}}}},rgba(0,0,0,0) 70%);box-shadow:inset 0 0 0 2px {{{{s.col}}}};opacity:{{{{s.dim}}}};pointer-events:none"></span>'
        f'<sc-if value="{{{{s.filled}}}}" hint-yes><span class="oct abs" style="left:{fx}px;top:4px;width:{face}px;height:{face}px;padding:2px;background:{{{{s.ring}}}};pointer-events:none"><img class="oct face" src="{{{{s.src}}}}" alt="" style="width:{face}px;height:{face}px;display:block"></span></sc-if>'
        f'<sc-if value="{{{{s.open}}}}" hint-yes><span class="oct abs" style="left:{fx}px;top:4px;width:{face}px;height:{face}px;background:{{{{s.edge}}}};pointer-events:none"><span class="oct abs" style="left:2px;top:2px;width:{face - 4}px;height:{face - 4}px;background:#00041F;display:flex;align-items:center;justify-content:center"><svg width="26" height="26" viewBox="0 0 26 26" aria-hidden="true"><path d="M13 3v20M3 13h20" stroke="#E6E9FF" stroke-width="2"/></svg></span></span></sc-if>'
        f'<sc-if value="{{{{s.showV}}}}" hint-yes><img class="abs" src="{{{{s.vSrc}}}}" alt="{{{{s.vName}}}}" style="left:{fx + face - 22}px;top:{face - 18}px;width:28px;height:28px;object-fit:contain;pointer-events:none"></sc-if>'
        f'<div class="abs ell" style="left:0;top:{ny}px;width:{sw}px;text-align:center;font-size:{17 if n <= 4 else 15}px;pointer-events:none">{{{{s.short}}}}</div>'
        f'<div class="cap abs ell" style="left:0;top:{ny + 24}px;width:{sw}px;text-align:center;font-size:11px;color:#747BAD;pointer-events:none">{{{{s.role}}}}</div>'
        '</div></sc-for>' + extra_pool + '</div>'), sw, h


def faces(size=44, gap=8):
    return (f'<div style="display:flex;gap:{gap}px"><sc-for list="{{{{pilots}}}}" as="f" hint-placeholder-count="6">'
            f'<button class="pick" type="button" onClick="{{{{f.press}}}}" aria-label="{{{{f.name}}}}" style="display:flex;flex-direction:column;align-items:center;gap:4px;opacity:{{{{f.op}}}}">'
            f'<span class="oct" style="display:block;width:{size}px;height:{size}px;padding:2px;background:{{{{f.edge}}}}"><img class="oct face" src="{{{{f.src}}}}" alt="" style="width:{size}px;height:{size}px;display:block"></span>'
            f'<span class="cap ell" style="width:{size + 18}px;text-align:center;font-size:11px;color:{{{{f.text}}}}">{{{{f.short}}}}</span></button></sc-for></div>')


def plates(lst, var):
    return (f'<div style="display:flex;gap:6px;flex-wrap:wrap"><sc-for list="{{{{{lst}}}}}" as="{var}" hint-placeholder-count="4">'
            f'<button class="pick plate" type="button" onClick="{{{{{var}.press}}}}" style="background:{{{{{var}.bg}}}};box-shadow:inset 0 0 0 1px {{{{{var}.edge}}}};color:{{{{{var}.text}}}}">{{{{{var}.name}}}}</button></sc-for></div>')


def row(label, inner, mt=12):
    return f'<div style="display:flex;align-items:center;gap:0;margin-top:{mt}px"><span class="lab" style="width:104px;flex:none;font-size:12px">{label}</span><div style="flex:1;min-width:0">{inner}</div></div>'


def vessel_row():
    return ('<sc-if value="{{card.pickVessel}}" hint-yes><div style="display:flex;align-items:center;margin-top:12px"><span class="lab" style="width:104px;flex:none;font-size:12px">Vessel</span><div style="display:flex;gap:6px">'
            '<sc-for list="{{vessels}}" as="v" hint-placeholder-count="7"><button class="pick" type="button" onClick="{{v.press}}" aria-label="{{v.name}}" style="width:40px;height:40px;display:flex;align-items:center;justify-content:center;background:{{v.bg}};box-shadow:inset 0 0 0 1px {{v.edge}}">'
            '<img src="{{v.src}}" alt="" style="width:28px;height:28px;object-fit:contain"></button></sc-for><span class="ell" style="align-self:center;margin-left:6px;font-size:14px;width:80px">{{card.vName}}</span></div></div></sc-if>')


def card_head(y):
    return (f'<div class="abs" style="left:{IX}px;top:{y}px;width:{IW}px;display:flex;align-items:center;gap:12px">'
            '<span style="width:10px;height:10px;background:{{card.col}}"></span><span class="lab" style="color:#E6E9FF">{{card.seatNo}}</span><span class="ell" style="font-size:15px;color:#747BAD;flex:1">{{card.name}}</span>'
            '<sc-if value="{{card.isAi}}" hint-yes><button class="btn sm def" type="button" onClick="{{card.remove}}"><span class="kc">X</span>Remove</button></sc-if></div>')


def card_body(y, domain_html=""):
    """The seat card under the lineup: pilot, vessel (arena), difficulty, and an optional domain picker."""
    return (f'<sc-if value="{{{{card.isAi}}}}" hint-yes><div class="abs rise" style="left:{IX}px;top:{y}px;width:{IW}px">'
            f'{row("Pilot", faces(), 0)}{vessel_row()}{row("Difficulty", plates("diffs", "d"))}'
            f'{domain_html}</div></sc-if>'
            f'<sc-if value="{{{{card.isYou}}}}" hint-yes><div class="abs rise" style="left:{IX}px;top:{y}px;width:{IW}px">'
            f'{vessel_row()}{domain_html}<div style="margin-top:14px;font-size:14px;color:#747BAD">Press an open seat to put an AI in it.</div></div></sc-if>'
            f'<sc-if value="{{{{card.isFriend}}}}" hint-yes><div class="abs rise" style="left:{IX}px;top:{y}px;width:{IW}px;font-size:17px;color:#C9CDEA">{{{{card.name}}}} picks their own vessel and team.</div></sc-if>')


def swatches(big=True):
    """Domain as colour tiles: one press, the count on each, no arrows."""
    h = 56 if big else 46
    return ('<div style="display:flex;align-items:center;margin-top:12px"><span class="lab" style="width:104px;flex:none;font-size:12px">Domain</span><div style="display:flex;gap:8px;flex:1">'
            '<sc-for list="{{domains}}" as="t" hint-placeholder-count="3">'
            f'<button class="pick" type="button" onClick="{{{{t.press}}}}" aria-label="{{{{t.name}}}}" style="position:relative;flex:1;height:{h}px;background:{{{{t.tint}}}};box-shadow:inset 0 0 0 2px {{{{t.edge}}}};clip-path:polygon(10px 0,100% 0,100% calc(100% - 10px),calc(100% - 10px) 100%,0 100%,0 10px)">'
            '<span class="abs" style="left:0;top:0;width:6px;height:100%;background:{{t.col}}"></span>'
            '<span class="cap abs" style="left:18px;top:6px;font-size:14px;color:{{t.text}}">{{t.name}}</span>'
            '<span class="abs num" style="left:18px;bottom:5px;font-size:11px;color:#747BAD">{{t.countLabel}}</span></button></sc-for></div></div>')


# ---------------------------------------------------------------- the six options
def opt_tiles(mode):
    """1 Domain tiles: A's card, the domain as three colour tiles with each team's count (recommended)."""
    lu, sw, h = lineup(mode, 326)
    L = {"pos": [[i * sw, 0] for i in range(len(MODES[mode]["seats"]))]}
    y = 326 + h + 8
    inner = pilots_head() + lu + f'<div class="abs" style="left:{IX}px;top:{y}px;width:{IW}px;height:1px;background:#222645"></div>' + card_head(y + 14) + card_body(y + 58, swatches(False))
    return shell(mode, inner), L


def opt_bays(mode):
    """2 Domain bays: the lineup stands in its domains; press a bay to move the seat, + in a bay adds an AI there."""
    M = MODES[mode]
    nd = len(M["domains"])
    bw = (IW - (nd - 1) * 10) // nd
    bays = ('<div class="abs" style="left:' + str(IX) + 'px;top:322px;width:' + str(IW) + 'px;height:230px;display:flex;gap:10px">'
            '<sc-for list="{{domains}}" as="t" hint-placeholder-count="3">'
            f'<div style="position:relative;width:{bw}px;height:230px;background:{{{{t.tint}}}};box-shadow:inset 0 0 0 1px {{{{t.edge}}}};clip-path:polygon(10px 0,100% 0,100% calc(100% - 10px),calc(100% - 10px) 100%,0 100%,0 10px)">'
            f'<button class="pick abs" type="button" onClick="{{{{t.press}}}}" aria-label="Move to {{{{t.name}}}}" style="inset:0"></button>'
            '<span class="abs" style="left:0;top:0;width:100%;height:4px;background:{{t.col}};pointer-events:none"></span>'
            '<div class="abs" style="left:14px;top:14px;display:flex;gap:10px;align-items:baseline;pointer-events:none"><span class="cap" style="font-size:16px;color:{{t.text}}">{{t.name}}</span><span class="num" style="font-size:13px;color:#747BAD">{{t.count}}</span></div>'
            '<div class="abs" style="left:10px;top:46px;right:10px;display:flex;flex-direction:column;gap:6px">'
            '<sc-for list="{{t.members}}" as="s" hint-placeholder-count="2"><sc-if value="{{s.filled}}" hint-yes>'
            '<button class="pick" type="button" onClick="{{s.press}}" aria-label="{{s.seatNo}}" style="position:relative;height:50px;display:flex;align-items:center;gap:10px;padding:0 8px;background:rgba(0,4,31,.9);box-shadow:inset 0 0 0 1px {{s.edge}}">'
            '<img class="oct face" src="{{s.src}}" alt="" style="width:38px;height:38px;flex:none"><span style="display:flex;flex-direction:column;min-width:0"><span class="ell" style="font-size:15px">{{s.short}}</span><span class="cap ell" style="font-size:10px;color:#747BAD">{{s.role}}</span></span>'
            '<sc-if value="{{s.showV}}" hint-yes><img src="{{s.vSrc}}" alt="{{s.vName}}" style="width:24px;height:24px;object-fit:contain;margin-left:auto;flex:none"></sc-if></button></sc-if></sc-for>'
            '<button class="pick" type="button" onClick="{{t.add}}" style="height:36px;display:flex;align-items:center;justify-content:center;gap:8px;box-shadow:inset 0 0 0 1px #434C89;background:rgba(0,4,31,.6)"><svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M7 1v12M1 7h12" stroke="#E6E9FF" stroke-width="1.8"/></svg><span class="cap" style="font-size:12px">AI</span></button>'
            '</div></div></sc-for></div>')
    inner = (pilots_head() + bays + f'<div class="abs" style="left:{IX}px;top:568px;width:{IW}px;font-size:13px;color:#747BAD">Press a domain to move the seat you picked there. + adds an AI to that domain.</div>'
             + card_head(596) + card_body(634))
    return shell(mode, inner), {}


def opt_pool(mode):
    """3 Press the pool: the light a pilot stands in is their domain; press it and the domains fan out under the seat."""
    n = len(MODES[mode]["seats"])
    fan_w = 70 * len(MODES[mode]["domains"])
    fan = ('<sc-if value="{{card.fanOpen}}" hint-yes><div class="abs rise" style="left:{{card.x}};top:214px;width:' + str(IW // n) + 'px;display:flex;justify-content:center"><div style="display:flex;gap:4px;padding:8px;background:rgba(0,4,31,.98);box-shadow:inset 0 0 0 1px #434C89;width:' + str(fan_w) + 'px;justify-content:center">'
           '<sc-for list="{{fan}}" as="t" hint-placeholder-count="3"><button class="pick" type="button" onClick="{{t.press}}" aria-label="{{t.name}}" style="display:flex;flex-direction:column;align-items:center;gap:4px;width:62px">'
           '<span style="width:52px;height:18px;border-radius:50%;background:radial-gradient(ellipse,{{t.col}},rgba(0,0,0,0) 75%);box-shadow:inset 0 0 0 2px {{t.col}},0 0 0 1px {{t.edge}}"></span><span class="cap" style="font-size:11px;color:{{t.text}}">{{t.name}}</span></button></sc-for></div></div></sc-if>')
    lu, sw, h = lineup(mode, 326, None, fan)
    L = {"pos": [[i * sw, 0] for i in range(n)]}
    y = 326 + h + 56
    inner = (pilots_head() + lu + f'<div class="abs" style="left:{IX}px;top:{y - 22}px;width:{IW}px;font-size:13px;color:#747BAD;text-align:center">Press a pilot again to open their domains under them.</div>'
             + f'<div class="abs" style="left:{IX}px;top:{y}px;width:{IW}px;height:1px;background:#222645"></div>' + card_head(y + 14) + card_body(y + 58))
    return shell(mode, inner), L


def opt_formation(mode):
    """4 Formation (the rad one): a small map of the start, each domain's base where it spawns; press a base to send the seat there."""
    M = MODES[mode]
    nd = len(M["domains"])
    mw, mh = IW, 230
    if nd == 2:
        bases = [[110, 125], [mw - 110, 125]]
    else:
        bases = [[mw // 2, 50], [110, 200], [mw - 110, 200]]
    base = ('<sc-for list="{{domains}}" as="t" hint-placeholder-count="3">'
            '<div class="abs mv" style="left:{{t.bx}};top:{{t.by}};width:0;height:0">'
            '<button class="pick abs" type="button" onClick="{{t.press}}" aria-label="Send to {{t.name}}" style="left:-78px;top:-40px;width:156px;height:80px;border-radius:50%;background:radial-gradient(ellipse,{{t.tint}},rgba(0,0,0,0) 70%);box-shadow:inset 0 0 0 2px {{t.col}},0 0 18px {{t.glow}}"></button>'
            '<div class="cap abs" style="left:-78px;top:44px;width:156px;text-align:center;font-size:12px;color:{{t.text}};pointer-events:none">{{t.name}} · {{t.count}}</div>'
            '<div class="abs" style="left:-78px;top:-22px;width:156px;display:flex;justify-content:center;gap:2px;pointer-events:none">'
            '<sc-for list="{{t.members}}" as="s" hint-placeholder-count="2"><sc-if value="{{s.filled}}" hint-yes><span class="oct" style="display:block;width:44px;height:44px;padding:2px;background:{{s.ring}}"><img class="oct face" src="{{s.src}}" alt="" style="width:44px;height:44px;display:block"></span></sc-if></sc-for></div></div></sc-for>')
    # every seat keeps a small press target in a strip under the map, so a seat is still picked by pressing it
    strip = ('<div class="abs" style="left:' + str(IX) + 'px;top:' + str(322 + mh + 8) + 'px;width:' + str(IW) + 'px;display:flex;gap:6px"><sc-for list="{{seats}}" as="s" hint-placeholder-count="4">'
             '<button class="pick" type="button" onClick="{{s.press}}" style="flex:1;height:34px;display:flex;align-items:center;gap:6px;padding:0 8px;box-shadow:inset 0 0 0 1px {{s.edge}};background:rgba(0,4,31,.8)"><span style="width:8px;height:8px;background:{{s.col}};opacity:{{s.dim}};flex:none"></span><span class="ell" style="font-size:13px">{{s.short}}</span></button></sc-for></div>')
    track = (f'<svg class="abs" width="{mw}" height="{mh}" style="left:0;top:0" aria-hidden="true"><ellipse cx="{mw // 2}" cy="{mh // 2}" rx="{mw // 2 - 30}" ry="{mh // 2 - 20}" fill="none" stroke="#434C89" stroke-dasharray="4 6"/>'
             f'<circle cx="{mw // 2}" cy="{mh // 2}" r="16" fill="none" stroke="#747BAD"/></svg>')
    inner = (pilots_head() + f'<div class="abs" style="left:{IX}px;top:322px;width:{mw}px;height:{mh}px;background:rgba(0,1,10,.6);box-shadow:inset 0 0 0 1px #222645">{track}{base}</div>'
             + strip + card_head(606) + card_body(644))
    return shell(mode, inner), {"bases": bases}


def opt_rows(mode):
    """5 Rows by domain: the lineup becomes rows under each domain's heading; every row carries its domain chips."""
    n = len(MODES[mode]["seats"])
    rowh = 40 if n > 4 else 52
    rows = ('<div class="abs" style="left:' + str(IX) + 'px;top:322px;width:' + str(IW) + 'px;display:flex;flex-direction:column;gap:6px">'
            '<sc-for list="{{domains}}" as="t" hint-placeholder-count="3">'
            '<div style="display:flex;align-items:center;gap:10px;height:28px"><span style="width:10px;height:10px;background:{{t.col}}"></span><span class="cap" style="font-size:13px;color:{{t.text}}">{{t.name}}</span><span style="flex:1;height:1px;background:#222645"></span>'
            '<button class="pick cap" type="button" onClick="{{t.add}}" style="font-size:12px;color:#C9CDEA;padding:4px 8px;box-shadow:inset 0 0 0 1px #434C89">+ AI</button></div>'
            '<sc-for list="{{t.members}}" as="s" hint-placeholder-count="2"><sc-if value="{{s.filled}}" hint-yes>'
            f'<div style="position:relative;height:{rowh}px;background:#0B0F2E;box-shadow:inset 0 0 0 1px {{{{s.edge}}}}">'
            '<button class="pick abs" type="button" onClick="{{s.press}}" aria-label="{{s.seatNo}}" style="inset:0"></button>'
            f'<img class="oct face abs" src="{{{{s.src}}}}" alt="" style="left:10px;top:{(rowh - 36) // 2}px;width:36px;height:36px;pointer-events:none">'
            f'<span class="abs ell" style="left:58px;top:{rowh // 2 - 11}px;width:170px;font-size:16px;pointer-events:none">{{{{s.name}}}}</span>'
            f'<span class="cap abs" style="left:236px;top:{rowh // 2 - 7}px;font-size:11px;color:#747BAD;pointer-events:none">{{{{s.role}}}}</span>'
            f'<sc-if value="{{{{s.showV}}}}" hint-yes><img class="abs" src="{{{{s.vSrc}}}}" alt="{{{{s.vName}}}}" style="left:350px;top:{(rowh - 26) // 2}px;width:26px;height:26px;object-fit:contain;pointer-events:none"></sc-if>'
            f'<div class="abs" style="right:10px;top:{(rowh - 22) // 2}px;display:flex;gap:4px"><sc-for list="{{{{s.chips}}}}" as="c" hint-placeholder-count="3"><button class="pick" type="button" onClick="{{{{c.press}}}}" aria-label="{{{{c.name}}}}" style="width:22px;height:22px;box-shadow:inset 0 0 0 2px {{{{c.col}}}};background:{{{{c.fill}}}}"></button></sc-for></div>'
            '</div></sc-if></sc-for></sc-for></div>')
    y = 322 + n * (rowh + 6) + len(MODES[mode]["domains"]) * 34 + 6
    inner = pilots_head() + rows + card_head(y) + card_body(y + 38)
    return shell(mode, inner), {}


def opt_presets(mode):
    """6 Teams in one press: a row of team set-ups above the lineup, then A's card with the domain tiles for one seat."""
    lu, sw, h = lineup(mode, 370)
    L = {"pos": [[i * sw, 0] for i in range(len(MODES[mode]["seats"]))]}
    y = 370 + h + 4
    inner = (pilots_head() + f'<div class="abs" style="left:{IX}px;top:320px">{plates("presets", "q")}</div>' + lu
             + f'<div class="abs" style="left:{IX}px;top:{y}px;width:{IW}px;height:1px;background:#222645"></div>' + card_head(y + 12) + card_body(y + 54, swatches(False)))
    return shell(mode, inner), L


OPTIONS = [("A", opt_tiles, "Domain tiles: A's seat card, the domain as colour tiles with each team's count (recommended)"),
           ("B", opt_bays, "Domain bays: the pilots stand in their domains; press a bay to move the seat, + adds an AI there"),
           ("C", opt_pool, "Press the light: the pool a pilot stands in is their domain, and it fans out under the seat"),
           ("D", opt_formation, "Formation: a map of the start with each domain's base; press a base to send the seat there"),
           ("E", opt_rows, "Rows by domain: the seats listed under each domain, colour chips on every row"),
           ("F", opt_presets, "Teams in one press: set-ups above the lineup, then the domain tiles for one seat")]


def notes():
    def col(x, title, items):
        return (f'<div class="abs" style="left:{x}px;top:140px;width:560px"><div class="lab" style="color:#E6E9FF">{title}</div>'
                + ''.join(f'<div style="margin-top:12px;font-size:17px;line-height:1.5;color:#C9CDEA">{t}</div>' for t in items) + '</div>')
    body = ('<div class="abs" style="left:0;top:0;width:1920px;height:900px;background:radial-gradient(1200px 700px at 50% 30%,#0A1040 0%,#00041F 60%,#00010A 100%)"></div>'
            f'<div class="abs" style="left:70px;top:50px;font-size:36px">Rev {REV} notes - the lobby on A, seats and domains six ways</div>' +
            col(70, "Asked", [
                "Shombith, 2026-12-02, on Rev 162: \"Dont use roman numbers I like the layout of A, but improve the seat selection in all arcade, arena and show me as well, if it is too small you can provide a rad idea but all the variations should build upon A, I want the domain selection to be better than arrows as well\".",
                "Every option keeps A: the preview and words on the left, one panel on the right with intensity, the pilots and START. Intensity is 1 - 4.",
                "Each option is drawn twice: the arcade card (Skim Race, 4 seats, Jade and Ruby) and the arena card (Regatta, 6 of 9 seats, Jade, Ruby and Gold, and a vessel per seat)."]) +
            col(680, "The six", [
                "A Domain tiles (recommended): the seat card gains the domain as tiles that show each team's count. One press, no arrows, and the card scales from 4 to 9 seats.",
                "B Domain bays, C Press the light, D Formation (the rad one: the domains' bases on a map of the start), E Rows by domain (reads best at 9 seats), F Teams in one press (set-ups like Even teams, then a seat's tiles).",
                "Arena adds a vessel row to an AI seat's card, and to yours."]) +
            col(1290, "What it changes in the build", [
                "The domain is picked by pressing it, not by left / right on a focused seat (ConfigureTeamStepper).",
                "An AI seat names its pilot (today the match draws one at spawn) and takes its own difficulty.",
                "Arena: the seat card picks the vessel, so the separate vessel strip goes.",
                "START is Ruby. Awaiting a pick."]))
    return page(f"Rev {REV} - notes: what was asked, the six, what it changes", body, None, None, 1920, 900, logic=False)


if __name__ == "__main__":
    ROOT.mkdir(parents=True, exist_ok=True)
    for key, fn, title in OPTIONS:
        for mode in ("arcade", "arena"):
            body, L = fn(mode)
            name = f"R{REV}{key}{'Arcade' if mode == 'arcade' else 'Arena'}"
            t = f"Rev {REV} {key} {'Arcade' if mode == 'arcade' else 'Arena'} - {title} - interactive"
            (ROOT / f"{name}.dc.html").write_text(page(t, body, mode, L))
            print("wrote", name)
    (ROOT / f"R{REV}Notes.dc.html").write_text(notes())
    print("wrote", f"R{REV}Notes")
