#!/usr/bin/env python3
"""Rev 162 - the lobby (game configure) and AI seat selection, six ways. Usage: python3 r162_lobby_ai_seats.py <root>; writes R162*.dc.html into <root>/project."""
import json, re, sys, pathlib

ROOT = pathlib.Path(sys.argv[1]) / "project"
REPO = pathlib.Path(__file__).resolve().parent.parent / "board"

# ---- the frame (sea image, gradient, sea lines, nav band) copied from Rev 128 E, a v2 board ----
src = (REPO / "R128E.dc.html").read_text()
a = src.index('<img src="/_blob/145c7a945d8bf11923546f179c70f11b"')
b = src.index('</nav>', a) + len('</nav>')
FRAME = src[a:b]

B = lambda h: "/_blob/" + h
ART = B("928c728906e8d6e52f4b6f334c58c749")      # Skim Race card art
HULL = B("e117128b1f966f51689cc16fe424a8e4")     # Squirrel hull (squads)
HUMANS = [{"name": "Kestrel", "src": B("6234ddf544446ce2d9819ab2c4b3fe2f")},
          {"name": "Marlo", "src": B("33c92039cd60a8bdc4631a11cb3ddaa0")}]
PILOTS = [("Zeko Mirethorn", "fe1892ef44f9673f76673254239bfdbc"),
          ("Haradek Anchorkeel", "c6318b978c38aa46362f4e2fb76f81e1"),
          ("Rosh Rusthook", "5bdd6be749a0289b2377c8f42df4aaec"),
          ("Jorin Gullwing", "74e77ae905dbccda70d65c9099a435c1"),
          ("Ekora Hollowbrook", "a28bb54c507ad51ccc21465ecfc62100"),
          ("Obelo Stormstone", "dc0cc6561a522a6d1462a8b30aadcd32")]
PILOTS = [{"name": n, "short": n.split()[0], "src": B(h)} for n, h in PILOTS]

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
.sls{clip-path:polygon(10px 0,100% 0,100% calc(100% - 10px),calc(100% - 10px) 100%,0 100%,0 10px)}
.oct{clip-path:polygon(29% 0,71% 0,100% 29%,100% 71%,71% 100%,29% 100%,0 71%,0 29%)}
.kc{display:inline-flex;align-items:center;justify-content:center;min-width:28px;height:24px;padding:0 6px;box-sizing:border-box;border:1px solid #434C89;font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:14px;color:#E6E9FF}
.btn{box-sizing:border-box;display:inline-flex;align-items:center;justify-content:center;gap:12px;height:56px;padding:0 26px;white-space:nowrap;border:0;cursor:pointer;font-family:'Chakra Petch',sans-serif;font-weight:700;font-size:18px;letter-spacing:.14em;text-transform:uppercase;clip-path:polygon(10px 0,100% 0,100% calc(100% - 10px),calc(100% - 10px) 100%,0 100%,0 10px)}
.btn.sm{height:40px;padding:0 16px;font-size:14px}
.commit{background:#A600FF;color:#FFFFFF}
.def{background:rgba(0,4,31,.78);color:#E6E9FF;box-shadow:inset 0 0 0 1px #747BAD}
.btn .kc{border-color:currentColor;color:inherit}
.pick{background:none;border:0;padding:0;margin:0;cursor:pointer;color:inherit;font:inherit;text-align:left}
.btn:focus-visible,.pick:focus-visible{outline:2px solid #00D4FF;outline-offset:3px}
.panel{background:rgba(0,4,31,.95)}
.edge1{box-shadow:inset 0 0 0 1px #434C89}
.ell{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hull{mix-blend-mode:screen;object-fit:contain}
.plate{box-sizing:border-box;height:36px;padding:0 12px;display:inline-flex;align-items:center;justify-content:center;font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:13px;letter-spacing:.1em;text-transform:uppercase;clip-path:polygon(8px 0,100% 0,100% calc(100% - 8px),calc(100% - 8px) 100%,0 100%,0 8px)}
.face{object-fit:cover;object-position:50% 28%}
.rise{animation:rise .32s cubic-bezier(.22,1,.36,1)}
@keyframes rise{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
.open{animation:open .32s cubic-bezier(.22,1,.36,1);transform-origin:top}
@keyframes open{from{opacity:0;transform:scaleY(.6)}to{opacity:1;transform:none}}
</style>
</helmet>"""

# ---- shared logic: one lobby, the same content on every board ----
LOGIC = r"""
class Component extends DCLogic {
  constructor(props) {
    super(props);
    this.state = { seats: [
      { k: 'you', h: 0, team: 'Jade' },
      { k: 'friend', h: 1, team: 'Ruby', ready: 1 },
      { k: 'ai', p: 0, d: 1, team: 'Jade' },
      { k: 'open', team: 'Ruby' }], sel: 2, inten: 1, fill: 1, defD: 1, started: 0 };
  }
  freePilot() {
    const used = this.state.seats.filter(s => s.k === 'ai').map(s => s.p);
    for (let p = 0; p < D.PILOTS.length; p++) if (used.indexOf(p) < 0) return p;
    return 0;
  }
  patch(i, ch, extra) {
    const seats = this.state.seats.map((s, j) => (j === i ? Object.assign({}, s, ch) : s));
    this.setState(Object.assign({ seats: seats, started: 0 }, extra || {}));
  }
  press(i) {
    const s = this.state.seats[i];
    if (s.k === 'open') this.patch(i, { k: 'ai', p: this.freePilot(), d: this.state.defD }, { sel: i });
    else this.setState({ sel: i, started: 0 });
  }
  remove(i) { this.patch(i, { k: 'open' }, { sel: 0 }); }
  diff(d) { const i = this.state.sel; if (this.state.seats[i].k === 'ai') this.patch(i, { d: d }); }
  pilot(p) { const i = this.state.sel; if (this.state.seats[i].k === 'ai') this.patch(i, { p: p }); }
  shuffle() { const i = this.state.sel; const s = this.state.seats[i]; if (s.k === 'ai') this.patch(i, { p: (s.p + 1) % D.PILOTS.length }); }
  team(t) { const i = this.state.sel; if (this.state.seats[i].k !== 'friend') this.patch(i, { team: t }); }
  inten(n) { this.setState({ inten: n, started: 0 }); }
  setFill(f) { this.setState({ fill: f, started: 0 }); }
  setDefD(d) {
    const seats = this.state.seats.map(s => (s.k === 'ai' ? Object.assign({}, s, { d: d }) : s));
    this.setState({ defD: d, seats: seats, started: 0 });
  }
  start() { this.setState({ started: 1 }); }
  renderVals() {
    const st = this.state, L = D.LAYOUT;
    const seats = st.seats.map((s, i) => {
      const on = i === st.sel, col = D.TEAM[s.team];
      const ai = s.k === 'ai', open = s.k === 'open', human = !ai && !open;
      const fillsAtStart = open && st.fill === 1 && L.rule;
      let name = '', role = '', src = '', diff = '';
      if (human) { name = D.HUMANS[s.h].name; src = D.HUMANS[s.h].src; role = s.k === 'you' ? 'You · Host' : (s.ready ? 'Ready' : 'Choosing'); }
      if (ai) { name = D.PILOTS[s.p].name; src = D.PILOTS[s.p].src; diff = D.DIFF[s.d]; role = 'AI · ' + diff; }
      if (open) { name = fillsAtStart ? 'AI fills' : 'Open seat'; role = fillsAtStart ? ('AI · ' + D.DIFF[st.defD] + ' at start') : (L.openHint || 'Add an AI'); }
      const pos = (L.pos && L.pos[i]) || ['0px', '0px'];
      return { i: i + 1, name: name, short: name.split(' ')[0], role: role, src: src, diff: diff,
        team: s.team, col: col, glow: col + '66', pool: col + '40',
        ai: ai, open: open, human: human, filled: !open, hasFace: !open, removable: ai,
        on: on, edge: on ? '#00D4FF' : (open ? '#434C89' : '#222645'), ring: on ? '#00D4FF' : 'rgba(0,0,0,0)',
        lift: on ? '-6px' : '0px', bright: open ? '0.55' : '1', x: pos[0], y: pos[1], seatNo: 'Seat 0' + (i + 1),
        press: () => this.press(i), remove: () => this.remove(i) };
    });
    const cur = st.seats[st.sel], curV = seats[st.sel];
    const isAi = cur.k === 'ai';
    const pilots = D.PILOTS.map((p, j) => {
      const on = isAi && cur.p === j;
      const taken = st.seats.some((s, k) => k !== st.sel && s.k === 'ai' && s.p === j);
      return { name: p.name, short: p.name.split(' ')[0], src: p.src, on: on,
        edge: on ? '#00D4FF' : '#222645', op: taken ? '0.35' : '1', text: on ? '#E6E9FF' : '#747BAD',
        press: () => this.pilot(j) };
    });
    const plate = (on) => ({ bg: on ? 'rgba(0,212,255,.16)' : 'rgba(0,4,31,.78)', edge: on ? '#00D4FF' : '#434C89', text: on ? '#E6E9FF' : '#747BAD' });
    const diffs = D.DIFF.map((n, j) => Object.assign({ name: n, press: () => this.diff(j) }, plate(isAi && cur.d === j)));
    const defDiffs = D.DIFF.map((n, j) => Object.assign({ name: n, press: () => this.setDefD(j) }, plate(st.defD === j)));
    const teams = ['Jade', 'Ruby'].map(t => Object.assign({ name: t, col: D.TEAM[t], press: () => this.team(t) }, plate(cur.team === t)));
    const fills = [['Fill with AI', 1], ['Leave open', 0]].map(([n, v]) => Object.assign({ name: n, press: () => this.setFill(v) }, plate(st.fill === v)));
    const pips = [0, 1, 2, 3].map(n => ({ n: ['I', 'II', 'III', 'IV'][n], lit: n <= st.inten ? '#E6E9FF' : '#222645',
      on: n === st.inten, text: n === st.inten ? '#E6E9FF' : '#747BAD', locked: n > 2, op: n > 2 ? '0.4' : '1',
      press: () => (n > 2 ? null : this.inten(n)) }));
    const cnt = t => st.seats.filter(s => s.team === t && (s.k !== 'open' || (L.rule && st.fill === 1))).length;
    const open = st.seats.filter(s => s.k === 'open').length;
    const filled = 4 - open;
    let line;
    if (st.started) line = D.WORDS.launching;
    else if (open && !(L.rule && st.fill === 1)) line = open + (open === 1 ? D.WORDS.openOne : D.WORDS.openMany);
    else line = D.WORDS.ready;
    return {
      seats: seats, pilots: pilots, diffs: diffs, defDiffs: defDiffs, teams: teams, fills: fills, pips: pips,
      tray: { isAi: isAi, isHuman: cur.k === 'you', isFriend: cur.k === 'friend', name: curV.name, role: curV.role,
        src: curV.src, col: curV.col, seatNo: curV.seatNo, diff: isAi ? D.DIFF[cur.d] : '', remove: () => this.remove(st.sel),
        shuffle: () => this.shuffle(), title: isAi ? D.WORDS.aiTitle : D.WORDS.youTitle, x: curV.x },
      count: { jade: cnt('Jade'), ruby: cnt('Ruby'), filled: filled + ' of 4', vs: cnt('Jade') + ' v ' + cnt('Ruby') },
      inten: { label: ['I', 'II', 'III', 'IV'][st.inten], next: D.WORDS.nextInten },
      line: line, start: () => this.start(), startLabel: st.started ? D.WORDS.launchingBtn : D.WORDS.startBtn,
      rule: { fill: st.fill === 1, defD: D.DIFF[st.defD] }
    };
  }
}
"""

WORDS = {"launching": "Launching Skim Race...", "openOne": " seat open: it stays empty unless you add an AI",
         "openMany": " seats open: they stay empty unless you add an AI", "ready": "Marlo is ready. Every seat is set.",
         "nextInten": "III and IV open when you win at II", "aiTitle": "AI pilot", "youTitle": "Your seat",
         "launchingBtn": "Launching", "startBtn": "Start"}


def data(layout):
    return {"HUMANS": HUMANS, "PILOTS": PILOTS, "DIFF": ["Easy", "Medium", "Hard", "Legendary"],
            "TEAM": {"Jade": "#00D4FF", "Ruby": "#A600FF"}, "WORDS": WORDS, "LAYOUT": layout}


def page(title, body, layout, w=1920, h=1080, logic=True):
    js = ("const D = " + json.dumps(data(layout)) + ";\n" + LOGIC) if logic else \
        "class Component extends DCLogic {\nrenderVals() { return {}; }\n}\n"
    return f"""<!doctype html>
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

# ---- shared pieces ----
def header(x=70, y=112, label="Arcade", name="Skim Race"):
    return (f'<div class="lab abs" style="left:{x}px;top:{y}px">{label}</div>'
            f'<div class="abs" style="left:{x}px;top:{y+22}px;font-size:46px">{name}</div>')

BACK = ('<button class="btn sm def abs" type="button" style="right:70px;top:124px"><span class="kc">B</span>Back</button>')

def start_btn(x, y, w, h=64):
    return (f'<button class="btn commit abs" type="button" onClick="{{{{start}}}}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;font-size:22px;letter-spacing:.3em">'
            f'<span class="kc">A</span>{{{{startLabel}}}}</button>')

def line(x, y, w, align="left"):
    return f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;font-size:16px;color:#747BAD;text-align:{align}">{{{{line}}}}</div>'

def intensity(x, y, w, nxt=True):
    return (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px">'
            f'<div class="lab">Intensity</div>'
            f'<div style="display:flex;align-items:center;gap:12px;margin-top:10px"><span class="kc">LB</span>'
            f'<sc-for list="{{{{pips}}}}" as="p" hint-placeholder-count="4"><button class="pick" type="button" onClick="{{{{p.press}}}}" aria-label="Intensity {{{{p.n}}}}" style="width:44px;height:28px;display:flex;flex-direction:column;align-items:center;gap:4px;opacity:{{{{p.op}}}}"><span style="width:36px;height:4px;background:{{{{p.lit}}}}"></span><span class="cap" style="font-size:13px;color:{{{{p.text}}}}">{{{{p.n}}}}</span></button></sc-for>'
            f'<span class="kc">RB</span>' + (f'<span style="margin-left:8px;font-size:14px;color:#747BAD">{{{{inten.next}}}}</span>' if nxt else '') + '</div></div>')

def plates(listname, var, x=None, y=None, gap=8, extra=""):
    pos = f'position:absolute;left:{x}px;top:{y}px;' if x is not None else ''
    return (f'<div style="{pos}display:flex;gap:{gap}px;{extra}"><sc-for list="{{{{{listname}}}}}" as="{var}" hint-placeholder-count="4">'
            f'<button class="pick plate" type="button" onClick="{{{{{var}.press}}}}" style="background:{{{{{var}.bg}}}};box-shadow:inset 0 0 0 1px {{{{{var}.edge}}}};color:{{{{{var}.text}}}}">{{{{{var}.name}}}}</button></sc-for></div>')

def team_plates(x=None, y=None):
    pos = f'position:absolute;left:{x}px;top:{y}px;' if x is not None else ''
    return (f'<div style="{pos}display:flex;gap:8px"><sc-for list="{{{{teams}}}}" as="t" hint-placeholder-count="2">'
            f'<button class="pick plate" type="button" onClick="{{{{t.press}}}}" style="background:{{{{t.bg}}}};box-shadow:inset 0 0 0 1px {{{{t.edge}}}};color:{{{{t.text}}}};gap:8px"><span style="width:10px;height:10px;background:{{{{t.col}}}}"></span>{{{{t.name}}}}</button></sc-for></div>')

def faces(size=64, gap=10, label=True):
    lab = (f'<span class="cap ell" style="width:{size+16}px;text-align:center;font-size:12px;color:{{{{f.text}}}}">{{{{f.short}}}}</span>' if label else '')
    return (f'<div style="display:flex;gap:{gap}px"><sc-for list="{{{{pilots}}}}" as="f" hint-placeholder-count="6">'
            f'<button class="pick" type="button" onClick="{{{{f.press}}}}" aria-label="{{{{f.name}}}}" style="display:flex;flex-direction:column;align-items:center;gap:6px;opacity:{{{{f.op}}}}">'
            f'<span class="oct" style="display:block;width:{size}px;height:{size}px;padding:2px;background:{{{{f.edge}}}}"><img class="oct face" src="{{{{f.src}}}}" alt="" style="width:{size}px;height:{size}px;display:block"></span>{lab}</button></sc-for></div>')

def preview(x, y, w, h):
    return (f'<div class="abs sl" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:#434C89;padding:1px;box-sizing:border-box">'
            f'<div class="sl" style="position:relative;width:100%;height:100%;overflow:hidden;background:#00010A"><img src="{ART}" alt="Skim Race" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">'
            f'<div class="abs" style="left:20px;bottom:18px;display:flex;align-items:center;gap:12px"><span class="btn sm def" style="pointer-events:none"><span class="kc">Y</span>Fly</span><span style="font-size:15px;color:#C9CDEA">or double-tap the picture</span></div></div></div>')

DESC = '<div class="abs" style="left:{x}px;top:{y}px;width:{w}px"><div style="font-size:24px">Find the fastest path to the crystal by skimming trails.</div><div style="font-size:16px;color:#747BAD;margin-top:8px">Squirrel · Lowest time wins · 1 - 4 pilots · two teams</div></div>'

def ai_body(x, y, w, face=72):
    """The AI seat's set-up: pilot faces, difficulty, team. Shown for an AI seat."""
    return (f'<sc-if value="{{{{tray.isAi}}}}" hint-placeholder-value="true"><div class="abs rise" style="left:{x}px;top:{y}px;width:{w}px">'
            f'<div class="lab">Pilot</div><div style="margin-top:10px">{faces(face, 10)}</div>'
            f'<div style="display:flex;gap:24px;margin-top:20px"><div><div class="lab">Difficulty</div><div style="margin-top:10px">{plates("diffs", "d")}</div></div>'
            f'<div><div class="lab">Team</div><div style="margin-top:10px">{team_plates()}</div></div></div></div></sc-if>')

def you_body(x, y, w):
    return (f'<sc-if value="{{{{tray.isHuman}}}}" hint-placeholder-value="true"><div class="abs rise" style="left:{x}px;top:{y}px;width:{w}px">'
            f'<div class="lab">Your team</div><div style="margin-top:10px">{team_plates()}</div>'
            f'<div style="margin-top:14px;font-size:15px;color:#747BAD">Press an open seat to put an AI in it.</div></div></sc-if>'
            f'<sc-if value="{{{{tray.isFriend}}}}" hint-placeholder-value="true"><div class="abs rise" style="left:{x}px;top:{y}px;width:{w}px">'
            f'<div style="font-size:18px">{{{{tray.name}}}} picks their own team.</div></div></sc-if>')

# =================================================================================== A
def board_A():
    pos = [[f"{16 + i*146}px", "0px"] for i in range(4)]
    seat = (
        '<sc-for list="{{seats}}" as="s" hint-placeholder-count="4">'
        '<div class="abs" style="left:{{s.x}};top:0;width:140px;height:230px;transform:translateY({{s.lift}});transition:transform .2s">'
        '<button class="pick abs" type="button" onClick="{{s.press}}" aria-label="{{s.seatNo}}" style="inset:0"></button>'
        '<span class="abs" style="left:10px;top:118px;width:120px;height:30px;border-radius:50%;background:radial-gradient(ellipse,{{s.pool}},rgba(0,0,0,0) 70%);box-shadow:inset 0 0 0 2px {{s.col}};opacity:{{s.bright}};pointer-events:none"></span>'
        '<sc-if value="{{s.hasFace}}" hint-placeholder-value="true"><span class="oct abs" style="left:22px;top:8px;width:96px;height:96px;padding:2px;background:{{s.ring}};pointer-events:none"><img class="oct face" src="{{s.src}}" alt="" style="width:96px;height:96px;display:block"></span></sc-if>'
        '<sc-if value="{{s.open}}" hint-placeholder-value="true"><span class="oct abs" style="left:24px;top:10px;width:92px;height:92px;background:{{s.edge}};pointer-events:none"><span class="oct abs" style="left:2px;top:2px;width:88px;height:88px;background:#00041F;display:flex;align-items:center;justify-content:center"><svg width="30" height="30" viewBox="0 0 30 30"><path d="M15 4v22M4 15h22" stroke="#E6E9FF" stroke-width="2"/></svg></span></span></sc-if>'
        '<div class="abs ell" style="left:0;top:160px;width:140px;text-align:center;font-size:18px;pointer-events:none">{{s.short}}</div>'
        '<div class="cap abs" style="left:0;top:188px;width:140px;text-align:center;font-size:12px;color:#747BAD;pointer-events:none">{{s.role}}</div>'
        '</div></sc-for>')
    body = (FRAME + header() + BACK + preview(70, 200, 1100, 620) + DESC.format(x=70, y=850, w=1100) +
            '<div class="abs sl" style="left:1230px;top:200px;width:620px;height:690px;background:#434C89;padding:1px;box-sizing:border-box"><div class="sl panel" style="width:100%;height:100%"></div></div>' +
            intensity(1262, 226, 560) +
            '<div class="lab abs" style="left:1262px;top:318px">Pilots</div><div class="abs num" style="left:1700px;top:318px;width:120px;text-align:right;font-size:15px;color:#747BAD">{{count.filled}} · {{count.vs}}</div>'
            f'<div class="abs" style="left:1236px;top:350px;width:600px;height:230px">{seat}</div>'
            '<div class="abs" style="left:1262px;top:590px;width:556px;height:1px;background:#222645"></div>'
            '<div class="abs" style="left:1262px;top:604px;display:flex;align-items:baseline;gap:12px"><span class="lab" style="color:#E6E9FF">{{tray.seatNo}}</span><span style="font-size:15px;color:#747BAD">{{tray.title}}</span></div>'
            '<sc-if value="{{tray.isAi}}" hint-placeholder-value="true"><button class="btn sm def abs" type="button" onClick="{{tray.remove}}" style="left:1702px;top:596px;height:34px"><span class="kc">X</span>Remove</button></sc-if>' +
            ai_body(1262, 646, 560, 64) + you_body(1262, 646, 560) +
            start_btn(1230, 930, 620) + line(1230, 906, 620, "center"))
    return page("Rev 162 A - Pedestals: the lineup kept, an AI card opens under the seat you press (recommended) - interactive", body, {"pos": pos})

# =================================================================================== B
def board_B():
    def col(team, x, align):
        return (f'<div class="abs" style="left:{x}px;top:250px;width:560px">'
                f'<div style="display:flex;align-items:center;gap:12px;{"flex-direction:row-reverse;" if align=="right" else ""}"><span style="width:14px;height:14px;background:{{{{tcol}}}}"></span><span class="cap" style="font-size:20px">{team}</span><span class="num" style="font-size:16px;color:#747BAD">{{{{tcount}}}}</span></div>'
                f'<div style="height:1px;background:linear-gradient({ "90deg" if align=="left" else "270deg"},{{{{tcol}}}},rgba(0,0,0,0));margin:14px 0 18px"></div>'
                '</div>')
    jade = col("Jade", 70, "left").replace("{{tcol}}", "#00D4FF").replace("{{tcount}}", "{{count.jade}}")
    ruby = col("Ruby", 1290, "right").replace("{{tcol}}", "#A600FF").replace("{{tcount}}", "{{count.ruby}}")
    # rows: seats laid in their team's column by position computed in JS layout
    row = (
        '<sc-for list="{{seats}}" as="s" hint-placeholder-count="4">'
        '<div class="abs sl" style="left:{{s.x}};top:{{s.y}};width:560px;height:96px;background:{{s.edge}};padding:1px;box-sizing:border-box">'
        '<div class="sl" style="position:relative;width:100%;height:100%;background:#0B0F2E">'
        '<button class="pick abs" type="button" onClick="{{s.press}}" aria-label="{{s.seatNo}}" style="inset:0"></button>'
        '<span class="abs" style="left:0;top:14px;width:4px;height:66px;background:{{s.col}};opacity:{{s.bright}}"></span>'
        '<sc-if value="{{s.hasFace}}" hint-placeholder-value="true"><img class="oct face abs" src="{{s.src}}" alt="" style="left:24px;top:14px;width:66px;height:66px;pointer-events:none"></sc-if>'
        '<sc-if value="{{s.open}}" hint-placeholder-value="true"><span class="oct abs" style="left:24px;top:14px;width:66px;height:66px;background:#222645;display:flex;align-items:center;justify-content:center;pointer-events:none"><svg width="24" height="24" viewBox="0 0 24 24"><path d="M12 3v18M3 12h18" stroke="#E6E9FF" stroke-width="2"/></svg></span></sc-if>'
        '<div class="abs ell" style="left:110px;top:18px;width:300px;font-size:24px;pointer-events:none">{{s.name}}</div>'
        '<div class="cap abs" style="left:110px;top:56px;font-size:13px;color:#747BAD;pointer-events:none">{{s.role}}</div>'
        '<sc-if value="{{s.removable}}" hint-placeholder-value="true"><button class="pick abs" type="button" onClick="{{s.remove}}" aria-label="Remove AI" style="right:22px;top:30px;width:34px;height:34px;display:flex;align-items:center;justify-content:center;box-shadow:inset 0 0 0 1px #434C89"><svg width="14" height="14" viewBox="0 0 14 14"><path d="M2 2l10 10M12 2L2 12" stroke="#E6E9FF" stroke-width="1.8"/></svg></button></sc-if>'
        '</div></div></sc-for>')
    # the open AI drawer below the selected row (x follows the seat; fixed y under the rows)
    drawer = ('<sc-if value="{{tray.isAi}}" hint-placeholder-value="true"><div class="abs open" style="left:{{tray.x}};top:556px;width:560px;height:250px">'
              '<div class="sl" style="position:absolute;inset:0;background:#434C89;padding:1px;box-sizing:border-box"><div class="sl panel" style="width:100%;height:100%"></div></div>'
              '<div class="abs" style="left:24px;top:18px;display:flex;align-items:baseline;gap:12px"><span class="lab" style="color:#E6E9FF">{{tray.seatNo}}</span><span style="font-size:15px;color:#747BAD">{{tray.title}}</span></div>'
              f'<div class="abs" style="left:24px;top:52px">{faces(56, 10)}</div>'
              f'<div class="abs" style="left:24px;top:190px;display:flex;gap:20px">{plates("diffs", "d")}{team_plates()}</div>'
              '</div></sc-if>')
    centre = (f'<div class="abs sl" style="left:690px;top:250px;width:540px;height:560px;background:#434C89;padding:1px;box-sizing:border-box"><div class="sl" style="position:relative;width:100%;height:100%;overflow:hidden;background:#00010A">'
              f'<img src="{ART}" alt="Skim Race" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">'
              '<div class="abs" style="left:0;right:0;bottom:0;height:200px;background:linear-gradient(rgba(0,4,31,0),rgba(0,4,31,.95))"></div>'
              f'<img class="hull abs" src="{HULL}" alt="Squirrel" style="left:150px;top:150px;width:240px;height:180px">'
              '<div class="abs num" style="left:0;right:0;top:390px;text-align:center;font-size:64px">{{count.vs}}</div>'
              '<div class="cap abs" style="left:0;right:0;top:470px;text-align:center;font-size:14px;color:#747BAD">Squirrel · lowest time wins</div></div></div>')
    pos = [["70px", "330px"], ["1290px", "330px"], ["70px", "440px"], ["1290px", "440px"]]
    body = (FRAME + header(70, 112) + BACK + jade + ruby + centre + row + drawer +
            intensity(690, 836, 540, False) +
            start_btn(690, 950, 540) + line(690, 1028, 540, "center") +
            '<div class="abs" style="left:1290px;top:560px;width:560px;font-size:15px;color:#747BAD;text-align:right">Press a seat to change its pilot or level. Press an open seat to add an AI.</div>')
    return page("Rev 162 B - Versus: two team columns facing across the game's poster, an AI row slides open - interactive", body,
                {"pos": pos, "openHint": "Add AI"})

# =================================================================================== C
def board_C():
    pos = [[f"{130 + i*420}px", "0px"] for i in range(4)]
    vessel = (
        '<sc-for list="{{seats}}" as="s" hint-placeholder-count="4">'
        '<div class="abs" style="left:{{s.x}};top:0;width:400px;height:470px">'
        '<button class="pick abs" type="button" onClick="{{s.press}}" aria-label="{{s.seatNo}}" style="inset:0"></button>'
        '<span class="abs" style="left:40px;top:270px;width:320px;height:70px;border-radius:50%;background:radial-gradient(ellipse,{{s.pool}},rgba(0,0,0,0) 70%);box-shadow:inset 0 0 0 3px {{s.col}},0 0 26px {{s.glow}};opacity:{{s.bright}};pointer-events:none"></span>'
        f'<sc-if value="{{{{s.filled}}}}" hint-placeholder-value="true"><img class="hull abs" src="{HULL}" alt="Squirrel" style="left:40px;top:40px;width:320px;height:250px;transform:translateY({{{{s.lift}}}});transition:transform .2s;pointer-events:none"></sc-if>'
        f'<sc-if value="{{{{s.open}}}}" hint-placeholder-value="true"><img class="hull abs" src="{HULL}" alt="" style="left:40px;top:40px;width:320px;height:250px;opacity:.18;filter:grayscale(1);pointer-events:none"><span class="abs cap" style="left:0;right:0;top:150px;text-align:center;font-size:18px;pointer-events:none">+ Add AI</span></sc-if>'
        '<sc-if value="{{s.hasFace}}" hint-placeholder-value="true"><img class="oct face abs" src="{{s.src}}" alt="" style="left:30px;top:362px;width:60px;height:60px;pointer-events:none"></sc-if>'
        '<div class="abs ell" style="left:104px;top:364px;width:280px;font-size:22px;pointer-events:none">{{s.name}}</div>'
        '<div class="cap abs" style="left:104px;top:398px;font-size:13px;color:#747BAD;pointer-events:none">{{s.role}}</div>'
        '<span class="abs" style="left:30px;top:440px;width:340px;height:2px;background:{{s.ring}};pointer-events:none"></span>'
        '</div></sc-for>')
    tray = ('<div class="abs" style="left:0;top:790px;width:1920px;height:290px;background:rgba(0,4,31,.95);box-shadow:inset 0 1px 0 #434C89"></div>'
            '<div class="abs" style="left:130px;top:812px;display:flex;align-items:baseline;gap:12px"><span class="lab" style="color:#E6E9FF">{{tray.seatNo}}</span><span style="font-size:15px;color:#747BAD">{{tray.title}}</span></div>'
            f'<sc-if value="{{{{tray.isAi}}}}" hint-placeholder-value="true"><div class="abs rise" style="left:130px;top:850px">{faces(70, 12)}</div>'
            f'<div class="abs rise" style="left:790px;top:850px"><div class="lab">Difficulty</div><div style="margin-top:10px">{plates("diffs", "d")}</div><div class="lab" style="margin-top:18px">Team</div><div style="margin-top:10px">{team_plates()}</div></div>'
            '<button class="btn sm def abs" type="button" onClick="{{tray.remove}}" style="left:790px;top:1010px"><span class="kc">X</span>Remove</button></sc-if>'
            f'<sc-if value="{{{{tray.isHuman}}}}" hint-placeholder-value="true"><div class="abs rise" style="left:130px;top:850px"><div class="lab">Your team</div><div style="margin-top:10px">{team_plates()}</div></div></sc-if>'
            '<sc-if value="{{tray.isFriend}}" hint-placeholder-value="true"><div class="abs rise" style="left:130px;top:856px;font-size:18px">{{tray.name}} picks their own team.</div></sc-if>')
    body = (FRAME + header(130, 112) + BACK +
            '<div class="abs" style="left:130px;top:196px;font-size:17px;color:#747BAD">Find the fastest path to the crystal by skimming trails · lowest time wins</div>' +
            intensity(1290, 186, 560) +
            f'<div class="abs" style="left:0;top:270px;width:1920px;height:480px">{vessel}</div>' + tray +
            start_btn(1390, 900, 400) + line(1390, 980, 400, "left"))
    return page("Rev 162 C - Hangar line: the vessels stand in a row, press the vessel, an AI tray rises - interactive", body, {"pos": pos})

# =================================================================================== D
def board_D():
    pos = [["0px", f"{i*100}px"] for i in range(4)]
    rows = (
        '<sc-for list="{{seats}}" as="s" hint-placeholder-count="4">'
        '<div class="abs sl" style="left:0;top:{{s.y}};width:640px;height:88px;background:{{s.edge}};padding:1px;box-sizing:border-box">'
        '<div class="sl" style="position:relative;width:100%;height:100%;background:#0B0F2E">'
        '<button class="pick abs" type="button" onClick="{{s.press}}" aria-label="{{s.seatNo}}" style="inset:0"></button>'
        '<span class="abs" style="left:0;top:12px;width:4px;height:62px;background:{{s.col}};opacity:{{s.bright}}"></span>'
        '<div class="abs num" style="left:24px;top:26px;font-size:26px;color:#747BAD;pointer-events:none">{{s.i}}</div>'
        '<sc-if value="{{s.hasFace}}" hint-placeholder-value="true"><img class="oct face abs" src="{{s.src}}" alt="" style="left:66px;top:16px;width:54px;height:54px;pointer-events:none"></sc-if>'
        '<sc-if value="{{s.open}}" hint-placeholder-value="true"><span class="oct abs" style="left:66px;top:16px;width:54px;height:54px;background:#222645;pointer-events:none"></span></sc-if>'
        '<div class="abs ell" style="left:140px;top:14px;width:300px;font-size:24px;pointer-events:none">{{s.name}}</div>'
        '<div class="cap abs" style="left:140px;top:50px;font-size:13px;color:#747BAD;pointer-events:none">{{s.role}}</div>'
        '<div class="cap abs" style="right:28px;top:32px;font-size:13px;color:{{s.col}};pointer-events:none">{{s.team}}</div>'
        '</div></div></sc-for>')
    side = ('<div class="abs sl" style="left:1310px;top:200px;width:540px;height:690px;background:#434C89;padding:1px;box-sizing:border-box"><div class="sl panel" style="width:100%;height:100%"></div></div>'
            '<div class="abs" style="left:1340px;top:226px;display:flex;align-items:baseline;gap:12px"><span class="lab" style="color:#E6E9FF">{{tray.seatNo}}</span><span style="font-size:15px;color:#747BAD">{{tray.title}}</span></div>'
            '<img class="face abs" src="{{tray.src}}" alt="" style="left:1340px;top:262px;width:480px;height:200px">'
            '<div class="abs" style="left:1340px;top:474px;font-size:26px">{{tray.name}}</div>'
            '<sc-if value="{{tray.isAi}}" hint-placeholder-value="true"><div class="abs rise" style="left:1340px;top:520px">'
            f'{faces(48, 10, False)}'
            f'<div class="lab" style="margin-top:20px">Difficulty</div><div style="margin-top:10px">{plates("diffs", "d")}</div>'
            f'<div class="lab" style="margin-top:20px">Team</div><div style="margin-top:10px;display:flex;gap:30px;align-items:center">{team_plates()}'
            '<button class="btn sm def" type="button" onClick="{{tray.remove}}"><span class="kc">X</span>Remove</button></div></div></sc-if>'
            f'<sc-if value="{{{{tray.isHuman}}}}" hint-placeholder-value="true"><div class="abs rise" style="left:1340px;top:530px"><div class="lab">Your team</div><div style="margin-top:10px">{team_plates()}</div></div></sc-if>'
            '<sc-if value="{{tray.isFriend}}" hint-placeholder-value="true"><div class="abs rise" style="left:1340px;top:530px;font-size:18px;color:#747BAD">Marlo picks their own team and is ready.</div></sc-if>')
    game = (f'<div class="abs sl" style="left:70px;top:200px;width:520px;height:292px;background:#434C89;padding:1px;box-sizing:border-box"><div class="sl" style="position:relative;width:100%;height:100%;overflow:hidden"><img src="{ART}" alt="Skim Race" style="width:100%;height:100%;object-fit:cover"></div></div>'
            '<div class="abs" style="left:70px;top:516px;width:520px;font-size:18px">Find the fastest path to the crystal by skimming trails.</div>'
            '<div class="abs" style="left:70px;top:578px;width:520px;font-size:15px;color:#747BAD">Squirrel · lowest time wins · 1 - 4 pilots</div>' +
            intensity(70, 640, 520, False))
    body = (FRAME + header() + BACK + game +
            '<div class="lab abs" style="left:640px;top:200px">Pilots</div><div class="abs num" style="left:1120px;top:200px;width:160px;text-align:right;font-size:15px;color:#747BAD">{{count.filled}} · {{count.vs}}</div>'
            f'<div class="abs" style="left:640px;top:236px;width:640px;height:400px">{rows}</div>' +
            start_btn(640, 826, 640) + line(640, 790, 640, "left"))
    body += side
    return page("Rev 162 D - Roster: application-like rows, the AI seat's details in a side panel - interactive", body, {"pos": pos})

# =================================================================================== E
def board_E():
    pos = [[f"{70 + i*290}px", "0px"] for i in range(4)]
    bar = (
        '<sc-for list="{{seats}}" as="s" hint-placeholder-count="4">'
        '<div class="abs sl" style="left:{{s.x}};top:0;width:276px;height:84px;background:{{s.edge}};padding:1px;box-sizing:border-box">'
        '<div class="sl" style="position:relative;width:100%;height:100%;background:rgba(0,4,31,.95)">'
        '<button class="pick abs" type="button" onClick="{{s.press}}" aria-label="{{s.seatNo}}" style="inset:0"></button>'
        '<span class="abs" style="left:0;bottom:0;width:100%;height:3px;background:{{s.col}};opacity:{{s.bright}}"></span>'
        '<sc-if value="{{s.hasFace}}" hint-placeholder-value="true"><img class="oct face abs" src="{{s.src}}" alt="" style="left:14px;top:14px;width:54px;height:54px;pointer-events:none"></sc-if>'
        '<sc-if value="{{s.open}}" hint-placeholder-value="true"><span class="oct abs" style="left:14px;top:14px;width:54px;height:54px;background:#222645;display:flex;align-items:center;justify-content:center;pointer-events:none"><svg width="20" height="20" viewBox="0 0 20 20"><path d="M10 2v16M2 10h16" stroke="#E6E9FF" stroke-width="2"/></svg></span></sc-if>'
        '<div class="abs ell" style="left:82px;top:16px;width:180px;font-size:19px;pointer-events:none">{{s.short}}</div>'
        '<div class="cap abs ell" style="left:82px;top:46px;width:180px;font-size:12px;color:#747BAD;pointer-events:none">{{s.role}}</div>'
        '</div></div></sc-for>')
    tray = ('<sc-if value="{{tray.isAi}}" hint-placeholder-value="true"><div class="abs rise" style="left:70px;top:700px;width:1150px;height:200px">'
            '<div class="sl" style="position:absolute;inset:0;background:#434C89;padding:1px;box-sizing:border-box"><div class="sl panel" style="width:100%;height:100%"></div></div>'
            '<div class="abs" style="left:24px;top:18px;display:flex;align-items:baseline;gap:12px"><span class="lab" style="color:#E6E9FF">{{tray.seatNo}}</span><span style="font-size:15px;color:#747BAD">{{tray.title}}</span></div>'
            f'<div class="abs" style="left:24px;top:52px">{faces(64, 10)}</div>'
            f'<div class="abs" style="left:640px;top:52px"><div class="lab">Difficulty</div><div style="margin-top:10px">{plates("diffs", "d")}</div><div style="margin-top:16px;display:flex;gap:20px">{team_plates()}<button class="btn sm def" type="button" onClick="{{{{tray.remove}}}}" style="height:36px"><span class="kc">X</span>Remove</button></div></div>'
            '</div></sc-if>')
    body = (FRAME +
            f'<img src="{ART}" alt="Skim Race" style="position:absolute;left:0;top:84px;width:1920px;height:996px;object-fit:cover">'
            '<div class="abs" style="left:0;top:84px;width:1920px;height:996px;background:linear-gradient(90deg,rgba(0,4,31,.9) 0%,rgba(0,4,31,.35) 45%,rgba(0,4,31,0) 70%),linear-gradient(180deg,rgba(0,4,31,0) 55%,rgba(0,4,31,.95) 100%)"></div>' +
            header(70, 130).replace('font-size:46px', 'font-size:72px') + BACK +
            '<div class="abs" style="left:70px;top:250px;width:620px;font-size:22px">Find the fastest path to the crystal by skimming trails.</div>'
            '<div class="abs" style="left:70px;top:320px;font-size:16px;color:#747BAD">Squirrel · lowest time wins · 1 - 4 pilots</div>' +
            '<div class="abs" style="left:70px;top:376px"><span class="btn sm def" style="pointer-events:none"><span class="kc">Y</span>Fly it first</span></div>' +
            intensity(1290, 820, 560) +
            tray +
            f'<div class="abs" style="left:0;top:940px;width:1240px;height:90px">{bar}</div>' +
            start_btn(1290, 940, 560, 84) + line(1290, 1036, 560, "left"))
    return page("Rev 162 E - Cinema: the game fills the screen, a slim seat bar and START along the foot - interactive", body, {"pos": pos})

# =================================================================================== F
def board_F():
    pos = [["0px", "0px"], ["284px", "0px"], ["0px", "150px"], ["284px", "150px"]]
    chips = (
        '<sc-for list="{{seats}}" as="s" hint-placeholder-count="4">'
        '<div class="abs sl" style="left:{{s.x}};top:{{s.y}};width:270px;height:132px;background:{{s.edge}};padding:1px;box-sizing:border-box">'
        '<div class="sl" style="position:relative;width:100%;height:100%;background:#0B0F2E">'
        '<button class="pick abs" type="button" onClick="{{s.press}}" aria-label="{{s.seatNo}}" style="inset:0"></button>'
        '<span class="abs" style="left:0;top:0;width:100%;height:3px;background:{{s.col}};opacity:{{s.bright}}"></span>'
        '<sc-if value="{{s.hasFace}}" hint-placeholder-value="true"><img class="oct face abs" src="{{s.src}}" alt="" style="left:18px;top:30px;width:72px;height:72px;pointer-events:none"></sc-if>'
        '<sc-if value="{{s.open}}" hint-placeholder-value="true"><span class="oct abs" style="left:18px;top:30px;width:72px;height:72px;background:#222645;opacity:.7;pointer-events:none"></span></sc-if>'
        '<div class="abs ell" style="left:104px;top:36px;width:150px;font-size:20px;pointer-events:none">{{s.name}}</div>'
        '<div class="cap abs" style="left:104px;top:68px;width:150px;font-size:12px;line-height:1.5;color:#747BAD;pointer-events:none">{{s.role}}</div>'
        '</div></div></sc-for>')
    rule = ('<div class="abs sl" style="left:1230px;top:200px;width:620px;height:300px;background:#434C89;padding:1px;box-sizing:border-box"><div class="sl panel" style="width:100%;height:100%"></div></div>'
            '<div class="lab abs" style="left:1262px;top:226px;color:#E6E9FF">Open seats</div>'
            f'<div class="abs" style="left:1262px;top:258px">{plates("fills", "f")}</div>'
            '<div class="lab abs" style="left:1262px;top:322px">AI level for every AI</div>'
            f'<div class="abs" style="left:1262px;top:354px">{plates("defDiffs", "g")}</div>'
            '<div class="abs" style="left:1262px;top:418px;width:560px;font-size:15px;color:#747BAD;line-height:1.5">AI pilots join the team with fewer pilots and are dealt from the roster. Friends who join take an AI\'s seat.</div>')
    seat_panel = ('<div class="abs sl" style="left:1230px;top:520px;width:620px;height:370px;background:#434C89;padding:1px;box-sizing:border-box"><div class="sl panel" style="width:100%;height:100%"></div></div>'
                  '<div class="abs" style="left:1262px;top:544px;display:flex;align-items:baseline;gap:12px"><span class="lab" style="color:#E6E9FF">{{tray.seatNo}}</span><span style="font-size:15px;color:#747BAD">{{tray.name}}</span></div>'
                  '<sc-if value="{{tray.isAi}}" hint-placeholder-value="true"><div class="abs rise" style="left:1262px;top:584px">'
                  '<div style="display:flex;gap:16px;align-items:center"><img class="oct face" src="{{tray.src}}" alt="" style="width:84px;height:84px">'
                  '<div><div style="font-size:15px;color:#747BAD">Dealt from the roster</div><button class="btn sm def" type="button" onClick="{{tray.shuffle}}" style="margin-top:10px;height:36px"><span class="kc">Y</span>Another pilot</button></div></div>'
                  f'<div class="lab" style="margin-top:18px">This AI only</div><div style="margin-top:10px">{plates("diffs", "d")}</div>'
                  f'<div style="margin-top:16px;display:flex;gap:24px">{team_plates()}<button class="btn sm def" type="button" onClick="{{{{tray.remove}}}}" style="height:36px"><span class="kc">X</span>Leave open</button></div></div></sc-if>' +
                  you_body(1262, 590, 560))
    body = (FRAME + header() + BACK + preview(70, 200, 560, 316) +
            '<div class="abs" style="left:70px;top:540px;width:560px;font-size:18px">Find the fastest path to the crystal by skimming trails.</div>'
            '<div class="abs" style="left:70px;top:600px;font-size:15px;color:#747BAD">Squirrel · lowest time wins · 1 - 4 pilots</div>' +
            intensity(70, 660, 560, False) +
            '<div class="lab abs" style="left:660px;top:200px;width:554px;text-align:right">{{count.vs}}</div>' +
            '<div class="lab abs" style="left:660px;top:200px">Seats</div>'
            f'<div class="abs" style="left:660px;top:236px;width:580px;height:300px">{chips}</div>' +
            rule + seat_panel + start_btn(1230, 930, 620) + line(1230, 906, 620, "center"))
    return page("Rev 162 F - Fill rule: decide once how open seats fill, press a seat only to change one - interactive", body,
                {"pos": pos, "rule": True, "openHint": "Stays empty"})

# =================================================================================== Compare (static fragments)
def compare():
    def card(x, y, letter, name, inner):
        return (f'<div class="abs sl" style="left:{x}px;top:{y}px;width:580px;height:410px;background:#434C89;padding:1px;box-sizing:border-box"><div class="sl panel" style="position:relative;width:100%;height:100%;overflow:hidden">'
                f'<div class="abs" style="left:22px;top:16px;display:flex;gap:12px;align-items:baseline"><span style="font-size:30px">{letter}</span><span class="cap" style="font-size:15px;color:#747BAD">{name}</span></div>'
                f'{inner}</div></div>')
    P = PILOTS
    def face(src, x, y, s, edge="#222645"):
        return f'<span class="oct abs" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px;padding:2px;background:{edge}"><img class="oct face" src="{src}" alt="" style="width:{s}px;height:{s}px;display:block"></span>'
    def stplates(x, y, names, on=1):
        out = f'<div class="abs" style="left:{x}px;top:{y}px;display:flex;gap:6px">'
        for j, n in enumerate(names):
            o = j == on
            out += f'<span class="plate" style="height:30px;padding:0 10px;font-size:12px;background:{"rgba(0,212,255,.16)" if o else "rgba(0,4,31,.78)"};box-shadow:inset 0 0 0 1px {"#00D4FF" if o else "#434C89"};color:{"#E6E9FF" if o else "#747BAD"}">{n}</span>'
        return out + '</div>'
    LV = ["Easy", "Medium", "Hard", "Legendary"]
    row6 = lambda x, y, s, g: ''.join(face(p["src"], x + j*(s+g), y, s, "#00D4FF" if j == 0 else "#222645") for j, p in enumerate(P))
    A = (face(P[0]["src"], 40, 70, 80, "#00D4FF") + '<span class="abs" style="left:30px;top:160px;width:104px;height:22px;border-radius:50%;box-shadow:inset 0 0 0 2px #00D4FF"></span>'
         '<div class="abs" style="left:150px;top:84px;font-size:20px">Zeko · AI · Medium</div><div class="abs" style="left:150px;top:114px;font-size:14px;color:#747BAD">under the lineup, in the same panel</div>'
         + row6(40, 210, 56, 12) + stplates(40, 300, LV) + '<div class="abs" style="left:40px;top:350px;font-size:14px;color:#747BAD">Pilot, difficulty and team, one card</div>')
    Bc = ('<div class="abs sl" style="left:30px;top:66px;width:520px;height:70px;background:#00D4FF;padding:1px;box-sizing:border-box"><div class="sl" style="width:100%;height:100%;background:#0B0F2E"></div></div>'
          + face(P[0]["src"], 46, 76, 46) + '<div class="abs" style="left:110px;top:86px;font-size:20px">Zeko Mirethorn</div>'
          '<div class="abs" style="left:30px;top:140px;width:520px;height:220px;box-shadow:inset 0 0 0 1px #434C89"></div>'
          + row6(50, 160, 52, 12) + stplates(50, 300, LV) + '<div class="abs" style="left:30px;top:372px;font-size:14px;color:#747BAD">the row opens down in its team column</div>')
    Cc = (f'<img class="hull abs" src="{HULL}" alt="" style="left:140px;top:60px;width:300px;height:150px"><span class="abs" style="left:150px;top:190px;width:280px;height:40px;border-radius:50%;box-shadow:inset 0 0 0 3px #00D4FF,0 0 20px rgba(0,212,255,.4)"></span>'
          '<div class="abs" style="left:0;top:250px;width:580px;height:160px;background:rgba(0,4,31,.95);box-shadow:inset 0 1px 0 #434C89"></div>'
          + row6(30, 268, 52, 10) + stplates(30, 350, LV))
    Dc = ('<div class="abs" style="left:30px;top:66px;width:250px">' + ''.join(
              f'<div class="sl" style="height:58px;margin-bottom:8px;background:{"#00D4FF" if j==2 else "#222645"};padding:1px;box-sizing:border-box"><div class="sl" style="height:100%;background:#0B0F2E;display:flex;align-items:center;gap:10px;padding-left:12px;font-size:16px">{n}</div></div>'
              for j, n in enumerate(["Kestrel", "Marlo", "Zeko · AI", "Open seat"])) + '</div>'
          f'<img class="face abs" src="{P[0]["src"]}" alt="" style="left:300px;top:66px;width:250px;height:110px">'
          + ''.join(face(p["src"], 300 + j*42, 190, 34, "#00D4FF" if j == 0 else "#222645") for j, p in enumerate(P)) + stplates(300, 250, ["Easy", "Med", "Hard", "Leg."])
          + '<div class="abs" style="left:300px;top:300px;width:250px;font-size:14px;color:#747BAD">the rows stay put; details sit beside them</div>')
    Ec = (f'<img src="{ART}" alt="" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.55">'
          '<div class="abs" style="left:20px;top:120px;width:540px;height:150px;background:rgba(0,4,31,.95);box-shadow:inset 0 0 0 1px #434C89"></div>'
          + row6(36, 134, 48, 10) + stplates(36, 214, LV) +
          ''.join(f'<div class="abs" style="left:{20 + j*136}px;top:300px;width:128px;height:60px;background:rgba(0,4,31,.95);box-shadow:inset 0 0 0 1px {"#00D4FF" if j==2 else "#434C89"}"></div>' for j in range(4)))
    Fc = ('<div class="lab abs" style="left:30px;top:70px;color:#E6E9FF">Open seats</div>' + stplates(30, 98, ["Fill with AI", "Leave open"], 0)
          + '<div class="lab abs" style="left:30px;top:150px">AI level for every AI</div>' + stplates(30, 178, LV)
          + face(P[0]["src"], 30, 240, 70, "#00D4FF") + '<div class="abs" style="left:120px;top:250px;font-size:18px">Zeko, dealt</div>'
          '<span class="btn sm def abs" style="left:120px;top:282px;height:34px;pointer-events:none"><span class="kc">Y</span>Another pilot</span>'
          '<div class="abs" style="left:30px;top:340px;width:520px;font-size:14px;color:#747BAD">one rule for every open seat; a seat is pressed only to change it</div>')
    body = (FRAME.split('<nav')[0] +
            '<div class="abs" style="left:70px;top:40px;font-size:36px">Rev 162 - how each option sets up an AI seat</div>'
            '<div class="abs" style="left:70px;top:92px;font-size:17px;color:#747BAD">The same seat in all six: the third seat, an AI on team Jade. What you press, and where its pilot, difficulty and team are chosen.</div>'
            + card(70, 150, "A", "Pedestal and card (recommended)", A) + card(670, 150, "B", "Versus: the row opens", Bc)
            + card(1270, 150, "C", "Hangar line: the tray rises", Cc) + card(70, 590, "D", "Roster: the side panel", Dc)
            + card(670, 590, "E", "Cinema: over the seat bar", Ec) + card(1270, 590, "F", "Fill rule, then a seat", Fc))
    return page("Rev 162 - the AI seat set-up of all six, side by side", body, None, logic=False)

# =================================================================================== Notes
def notes():
    col = lambda x, w, title, items: (f'<div class="abs" style="left:{x}px;top:150px;width:{w}px"><div class="lab" style="color:#E6E9FF">{title}</div>'
                                       + ''.join(f'<div style="margin-top:14px;font-size:17px;line-height:1.5;color:#C9CDEA">{t}</div>' for t in items) + '</div>')
    body = ('<div class="abs" style="left:0;top:0;width:1920px;height:900px;background:radial-gradient(1200px 700px at 50% 30%,#0A1040 0%,#00041F 60%,#00010A 100%)"></div>'
            '<div class="abs" style="left:70px;top:50px;font-size:36px">Rev 162 notes - the lobby and AI seat selection</div>' +
            col(70, 560, "The reading", [
                "Asked (Shombith, 2026-12-02): rework the lobby and AI seat selection, six variations; \"Lobby and AI seat selection can use the same thread\".",
                "The lobby drawn is the game configure window every arcade card opens (built as Rev 20 G): the party's seats, the open seats you fill with an AI, intensity and START. The Voyages crew lobby is not this round.",
                "Same content on every board: Skim Race on Squirrel, four seats in two teams - Kestrel (you, host), Marlo (a friend, ready), one AI, one open seat. Every board is live: press a seat, add or remove an AI, change its pilot, difficulty and team, intensity, START."]) +
            col(680, 560, "The recommendation: A", [
                "A keeps what was picked and built (the pedestal lineup, the preview on the left, no invite button, no hold to launch) and fixes the one thing it lacks: what an AI seat is. Press a seat and its card opens under the lineup in the same panel.",
                "B and D read best for teams; C and E are the most game-like; F is the fastest when you just want a full match. Pick any, or mix: for example A's lineup with F's fill rule.",
                "START is Ruby (the style guide's commit colour; the build still draws the old lime slab)."]) +
            col(1290, 560, "What it changes in the build", [
                "New: an AI seat has a named pilot you pick from the roster. Today the match draws its own pilot at spawn and the seat says \"AI pilot\". Picking one means the seat's pilot is sent to the match.",
                "Difficulty moves from one row for all AIs to each AI seat (F keeps one level for all, with a per-seat override).",
                "Teams stay Jade and Ruby here; a card that allows Gold shows a third plate. Built through author_menu_configure.py after the pick.",
                "Awaiting a pick."]))
    return page("Rev 162 - notes: the reading, the recommendation and what it changes in the build", body, None, w=1920, h=900, logic=False)


OUT = {"R162A": board_A, "R162B": board_B, "R162C": board_C, "R162D": board_D, "R162E": board_E, "R162F": board_F,
       "R162Compare": compare, "R162Notes": notes}
for k, f in OUT.items():
    (ROOT / f"{k}.dc.html").write_text(f().replace('hint-placeholder-value="true"', 'hint-placeholder-val="{{ true }}"'))
    print("wrote", k)
