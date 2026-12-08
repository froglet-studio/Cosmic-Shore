#!/usr/bin/env python3
"""Rev 181 boards: The Gullbone Cup (the Ark Race) for three squads of people - joining a squad, the race HUD and the end
board, three ways - and how it goes online (Frogma v2 tab "Voyages playtest", Docs/MENU_REDESIGN_B.md).

Shombith, 2026-12-08: "For ark race, legendary idea 3 squads can play this ark racing voyage, so 3 squads controlling
separate arks with multi seat vessel support. For all of these we might need to rework the specific UIs as well so show
me variations baby".

  Compare        the lobby, the race HUD and the end board of A, B and C, side by side
  A B C          Lobby, Hud, End each (A's lobby is interactive: press an AI seat to sit in it, press Ready)
  Net            the networking plan: one race room, the host's authority, the messages, the steps
  Notes

Built on what the game has: the race HUD picked in Rev 157 and built (A's strip on top, B's standings down the left, the
round minimap, the orders), the lobby picked in Rev 164 (its sea, nav band and kit), and the crew seats picked in Rev 170
(B: a face on each seat of a multi-seat hull). Text sizes are the game's (labels 14, body 15-18, toasts 20-24); one HUD
layout for every device. Domains are only Jade, Ruby and Gold. Difficulty is the voyage's locked 5 (1-9 scale).

    python3 Docs/MenuRedesignB/rounds/r181_ark_race_three_squads.py <scratch root> [rev]
"""
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BOARD = HERE.parent / "board"
OUT = Path(sys.argv[1]) / "project"
REV = int(sys.argv[2]) if len(sys.argv) > 2 else 181
OUT.mkdir(parents=True, exist_ok=True)

# the Rev 157 kit (the race HUD as built): load it without letting it write its own boards
_argv = sys.argv[:]
sys.argv = [str(HERE / "r157_ark_race_ingame.py"), str(Path("/tmp") / "r157-kit-unused"), "157"]
_spec = importlib.util.spec_from_file_location("r157kit", HERE / "r157_ark_race_ingame.py")
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)
sys.argv = _argv

INK, SOFT, MUTE, LINE, LIME, RED = K.INK, K.SOFT, K.MUTE, K.LINE, K.LIME, K.RED
DOM, RGB = K.DOM, K.RGB
i_gem, kc, hullbar, chip, orders, toast, VESSEL_HUD = K.i_gem, K.kc, K.hullbar, K.chip, K.orders, K.toast, K.VESSEL_HUD

# ── the lobby's kit, exactly as the picked lobby (Rev 164 C Arena) draws it ────────────────────────────────────────────
SRC = (BOARD / "R164CArena.dc.html").read_text(encoding="utf-8")
L_HELMET = SRC[SRC.index("<helmet>"):SRC.index("</helmet>") + len("</helmet>")]
_BODY = SRC[SRC.index('<div class="abs st-pill" style="inset:0">'):]
BACKDROP = _BODY[len('<div class="abs st-pill" style="inset:0">'):_BODY.index('<div class="lab abs" style="left:70px;top:112px">')]
EXTRA = """
.row{display:flex;align-items:center}
.col{display:flex;flex-direction:column}
.big{font-family:'Chakra Petch',sans-serif;font-weight:700;letter-spacing:.04em;font-variant-numeric:tabular-nums}
.hd{font-family:'Chakra Petch',sans-serif;font-weight:700;letter-spacing:.14em;text-transform:uppercase}
.av{border-radius:50%;object-fit:cover;object-position:50% 28%;display:block;flex:none}
.aip{border-radius:50%;display:flex;align-items:center;justify-content:center;box-sizing:border-box;box-shadow:inset 0 0 0 1px #434C89;background:#0B1033;font-family:'Chakra Petch',sans-serif;font-weight:600;letter-spacing:.08em;color:#747BAD}
.seat{position:relative;box-sizing:border-box;border:0;margin:0;cursor:pointer;background:rgba(0,1,10,.5);color:#E6E9FF;font:inherit;text-align:left;border-radius:8px;box-shadow:inset 0 0 0 1px var(--e,#434C89)}
.seat>*{pointer-events:none}
.seat:focus-visible{outline:2px solid #00D4FF;outline-offset:3px}
.hull{object-fit:contain;filter:drop-shadow(0 6px 14px rgba(0,0,0,.6))}
.tagx{font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:11px;letter-spacing:.12em;text-transform:uppercase;padding:2px 8px;border-radius:9px}
"""
L_HELMET = L_HELMET.replace("</style>", EXTRA + "</style>")
R_HELMET = K.HELMET.replace("</style>", EXTRA + "</style>")
_R_ONLY = "\n".join(l for l in K.HELMET.splitlines() if l.startswith((".toast", ".t-", ".turn", "@keyframes", ".gone", ".ark")))
C_HELMET = L_HELMET.replace("</style>", _R_ONLY + "\n</style>")

STATIC = ("<script type=\"text/x-dc\" data-dc-script data-props='{\"$preview\":{\"width\":1920,\"height\":%d}}'>\n"
          "class Component extends DCLogic {\nrenderVals() { return {}; }\n}\n</script>")


def page(title, body, helmet=R_HELMET, h=1080, script=None):
    s = script if script is not None else STATIC % h
    return (f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>{title}</title>\n'
            f'<script src="./support.js"></script>\n</head>\n<body>\n<x-dc>\n{helmet}\n'
            f'<div style="width: 1920px; height: {h}px; position: relative; overflow: hidden; background: #00041F; color: #E6E9FF; '
            f"font-family: 'Aldrich', 'Chakra Petch', sans-serif\">\n{body}\n</div>\n</x-dc>\n{s}\n</body>\n</html>\n")


# ── the race's people ──────────────────────────────────────────────────────────────────────────────────────────────
def blob(i):
    return f"/_blob/{i}"


HULL = {"Sparrow": blob("e293d8fd0be353b6f921555f7a84c793"), "Squirrel": blob("e117128b1f966f51689cc16fe424a8e4"),
        "Dolphin": blob("6fc402bf6f9d3f5f822c6a62fc02e17e"), "Thresher": blob("26bbe150b9c5f268f236e4a2e2c4fed4"),
        "Tiger Moth": blob("7d03511fe7ca8517472eb48ddc332352"), "Swordfish": blob("ad0fdce412c96187ba51ca61d3469caf"),
        "Orca": blob("5b14830befc41893b06eb95d14675ecb"), "Goby and Pistol": blob("ff7c7bef02bcbaef6fd37ea58df5dac0")}
FACE = {"Kestrel": blob("6234ddf544446ce2d9819ab2c4b3fe2f"), "Marlo": blob("33c92039cd60a8bdc4631a11cb3ddaa0"),
        "Sable": blob("c808cbce876b74d70d104ae5e7702ac9"), "Tern": blob("64bd1cda0075af2b382362c66381510a"),
        "Zeko": blob("fe1892ef44f9673f76673254239bfdbc"), "Haradek": blob("c6318b978c38aa46362f4e2fb76f81e1"),
        "Rosh": blob("5bdd6be749a0289b2377c8f42df4aaec"), "Jorin": blob("74e77ae905dbccda70d65c9099a435c1"),
        "Ekora": blob("a28bb54c507ad51ccc21465ecfc62100"), "Obelo": blob("dc0cc6561a522a6d1462a8b30aadcd32")}
# people fly as their picked pilot's face; three people here (Wren, Quill, Rook) wear Obelo's, Ekora's and Haradek's
PERSON_FACE = {"Kestrel": "Kestrel", "Marlo": "Marlo", "Tern": "Tern", "Sable": "Sable", "Wren": "Obelo",
               "Quill": "Ekora", "Rook": "Haradek"}
SEATS = {"Orca": ["Helm", "Sniper", "Fast gun", "Bomb"], "Goby and Pistol": ["Goby", "Pistol"]}

# (hull, [(seat person or None, AI pilot)]) per squad. Kestrel is you. Seven people, the AI on eight seats.
SQUADS = [
    ("Jade", [("Orca", [("Kestrel", None), ("Marlo", None), (None, "Zeko"), (None, "Rosh")]),
              ("Sparrow", [("Tern", None)]),
              ("Dolphin", [(None, "Jorin")])]),
    ("Ruby", [("Goby and Pistol", [("Sable", None), ("Wren", None)]),
              ("Squirrel", [(None, "Haradek")]),
              ("Thresher", [(None, "Ekora")])]),
    ("Gold", [("Swordfish", [("Quill", None)]),
              ("Tiger Moth", [("Rook", None)]),
              ("Thresher", [(None, "Obelo")])]),
]
YOU = "Kestrel"
HOST = "Kestrel"
READY = {"Marlo", "Tern", "Sable"}           # who has pressed Ready on the lobby boards


def people(dom):
    for d, hulls in SQUADS:
        if d == dom:
            return [p for _, seats in hulls for p, _ in seats if p]
    return []


def face_img(name, size, ai=False, ring=None, op=None):
    src = FACE[name] if ai else FACE[PERSON_FACE[name]]
    o = op if op is not None else (.55 if ai else 1)
    r = f"box-shadow:0 0 0 2px {ring};" if ring else ""
    tag = (f'<span class="aip" style="position:absolute;right:-4px;bottom:-4px;width:{max(16, size // 2)}px;height:{max(16, size // 2)}px;'
           f'font-size:8px">AI</span>' if ai else "")
    return (f'<span style="position:relative;display:block;width:{size}px;height:{size}px;flex:none">'
            f'<img class="av" src="{src}" alt="" style="width:{size}px;height:{size}px;opacity:{o};{r}">{tag}</span>')


def hull_img(hull, w, h, extra=""):
    return f'<img class="hull" src="{HULL[hull]}" alt="{hull}" style="width:{w}px;height:{h}px;{extra}">'


def ark_img(dom, w, flip=False, op=1.0, extra=""):
    t = "transform:scaleX(-1);" if flip else ""
    return (f'<img src="{K.ARK_SIDE}" alt="{dom} Ark" style="width:{w}px;height:{w * .56:.0f}px;object-fit:contain;{t}opacity:{op};'
            f'filter:drop-shadow(0 0 2px rgba({RGB[dom]},.9)) drop-shadow(0 0 26px rgba({RGB[dom]},.35));{extra}">')


def lobby_head(title_sub="Ark Race · Difficulty 5 (recommended)"):
    return (f'<div class="lab abs" style="left:70px;top:112px">{title_sub}</div>'
            '<div class="abs" style="left:70px;top:134px;font-size:46px">The Gullbone Cup</div>'
            '<button class="btn sm def abs" type="button" style="right:70px;top:128px;height:40px"><span class="kc">B</span>Back</button>'
            '<button class="btn sm def abs" type="button" style="right:220px;top:128px;height:40px"><span class="kc">X</span>Invite</button>')


# ══ A: Docks (interactive) ═════════════════════════════════════════════════════════════════════════════════════════
A_DATA = {
    "you": YOU, "host": HOST,
    "faces": {k: v for k, v in FACE.items()}, "pface": PERSON_FACE, "hulls": HULL,
    "dom": DOM, "rgb": RGB, "ready": sorted(READY),
    "squads": [{"dom": d, "hulls": [{"hull": h, "seats": [{"seat": (SEATS.get(h) or [""])[k], "who": p, "ai": a}
                                                         for k, (p, a) in enumerate(seats)]} for h, seats in hulls]}
               for d, hulls in SQUADS],
    "W": {"ready": "Ready", "unready": "Not ready", "start": "Start the race", "join": "Join", "yours": "Your squad",
          "sit": "Sit here", "you": "You", "taken": "Taken", "host": "Host",
          "wait": "Waiting on {n}: {names}", "all": "Everyone is ready. The host starts the race.",
          "count": "{p} people · AI flies {a}", "hint": "Press an AI seat to sit in it; the AI takes the seat you left. A person's seat is theirs."},
}

A_LOGIC = r"""
class Component extends DCLogic {
  constructor(...a) { super(...a); this.state = { squads: JSON.parse(JSON.stringify(D.squads)), ready: D.ready.slice(), meReady: false }; }
  where() {
    const S = this.state.squads;
    for (let s = 0; s < S.length; s++) for (let h = 0; h < S[s].hulls.length; h++)
      for (let k = 0; k < S[s].hulls[h].seats.length; k++) if (S[s].hulls[h].seats[k].who === D.you) return [s, h, k];
    return [0, 0, 0];
  }
  sit(s, h, k) {
    const S = JSON.parse(JSON.stringify(this.state.squads));
    const to = S[s].hulls[h].seats[k];
    if (to.who) return;
    const w = this.where();
    const from = S[w[0]].hulls[w[1]].seats[w[2]];
    from.who = null; from.ai = to.ai;
    to.who = D.you; to.ai = null;
    this.setState({ squads: S, meReady: false });
  }
  join(s) {
    const S = this.state.squads;
    for (let h = 0; h < S[s].hulls.length; h++) for (let k = 0; k < S[s].hulls[h].seats.length; k++)
      if (!S[s].hulls[h].seats[k].who) { this.sit(s, h, k); return; }
  }
  person(name) { return D.faces[D.pface[name]]; }
  renderVals() {
    const S = this.state.squads, me = this.where();
    let people = 0, ai = 0;
    const waiting = [];
    const squads = S.map((sq, s) => {
      let pc = 0, ac = 0;
      const hulls = sq.hulls.map((hu, h) => ({
        name: hu.hull, src: D.hulls[hu.hull], crew: hu.seats.length > 1, solo: hu.seats.length === 1,
        seats: hu.seats.map((st, k) => {
          const mine = st.who === D.you, ppl = !!st.who;
          if (ppl) { pc++; if (!mine && this.state.ready.indexOf(st.who) < 0) waiting.push(st.who); } else ac++;
          const rdy = ppl && (mine ? this.state.meReady : this.state.ready.indexOf(st.who) >= 0);
          return {
            seat: st.seat, name: ppl ? (mine ? D.W.you : st.who) : st.ai,
            src: ppl ? this.person(st.who) : D.faces[st.ai], op: ppl ? 1 : 0.55, ai: !ppl,
            ring: mine ? D.dom[sq.dom] : (ppl ? '#E6E9FF' : '#434C89'),
            edge: mine ? D.dom[sq.dom] : '#434C89',
            verb: mine ? D.W.you : (ppl ? (rdy ? D.W.ready : D.W.taken) : D.W.sit),
            verbTx: mine ? D.dom[sq.dom] : (rdy ? '#E6E9FF' : '#747BAD'),
            press: () => this.sit(s, h, k)
          };
        })
      }));
      people += pc; ai += ac;
      const yours = me[0] === s;
      return {
        name: sq.dom + ' Ark', col: D.dom[sq.dom], soft: 'rgba(' + D.rgb[sq.dom] + ',.16)', flip: s === 0 ? 'scaleX(-1)' : 'none',
        lit: yours ? 1 : 0, yours: yours, other: !yours,
        sub: D.W.count.replace('{p}', pc).replace('{a}', ac),
        joinLabel: yours ? D.W.yours : D.W.join + ' ' + sq.dom, join: () => this.join(s), hulls: hulls
      };
    });
    const line = waiting.length ? D.W.wait.replace('{n}', waiting.length).replace('{names}', waiting.join(', ')) : D.W.all;
    return {
      squads: squads, line: line, hint: D.W.hint,
      total: D.W.count.replace('{p}', people).replace('{a}', ai),
      readyLabel: this.state.meReady ? D.W.unready : D.W.ready,
      ready: () => this.setState({ meReady: !this.state.meReady })
    };
  }
}
"""


def a_lobby():
    seat_chip = ('<button class="seat" type="button" onClick="{{c.press}}" aria-label="{{c.seat}} {{c.name}}" '
                 'style="height:44px;display:flex;align-items:center;gap:8px;padding:0 10px;--e:{{c.edge}}">'
                 '<span style="position:relative;display:block;width:28px;height:28px;flex:none">'
                 '<img class="av" src="{{c.src}}" alt="" style="width:28px;height:28px;opacity:{{c.op}};box-shadow:0 0 0 2px {{c.ring}}">'
                 '<sc-if value="{{c.ai}}" hint-placeholder-val="{{ true }}"><span class="aip" style="position:absolute;right:-5px;bottom:-5px;width:16px;height:16px;font-size:7px">AI</span></sc-if></span>'
                 '<span class="col" style="gap:2px;min-width:0;flex:1"><span class="ell" style="font-size:14px">{{c.name}}</span>'
                 '<span class="cap" style="font-size:10px;color:{{c.verbTx}}">{{c.seat}} {{c.verb}}</span></span></button>')
    hull_card = ('<div style="position:relative;height:150px;background:rgba(0,4,31,.7);box-shadow:inset 0 0 0 1px #222645">'
                 '<img class="hull abs" src="{{h.src}}" alt="{{h.name}}" style="left:10px;top:18px;width:150px;height:100px">'
                 '<span class="abs ell" style="left:14px;top:120px;width:150px;font-size:15px">{{h.name}}</span>'
                 '<div class="abs" style="left:176px;top:14px;width:366px;display:grid;grid-template-columns:1fr 1fr;gap:8px">'
                 '<sc-for list="{{h.seats}}" as="c" hint-placeholder-count="2">' + seat_chip + '</sc-for></div>'
                 '<sc-if value="{{h.crew}}" hint-yes><span class="abs cap" style="left:176px;bottom:12px;font-size:10px;color:#747BAD">One hull, one slot · D-pad left and right change seat in the race</span></sc-if>'
                 '</div>')
    col = ('<div style="position:relative;width:560px;height:700px">'
           '<div class="abs" style="inset:0;background:{{s.soft}};opacity:{{s.lit}}"></div>'
           '<div class="abs" style="left:0;top:0;width:560px;height:3px;background:{{s.col}}"></div>'
           '<span class="abs" style="left:16px;top:16px;font-size:24px">{{s.name}}</span>'
           '<span class="abs" style="left:16px;top:50px;font-size:14px;color:#B8C0F0">{{s.sub}}</span>'
           '<sc-if value="{{s.yours}}" hint-yes><span class="abs tagx" style="right:16px;top:20px;color:{{s.col}};box-shadow:inset 0 0 0 1px {{s.col}}">Your squad</span></sc-if>'
           f'<img class="abs" src="{K.ARK_SIDE}" alt="{{{{s.name}}}}" style="left:330px;top:44px;width:200px;height:112px;object-fit:contain;transform:{{{{s.flip}}}};'
           'filter:drop-shadow(0 0 2px {{s.col}}) drop-shadow(0 0 18px {{s.col}})">'
           '<div class="abs col" style="left:8px;top:168px;width:544px;gap:10px">'
           '<sc-for list="{{s.hulls}}" as="h" hint-placeholder-count="3">' + hull_card + '</sc-for></div>'
           '<button class="btn def abs" type="button" onClick="{{s.join}}" style="left:8px;top:648px;width:544px;height:44px;font-size:15px">{{s.joinLabel}}</button>'
           '</div>')
    body = ('<div class="abs st-pill" style="inset:0">' + BACKDROP + lobby_head()
            + '<div class="abs row" style="left:70px;top:206px;gap:30px"><sc-for list="{{squads}}" as="s" hint-placeholder-count="3">'
            + col + '</sc-for></div>'
            '<div class="abs" style="left:70px;top:930px;font-size:18px">{{line}}</div>'
            '<div class="abs" style="left:70px;top:962px;font-size:14px;color:#747BAD">{{total}} · {{hint}}</div>'
            '<button class="btn commit abs" type="button" onClick="{{ready}}" style="left:1310px;top:926px;width:540px;height:64px;font-size:22px;letter-spacing:.3em">'
            '<span class="kc">A</span>{{readyLabel}}</button>'
            '<div class="abs" style="left:1310px;top:1000px;width:540px;text-align:center;font-size:13px;color:#747BAD">Kestrel hosts · the race starts when every person is ready</div>'
            '</div>')
    script = ("<script type=\"text/x-dc\" data-dc-script data-props='{\"$preview\":{\"width\":1920,\"height\":1080}}'>\n"
              + A_LOGIC.replace("class Component", "const D = " + json.dumps(A_DATA) + ";\nclass Component", 1) + "</script>")
    return page(f"Rev {REV} ALobby - {TITLES['ALobby']} - interactive", body, L_HELMET, script=script)


# ══ static seat drawing, shared by B and C ═════════════════════════════════════════════════════════════════════════
def seat_line(seat, p, ai, dom, size=28, ready=None, show_seat=True):
    mine = p == YOU
    name = "You" if mine else (p or ai)
    ring = DOM[dom] if mine else (INK if p else LINE)
    st = ""
    if ready is not None and p:
        st = (f'<span class="cap" style="font-size:10px;color:{INK if ready else MUTE}">{"Ready" if ready else "Not ready"}</span>')
    lab = f'<span class="cap" style="font-size:10px;color:{MUTE}">{seat}</span>' if (show_seat and seat) else ""
    return (f'<span class="row" style="gap:8px;min-width:0">{face_img(p if p else ai, size, ai=not p, ring=ring)}'
            f'<span class="col" style="gap:2px;min-width:0"><span class="ell" style="font-size:14px;{"font-weight:700;" if mine else ""}">{name}</span>'
            f'{lab}{st}</span></span>')


def is_ready(p):
    return p in READY


# ══ B: Race room table ═════════════════════════════════════════════════════════════════════════════════════════════
def b_lobby():
    rows = ""
    y = 206
    for dom, hulls in SQUADS:
        yours = YOU in people(dom)
        cells = ""
        for hull, seats in hulls:
            names = SEATS.get(hull, [""])
            grid = "".join(seat_line(names[k] if len(seats) > 1 else "", p, a, dom, 26, ready=(None if p == YOU else is_ready(p)))
                           for k, (p, a) in enumerate(seats))
            cols = "1fr 1fr" if len(seats) > 1 else "1fr"
            cells += (f'<div style="position:relative;width:372px;height:196px;background:rgba(0,4,31,.72);box-shadow:inset 0 0 0 1px #222645">'
                      f'<span class="abs" style="left:12px;top:10px">{hull_img(hull, 130, 86)}</span>'
                      f'<span class="abs" style="left:152px;top:16px;font-size:16px">{hull}</span>'
                      f'<span class="abs cap" style="left:152px;top:40px;font-size:10px;color:{MUTE}">{"Crew vessel · " + str(len(seats)) + " seats" if len(seats) > 1 else "One seat"}</span>'
                      f'<div class="abs" style="left:12px;top:104px;width:348px;display:grid;grid-template-columns:{cols};gap:10px 12px">{grid}</div></div>')
        n = len(people(dom))
        rows += (f'<div class="abs row" style="left:70px;top:{y}px;gap:12px">'
                 f'<div style="position:relative;width:200px;height:196px;background:rgba(0,4,31,.72);box-shadow:inset 3px 0 0 {DOM[dom]}'
                 f'{";background:rgba(" + RGB[dom] + ",.14)" if yours else ""}">'
                 f'<span class="abs" style="left:10px;top:8px">{ark_img(dom, 180)}</span>'
                 f'<span class="abs" style="left:18px;top:112px;font-size:20px">{dom} Ark</span>'
                 f'<span class="abs" style="left:18px;top:140px;font-size:14px;color:{SOFT}">{n} people · AI flies {sum(1 for _, s in hulls for p, _ in s if not p)}</span>'
                 + (f'<span class="abs tagx" style="left:18px;top:164px;color:{DOM[dom]};box-shadow:inset 0 0 0 1px {DOM[dom]}">Your squad</span>' if yours else
                    f'<button class="btn sm def abs" type="button" style="left:18px;top:158px;height:30px;font-size:12px">Join {dom}</button>')
                 + f'</div>{cells}</div>')
        y += 210
    room = (f'<div class="abs" style="left:1480px;top:206px;width:370px;height:616px;background:rgba(0,4,31,.8);box-shadow:inset 0 0 0 1px #434C89">'
            f'<div class="lab" style="position:absolute;left:22px;top:20px">Race room</div>'
            f'<div class="abs big" style="left:22px;top:48px;font-size:34px">GULL-4821</div>'
            f'<div class="abs" style="left:22px;top:94px;font-size:14px;color:{SOFT}">Friends type the code, or press Join on your invite</div>'
            f'<div class="abs lab" style="left:22px;top:140px">People</div><div class="abs big" style="left:22px;top:162px;font-size:28px">7 of 12</div>'
            f'<div class="abs" style="left:22px;top:200px;font-size:14px;color:{SOFT}">Each squad seats up to 4 people (a party); AI flies every empty seat</div>'
            f'<div class="abs lab" style="left:22px;top:250px">Open seats</div>'
            f'<div class="abs row" style="left:22px;top:276px;gap:8px"><button class="ch" type="button" style="height:40px;padding:0 16px;--on:1;--tx:#E6E9FF"><span>Friends</span></button>'
            f'<button class="ch" type="button" style="height:40px;padding:0 16px;--on:0;--tx:#B8C0F0"><span>Anyone</span></button>'
            f'<button class="ch" type="button" style="height:40px;padding:0 16px;--on:0;--tx:#B8C0F0"><span>AI only</span></button></div>'
            f'<div class="abs lab" style="left:22px;top:346px">Squads</div>'
            f'<div class="abs row" style="left:22px;top:372px;gap:8px"><button class="ch" type="button" style="height:40px;padding:0 16px;--on:1;--tx:#E6E9FF"><span>Pick your own</span></button>'
            f'<button class="ch" type="button" style="height:40px;padding:0 16px;--on:0;--tx:#B8C0F0"><span>Even them out</span></button></div>'
            f'<div class="abs lab" style="left:22px;top:442px">Ready</div>'
            f'<div class="abs row" style="left:22px;top:468px;gap:6px">'
            + "".join(face_img(p, 34, ring=(INK if (p in READY) else LINE), op=(1 if p in READY or p == YOU else .6))
                      for d in DOM for p in people(d))
            + f'</div><div class="abs" style="left:22px;top:514px;font-size:14px;color:{SOFT}">3 of 7 ready · waiting on you, Wren, Quill, Rook</div>'
            f'<div class="abs" style="left:22px;top:560px;font-size:13px;color:{MUTE}">You host. Only the host can start.</div></div>')
    body = ('<div class="abs st-pill" style="inset:0">' + BACKDROP + lobby_head() + rows + room
            + f'<div class="abs" style="left:70px;top:850px;width:1380px;font-size:15px;color:{SOFT}">Press any AI seat to sit in it; press a person\'s seat to ask them to swap. '
              f'A crew vessel (the Orca, Goby and Pistol) is one hull in one slot, with a seat for each of you.</div>'
            + '<button class="btn def abs" type="button" style="left:1480px;top:846px;width:370px;height:56px"><span class="kc">Y</span>Ready</button>'
            + '<button class="btn commit abs" type="button" style="left:1480px;top:916px;width:370px;height:64px;font-size:20px;letter-spacing:.2em"><span class="kc">A</span>Start the race</button>'
            + f'<div class="abs" style="left:1480px;top:990px;width:370px;text-align:center;font-size:13px;color:{MUTE}">Start opens when everyone is ready, or after 60 s</div>'
            + '</div>')
    return page(f"Rev {REV} BLobby - {TITLES['BLobby']}", body, L_HELMET)


# ══ C: Start line ══════════════════════════════════════════════════════════════════════════════════════════════════
def c_lobby():
    out = (K.ground("cell", .45)
           + '<div class="abs" style="left:0;top:0;width:1920px;height:200px;background:linear-gradient(180deg,rgba(0,1,10,.9),rgba(0,1,10,0))"></div>'
           + f'<div class="lab abs" style="left:70px;top:46px">Tollmoor · the start line</div>'
           + '<div class="abs" style="left:70px;top:68px;font-size:46px">The Gullbone Cup</div>'
           + f'<div class="abs" style="left:70px;top:126px;font-size:16px;color:{SOFT}">Three Arks moored at the line. Board one to join her squad; every seat nobody holds is flown by the AI.</div>'
           + '<button class="btn sm def abs" type="button" style="right:70px;top:60px;height:40px"><span class="kc">B</span>Back</button>'
           + '<button class="btn sm def abs" type="button" style="right:220px;top:60px;height:40px"><span class="kc">X</span>Invite</button>')
    xs = {"Ruby": 70, "Jade": 680, "Gold": 1290}
    for dom, hulls in SQUADS:
        x = xs[dom]
        yours = YOU in people(dom)
        out += (f'<div class="abs" style="left:{x}px;top:196px;width:560px;height:700px;'
                f'{"background:radial-gradient(ellipse 60% 40% at 50% 26%,rgba(" + RGB[dom] + ",.22),rgba(0,0,0,0) 70%);" if yours else ""}">'
                f'<span class="abs" style="left:90px;top:10px">{ark_img(dom, 380, flip=(dom == "Ruby"))}</span>'
                f'<div class="abs col" style="left:0;top:228px;width:560px;align-items:center;gap:4px">'
                f'<span style="font-size:24px">{dom} Ark</span><span style="font-size:14px;color:{SOFT}">{len(people(dom))} people aboard</span></div>')
        # berths: three hulls in a fan under her, each with its seat faces over it
        for k, (hull, seats) in enumerate(hulls):
            bx = 10 + k * 184
            names = SEATS.get(hull, [""])
            fsz, fw = (28, 40) if len(seats) > 2 else (36, 70)
            faces = "".join(f'<span class="col" style="align-items:center;gap:3px;width:{fw}px">'
                            f'{face_img(p or a, fsz, ai=not p, ring=(DOM[dom] if p == YOU else (INK if p in READY else (INK if p else LINE))))}'
                            f'<span class="ell" style="font-size:12px;max-width:{fw}px;{"font-weight:700;" if p == YOU else ""}">{"You" if p == YOU else (p or a)}</span>'
                            + (f'<span class="cap" style="font-size:9px;color:{MUTE}">{names[j]}</span>' if len(seats) > 1 else "")
                            + '</span>' for j, (p, a) in enumerate(seats))
            out += (f'<div class="abs" style="left:{bx}px;top:300px;width:172px;height:300px">'
                    f'<span class="abs" style="left:6px;top:190px;width:160px;height:30px;border-radius:50%;background:radial-gradient(ellipse,rgba({RGB[dom]},.35),rgba(0,0,0,0) 70%);box-shadow:inset 0 0 0 1px rgba({RGB[dom]},.6)"></span>'
                    f'<span class="abs" style="left:16px;top:110px">{hull_img(hull, 140, 96)}</span>'
                    f'<div class="abs row" style="left:0;top:4px;width:172px;justify-content:center;gap:2px;flex-wrap:wrap">{faces}</div>'
                    f'<span class="abs" style="left:0;top:228px;width:172px;text-align:center;font-size:15px">{hull}</span></div>')
        btn = (f'<span class="abs tagx" style="left:200px;top:560px;color:{DOM[dom]};box-shadow:inset 0 0 0 1px {DOM[dom]}">You are aboard</span>' if yours
               else f'<button class="btn def abs" type="button" style="left:130px;top:548px;width:300px;height:48px;font-size:15px">Board the {dom} Ark</button>')
        out += btn + '</div>'
    allp = [p for d, _ in SQUADS for p in people(d)]
    strip = "".join(f'<span class="col" style="align-items:center;gap:4px">{face_img(p, 40, ring=(INK if p in READY else LINE), op=(1 if (p in READY or p == YOU) else .6))}'
                    f'<span style="font-size:12px">{"You" if p == YOU else p}</span></span>' for p in allp)
    out += (f'<div class="abs" style="left:0;top:880px;width:1920px;height:200px;background:linear-gradient(0deg,rgba(0,1,10,.92),rgba(0,1,10,0))"></div>'
            f'<div class="abs row" style="left:70px;top:930px;gap:14px">{strip}</div>'
            f'<div class="abs" style="left:70px;top:1010px;font-size:14px;color:{SOFT}">3 of 7 ready · the race starts when everyone is ready · Kestrel hosts</div>'
            '<button class="btn commit abs" type="button" style="left:1310px;top:940px;width:540px;height:64px;font-size:22px;letter-spacing:.3em"><span class="kc">A</span>Ready</button>')
    return page(f"Rev {REV} CLobby - {TITLES['CLobby']}", out)


# ══ the race HUD as built (Rev 157 picks): strip on top, standings on the left, the round minimap, the orders ═══════
RACE3 = [("Gold", .55, "1", False), ("Jade", .47, "2", True), ("Ruby", .40, "3", False)]
STAND = [("1", "Gold", 92, 11, "Badlands", "", False), ("2", "Jade", 84, 14, "The thicket", "+0:04", True),
         ("3", "Ruby", 71, 9, "Kaiju water", "+0:09", False)]


def radar(x, y, s=300, people_dots=True):
    """The round minimap as built (VoyageRaceChartGraphic.Radar): you in the middle, the map turned to the camera."""
    c = s / 2
    lanes = (f'<path d="M{c - 70} {s} C {c - 60} {c + 40}, {c - 90} {c - 60}, {c - 50} 0" fill="none" stroke="{DOM["Ruby"]}" stroke-opacity=".6" stroke-width="2"></path>'
             f'<path d="M{c} {s} C {c + 14} {c + 40}, {c - 14} {c - 50}, {c + 6} 0" fill="none" stroke="{DOM["Jade"]}" stroke-opacity=".8" stroke-width="2"></path>'
             f'<path d="M{c + 80} {s} C {c + 90} {c + 30}, {c + 60} {c - 60}, {c + 70} 0" fill="none" stroke="{DOM["Gold"]}" stroke-opacity=".6" stroke-width="2"></path>')
    hoops = (f'<circle cx="{c + 4}" cy="{c - 70}" r="6" fill="{LIME}"></circle><circle cx="{c - 6}" cy="{c - 130}" r="5" fill="none" stroke="{LIME}" stroke-width="1.5"></circle>')
    arks = (f'<path d="M{c} {c + 40} l9 16 l-9 -5 l-9 5 Z" fill="{DOM["Jade"]}"></path>'
            f'<path d="M{c + 78} {c - 40} l9 16 l-9 -5 l-9 5 Z" fill="{DOM["Gold"]}"></path>'
            f'<path d="M{c - 74} {c + 100} l9 16 l-9 -5 l-9 5 Z" fill="{DOM["Ruby"]}"></path>')
    me = f'<path d="M{c} {c - 12} l8 20 l-8 -6 l-8 6 Z" fill="{INK}"></path>'
    dots = ""
    if people_dots:
        # squadmates: small dots in your colour; rival people: a ring in their Ark's colour
        dots = (f'<circle cx="{c - 30}" cy="{c + 20}" r="4" fill="{DOM["Jade"]}"></circle><circle cx="{c + 22}" cy="{c + 56}" r="4" fill="{DOM["Jade"]}"></circle>'
                f'<circle cx="{c + 64}" cy="{c - 10}" r="6" fill="none" stroke="{DOM["Gold"]}" stroke-width="2"></circle>'
                f'<circle cx="{c - 58}" cy="{c - 26}" r="6" fill="none" stroke="{DOM["Ruby"]}" stroke-width="2"></circle>')
    svg = (f'<svg width="{s}" height="{s}" aria-hidden="true"><defs><clipPath id="rc"><circle cx="{c}" cy="{c}" r="{c - 2}"></circle></clipPath></defs>'
           f'<circle cx="{c}" cy="{c}" r="{c - 2}" fill="rgba(0,4,31,.82)" stroke="#434C89" stroke-width="2"></circle>'
           f'<g clip-path="url(#rc)"><circle cx="{c}" cy="{c - 170}" r="90" fill="rgba(230,233,255,.05)" stroke="rgba(230,233,255,.4)"></circle>'
           f'{lanes}{hoops}{arks}{dots}</g>{me}</svg>')
    return f'<div class="abs" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px">{svg}</div>'


ORDERS3 = [("H", "Stop at Hookwater", False), ("M", "Slide the panels", True), ("◀ ▶", "Change seat on the Orca", True),
           ("Menu", "Race map and orders", True)]


def world(extra_tags=True):
    w = K.race_world()
    if extra_tags:
        # people on rival squads carry their name over the hull, in their Ark's colour
        w += (person_tag(QUILL[0] + 60, QUILL[1] - 30, "Quill", "Gold") + vessel_img("Swordfish", QUILL[0], QUILL[1], 120)
              + person_tag(SABLE[0] + 60, SABLE[1] - 30, "Sable", "Ruby") + vessel_img("Goby and Pistol", SABLE[0], SABLE[1], 120))
    return w


QUILL = (1240, 560)   # a Gold person in the world, clear of the squad card and the feed
SABLE = (470, 520)    # a Ruby person on your Ark's flank, clear of the standings and the minimap


def vessel_img(hull, x, y, w):
    return (f'<img src="{HULL[hull]}" alt="{hull}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{w * .5:.0f}px;'
            f'object-fit:contain;mix-blend-mode:screen">')


def person_tag(cx, top, name, dom, extra=""):
    return (f'<div class="abs row" style="left:{cx - 70}px;top:{top}px;width:140px;justify-content:center;gap:6px">'
            f'{face_img(name, 22, ring=DOM[dom])}<span style="font-size:14px;color:{INK};text-shadow:0 0 6px #00010A">{name}</span>{extra}</div>')


def standings_crew(x=40, y=196, w=440):
    """A: the built standings rows, each with its crew under it: people lit, AI seats dim."""
    out = ""
    for place, dom, hull, hold, where, gap, you in STAND:
        crew = []
        for d, hulls in SQUADS:
            if d == dom:
                for _, seats in hulls:
                    crew += [(p, a) for p, a in seats]
        faces = "".join(face_img(p or a, 22, ai=not p, ring=(DOM[dom] if p == YOU else (INK if p else None)), op=(1 if p else .4))
                        for p, a in crew)
        names = ", ".join(("You" if p == YOU else p) for p, _ in crew if p)
        out += (f'<div class="col" style="gap:6px;padding:10px 14px;box-shadow:inset 3px 0 0 {DOM[dom]};'
                f'background:{"rgba(67,76,137,.35)" if you else "rgba(0,4,31,.82)"}">'
                f'<div class="row" style="gap:12px"><span class="big" style="font-size:22px;width:20px">{place}</span>'
                f'<span class="col" style="gap:4px;width:170px"><span style="font-size:15px;{"font-weight:700;" if you else ""}">{dom} Ark</span>'
                f'<span style="font-size:14px;color:{SOFT}">{where}</span></span>'
                f'<span class="col" style="gap:4px;width:96px">{hullbar(hull, dom, 96, 6)}<span class="num" style="font-size:14px;color:{SOFT}">{hull}%</span></span>'
                f'<span class="row" style="gap:6px;margin-left:auto">{i_gem(14)}<span class="big" style="font-size:15px">{hold}</span></span>'
                f'<span class="num" style="font-size:14px;color:{SOFT};width:44px;text-align:right">{gap}</span></div>'
                f'<div class="row" style="gap:4px;padding-left:32px">{faces}<span class="ell" style="font-size:14px;color:{SOFT};margin-left:8px;max-width:220px">{names}</span></div></div>')
    return f'<div class="abs col" style="left:{x}px;top:{y}px;width:{w}px;gap:4px">{out}</div>'


def hud_base(standings, with_tags=True, rad_y=None):
    return (world(with_tags) + K.strip_a(RACE3) + standings
            + radar(40, rad_y if rad_y is not None else 560, 280) + orders(ORDERS3, x=360, bottom=40, w=360) + VESSEL_HUD)


def a_hud():
    body = hud_base(standings_crew(), rad_y=600)
    body += K.toast("Sable boarded the Ruby Ark's Pistol seat", "Ruby now flies 2 people and 4 AI", "event", 150)
    return page(f"Rev {REV} AHud - {TITLES['AHud']}", body)


def b_hud():
    rows = ""
    for hull, seats in SQUADS[0][1]:
        names = SEATS.get(hull, [""])
        carry = {"Kestrel": 3, "Marlo": 0, "Tern": 5}
        seat_html = ""
        for k, (p, a) in enumerate(seats):
            who = "You" if p == YOU else (p or a)
            c = carry.get(p, 2 if not p else 0)
            seat_html += (f'<div class="row" style="gap:8px;height:30px">{face_img(p or a, 24, ai=not p, ring=(DOM["Jade"] if p == YOU else (INK if p else None)))}'
                          f'<span class="ell" style="font-size:14px;width:84px;{"font-weight:700;" if p == YOU else ""}">{who}</span>'
                          + (f'<span class="cap" style="font-size:10px;color:{MUTE};width:62px">{names[k]}</span>' if len(seats) > 1 else '<span style="width:62px"></span>')
                          + f'<span class="row" style="gap:4px;margin-left:auto">{i_gem(12)}<span class="num" style="font-size:14px">{c}</span></span></div>')
        rows += (f'<div class="row" style="gap:12px;align-items:flex-start;padding:10px 0;border-top:1px solid #222645">'
                 f'<span class="col" style="width:92px;align-items:center;gap:2px">{hull_img(hull, 84, 52)}<span style="font-size:13px;color:{SOFT}">{hull}</span></span>'
                 f'<div class="col" style="flex:1;gap:2px">{seat_html}</div></div>')
    card = (f'<div class="abs panel" style="right:40px;top:196px;width:400px;padding:14px 16px;box-sizing:border-box;box-shadow:inset 0 2px 0 {DOM["Jade"]}">'
            f'<div class="row" style="justify-content:space-between"><span class="lab">Your squad · Jade</span>'
            f'<span class="row" style="gap:6px;font-size:14px;color:{SOFT}">carrying {i_gem(12)}<span class="num" style="color:{INK}">12</span></span></div>'
            f'{rows}<div style="font-size:14px;color:{SOFT};margin-top:8px">Fly near the Ark to bank what you carry</div></div>')
    body = hud_base(K.standings_b(), rad_y=420) + card
    return page(f"Rev {REV} BHud - {TITLES['BHud']}", body)


def c_hud():
    feed_rows = [("Sable", "Ruby", "broke 2 of your plates", RED), ("Quill", "Gold", "banked 6 at the Gold Ark", INK),
                 ("Tern", "Jade", "broke 3 of Ruby's plates", INK), ("Rook", "Gold", "took 4 crystals off Marlo", RED)]
    feed = "".join(f'<div class="row" style="gap:10px;height:40px;padding:0 12px;background:rgba(0,4,31,.82);box-shadow:inset 3px 0 0 {DOM[d]}">'
                   f'{face_img(p, 26, ring=DOM[d])}<span style="font-size:15px;{"font-weight:700;" if True else ""}">{p}</span>'
                   f'<span style="font-size:14px;color:{c if c != INK else SOFT}">{w}</span></div>'
                   for p, d, w, c in feed_rows)
    feedbox = f'<div class="abs col" style="right:40px;top:256px;width:440px;gap:4px"><span class="lab" style="margin-bottom:4px">Rivals</span>{feed}</div>'
    # brackets on rival people in the world
    br = (f'<svg class="abs" style="left:{QUILL[0] - 15}px;top:{QUILL[1] - 15}px" width="150" height="90" aria-hidden="true"><path d="M0 18 V0 H18 M132 0 H150 V18 M150 72 V90 H132 M18 90 H0 V72" '
          f'fill="none" stroke="{DOM["Gold"]}" stroke-width="2.5"></path></svg>'
          f'<svg class="abs" style="left:{SABLE[0] - 15}px;top:{SABLE[1] - 15}px" width="150" height="90" aria-hidden="true"><path d="M0 18 V0 H18 M132 0 H150 V18 M150 72 V90 H132 M18 90 H0 V72" '
          f'fill="none" stroke="{DOM["Ruby"]}" stroke-width="2.5"></path></svg>')
    # the strip's pins carry how many people fly each Ark
    person = ('<svg width="10" height="12" viewBox="0 0 10 12" aria-hidden="true"><circle cx="5" cy="3" r="2.6" fill="none" stroke="#B8C0F0" stroke-width="1.3"></circle>'
              '<path d="M1 12 C1 7.5 9 7.5 9 12" fill="none" stroke="#B8C0F0" stroke-width="1.3"></path></svg>')
    ppl = "".join(f'<span class="abs row num" style="left:{600 + 720 * share - 20:.0f}px;top:116px;width:40px;justify-content:center;gap:3px;font-size:13px;color:{SOFT}">'
                  f'{person}{len(people(d))}</span>' for d, share, _, _ in RACE3)
    body = hud_base(K.standings_b(), rad_y=420) + br + feedbox + ppl
    body += K.toast("Sable is on your Ark", "Ruby's Pistol is breaking your plates", "threat", 150)
    return page(f"Rev {REV} CHud - {TITLES['CHud']}", body)


# ══ end boards ═════════════════════════════════════════════════════════════════════════════════════════════════════
RESULT = [("Gold", 1, 41, "0:00"), ("Jade", 2, 37, "+0:06"), ("Ruby", 3, 29, "+0:14")]   # dom, place, banked, into Gullbone
BANKED = {"Kestrel": 9, "Marlo": 7, "Zeko": 4, "Rosh": 3, "Tern": 11, "Jorin": 3, "Sable": 8, "Wren": 6, "Haradek": 7,
          "Ekora": 8, "Quill": 14, "Rook": 12, "Obelo": 15}
PLATES = {"Kestrel": 6, "Marlo": 11, "Zeko": 2, "Rosh": 5, "Tern": 4, "Jorin": 0, "Sable": 14, "Wren": 9, "Haradek": 1,
          "Ekora": 3, "Quill": 5, "Rook": 7, "Obelo": 2}


def end_backdrop():
    return (K.ground("heart", .55)
            + '<div class="abs" style="left:0;top:0;width:1920px;height:1080px;background:linear-gradient(180deg,rgba(0,1,10,.75),rgba(0,1,10,.35) 40%,rgba(0,1,10,.9))"></div>'
            + f'<div class="lab abs" style="left:70px;top:46px">The Gullbone Cup · the bank is shut</div>'
            + '<div class="abs" style="left:70px;top:68px;font-size:46px">Gold wins with 41 banked</div>')


def end_buttons(y=976):
    return ('<button class="btn def abs" type="button" style="left:1080px;top:%dpx;width:340px"><span class="kc">B</span>Finish</button>'
            '<button class="btn commit abs" type="button" style="left:1440px;top:%dpx;width:410px"><span class="kc">A</span>Race again, same squads</button>'
            '<div class="abs" style="left:70px;top:%dpx;font-size:14px;color:%s">You host: you choose. Everyone else sees "The host chooses" and Keep flying.</div>'
            % (y, y, y + 18, SOFT))


def crew_of(dom):
    for d, hulls in SQUADS:
        if d == dom:
            return hulls
    return []


def a_end():
    out = end_backdrop()
    spots = {"Gold": (690, 230, 160), "Jade": (110, 300, 90), "Ruby": (1270, 330, 60)}
    for dom, place, banked, _ in RESULT:
        x, top, step = spots[dom]
        out += (f'<div class="abs" style="left:{x}px;top:{top}px;width:540px;height:620px">'
                f'<span class="abs" style="left:110px;top:0">{ark_img(dom, 320)}</span>'
                f'<div class="abs" style="left:40px;top:178px;width:460px;height:{step}px;background:linear-gradient(180deg,rgba({RGB[dom]},.35),rgba(0,4,31,.85));'
                f'box-shadow:inset 0 3px 0 {DOM[dom]};display:flex;align-items:center;justify-content:center;gap:18px">'
                f'<span class="big" style="font-size:44px">{place}</span><span class="col"><span style="font-size:20px">{dom} Ark</span>'
                f'<span class="row" style="gap:6px;font-size:16px">{i_gem(14)}<span class="big">{banked}</span> banked</span></span></div>'
                f'<div class="abs col" style="left:40px;top:{190 + step}px;width:460px;gap:6px">')
        for hull, seats in crew_of(dom):
            fs = "".join(f'<span class="row" style="gap:6px">{face_img(p or a, 26, ai=not p, ring=(DOM[dom] if p == YOU else (INK if p else None)))}'
                         f'<span style="font-size:14px;{"font-weight:700;" if p == YOU else ""}">{"You" if p == YOU else (p or a)}</span>'
                         f'<span class="num" style="font-size:13px;color:{SOFT}">{BANKED[p or a]}</span></span>' for p, a in seats)
            out += (f'<div class="row" style="gap:10px;padding:6px 10px;background:rgba(0,4,31,.78)">{hull_img(hull, 64, 40)}'
                    f'<div class="row" style="gap:12px;flex-wrap:wrap;flex:1">{fs}</div></div>')
        out += '</div></div>'
    out += end_buttons()
    return page(f"Rev {REV} AEnd - {TITLES['AEnd']}", out)


def b_end():
    out = end_backdrop()
    for k, (dom, place, banked, into) in enumerate(RESULT):
        x = 70 + k * 600
        rows = ""
        for hull, seats in crew_of(dom):
            for j, (p, a) in enumerate(seats):
                who = "You" if p == YOU else (p or a)
                seat = (" · " + SEATS[hull][j]) if hull in SEATS else ""
                rows += (f'<div class="row" style="gap:10px;height:44px;padding:0 12px;border-top:1px solid #222645;'
                         f'{"background:rgba(" + RGB[dom] + ",.16);" if p == YOU else ""}">'
                         f'{face_img(p or a, 28, ai=not p, ring=(DOM[dom] if p == YOU else (INK if p else None)))}'
                         f'<span class="col" style="gap:1px;width:200px"><span class="ell" style="font-size:15px;{"font-weight:700;" if p == YOU else ""}">{who}</span>'
                         f'<span style="font-size:12px;color:{MUTE}">{hull}{seat}</span></span>'
                         f'<span class="num" style="width:70px;text-align:right;font-size:15px">{BANKED[p or a]}</span>'
                         f'<span class="num" style="width:70px;text-align:right;font-size:15px">{PLATES[p or a]}</span>'
                         f'<span class="num" style="width:60px;text-align:right;font-size:15px;color:{SOFT}">{(PLATES[p or a] * 3) % 7}</span></div>')
        out += (f'<div class="abs" style="left:{x}px;top:170px;width:570px;background:rgba(0,4,31,.86);box-shadow:inset 0 3px 0 {DOM[dom]}">'
                f'<div class="row" style="gap:14px;padding:14px 14px 10px"><span class="big" style="font-size:40px">{place}</span>'
                f'<span class="col"><span style="font-size:20px">{dom} Ark</span><span style="font-size:14px;color:{SOFT}">into Gullbone {into}</span></span>'
                f'<span class="row" style="gap:6px;margin-left:auto;font-size:22px">{i_gem(18)}<span class="big">{banked}</span></span></div>'
                f'<div class="row lab" style="gap:10px;padding:0 12px 6px;font-size:11px"><span style="width:238px">Seat</span>'
                f'<span style="width:70px;text-align:right">Banked</span><span style="width:70px;text-align:right">Plates</span><span style="width:60px;text-align:right">Hits</span></div>'
                f'{rows}</div>')
    awards = [("Top hauler", "Obelo (AI)", "Gold", "15 banked"), ("Plate breaker", "Sable", "Ruby", "14 plates"),
              ("Guard", "Marlo", "Jade", "stopped 5 raiders")]
    aw = "".join(f'<div class="row" style="gap:12px;width:330px;height:64px;padding:0 14px;background:rgba(0,4,31,.86);box-shadow:inset 3px 0 0 {DOM[d]}">'
                 f'{face_img(n.split(" ")[0], 36, ai=("AI" in n), ring=DOM[d])}<span class="col" style="gap:2px"><span class="lab" style="font-size:11px">{t}</span>'
                 f'<span style="font-size:15px">{n}</span><span style="font-size:13px;color:{SOFT}">{w}</span></span></div>' for t, n, d, w in awards)
    out += f'<div class="abs row" style="left:70px;top:876px;gap:16px">{aw}</div>' + end_buttons(986)
    return page(f"Rev {REV} BEnd - {TITLES['BEnd']}", out)


def c_end():
    out = end_backdrop()
    # the finish: Gullbone's mouth on the right, the Arks strung back along the line by when they came in
    out += (f'<div class="abs" style="left:1600px;top:170px;width:4px;height:470px;background:{INK};opacity:.6"></div>'
            f'<span class="abs lab" style="left:1540px;top:146px">Gullbone</span>')
    for k, (dom, place, banked, into) in enumerate(RESULT):
        y = 180 + k * 150
        x = {0: 1260, 1: 980, 2: 620}[k]
        out += (f'<div class="abs" style="left:120px;top:{y + 52}px;width:1480px;height:2px;background:rgba(184,192,240,.25)"></div>'
                f'<span class="abs" style="left:{x}px;top:{y - 10}px">{ark_img(dom, 220)}</span>'
                f'<div class="abs row" style="left:70px;top:{y + 20}px;gap:12px"><span class="big" style="font-size:34px">{place}</span>'
                f'<span class="col"><span style="font-size:18px">{dom} Ark</span><span class="num" style="font-size:14px;color:{SOFT}">{into}</span></span></div>'
                f'<span class="abs row" style="left:1630px;top:{y + 30}px;gap:8px;font-size:24px">{i_gem(18)}<span class="big">{banked}</span></span>')
    # each crew's line-up under the finish
    for k, (dom, place, banked, _) in enumerate(RESULT):
        x = 70 + k * 600
        cards = ""
        for hull, seats in crew_of(dom):
            fs = "".join(face_img(p or a, 30, ai=not p, ring=(DOM[dom] if p == YOU else (INK if p else None))) for p, a in seats)
            nm = ", ".join(("You" if p == YOU else (p or a)) for p, a in seats)
            tot = sum(BANKED[p or a] for p, a in seats)
            cards += (f'<div class="col" style="width:180px;align-items:center;gap:4px;padding:8px 0;background:rgba(0,4,31,.8)">'
                      f'{hull_img(hull, 120, 70)}<span class="row" style="gap:3px">{fs}</span>'
                      f'<span class="ell" style="font-size:13px;max-width:170px;color:{SOFT}">{nm}</span>'
                      f'<span class="row" style="gap:4px;font-size:14px">{i_gem(12)}<span class="num">{tot}</span></span></div>')
        out += (f'<div class="abs" style="left:{x}px;top:650px;width:570px">'
                f'<div class="lab" style="color:{DOM[dom]};margin-bottom:8px">{dom} squad</div><div class="row" style="gap:10px">{cards}</div></div>')
    out += end_buttons()
    return page(f"Rev {REV} CEnd - {TITLES['CEnd']}", out)


# ══ Compare: the nine boards at 0.3, A B C across, lobby HUD end down ═════════════════════════════════════════════════
def inner(html):
    s = html.index('<div style="width: 1920px; height: 1080px;')
    e = html.rindex("</div>\n</x-dc>")
    return html[s:e + 6]


def compare(boards):
    out = (f'<div class="abs" style="inset:0;background:radial-gradient(1200px 700px at 50% 30%,#0A1040 0%,#00041F 60%,#00010A 100%)"></div>'
           f'<span class="abs hd" style="left:40px;top:26px;font-size:20px;color:{SOFT}">Rev {REV} compare - three squads: the lobby, the race and the end, three ways</span>')
    heads = [("A  Docks, crew on the standings, podium (recommended)", "A"), ("B  Race room table, squad card, ledger", "B"),
             ("C  Start line, rival calls, finish line", "C")]
    for k, (t, _) in enumerate(heads):
        out += f'<span class="abs hd" style="left:{150 + k * 590}px;top:70px;font-size:14px">{t}</span>'
    for r, part in enumerate(["Lobby", "Hud", "End"]):
        out += f'<span class="abs lab" style="left:30px;top:{104 + r * 322 + 140}px;width:110px">{["Join a squad", "The race", "The end"][r]}</span>'
        for k, key in enumerate("ABC"):
            html = boards[key + part]
            body = inner(html)
            # the interactive lobby's holes cannot render inside the compare: show B/C-style static stand-in for A
            if "{{" in body:
                body = inner(STATIC_A_LOBBY)
            out += (f'<div class="abs" style="left:{150 + k * 590}px;top:{104 + r * 322}px;width:557px;height:313px;overflow:hidden;box-shadow:0 0 0 1px #434C89">'
                    f'<div style="transform:scale(.29);transform-origin:0 0">{body}</div></div>')
    return page(f"Rev {REV} Compare - {TITLES['Compare']}", out, C_HELMET)


def static_a_lobby():
    """A's lobby drawn without its logic, for the compare board (the same seats as at rest)."""
    cols = ""
    for dom, hulls in SQUADS:
        yours = YOU in people(dom)
        cards = ""
        for hull, seats in hulls:
            names = SEATS.get(hull, [""])
            chips = "".join(f'<div class="seat" style="height:44px;display:flex;align-items:center;gap:8px;padding:0 10px;--e:{DOM[dom] if p == YOU else "#434C89"}">'
                            f'{face_img(p or a, 28, ai=not p, ring=(DOM[dom] if p == YOU else (INK if p else LINE)))}'
                            f'<span class="col" style="gap:2px"><span style="font-size:14px">{"You" if p == YOU else (p or a)}</span>'
                            f'<span class="cap" style="font-size:10px;color:{MUTE}">{names[j] if len(seats) > 1 else ""} {"You" if p == YOU else ("Taken" if p else "Sit here")}</span></span></div>'
                            for j, (p, a) in enumerate(seats))
            cards += (f'<div style="position:relative;height:150px;background:rgba(0,4,31,.7);box-shadow:inset 0 0 0 1px #222645">'
                      f'<span class="abs" style="left:10px;top:18px">{hull_img(hull, 150, 100)}</span><span class="abs" style="left:14px;top:120px;font-size:15px">{hull}</span>'
                      f'<div class="abs" style="left:176px;top:14px;width:366px;display:grid;grid-template-columns:1fr 1fr;gap:8px">{chips}</div></div>')
        cols += (f'<div style="position:relative;width:560px;height:700px;{"background:rgba(" + RGB[dom] + ",.16)" if yours else ""}">'
                 f'<div class="abs" style="left:0;top:0;width:560px;height:3px;background:{DOM[dom]}"></div>'
                 f'<span class="abs" style="left:16px;top:16px;font-size:24px">{dom} Ark</span>'
                 f'<span class="abs" style="left:330px;top:44px">{ark_img(dom, 200, flip=(dom == "Jade"))}</span>'
                 f'<div class="abs col" style="left:8px;top:168px;width:544px;gap:10px">{cards}</div>'
                 f'<div class="btn def abs" style="left:8px;top:648px;width:544px;height:44px;font-size:15px">{"Your squad" if yours else "Join " + dom}</div></div>')
    body = ('<div class="abs st-pill" style="inset:0">' + BACKDROP + lobby_head()
            + f'<div class="abs row" style="left:70px;top:206px;gap:30px">{cols}</div>'
            + '<div class="abs" style="left:70px;top:930px;font-size:18px">Waiting on 3: Wren, Quill, Rook</div>'
            + '<div class="btn commit abs" style="left:1310px;top:926px;width:540px;height:64px;font-size:22px;letter-spacing:.3em"><span class="kc">A</span>Ready</div></div>')
    return page("A lobby at rest", body, L_HELMET)


# ══ Net: how it goes online ═════════════════════════════════════════════════════════════════════════════════════════
def net():
    def box(x, y, w, h, title, lines, edge=LINE, tint="rgba(0,4,31,.86)"):
        ls = "".join(f'<div style="font-size:15px;line-height:1.45;color:{SOFT};margin-top:6px">{t}</div>' for t in lines)
        return (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;padding:16px 18px;box-sizing:border-box;background:{tint};'
                f'box-shadow:inset 0 3px 0 {edge},inset 0 0 0 1px #222645"><div class="hd" style="font-size:15px;color:{INK}">{title}</div>{ls}</div>')

    out = (f'<div class="abs" style="inset:0;background:radial-gradient(1200px 700px at 50% 30%,#0A1040 0%,#00041F 60%,#00010A 100%)"></div>'
           f'<div class="abs" style="left:70px;top:40px;font-size:34px">Rev {REV} - how three squads race online</div>'
           f'<div class="abs" style="left:70px;top:88px;width:1780px;font-size:16px;color:{SOFT}">Today a voyage party is one squad (up to 3 people) in parallel worlds: each machine sails its own Ark and the host sends '
           f'course, Ark pose and counts (PARTY.md). Three squads strike each other\'s Arks and race for the same crystals, so the race needs one shared race: one room, the host the authority.</div>')
    # the room diagram
    out += box(70, 150, 560, 300, "1  One race room", [
        "A UGS session (Relay) of up to 12 people, protocol bumped: the Cup's own room, not the menu party.",
        "A squad is a party of up to 4: its leader brings it in whole; anyone may also take an open seat (Friends / Anyone / AI only).",
        "Each squad: 3 hulls, a crew vessel is 1 hull with a seat per person (Rev 170 B). Every empty seat is AI on the host.",
        "No join mid-race. A person who drops gives the seat back to the AI."], DOM["Jade"])
    out += box(680, 150, 560, 300, "2  The host is the authority", [
        "The host sails all three Arks: their course, helm, berths, stops and the bank clock.",
        "Plates: a hit is found by the shooter's machine and sent to the host; the host checks range and the plate's tier, "
        "steps it down and sends the change to all (ArkStrikes, Prism.Strikes).",
        "Crystals: laid from the race seed on every machine with ids; a take is a claim, the host's first yes wins.",
        "Banking, hull, the out line and the result are the host's."], DOM["Ruby"])
    out += box(1290, 150, 560, 300, "3  What stays local", [
        "Each route's world (thicket walls, predators, kaiju) stays parallel, as today: only the squad on that lane meets it.",
        "Hoops, the strip, the minimap, toasts and the feel (kick, lines, whoosh) are drawn by each machine from the synced state.",
        "Vessels are already network players (NGO): rivals see you fly, shoot and carry.",
        "AI crews fly only on the host (as the rival crews do now) and are networked vessels."], DOM["Gold"])
    msgs = [("cosmicshore.race.room", "host to all", "reliable", "squads, seats, who is ready, the seed, start"),
            ("cosmicshore.race.seat", "person to host", "reliable", "take a seat, ask to swap, ready"),
            ("cosmicshore.race.arks", "host to all", "unreliable 10 Hz", "three Ark course poses (VoyageArkPose x3, ~1.3 KB/s)"),
            ("cosmicshore.race.strike", "shooter to host", "reliable", "Ark, plate index, the hit"),
            ("cosmicshore.race.plates", "host to all", "reliable, batched 5 Hz", "plate tier changes as deltas"),
            ("cosmicshore.race.crystal", "both ways", "reliable", "claim / granted / banked; the host's tally per seat"),
            ("cosmicshore.race.end", "host to all", "reliable", "standings, every seat's haul, awards, Race again")]
    rows = "".join(f'<div class="row" style="gap:16px;height:36px;border-top:1px solid #222645;font-size:14px">'
                   f'<span style="width:280px;color:{INK}">{a}</span><span style="width:150px;color:{SOFT}">{b}</span>'
                   f'<span style="width:180px;color:{SOFT}">{c}</span><span style="color:{SOFT}">{d}</span></div>' for a, b, c, d in msgs)
    out += (f'<div class="abs" style="left:70px;top:480px;width:1170px;padding:16px 18px;box-sizing:border-box;background:rgba(0,4,31,.86);box-shadow:inset 0 0 0 1px #222645">'
            f'<div class="hd" style="font-size:15px;margin-bottom:8px">4  The messages (named NGO messages, like VoyageCourseLink)</div>{rows}</div>')
    out += box(1290, 480, 560, 400, "5  The steps, each playable", [
        "1. The room and the lobby: squads, seats, Ready, start; one person per squad, the rest AI. Arks synced from the host.",
        "2. Strikes and plates through the host; crystals claimed and banked through the host.",
        "3. Crew vessels: several people in one hull (Rev 170 B's LobbyCrew + riders at the start).",
        "4. Open seats to anyone (matchmaking), Race again with the same squads.",
        "Each step gets a two-machine hand test; step 1 can also be tested with 2 people on one squad."], INK)
    out += box(70, 840, 1170, 200, "6  Risks", [
        "12 networked vessels plus 3 Arks of ~700 prisms on phones: plate deltas only, the far Arks at half rate (Ark.FarSyncDistance).",
        "Host leaving ends the race for everyone with the standings at that moment (no host migration).",
        "Nothing here has run on two machines yet; PARTY.md's hand test was never run either."], RED)
    return page(f"Rev {REV} Net - {TITLES['Net']}", out)


def notes():
    def col(x, title, items):
        return (f'<div class="abs" style="left:{x}px;top:120px;width:560px"><div class="lab" style="color:{INK}">{title}</div>'
                + "".join(f'<div style="margin-top:12px;font-size:16px;line-height:1.5;color:{SOFT}">{t}</div>' for t in items) + '</div>')
    body = (f'<div class="abs" style="inset:0;background:radial-gradient(1200px 700px at 50% 30%,#0A1040 0%,#00041F 60%,#00010A 100%)"></div>'
            f'<div class="abs" style="left:70px;top:40px;font-size:34px">Rev {REV} notes - The Gullbone Cup for three squads</div>'
            + col(70, "Asked", [
                "Shombith, 2026-12-08: \"For ark race, legendary idea 3 squads can play this ark racing voyage, so 3 squads controlling separate arks "
                "with multi seat vessel support. For all of these we might need to rework the specific UIs as well so show me variations baby\".",
                "Read as: each of the three Arks (Jade, Ruby, Gold) can be a squad of people; a squad's hull can be a crew vessel with a person in every seat; "
                "the lobby, the race HUD and the end board change for it. The other two voyages he described (salvage and piracy) are another thread.",
                "Drawn with 7 people: Jade - you (Orca helm), Marlo (Orca sniper), Tern (Sparrow); Ruby - Sable and Wren (Goby and Pistol); "
                "Gold - Quill (Swordfish), Rook (Tiger Moth). The AI flies the other 8 seats."])
            + col(680, "The three", [
                "A (recommended): Docks - three Ark columns, every seat a chip, press an AI seat to sit in it (interactive). The race HUD is the built one, "
                "each standings row carrying its crew's faces, and people on rival squads named over their hulls. The end is a podium of Arks with each crew under hers.",
                "B: a race room table (one row a squad, the code, who may join, Even them out, the host's Start); in the race a squad card with every seat "
                "and what it carries; the end a ledger of every seat (banked, plates broken, hits) and three awards.",
                "C: the start line itself (board an Ark to join); in the race a feed of what rival people do to you and brackets on them; "
                "the end the finish line with gaps and each crew's line-up.",
                "Mix freely: a lobby, a HUD and an end from different letters."])
            + col(1290, "Rules held", [
                "The race HUD stays the one built from Rev 157 (strip, standings, round minimap, orders); options only add to it. One layout for every device, the game's text sizes.",
                "Domains: only Jade, Ruby, Gold. Difficulty: the voyage's locked 5 on the 1-9 scale; it sets the AI seats.",
                "Crew vessels come from Rev 170 B: one hull, one slot, a face on each seat; D-pad left and right change seat in the race.",
                "Recommended A: smallest change to the built HUD, and it shows who is in which squad everywhere the squad already shows.",
                "The networking plan is the Net board. Not built, not run in Unity. Awaiting a pick."]))
    return page(f"Rev {REV} notes - what was asked, the three, the rules held, the recommendation", body, h=900)


TITLES = {
    "Compare": "the lobby, the race HUD and the end board of A, B and C side by side",
    "ALobby": "Docks lobby: three Arks side by side, each with its three hulls and every seat; press a seat to sit in it (recommended)",
    "AHud": "Crew on the standings: the built race HUD, each Ark's row carrying its crew's faces, names over rival people in the world (recommended)",
    "AEnd": "Podium: the three Arks on steps, each crew under its Ark with what it banked (recommended)",
    "BLobby": "Race room table: one row a squad, the room's code, who may join and the host's Start beside it",
    "BHud": "Squad card: the built race HUD plus your squad's card, every seat and what it carries",
    "BEnd": "Ledger: three columns, every seat's banked crystals, plates broken and hits taken, three awards",
    "CLobby": "Start line: the three Arks moored at Tollmoor, each hull a berth under her; board an Ark to join",
    "CHud": "Rival calls: the built race HUD plus a feed of what rival people do to you, and brackets on them",
    "CEnd": "Finish line: the Arks in Gullbone's order with their gaps, each crew's line-up, race again together",
    "Net": "How it goes online: one race room, the host's authority, the messages, the steps",
}

STATIC_A_LOBBY = static_a_lobby()

if __name__ == "__main__":
    B = {"ALobby": a_lobby(), "AHud": a_hud(), "AEnd": a_end(), "BLobby": b_lobby(), "BHud": b_hud(), "BEnd": b_end(),
         "CLobby": c_lobby(), "CHud": c_hud(), "CEnd": c_end(), "Net": net()}
    B["Compare"] = compare(B)
    for key, html in B.items():
        (OUT / f"R{REV}{key}.dc.html").write_text(html, encoding="utf-8")
    (OUT / f"R{REV}Notes.dc.html").write_text(notes(), encoding="utf-8")
    print(f"wrote {len(B) + 1} boards for Rev {REV}")
