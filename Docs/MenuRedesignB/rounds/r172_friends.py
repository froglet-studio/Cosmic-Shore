#!/usr/bin/env python3
"""Rev 172 - Friends: the halo and the tree kept, names clear of the lines, the game's own window (no blue wash), the
right Join / Invite on every row, and a new profile card. Four options (A crown, B trunk, C orbit, D edge fan), a
Compare board (the label against the bond; the one verb each row shows for every state) and a notes board.
Usage: python3 r172_friends.py <root> [REV]; writes R<REV>*.dc.html into <root>/project.
Content is the same on every option: you (Anvil) host Bandit and Arilia with one seat open; online are Belko (in a
party 2 / 4), Aane (alone in the menu) and Athara (in Skim Race). Every board is interactive: press a pilot for the
profile card, press its verb (Invite turns to Cancel, Join and Spectate say what they would do)."""
import json, math, pathlib, sys

ROOT = pathlib.Path(sys.argv[1]) / "project"
REV = sys.argv[2] if len(sys.argv) > 2 else "172"
B = "/_blob/"
SEA = B + "ff044b93110ad560f6cbc6c65fb5a63c"
AV = {"Anvil": B + "32329bdc1ad63c487ed67d8d833d2d4d", "Bandit": B + "571189abfac9da0c20aa08ba2f17027b",
      "Arilia": B + "ddb198fba979f0f3a5a6742ee8a98086", "Athara": B + "956a5115e35042583d2d0435f756e58e",
      "Belko": B + "768462cb6a18c80030bdf7ac06eba0b1", "Aane": B + "6ea83ab38545529821142325f57dd44c"}
CARDS = [("Hedgerow", B + "28cf5bd4248f6490eb566076c6421ba8"), ("Skim Race", B + "9848eacefb549b6f2e425c373d6f0a79"),
         ("Dog Fight", B + "453c644e68d8bca90284bffd0acc02ab"), ("Joust", B + "1ad93954a8f257cb0f1fbf55a140ed96"),
         ("Breakwater", B + "b09f6950126434d9fb0bf0e97c4a1245"), ("Longshot", B + "96e828f8d630c3f20db453f300067c09")]
JADE, RUBY, GOLD = "#00D4FF", "#A600FF", "#FFAE00"
DOM = {"jade": JADE, "ruby": RUBY, "gold": GOLD}
LIME = "#99FF80"

HELMET = """<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin="anonymous">
<link href="https://fonts.googleapis.com/css2?family=Aldrich&amp;family=Chakra+Petch:wght@500;600;700&amp;display=swap" rel="stylesheet">
<style>
body{margin:0;background:#00010A}
.abs{position:absolute}
.row{display:flex;align-items:center}
.lab{font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:#747BAD}
.lab.w{color:#E6E9FF}
.cap{font-family:'Chakra Petch',sans-serif;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:#E6E9FF}
.h1{font-size:44px;line-height:1;color:#E6E9FF}
.h2{font-size:28px;line-height:1.1;color:#E6E9FF}
.bd{font-size:17px;line-height:1.45;color:#B9C0EE}
.sm{font-size:14px;line-height:1.35;color:#8D95C8}
.ell{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.num{font-variant-numeric:tabular-nums}
.sl{clip-path:polygon(0 0,calc(100% - 14px) 0,100% 14px,100% 100%,14px 100%,0 calc(100% - 14px))}
.sls{clip-path:polygon(0 0,calc(100% - 10px) 0,100% 10px,100% 100%,10px 100%,0 calc(100% - 10px))}
.win{background:rgba(0,4,31,.9)}
.solid{background:rgba(0,4,31,.98);box-shadow:inset 0 0 0 1px #434C89,0 24px 60px rgba(0,1,10,.6)}
.edge{box-shadow:inset 0 0 0 1px #434C89}
.pic{overflow:hidden;background:#00010A}
.pic img{width:100%;height:100%;object-fit:cover;display:block}
.shade{background:linear-gradient(180deg,rgba(0,1,10,0) 40%,rgba(0,1,10,.92) 100%)}
.rule{height:1px;background:#262E66}
.dot{width:10px;height:10px;border-radius:50%;flex:none}
.btn{display:flex;align-items:center;justify-content:center;gap:10px;border:0;padding:0;cursor:pointer;font-family:'Chakra Petch',sans-serif;font-weight:700;letter-spacing:.16em;text-transform:uppercase;box-sizing:border-box}
.vb{width:120px;height:36px;font-size:14px}
.lime{background:#99FF80;color:#00041F}
.limeo{background:rgba(153,255,128,.08);box-shadow:inset 0 0 0 1.5px #99FF80;color:#99FF80}
.ghost{background:rgba(0,1,10,.55);box-shadow:inset 0 0 0 1px #747BAD;color:#E6E9FF}
.quiet{background:none;color:#747BAD;font-size:13px;letter-spacing:.14em;height:28px;padding:0 4px}
.quiet:hover{color:#E6E9FF}
.pick{position:absolute;inset:0;background:none;border:0;padding:0;cursor:pointer}
button:focus-visible{outline:2px solid #00D4FF;outline-offset:3px}
.chip{display:inline-flex;align-items:center;gap:8px;height:28px;padding:0 12px;border-radius:14px;box-shadow:inset 0 0 0 1px #434C89;font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:12px;letter-spacing:.1em;text-transform:uppercase;color:#B9C0EE;box-sizing:border-box}
/* the avatar: round, its ring on the edge, the halo behind at 1.3x (Rev 127 D) */
.av{position:relative;width:var(--d);height:var(--d);flex:none}
.av>*{position:absolute;box-sizing:border-box;border-radius:50%;pointer-events:none}
.av .face{inset:0;width:100%;height:100%;object-fit:cover}
.av .halo{width:calc(var(--d) * 1.3);height:calc(var(--d) * 1.3);left:calc(var(--d) * -0.15);top:calc(var(--d) * -0.15);background:radial-gradient(closest-side,var(--c) 0,var(--c) 76.9%,color-mix(in srgb,var(--c) 38%,transparent) 87.3%,transparent 100%);opacity:.45}
.av .base{inset:0;box-shadow:inset 0 0 0 calc(var(--d) * .016 + 1.6px) var(--c)}
.av.on .base{box-shadow:inset 0 0 0 calc(var(--d) * .016 + 1.6px) var(--c),0 0 0 3px #00041F,0 0 0 5px #00D4FF}
/* the central halo: the host inside a wide soft circle and two ripples (the one idle motion on the board) */
.crown{position:absolute;border-radius:50%;pointer-events:none}
.crown.glow{background:radial-gradient(closest-side,color-mix(in srgb,var(--c) 34%,transparent) 0,color-mix(in srgb,var(--c) 14%,transparent) 62%,transparent 100%)}
.crown.ring{box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--c) 55%,transparent)}
.crown.rp{box-shadow:inset 0 0 0 2px var(--c);animation:ripple 3.2s cubic-bezier(.22,1,.36,1) infinite}
.crown.rp2{animation-delay:-1.6s}
@keyframes ripple{0%{transform:scale(.62);opacity:.85}100%{transform:scale(1);opacity:0}}
.open{width:var(--d);height:var(--d);border-radius:50%;box-shadow:inset 0 0 0 1.5px #747BAD;display:flex;align-items:center;justify-content:center;box-sizing:border-box;flex:none}
.prow{position:absolute;box-sizing:border-box}
.prow.on{background:rgba(0,212,255,.06);box-shadow:inset 2px 0 0 #00D4FF}
.toast{position:absolute;box-sizing:border-box;padding:0 18px;height:44px;display:flex;align-items:center;gap:12px;background:rgba(0,1,10,.92);box-shadow:inset 0 0 0 1px #434C89;font-size:15px;color:#E6E9FF}
</style>
</helmet>"""

# ---------------------------------------------------------------- the logic every option shares
LOGIC = r"""
const AV = %(AV)s;
const DOM = %(DOM)s;
const DN = { jade: 'Jade', ruby: 'Ruby', gold: 'Gold' };
const OPT = '%(OPT)s';
const G = %(GEO)s;
const ME = { n: 'Anvil', d: 'jade' };
const PARTY = [{ n: 'Bandit', d: 'jade' }, { n: 'Arilia', d: 'ruby' }];
const ONLINE = [
  { n: 'Belko', d: 'jade', st: 'party', count: 2 },
  { n: 'Aane', d: 'ruby', st: 'menu' },
  { n: 'Athara', d: 'gold', st: 'match', game: 'Skim Race' },
];
const GROUPS = [['inv', 'You invited'], ['party', 'Join their party'], ['menu', 'In the menu'], ['match', 'In a match']];
function stOf(p, inv) { return inv[p.n] ? 'inv' : p.st; }
function lineOf(p, st) {
  if (st === 'inv') return 'Invite sent, waiting';
  if (st === 'party') return 'In a party · ' + p.count + ' / 4';
  if (st === 'match') return 'In ' + p.game;
  return 'In the menu';
}
function verbOf(st) {
  if (st === 'inv') return { w: 'Cancel', cls: 'ghost' };
  if (st === 'party') return { w: 'Join', cls: 'lime' };
  if (st === 'menu') return { w: 'Invite', cls: 'limeo' };
  return { w: 'Spectate', cls: 'ghost' };
}
function secondOf(st) {
  if (st === 'menu') return { w: 'Join their game', cls: 'ghost' };
  if (st === 'party') return { w: 'Invite to yours', cls: 'ghost' };
  return null;
}
function clamp(v, lo, hi) { return Math.max(lo, Math.min(hi, v)); }
class Component extends DCLogic {
constructor(p) { super(p); this.state = { sel: 'Belko', inv: {}, note: '' }; }
pick(n) { this.setState({ sel: n, note: '' }); }
act(n) {
  const st = this.state;
  const p = ONLINE.find((o) => o.n === n);
  if (!p) { this.setState({ note: 'Pick a pilot under Online to invite them to the open seat.' }); return; }
  const s = stOf(p, st.inv);
  const inv = Object.assign({}, st.inv);
  if (s === 'menu') { inv[n] = true; this.setState({ inv, sel: n, note: 'Invite sent to ' + n + '. It waits 60 s.' }); return; }
  if (s === 'inv') { inv[n] = false; this.setState({ inv, sel: n, note: 'Invite to ' + n + ' cancelled.' }); return; }
  if (s === 'party') { this.setState({ sel: n, note: 'Join ' + n + '’s party? You leave yours; Bandit takes the host.' }); return; }
  this.setState({ sel: n, note: 'Watching ' + n + ' in ' + p.game + '.' });
}
second(n) {
  const p = ONLINE.find((o) => o.n === n);
  if (!p) return;
  const s = stOf(p, this.state.inv);
  if (s === 'menu') { this.setState({ note: 'Join ' + n + '’s game? You leave your party; Bandit takes the host.' }); return; }
  this.setState({ note: 'Invite ' + n + ' to your party? They would leave theirs.' });
}
seat(p, role, on) {
  return { n: p.n, img: AV[p.n], c: DOM[p.d], role, on: on ? 'on' : '', pick: () => this.pick(p.n) };
}
card(rows, seats) {
  const st = this.state;
  const sel = st.sel;
  const o = ONLINE.find((x) => x.n === sel);
  let who, line, verb = null, sec = null, meta = [], anchor = 0;
  if (o) {
    const s = stOf(o, st.inv);
    who = o; line = lineOf(o, s); verb = verbOf(s); sec = secondOf(s);
    if (s === 'party') meta = [{ k: 'Party', v: o.count + ' / 4, ' + (4 - o.count) + ' seats open' }];
    if (s === 'match') meta = [{ k: 'Playing', v: o.game }, { k: 'Watch', v: 'Spectate joins as a viewer' }];
    if (s === 'menu') meta = [{ k: 'Party', v: 'Alone, hosting their own' }];
    if (s === 'inv') meta = [{ k: 'Invite', v: 'Sent, clears in 60 s' }];
    const r = rows.find((x) => x.n === sel);
    anchor = r ? r.cy : 0;
  } else {
    who = sel === 'Anvil' ? ME : PARTY.find((x) => x.n === sel) || PARTY[0];
    line = sel === 'Anvil' ? 'You · Host' : 'In your party';
    meta = [{ k: 'Party', v: '3 / 4, 1 seat open' }];
    const s = seats.find((x) => x.n === who.n);
    anchor = s ? s.cy : 0;
  }
  const top = clamp(anchor - G.cardLead, G.cardMin, G.cardMax);
  return {
    name: who.n, img: AV[who.n], c: DOM[who.d], dom: DN[who.d], line,
    friend: who.n !== 'Anvil', meta,
    hasVerb: !!verb, verb: verb || { w: '', cls: '' }, go: () => this.act(who.n),
    hasSec: !!sec, sec: sec || { w: '', cls: '' }, go2: () => this.second(who.n),
    top, ly: top + clamp(anchor - top, 24, 400),
  };
}
renderVals() {
  const st = this.state;
  // the online list: grouped by what you can do with each pilot, one verb per row
  const heads = [], rows = [];
  let y = G.listTop;
  for (const [key, title] of GROUPS) {
    const list = ONLINE.filter((p) => stOf(p, st.inv) === key);
    if (!list.length) continue;
    heads.push({ t: title, y });
    y += G.head;
    for (const p of list) {
      const s = stOf(p, st.inv);
      const on = st.sel === p.n;
      const h = G.row + (on ? G.open : 0);
      rows.push({
        n: p.n, img: AV[p.n], c: DOM[p.d], line: lineOf(p, s), y, h, cy: y + G.row / 2,
        on: on ? 'on' : '', av: on ? 'on' : '', open: on && G.open > 0,
        verb: verbOf(s), go: () => this.act(p.n), pick: () => this.pick(p.n),
        dash: s === 'inv' ? 'dashed' : 'solid',
      });
      y += h;
    }
  }
  const seats = [this.seat(ME, 'You · Host', st.sel === 'Anvil')]
    .concat(PARTY.map((p) => this.seat(p, 'In your party', st.sel === p.n)));
  for (const s of seats) s.cy = G.seatY[s.n];
  const card = this.card(rows, seats);
  return {
    heads, rows, me: seats[0], bandit: seats[1], arilia: seats[2], card,
    online: ONLINE.length, listEnd: y,
    trunkH: rows.length ? Math.max(0, rows[rows.length - 1].cy - G.trunkTop) : 0,
    hasNote: !!st.note, note: st.note,
    invite: () => this.act(''),
    leave: () => this.setState({ note: 'Leave the party? Bandit takes the host and keeps Arilia.' }),
  };
}
}
"""


def logic(opt, geo):
    return LOGIC % {"AV": json.dumps(AV), "DOM": json.dumps(DOM), "OPT": opt, "GEO": json.dumps(geo)}


def page(title, body, js, w=1920, h=1080):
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
<div style="width: {w}px; height: {h}px; box-sizing: border-box; position: relative; overflow: hidden; background: #00041F; color: #E6E9FF; font-family: 'Aldrich', 'Chakra Petch', sans-serif">
{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
{js}
</script>
</body>
</html>
"""


def static_logic():
    return "class Component extends DCLogic {\nrenderVals() {\nreturn {};\n}\n}"


# ---------------------------------------------------------------- shared pieces
def backdrop(win_left, dim=0.0):
    """The Home sea, the top nav and the Arcade window the drawer pushes (section 68): the real screen behind."""
    nav = "".join(f'<span class="lab{" w" if t == "HOME" else ""}" style="font-size:17px;letter-spacing:.16em">{t}</span>'
                  for t in ("CODEX", "HANGAR", "HOME", "ARK", "PORT"))
    w = 1880 - win_left
    cw = (w - 40 - 2 * 16) // 3
    cards = ""
    for i, (name, img) in enumerate(CARDS):
        x = 20 + (i % 3) * (cw + 16)
        y = 108 + (i // 3) * 300
        cards += (f'<div class="abs" style="left:{x}px;top:{y}px;width:{cw}px;height:284px">'
                  f'<div class="abs pic sl" style="inset:0"><img src="{img}" alt=""><div class="abs shade" style="inset:0"></div></div>'
                  f'<div class="abs sl edge" style="inset:0"></div>'
                  f'<div class="abs h2" style="left:16px;bottom:16px;font-size:24px">{name}</div></div>')
    dimmer = f'<div class="abs" style="inset:0;background:rgba(0,1,10,{dim})"></div>' if dim else ""
    return f"""<img src="{SEA}" alt="" class="abs" style="left:0;top:0;width:1920px;height:1080px;object-fit:cover;opacity:.55">
<div class="abs row" style="left:0;top:0;width:1920px;height:84px;background:rgba(0,1,10,.7);justify-content:center;gap:64px">{nav}</div>
<div class="abs" style="left:{win_left}px;top:100px;width:{w}px;height:960px">
  <div class="abs win sl edge" style="inset:0"></div>
  <div class="abs lab" style="left:20px;top:22px">Arcade</div>
  <div class="abs h2" style="left:20px;top:44px">All games</div>
  {cards}
</div>
{dimmer}"""


def avatar(img, c, d, cls="", alt=""):
    return (f'<div class="av {cls}" style="--c:{c};--d:{d}px"><div class="halo"></div>'
            f'<img class="face" src="{img}" alt="{alt}"><div class="base"></div></div>')


def crown(cx, cy, d, c=JADE):
    """The central halo circle: a soft disc 2.2x the avatar, a hairline ring and two slow ripples."""
    r = int(d * 1.1)
    box = f"left:{cx - r}px;top:{cy - r}px;width:{2 * r}px;height:{2 * r}px;--c:{c}"
    return (f'<div class="crown glow" style="{box}"></div><div class="crown ring" style="{box}"></div>'
            f'<div class="crown rp" style="{box}"></div><div class="crown rp rp2" style="{box}"></div>')


def seat_hole(key, cx, cy, d, label_side="below", name_w=150):
    """A party seat from renderVals ({{key.*}}): avatar centred on (cx, cy), its name and role on the side the bonds
    never reach. A transparent button over it picks the pilot for the profile card."""
    r = d // 2
    if label_side == "below":
        lab = (f'<div class="abs" style="left:{cx - name_w // 2}px;top:{cy + r + 16}px;width:{name_w}px;text-align:center;pointer-events:none">'
               f'<div class="cap ell" style="font-size:16px">{{{{{key}.n}}}}</div><div class="sm ell" style="margin-top:2px">{{{{{key}.role}}}}</div></div>')
    elif label_side == "right":
        lab = (f'<div class="abs" style="left:{cx + r + 18}px;top:{cy - 22}px;width:{name_w}px;pointer-events:none">'
               f'<div class="cap ell" style="font-size:16px">{{{{{key}.n}}}}</div><div class="sm ell" style="margin-top:2px">{{{{{key}.role}}}}</div></div>')
    else:  # left
        lab = (f'<div class="abs" style="left:{cx - r - 18 - name_w}px;top:{cy - 22}px;width:{name_w}px;text-align:right;pointer-events:none">'
               f'<div class="cap ell" style="font-size:16px">{{{{{key}.n}}}}</div><div class="sm ell" style="margin-top:2px">{{{{{key}.role}}}}</div></div>')
    return (f'<div class="abs" style="left:{cx - r}px;top:{cy - r}px">'
            f'<div class="av {{{{{key}.on}}}}" style="--c:{{{{{key}.c}}}};--d:{d}px"><div class="halo"></div>'
            f'<img class="face" src="{{{{{key}.img}}}}" alt="{{{{{key}.n}}}}"><div class="base"></div></div>'
            f'<button class="pick" type="button" aria-label="Profile" onClick="{{{{{key}.pick}}}}"></button></div>{lab}')


def open_seat(cx, cy, d, label_side="below"):
    r = d // 2
    plus = ('<svg width="26" height="26" viewBox="0 0 26 26" fill="none" stroke="#B9C0EE" stroke-width="2" '
            'stroke-linecap="round"><path d="M13 5v16M5 13h16"/></svg>')
    if label_side == "below":
        lab = (f'<div class="abs" style="left:{cx - 75}px;top:{cy + r + 16}px;width:150px;text-align:center;pointer-events:none">'
               f'<div class="cap" style="font-size:16px;color:#B9C0EE">Open seat</div><div class="sm" style="margin-top:2px">Invite a pilot</div></div>')
    elif label_side == "right":
        lab = (f'<div class="abs" style="left:{cx + r + 18}px;top:{cy - 22}px;width:150px;pointer-events:none">'
               f'<div class="cap" style="font-size:16px;color:#B9C0EE">Open seat</div><div class="sm" style="margin-top:2px">Invite a pilot</div></div>')
    else:
        lab = (f'<div class="abs" style="left:{cx - 75}px;top:{cy - r - 62}px;width:150px;text-align:center;pointer-events:none">'
               f'<div class="cap" style="font-size:16px;color:#B9C0EE">Open seat</div><div class="sm" style="margin-top:2px">Invite a pilot</div></div>')
    return (f'<button class="abs open" type="button" aria-label="Invite a pilot to the open seat" onClick="{{{{invite}}}}" '
            f'style="--d:{d}px;left:{cx - r}px;top:{cy - r}px;background:none;border:0;padding:0;cursor:pointer">{plus}</button>{lab}')


def bond(x1, y1, r1, x2, y2, r2, dashed=False, colour="#747BAD", width=1.5):
    """A line from circle 1's rim to circle 2's rim: it never runs under an avatar, and labels sit off its path."""
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    a = (x1 + ux * r1, y1 + uy * r1)
    b = (x2 - ux * r2, y2 - uy * r2)
    dash = ' stroke-dasharray="5 7"' if dashed else ""
    return (f'<line x1="{a[0]:.0f}" y1="{a[1]:.0f}" x2="{b[0]:.0f}" y2="{b[1]:.0f}" stroke="{colour}" '
            f'stroke-width="{width}"{dash} stroke-linecap="round"/>')


def svg(lines):
    return f'<svg class="abs" width="1920" height="1080" style="left:0;top:0;pointer-events:none">{"".join(lines)}</svg>'


def list_rows(x, w, verb_w=120, avatar_d=46):
    """The grouped online list from renderVals: group heads and rows at their computed y."""
    return f"""<sc-for list="{{{{heads}}}}" as="g" hint-placeholder-count="3"><div class="abs lab" style="left:{x}px;top:{{{{g.y}}}}px;width:{w}px;padding-top:10px">{{{{g.t}}}}</div></sc-for>
<sc-for list="{{{{rows}}}}" as="r" hint-placeholder-count="3"><div class="prow {{{{r.on}}}}" style="left:{x - 12}px;top:{{{{r.y}}}}px;width:{w + 24}px;height:{{{{r.h}}}}px">
  <button class="pick" type="button" aria-label="Profile" onClick="{{{{r.pick}}}}"></button>
  <div class="abs row" style="left:12px;top:12px;gap:14px;width:{w - verb_w - 20}px;pointer-events:none">
    <div class="av {{{{r.av}}}}" style="--c:{{{{r.c}}}};--d:{avatar_d}px"><div class="halo"></div><img class="face" src="{{{{r.img}}}}" alt="{{{{r.n}}}}"><div class="base"></div></div>
    <div style="min-width:0"><div class="cap ell" style="font-size:16px">{{{{r.n}}}}</div><div class="sm ell" style="margin-top:3px">{{{{r.line}}}}</div></div>
  </div>
  <button class="abs btn vb sls {{{{r.verb.cls}}}}" type="button" onClick="{{{{r.go}}}}" style="left:{w + 12 - verb_w}px;top:17px;width:{verb_w}px">{{{{r.verb.w}}}}</button>
</div></sc-for>"""


def card_body(w):
    """The new profile card: the pilot, their domain and friend tag, what they are doing, the ONE verb the row shows,
    the other thing you could do, and Report / Block kept small at the foot."""
    bw = w - 48
    return f"""<div class="abs row" style="left:24px;top:24px;gap:20px;width:{bw}px">
    <div class="av" style="--c:{{{{card.c}}}};--d:92px"><div class="halo"></div><img class="face" src="{{{{card.img}}}}" alt="{{{{card.name}}}}"><div class="base"></div></div>
    <div style="min-width:0">
      <div class="h2 ell">{{{{card.name}}}}</div>
      <div class="row" style="gap:8px;margin-top:10px"><span class="chip"><span class="dot" style="background:{{{{card.c}}}}"></span>{{{{card.dom}}}}</span><sc-if value="{{{{card.friend}}}}" hint-placeholder-val="{{{{ true }}}}"><span class="chip">Friend</span></sc-if></div>
    </div>
  </div>
  <div class="abs" style="left:24px;top:142px;width:{bw}px">
    <div class="bd" style="color:#E6E9FF">{{{{card.line}}}}</div>
    <div class="rule" style="margin:14px 0 6px"></div>
    <sc-for list="{{{{card.meta}}}}" as="m" hint-placeholder-count="2"><div class="row" style="justify-content:space-between;height:34px"><span class="lab">{{{{m.k}}}}</span><span class="sm" style="color:#B9C0EE">{{{{m.v}}}}</span></div></sc-for>
    <sc-if value="{{{{card.hasVerb}}}}" hint-placeholder-val="{{{{ true }}}}"><button class="btn sl {{{{card.verb.cls}}}}" type="button" onClick="{{{{card.go}}}}" style="width:{bw}px;height:50px;font-size:17px;margin-top:16px">{{{{card.verb.w}}}}</button></sc-if>
    <sc-if value="{{{{card.hasSec}}}}" hint-placeholder-val="{{{{ true }}}}"><button class="btn sls {{{{card.sec.cls}}}}" type="button" onClick="{{{{card.go2}}}}" style="width:{bw}px;height:40px;font-size:14px;margin-top:10px">{{{{card.sec.w}}}}</button></sc-if>
    <div class="row" style="justify-content:flex-end;gap:14px;margin-top:12px"><button class="btn quiet" type="button">Report</button><button class="btn quiet" type="button">Block</button></div>
  </div>"""


def toast(x, y, w):
    return (f'<sc-if value="{{{{hasNote}}}}" hint-placeholder-val="{{{{ false }}}}"><div class="toast sls" style="left:{x}px;top:{y}px;width:{w}px">'
            f'<span class="dot" style="background:#99FF80"></span><span class="ell">{{{{note}}}}</span></div></sc-if>')


def drawer_head(x, y, w, title_right):
    close = ('<svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="#E6E9FF" stroke-width="2" stroke-linecap="round">'
             '<path d="M3 9h12"/></svg>')
    return (f'<div class="abs lab w" style="left:{x}px;top:{y}px;font-size:15px">Friends</div>'
            f'<div class="abs lab" style="left:{x}px;top:{y + 24}px">{title_right}</div>'
            f'<button class="abs btn ghost sls" type="button" aria-label="Close the drawer" style="left:{x + w - 44}px;top:{y - 2}px;width:44px;height:40px">{close}</button>')


# ---------------------------------------------------------------- A: halo crown
def option_a():
    DX, DY, DW, DH = 16, 100, 600, 960
    host = (316, 262, 112)
    seats = [(136, 470), (316, 470), (496, 470)]
    d = 76
    lines = [bond(host[0], host[1], 66, sx, sy, d // 2 + 10, dashed=(i == 2)) for i, (sx, sy) in enumerate(seats)]
    geo = dict(listTop=652, head=36, row=70, open=0, trunkTop=0, cardLead=60, cardMin=110, cardMax=600,
               seatY={"Anvil": host[1], "Bandit": seats[0][1], "Arilia": seats[1][1]})
    body = backdrop(DX + DW + 24) + f"""
<div class="abs win sl edge" style="left:{DX}px;top:{DY}px;width:{DW}px;height:{DH}px"></div>
{drawer_head(40, 124, 552, "Party 3 / 4 · 3 online")}
{crown(host[0], host[1], host[2])}
{svg(lines)}
{seat_hole("me", host[0], host[1], host[2], "right", 150).replace(f"left:{host[0] + host[2] // 2 + 18}px", f"left:{host[0] + 132}px")}
{seat_hole("bandit", *seats[0], d)}
{seat_hole("arilia", *seats[1], d)}
{open_seat(*seats[2], d)}
<div class="abs row" style="left:40px;top:582px;width:552px;justify-content:space-between"><span class="sm">You host · 1 seat open</span><button class="btn ghost sls" type="button" onClick="{{{{leave}}}}" style="width:150px;height:32px;font-size:12px">Leave party</button></div>
<div class="abs rule" style="left:40px;top:634px;width:552px"></div>
{list_rows(40, 552)}
{toast(40, 996, 552)}
<div class="abs" style="left:616px;top:{{{{card.ly}}}}px;width:24px;height:1px;background:#00D4FF"></div>
<div class="abs solid sl" style="left:640px;top:{{{{card.top}}}}px;width:420px;height:400px">
  {card_body(420)}
</div>"""
    return body, geo


# ---------------------------------------------------------------- B: halo trunk
def option_b():
    DX, DY, DW, DH = 16, 100, 660, 960
    host = (120, 262, 88)
    tx = host[0]
    party_rows = [("bandit", 372), ("arilia", 444)]
    open_y = 516
    geo = dict(listTop=560, head=32, row=64, open=150, trunkTop=open_y, cardLead=0, cardMin=0, cardMax=2000,
               seatY={"Anvil": host[1], "Bandit": 372, "Arilia": 444})
    lines = [f'<line x1="{tx}" y1="{host[1] + 62}" x2="{tx}" y2="{open_y}" stroke="#747BAD" stroke-width="1.5"/>']
    for _, y in party_rows:
        lines.append(f'<line x1="{tx}" y1="{y}" x2="{tx + 54}" y2="{y}" stroke="#747BAD" stroke-width="1.5"/>')
    lines.append(f'<line x1="{tx}" y1="{open_y}" x2="{tx + 54}" y2="{open_y}" stroke="#747BAD" stroke-width="1.5" stroke-dasharray="5 7"/>')
    party = ""
    for key, y in party_rows:
        party += (f'<div class="prow {{{{{key}.on}}}}" style="left:{tx + 44}px;top:{y - 36}px;width:500px;height:72px">'
                  f'<button class="pick" type="button" aria-label="Profile" onClick="{{{{{key}.pick}}}}"></button>'
                  f'<div class="abs row" style="left:14px;top:10px;gap:16px;pointer-events:none">'
                  f'<div class="av {{{{{key}.on}}}}" style="--c:{{{{{key}.c}}}};--d:52px"><div class="halo"></div><img class="face" src="{{{{{key}.img}}}}" alt="{{{{{key}.n}}}}"><div class="base"></div></div>'
                  f'<div><div class="cap" style="font-size:16px">{{{{{key}.n}}}}</div><div class="sm" style="margin-top:3px">{{{{{key}.role}}}}</div></div></div></div>')
    plus = ('<svg width="20" height="20" viewBox="0 0 26 26" fill="none" stroke="#B9C0EE" stroke-width="2" stroke-linecap="round"><path d="M13 5v16M5 13h16"/></svg>')
    party += (f'<div class="abs row" style="left:{tx + 58}px;top:{open_y - 26}px;gap:16px">'
              f'<div class="open" style="--d:52px">{plus}</div><div><div class="cap" style="font-size:16px;color:#B9C0EE">Open seat</div>'
              f'<div class="sm" style="margin-top:3px">Invite someone below</div></div></div>')
    # the online part of the trunk (dashed) is drawn from renderVals so it ends at the last row, opened or not
    trunk = f'<div class="abs" style="left:{tx - 1}px;top:{open_y}px;width:0;height:{{{{trunkH}}}}px;border-left:1.5px dashed #434C89"></div>'
    rows = f"""<sc-for list="{{{{heads}}}}" as="g" hint-placeholder-count="3"><div class="abs lab" style="left:{tx + 58}px;top:{{{{g.y}}}}px;padding-top:10px">{{{{g.t}}}}</div></sc-for>
<sc-for list="{{{{rows}}}}" as="r" hint-placeholder-count="3"><div class="prow {{{{r.on}}}}" style="left:{tx + 44}px;top:{{{{r.y}}}}px;width:500px;height:{{{{r.h}}}}px">
  <div class="abs" style="left:-44px;top:32px;width:54px;height:0;border-top:1.5px {{{{r.dash}}}} #434C89"></div>
  <button class="pick" type="button" aria-label="Profile" onClick="{{{{r.pick}}}}"></button>
  <div class="abs row" style="left:14px;top:6px;gap:16px;width:330px;pointer-events:none">
    <div class="av {{{{r.av}}}}" style="--c:{{{{r.c}}}};--d:52px"><div class="halo"></div><img class="face" src="{{{{r.img}}}}" alt="{{{{r.n}}}}"><div class="base"></div></div>
    <div style="min-width:0"><div class="cap ell" style="font-size:16px">{{{{r.n}}}}</div><div class="sm ell" style="margin-top:3px">{{{{r.line}}}}</div></div>
  </div>
  <button class="abs btn vb sls {{{{r.verb.cls}}}}" type="button" onClick="{{{{r.go}}}}" style="left:366px;top:14px">{{{{r.verb.w}}}}</button>
  <sc-if value="{{{{r.open}}}}" hint-placeholder-val="{{{{ false }}}}"><div class="abs" style="left:14px;top:70px;width:472px">
    <div class="row" style="gap:8px"><span class="chip"><span class="dot" style="background:{{{{card.c}}}}"></span>{{{{card.dom}}}}</span><span class="chip">Friend</span></div>
    <sc-for list="{{{{card.meta}}}}" as="m" hint-placeholder-count="2"><div class="row" style="justify-content:space-between;height:32px;margin-top:4px"><span class="lab">{{{{m.k}}}}</span><span class="sm" style="color:#B9C0EE">{{{{m.v}}}}</span></div></sc-for>
    <div class="row" style="gap:10px;margin-top:10px">
      <sc-if value="{{{{card.hasSec}}}}" hint-placeholder-val="{{{{ true }}}}"><button class="btn sls {{{{card.sec.cls}}}}" type="button" onClick="{{{{card.go2}}}}" style="width:220px;height:38px;font-size:13px">{{{{card.sec.w}}}}</button></sc-if>
      <button class="btn quiet" type="button" style="margin-left:auto">Report</button><button class="btn quiet" type="button">Block</button>
    </div>
  </div></sc-if>
</div></sc-for>"""
    me_lab = (f'<div class="abs" style="left:{host[0] + 110}px;top:{host[1] - 30}px;width:280px">'
              f'<div class="cap" style="font-size:20px">{{{{me.n}}}}</div><div class="sm" style="margin-top:4px">You · Host · Party 3 / 4</div></div>')
    me_av = (f'<div class="abs" style="left:{host[0] - host[2] // 2}px;top:{host[1] - host[2] // 2}px">'
             f'<div class="av {{{{me.on}}}}" style="--c:{{{{me.c}}}};--d:{host[2]}px"><div class="halo"></div><img class="face" src="{{{{me.img}}}}" alt="{{{{me.n}}}}"><div class="base"></div></div>'
             f'<button class="pick" type="button" aria-label="Profile" onClick="{{{{me.pick}}}}"></button></div>')
    body = backdrop(DX + DW + 24) + f"""
<div class="abs win sl edge" style="left:{DX}px;top:{DY}px;width:{DW}px;height:{DH}px"></div>
{drawer_head(40, 124, 612, "3 online")}
{crown(host[0], host[1], host[2])}
{svg(lines)}
{trunk}
{me_av}{me_lab}
<button class="abs btn ghost sls" type="button" onClick="{{{{leave}}}}" style="left:520px;top:{host[1] - 16}px;width:132px;height:32px;font-size:12px">Leave party</button>
{party}
{rows}
{toast(40, 1008, 612)}"""
    return body, geo


# ---------------------------------------------------------------- C: orbit
def option_c():
    WX, WY, WW, WH = 150, 112, 1620, 936
    cx, cy = 640, 600
    hd, d, od = 124, 76, 58
    r_in, r_out = 200, 330

    def at(r, deg):
        a = math.radians(deg)
        return round(cx + r * math.cos(a)), round(cy + r * math.sin(a))
    bandit, arilia, opn = at(r_in, 205), at(r_in, 335), at(r_in, 270)
    outer = {"Belko": at(r_out, 145), "Aane": at(r_out, 35), "Athara": at(r_out, 0)}
    lines = [
        f'<circle cx="{cx}" cy="{cy}" r="{r_in}" fill="none" stroke="#434C89" stroke-width="1"/>',
        f'<circle cx="{cx}" cy="{cy}" r="{r_out}" fill="none" stroke="#262E66" stroke-width="1" stroke-dasharray="3 9"/>',
        bond(cx, cy, 72, *bandit, d // 2 + 10), bond(cx, cy, 72, *arilia, d // 2 + 10),
        bond(cx, cy, 72, *opn, d // 2 + 10, dashed=True),
    ]
    for (ox, oy) in outer.values():
        lines.append(bond(cx, cy, 72, ox, oy, od // 2 + 10, dashed=True, colour="#434C89", width=1))
    # outer pilots: the name, the line and the verb sit on the side away from the bond (data from renderVals rows)
    pil = ""
    sides = {"Belko": "left", "Aane": "right", "Athara": "right"}
    for i, n in enumerate(("Belko", "Aane", "Athara")):
        ox, oy = outer[n]
        idx = f"o{n}"
        side = sides[n]
        if side == "left":
            lab_style = f"left:{ox - od // 2 - 190}px;top:{oy - 46}px;width:170px;text-align:right;align-items:flex-end"
        elif side == "right":
            lab_style = f"left:{ox + od // 2 + 20}px;top:{oy - 46}px;width:190px;align-items:flex-start"
        else:
            lab_style = f"left:{ox + od // 2 + 20}px;top:{oy - 46}px;width:190px;align-items:flex-start"
        pil += (f'<div class="abs" style="left:{ox - od // 2}px;top:{oy - od // 2}px">'
                f'<div class="av {{{{{idx}.av}}}}" style="--c:{{{{{idx}.c}}}};--d:{od}px"><div class="halo"></div><img class="face" src="{{{{{idx}.img}}}}" alt="{{{{{idx}.n}}}}"><div class="base"></div></div>'
                f'<button class="pick" type="button" aria-label="Profile" onClick="{{{{{idx}.pick}}}}"></button></div>'
                f'<div class="abs" style="{lab_style};display:flex;flex-direction:column">'
                f'<div class="cap" style="font-size:16px">{{{{{idx}.n}}}}</div><div class="sm" style="margin:2px 0 8px">{{{{{idx}.line}}}}</div>'
                f'<button class="btn sls {{{{{idx}.verb.cls}}}}" type="button" onClick="{{{{{idx}.go}}}}" style="width:110px;height:32px;font-size:13px">{{{{{idx}.verb.w}}}}</button></div>')
    geo = dict(listTop=0, head=0, row=0, open=0, trunkTop=0, cardLead=0, cardMin=180, cardMax=180,
               seatY={"Anvil": cy, "Bandit": bandit[1], "Arilia": arilia[1]})
    body = backdrop(16 + 0, dim=0.0) + f"""
<div class="abs" style="inset:0;background:rgba(0,1,10,.55)"></div>
<div class="abs solid sl" style="left:{WX}px;top:{WY}px;width:{WW}px;height:{WH}px"></div>
<div class="abs lab" style="left:{WX + 40}px;top:{WY + 32}px">Party 3 / 4 · 3 online</div>
<div class="abs h1" style="left:{WX + 40}px;top:{WY + 54}px">Friends</div>
<button class="abs btn ghost sls" type="button" style="left:{WX + WW - 150}px;top:{WY + 34}px;width:110px;height:40px;font-size:14px">Close</button>
<div class="abs" style="left:{WX + 1140}px;top:{WY + 120}px;width:1px;height:{WH - 160}px;background:#262E66"></div>
{crown(cx, cy, hd)}
{svg(lines)}
{seat_hole("me", cx, cy, hd, "below", 160).replace(f"top:{cy + hd // 2 + 16}px", f"top:{cy + 146}px")}
{seat_hole("bandit", *bandit, d, "left", 150)}
{seat_hole("arilia", *arilia, d, "right", 150)}
{open_seat(*opn, d, "above")}
{pil}
<button class="abs btn ghost sls" type="button" onClick="{{{{leave}}}}" style="left:{WX + 40}px;top:{WY + WH - 72}px;width:150px;height:36px;font-size:12px">Leave party</button>
{toast(WX + 210, WY + WH - 76, 700)}
<div class="abs" style="left:{WX + 1180}px;top:{{{{card.top}}}}px;width:400px;height:520px">
  <div class="abs lab" style="left:24px;top:-34px">Profile</div>
  {card_body(400)}
</div>"""
    return body, geo


# ---------------------------------------------------------------- D: edge fan
def option_d():
    DX, DY, DW, DH = 0, 100, 880, 960
    host = (110, 540, 112)
    d = 72
    R = 200

    def at(deg):
        a = math.radians(deg)
        return round(host[0] + R * math.cos(a)), round(host[1] + R * math.sin(a))
    bandit, arilia, opn = at(-42), at(0), at(42)
    lines = [bond(host[0], host[1], 70, *bandit, d // 2 + 10), bond(host[0], host[1], 70, *arilia, d // 2 + 10),
             bond(host[0], host[1], 70, *opn, d // 2 + 10, dashed=True)]
    geo = dict(listTop=178, head=36, row=70, open=0, trunkTop=0, cardLead=60, cardMin=110, cardMax=600,
               seatY={"Anvil": host[1], "Bandit": bandit[1], "Arilia": arilia[1]})
    me_lab = (f'<div class="abs" style="left:{host[0] - 80}px;top:{host[1] + 134}px;width:160px;text-align:center">'
              f'<div class="cap" style="font-size:18px">{{{{me.n}}}}</div><div class="sm" style="margin-top:3px">{{{{me.role}}}}</div></div>')
    me_av = (f'<div class="abs" style="left:{host[0] - host[2] // 2}px;top:{host[1] - host[2] // 2}px">'
             f'<div class="av {{{{me.on}}}}" style="--c:{{{{me.c}}}};--d:{host[2]}px"><div class="halo"></div><img class="face" src="{{{{me.img}}}}" alt="{{{{me.n}}}}"><div class="base"></div></div>'
             f'<button class="pick" type="button" aria-label="Profile" onClick="{{{{me.pick}}}}"></button></div>')
    body = backdrop(DX + DW + 24) + f"""
<div class="abs win sl edge" style="left:{DX - 20}px;top:{DY}px;width:{DW + 20}px;height:{DH}px"></div>
<div class="abs lab w" style="left:40px;top:124px;font-size:15px">Party</div>
<div class="abs lab" style="left:40px;top:148px">3 / 4 · you host</div>
<div class="abs" style="left:500px;top:130px;width:1px;height:880px;background:#262E66"></div>
<div class="abs lab w" style="left:524px;top:124px;font-size:15px">Online</div>
<div class="abs lab" style="left:524px;top:148px">3 pilots</div>
<button class="abs btn ghost sls" type="button" aria-label="Close the drawer" style="left:816px;top:122px;width:44px;height:40px"><svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="#E6E9FF" stroke-width="2" stroke-linecap="round"><path d="M3 9h12"/></svg></button>
{crown(host[0], host[1], host[2])}
{svg(lines)}
{me_av}{me_lab}
{seat_hole("bandit", *bandit, d, "right", 124)}
{seat_hole("arilia", *arilia, d, "right", 124)}
{open_seat(*opn, d, "right")}
<button class="abs btn ghost sls" type="button" onClick="{{{{leave}}}}" style="left:40px;top:996px;width:150px;height:36px;font-size:12px">Leave party</button>
{list_rows(524, 334, verb_w=104, avatar_d=42)}
{toast(524, 996, 334)}
<div class="abs" style="left:880px;top:{{{{card.ly}}}}px;width:22px;height:1px;background:#00D4FF"></div>
<div class="abs solid sl" style="left:902px;top:{{{{card.top}}}}px;width:400px;height:400px">
  {card_body(400)}
</div>"""
    return body, geo


def c_logic(geo):
    """C reads its outer pilots by name (oBelko, ...) as well as the rows list."""
    js = logic("C", geo)
    return js.replace("    heads, rows, me: seats[0],",
                      "    oBelko: rows.find((r) => r.n === 'Belko'), oAane: rows.find((r) => r.n === 'Aane'),\n"
                      "    oAthara: rows.find((r) => r.n === 'Athara'),\n    heads, rows, me: seats[0],")


# ---------------------------------------------------------------- Compare and Notes
def compare():
    # left: the label against the bond, today and fixed
    def mini(x0, fixed):
        hx, hy = x0 + 230, 330
        seats = [(x0 + 90, 520), (x0 + 230, 560), (x0 + 370, 520)]
        names = ["Bandit", "Arilia", "Open"]
        imgs = [AV["Bandit"], AV["Arilia"], None]
        cols = [JADE, RUBY, "#747BAD"]
        out = crown(hx, hy, 90)
        ls = []
        for (sx, sy) in seats:
            if fixed:
                ls.append(bond(hx, hy, 54, sx, sy, 38))
            else:  # today: the bond runs from the host's centre through the seat to the name under it
                ls.append(f'<line x1="{hx}" y1="{hy}" x2="{sx}" y2="{sy + 70}" stroke="#747BAD" stroke-width="2"/>')
        out += f'<svg class="abs" width="1920" height="1080" style="left:0;top:0">{"".join(ls)}</svg>'
        out += f'<div class="abs" style="left:{hx - 45}px;top:{hy - 45}px">{avatar(AV["Anvil"], JADE, 90)}</div>'
        if fixed:
            out += f'<div class="abs" style="left:{hx + 62}px;top:{hy - 22}px"><div class="cap" style="font-size:16px">Anvil</div><div class="sm">You · Host</div></div>'
        else:
            out += f'<div class="abs" style="left:{hx - 60}px;top:{hy + 40}px;width:120px;text-align:center"><div class="cap" style="font-size:16px">Anvil</div><div class="sm">You · Host</div></div>'
        for (sx, sy), n, im, c in zip(seats, names, imgs, cols):
            if im:
                out += f'<div class="abs" style="left:{sx - 30}px;top:{sy - 30}px">{avatar(im, c, 60)}</div>'
            else:
                out += f'<div class="abs open" style="--d:60px;left:{sx - 30}px;top:{sy - 30}px"></div>'
            out += f'<div class="abs" style="left:{sx - 60}px;top:{sy + (44 if fixed else 40)}px;width:120px;text-align:center"><div class="cap" style="font-size:15px">{n}</div></div>'
        return out
    left = (f'<div class="abs lab w" style="left:64px;top:56px;font-size:15px">The name against the line</div>'
            f'<div class="abs sm" style="left:64px;top:84px;width:860px">Today a bond runs from the host’s centre to the seat and the name is drawn under the seat, on the same path. '
            f'Fixed: every bond starts at the halo’s rim and stops at the seat’s ring, and each name sits where no bond comes from.</div>'
            f'<div class="abs lab" style="left:64px;top:170px">Today</div><div class="abs lab" style="left:530px;top:170px">Fixed (every option)</div>'
            + mini(30, False) + mini(500, True))
    # right: the verb each row shows
    cols = ["You are alone", "Your party has room", "Your party is full"]
    rows = [
        ("In the menu, alone", ["Invite", "Invite", "-"], ["Join on the card", "Join on the card, asks first", "was JOIN"]),
        ("In a party with room", ["Join", "Join", "Join"], ["", "asks first: you leave yours", "asks first"]),
        ("Their party is full", ["Full", "Full", "Full"], ["dim, no button", "", ""]),
        ("In a match", ["Spectate", "Spectate", "Spectate"], ["", "", ""]),
        ("You invited them", ["Cancel", "Cancel", "Cancel"], ["gives way when they join a party or a match", "", ""]),
        ("They invited you", ["Accept", "Accept", "Accept"], ["on their row, not only in Requests", "asks first", "asks first"]),
        ("In your party", ["-", "-", "-"], ["the host removes from the card", "", ""]),
    ]
    style = {"Invite": "limeo", "Join": "lime", "Accept": "lime", "Spectate": "ghost", "Cancel": "ghost"}
    changed = {(0, 2), (4, 0), (4, 1), (4, 2), (5, 0), (5, 1), (5, 2), (1, 1), (1, 2), (0, 1)}
    x0, y0, cw, rh = 980, 170, 262, 104
    tbl = (f'<div class="abs lab w" style="left:{x0}px;top:56px;font-size:15px">The one verb a row shows</div>'
           f'<div class="abs sm" style="left:{x0}px;top:84px;width:860px">Their state down the side, yours across the top. A thin blue line marks a cell that differs from the build '
           f'today. The profile card shows the same verb first and the other thing you could do under it.</div>')
    for j, c in enumerate(cols):
        tbl += f'<div class="abs lab" style="left:{x0 + 190 + j * cw}px;top:{y0}px">{c}</div>'
    for i, (name, verbs, notes) in enumerate(rows):
        y = y0 + 40 + i * rh
        tbl += f'<div class="abs rule" style="left:{x0}px;top:{y - 10}px;width:{190 + 3 * cw - 20}px"></div>'
        tbl += f'<div class="abs cap" style="left:{x0}px;top:{y + 8}px;width:170px;font-size:14px;line-height:1.3">{name}</div>'
        for j, v in enumerate(verbs):
            x = x0 + 190 + j * cw
            if v in style:
                tbl += f'<div class="abs btn vb sls {style[v]}" style="left:{x}px;top:{y}px;width:120px">{v}</div>'
            else:
                word = "Party full" if v == "Full" else "no button"
                tbl += f'<div class="abs sm" style="left:{x}px;top:{y + 8}px;color:#5C5F70">{word}</div>'
            if notes[j]:
                tbl += f'<div class="abs sm" style="left:{x}px;top:{y + 44}px;width:{cw - 24}px;font-size:13px">{notes[j]}</div>'
            if (i, j) in changed:
                tbl += f'<div class="abs" style="left:{x - 12}px;top:{y}px;width:2px;height:36px;background:#00D4FF"></div>'
    return page(f"Rev {REV} - the seat label against the bond, today and fixed; the one verb each row shows, for every state you and they can be in",
                f'<img src="{SEA}" alt="" class="abs" style="left:0;top:0;width:1920px;height:1080px;object-fit:cover;opacity:.35">' + left + tbl,
                static_logic())


NOTES_COLS = [
    ("What changes, on every option", [
        "Kept: the central halo round the host and the tree that bonds the party to it.",
        "Names never sit on a line: a bond starts at the halo's rim and stops at the seat's ring, and each name goes on the side no bond comes from (A under, B and D to the right, C outward).",
        "The blue goes: the drawer is the Arcade window's own plate (ground at 90 %, the hairline, the sliver), over the sea, with no SurfaceDark wash and no gradient.",
        "One verb per row, from the rule on the Compare board; Join and Accept in Lime, Invite as a Lime outline, Spectate and Cancel neutral; Ruby stays for Play and Ready.",
        "A new profile card: the pilot, their domain and Friend tag, what they are doing in words, the row's verb first, the other choice under it, Report and Block small at the foot. Opened by the pointer on the name or avatar, pad focus or a tap.",
        "The only idle motion is the host's two slow ripples (Rev 127 D, picked).",
    ]),
    ("The four", [
        "A Crown (recommended): closest to the build. The drawer keeps its place and width, the party hangs under the halo in one row, the list keeps its groups, the card opens beside the drawer with a short blue line to whoever it shows. Least to rebuild, roomiest.",
        "B Trunk: one tree for everyone, as asked: the party on solid branches, online pilots on dashed ones down the same trunk, and the profile slides open in the row instead of floating.",
        "C Orbit: a full window, not a drawer. The party on the halo's ring, online pilots on an outer orbit with their verb beside them, the profile always open on the right. The most striking; it covers the window behind it.",
        "D Edge fan: the halo stays at the left edge where the orb lives today, the party fans out from it, the list in its own column, the card grows out beside the drawer.",
    ]),
    ("Multiplayer bugs read in the code (not reproduced)", [
        "1. Your party full: a lone pilot's row shows JOIN. FriendsListPanel.PopulateOnlineEntry turns Invite off for a full party and KitOnlineRow.VisibleParts falls through to Join, which leaves your full party.",
        "2. A sent invite wins over everything (VisibleParts: cancel first), so a pilot who joins another party or starts a match still shows CANCEL for up to 60 s.",
        "3. A pilot who invited you still offers Invite or Join on their online row; Accept is only in the Requests rows, so one pilot shows two answers.",
        "4. Join never asks first: ResolveJoinMode looks only at their party, so Join while you host moves you out and leaves your members.",
        "5. A lone pilot's row never shows Join (preferInvite), but their card shows Join and Invite together with no word on what Join does.",
        "6. Spectate greys out with no reason when they publish no session (SpectateDisabled).",
        "7. The profile card answers the pointer only on the avatar (FriendProfileHover), not the name or the row.",
    ]),
]


def notes():
    body = f'<img src="{SEA}" alt="" class="abs" style="left:0;top:0;width:1920px;height:900px;object-fit:cover;opacity:.3">'
    body += f'<div class="abs h2" style="left:64px;top:48px">Rev {REV} notes: Friends</div>'
    body += ('<div class="abs sm" style="left:64px;top:90px;width:1700px">Asked: "I like the central halo circle feature and the tree connecting all players but the text comes below the lines and also with '
             'the blue bg it does not match the theme of other UIs ... when the join button should show the invite button shows up and a new profile hover view."</div>')
    for i, (title, items) in enumerate(NOTES_COLS):
        x = 64 + i * 610
        body += f'<div class="abs lab w" style="left:{x}px;top:150px;font-size:15px">{title}</div>'
        body += f'<div class="abs" style="left:{x}px;top:182px;width:570px">'
        body += "".join(f'<div class="sm" style="color:#B9C0EE;margin-bottom:12px;font-size:{14 if i == 2 else 15}px">{t}</div>' for t in items)
        body += "</div>"
    return page(f"Rev {REV} - notes: what changes, the Join and Invite rule, the multiplayer bugs found in the code", body, static_logic(), 1920, 900)


TITLES = {
    "A": "Halo crown: the host in the halo at the top of the drawer, the party hangs under it, names under each seat (recommended) - interactive",
    "B": "Halo trunk: one tree for everyone, the party on solid branches and online pilots on dashed ones, the profile slides open under its row - interactive",
    "C": "Orbit: a wider window, the party on the halo's ring and online pilots on an outer orbit, the profile in a fixed side panel - interactive",
    "D": "Edge fan: the halo stays on the drawer's edge where the orb lives, the party fans out from it, a list beside, the profile grows out of the avatar - interactive",
}


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    for key, fn in (("A", option_a), ("B", option_b), ("C", option_c), ("D", option_d)):
        body, geo = fn()
        js = c_logic(geo) if key == "C" else logic(key, geo)
        (ROOT / f"R{REV}{key}.dc.html").write_text(page(f"Rev {REV} {key} - {TITLES[key]}", body, js))
    (ROOT / f"R{REV}Compare.dc.html").write_text(compare())
    (ROOT / f"R{REV}Notes.dc.html").write_text(notes())
    print("wrote", sorted(p.name for p in ROOT.glob(f"R{REV}*.dc.html")))


if __name__ == "__main__":
    main()
