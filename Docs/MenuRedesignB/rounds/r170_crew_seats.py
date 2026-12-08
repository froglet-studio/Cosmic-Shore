#!/usr/bin/env python3
"""Crew seats in the lobby: several people in one multi-seat vessel (the Orca's helm and three gunners), four ways.
Built on the lobby window picked and built in Rev 164 (E / C, PR 2530 and 2534): intensity, the lineup, the picked
seat's card with Difficulty and Domain, START under the card. No team set-ups, no PILOTS row.
Usage: python3 r170_crew_seats.py <root> [REV]; writes R<REV>{Compare,A,B,C,D,Notes}.dc.html into <root>/project."""
import json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
BOARD = HERE.parent / "board"
ROOT = pathlib.Path(sys.argv[1]) / "project"
REV = sys.argv[2] if len(sys.argv) > 2 else "170"

SRC = (BOARD / "R164CArena.dc.html").read_text()
HELMET = SRC[SRC.index("<helmet>"):SRC.index("</helmet>") + len("</helmet>")]
BODY = SRC[SRC.index('<div class="abs st-pill" style="inset:0">'):]
# the sea, its lines and the nav band, exactly as the picked lobby draws them
BACKDROP = BODY[len('<div class="abs st-pill" style="inset:0">'):BODY.index('<div class="lab abs" style="left:70px;top:112px">')]

ORCA = "/_blob/5b14830befc41893b06eb95d14675ecb"      # Assets/_Graphics/CardImages/Orca_large.png
CARDART = "/_blob/56c4f115dead98c6e42d46ef08a53c84"   # Assets/_Graphics/ARCADE/CardBackgrounds/DepthCharge.png

HELMET = HELMET.replace("</style>", """
.tile{position:relative;box-sizing:border-box;border:0;margin:0;padding:0;cursor:pointer;background:rgba(0,1,10,.45);color:#E6E9FF;font:inherit;text-align:left;border-radius:10px;box-shadow:inset 0 0 0 1px var(--e)}
.tile:focus-visible,.hot:focus-visible{outline:2px solid #00D4FF;outline-offset:3px}
.tile::before{content:"";position:absolute;inset:0;border-radius:10px;background:rgba(0,212,255,.14);opacity:var(--on);pointer-events:none;transition:opacity .2s}
.tile>*{pointer-events:none}
.av{border-radius:50%;object-fit:cover;object-position:50% 28%;display:block}
.aip{border-radius:50%;display:flex;align-items:center;justify-content:center;box-sizing:border-box;box-shadow:inset 0 0 0 1px #434C89;background:#0B1033;font-family:'Chakra Petch',sans-serif;font-weight:600;letter-spacing:.08em;color:#747BAD}
.tag{font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:10px;letter-spacing:.12em;text-transform:uppercase;padding:2px 7px;border-radius:9px}
.hot{position:absolute;border:0;padding:0;margin:0;cursor:pointer;background:none;border-radius:50%}
.hull{object-fit:contain;filter:drop-shadow(0 6px 14px rgba(0,0,0,.6))}
.line{transition:opacity .2s}
</style>""")

GLYPHS = [  # stroke icons for the four seats' ROLES (never an element mark)
    '<circle cx="12" cy="12" r="7.5"/><circle cx="12" cy="12" r="2"/><path d="M12 4.5v5.5M12 14v5.5M4.5 12h5.5M14 12h5.5"/>',
    '<circle cx="12" cy="12" r="7"/><path d="M12 2v6M12 16v6M2 12h6M16 12h6"/><circle cx="12" cy="12" r="1" fill="currentColor"/>',
    '<path d="M3 8h13M3 12h15M3 16h13"/><path d="M18 6v12"/><path d="M20 9v6"/>',
    '<circle cx="11" cy="14" r="6.5"/><path d="M15.5 9.5l3-3M18 4l1 1.5L21 5"/>',
]

D = {
    "HUMANS": [{"name": "Kestrel", "src": "/_blob/6234ddf544446ce2d9819ab2c4b3fe2f"},
               {"name": "Marlo", "src": "/_blob/33c92039cd60a8bdc4631a11cb3ddaa0"},
               {"name": "Sable", "src": "/_blob/c808cbce876b74d70d104ae5e7702ac9"},
               {"name": "Tern", "src": "/_blob/64bd1cda0075af2b382362c66381510a"}],
    "PILOTS": [{"name": "Zeko", "src": "/_blob/fe1892ef44f9673f76673254239bfdbc"},
               {"name": "Haradek", "src": "/_blob/c6318b978c38aa46362f4e2fb76f81e1"},
               {"name": "Rosh", "src": "/_blob/5bdd6be749a0289b2377c8f42df4aaec"},
               {"name": "Jorin", "src": "/_blob/74e77ae905dbccda70d65c9099a435c1"},
               {"name": "Ekora", "src": "/_blob/a28bb54c507ad51ccc21465ecfc62100"},
               {"name": "Obelo", "src": "/_blob/dc0cc6561a522a6d1462a8b30aadcd32"}],
    # SO_Class_Orca: SeatCount 4; OrcaCrew: helm Time, sniper Space, fast gun Mass, bomb Charge
    "SEATS": [{"name": "Helm", "el": "Time", "does": "Flies the hull"},
              {"name": "Sniper", "el": "Space", "does": "Long scoped shot"},
              {"name": "Fast gun", "el": "Mass", "does": "Rounds that lay prisms"},
              {"name": "Bomb", "el": "Charge", "does": "Throw, then burst"}],
    "DOM": {"Jade": "#00D4FF", "Ruby": "#A600FF", "Gold": "#FFAE00"},
    "DOMS": ["Jade", "Ruby", "Gold"],
    "DIFF": ["Easy", "Medium", "Hard", "Legendary"],
    "MAX": 9,
    # who sits where at rest: all four of you in Orca 1, an AI crew in Orca 2, one hull open
    "HULLS": [{"dom": "Jade", "d": 1, "crew": [{"k": "you", "h": 0}, {"k": "friend", "h": 1}, {"k": "friend", "h": 3}, {"k": "friend", "h": 2}]},
              {"dom": "Ruby", "d": 1, "crew": [{"k": "ai", "p": 0}, {"k": "ai", "p": 1}, {"k": "ai", "p": 2}, {"k": "ai", "p": 3}]}],
    "W": {"ready": "Every seat is set. Seats no one holds are flown by the AI.",
          "asked": "Asked {name} to swap seats with you. It happens when they say yes.",
          "swapped": "{name} said yes: you swapped seats.",
          "moved": "You moved to the {seat}. The AI took the seat you left.",
          "launching": "Launching...", "startBtn": "Start", "launchingBtn": "Launching",
          "hint": "D-pad left and right still change seats in the match."},
}

# Hotspots on Orca_large.png for option B, as a fraction of the picture (helm, sniper, fast gun, bomb)
HOT = [[0.86, 0.47], [0.43, 0.29], [0.21, 0.31], [0.76, 0.80]]

LOGIC = r"""
const D = __D__;
const HOT = __HOT__;

class Component extends DCLogic {
  constructor(props) {
    super(props);
    this.state = { hulls: JSON.parse(JSON.stringify(D.HULLS)), sh: 0, ss: 0, ask: -1, msg: '', inten: 1, started: 0 };
  }
  freePilot(hulls) {
    const used = [];
    hulls.forEach(h => h.crew.forEach(c => { if (c.k === 'ai') used.push(c.p); }));
    for (let p = 0; p < D.PILOTS.length; p++) if (used.indexOf(p) < 0) return p;
    return 0;
  }
  where(hulls) {
    for (let i = 0; i < hulls.length; i++) for (let j = 0; j < hulls[i].crew.length; j++) if (hulls[i].crew[j].k === 'you') return [i, j];
    return [0, 0];
  }
  pick(i, j) {
    const st = this.state;
    const hulls = JSON.parse(JSON.stringify(st.hulls));
    const c = hulls[i].crew[j];
    const me = this.where(hulls);
    const key = i * 10 + j;
    if (c.k === 'you') { this.setState({ sh: i, ss: j, msg: '', started: 0 }); return; }
    if (c.k === 'friend') {
      const name = D.HUMANS[c.h].name;
      if (st.ask !== key) { this.setState({ sh: i, ss: j, ask: key, msg: D.W.asked.replace('{name}', name), started: 0 }); return; }
      hulls[me[0]].crew[me[1]] = c;               // they said yes: the two of you trade places
      hulls[i].crew[j] = { k: 'you', h: 0 };
      this.setState({ hulls: hulls, sh: i, ss: j, ask: -1, msg: D.W.swapped.replace('{name}', name), started: 0 });
      return;
    }
    // an AI seat: you take it, and the AI takes the seat you left
    hulls[me[0]].crew[me[1]] = { k: 'ai', p: c.p };
    hulls[i].crew[j] = { k: 'you', h: 0 };
    this.setState({ hulls: hulls, sh: i, ss: j, ask: -1, msg: D.W.moved.replace('{seat}', D.SEATS[j].name), started: 0 });
  }
  hull(i) {
    const me = this.where(this.state.hulls);
    this.setState({ sh: i, ss: i === me[0] ? me[1] : 0, ask: -1, msg: '', started: 0 });
  }
  addHull() {
    const hulls = JSON.parse(JSON.stringify(this.state.hulls));
    if (hulls.length >= 3) return;
    const used = [];
    hulls.forEach(h => h.crew.forEach(c => { if (c.k === 'ai') used.push(c.p); }));
    const free = [];
    for (let p = 0; p < D.PILOTS.length; p++) if (used.indexOf(p) < 0) free.push(p);
    const crew = [0, 1, 2, 3].map(j => ({ k: 'ai', p: free.length ? free[j % free.length] : j }));
    hulls.push({ dom: 'Gold', d: 1, crew: crew });
    this.setState({ hulls: hulls, sh: hulls.length - 1, ss: 0, ask: -1, msg: '', started: 0 });
  }
  removeHull(i) {
    const hulls = this.state.hulls.filter((h, k) => k !== i);
    this.setState({ hulls: hulls, sh: 0, ss: 0, ask: -1, msg: '', started: 0 });
  }
  dom(t) {
    const hulls = JSON.parse(JSON.stringify(this.state.hulls));
    hulls[this.state.sh].dom = t;
    this.setState({ hulls: hulls, started: 0 });
  }
  diff(d) {
    const hulls = JSON.parse(JSON.stringify(this.state.hulls));
    hulls[this.state.sh].d = d;
    this.setState({ hulls: hulls, started: 0 });
  }
  inten(n) { this.setState({ inten: n, started: 0 }); }
  start() { this.setState({ started: 1 }); }
  renderVals() {
    const st = this.state;
    const me = this.where(st.hulls);
    const occ = (c) => {
      if (c.k === 'ai') return { name: D.PILOTS[c.p].name, src: D.PILOTS[c.p].src, ai: true, human: false, role: 'AI', you: false };
      return { name: D.HUMANS[c.h].name, src: D.HUMANS[c.h].src, ai: false, human: true, role: c.k === 'you' ? 'You' : 'Friend', you: c.k === 'you' };
    };
    const hulls = st.hulls.map((h, i) => {
      const on = i === st.sh, col = D.DOM[h.dom];
      const people = h.crew.filter(c => c.k !== 'ai').length;
      const crew = h.crew.map((c, j) => {
        const o = occ(c), key = i * 10 + j, picked = on && j === st.ss;
        const hx = HOT[j];
        return Object.assign(o, {
          seat: D.SEATS[j].name, el: D.SEATS[j].el, does: D.SEATS[j].does,
          g0: j === 0, g1: j === 1, g2: j === 2, g3: j === 3,
          asked: st.ask === key, picked: picked,
          on: picked ? '1' : '0', edge: picked ? '#00D4FF' : (c.k === 'you' ? '#E6E9FF' : '#434C89'),
          ring: picked ? '#00D4FF' : (o.you ? '#E6E9FF' : (o.ai ? '#434C89' : col)),
          op: o.ai ? '0.72' : '1', hx: Math.round(hx[0] * 250 - 22) + 'px', hy: Math.round(hx[1] * 250 - 22) + 'px',
          tagBg: o.you ? '#E6E9FF' : 'rgba(0,0,0,0)', tagTx: o.you ? '#00041F' : '#747BAD', tagEdge: o.you ? '#E6E9FF' : '#434C89',
          verb: o.you ? 'Your seat' : (o.ai ? 'Sit here' : (st.ask === key ? 'Asked' : 'Ask to swap')),
          verbTx: o.you ? '#E6E9FF' : (o.ai ? '#00D4FF' : '#C9CDEA'),
          press: () => this.pick(i, j) });
      });
      return { i: i, name: 'Orca ' + (i + 1), dom: h.dom, col: col, pool: col + '40', soft: col + '22', on: on,
        edge: on ? '#00D4FF' : '#222645', lift: on ? '-6px' : '0px', x: (i * 104) + 'px', x2: (i * 196) + 'px',
        aboard: people ? people + (people === 1 ? ' person' : ' people') : 'AI crew', people: people, crew: crew,
        mine: i === me[0], removable: i > 0 && people === 0,
        press: () => this.hull(i), remove: () => this.removeHull(i) };
    });
    const cur = hulls[st.sh];
    const seat = cur.crew[st.ss];
    const hasAi = st.hulls[st.sh].crew.some(c => c.k === 'ai');
    const plate = on => ({ text: on ? '#E6E9FF' : '#747BAD', on: on ? '1' : '0' });
    const diffs = D.DIFF.map((n, j) => Object.assign({ name: n, press: () => this.diff(j) }, plate(st.hulls[st.sh].d === j)));
    const domains = D.DOMS.map(t => {
      const on = cur.dom === t;
      const n = st.hulls.filter(h => h.dom === t).length;
      return { name: t, col: D.DOM[t], soft: D.DOM[t] + '2E', onv: on ? '1' : '0', text: on ? '#E6E9FF' : '#C9CDEA',
        count: n ? n + (n === 1 ? ' hull' : ' hulls') : '', press: () => this.dom(t) };
    });
    const pips = [0, 1, 2, 3].map(n => ({ n: String(n + 1), lit: n <= st.inten ? '#E6E9FF' : '#222645',
      text: n === st.inten ? '#E6E9FF' : '#747BAD', op: n > 2 ? '0.4' : '1', press: () => (n > 2 ? null : this.inten(n)) }));
    const seatsTotal = st.hulls.reduce((n, h) => n + h.crew.length, 0);
    const humans = st.hulls.reduce((n, h) => n + h.crew.filter(c => c.k !== 'ai').length, 0);
    let line = st.msg || D.W.ready;
    if (st.started) line = D.W.launching;
    return {
      hulls: hulls, cur: cur, seat: seat, diffs: diffs, domains: domains, pips: pips,
      card: { hasAi: hasAi, noAi: !hasAi, addX: (st.hulls.length * 104) + 'px', head: cur.name, sub: cur.dom + ' · ' + cur.aboard, seatHead: seat.seat + ' · ' + seat.el,
        canAdd: st.hulls.length < 3, mineHere: cur.mine },
      count: { line: st.hulls.length + ' Orcas · ' + humans + ' of you aboard · ' + seatsTotal + ' seats' },
      line: line, hint: D.W.hint, start: () => this.start(), add: () => this.addHull(),
      startLabel: st.started ? D.W.launchingBtn : D.W.startBtn
    };
  }
}
"""


def logic():
    return LOGIC.replace("__D__", json.dumps(D)).replace("__HOT__", json.dumps(HOT))


def glyph(var, size=20, color="currentColor"):
    out = ""
    for k, g in enumerate(GLYPHS):
        out += (f'<sc-if value="{{{{{var}.g{k}}}}}" hint-placeholder-val="{{{{ true }}}}">'
                f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.6" '
                f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{g}</svg></sc-if>')
    return out


def face(var, size):
    """The occupant: a person's round face, or an AI pilot's face dimmed with a small AI plate."""
    return (f'<span style="position:relative;display:block;width:{size}px;height:{size}px;flex:none">'
            f'<img class="av" src="{{{{{var}.src}}}}" alt="" style="width:{size}px;height:{size}px;opacity:{{{{{var}.op}}}};box-shadow:0 0 0 2px {{{{{var}.ring}}}}">'
            f'<sc-if value="{{{{{var}.ai}}}}" hint-placeholder-val="{{{{ true }}}}"><span class="aip" style="position:absolute;right:-4px;bottom:-4px;width:20px;height:20px;font-size:8px">AI</span></sc-if>'
            '</span>')


def row(label, inner, y, h=46):
    return (f'<div class="abs" style="left:32px;top:{y}px;width:556px;height:{h}px;display:flex;align-items:center;gap:16px">'
            f'<span class="lab" style="width:110px;flex:none">{label}</span><div style="flex:1;display:flex;align-items:center">{inner}</div></div>')


def choices(lst, var):
    return (f'<div class="grp" style="gap:8px"><sc-for list="{{{{{lst}}}}}" as="{var}" hint-placeholder-count="4">'
            f'<button class="ch" type="button" onClick="{{{{{var}.press}}}}" style="--on:{{{{{var}.on}}}};--tx:{{{{{var}.text}}}}"><span>{{{{{var}.name}}}}</span></button></sc-for></div>')


DOMAIN_TILES = ('<div style="display:flex;gap:8px;flex:1"><sc-for list="{{domains}}" as="t" hint-placeholder-count="3">'
                '<button class="dt" type="button" onClick="{{t.press}}" style="flex:1;height:42px;--c:{{t.col}};--tint:{{t.soft}};--on:{{t.onv}};--tx:{{t.text}}">'
                '<span class="dot"></span><span class="cap" style="font-size:13px">{{t.name}}</span><span class="num" style="margin-left:auto;font-size:12px;color:#747BAD">{{t.count}}</span></button></sc-for></div>')


def domain_rows(y):
    return (f'<sc-if value="{{{{card.hasAi}}}}" hint-yes>{row("AI seats", choices("diffs", "d"), y)}{row("Domain", DOMAIN_TILES, y + 52)}</sc-if>'
            f'<sc-if value="{{{{card.noAi}}}}" hint-yes>{row("Domain", DOMAIN_TILES, y)}</sc-if>')


def card_frame(inner, label="Crews"):
    """The right column: the lobby's card (620 x 690), intensity on top as built, START under it."""
    return ('<div class="abs sl" style="left:0;top:0;width:620px;height:690px;background:#434C89;padding:1px;box-sizing:border-box">'
            '<div class="sl panel" style="width:100%;height:100%"></div></div>'
            '<div class="abs" style="left:32px;top:24px;width:556px;display:flex;align-items:center;gap:12px">'
            '<span class="lab" style="width:110px">Intensity</span><span class="kc">LB</span>'
            '<sc-for list="{{pips}}" as="p" hint-placeholder-count="4"><button class="pick" type="button" onClick="{{p.press}}" aria-label="Intensity {{p.n}}" '
            'style="width:40px;height:34px;display:flex;flex-direction:column;align-items:center;gap:4px;opacity:{{p.op}}">'
            '<span class="num" style="font-size:16px;color:{{p.text}}">{{p.n}}</span><span style="width:32px;height:4px;background:{{p.lit}}"></span></button></sc-for>'
            '<span class="kc">RB</span></div>'
            '<div class="abs" style="left:32px;top:74px;width:556px;height:1px;background:#222645"></div>'
            f'<div class="lab abs" style="left:32px;top:92px">{label}</div>'
            '<div class="abs num" style="left:228px;top:92px;width:360px;text-align:right;font-size:14px;color:#747BAD">{{count.line}}</div>'
            + inner)


def hull_pedestals(y, w=104):
    """The lineup as built, one pedestal per HULL: the Orca on its domain pool, its crew as four small faces."""
    return (f'<div class="abs" style="left:32px;top:{y}px;width:556px;height:170px">'
            '<sc-for list="{{hulls}}" as="h" hint-placeholder-count="2">'
            f'<div class="abs" style="left:{{{{h.x}}}};top:0;width:{w - 8}px;height:170px;transform:translateY({{{{h.lift}}}});transition:transform .2s">'
            '<button class="pick abs" type="button" onClick="{{h.press}}" aria-label="{{h.name}}" style="inset:0"></button>'
            f'<span class="abs" style="left:4px;top:62px;width:{w - 16}px;height:22px;border-radius:50%;background:radial-gradient(ellipse,{{{{h.pool}}}},rgba(0,0,0,0) 70%);box-shadow:inset 0 0 0 2px {{{{h.col}}}};pointer-events:none"></span>'
            f'<img class="abs hull" src="{ORCA}" alt="" style="left:{(w - 8 - 72) // 2}px;top:0;width:72px;height:72px;pointer-events:none">'
            '<sc-if value="{{h.on}}" hint-yes><span class="abs" style="left:14px;right:14px;top:92px;height:2px;background:#00D4FF;pointer-events:none"></span></sc-if>'
            f'<div class="abs" style="left:0;top:102px;width:{w - 8}px;display:flex;justify-content:center;gap:3px;pointer-events:none">'
            '<sc-for list="{{h.crew}}" as="c" hint-placeholder-count="4">'
            '<img class="av" src="{{c.src}}" alt="" style="width:20px;height:20px;opacity:{{c.op}};box-shadow:0 0 0 1px {{c.ring}}"></sc-for></div>'
            f'<div class="abs ell" style="left:0;top:130px;width:{w - 8}px;text-align:center;font-size:15px;pointer-events:none">{{{{h.name}}}}</div>'
            f'<div class="cap abs ell" style="left:0;top:152px;width:{w - 8}px;text-align:center;font-size:11px;color:#747BAD;pointer-events:none">{{{{h.aboard}}}}</div>'
            '<sc-if value="{{h.removable}}" hint-yes><button class="rm" type="button" onClick="{{h.remove}}" aria-label="Take this Orca out" style="left:70px;top:0">'
            '<svg width="10" height="10" viewBox="0 0 10 10" aria-hidden="true"><path d="M1 1l8 8M9 1L1 9" stroke="#E6E9FF" stroke-width="1.6"/></svg></button></sc-if>'
            '</div></sc-for>'
            '<sc-if value="{{card.canAdd}}" hint-yes>'
            f'<button class="pick abs" type="button" onClick="{{{{add}}}}" aria-label="Add an AI Orca" style="left:{{{{card.addX}}}};top:0;width:{w - 8}px;height:170px">'
            f'<span class="oct abs" style="left:{(w - 8 - 62) // 2}px;top:6px;width:62px;height:62px;background:#434C89"><span class="oct abs" style="left:2px;top:2px;width:58px;height:58px;background:#00041F;display:flex;align-items:center;justify-content:center">'
            '<svg width="24" height="24" viewBox="0 0 26 26" aria-hidden="true"><path d="M13 3v20M3 13h20" stroke="#E6E9FF" stroke-width="2"/></svg></span></span>'
            f'<span class="abs ell" style="left:0;top:130px;width:{w - 8}px;text-align:center;font-size:15px;color:#C9CDEA">Open</span>'
            f'<span class="cap abs" style="left:0;top:152px;width:{w - 8}px;text-align:center;font-size:11px;color:#747BAD">Add an Orca</span></button></sc-if>'
            '</div>')


def hull_head(y):
    return (f'<div class="abs" style="left:32px;top:{y}px;width:556px;display:flex;align-items:center;gap:12px">'
            '<span style="width:10px;height:10px;border-radius:3px;background:{{cur.col}}"></span>'
            '<span class="lab" style="color:#E6E9FF">{{card.head}}</span>'
            '<span class="ell" style="font-size:15px;color:#C9CDEA">{{card.sub}}</span></div>')


# ---------- A: a Crew row on the card ----------
def card_a():
    tiles = ('<div style="display:flex;gap:10px;width:556px"><sc-for list="{{cur.crew}}" as="c" hint-placeholder-count="4">'
             '<button class="tile" type="button" onClick="{{c.press}}" aria-label="{{c.seat}}" style="flex:1;height:150px;--on:{{c.on}};--e:{{c.edge}}">'
             '<span class="abs" style="left:12px;top:12px;color:#C9CDEA;display:flex">' + glyph("c", 20) + '</span>'
             '<span class="abs" style="left:40px;top:10px;font-size:15px">{{c.seat}}</span>'
             '<span class="cap abs" style="left:40px;top:31px;font-size:10px;color:#747BAD">{{c.el}}</span>'
             '<span class="abs" style="left:12px;top:62px;display:flex;align-items:center;gap:10px;width:110px">' + face("c", 40) +
             '<span class="ell" style="font-size:14px;color:#E6E9FF;width:60px">{{c.name}}</span></span>'
             '<span class="cap abs" style="left:12px;bottom:12px;font-size:10px;color:{{c.verbTx}}">{{c.verb}}</span>'
             '</button></sc-for></div>')
    inner = (hull_pedestals(122) + '<div class="abs" style="left:32px;top:302px;width:556px;height:1px;background:#222645"></div>'
             + hull_head(318) + f'<div class="abs" style="left:32px;top:352px">{tiles}</div>' + domain_rows(520))
    return card_frame(inner)


# ---------- B: the seats on the hull itself ----------
def card_b():
    stage = ('<div class="abs" style="left:32px;top:340px;width:556px;height:250px">'
             '<div class="abs" style="left:0;top:0;width:250px;height:250px;border-radius:50%;background:radial-gradient(circle,{{cur.soft}},rgba(0,0,0,0) 68%)"></div>'
             f'<img class="abs hull" src="{ORCA}" alt="Orca" style="left:0;top:0;width:250px;height:250px">'
             '<sc-for list="{{cur.crew}}" as="c" hint-placeholder-count="4">'
             '<button class="hot" type="button" onClick="{{c.press}}" aria-label="{{c.seat}}" style="left:{{c.hx}};top:{{c.hy}};width:44px;height:44px">'
             + face("c", 40).replace('display:block;width:40px', 'display:block;margin:2px;width:40px') + '</button></sc-for>'
             '<div class="abs" style="left:270px;top:0;width:286px;display:flex;flex-direction:column;gap:6px">'
             '<sc-for list="{{cur.crew}}" as="c" hint-placeholder-count="4">'
             '<button class="tile" type="button" onClick="{{c.press}}" aria-label="{{c.seat}}" style="height:58px;display:flex;align-items:center;gap:10px;padding:0 12px;--on:{{c.on}};--e:{{c.edge}}">'
             '<span style="color:#C9CDEA;display:flex">' + glyph("c", 18) + '</span>'
             '<span style="display:flex;flex-direction:column;width:92px"><span style="font-size:14px">{{c.seat}}</span><span class="cap" style="font-size:10px;color:#747BAD">{{c.el}}</span></span>'
             '<span style="display:flex;flex-direction:column;flex:1;align-items:flex-end"><span class="ell" style="font-size:14px;max-width:110px">{{c.name}}</span><span class="cap" style="font-size:10px;color:{{c.verbTx}}">{{c.verb}}</span></span>'
             '</button></sc-for></div></div>')
    inner = (hull_pedestals(122) + '<div class="abs" style="left:32px;top:302px;width:556px;height:1px;background:#222645"></div>'
             + hull_head(312) + stage
             + f'<div class="abs" style="left:32px;top:604px;width:556px">{choices_inline()}</div>')
    return card_frame(inner)


def choices_inline():
    """B keeps the card short: the hull's Domain tiles, and the AI seats' difficulty as one small line under them."""
    return (DOMAIN_TILES.replace('flex:1"', 'width:556px"')
            + '<sc-if value="{{card.hasAi}}" hint-yes><div style="margin-top:10px;display:flex;align-items:center;gap:12px"><span class="lab" style="font-size:12px">AI seats</span>'
            + choices("diffs", "d") + '</div></sc-if>')


# ---------- C: crew rows in place of the lineup ----------
def card_c():
    rows = ('<div class="abs" style="left:32px;top:126px;width:556px;display:flex;flex-direction:column;gap:10px">'
            '<sc-for list="{{hulls}}" as="h" hint-placeholder-count="2">'
            '<div style="position:relative;height:104px;border-radius:12px;background:rgba(0,1,10,.4);box-shadow:inset 0 0 0 1px {{h.edge}}">'
            '<span class="abs" style="left:0;top:14px;bottom:14px;width:3px;border-radius:2px;background:{{h.col}}"></span>'
            '<button class="pick abs" type="button" onClick="{{h.press}}" aria-label="{{h.name}}" style="left:0;top:0;width:118px;height:104px">'
            f'<img class="abs hull" src="{ORCA}" alt="" style="left:18px;top:6px;width:64px;height:64px">'
            '<span class="abs" style="left:18px;top:70px;font-size:14px">{{h.name}}</span>'
            '<span class="cap abs" style="left:18px;top:88px;font-size:10px;color:#747BAD">{{h.dom}}</span></button>'
            '<div class="abs" style="left:118px;top:10px;right:10px;bottom:10px;display:flex;gap:8px">'
            '<sc-for list="{{h.crew}}" as="c" hint-placeholder-count="4">'
            '<button class="tile" type="button" onClick="{{c.press}}" aria-label="{{c.seat}}" style="flex:1;--on:{{c.on}};--e:{{c.edge}};background:none">'
            '<span class="abs" style="left:50%;top:8px;transform:translateX(-50%)">' + face("c", 40) + '</span>'
            '<span class="abs ell" style="left:4px;right:4px;top:54px;text-align:center;font-size:13px">{{c.name}}</span>'
            '<span class="abs" style="left:0;right:0;top:66px;display:flex;justify-content:center;align-items:center;gap:5px;color:#747BAD;height:16px">'
            + glyph("c", 13) + '<span class="cap" style="font-size:9px">{{c.seat}}</span></span>'
            '</button></sc-for></div></div></sc-for>'
            '<sc-if value="{{card.canAdd}}" hint-yes><button class="pick" type="button" onClick="{{add}}" aria-label="Add an AI Orca" style="height:46px;border-radius:12px;box-shadow:inset 0 0 0 1px #434C89;display:flex;align-items:center;justify-content:center;gap:10px;color:#C9CDEA">'
            '<svg width="16" height="16" viewBox="0 0 26 26" aria-hidden="true"><path d="M13 3v20M3 13h20" stroke="#E6E9FF" stroke-width="2"/></svg>'
            '<span class="cap" style="font-size:12px">Add an AI Orca</span></button></sc-if></div>')
    head = ('<div class="abs" style="left:32px;top:476px;width:556px;height:1px;background:#222645"></div>'
            '<div class="abs" style="left:32px;top:490px;width:556px;display:flex;align-items:center;gap:12px">'
            '<span style="width:10px;height:10px;border-radius:3px;background:{{cur.col}}"></span>'
            '<span class="lab" style="color:#E6E9FF">{{card.head}}</span><span class="ell" style="font-size:15px;color:#C9CDEA">{{card.seatHead}} · {{seat.does}}</span></div>')
    return card_frame(rows + head + domain_rows(526))


# ---------- D: join a crew, two hull cards side by side ----------
def card_d():
    cards = ('<div class="abs" style="left:32px;top:124px;width:556px;height:392px;display:flex;gap:12px;overflow-x:auto;overflow-y:hidden">'
             '<sc-for list="{{hulls}}" as="h" hint-placeholder-count="2">'
             '<div style="position:relative;flex:none;width:250px;height:388px;border-radius:12px;background:rgba(0,1,10,.42);box-shadow:inset 0 0 0 1px {{h.edge}};overflow:hidden">'
             '<span class="abs" style="left:0;right:0;top:0;height:3px;background:{{h.col}}"></span>'
             '<button class="pick abs" type="button" onClick="{{h.press}}" aria-label="{{h.name}}" style="left:0;top:0;right:0;height:120px">'
             '<span class="abs" style="left:50%;top:18px;width:140px;height:90px;transform:translateX(-50%);border-radius:50%;background:radial-gradient(ellipse,{{h.soft}},rgba(0,0,0,0) 70%)"></span>'
             f'<img class="abs hull" src="{ORCA}" alt="" style="left:14px;top:12px;width:96px;height:96px">'
             '<span class="abs" style="left:118px;top:38px;font-size:18px">{{h.name}}</span>'
             '<span class="cap abs" style="left:118px;top:64px;font-size:11px;color:#747BAD">{{h.dom}} · {{h.aboard}}</span></button>'
             '<div class="abs" style="left:10px;right:10px;top:126px;display:flex;flex-direction:column;gap:6px">'
             '<sc-for list="{{h.crew}}" as="c" hint-placeholder-count="4">'
             '<button class="tile" type="button" onClick="{{c.press}}" aria-label="{{c.seat}}" style="height:58px;display:flex;align-items:center;gap:10px;padding:0 10px;--on:{{c.on}};--e:{{c.edge}}">'
             + face("c", 34) +
             '<span style="display:flex;flex-direction:column;flex:1;min-width:0"><span class="ell" style="font-size:14px">{{c.name}}</span>'
             '<span style="display:flex;align-items:center;gap:5px;color:#747BAD;white-space:nowrap">' + glyph("c", 12) + '<span class="cap ell" style="font-size:10px">{{c.seat}} · {{c.el}}</span></span></span>'
             '<span class="cap" style="font-size:10px;color:{{c.verbTx}}">{{c.verb}}</span>'
             '</button></sc-for></div></div></sc-for></div>'
             '<sc-if value="{{card.canAdd}}" hint-yes><button class="pick abs" type="button" onClick="{{add}}" aria-label="Add an AI Orca" style="left:32px;top:522px;width:556px;height:40px;border-radius:10px;box-shadow:inset 0 0 0 1px #434C89;display:flex;align-items:center;justify-content:center;gap:10px;color:#C9CDEA">'
             '<svg width="14" height="14" viewBox="0 0 26 26" aria-hidden="true"><path d="M13 3v20M3 13h20" stroke="#E6E9FF" stroke-width="2"/></svg>'
             '<span class="cap" style="font-size:12px">Add an AI Orca</span></button></sc-if>')
    return card_frame(cards + domain_rows(574))


CARDS = {"A": card_a, "B": card_b, "C": card_c, "D": card_d}
TITLES = {
    "A": "Crew row: the lineup stays one pedestal a hull; the picked hull's four seats are tiles on the card (recommended)",
    "B": "On the hull: the Orca drawn on the card, each seat a face where its gun sits, the list beside it",
    "C": "Crew rows: the lineup becomes one row a hull, every seat a face in it",
    "D": "Join a crew: the hulls as two cards side by side, each with its four seats",
}


def page(title, body, logic_on=True, w=1920, h=1080):
    script = (f'<script type="text/x-dc" data-dc-script data-props=\'{{"$preview":{{"width":{w},"height":{h}}}}}\'>\n{logic()}</script>\n'
              if logic_on else f'<script type="text/x-dc" data-dc-script data-props=\'{{"$preview":{{"width":{w},"height":{h}}}}}\'>\nclass Component extends DCLogic {{ renderVals() {{ return {{}}; }} }}\n</script>\n')
    return ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            f'<title>{title}</title>\n<script src="./support.js"></script>\n</head>\n<body>\n<x-dc>\n{HELMET}\n'
            f'<div style="width: {w}px; height: {h}px; position: relative; overflow: hidden; background: #00041F; color: #E6E9FF; font-family: \'Aldrich\', \'Chakra Petch\', sans-serif">\n'
            f'{body}\n</div>\n</x-dc>\n{script}</body>\n</html>\n')


def window(card_html):
    """The whole configure window, as built, with the picked option's card on the right."""
    return ('<div class="abs st-pill" style="inset:0">' + BACKDROP +
            '<div class="lab abs" style="left:70px;top:112px">Arcade</div>'
            '<div class="abs" style="left:70px;top:134px;font-size:46px">Depth Charge</div>'
            '<button class="btn sm def abs" type="button" style="right:70px;top:128px;height:40px"><span class="kc">B</span>Back</button>'
            '<div class="abs sl" style="left:70px;top:200px;width:1100px;height:620px;background:#434C89;padding:1px;box-sizing:border-box">'
            '<div class="sl" style="position:relative;width:100%;height:100%;overflow:hidden;background:#00010A">'
            f'<img src="{CARDART}" alt="Depth Charge" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">'
            '<div class="abs" style="left:20px;bottom:18px;display:flex;align-items:center;gap:12px"><span class="btn sm def" style="pointer-events:none"><span class="kc">Y</span>Fly</span>'
            '<span style="font-size:15px;color:#C9CDEA">or double-tap the picture</span></div></div></div>'
            '<div class="abs" style="left:70px;top:850px;width:1100px"><div style="font-size:24px">Raid the rival forest with bombs.</div>'
            '<div style="font-size:16px;color:#747BAD;margin-top:8px">Orcas only · four seats a hull · 1 - 9 pilots · two or three teams</div></div>'
            f'<div class="abs" style="left:1230px;top:200px;width:620px;height:690px">{card_html}</div>'
            '<div class="abs ell" style="left:1230px;top:900px;width:620px;text-align:center;font-size:15px;color:#C9CDEA">{{line}}</div>'
            '<button class="btn commit abs" type="button" onClick="{{start}}" style="left:1230px;top:932px;width:620px;height:64px;font-size:22px;letter-spacing:.3em"><span class="kc">A</span>{{startLabel}}</button>'
            '<div class="abs" style="left:1230px;top:1008px;width:620px;text-align:center;font-size:13px;color:#747BAD">{{hint}}</div>'
            '</div>')


def compare():
    """The four cards side by side at 0.7, sharing one state: press a seat on one and every card shows it."""
    parts = ['<div class="abs" style="inset:0;background:radial-gradient(1200px 700px at 50% 30%,#0A1040 0%,#00041F 60%,#00010A 100%)"></div>',
             f'<div class="abs" style="left:70px;top:50px;font-size:34px">Rev {REV} compare - the four crew pickers, one shared state</div>',
             '<div class="abs" style="left:70px;top:100px;font-size:17px;color:#C9CDEA">Press a seat on any card: an AI seat moves you there, a friend\'s seat asks them to swap (press it again for their yes). Every card follows.</div>']
    for k, key in enumerate("ABCD"):
        x = 52 + k * 464
        parts.append(f'<div class="abs lab" style="left:{x}px;top:170px;color:#E6E9FF">{key} · {TITLES[key].split(":")[0]}</div>')
        parts.append(f'<div class="abs" style="left:{x}px;top:204px;width:620px;height:690px;transform:scale(.7);transform-origin:0 0">{CARDS[key]()}</div>')
    parts.append('<div class="abs" style="left:52px;top:700px;width:1816px;font-size:18px;color:#E6E9FF;text-align:center">{{line}}</div>')
    return page(f"Rev {REV} Compare - the four crew pickers side by side, one shared state - interactive", "".join(parts))


def notes():
    def col(x, title, items):
        return (f'<div class="abs" style="left:{x}px;top:130px;width:560px"><div class="lab" style="color:#E6E9FF">{title}</div>'
                + ''.join(f'<div style="margin-top:12px;font-size:16px;line-height:1.5;color:#C9CDEA">{t}</div>' for t in items) + '</div>')
    body = ('<div class="abs" style="left:0;top:0;width:1920px;height:1080px;background:radial-gradient(1200px 700px at 50% 30%,#0A1040 0%,#00041F 60%,#00010A 100%)"></div>'
            f'<div class="abs" style="left:70px;top:46px;font-size:34px">Rev {REV} notes - crew seats in the lobby: four of you in one Orca</div>' +
            col(70, "Asked", [
                "Shombith, 2026-12-08: \"There are vessels in the game which support multi seats like the orca but in the UI we have no way to have 4 players play the orca we have to find up a way for this\".",
                "Read as: in the lobby (the configure window every card opens), let several people of a party sit in one multi-seat hull, each in a named seat, before the match starts.",
                "Drawn on Depth Charge (Orcas only, 1 - 9 pilots, 2 - 3 teams). The same card works for every crew vessel: the Wrasse and Grouper, Goby and Pistol, Honeyguide and Ratel show two seats instead of four.",
                "Each option: Kestrel (you), Marlo, Tern and Sable all in Orca 1; Orca 2 an AI crew; one hull open. The Orca's seats are Helm (Time), Sniper (Space), Fast gun (Mass) and Bomb (Charge), from OrcaCrew."]) +
            col(680, "The four", [
                "A (recommended): the built lineup stays, one pedestal a hull, with its crew as four small faces; the picked hull's seats are four tiles on the card. Smallest change to what players have, and it reads at a glance who sits where.",
                "B: the Orca drawn on the card with a face on each gun, and the seat list beside it. The most game-like; the hull picture must come from the hull's own render.",
                "C: the lineup becomes one row a hull with every seat a face in it. Everyone in the match is visible at once; the rows grow with hull count (three at most here).",
                "D: two hull cards side by side, 'join a crew'. Best for a party picking teams; a third hull peeks in from the right and scrolls.",
                "Rules on every option: press an AI seat and you take it (the AI takes the seat you left); press a friend's seat and it asks them to swap; the host adds or removes AI hulls; Domain belongs to the hull, so a crew is always one team; Difficulty sets the hull's AI seats and hides when people fill every seat."]) +
            col(1290, "Game-side work any option needs", [
                "1. A crew seat per party member in the lobby's synced state (hull slot + seat index) beside the domain and vessel it already syncs, written by the host, with the swap-request RPC.",
                "2. Spawn one hull per crew, not one per human: the seat-0 person owns it; the others join as riders at match start (CrewStations' Ride, which today is offered only in freestyle and a running arena match: open it for a lobby-made crew in every mode).",
                "3. MaxPlayersAllowed counts people, so 9 people can be three full Orcas; spawn points, the end-condition counts and RaceTrailCap count hulls.",
                "4. Scoreboard and end screen: one row a hull, its crew's names under it. A rider who leaves gives the seat back to the AI; a rejoin puts them back in it.",
                "5. Party invite flow: a friend who joins mid-lobby lands in an AI seat of the host's hull if one is free.",
                "Not run in Unity. Awaiting a pick."]))
    return page(f"Rev {REV} notes - what was asked, the four, the game-side work", body, logic_on=False)


if __name__ == "__main__":
    ROOT.mkdir(parents=True, exist_ok=True)
    (ROOT / f"R{REV}Compare.dc.html").write_text(compare())
    for key in "ABCD":
        (ROOT / f"R{REV}{key}.dc.html").write_text(page(f"Rev {REV} {key} - {TITLES[key]} - interactive", window(CARDS[key]())))
    (ROOT / f"R{REV}Notes.dc.html").write_text(notes())
    print("wrote 6 boards for Rev", REV)
