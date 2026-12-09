#!/usr/bin/env python3
"""Rev 180 boards: The Lamplighter at Lastlight - one broken merchant Ark, two jobs (Frogma v2 tab "Voyages",
Docs/MENU_REDESIGN_B.md).

Shombith, 2026-12-08: "There is an merchant ark broken down in the unknown region (the dark region where kaijus etc
thrive) just at the beginning point. There can be two voyages based on the same lore ... One a salvage mission ...
collect and bank a set to fix the ark, you receive a payment from the merchant ... One a piracy mission ... destroy the
already broken down ark by destroying its left over prisms and once it breaks all the elemental crystals break out and
in this line you also get an artifact. So I want this rather to a choice for the user, the voyage is presented with
you and in the lore section you can decide what do you want to do and the game suggests a crew for that. Piracy mission
gets you more pay but loses massive morale in the pilots who are not pirates but in the salvage mission pay is less and
morale loss is also low. ... show me variations baby"

  Compare      the choice itself (the piece that differs) for A, B, C and D, with Strip her picked
  A B C D      the briefing (02 The voyage) four ways, each with Mend her / Strip her, the suggested crew, pay and morale
  HudAMend     in game, HUD A (the wreck keeps the score in the world): Mend her
  HudAStrip    in game, HUD A: Strip her
  HudBMend     in game, HUD B (one strip on top): Mend her
  HudBStrip    in game, HUD B: Strip her
  Dock         the end at the dock, both paths: pay, the artifact, every pilot's morale
  Notes

Built on the briefing picked and built in Rev 152 B (the chrome is copied from it through r152_voyage_brief). Domains
are only Jade, Ruby and Gold; difficulty is one locked number 1-9 (no picker since PR 2476); elements have no colour.

    python3 Docs/MenuRedesignB/rounds/r180_lamplighter.py <scratch root> [rev]
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import r152_voyage_brief as r152  # noqa: E402  (HELMET, CHROME, EXTRA: the built shell)

REV = int(sys.argv[2]) if len(sys.argv) > 2 else 180
ROOT = pathlib.Path(sys.argv[1]) / "project" if len(sys.argv) > 1 else None


def blob(i):
    return "/_blob/" + i


ARK = blob("4bc54e7333144a4419defc4f26ca645b")        # the round Ark, three-quarter side (Rev 157)
ARK_STERN = blob("20c429f7555538055859656bd56d6747")  # the round Ark from astern
CELL = blob("e2bbab9654ec160b071c4cbe93a6af99")       # inside a cell (Rev 157)
APPROACH = blob("a398647b99d19d8ac40ba629c27f3c56")   # a cell from outside (Rev 157)
NEAR = blob("24cf8cddec05fc2a02e416db688b9c54")       # cell foam, neighbourhood scale (Rev 152)
PETAL = {"Time": blob("e03b21621508371bd46c7a14c927a62f"), "Charge": blob("9ee01934e52f7aabe5f6a2f0507c2e27"),
         "Mass": blob("a9c32075db456108f258ee18870cfd7c"), "Space": blob("c54396e3240aea76644a6234ad46b29a")}
HULL = {"Squirrel": blob("1e2d800cafa119e81563b39172cd33a4"), "Tiger Moth": blob("2fe0733ca1db0190c0a57bd9b815c2d5"),
        "Sparrow": blob("c9620040199b9680b3edeb1dba3de203"), "Thresher": blob("11dc955226f07007c27c7ecad458f6ab"),
        "Swordfish": blob("14f8e975a889d69b45d617ba1a345209"), "Dolphin": blob("14a8841294b0a83b0aae2641c1127f53")}

# The Ark's eight bunks (the Crew Morale proposal's starters plus two Pirates who came aboard). Morale 0-10.
CREW = [
    dict(k="jorin", name="Jorin Gullwing", first="Jorin", ftype="Pirate", guild="Gullbone Crew", src=blob("74e77ae905dbccda70d65c9099a435c1"), m=9, mend=-1, strip=2, captain=True),
    dict(k="haradek", name="Haradek Anchorkeel", first="Haradek", ftype="Pirate", guild="The Unmoored", src=blob("c6318b978c38aa46362f4e2fb76f81e1"), m=6, mend=-1, strip=2),
    dict(k="rosh", name="Rosh Rusthook", first="Rosh", ftype="Pirate", guild="Black Tide", src=blob("5bdd6be749a0289b2377c8f42df4aaec"), m=4, mend=-1, strip=2),
    dict(k="karenth", name="Karenth Amberweaver", first="Karenth", ftype="Merchant", guild="Brass Lantern Company", src=blob("5d8782538322da05fcd250ee12f8d3c6"), m=7, mend=2, strip=-5),
    dict(k="obelo", name="Obelo Stormstone", first="Obelo", ftype="Merchant", guild="Quayside Mutual", src=blob("dc0cc6561a522a6d1462a8b30aadcd32"), m=5, mend=0, strip=-3),
    dict(k="nedira", name="Nedira Shellward", first="Nedira", ftype="Aristocrat", guild="House Albrine", src=blob("7bec2d090d7cf7e0f3365639efd76419"), m=6, mend=1, strip=-4),
    dict(k="zeko", name="Zeko Mirethorn", first="Zeko", ftype="Hunter", guild="Deepreed Stalkers", src=blob("fe1892ef44f9673f76673254239bfdbc"), m=8, mend=0, strip=-2),
    dict(k="wyvendo", name="Wyvendo Waveline", first="Wyvendo", ftype="Hunter", guild="Hollowfen Trackers", src=blob("642bc120516a0e8bd9e3f59361c50846"), m=2, mend=0, strip=-3),
]
WHY = {
    "mend": {"Pirate": "No plunder in a mend", "Merchant": "Merchants help merchants", "Aristocrat": "An honest job",
             "Hunter": "Work is work", "karenth": "Her own Company's Ark"},
    "strip": {"Pirate": "Plunder", "Merchant": "Merchants don't rob merchants", "Aristocrat": "Beneath the Ark's name",
              "Hunter": "Not what they signed on for", "karenth": "You robbed her own Company"},
}
for c in CREW:
    for p in ("mend", "strip"):
        c["why_" + p] = WHY[p].get(c["k"], WHY[p][c["ftype"]])

# The two paths. Seats are the archetype asks; vessels are the vanilla six; pilots are the keenest aboard.
PATHS = {
    "mend": dict(
        verb="Mend her", type="Salvage", giver="Karenth Amberweaver", gfirst="Karenth", gtag="Merchant · Brass Lantern Company",
        gsrc=blob("5d8782538322da05fcd250ee12f8d3c6"), d=3, dword="Calm", pay="600",
        say="That's one of ours. Bring her crystal home to her hold and she'll sail again. The Company pays its debts.",
        goal="Gather her spilled crystal across Lastlight and bank it at her hold. Six of each element mends her drive.",
        also="Standing with the Brass Lantern Company", alsosub="They trust you, and pay you first next time",
        mood="Three Pirates grumble. Karenth is glad.", moodc="#B8C0F0",
        seats=[dict(arch="Pumper", hull="Squirrel", pilot="karenth", why="Gathers fastest"),
               dict(arch="Enhancer", hull="Tiger Moth", pilot="obelo", why="Holds her plates while you bank"),
               dict(arch="Harraser", hull="Sparrow", pilot="zeko", why="Silences what comes out of the Dark")]),
    "strip": dict(
        verb="Strip her", type="Piracy", giver="Jorin Gullwing", gfirst="Jorin", gtag="Pirate · Gullbone Crew · your captain",
        gsrc=blob("74e77ae905dbccda70d65c9099a435c1"), d=5, dword="Rough", pay="1,500",
        say="A fat merchant with her lights out and nobody watching. Crack what's left of her and the hold is ours. The Lamp too.",
        goal="Break her last prisms. When she breaks, her hold spills: take every crystal, and the Lamp.",
        also="The Lamplighter's Lamp", alsosub="An artifact for your Ark's hold · bounty crews take notice",
        mood="Five pilots lose heart. Wyvendo leaves at the dock.", moodc="#FF8A7C",
        seats=[dict(arch="Nuke", hull="Thresher", pilot="jorin", why="Breaks her plates in bulk"),
               dict(arch="Sapper", hull="Swordfish", pilot="haradek", why="Picks her last rows apart"),
               dict(arch="Nuke", hull="Dolphin", pilot="rosh", why="Sweeps up the spill")]),
}
NAME = "The Lamplighter at Lastlight"
WHERE = "Lastlight · the last lit cell before the Dark"
LORE = ("The Lamplighter, a Brass Lantern Company merchant Ark, lost her drive at Lastlight, one cell short of the Dark. "
        "Her hold burst and her crystal drifts loose through the cell. Her crew is waiting for help. So is everything that hunts out of the Dark.")
TRIP = "1 cell · 1 stop · 22 min"

BAND = "m >= 9 ? 'Devoted' : m >= 6 ? 'Content' : m >= 4 ? 'Uneasy' : m >= 1 ? 'Restless' : 'Leaves at the dock'"

# ── the kit ─────────────────────────────────────────────────────────────────────────────────────────────────────────
EXTRA = r152.EXTRA.replace("</style>\n</helmet>", """
.wreck{position:absolute;object-fit:contain;filter:grayscale(1) brightness(.5) contrast(1.15);transform:rotate(-9deg)}
.wreck.on{filter:grayscale(.35) brightness(.95) contrast(1.05)}
.dark{position:absolute;pointer-events:none;background:radial-gradient(ellipse at 100% 50%,#00010A 0,rgba(0,1,10,.92) 30%,rgba(0,1,10,0) 70%)}
.fork{position:relative;box-sizing:border-box;border:0;margin:0;cursor:pointer;text-align:left;color:#E6E9FF;font:inherit;background:rgba(0,4,31,.62);box-shadow:inset 0 0 0 1px rgba(67,76,137,.8);transition:box-shadow .25s,background .25s}
.fork:hover{box-shadow:inset 0 0 0 1px #747BAD}
.fork.on{background:rgba(0,4,31,.86);box-shadow:inset 0 0 0 1px #00D4FF}
.fork:focus-visible{outline:2px solid #00D4FF;outline-offset:3px}
.fork>*{pointer-events:none}
.face{border-radius:50%;object-fit:cover;object-position:50% 22%;display:block;flex:none}
.bar{display:flex;gap:2px}
.bar>i{display:block;width:9px;height:6px;background:#434C89}
.mv{font-family:'Chakra Petch',sans-serif;font-weight:700;font-size:15px;font-variant-numeric:tabular-nums}
.seat{display:flex;flex-direction:column;gap:6px;padding:12px 14px;box-sizing:border-box;background:rgba(0,4,31,.62);box-shadow:inset 0 0 0 1px rgba(67,76,137,.7)}
.hullimg{object-fit:contain;filter:drop-shadow(0 6px 14px rgba(0,0,0,.6))}
.petal{width:30px;height:30px;object-fit:contain;flex:none}
.swap{animation:rise .5s cubic-bezier(.2,.7,.2,1) both}
.crack{fill:none;stroke:#FF4B3A;stroke-width:2.5;vector-effect:non-scaling-stroke;stroke-linecap:round;opacity:.85}
.mote{position:absolute;width:10px;height:10px;transform:rotate(45deg);background:#E6E9FF;box-shadow:0 0 10px rgba(230,233,255,.7)}
</style>
</helmet>""")

HEAD = r152.HEAD
LIGHT = "#E6E9FF"


def page(title, inner, logic, chrome=True, h=1080):
    root = (f'<div style="width: 1920px; height: {h}px; position: relative; overflow: hidden; background: #00041F; '
            'color: #E6E9FF; font-family: \'Aldrich\', \'Chakra Petch\', sans-serif">')
    helmet = r152.HELMET.replace("</style>\n</helmet>", "</style>\n" + EXTRA)
    return (HEAD.format(title=title) + helmet + "\n" + root + (r152.CHROME if chrome else "") + inner + "</div>\n</x-dc>\n"
            f'<script type="text/x-dc" data-dc-script data-props=\'{{"$preview":{{"width":1920,"height":{h}}}}}\'>\n'
            + logic + "\n</script>\n</body>\n</html>\n")


def js_data():
    return ("const CREW = " + json.dumps(CREW, ensure_ascii=False) + ";\n"
            "const PATHS = " + json.dumps(PATHS, ensure_ascii=False) + ";\n"
            "const HULL = " + json.dumps(HULL) + ";\n"
            "const band = m => " + BAND + ";\n"
            "const sign = n => n > 0 ? '+' + n : n < 0 ? '\\u2212' + (-n) : '0';\n"
            "const tone = n => n > 0 ? '#99FF80' : n < 0 ? (n <= -3 ? '#FF4B3A' : '#FFD27A') : '#747BAD';\n"
            "const segs = (m, after) => { const o = []; for (let i = 0; i < 10; i++) o.push({ c: i < Math.min(m, after) ? '#E6E9FF' : i < Math.max(m, after) ? (after < m ? '#FF4B3A' : '#99FF80') : '#434C89' }); return o; };\n"
            "const byK = k => CREW.find(c => c.k === k);\n"
            "function crewRows(path) {\n"
            "  return CREW.map(c => { const d = path ? c[path] : 0, a = Math.max(0, Math.min(10, c.m + d)); const seat = path ? PATHS[path].seats.find(x => x.pilot === c.k) : null, s = !!seat;\n"
            "    return { name: c.name, first: c.first, src: c.src, ftype: c.ftype, guild: c.guild, d: sign(d), dc: tone(d), why: path ? c['why_' + path] : '',\n"
            "      band: band(a), bandc: a === 0 ? '#FF4B3A' : a <= 3 ? '#FFD27A' : '#B8C0F0', segs: segs(c.m, a), sails: s, hull: seat ? seat.hull : '', cap: !!c.captain }; });\n"
            "}\n"
            "function seats(path) {\n"
            "  return PATHS[path].seats.map((s, i) => { const p = byK(s.pilot); return { n: String(i + 1), arch: s.arch, hull: s.hull, hsrc: HULL[s.hull], pilot: p.first, psrc: p.src, why: s.why }; });\n"
            "}\n")


def bar_html(var="c.segs"):
    return f'<span class="bar"><sc-for list="{{{{{var}}}}}" as="g" hint-placeholder-count="10"><i style="background:{{{{g.c}}}}"></i></sc-for></span>'


def wreck_view(x, y, w, h, img=CELL, ark_w=None, dark=True):
    """The broken Lamplighter in Lastlight's cell, the Dark on the right."""
    aw = ark_w or int(w * .62)
    s = (f'<div class="mapframe" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">'
         f'<img src="{img}" alt="" style="filter:brightness(.8)">'
         f'<img class="wreck {{{{wreckCls}}}}" src="{ARK}" alt="The Lamplighter, adrift" style="left:{(w - aw) // 2 - int(w * .06)}px;top:{(h - int(aw * .56)) // 2}px;width:{aw}px;height:{int(aw * .56)}px">')
    for i, (mx, my) in enumerate([(.18, .3), (.26, .72), (.7, .2), (.62, .8), (.12, .55), (.8, .62), (.4, .14), (.46, .86)]):
        s += f'<span class="mote" style="left:{int(w * mx)}px;top:{int(h * my)}px;opacity:{{{{moteOp}}}};transition:opacity .4s"></span>'
    s += ('<sc-if value="{{cracks}}" hint-placeholder-val="{{ true }}"><svg class="abs" style="left:0;top:0" width="%d" height="%d" viewBox="0 0 100 60" preserveAspectRatio="none" aria-hidden="true">'
          '<path class="crack" d="M38 22 l4 6 l-3 5 l5 7"></path><path class="crack" d="M55 18 l-2 7 l5 4"></path><path class="crack" d="M60 34 l6 3 l2 6"></path></svg></sc-if>') % (w, h)
    if dark:
        s += f'<div class="dark" style="right:0;top:0;width:{int(w * .45)}px;height:{h}px"></div>'
        s += f'<span class="lab abs" style="right:18px;top:{h // 2 - 10}px;color:#747BAD">The Dark</span>'
    return s + '</div>'


def seats_html(x, y, w, cols=3):
    return (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;display:grid;grid-template-columns:repeat({cols},1fr);gap:12px">'
            '<sc-for list="{{seats}}" as="s" hint-placeholder-count="3"><div class="seat swap">'
            '<span class="lab" style="font-size:12px">Seat {{s.n}} · {{s.arch}}</span>'
            '<div class="row" style="gap:10px"><img class="hullimg" src="{{s.hsrc}}" alt="{{s.hull}}" style="width:96px;height:56px">'
            '<img class="face" src="{{s.psrc}}" alt="{{s.pilot}}" style="width:40px;height:40px">'
            '<span style="display:flex;flex-direction:column"><span style="font-size:17px">{{s.hull}}</span><span style="font-size:14px;color:#B8C0F0">{{s.pilot}}</span></span></div>'
            '<span style="font-size:14px;color:#B8C0F0">{{s.why}}</span></div></sc-for></div>')


def buttons(x, y, label="{{go}}"):
    return (f'<div class="abs row" style="left:{x}px;top:{y}px;gap:16px"><button class="btn def" type="button" style="width:150px"><span class="kc">B</span>Back</button>'
            f'<button class="btn commit" type="button" style="width:274px"><span class="kc">A</span>{label}</button></div>')


PATH_VALS = """
      wreckCls: st.path === 'mend' ? 'on' : '', cracks: st.path === 'strip', moteOp: st.path === 'strip' ? '1' : '.55',
      verb: P.verb, type: P.type, giver: P.giver, gfirst: P.gfirst, gtag: P.gtag, gsrc: P.gsrc, say: P.say, goal: P.goal,
      d: String(P.d), dword: P.dword, pay: P.pay, also: P.also, alsosub: P.alsosub, mood: P.mood, moodc: P.moodc,
      seats: seats(st.path), crew: crewRows(st.path), go: 'Ready your Ark',
      mend: () => this.setState({ path: 'mend' }), strip: () => this.setState({ path: 'strip' }),
      mendCls: st.path === 'mend' ? 'fork on' : 'fork', stripCls: st.path === 'strip' ? 'fork on' : 'fork',"""


def heading(x=520, y=176, w=880):
    return (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;display:flex;flex-direction:column;gap:6px">'
            f'<span class="lab">One wreck, two jobs · {WHERE}</span>'
            f'<span style="font-size:36px">{NAME}</span>'
            f'<span class="num" style="font-size:15px;color:#B8C0F0">{TRIP}</span></div>')


def fork_pair(x, y, w, h=96, gap=12):
    bw = (w - gap) // 2
    out = ''
    for i, (p, hand) in enumerate((("mend", "mend"), ("strip", "strip"))):
        P = PATHS[p]
        out += (f'<button type="button" class="{{{{{p}Cls}}}}" onClick="{{{{{hand}}}}}" style="position:absolute;left:{x + i * (bw + gap)}px;top:{y}px;width:{bw}px;height:{h}px;padding:14px 18px;display:flex;flex-direction:column;gap:6px">'
                f'<span class="row" style="justify-content:space-between"><span style="font-size:22px">{P["verb"]}</span><span class="lab" style="font-size:12px">{P["type"]}</span></span>'
                f'<span class="num" style="font-size:15px;color:#B8C0F0">Pay {P["pay"]} · difficulty {P["d"]} · {P["mood"]}</span></button>')
    return out


# ── A: the fork in the briefing (recommended) ───────────────────────────────────────────────────────────────────────
def board_a():
    inner = ('<div class="abs swap" style="left:40px;top:176px;width:440px;height:748px;overflow:hidden;background:#00010A">'
             '<img src="{{gsrc}}" alt="{{giver}}" style="position:absolute;left:0;top:0;width:100%;height:74%;object-fit:cover;object-position:50% 14%">'
             '<div class="abs" style="left:0;right:0;top:30%;bottom:0;background:linear-gradient(180deg,rgba(0,1,10,0),rgba(0,1,10,.92) 45%,#00010A 70%)"></div>'
             '<div class="abs" style="left:28px;right:28px;bottom:28px;display:flex;flex-direction:column;gap:8px">'
             '<span class="lab" style="color:#B8C0F0">{{gtag}}</span><span style="font-size:28px">{{giver}}</span>'
             '<p style="margin:8px 0 0;font-size:17px;line-height:1.55;color:#D2D7F5">“{{say}}”</p></div></div>')
    inner += heading()
    inner += wreck_view(520, 282, 880, 270)
    inner += f'<p class="abs" style="left:520px;top:564px;width:880px;margin:0;font-size:17px;line-height:1.55;color:#D2D7F5">{LORE}</p>'
    inner += '<span class="lab abs" style="left:520px;top:668px">What will you do?</span>'
    inner += fork_pair(520, 694, 880)
    inner += '<span class="lab abs" style="left:520px;top:808px">The crew suggests</span>'
    inner += seats_html(520, 834, 880)
    # right column: difficulty (locked), pay, the second reward, the crew's mood
    inner += ('<div class="abs" style="left:1440px;top:176px;width:440px;display:flex;flex-direction:column;gap:12px">'
              '<div class="row" style="justify-content:space-between"><span class="lab">Difficulty</span><span style="font-size:14px;color:#747BAD">Set by the voyage</span></div>'
              '<span class="row" style="gap:12px"><span class="big" style="font-size:34px">{{d}}</span><span style="font-size:17px;color:#B8C0F0">{{dword}}</span></span>'
              '<span class="lab" style="margin-top:6px">Pay</span><span class="big swap" style="font-size:30px">{{pay}}</span>'
              '<div class="swap" style="display:flex;flex-direction:column;gap:2px;padding:10px 0;border-top:1px solid rgba(67,76,137,.6)"><span style="font-size:18px">{{also}}</span><span style="font-size:14px;color:#747BAD">{{alsosub}}</span></div>'
              '<span class="lab" style="margin-top:2px">The crew’s mood</span><span style="font-size:15px;color:{{moodc}}">{{mood}}</span>'
              '<div style="display:flex;flex-direction:column;gap:7px"><sc-for list="{{crew}}" as="c" hint-placeholder-count="8">'
              '<div class="row" style="gap:10px"><img class="face" src="{{c.src}}" alt="" style="width:32px;height:32px">'
              '<span class="ell" style="width:96px;font-size:15px">{{c.first}}</span>' + bar_html() +
              '<span class="mv" style="width:30px;text-align:right;color:{{c.dc}}">{{c.d}}</span>'
              '<span class="ell" style="width:128px;font-size:13px;color:{{c.bandc}}">{{c.band}}</span></div></sc-for></div></div>')
    inner += buttons(1440, 960)
    logic = js_data() + """
class Component extends DCLogic {
  constructor(props) { super(props); this.state = { path: 'mend' }; }
  renderVals() {
    const st = this.state, P = PATHS[st.path];
    return {""" + PATH_VALS + """
    };
  }
}"""
    return page(f"Rev {REV} A - The fork in the briefing: the built Voyage page, the lore asks what you will do, crew and mood follow the pick (recommended)", inner, logic)


# ── B: two contracts side by side ──────────────────────────────────────────────────────────────────────────────────
def board_b():
    inner = (f'<div class="abs" style="left:40px;top:176px;width:1840px;display:flex;align-items:flex-end;justify-content:space-between">'
             f'<div style="display:flex;flex-direction:column;gap:6px"><span class="lab">One wreck, two offers · {WHERE}</span><span style="font-size:36px">{NAME}</span></div>'
             f'<span class="num" style="font-size:15px;color:#B8C0F0;padding-bottom:6px">{TRIP}</span></div>')
    inner += wreck_view(40, 262, 1840, 190, img=APPROACH, ark_w=520)
    inner += f'<p class="abs" style="left:40px;top:466px;width:1840px;margin:0;font-size:17px;line-height:1.55;color:#D2D7F5;text-align:center">{LORE}</p>'
    for i, p in enumerate(("mend", "strip")):
        P = PATHS[p]
        x = 40 + i * 932
        inner += (f'<button type="button" class="{{{{{p}Cls}}}}" onClick="{{{{{p}}}}}" style="position:absolute;left:{x}px;top:540px;width:908px;height:400px;padding:22px 26px">'
                  f'<div class="row" style="gap:20px;align-items:flex-start">'
                  f'<img class="face" src="{P["gsrc"]}" alt="" style="width:96px;height:96px">'
                  f'<span style="display:flex;flex-direction:column;gap:4px;flex:1"><span class="lab">{P["type"]} · offered by {P["gfirst"]}</span>'
                  f'<span style="font-size:28px">{P["verb"]}</span><span style="font-size:16px;line-height:1.5;color:#D2D7F5">“{P["say"]}”</span></span></div>'
                  f'<div style="display:grid;grid-template-columns:120px 200px 1fr;gap:18px;margin-top:20px;padding-top:16px;border-top:1px solid rgba(67,76,137,.6)">'
                  f'<span class="set" data-l="Difficulty"><span class="big" style="font-size:26px">{P["d"]}</span> <span style="font-size:15px;color:#B8C0F0">{P["dword"]}</span></span>'
                  f'<span class="set" data-l="Pay"><span class="big" style="font-size:26px">{P["pay"]}</span></span>'
                  f'<span class="set" data-l="{"Also" if p == "mend" else "Artifact"}"><span style="font-size:17px">{P["also"]}</span></span></div>'
                  f'<div style="margin-top:16px;display:flex;flex-direction:column;gap:8px"><span class="lab">The crew</span><span class="row" style="gap:8px">'
                  f'<sc-for list="{{{{{p}Crew}}}}" as="c" hint-placeholder-count="8"><span style="display:flex;flex-direction:column;align-items:center;gap:3px;width:52px">'
                  f'<img class="face" src="{{{{c.src}}}}" alt="{{{{c.first}}}}" style="width:40px;height:40px;opacity:{{{{c.op}}}}"><span class="mv" style="font-size:14px;color:{{{{c.dc}}}}">{{{{c.d}}}}</span></span></sc-for>'
                  f'<span style="margin-left:14px;font-size:15px;color:{P["moodc"]};max-width:250px;line-height:1.4">{P["mood"]}</span></span></div>'
                  f'<div class="row" style="gap:16px;margin-top:16px"><span class="lab">Suggested</span>'
                  + ''.join(f'<span class="row" style="gap:6px"><img class="hullimg" src="{HULL[s["hull"]]}" alt="" style="width:64px;height:38px"><span style="font-size:15px">{s["hull"]}</span></span>' for s in P["seats"]) +
                  '</div></button>')
    inner += ('<div class="abs row" style="left:40px;top:968px;gap:16px"><button class="btn def" type="button" style="width:150px"><span class="kc">B</span>Back</button></div>'
              '<div class="abs row" style="right:40px;top:968px;gap:16px"><span style="font-size:15px;color:#B8C0F0">{{pickedLine}}</span>'
              '<button class="btn commit" type="button" style="width:320px"><span class="kc">A</span>{{go}}</button></div>')
    logic = js_data() + """
const strip = c => ({ src: c.src, first: c.first, d: sign(c.d), dc: c.dc, op: '1' });
class Component extends DCLogic {
  constructor(props) { super(props); this.state = { path: 'strip' }; }
  renderVals() {
    const st = this.state, P = PATHS[st.path];
    const rows = p => CREW.map(c => ({ src: c.src, first: c.first, d: sign(c[p]), dc: tone(c[p]), op: c[p] === 0 ? '.55' : '1' }));
    return {""" + PATH_VALS + """
      mendCrew: rows('mend'), stripCrew: rows('strip'), go: 'Take ' + P.gfirst + '\\u2019s job',
      pickedLine: P.verb + ' · the crew suggested goes to Your Ark',
    };
  }
}"""
    return page(f"Rev {REV} B - Two offers: Karenth's contract and Jorin's whisper side by side, pick one", inner, logic)


# ── C: ask the crew ────────────────────────────────────────────────────────────────────────────────────────────────
def board_c():
    inner = heading(40, 176, 900)
    inner += f'<p class="abs" style="left:40px;top:282px;width:900px;margin:0;font-size:17px;line-height:1.55;color:#D2D7F5">{LORE}</p>'
    inner += wreck_view(980, 176, 900, 190, img=CELL, ark_w=430)
    # the balance: two sides, a line between
    inner += ('<div class="abs" style="left:40px;top:390px;width:1840px;height:84px">'
              '<button type="button" class="{{mendCls}}" onClick="{{mend}}" style="position:absolute;left:0;top:0;width:600px;height:84px;padding:12px 20px;display:flex;flex-direction:column;gap:4px">'
              '<span class="row" style="justify-content:space-between"><span style="font-size:24px">Mend her</span><span class="lab" style="font-size:12px">Salvage · for Karenth’s Company</span></span>'
              '<span class="num" style="font-size:15px;color:#B8C0F0">Pay 600 · difficulty 3</span></button>'
              '<div class="abs" style="left:620px;top:0;width:600px;height:84px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px">'
              '<span class="lab">Pay against the crew’s heart</span>'
              '<span style="position:relative;width:560px;height:2px;background:#434C89"><span class="abs" style="top:-7px;width:16px;height:16px;transform:rotate(45deg);background:#E6E9FF;left:{{knob}};transition:left .45s cubic-bezier(.2,.7,.2,1)"></span></span></div>'
              '<button type="button" class="{{stripCls}}" onClick="{{strip}}" style="position:absolute;left:1240px;top:0;width:600px;height:84px;padding:12px 20px;display:flex;flex-direction:column;gap:4px">'
              '<span class="row" style="justify-content:space-between"><span style="font-size:24px">Strip her</span><span class="lab" style="font-size:12px">Piracy · Jorin’s plan</span></span>'
              '<span class="num" style="font-size:15px;color:#B8C0F0">Pay 1,500 · the Lamp · difficulty 5</span></button></div>')
    # the crew as eight standing cards
    inner += ('<div class="abs" style="left:40px;top:500px;width:1840px;display:grid;grid-template-columns:repeat(8,1fr);gap:12px">'
              '<sc-for list="{{crew}}" as="c" hint-placeholder-count="8"><div style="position:relative;height:420px;overflow:hidden;background:#00010A;box-shadow:inset 0 0 0 1px {{c.edge}}">'
              '<img src="{{c.src}}" alt="{{c.name}}" style="position:absolute;inset:0;width:100%;height:70%;object-fit:cover;object-position:50% 18%;opacity:{{c.op}}">'
              '<div class="abs" style="left:0;right:0;top:34%;bottom:0;background:linear-gradient(180deg,rgba(0,1,10,0),#00010A 52%)"></div>'
              '<sc-if value="{{c.sails}}" hint-placeholder-val="{{ true }}"><span class="cap abs" style="left:12px;top:12px;font-size:12px;padding:3px 8px;background:#E6E9FF;color:#00041F">Sails · {{c.hull}}</span></sc-if>'
              '<div class="abs" style="left:14px;right:14px;bottom:14px;display:flex;flex-direction:column;gap:6px">'
              '<span class="lab" style="font-size:12px">{{c.ftype}}</span><span style="font-size:18px">{{c.first}}</span>'
              '<span class="row" style="gap:8px">' + bar_html() + '<span class="mv" style="color:{{c.dc}}">{{c.d}}</span></span>'
              '<span style="font-size:14px;color:{{c.bandc}}">{{c.band}}</span><span style="font-size:13px;color:#747BAD;line-height:1.35;min-height:36px">{{c.why}}</span></div></div></sc-for></div>')
    inner += ('<div class="abs row" style="left:40px;top:960px;gap:28px"><span style="font-size:17px;color:{{moodc}}">{{mood}}</span></div>')
    inner += buttons(1440, 950)
    logic = js_data() + """
class Component extends DCLogic {
  constructor(props) { super(props); this.state = { path: 'strip' }; }
  renderVals() {
    const st = this.state, P = PATHS[st.path];
    return {""" + PATH_VALS + """
      knob: st.path === 'mend' ? '20px' : '524px',
      crew: crewRows(st.path).map(c => Object.assign(c, { edge: c.sails ? '#00D4FF' : 'rgba(67,76,137,.7)', op: c.band === 'Leaves at the dock' ? '.45' : '1' })),
    };
  }
}"""
    return page(f"Rev {REV} C - Ask the crew: the pick moves a balance and every pilot's morale answers it", inner, logic)


# ── D: the wreck decides ─────────────────────────────────────────────────────────────────────────────────────────────
def board_d():
    inner = (f'<div class="abs" style="left:0;top:160px;width:1920px;height:920px;overflow:hidden">'
             f'<img src="{CELL}" alt="" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:brightness(.75)">'
             f'<img class="wreck {{{{wreckCls}}}}" src="{ARK}" alt="The Lamplighter, adrift" style="left:520px;top:120px;width:880px;height:494px;transition:filter .6s">'
             '<div class="dark" style="right:0;top:0;width:820px;height:920px"></div>'
             '<span class="lab abs" style="right:40px;top:440px;color:#747BAD">The Dark</span>')
    for (mx, my) in [(.3, .2), (.36, .62), (.62, .14), (.58, .7), (.26, .44), (.68, .5), (.44, .1), (.5, .74)]:
        inner += f'<span class="mote" style="left:{int(1920 * mx)}px;top:{int(920 * my)}px;opacity:{{{{moteOp}}}};transition:opacity .4s"></span>'
    inner += ('<sc-if value="{{cracks}}" hint-placeholder-val="{{ true }}"><svg class="abs" style="left:520px;top:120px" width="880" height="494" viewBox="0 0 100 60" preserveAspectRatio="none" aria-hidden="true">'
              '<path class="crack" d="M38 22 l4 6 l-3 5 l5 7"></path><path class="crack" d="M55 18 l-2 7 l5 4"></path><path class="crack" d="M60 34 l6 3 l2 6"></path></svg></sc-if></div>')
    inner += (f'<div class="abs" style="left:40px;top:186px;width:520px;display:flex;flex-direction:column;gap:8px">'
              f'<span class="lab">{WHERE}</span><span style="font-size:36px">{NAME}</span>'
              f'<p style="margin:4px 0 0;font-size:17px;line-height:1.55;color:#D2D7F5">{LORE}</p></div>')
    # the two prompts, anchored to the wreck: left = mend, right = strip
    inner += ('<button type="button" class="{{mendCls}}" onClick="{{mend}}" style="position:absolute;left:300px;top:560px;width:360px;padding:14px 18px;display:flex;flex-direction:column;gap:4px">'
              '<span class="row" style="gap:10px"><span class="kc">LB</span><span style="font-size:22px">Mend her</span></span>'
              '<span style="font-size:15px;color:#B8C0F0">Bank her crystal, light her up · Salvage</span></button>'
              '<button type="button" class="{{stripCls}}" onClick="{{strip}}" style="position:absolute;left:1260px;top:560px;width:360px;padding:14px 18px;display:flex;flex-direction:column;gap:4px">'
              '<span class="row" style="gap:10px;justify-content:flex-end"><span style="font-size:22px">Strip her</span><span class="kc">RB</span></span>'
              '<span style="font-size:15px;color:#B8C0F0;text-align:right">Break her, take it all · Piracy</span></button>')
    # the tray
    inner += ('<div class="abs swap glass" style="left:40px;top:720px;width:1840px;height:200px;padding:20px 26px;box-sizing:border-box;display:grid;grid-template-columns:300px 260px 1fr 470px;gap:28px">'
              '<div style="display:flex;flex-direction:column;gap:8px"><span class="row" style="gap:12px"><img class="face" src="{{gsrc}}" alt="" style="width:52px;height:52px"><span style="display:flex;flex-direction:column"><span class="lab" style="font-size:12px">{{type}} · {{gfirst}}</span><span style="font-size:22px">{{verb}}</span></span></span>'
              '<span style="font-size:15px;line-height:1.45;color:#D2D7F5">“{{say}}”</span></div>'
              '<div style="display:flex;flex-direction:column;gap:8px"><span class="set" data-l="Pay"><span class="big" style="font-size:28px">{{pay}}</span></span>'
              '<span class="set" data-l="Difficulty"><span style="font-size:17px">{{d}} · {{dword}}</span></span></div>'
              '<div style="display:flex;flex-direction:column;gap:10px"><span class="lab">The crew suggests</span><div class="row" style="gap:18px"><sc-for list="{{seats}}" as="s" hint-placeholder-count="3">'
              '<span class="row" style="gap:8px"><img class="hullimg" src="{{s.hsrc}}" alt="{{s.hull}}" style="width:84px;height:50px"><span style="display:flex;flex-direction:column"><span style="font-size:16px">{{s.hull}}</span><span style="font-size:13px;color:#B8C0F0">{{s.arch}} · {{s.pilot}}</span></span></span></sc-for></div>'
              '<span style="font-size:15px;color:#B8C0F0">{{also}}</span></div>'
              '<div style="display:flex;flex-direction:column;gap:10px"><span class="lab">The crew’s mood</span><span class="row" style="gap:6px"><sc-for list="{{crew}}" as="c" hint-placeholder-count="8">'
              '<span style="display:flex;flex-direction:column;align-items:center;gap:3px;width:50px"><img class="face" src="{{c.src}}" alt="{{c.first}}" style="width:38px;height:38px"><span class="mv" style="font-size:14px;color:{{c.dc}}">{{c.d}}</span></span></sc-for></span>'
              '<span style="font-size:15px;color:{{moodc}}">{{mood}}</span></div></div>')
    inner += ('<div class="abs row" style="right:40px;top:960px;gap:16px"><button class="btn def" type="button" style="width:150px"><span class="kc">B</span>Back</button>'
              '<button class="btn commit" type="button" style="width:274px"><span class="kc">A</span>{{go}}</button></div>')
    logic = js_data() + """
class Component extends DCLogic {
  constructor(props) { super(props); this.state = { path: 'mend' }; }
  renderVals() {
    const st = this.state, P = PATHS[st.path];
    return {""" + PATH_VALS + """
    };
  }
}"""
    return page(f"Rev {REV} D - The wreck decides: the Lamplighter fills the screen, Mend her on her left, Strip her on her right", inner, logic)


# ── Compare: the choice, the piece that differs ─────────────────────────────────────────────────────────────────────
def board_compare():
    cols = [
        ("A", "The fork in the briefing", "Two buttons under the lore. The giver portrait, pay, mood list and suggested seats all follow the pick."),
        ("B", "Two offers", "Two whole contracts at once. You read both before you pick; nothing changes but the outline."),
        ("C", "Ask the crew", "A balance between pay and heart. Eight pilot cards answer each pick with their morale."),
        ("D", "The wreck decides", "LB and RB on either side of the wreck. The wreck relights or cracks; one tray carries the rest."),
    ]
    inner = (f'<div class="abs" style="left:60px;top:50px;display:flex;flex-direction:column;gap:8px"><span class="lab">Rev {REV} · compare</span>'
             '<span style="font-size:36px">The choice itself, four ways, with Strip her picked</span>'
             '<span style="font-size:17px;color:#B8C0F0">Same lore, same pay, same crew. What differs is where the pick sits and what answers it.</span></div>')
    for i, (k, t, d) in enumerate(cols):
        x = 60 + i * 460
        inner += (f'<div class="abs" style="left:{x}px;top:190px;width:430px;display:flex;flex-direction:column;gap:14px">'
                  f'<span class="row" style="gap:12px"><span class="big" style="font-size:34px">{k}</span><span style="font-size:22px">{t}</span></span>'
                  f'<span style="font-size:15px;color:#B8C0F0;line-height:1.5;min-height:68px">{d}</span>')
        if k == "A":
            for p in ("mend", "strip"):
                P = PATHS[p]
                on = " on" if p == "strip" else ""
                inner += (f'<div class="fork{on}" style="padding:12px 16px;display:flex;flex-direction:column;gap:4px"><span class="row" style="justify-content:space-between"><span style="font-size:20px">{P["verb"]}</span><span class="lab" style="font-size:12px">{P["type"]}</span></span>'
                          f'<span style="font-size:14px;color:#B8C0F0">Pay {P["pay"]} · difficulty {P["d"]}</span></div>')
            inner += '<span class="lab">then</span>'
            inner += ''.join(f'<span class="row" style="gap:10px"><img class="hullimg" src="{HULL[s["hull"]]}" alt="" style="width:72px;height:42px"><span style="font-size:15px">{s["arch"]} · {s["hull"]}</span></span>' for s in PATHS["strip"]["seats"])
        elif k == "B":
            for p in ("mend", "strip"):
                P = PATHS[p]
                on = " on" if p == "strip" else ""
                inner += (f'<div class="fork{on}" style="padding:14px 16px;display:flex;gap:12px;align-items:center"><img class="face" src="{P["gsrc"]}" alt="" style="width:56px;height:56px">'
                          f'<span style="display:flex;flex-direction:column;gap:3px"><span style="font-size:20px">{P["verb"]}</span><span style="font-size:14px;color:#B8C0F0">Pay {P["pay"]} · {P["mood"]}</span></span></div>')
        elif k == "C":
            inner += ('<span style="position:relative;display:block;height:16px;margin:10px 0"><span class="abs" style="left:0;right:0;top:7px;height:2px;background:#434C89"></span>'
                      '<span class="abs" style="right:0;top:0;width:16px;height:16px;transform:rotate(45deg);background:#E6E9FF"></span></span>'
                      '<span class="row" style="justify-content:space-between"><span style="font-size:15px;color:#747BAD">Mend her</span><span style="font-size:15px">Strip her</span></span>')
            inner += '<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:8px">'
            for c in CREW:
                a = max(0, min(10, c["m"] + c["strip"]))
                col = "#99FF80" if c["strip"] > 0 else ("#FF4B3A" if c["strip"] <= -3 else "#FFD27A")
                inner += (f'<span style="display:flex;flex-direction:column;align-items:center;gap:4px"><img class="face" src="{c["src"]}" alt="" style="width:56px;height:56px;opacity:{".45" if a == 0 else "1"}">'
                          f'<span class="mv" style="color:{col}">{"+" if c["strip"] > 0 else "−"}{abs(c["strip"])}</span></span>')
            inner += '</div>'
        else:
            inner += (f'<div style="position:relative;height:250px;overflow:hidden;box-shadow:inset 0 0 0 1px rgba(67,76,137,.7)"><img src="{CELL}" alt="" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:brightness(.7)">'
                      f'<img class="wreck" src="{ARK}" alt="" style="left:70px;top:50px;width:290px;height:163px">'
                      '<svg class="abs" style="left:70px;top:50px" width="290" height="163" viewBox="0 0 100 60" preserveAspectRatio="xMidYMid meet" aria-hidden="true"><path class="crack" d="M38 22 l4 6 l-3 5 l5 7"></path><path class="crack" d="M55 18 l-2 7 l5 4"></path></svg>'
                      '<span class="fork" style="position:absolute;left:12px;bottom:12px;padding:8px 12px;font-size:16px"><span class="kc">LB</span> Mend her</span>'
                      '<span class="fork on" style="position:absolute;right:12px;bottom:12px;padding:8px 12px;font-size:16px">Strip her <span class="kc">RB</span></span></div>')
        inner += '</div>'
    inner += (f'<div class="abs" style="left:60px;top:780px;width:1800px;padding-top:18px;border-top:1px solid rgba(67,76,137,.6);display:flex;gap:40px">'
              f'<span style="font-size:17px;color:#B8C0F0">Every option shows the same three facts before Ready: the pay ({PATHS["mend"]["pay"]} or {PATHS["strip"]["pay"]}), '
              f'what it costs the crew, and the crew the game suggests. A is the recommendation: it is the Voyage page already built, with one new block.</span></div>')
    logic = "class Component extends DCLogic {\n  renderVals() { return {}; }\n}"
    return page(f"Rev {REV} Compare - the choice itself, four ways, Strip her picked", inner, logic, chrome=False)


# ── in game ──────────────────────────────────────────────────────────────────────────────────────────────────────────
def game_bg(path):
    s = (f'<img src="{CELL}" alt="" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">'
         '<div class="dark" style="right:0;top:0;width:900px;height:1080px"></div>')
    on = path == "mend"
    s += (f'<img class="wreck{" on" if on else ""}" src="{ARK}" alt="The Lamplighter" style="left:560px;top:250px;width:760px;height:427px">')
    if not on:
        s += ('<svg class="abs" style="left:560px;top:250px" width="760" height="427" viewBox="0 0 100 60" preserveAspectRatio="none" aria-hidden="true">'
              '<path class="crack" d="M38 22 l4 6 l-3 5 l5 7"></path><path class="crack" d="M55 18 l-2 7 l5 4"></path><path class="crack" d="M60 34 l6 3 l2 6"></path><path class="crack" d="M30 30 l-4 4 l2 6"></path></svg>')
    for (mx, my) in [(.2, .3), (.26, .72), (.74, .22), (.66, .8), (.14, .58), (.4, .15), (.47, .86), (.82, .5), (.33, .5)]:
        s += f'<span class="mote" style="left:{int(1920 * mx)}px;top:{int(1080 * my)}px"></span>'
    # the pilot's own vessel, centre-low, and the reticle
    s += f'<img class="hullimg" src="{HULL["Squirrel" if on else "Thresher"]}" alt="" style="position:absolute;left:860px;top:760px;width:200px;height:120px">'
    s += '<span class="abs" style="left:948px;top:528px;width:24px;height:24px;border:1px solid rgba(230,233,255,.7);border-radius:50%"></span>'
    return s


def objective(path, x=40, y=40):
    P = PATHS[path]
    txt = ("Bank six of each element at her hold" if path == "mend" else "Break her last prisms, then take the spill")
    return (f'<div class="abs panel sl" style="left:{x}px;top:{y}px;width:420px;padding:16px 20px;box-sizing:border-box;display:flex;flex-direction:column;gap:6px">'
            f'<span class="lab">{P["type"]} · {NAME}</span><span style="font-size:20px">{P["verb"]}</span><span style="font-size:15px;color:#B8C0F0">{txt}</span></div>')


def toast(kind, head, sub, y=150):
    return (f'<div class="toast t-{kind}" style="top:{y}px"><span class="hd" style="font-size:22px">{head}</span>'
            f'<span style="font-size:16px;color:#D2D7F5">{sub}</span></div>')


def dark_edge(dist):
    return ('<div class="abs" style="right:24px;top:380px;width:150px;display:flex;flex-direction:column;align-items:flex-end;gap:6px">'
            '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#FF8A7C" stroke-width="1.8" aria-hidden="true"><path d="M9 5l7 7-7 7"></path></svg>'
            f'<span class="lab" style="color:#FF8A7C">The Dark</span><span class="num" style="font-size:15px;color:#D2D7F5">{dist}</span></div>')


def squad_strip():
    return ('<div class="abs row" style="left:40px;bottom:40px;gap:12px">'
            + ''.join(f'<span class="row panel" style="gap:8px;padding:8px 12px"><img class="face" src="{c["src"]}" alt="" style="width:34px;height:34px"><span style="font-size:15px">{c["first"]}</span></span>'
                      for c in CREW if c["k"] in ("karenth", "obelo", "zeko")) + '</div>')


def hud_a(path):
    """HUD A: the world keeps the score. The wreck's hold wears the tally (mend) or her prism count (strip); the screen
    holds only the objective, the carried count and toasts."""
    inner = game_bg(path)
    inner += objective(path)
    if path == "mend":
        # four sockets ringed round her hold, in the world, each a petal with its count
        for i, (el, n) in enumerate((("Time", 6), ("Charge", 4), ("Mass", 5), ("Space", 2))):
            x, y = 760 + i * 100, 430
            inner += (f'<span class="abs" style="left:{x}px;top:{y}px;width:80px;display:flex;flex-direction:column;align-items:center;gap:4px">'
                      f'<span style="width:50px;height:50px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:rgba(0,1,10,.55);box-shadow:inset 0 0 0 {"2px #E6E9FF" if n == 6 else "1px #747BAD"}">'
                      f'<img class="petal" src="{PETAL[el]}" alt="{el}" style="opacity:{1 if n == 6 else .55}"></span>'
                      f'<span class="big num" style="font-size:16px;text-shadow:0 1px 6px #00010A">{n}/6</span></span>')
        inner += '<span class="lab abs" style="left:820px;top:398px;color:#E6E9FF;text-shadow:0 1px 6px #00010A">Her hold · 17 of 24</span>'
        inner += ('<div class="abs row" style="left:880px;top:600px;gap:8px;padding:6px 12px;background:rgba(0,4,31,.7)"><span class="lab" style="color:#E6E9FF">Carrying</span>'
                  f'<img class="petal" src="{PETAL["Space"]}" alt="Space" style="width:22px;height:22px"><span class="big" style="font-size:18px">3</span></div>')
        inner += toast("threat", "Something stirs in the Dark", "Zeko: “Bank what you carry. I’ll keep it off her.”")
        inner += dark_edge("900 m")
    else:
        inner += ('<span class="abs" style="left:860px;top:252px;display:flex;flex-direction:column;align-items:center;gap:4px;text-shadow:0 1px 6px #00010A">'
                  '<span class="lab" style="color:#E6E9FF">Her last prisms</span><span class="big" style="font-size:34px">312</span></span>')
        inner += ('<span class="abs" style="left:1210px;top:330px;display:flex;align-items:center;gap:8px">'
                  '<span style="width:14px;height:14px;transform:rotate(45deg);border:2px solid #FFC740"></span><span class="lab" style="color:#FFC740">The Lamp · inside</span></span>')
        inner += ('<div class="abs row" style="left:840px;top:640px;gap:10px;padding:6px 12px;background:rgba(0,4,31,.7)"><span class="lab" style="color:#E6E9FF">Spilled</span><span class="big" style="font-size:18px">46</span>'
                  '<span class="lab" style="margin-left:8px;color:#E6E9FF">In your hold</span><span class="big" style="font-size:18px">31</span></div>')
        inner += toast("threat", "Her hold is cracking", "Jorin: “Keep at it. When she breaks, everything pours out.”")
        inner += dark_edge("600 m")
    inner += squad_strip() if path == "mend" else ('<div class="abs row" style="left:40px;bottom:40px;gap:12px">' + ''.join(
        f'<span class="row panel" style="gap:8px;padding:8px 12px"><img class="face" src="{c["src"]}" alt="" style="width:34px;height:34px"><span style="font-size:15px">{c["first"]}</span></span>'
        for c in CREW if c["k"] in ("jorin", "haradek", "rosh")) + '</div>')
    word = "Mend her" if path == "mend" else "Strip her"
    return page(f"Rev {REV} HUD A - {word}: the world keeps the score (on her hold), the screen only the objective and toasts",
                inner, "class Component extends DCLogic {\n  renderVals() { return {}; }\n}", chrome=False)


def hud_b(path):
    """HUD B: one strip on top, the race strip's place (Rev 157 A). The world holds only the wreck and the crystals."""
    inner = game_bg(path)
    inner += objective(path)
    if path == "mend":
        cells = ''.join(f'<span class="row" style="gap:8px"><img class="petal" src="{PETAL[el]}" alt="{el}" style="width:26px;height:26px;opacity:{1 if n == 6 else .6}">'
                        f'<span class="big num" style="font-size:20px;color:{"#E6E9FF" if n == 6 else "#B8C0F0"}">{n}<span style="color:#747BAD">/6</span></span></span>'
                        for el, n in (("Time", 6), ("Charge", 4), ("Mass", 5), ("Space", 2)))
        inner += (f'<div class="abs panel sl" style="left:560px;top:30px;width:800px;height:96px;padding:12px 24px;box-sizing:border-box;display:flex;flex-direction:column;gap:10px">'
                  f'<div class="row" style="justify-content:space-between"><span class="lab" style="color:#E6E9FF">The Lamplighter’s drive</span><span class="num" style="font-size:15px;color:#B8C0F0">17 of 24 banked</span></div>'
                  f'<div class="row" style="justify-content:space-between">{cells}<span class="row" style="gap:8px;padding-left:16px;border-left:1px solid #434C89"><span class="lab">Carrying</span><span class="big" style="font-size:20px">3</span></span></div></div>')
        inner += toast("event", "Space banked", "Her drive is at 71%. Seven to go.", y=150)
    else:
        inner += (f'<div class="abs panel sl" style="left:560px;top:30px;width:800px;height:96px;padding:12px 24px;box-sizing:border-box;display:flex;flex-direction:column;gap:10px">'
                  f'<div class="row" style="justify-content:space-between"><span class="lab" style="color:#E6E9FF">The Lamplighter</span><span class="num" style="font-size:15px;color:#B8C0F0">312 prisms left</span></div>'
                  f'<div class="row" style="gap:18px"><span style="flex:1;height:8px;background:#434C89;position:relative"><span class="abs" style="left:0;top:0;bottom:0;width:38%;background:#E6E9FF"></span></span>'
                  f'<span class="row" style="gap:6px"><span class="lab">Spilled</span><span class="big" style="font-size:20px">46</span></span>'
                  f'<span class="row" style="gap:6px"><span class="lab">Hold</span><span class="big" style="font-size:20px">31</span></span>'
                  f'<span class="row" style="gap:6px"><span style="width:12px;height:12px;transform:rotate(45deg);border:2px solid #747BAD"></span><span class="lab">Lamp</span></span></div></div>')
        inner += toast("threat", "The Dark heard her break", "A kaiju is coming up from the Dark. Grab the spill and go.", y=150)
    # proximity to the Dark: a thin vertical meter on the right edge
    inner += ('<div class="abs" style="right:30px;top:300px;height:480px;width:60px;display:flex;flex-direction:column;align-items:center;gap:8px">'
              '<span class="lab" style="font-size:12px;color:#FF8A7C">Dark</span><span style="flex:1;width:4px;background:#434C89;position:relative">'
              f'<span class="abs" style="left:-5px;width:14px;height:14px;transform:rotate(45deg);background:#FF8A7C;top:{"58%" if path == "mend" else "30%"}"></span></span>'
              '<span class="lab" style="font-size:12px">Her</span></div>')
    word = "Mend her" if path == "mend" else "Strip her"
    return page(f"Rev {REV} HUD B - {word}: one strip on top (the race strip's place), the Dark as an edge meter",
                inner, "class Component extends DCLogic {\n  renderVals() { return {}; }\n}", chrome=False)


# ── the dock ───────────────────────────────────────────────────────────────────────────────────────────────────────
def board_dock():
    inner = (f'<img src="{APPROACH}" alt="" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:brightness(.45)">'
             '<div class="abs" style="left:0;top:0;width:1920px;height:1080px;background:linear-gradient(90deg,rgba(0,1,10,.92),rgba(0,1,10,.55) 60%,rgba(0,1,10,.3))"></div>'
             f'<img class="wreck {{{{wreckCls}}}}" src="{ARK}" alt="" style="left:1180px;top:170px;width:640px;height:360px">'
             '<div class="abs row" style="right:40px;top:36px;gap:8px"><span class="lab">Board only: show</span>'
             '<button class="btn sm {{mBtn}}" type="button" onClick="{{mend}}">Mended</button><button class="btn sm {{sBtn}}" type="button" onClick="{{strip}}">Stripped</button></div>'
             '<div class="abs swap" style="left:60px;top:90px;width:1000px;display:flex;flex-direction:column;gap:10px">'
             f'<span class="lab">Docked · {NAME}</span><span style="font-size:44px">{{{{head}}}}</span><span style="font-size:18px;color:#D2D7F5">{{{{sub}}}}</span></div>'
             '<div class="abs swap" style="left:60px;top:300px;width:1000px;display:flex;gap:48px">'
             '<span class="set" data-l="Pay"><span class="big" style="font-size:44px">{{pay}}</span></span>'
             '<span class="set" data-l="{{alsoL}}"><span style="font-size:22px">{{also}}</span><span style="display:block;font-size:15px;color:#747BAD;margin-top:4px">{{alsosub}}</span></span></div>'
             '<span class="lab abs" style="left:60px;top:450px">The crew</span>'
             '<div class="abs" style="left:60px;top:482px;width:1220px;display:grid;grid-template-columns:1fr 1fr;gap:10px 40px">'
             '<sc-for list="{{crew}}" as="c" hint-placeholder-count="8"><div class="row" style="gap:12px;padding:8px 0;border-bottom:1px solid rgba(67,76,137,.45)">'
             '<img class="face" src="{{c.src}}" alt="" style="width:44px;height:44px">'
             '<span style="display:flex;flex-direction:column;width:140px"><span style="font-size:17px">{{c.first}}</span><span style="font-size:13px;color:#747BAD">{{c.ftype}}</span></span>'
             + bar_html() + '<span class="mv" style="width:30px;text-align:right;color:{{c.dc}}">{{c.d}}</span>'
             '<span style="display:flex;flex-direction:column;width:200px"><span style="font-size:14px;color:{{c.bandc}}">{{c.band}}</span><span class="ell" style="font-size:13px;color:#747BAD">{{c.why}}</span></span></div></sc-for></div>'
             '<sc-if value="{{leaves}}" hint-placeholder-val="{{ true }}"><div class="abs row t-threat" style="left:1330px;top:580px;width:550px;padding:16px 20px;box-sizing:border-box;gap:14px">'
             f'<img class="face" src="{CREW[7]["src"]}" alt="" style="width:56px;height:56px"><span style="display:flex;flex-direction:column;gap:4px"><span class="hd" style="font-size:18px">Wyvendo is leaving the Ark</span>'
             '<span style="font-size:15px;color:#D2D7F5">“I hunt. I don’t rob drifting merchants.” Their bunk is free.</span></span></div></sc-if>'
             '<div class="abs row" style="right:40px;top:968px;gap:16px"><button class="btn def" type="button" style="width:220px"><span class="kc">B</span>Finish</button>'
             '<button class="btn commit" type="button" style="width:300px"><span class="kc">A</span>Venture further</button></div>')
    logic = js_data() + """
const HEAD = { mend: 'The Lamplighter sails again', strip: 'The Lamplighter is dark for good' };
const SUB = { mend: 'Karenth\\u2019s Company paid at the dock. Her crew waved you off.', strip: 'Her hold is yours, and the Lamp with it. Every port will hear who did it.' };
class Component extends DCLogic {
  constructor(props) { super(props); this.state = { path: 'strip' }; }
  renderVals() {
    const st = this.state, P = PATHS[st.path];
    return {
      wreckCls: st.path === 'mend' ? 'on' : '', head: HEAD[st.path], sub: SUB[st.path], pay: P.pay,
      alsoL: st.path === 'mend' ? 'Standing' : 'Artifact', also: P.also, alsosub: P.alsosub,
      crew: crewRows(st.path), leaves: st.path === 'strip',
      mend: () => this.setState({ path: 'mend' }), strip: () => this.setState({ path: 'strip' }),
      mBtn: st.path === 'mend' ? 'soft' : 'def', sBtn: st.path === 'strip' ? 'soft' : 'def',
    };
  }
}"""
    return page(f"Rev {REV} Dock - the end at the dock, both ways: pay, the artifact or the standing, every pilot's morale", inner, logic, chrome=False)


def board_notes():
    rows = [
        ("The ask", "Shombith, 2026-12-08: one broken merchant Ark at the start of the Dark, two voyages from the same lore, picked in the lore section, the game suggests a crew; Piracy pays more and costs non-Pirates heavy morale, Salvage pays less and costs little."),
        ("The name", f"{NAME}. The Lamplighter is a Brass Lantern Company Ark (Karenth's own Company). Lastlight is a new cell: the last lit one before the Dark. The two paths are verbs, Mend her (Salvage) and Strip her (Piracy); the types stay types."),
        ("A (recommended)", "The Voyage page already built (Rev 152 B) with one new block under the lore: two buttons. Portrait, pay, the mood list and the three suggested seats follow the pick. Least new UI, nothing to learn."),
        ("B", "Two whole offers side by side, Karenth's and Jorin's. Reads like choosing a contract. Costs the route map: the wreck is a banner."),
        ("C", "The crew is the screen: eight cards answer each pick with their morale bar. Strongest on the morale trade-off; pay is quieter."),
        ("D", "The wreck fills the screen; LB / RB on her two sides. Most cinematic; the facts live in one tray."),
        ("In game", "HUD A keeps world facts in the world (the LOCKED 3D rule): four petal sockets on her hold for Mend, her prism count over her for Strip. HUD B puts both in one top strip where the race strip sits. Both: objective box top-left, toasts, the Dark's distance at the right edge."),
        ("Numbers (proposed)", "Mend: difficulty 3, pay 600, 6 of each element (24). Strip: difficulty 5, pay 1,500, the Lamp (artifact), notoriety. Morale: Pirates -1 on Mend, +2 on Strip; Karenth +2 / -5; other non-Pirates 0 or +1 / -2 to -4; at 0 a pilot leaves at the dock. Currency and artifacts have no system yet: hooks."),
        ("Suggested crews", "Mend: Squirrel (Pumper), Tiger Moth (Enhancer), Sparrow (Harraser). Strip: Thresher (Nuke), Swordfish (Sapper), Dolphin (Nuke). Pilots are the keenest aboard for each."),
        ("Open", "Is the pick locked once you sail, or can you turn pirate at the wreck? Does a Strip leave the Lamplighter gone from the board for good? Does the Brass Lantern Company refuse you work after?"),
    ]
    inner = (f'<div class="abs" style="left:60px;top:50px;width:1800px;display:flex;flex-direction:column;gap:14px"><span class="lab">Rev {REV} · notes</span>'
             f'<span style="font-size:36px">{NAME}: one wreck, two jobs</span>')
    for k, v in rows:
        inner += (f'<div style="display:grid;grid-template-columns:300px 1fr;gap:24px;padding-top:12px;border-top:1px solid rgba(67,76,137,.6)">'
                  f'<span class="lab" style="color:#E6E9FF">{k}</span><span style="font-size:17px;line-height:1.5;color:#D2D7F5">{v}</span></div>')
    inner += '</div>'
    return page(f"Rev {REV} - notes: what each option shows, the numbers proposed, what stays open", inner,
                "class Component extends DCLogic {\n  renderVals() { return {}; }\n}", chrome=False, h=900)


BOARDS = {
    "Compare": board_compare, "A": board_a, "B": board_b, "C": board_c, "D": board_d,
    "HudAMend": lambda: hud_a("mend"), "HudAStrip": lambda: hud_a("strip"),
    "HudBMend": lambda: hud_b("mend"), "HudBStrip": lambda: hud_b("strip"),
    "Dock": board_dock, "Notes": board_notes,
}

if __name__ == "__main__":
    ROOT.mkdir(parents=True, exist_ok=True)
    for k, fn in BOARDS.items():
        html = fn()
        (ROOT / f"R{REV}{k}.dc.html").write_text(html)
        print("wrote", f"R{REV}{k}", len(html))
