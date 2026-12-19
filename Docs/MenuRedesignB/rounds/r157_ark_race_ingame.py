#!/usr/bin/env python3
"""Rev 157 boards: The Gullbone Cup (the Ark Race) in game - the race HUD three ways, every race moment in the
recommended one, and the three world fixes (Frogma v2 tab "Voyages playtest", Docs/MENU_REDESIGN_B.md).

Shombith, 2026-12-01, after play-testing PR #2484: "The voyages start so close to each other and the hoops do not
dissappear like see regetta or arcade time games the green loop we can make them rotating or something but the ark is
still too slow and their movement is not at all interesting to see. For the in game UI I need mockups for everything :
The opponent ark health, the race, the map, the controls. Show me everything and then we implement".

  Compare      rival Ark health, the standings, the map and the controls, side by side for A, B and C
  A B C        the same moment (leg 2, the thicket) three ways
  A*           A on every race moment: Start, Go, Gullfold, Hookwater, Hit, Bank, Pause
  World*       the start spread, the hoops, the Ark's speed and motion
  Notes

Every word is the build's VoyageLines Race* line where one exists; new words are marked new in the notes. Text sizes are
the game's (labels 14, body 18, toasts 20-24). Domains are only Jade, Ruby and Gold.

    python3 Docs/MenuRedesignB/rounds/r157_ark_race_ingame.py <scratch root> [rev]
"""
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) / "project"
REV = int(sys.argv[2]) if len(sys.argv) > 2 else 157
ROOT.mkdir(parents=True, exist_ok=True)

INK, SOFT, MUTE, LINE = "#E6E9FF", "#B8C0F0", "#747BAD", "#434C89"
LIME, RED = "#99FF80", "#FF4B3A"
DOM = {"Jade": "#00D4FF", "Ruby": "#A600FF", "Gold": "#FFAE00"}
RGB = {"Jade": "0,212,255", "Ruby": "166,0,255", "Gold": "255,174,0"}


def blob(i):
    return f"/_blob/{i}"


ARK_SIDE = blob("4bc54e7333144a4419defc4f26ca645b")   # the round Ark under sail, three-quarter side
ARK_STERN = blob("20c429f7555538055859656bd56d6747")  # the round Ark from astern: the tube and its eight bells
SEA = {"approach": blob("a398647b99d19d8ac40ba629c27f3c56"), "through": blob("e293bf7c513c8c3b7a36ddf245605ea0"),
       "cell": blob("e2bbab9654ec160b071c4cbe93a6af99"), "heart": blob("f69e7b16ab9007e741f106259f76b32a")}
HULL = {"Sparrow": blob("c9620040199b9680b3edeb1dba3de203"), "Dolphin": blob("14a8841294b0a83b0aae2641c1127f53"),
        "Squirrel": blob("1e2d800cafa119e81563b39172cd33a4")}

PLACES = ["Tollmoor", "Gullfold", "Hookwater", "Gullbone"]
OUT_LINE = 25

HELMET = """<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin="anonymous">
<link href="https://fonts.googleapis.com/css2?family=Aldrich&amp;family=Chakra+Petch:wght@500;600;700&amp;display=swap" rel="stylesheet">
<style>
body{margin:0;background:#00010A}
.abs{position:absolute}
.row{display:flex;align-items:center}
.col{display:flex;flex-direction:column}
.lab{font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:14px;letter-spacing:.16em;text-transform:uppercase;color:#747BAD}
.hd{font-family:'Chakra Petch',sans-serif;font-weight:700;letter-spacing:.14em;text-transform:uppercase}
.big{font-family:'Chakra Petch',sans-serif;font-weight:700;letter-spacing:.04em;font-variant-numeric:tabular-nums}
.num{font-variant-numeric:tabular-nums}
.sl{clip-path:polygon(12px 0,100% 0,100% calc(100% - 12px),calc(100% - 12px) 100%,0 100%,0 12px)}
.kc{display:inline-flex;align-items:center;justify-content:center;min-width:28px;height:24px;padding:0 6px;box-sizing:border-box;border:1px solid #434C89;font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:14px;color:#E6E9FF;flex:none}
.btn{box-sizing:border-box;display:inline-flex;align-items:center;justify-content:center;gap:12px;height:56px;padding:0 26px;white-space:nowrap;border:0;cursor:pointer;font-family:'Chakra Petch',sans-serif;font-weight:700;font-size:18px;letter-spacing:.12em;text-transform:uppercase}
.commit{background:#A600FF;color:#FFFFFF}
.def{background:rgba(0,4,31,.78);color:#E6E9FF;box-shadow:inset 0 0 0 1px #747BAD}
.btn .kc{border-color:currentColor;color:inherit}
.btn:focus-visible{outline:2px solid #00D4FF;outline-offset:3px}
.panel{background:rgba(0,4,31,.82)}
.ark{position:absolute;object-fit:contain}
.toast{position:absolute;left:460px;width:1000px;padding:14px 0 16px;display:flex;flex-direction:column;align-items:center;gap:6px;text-align:center}
.t-event{background:linear-gradient(90deg,rgba(0,4,31,0),rgba(0,4,31,.88) 22%,rgba(0,4,31,.88) 78%,rgba(0,4,31,0))}
.t-threat{background:linear-gradient(90deg,rgba(82,5,3,0),rgba(82,5,3,.88) 22%,rgba(82,5,3,.88) 78%,rgba(82,5,3,0))}
.t-good{background:linear-gradient(90deg,rgba(0,4,31,0),rgba(0,4,31,.9) 22%,rgba(0,4,31,.9) 78%,rgba(0,4,31,0))}
.turn{animation:turn 5s linear infinite}
@keyframes turn{to{stroke-dashoffset:-240}}
.gone{animation:gone 2.4s ease-in infinite;transform-box:fill-box;transform-origin:center}
@keyframes gone{0%{opacity:.9;transform:scale(1)}35%{opacity:.9;transform:scale(1)}70%{opacity:0;transform:scale(1.35)}100%{opacity:0;transform:scale(1.35)}}
</style>
</helmet>"""

SCRIPT = ("<script type=\"text/x-dc\" data-dc-script data-props='{\"$preview\":{\"width\":1920,\"height\":%d}}'>\n"
          "class Component extends DCLogic {\nrenderVals() { return {}; }\n}\n</script>")


def page(title, body, h=1080):
    return (f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>{title}</title>\n'
            f'<script src="./support.js"></script>\n</head>\n<body>\n<x-dc>\n{HELMET}\n'
            f'<div style="width: 1920px; height: {h}px; position: relative; overflow: hidden; background: #00041F; color: #E6E9FF; '
            f"font-family: 'Aldrich', 'Chakra Petch', sans-serif\">\n{body}\n</div>\n</x-dc>\n{SCRIPT % h}\n</body>\n</html>\n")


# ── icons ───────────────────────────────────────────────────────────────────────────────────────────────────────────
def i_gem(s=16, c=INK):
    return (f'<svg width="{s * .75:.0f}" height="{s}" viewBox="0 0 12 16" aria-hidden="true"><path d="M6 0 L12 5 L6 16 L0 5 Z" '
            f'fill="none" stroke="{c}" stroke-width="1.6"></path></svg>')


def i_chev(s=18, c=INK):
    return (f'<svg width="{s}" height="{s}" viewBox="0 0 18 18" aria-hidden="true"><path d="M9 1 L17 16 L9 12 L1 16 Z" fill="{c}"></path></svg>')


def kc(k):
    return f'<span class="kc">{k}</span>'


# ── the world ───────────────────────────────────────────────────────────────────────────────────────────────────────
def ground(key, dim=.16):
    return (f'<img src="{SEA[key]}" alt="" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">'
            f'<div class="abs" style="inset:0;background:rgba(0,1,10,{dim})"></div>')


def ark_side(x, y, w, dom, flip=False, op=1.0, alt=None):
    t = "transform:scaleX(-1);" if flip else ""
    return (f'<img class="ark" src="{ARK_SIDE}" alt="{alt or dom + " Ark"}" style="left:{x}px;top:{y}px;width:{w}px;height:{w * .56:.0f}px;'
            f'{t}opacity:{op};filter:drop-shadow(0 0 2px rgba({RGB[dom]},.9)) drop-shadow(0 0 26px rgba({RGB[dom]},.35))">')


def ark_stern(x, y, w, dom="Jade", op=1.0):
    return (f'<img class="ark" src="{ARK_STERN}" alt="Your Ark from astern" style="left:{x}px;top:{y}px;width:{w}px;height:{w * .97:.0f}px;'
            f'opacity:{op};filter:drop-shadow(0 0 2px rgba({RGB[dom]},.9)) drop-shadow(0 0 30px rgba({RGB[dom]},.3))">')


def vessel(v, x, y, w, op=1.0):
    return (f'<img src="{HULL[v]}" alt="{v}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{w * .5:.0f}px;'
            f'object-fit:contain;mix-blend-mode:screen;opacity:{op}">')


def hoop(cx, cy, rx, ry, state, dom="Jade", w=None):
    """A race ring as the camera sees it. next = lime, turning; ahead = the Ark's colour, dim; passed = flares and goes."""
    col = {"next": LIME, "ahead": DOM[dom], "rival": DOM[dom], "passed": DOM[dom], "today": DOM[dom]}[state]
    op = {"next": 1, "ahead": .55, "rival": .4, "passed": .9, "today": .75}[state]
    sw = w or {"next": 7, "ahead": 4, "rival": 3, "passed": 4, "today": 5}[state]
    cls = ' class="turn"' if state == "next" else (' class="gone"' if state == "passed" else "")
    dash = ' stroke-dasharray="34 14"' if state == "next" else ""
    glow = (f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{LIME}" stroke-opacity=".25" stroke-width="{sw * 3}"></ellipse>'
            if state == "next" else "")
    return (f'<svg class="abs" style="left:0;top:0;overflow:visible" width="1" height="1" aria-hidden="true">{glow}'
            f'<ellipse{cls} cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{col}" stroke-opacity="{op}" '
            f'stroke-width="{sw}"{dash}></ellipse></svg>')


def gem_dot(x, y, s=1.0):
    return (f'<svg class="abs" style="left:{x}px;top:{y}px" width="{14 * s:.0f}" height="{20 * s:.0f}" viewBox="0 0 14 20" aria-hidden="true">'
            f'<path d="M7 0 L14 6 L7 20 L0 6 Z" fill="rgba(230,233,255,.85)"></path></svg>')


def flora(x, y, w, h):
    """The thicket's wall: a dim faceted band (the flora the hoops wind round)."""
    return (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:repeating-linear-gradient(115deg,'
            f'rgba(117,143,251,.16) 0 18px,rgba(0,1,10,0) 18px 40px);box-shadow:inset 0 0 0 1px rgba(117,143,251,.25);'
            f'clip-path:polygon(0 30%,20% 0,60% 12%,100% 0,100% 100%,70% 85%,30% 100%,0 80%)"></div>')


VESSEL_HUD = ('<div class="abs" style="right:40px;bottom:40px;width:380px;height:130px;box-shadow:inset 0 0 0 1px rgba(67,76,137,.5);'
              'display:flex;align-items:center;justify-content:center"><span class="lab">Vessel HUD, as today</span></div>')


def race_world(hit=False, rival_out=False, ruby=True):
    """Leg 2, the thicket: your Ark ahead of you, its next hoop lit, Gold ahead on the right, Ruby behind on the left."""
    return (ground("approach", .3)
            + hoop(1090, 280, 80, 108, "next") + hoop(1250, 220, 46, 62, "ahead") + hoop(470, 900, 190, 240, "passed")
            + hoop(1700, 230, 40, 54, "rival", "Gold")
            + (hoop(330, 420, 46, 62, "rival", "Ruby") + ark_side(140, 470, 330, "Ruby", flip=True, op=.45 if rival_out else 1) if ruby else "")
            + ark_side(1360, 250, 300, "Gold")
            + ark_stern(790, 430, 270, "Jade")
            + vessel("Squirrel", 640, 720, 150) + vessel("Dolphin", 1150, 760, 140)
            + gem_dot(1120, 620) + gem_dot(1080, 660, .8) + gem_dot(560, 650, .9)
            + (f'<div class="abs" style="left:700px;top:380px;width:520px;height:380px;border-radius:50%;'
               f'background:radial-gradient(ellipse,rgba(255,75,58,.22),rgba(255,75,58,0) 70%)"></div>' if hit else ""))


# ── shared HUD pieces ───────────────────────────────────────────────────────────────────────────────────────────────
def chip(figure="2nd of 3", line="Bank the most crystals at Gullbone"):
    """The objective box, as built (VoyageObjectiveBox): the voyage, its goal and your place."""
    return (f'<div class="abs panel" style="left:40px;top:40px;width:420px;padding:16px 20px;box-sizing:border-box;box-shadow:inset 2px 0 0 {INK}">'
            f'<div class="lab">The Gullbone Cup</div>'
            f'<div style="font-size:18px;margin-top:8px">{line}</div>'
            f'<div class="big" style="font-size:22px;margin-top:6px">{figure}</div></div>')


def toast(head, sub="", mood="event", top=150):
    col = {"event": INK, "threat": "#FB8E7E", "good": LIME}[mood]
    return (f'<div class="toast t-{mood}" style="top:{top}px"><span class="hd" style="font-size:22px;color:{col}">{head}</span>'
            + (f'<span style="font-size:15px;color:{SOFT}">{sub}</span>' if sub else "") + '</div>')


def hullbar(pct, dom, w=150, h=8):
    return (f'<span style="position:relative;display:inline-block;width:{w}px;height:{h}px;background:rgba(67,76,137,.5);flex:none">'
            f'<span class="abs" style="left:0;top:0;bottom:0;width:{pct}%;background:{RED if pct < 35 else DOM[dom]}"></span>'
            f'<span class="abs" style="left:{OUT_LINE}%;top:-4px;bottom:-4px;width:2px;background:{RED}"></span></span>')


def ark_plate(cx, top, dom, hull, hold, line, you=False, out=False, w=230):
    """A: a hull plate hung over an Ark in the world, the same size at any range (ArkHudPlate, Rev 120 B)."""
    name = f"{dom} Ark (you)" if you else f"{dom} Ark"
    op = .5 if out else 1
    body = ('<span style="font-size:14px;color:' + RED + '">Out of the race</span>' if out else
            f'<div class="row" style="gap:10px">{hullbar(hull, dom, w - 110)}<span class="num" style="font-size:14px;'
            f'color:{RED if hull < 35 else INK}">{hull}%</span><span class="row" style="gap:6px;margin-left:auto">{i_gem(14)}'
            f'<span class="big" style="font-size:15px">{hold}</span></span></div>')
    return (f'<div class="abs panel" style="left:{cx - w / 2:.0f}px;top:{top}px;width:{w}px;padding:9px 12px 10px;box-sizing:border-box;'
            f'box-shadow:inset 0 2px 0 {DOM[dom]};opacity:{op}">'
            f'<div class="row" style="gap:8px"><span style="font-size:15px;{"font-weight:700;" if you else ""}color:{INK}">{name}</span></div>'
            f'<div style="margin-top:7px">{body}</div>'
            + (f'<div style="font-size:14px;color:{SOFT};margin-top:6px;white-space:nowrap">{line}</div>' if line else "")
            + '</div>')


def stem(x, y1, y2, dom):
    return f'<span class="abs" style="left:{x}px;top:{y1}px;width:1px;height:{y2 - y1}px;background:rgba({RGB[dom]},.6)"></span>'


def course_line(x, y, w, arks, label="", right="", scale=1.0, cells=True, head_y=None):
    """The race on one line, Tollmoor to Gullbone: the stops, and every Ark at its place, numbered."""
    xs = [x + w * k / 3 for k in range(4)]
    seg = "".join(f'<span class="abs" style="left:{xs[k]:.0f}px;top:{y}px;width:{w / 3:.0f}px;height:2px;background:rgba(184,192,240,.45)"></span>'
                  for k in range(3))
    marks = ""
    for k, p in enumerate(PLACES):
        dia = k in (0, 3)
        shape = (f'transform:rotate(45deg);' if dia else 'border-radius:50%;')
        marks += (f'<span class="abs" style="left:{xs[k] - 7:.0f}px;top:{y - 6}px;width:14px;height:14px;{shape}background:#00041F;'
                  f'box-shadow:inset 0 0 0 2px {INK}"></span>')
        if cells:
            marks += (f'<span class="abs" style="left:{xs[k] - 60:.0f}px;top:{y + 14}px;width:120px;text-align:center;font-size:14px;'
                      f'color:{SOFT}">{p}</span>')
    pins = ""
    for dom, share, place, you in arks:
        px = x + w * share
        pins += (f'<span class="abs col" style="left:{px - 16:.0f}px;top:{y - 40}px;width:32px;align-items:center;gap:2px">'
                 f'<span class="big" style="font-size:14px;color:{INK}">{place}</span>'
                 f'<span style="transform:rotate(90deg);display:inline-flex">{i_chev(16 if not you else 20, DOM[dom])}</span></span>')
    head = ""
    hy = y - 70 if head_y is None else head_y
    if label or right:
        head = (f'<span class="abs" style="left:{x}px;top:{hy}px;font-size:15px;color:{INK};white-space:nowrap">{label}</span>'
                f'<span class="abs num" style="left:{x + w - 200}px;width:200px;text-align:right;top:{hy}px;font-size:15px;color:{SOFT}">{right}</span>')
    return seg + marks + pins + head


RACE = [("Gold", .55, "1", False), ("Jade", .47, "2", True), ("Ruby", .40, "3", False)]


def strip_a(arks=RACE, label="Leg 2 of 3 - The thicket - hoop 2 of 3", right="1:12", top=28):
    """A: the race strip, top centre: where every Ark is between Tollmoor and Gullbone."""
    return (f'<div class="abs panel" style="left:560px;top:{top}px;width:800px;height:104px"></div>'
            + course_line(600, top + 62, 720, arks, label, right, head_y=top + 10))


def orders(rows, x=40, bottom=40, w=330):
    """The controls you have right now: one key, one word each (the race's orders and the map)."""
    body = "".join(f'<div class="row" style="gap:12px;font-size:15px;color:{INK if on else SOFT}">{kc(k)}<span>{t}</span></div>'
                   for k, t, on in rows)
    return (f'<div class="abs panel col" style="left:{x}px;bottom:{bottom}px;width:{w}px;padding:14px 16px;box-sizing:border-box;gap:10px;'
            f'box-shadow:inset 2px 0 0 {LINE}"><span class="lab">Orders</span>{body}</div>')


ORDERS_RACE = [("Y", "Stop at Hookwater", False), ("Menu", "Race map and orders", True)]


def edge_mark(side, y, dom, words, hull):
    x = 18 if side == "left" else 1920 - 18 - 210
    arrow = (f'<span style="transform:rotate({-90 if side == "left" else 90}deg);display:inline-flex">{i_chev(18, DOM[dom])}</span>')
    inner = (f'{arrow if side == "left" else ""}<span class="col" style="gap:4px"><span style="font-size:14px;color:{INK}">{words}</span>'
             f'{hullbar(hull, dom, 120, 6)}</span>{arrow if side == "right" else ""}')
    return f'<div class="abs row panel" style="left:{x}px;top:{y}px;width:210px;padding:8px 10px;box-sizing:border-box;gap:10px">{inner}</div>'


# ── A: Plates ───────────────────────────────────────────────────────────────────────────────────────────────────────
def hud_a(hull=(84, 71, 92), hold=(14, 9, 11), lines=("Leg 2 - The thicket", "Leg 2 - Kaiju water", "Leg 2 - Predator badlands"),
          out=(False, False, False)):
    jade, ruby, gold = hull
    return (ark_plate(900, 350, "Jade", jade, hold[0], "", you=True)
            + stem(1510, 200, 250, "Gold") + ark_plate(1510, 118 + 40, "Gold", gold, hold[2], lines[2]).replace("top:158px", "top:150px")
            + stem(305, 400, 470, "Ruby") + ark_plate(305, 316, "Ruby", ruby, hold[1], lines[1], out=out[1]))


def board_a(extra="", toast_html="", order_rows=ORDERS_RACE, arks=RACE, strip_label="Leg 2 of 3 - The thicket - hoop 2 of 3",
            right="1:12", world=None, plates=None, figure="2nd of 3", goal="Bank the most crystals at Gullbone"):
    return ((world if world is not None else race_world()) + (plates if plates is not None else hud_a())
            + chip(figure, goal) + strip_a(arks, strip_label, right) + toast_html + orders(order_rows) + VESSEL_HUD + extra)


# ── B: Leaderboard ──────────────────────────────────────────────────────────────────────────────────────────────────
def standings_b(x=40, y=196, rows=None, w=420):
    rows = rows or [("1", "Gold", 92, 11, "Badlands", "", False), ("2", "Jade", 84, 14, "The thicket", "+0:04", True),
                    ("3", "Ruby", 71, 9, "Kaiju water", "+0:09", False)]
    out = ""
    for place, dom, hull, hold, where, gap, you in rows:
        out += (f'<div class="row" style="gap:12px;height:54px;padding:0 14px;box-shadow:inset 3px 0 0 {DOM[dom]};'
                f'background:{"rgba(67,76,137,.35)" if you else "rgba(0,4,31,.82)"}">'
                f'<span class="big" style="font-size:22px;width:20px">{place}</span>'
                f'<span class="col" style="gap:5px;width:180px"><span style="font-size:15px;{"font-weight:700;" if you else ""}">'
                f'{dom} Ark{" (you)" if you else ""}</span><span style="font-size:14px;color:{SOFT}">{where}</span></span>'
                f'<span class="col" style="gap:5px;width:96px">{hullbar(hull, dom, 96, 6)}<span class="num" style="font-size:14px;color:{SOFT}">{hull}%</span></span>'
                f'<span class="row" style="gap:6px;margin-left:auto">{i_gem(14)}<span class="big" style="font-size:15px">{hold}</span></span>'
                f'<span class="num" style="font-size:14px;color:{SOFT};width:44px;text-align:right">{gap}</span></div>')
    return f'<div class="abs col" style="left:{x}px;top:{y}px;width:{w}px;gap:4px">{out}</div>'


def minimap_b(x=40, y=700, s=300, title=True):
    """B: the three lanes from above, the cells as rings, every Ark a pointer on its lane, your hoops as ticks."""
    def lane(off, dom, bends):
        pts = [(s / 2 + off, s - 26)]
        for k in range(1, 9):
            yy = s - 26 - (s - 52) * k / 8
            pts.append((s / 2 + off + bends[k % len(bends)], yy))
        d = "M" + " L".join(f"{a:.0f},{b:.0f}" for a, b in pts)
        return f'<path d="{d}" fill="none" stroke="{DOM[dom]}" stroke-opacity=".7" stroke-width="2"></path>'
    cells = "".join(f'<circle cx="{s / 2}" cy="{s - 26 - (s - 52) * k / 3:.0f}" r="{s * .17:.0f}" fill="rgba(230,233,255,.05)" '
                    f'stroke="rgba(230,233,255,.4)" stroke-width="1"></circle>' for k in range(4))
    ticks = "".join(f'<circle cx="{s / 2 + (10 if k % 2 else -10)}" cy="{s - 26 - (s - 52) * (1 + (k + 1) / 4) / 3:.0f}" r="4" '
                    f'fill="{LIME if k == 1 else "none"}" stroke="{LIME}" stroke-width="1.5"></circle>' for k in range(3))
    arks = "".join(f'<g transform="translate({s / 2 + off:.0f},{s - 26 - (s - 52) * share:.0f})"><path d="M0 -9 L8 7 L0 3 L-8 7 Z" '
                   f'fill="{DOM[dom]}"></path></g>' for dom, off, share in (("Gold", 46, .55), ("Jade", 0, .47), ("Ruby", -46, .40)))
    svg = (f'<svg width="{s}" height="{s}" aria-hidden="true">{cells}{lane(-46, "Ruby", [0, -8, -14, -6])}{lane(0, "Jade", [0, 10, -10, 8])}'
           f'{lane(46, "Gold", [0, 6, 12, 4])}{ticks}{arks}</svg>')
    head = f'<div class="row" style="justify-content:space-between;width:{s}px"><span class="lab">Race map</span><span class="num" style="font-size:14px;color:{SOFT}">1:12</span></div>' if title else ""
    names = (f'<span class="abs" style="left:{s / 2 + 8:.0f}px;top:{s - 22}px;font-size:14px;color:{SOFT}">Tollmoor</span>'
             f'<span class="abs" style="left:{s / 2 + 8:.0f}px;top:2px;font-size:14px;color:{SOFT}">Gullbone</span>')
    return (f'<div class="abs panel col" style="left:{x}px;top:{y}px;padding:12px;gap:8px">{head}'
            f'<div style="position:relative;width:{s}px;height:{s}px">{svg}{names}</div></div>')


def world_marker(cx, top, dom, words):
    return (f'<div class="abs col" style="left:{cx - 80}px;top:{top}px;width:160px;align-items:center;gap:4px">'
            f'<span style="width:12px;height:12px;transform:rotate(45deg);box-shadow:inset 0 0 0 2px {DOM[dom]}"></span>'
            f'<span style="font-size:14px;color:{INK};text-shadow:0 0 6px #00010A">{words}</span></div>')


def board_b():
    return (race_world() + world_marker(1510, 200, "Gold", "Gold Ark") + world_marker(305, 420, "Ruby", "Ruby Ark")
            + chip() + standings_b() + minimap_b(40, 690, 290)
            + orders(ORDERS_RACE, x=380, bottom=40, w=300) + VESSEL_HUD)


# ── C: Ribbon ───────────────────────────────────────────────────────────────────────────────────────────────────────
def ring_gauge(dom, hull, s=44, you=False):
    r = s / 2 - 4
    circ = 2 * 3.14159 * r
    col = RED if hull < 35 else DOM[dom]
    return (f'<svg width="{s}" height="{s}" viewBox="0 0 {s} {s}" aria-hidden="true">'
            f'<circle cx="{s / 2}" cy="{s / 2}" r="{r}" fill="rgba(0,4,31,.9)" stroke="rgba(67,76,137,.6)" stroke-width="4"></circle>'
            f'<circle cx="{s / 2}" cy="{s / 2}" r="{r}" fill="none" stroke="{col}" stroke-width="4" stroke-dasharray="{circ * hull / 100:.1f} {circ:.1f}" '
            f'transform="rotate(-90 {s / 2} {s / 2})"></circle>'
            f'<path d="M{s / 2} {s / 2 - 8} L{s / 2 + 7} {s / 2 + 6} L{s / 2} {s / 2 + 2} L{s / 2 - 7} {s / 2 + 6} Z" fill="{DOM[dom]}" '
            f'transform="rotate(90 {s / 2} {s / 2})"></path></svg>')


def ribbon_c(x=60, y=930, w=1380, arks=None, compact=False):
    """C: the course as a ribbon along the bottom: the cells, your hoops, and every Ark at its place in a hull ring."""
    arks = arks or [("Gold", .55, 92, 11, False), ("Jade", .47, 84, 14, True), ("Ruby", .40, 71, 9, False)]
    xs = [x + 40 + (w - 80) * k / 3 for k in range(4)]
    base = (f'<div class="abs panel" style="left:{x}px;top:{y}px;width:{w}px;height:{110 if not compact else 96}px"></div>'
            f'<span class="abs" style="left:{x + 40}px;top:{y + 58}px;width:{w - 80}px;height:2px;background:rgba(184,192,240,.4)"></span>'
            f'<span class="abs" style="left:{x + 40}px;top:{y + 57}px;width:{(w - 80) * .47:.0f}px;height:4px;background:rgba({RGB["Jade"]},.55)"></span>')
    for k, p in enumerate(PLACES):
        base += (f'<span class="abs" style="left:{xs[k] - 30:.0f}px;top:{y + 44}px;width:60px;height:30px;border-radius:50%;'
                 f'box-shadow:inset 0 0 0 1px rgba(230,233,255,.45);background:rgba(230,233,255,.05)"></span>'
                 f'<span class="abs" style="left:{xs[k] - 60:.0f}px;top:{y + 80}px;width:120px;text-align:center;font-size:14px;color:{SOFT}">{p}</span>')
    for k in range(3):
        hx = xs[1] + (xs[2] - xs[1]) * (k + 1) / 4
        base += (f'<span class="abs" style="left:{hx - 3:.0f}px;top:{y + 50}px;width:6px;height:18px;border-radius:3px;'
                 f'box-shadow:inset 0 0 0 2px {LIME};{"background:" + LIME + ";" if k == 1 else ""}"></span>')
    for dom, share, hull, hold, you in arks:
        px = x + 40 + (w - 80) * share
        lift = {"Gold": -2, "Jade": 0, "Ruby": 2}[dom]
        base += (f'<div class="abs col" style="left:{px - 32:.0f}px;top:{y - 46 + lift * 4}px;width:64px;align-items:center;gap:2px">'
                 f'<span class="row" style="gap:4px;font-size:14px;color:{INK}">{i_gem(11, DOM[dom])}<span class="big">{hold}</span></span>'
                 f'{ring_gauge(dom, hull, 46 if you else 40, you)}</div>')
    base += (f'<span class="abs" style="left:{x + 18}px;top:{y + 10}px;font-size:14px;color:{INK}">2nd - Leg 2 of 3 - The thicket</span>'
             f'<span class="abs num" style="left:{x + w - 120}px;width:100px;text-align:right;top:{y + 10}px;font-size:14px;color:{SOFT}">1:12</span>')
    return base


def prompt_c(words, key="Y", top=820):
    return (f'<div class="abs row panel" style="left:560px;top:{top}px;width:520px;height:52px;padding:0 16px;box-sizing:border-box;gap:12px;'
            f'justify-content:center;box-shadow:inset 0 2px 0 {INK}">{kc(key)}<span style="font-size:18px">{words}</span>'
            f'<span style="font-size:14px;color:{SOFT};margin-left:10px">or sail through</span></div>')


def board_c():
    return (race_world(ruby=False) + chip() + ribbon_c()
            + edge_mark("left", 520, "Ruby", "Ruby Ark - 3rd", 71)
            + prompt_c("Hold to stop at Hookwater", "Y", 840) + VESSEL_HUD)


# ── Compare ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def frag(x, y, w, h, inner, bg=True):
    back = (f'<img src="{SEA["approach"]}" alt="" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.35">'
            if bg else "")
    return (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;overflow:hidden;background:#00010A;'
            f'box-shadow:inset 0 0 0 1px rgba(67,76,137,.6)">{back}{inner}</div>')


def board_compare():
    cols = [("A  Plates (recommended)", 410), ("B  Leaderboard", 1010), ("C  Ribbon", 1610)]
    rows = [("Rival Ark health", 112), ("The race", 352), ("The map", 592), ("The controls", 832)]
    out = f'<span class="abs hd" style="left:40px;top:34px;font-size:20px;color:{SOFT}">Rev {REV} - the four pieces, three ways</span>'
    for name, cx in cols:
        out += f'<span class="abs hd" style="left:{cx - 290}px;top:76px;width:580px;font-size:15px">{name}</span>'
    for name, y in rows:
        out += f'<span class="abs lab" style="left:20px;top:{y + 12}px;width:90px;line-height:1.5;white-space:normal">{name}</span>'
    W_, H_ = 580, 226
    x0 = [cx - 290 for _, cx in cols]
    # Rival Ark health
    out += frag(x0[0], 112, W_, H_, ark_side(280, 110, 220, "Gold") + stem(390, 92, 112, "Gold") + ark_plate(390, 10, "Gold", 92, 11, "Leg 2 - Predator badlands")
                + ark_side(-20, 120, 220, "Ruby", flip=True) + stem(90, 102, 122, "Ruby") + ark_plate(110, 20, "Ruby", 31, 9, "Leg 2 - Kaiju water", w=200))
    out += frag(x0[1], 112, W_, H_, standings_b(20, 30, w=520))
    out += frag(x0[2], 112, W_, H_, edge_mark("left", 40, "Ruby", "Ruby Ark - 3rd", 31).replace("left:18px", "left:20px")
                + f'<div class="abs row" style="left:300px;top:60px;gap:16px">' + ring_gauge("Gold", 92, 56) + ring_gauge("Ruby", 31, 56) + '</div>'
                + f'<span class="abs" style="left:300px;top:130px;width:260px;font-size:14px;color:{SOFT}">A ring of hull round each Ark on the ribbon; an arrow at the edge when she is off screen</span>')
    # The race
    out += frag(x0[0], 352, W_, H_, course_line(40, 130, 500, RACE, "Leg 2 of 3 - The thicket - hoop 2 of 3", "1:12", head_y=40), bg=False)
    out += frag(x0[1], 352, W_, H_, f'<div class="abs col" style="left:20px;top:24px;gap:10px"><span class="big" style="font-size:44px">2nd</span>'
                f'<span style="font-size:15px;color:{SOFT}">of 3 - +0:04 behind Gold</span><span style="font-size:15px">Leg 2 of 3 - The thicket - hoop 2 of 3</span></div>', bg=False)
    out += frag(x0[2], 352, W_, H_, ribbon_c(-10, 80, 600, compact=True), bg=False)
    # The map
    out += frag(x0[0], 592, W_, H_, f'<span class="abs" style="left:20px;top:20px;width:540px;font-size:15px;color:{SOFT};line-height:1.5">'
                f'The strip on top is the live map. Press Menu for the full race map: every lane, every hoop, every Ark '
                f'(the Pause board).</span>' + course_line(40, 170, 500, RACE, cells=False), bg=False)
    out += frag(x0[1], 592, W_, H_, minimap_b(150, 6, 200, title=False), bg=False)
    out += frag(x0[2], 592, W_, H_, f'<span class="abs" style="left:20px;top:20px;width:540px;font-size:15px;color:{SOFT};line-height:1.5">'
                f'The ribbon is the map: the cells, your hoops, the Arks. Menu opens the full race map.</span>'
                + ribbon_c(-10, 124, 600, compact=True), bg=False)
    # The controls
    out += frag(x0[0], 832, W_, H_, orders(ORDERS_RACE, x=20, bottom=20, w=330)
                + f'<span class="abs" style="left:370px;top:40px;width:190px;font-size:14px;color:{SOFT};line-height:1.5">Always on screen, bottom left. An order lights when it can be given.</span>', bg=False)
    out += frag(x0[1], 832, W_, H_, orders(ORDERS_RACE, x=20, bottom=20, w=300)
                + f'<span class="abs" style="left:340px;top:40px;width:220px;font-size:14px;color:{SOFT};line-height:1.5">Beside the minimap, always on screen.</span>', bg=False)
    out += frag(x0[2], 832, W_, H_, prompt_c("Hold to stop at Hookwater", "Y", 40).replace("left:560px", "left:30px")
                + f'<span class="abs" style="left:30px;top:120px;width:520px;font-size:14px;color:{SOFT};line-height:1.5">Nothing on screen until an order can be given; '
                f'then one prompt over the ribbon.</span>', bg=False)
    return out


# ── A on every moment ───────────────────────────────────────────────────────────────────────────────────────────────
def ready_button():
    """The Ready as built (VoyageArkRaceGun): a Ruby Commit button with the A keycap, the line under it."""
    return (f'<button class="btn commit sl" type="button" style="position:absolute;left:810px;top:622px;width:300px;height:76px;font-size:22px">'
            f'{kc("A")}Ready</button>'
            f'<span class="abs" style="left:560px;top:712px;width:800px;text-align:center;font-size:15px;color:{SOFT}">'
            f'The race starts when every pilot is ready.</span>')


def start_world():
    """Tollmoor: three Arks on the line, far apart, each facing down its own lane; the squad held beside yours."""
    return (ground("cell", .18)
            + ark_side(60, 380, 340, "Ruby", flip=True) + ark_stern(820, 330, 280, "Jade") + ark_side(1500, 380, 340, "Gold")
            + vessel("Sparrow", 700, 640, 140) + vessel("Squirrel", 1080, 650, 140) + vessel("Dolphin", 880, 700, 130)
            + hoop(960, 230, 70, 90, "ahead") + hoop(240, 300, 44, 58, "rival", "Ruby") + hoop(1680, 300, 44, 58, "rival", "Gold"))


def board_start():
    plates = (ark_plate(960, 270, "Jade", 100, 0, "At the line", you=True)
              + ark_plate(230, 310, "Ruby", 100, 0, "At the line") + ark_plate(1670, 310, "Gold", 100, 0, "At the line"))
    arks = [("Ruby", 0, "", False), ("Jade", 0, "", True), ("Gold", 0, "", False)]
    held = (f'<span class="abs" style="left:700px;top:740px;width:520px;text-align:center;font-size:14px;color:{SOFT}">'
            f'Every vessel is held at the line until GO</span>')
    return (start_world() + plates + chip("Press Ready to start", "Bank the most crystals at Gullbone")
            + strip_a([("Jade", 0, "", True)], "Leg 1 - The thicket for you, kaiju water and badlands for them", "")
            + ready_button() + held + orders([("A", "Ready", True), ("Menu", "Race map and orders", True)]) + VESSEL_HUD)


def countdown(fig="GO", go=True):
    col = LIME if go else INK
    hexp = "960,330 1110,417 1110,591 960,678 810,591 810,417"
    return (f'<svg class="abs" style="left:0;top:0" width="1920" height="1080" aria-hidden="true">'
            f'<polygon points="{hexp}" fill="rgba(230,233,255,{0 if go else .1})" stroke="{LIME if go else INK}" stroke-opacity="{.5 if go else .8}" '
            f'stroke-width="3" transform="{"translate(960 504) scale(1.45) translate(-960 -504)" if go else ""}"></polygon>'
            + (f'<polygon points="{hexp}" fill="none" stroke="{LIME}" stroke-opacity=".35" stroke-width="2" transform="translate(960 504) scale(2.6) translate(-960 -504)"></polygon>' if go else "")
            + f'</svg><span class="abs big" style="left:560px;top:420px;width:800px;text-align:center;font-family:Aldrich,sans-serif;font-size:{132 if go else 168}px;'
            f'line-height:1;color:{col}">{fig}</span>')


def board_go():
    world = start_world() + hoop(960, 230, 70, 90, "next")
    streaks = "".join(f'<span class="abs" style="left:{x}px;top:{y}px;width:{l}px;height:2px;background:linear-gradient(90deg,rgba(230,233,255,0),rgba(230,233,255,.5))"></span>'
                      for x, y, l in ((120, 520, 260), (1560, 540, 240), (700, 780, 200), (1100, 800, 220), (860, 300, 160)))
    plates = (ark_plate(960, 250, "Jade", 100, 0, "Leg 1 - The thicket", you=True)
              + ark_plate(230, 300, "Ruby", 100, 0, "Leg 1 - Kaiju water") + ark_plate(1670, 300, "Gold", 100, 0, "Leg 1 - Predator badlands"))
    return (world + streaks + plates + chip("1st of 3") + strip_a([("Ruby", .01, "", False), ("Jade", .01, "", True), ("Gold", .01, "", False)],
                                                                  "Leg 1 of 3 - The thicket - hoop 1 of 3", "0:00")
            + countdown("GO") + orders(ORDERS_RACE) + VESSEL_HUD)


def nucleus_world():
    return (ground("heart", .2)
            + '<div class="abs" style="left:560px;top:250px;width:800px;height:560px;border-radius:50%;box-shadow:inset 0 0 0 2px rgba(153,255,128,.35),inset 0 0 90px rgba(153,255,128,.12)"></div>'
            + ark_side(300, 420, 330, "Ruby", flip=True) + ark_stern(820, 380, 280, "Jade") + ark_side(1300, 440, 320, "Gold")
            + vessel("Sparrow", 640, 720, 140) + vessel("Squirrel", 1120, 700, 140))


def board_gullfold():
    plates = (ark_plate(960, 320, "Jade", 66, 14, "Safe at Gullfold - 0:42", you=True)
              + ark_plate(465, 360, "Ruby", 58, 9, "Safe at Gullfold - 0:48") + ark_plate(1460, 380, "Gold", 80, 11, "Safe at Gullfold - 0:37"))
    return (nucleus_world() + plates + chip("2nd of 3", "Safe at Gullfold - sails in 0:42")
            + strip_a([("Gold", .335, "1", False), ("Jade", .333, "2", True), ("Ruby", .331, "3", False)], "Gullfold - every Ark stops one minute", "0:42")
            + toast("Gullfold: one minute", "Every Ark stops over the nucleus and nobody can touch her. Hold the nucleus and she heals.")
            + orders([("Y", "Stop at Hookwater", False), ("Menu", "Race map and orders", True)]) + VESSEL_HUD)


def hold_prompt(x=640, y=830, w=640):
    """The order as you meet it: hold Y to stop at Hookwater, the ring fills while held; let go and you sail through."""
    ring = (f'<svg width="34" height="34" viewBox="0 0 34 34" aria-hidden="true"><circle cx="17" cy="17" r="14" fill="none" stroke="rgba(67,76,137,.7)" stroke-width="3"></circle>'
            f'<circle cx="17" cy="17" r="14" fill="none" stroke="{INK}" stroke-width="3" stroke-dasharray="52 88" transform="rotate(-90 17 17)"></circle></svg>')
    return (f'<div class="abs row panel" style="left:{x}px;top:{y}px;width:{w}px;height:64px;padding:0 18px;box-sizing:border-box;gap:14px;'
            f'box-shadow:inset 0 2px 0 {INK}">{ring}{kc("Y")}<span class="col" style="gap:3px"><span style="font-size:18px">Hold to stop at Hookwater</span>'
            f'<span style="font-size:14px;color:{SOFT}">Do nothing and she sails straight through - 0:08</span></span></div>')


def board_hookwater():
    world = ground("through", .2) + ark_stern(790, 430, 270, "Jade") + ark_side(1360, 250, 300, "Gold") + ark_side(140, 470, 330, "Ruby", flip=True) \
        + '<div class="abs" style="left:420px;top:60px;width:1100px;height:520px;border-radius:50%;box-shadow:inset 0 0 0 2px rgba(230,233,255,.3),inset 0 0 70px rgba(230,233,255,.1)"></div>' \
        + vessel("Squirrel", 640, 720, 150) + vessel("Dolphin", 1150, 760, 140)
    return (world + hud_a(hull=(52, 44, 71), hold=(21, 15, 24), lines=("", "Leg 3 - The thicket", "Stopped at Hookwater"))
            + chip("2nd of 3") + strip_a([("Gold", .67, "1", False), ("Jade", .64, "2", True), ("Ruby", .58, "3", False)],
                                         "Hookwater ahead - stop or sail through", "2:51")
            + toast("Hookwater", "Stop here and she heals while you hold the nucleus. Gold has stopped.")
            + hold_prompt() + orders([("Y", "Stop at Hookwater", True), ("Menu", "Race map and orders", True)]) + VESSEL_HUD)


def board_hit():
    return (race_world(hit=True, rival_out=True) + hud_a(hull=(28, 0, 77), hold=(17, 9, 19), lines=("", "", "Leg 3 - Kaiju water"), out=(False, True, False))
            + chip("2nd of 2", "Hull 28% - out below 25%")
            + strip_a([("Gold", .80, "1", False), ("Jade", .74, "2", True), ("Ruby", .69, "", False)], "Leg 3 of 3 - Predator badlands - hoop 2 of 3", "3:40")
            + toast("Hull at 28%", "Below 25% you are out. Tiger Moth dust grows her plates back.", "threat")
            + f'<div class="abs panel" style="left:560px;top:250px;width:800px;padding:10px 0;text-align:center;font-size:15px;color:{SOFT}">'
              f'<span style="color:{INK}">Ruby Ark is out</span> - her hull fell below 25%. Her squad scores nothing.</div>'
            + orders(ORDERS_RACE) + VESSEL_HUD)


def board_bank():
    world = (ground("heart", .22) + ark_side(1220, 360, 360, "Gold") + ark_stern(560, 470, 230, "Jade")
             + vessel("Sparrow", 760, 700, 140) + vessel("Squirrel", 420, 720, 130)
             + "".join(gem_dot(1200 + (k * 47) % 260, 560 + (k * 31) % 160, .8) for k in range(8)))
    plates = (ark_plate(1400, 280, "Gold", 74, 31, "In Gullbone - banking") + ark_plate(675, 400, "Jade", 41, 26, "To Gullbone - 0:06", you=True))
    timer = (f'<div class="abs col" style="left:860px;top:150px;width:200px;align-items:center;gap:2px">'
             f'<span class="lab">Window shuts in</span><span class="big" style="font-size:44px">0:48</span></div>')
    return (world + plates + timer + chip("2nd of 2", "Get to Gullbone - 0:48 left to bank")
            + strip_a([("Gold", 1.0, "1", False), ("Jade", .93, "2", True)], "Gullbone - one minute to bank", "0:48")
            + toast("Gullbone: one minute to bank", "Gold Ark is in first. Bank every crystal you carry before the window shuts.", "event", 230)
            + orders([("Menu", "Race map and orders", True)]) + VESSEL_HUD)


def pause_map():
    """The race map behind the pause window: three lanes, the four places, every hoop, every Ark with its plate."""
    x0, x1, y0 = 640, 1840, 560
    cx = [x0 + (x1 - x0) * k / 3 for k in range(4)]
    lanes = {"Gold": -150, "Jade": 0, "Ruby": 150}
    routes = {"Gold": ["Badlands", "Kaiju", "Thicket"], "Jade": ["Thicket", "Badlands", "Kaiju"], "Ruby": ["Kaiju", "Thicket", "Badlands"]}
    out = ('<svg class="abs" style="left:0;top:0" width="1920" height="1080" aria-hidden="true">')
    for dom, off in lanes.items():
        pts = []
        for k in range(3):
            for t in (0, .25, .5, .75):
                xx = cx[k] + (cx[k + 1] - cx[k]) * t
                bend = 0
                r = routes[dom][k]
                if r == "Thicket" and t:
                    bend = 34 if int(t * 4) % 2 else -34
                elif r == "Badlands" and t:
                    bend = 26
                pts.append((xx, y0 + off + bend))
        pts.append((cx[3], y0 + off))
        d = "M" + " L".join(f"{a:.0f},{b:.0f}" for a, b in pts)
        out += f'<path d="{d}" fill="none" stroke="{DOM[dom]}" stroke-opacity=".75" stroke-width="3"></path>'
        for k in range(3):
            for t in (.25, .5, .75):
                xx = cx[k] + (cx[k + 1] - cx[k]) * t
                r = routes[dom][k]
                bend = (34 if int(t * 4) % 2 else -34) if r == "Thicket" else (26 if r == "Badlands" else 0)
                done = dom == "Jade" and (k == 0 or (k == 1 and t < .5))
                out += (f'<circle cx="{xx:.0f}" cy="{y0 + off + bend}" r="7" fill="{"none" if not (dom == "Jade" and k == 1 and t == .5) else LIME}" '
                        f'stroke="{LIME if dom == "Jade" else DOM[dom]}" stroke-opacity="{.25 if done else .9}" stroke-width="2"></circle>')
    for k in range(4):
        out += (f'<ellipse cx="{cx[k]:.0f}" cy="{y0}" rx="80" ry="230" fill="rgba(230,233,255,.04)" stroke="rgba(230,233,255,.35)" stroke-width="1.5"></ellipse>')
    out += '</svg>'
    for k, p in enumerate(PLACES):
        sub = ["the start", "stop - one minute", "stop or sail through", "bank - one minute"][k]
        out += (f'<span class="abs col" style="left:{cx[k] - 90:.0f}px;top:{y0 - 290}px;width:180px;align-items:center;gap:3px">'
                f'<span style="font-size:15px">{p}</span><span style="font-size:14px;color:{SOFT}">{sub}</span></span>')
    for k in range(3):
        mx = (cx[k] + cx[k + 1]) / 2
        out += f'<span class="abs lab" style="left:{mx - 60:.0f}px;top:{y0 + 300}px;width:120px;text-align:center">Leg {k + 1}</span>'
    for dom, share, place, you in RACE:
        px = x0 + (x1 - x0) * share
        py = y0 + lanes[dom]
        out += (f'<span class="abs" style="left:{px - 17:.0f}px;top:{py - 17}px;width:34px;height:34px;border-radius:50%;background:rgba(0,4,31,.95);'
                f'box-shadow:inset 0 0 0 2px {DOM[dom]};display:flex;align-items:center;justify-content:center">'
                f'<span style="transform:rotate(90deg);display:inline-flex">{i_chev(16, DOM[dom])}</span></span>')
    return out


def board_pause():
    back = (f'<img src="{SEA["approach"]}" alt="" style="position:absolute;inset:-30px;width:1980px;height:1140px;object-fit:cover;filter:blur(14px)">'
            f'<div class="abs" style="inset:0;background:rgba(0,1,10,.72)"></div>')
    win = (f'<div class="abs panel col" style="left:40px;top:40px;width:540px;bottom:40px;padding:28px;box-sizing:border-box;gap:18px;'
           f'box-shadow:inset 2px 0 0 {INK}">'
           f'<span class="lab">Paused - The Gullbone Cup</span>'
           f'<span class="hd" style="font-size:22px">2nd of 3</span>'
           + standings_b(0, 0, w=484).replace('class="abs col" style="left:0px;top:0px;', 'class="col" style="')
           + f'<span class="lab" style="margin-top:8px">Race orders</span>'
             f'<button class="btn def" type="button" style="justify-content:flex-start;width:100%">{kc("Y")}Stop at Hookwater</button>'
             f'<span style="font-size:14px;color:{SOFT};margin-top:-8px">She stops in Hookwater and heals while your squad holds the nucleus.</span>'
             f'<div class="col" style="gap:12px;margin-top:auto">'
             f'<button class="btn def" type="button" style="justify-content:flex-start;width:100%">{kc("B")}Resume</button>'
             f'<button class="btn def" type="button" style="justify-content:flex-start;width:100%">Settings</button>'
             f'<button class="btn def" type="button" style="justify-content:flex-start;width:100%;color:{SOFT}">Leave voyage</button></div></div>')
    plates = (ark_plate(640 + 1200 * .55, 560 - 150 - 96, "Gold", 92, 11, "Leg 2 - Predator badlands")
              + ark_plate(640 + 1200 * .47, 560 + 26, "Jade", 84, 14, "Leg 2 - The thicket", you=True)
              + ark_plate(640 + 1200 * .40, 560 + 150 + 26, "Ruby", 71, 9, "Leg 2 - Kaiju water"))
    key = (f'<div class="abs row" style="left:640px;top:980px;gap:26px;font-size:14px;color:{SOFT}">'
           f'<span class="row" style="gap:8px"><span style="width:12px;height:12px;border-radius:50%;box-shadow:inset 0 0 0 2px {LIME}"></span>Your hoops</span>'
           f'<span class="row" style="gap:8px"><span style="width:12px;height:12px;border-radius:50%;background:{LIME}"></span>Your next hoop</span>'
           f'<span>The routes swap every leg: no two Arks on one route at once</span></div>')
    return back + pause_map() + plates + win + key


# ── World ───────────────────────────────────────────────────────────────────────────────────────────────────────────
def topdown(x, y, w, h, spread, bends, title, sub, closest):
    """Leg 1 from above, to scale: Tollmoor and Gullfold (3000 membranes, 6500 apart), each lane with its three hoops."""
    k_ = .065
    c0, c1 = 60 + 3000 * k_, 60 + 3000 * k_ + 6500 * k_
    mid = 120 + (h - 160) / 2
    lanes = {"Ruby": -spread, "Jade": 0, "Gold": spread}
    out = (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;overflow:hidden;background:rgba(0,4,31,.6);'
           f'box-shadow:inset 0 0 0 1px rgba(67,76,137,.6)">'
           f'<svg class="abs" style="left:0;top:0" width="{w}" height="{h}" aria-hidden="true">')
    for c in (c0, c1):
        out += f'<circle cx="{c:.0f}" cy="{mid:.0f}" r="{3000 * k_:.0f}" fill="rgba(230,233,255,.04)" stroke="rgba(230,233,255,.3)"></circle>'
    for dom, off in lanes.items():
        b = bends[dom]
        pts = [(c0, mid + off * k_)]
        for j in range(3):
            pts.append((c0 + (c1 - c0) * (j + 1) / 4, mid + (off + b[j]) * k_))
        pts.append((c1, mid + off * k_))
        d = "M" + " L".join(f"{a:.0f},{bb:.0f}" for a, bb in pts)
        out += f'<path d="{d}" fill="none" stroke="{DOM[dom]}" stroke-width="3"></path>'
        out += "".join(f'<circle cx="{a:.0f}" cy="{bb:.0f}" r="6" fill="#00041F" stroke="{DOM[dom]}" stroke-width="2"></circle>' for a, bb in pts[1:4])
        out += f'<rect x="{c0 - 16:.0f}" y="{mid + off * k_ - 9:.0f}" width="32" height="18" fill="#00041F" stroke="{DOM[dom]}" stroke-width="2"></rect>'
    out += '</svg>'
    out += (f'<span class="abs" style="left:0;top:0;width:{w}px;height:110px;background:linear-gradient(rgba(0,4,31,.95),rgba(0,4,31,.6))"></span>'
            f'<span class="abs hd" style="left:20px;top:16px;font-size:15px">{title}</span>'
            f'<span class="abs" style="left:20px;top:44px;width:{w - 40}px;font-size:14px;color:{SOFT};line-height:1.45">{sub}</span>'
            f'<span class="abs" style="left:{c0 - 60:.0f}px;width:120px;text-align:center;top:{mid + 3000 * k_ + 6:.0f}px;font-size:14px;color:{SOFT}">Tollmoor</span>'
            f'<span class="abs" style="left:{c1 - 60:.0f}px;width:120px;text-align:center;top:{mid + 3000 * k_ + 6:.0f}px;font-size:14px;color:{SOFT}">Gullfold</span>'
            f'<span class="abs" style="left:{w - 300}px;top:{h - 34}px;width:280px;text-align:right;font-size:15px;color:{INK}">{closest}</span></div>')
    return out


def board_world_start():
    today = {"Ruby": [144, 240, 144], "Jade": [-360, 360, -360], "Gold": [0, 0, 0]}
    fixed = {"Ruby": [-144, -240, -144], "Jade": [300, -300, 300], "Gold": [0, 0, 0]}
    return (f'<span class="abs hd" style="left:40px;top:34px;font-size:20px;color:{SOFT}">The start: each Ark on its own lane, far apart</span>'
            f'<span class="abs" style="left:40px;top:72px;width:1840px;font-size:18px;color:{SOFT}">Leg 1 from above, to scale (cells 3000 across '
            f'the membrane, 6500 apart). Here Ruby sails the badlands, you the thicket, Gold the kaiju water; the dots are each Ark\'s three hoops.</span>'
            + topdown(40, 130, 900, 640, 1500, today, "Today", "Lanes 1500 apart. The badlands and the thicket bend their hoops toward the "
                      "next lane, so a rival's hoops can sit right beside yours.", "Closest two Arks come: 900")
            + topdown(980, 130, 900, 640, 2600, fixed, "Proposed", "Lanes 2600 apart, still inside both cells. Bends swing AWAY from the "
                      "other lanes, so no rival's hoop is ever in your way.", "Closest two Arks come: 2300")
            + f'<div class="abs col" style="left:40px;top:800px;width:1840px;gap:12px;font-size:18px;color:{SOFT};line-height:1.5">'
              f'<span><span style="color:{INK}">At the line</span> the three Arks stand side by side across Tollmoor, all three in view, '
              f'each facing down its own lane (the Start board).</span>'
              f'<span><span style="color:{INK}">Lanes are kept</span> for the whole race: the routes swap every leg, the lanes never do, so '
              f'the Arks only come together in Gullfold and Gullbone.</span>'
              f'<span><span style="color:{INK}">Tuning:</span> VoyageToyDefinitionSO raceLaneSpread 1500 to 2600; each bend turned to the outside of its lane.</span></div>')


def ring_demo(cx, cy, title, sub, states):
    out = (f'<div class="abs" style="left:{cx - 290}px;top:{cy - 300}px;width:580px;height:620px;background:rgba(0,4,31,.6);'
           f'box-shadow:inset 0 0 0 1px rgba(67,76,137,.6)"><span class="abs hd" style="left:20px;top:16px;font-size:15px">{title}</span>'
           f'<span class="abs" style="left:20px;top:46px;width:540px;font-size:14px;color:{SOFT};line-height:1.45">{sub}</span></div>')
    for (dx, dy, rx, ry, st, dom, lab) in states:
        out += hoop(cx + dx, cy + dy, rx, ry, st, dom)
        if lab:
            out += f'<span class="abs" style="left:{cx + dx - 100}px;top:{cy + dy + ry + 10}px;width:200px;text-align:center;font-size:14px;color:{SOFT}">{lab}</span>'
    return out


def board_world_hoops():
    return (ground("approach", .55)
            + f'<span class="abs hd" style="left:40px;top:34px;font-size:20px;color:{SOFT}">The hoops: like Regatta, the next one lit and turning, a passed one gone</span>'
            + ring_demo(340, 520, "Today", "All three hoops stand in the Ark's colour until she reaches the cell; none says which is next, none goes when passed.",
                        [(-150, 40, 60, 80, "today", "Jade", "passed"), (0, 0, 60, 80, "today", "Jade", "next"), (150, -40, 60, 80, "today", "Jade", "after")])
            + ring_demo(960, 520, "Regatta and the arcade Time games", "Your next gate is lit lime (RaceGateRing.SetIsNextForLocalPilot); the rest wait unlit.",
                        [(-150, 40, 60, 80, "passed", "Jade", ""), (0, 0, 60, 80, "next", "Jade", "next, lime"), (150, -40, 60, 80, "ahead", "Jade", "after, unlit")])
            + ring_demo(1580, 520, "Proposed for the race",
                        "Next: lime, turning (its segments run round it). After: dim, the Ark's colour. Passed: flares and grows away in half a second. Rivals: theirs, faint, same rules.",
                        [(-150, 60, 60, 80, "passed", "Jade", "passed: gone"), (0, 20, 60, 80, "next", "Jade", "next: lime, turning"),
                         (150, -20, 60, 80, "ahead", "Jade", "after"), (220, 200, 30, 40, "rival", "Gold", "Gold's, faint")])
            + f'<div class="abs col" style="left:40px;top:880px;width:1840px;gap:10px;font-size:18px;color:{SOFT};line-height:1.5">'
              f'<span><span style="color:{INK}">Built from what Regatta has:</span> RaceGateRing.SetIsNextForLocalPilot for the lime, Retire(0.5) per hoop as '
              f'her Ark passes it (today it waits for the cell), and a slow turn of the ring\'s segments, 40 degrees a second.</span>'
              f'<span><span style="color:{INK}">Still three hoops a leg</span>, the same count for every Ark and every domain.</span></div>')


def speed_chart(x, y, w, h):
    """Speed over one leg, today and proposed: GO at 0 s, three hoops, the cell at the end."""
    T = 45.0
    def px(t):
        return x + 60 + (w - 80) * t / T
    def py(v):
        return y + h - 40 - (h - 80) * v / 260
    today = [(t, min(108, 5 * t if t < 21.6 else 108)) for t in [i * .5 for i in range(int(T * 2) + 1)]]
    prop = []
    for i in range(int(T * 4) + 1):
        t = i * .25
        v = min(180, 30 * t)
        for h_ in (12, 22, 32):
            if h_ <= t < h_ + 2:
                v = 240
            elif h_ + 2 <= t < h_ + 3:
                v = 240 - 60 * (t - h_ - 2)
        if t > 38:
            v = max(60, 180 - 20 * (t - 38))
        prop.append((t, v))
    d1 = "M" + " L".join(f"{px(t):.0f},{py(v):.0f}" for t, v in today)
    d2 = "M" + " L".join(f"{px(t):.0f},{py(v):.0f}" for t, v in prop)
    grid = "".join(f'<line x1="{x + 60}" x2="{x + w - 20}" y1="{py(v):.0f}" y2="{py(v):.0f}" stroke="rgba(67,76,137,.5)"></line>'
                   f'<text x="{x + 50}" y="{py(v) + 5:.0f}" text-anchor="end" font-size="14" fill="{SOFT}">{v}</text>' for v in (0, 60, 120, 180, 240))
    hoops = "".join(f'<line x1="{px(t):.0f}" x2="{px(t):.0f}" y1="{y + 30}" y2="{y + h - 40}" stroke="{LIME}" stroke-opacity=".4" stroke-dasharray="4 6"></line>'
                    f'<text x="{px(t):.0f}" y="{y + 24}" text-anchor="middle" font-size="14" fill="{LIME}">hoop</text>' for t in (12, 22, 32))
    return (f'<svg class="abs" style="left:0;top:0" width="1920" height="1080" aria-hidden="true">{grid}{hoops}'
            f'<line x1="{x + 60}" x2="{x + 60}" y1="{y + 30}" y2="{y + h - 40}" stroke="{SOFT}"></line>'
            f'<path d="{d1}" fill="none" stroke="{MUTE}" stroke-width="3" stroke-dasharray="8 6"></path>'
            f'<path d="{d2}" fill="none" stroke="{DOM["Jade"]}" stroke-width="3"></path>'
            f'<text x="{px(0):.0f}" y="{y + h - 14}" font-size="14" fill="{SOFT}">GO</text>'
            f'<text x="{px(42):.0f}" y="{y + h - 14}" text-anchor="middle" font-size="14" fill="{SOFT}">the cell</text>'
            f'<text x="{x + 20}" y="{y + 20}" font-size="14" fill="{SOFT}">u/s</text></svg>'
            f'<div class="abs row" style="left:{x + 70}px;top:{y + h + 6}px;gap:30px;font-size:14px;color:{SOFT}">'
            f'<span class="row" style="gap:8px"><span style="width:26px;border-top:3px dashed {MUTE}"></span>Today: the helm\'s 5 u/s per second takes 20 s to reach 108</span>'
            f'<span class="row" style="gap:8px"><span style="width:26px;border-top:3px solid {DOM["Jade"]}"></span>Proposed: 180 in 6 s, 240 through each hoop</span></div>')


def board_world_speed():
    rows = [("Faster", "The race speed goes from 108 to 180 u/s, with a launch at GO (30 u/s per second: full speed in 6 s, not 20). "
                       "A Sparrow cruises at about 60 and boosts to 300, so the squad boosts to keep up: that is the race."),
            ("A surge through every hoop", "Through a hoop she jumps to 240 for 2 s and eases back over 1 s. Threading the hoops is what makes "
                                         "her fast, so a leg reads as a rhythm of three bursts."),
            ("She leans and swings", "The thicket's bends are sailed with a real bank (up to 25 degrees, from 18) and a quicker helm "
                                     "(turn 40 degrees a second, from 22). Her wake stretches at speed."),
            ("Rivals are seen racing", "Rival Arks have the same launch, surges and lean, so you watch them dart through their hoops on "
                                       "their own lanes."),
            ("Tuning", "One race helm on VoyageToyDefinitionSO (race speed, launch, surge, bank, turn); the escort voyages keep "
                       "their calm helm.")]
    text = "".join(f'<div class="col" style="gap:6px"><span style="font-size:18px;color:{INK}">{a}</span>'
                   f'<span style="font-size:15px;color:{SOFT};line-height:1.5">{b}</span></div>' for a, b in rows)
    return (f'<span class="abs hd" style="left:40px;top:34px;font-size:20px;color:{SOFT}">The Ark: faster, a launch at GO, a surge through every hoop</span>'
            + speed_chart(40, 100, 1180, 640)
            + f'<div class="abs col" style="left:1280px;top:110px;width:600px;gap:22px">{text}</div>'
            + ark_side(160, 790, 360, "Jade") + ark_side(560, 760, 360, "Jade").replace("opacity:1;", "opacity:1;transform:rotate(-14deg);")
            + f'<span class="abs" style="left:170px;top:1000px;width:760px;font-size:14px;color:{SOFT}">Level, then banked into a thicket bend '
              f'(the lean is the helm\'s, drawn here at 14 degrees)</span>')


def notes():
    rows = [
        ("Asked", "Shombith, 1 Dec, after play-testing #2484: \"The voyages start so close to each other and the hoops do not dissappear like "
                  "see regetta or arcade time games the green loop we can make them rotating or something but the ark is still too slow and their "
                  "movement is not at all interesting to see. For the in game UI I need mockups for everything: The opponent ark health, the race, "
                  "the map, the controls. Show me everything and then we implement\"."),
        ("A Plates (recommended)", "A hull plate over every Ark in the world: name, hull bar with the out line at 25%, crystals, where she is. "
                                   "Yours is the plate every voyage already has (Rev 120 B). One strip on top is the race: the four places and every "
                                   "Ark at its place, numbered. The orders sit bottom left. Why: health is read where the Ark is, which is where you "
                                   "are looking, and it is the voyage HUD players already know."),
        ("B Leaderboard", "A racing game's standings down the left (place, hull, crystals, the gap), a minimap of the three lanes bottom left, "
                          "the orders beside it. The rival Arks carry only a small mark in the world."),
        ("C Ribbon", "Nothing over the Arks: one ribbon along the bottom is the course, every Ark on it in a ring of her hull. Rivals off "
                     "screen get an arrow at the edge. An order shows only when it can be given."),
        ("Every moment (in A)", "Start (held at the line, Ready as built), GO, Gullfold (one-minute stop), Hookwater (hold Y to stop, or do "
                                "nothing and sail through; the same order is in the pause menu), Hit (your hull low, a rival out), Bank (Gullbone's "
                                "window), Pause (the race map, the standings, the order)."),
        ("Fixed in the world", "The start: lanes 1500 to 2600 apart, bends swing away from the others. The hoops: next lime and turning, "
                               "passed ones go at once (Regatta's ring states). The Ark: 180 u/s with a launch at GO and a surge through each hoop, "
                               "a bigger bank and a quicker helm."),
        ("New words", "Orders, Hold to stop at Hookwater, Do nothing and she sails straight through, Window shuts in, Race map and orders: "
                      "each becomes a VoyageLines field when built."),
        ("Build waits on", "Your pick of A, B or C, and a yes or a change to the three world fixes."),
    ]
    body = (f'<span class="abs hd" style="left:60px;top:44px;font-size:28px">notes: the race HUD three ways, and the world fixes</span>'
            f'<div class="abs col" style="left:60px;top:110px;width:1800px;gap:18px">'
            + "".join(f'<div style="display:flex;gap:30px"><span class="hd" style="font-size:18px;width:300px;flex:none">{a}</span>'
                      f'<span style="font-size:18px;color:{SOFT};line-height:1.45">{b}</span></div>' for a, b in rows) + '</div>')
    return page(f"Rev {REV} - notes: what each option changes and what is fixed in the world", body, 900)


TITLES = {
    "Compare": "rival Ark health, the standings, the map and the controls, for A, B and C",
    "A": "Plates: a hull plate over every Ark in the world, one race strip on top, the orders bottom left (recommended)",
    "B": "Leaderboard: the standings down the left, a minimap of the three lanes, the orders under it",
    "C": "Ribbon: the course as a ribbon along the bottom with every Ark on it, rivals marked at the screen edge",
    "AStart": "A at the start: three Arks on the line, held, Ready",
    "AGo": "A at GO: the Arks launch, the first hoop lit",
    "AGullfold": "A at Gullfold: the one-minute stop, nobody can touch her",
    "AHookwater": "A at Hookwater: stop or sail through, the order on screen",
    "AHit": "A under attack: your hull low, a rival out",
    "ABank": "A at Gullbone: the bank window",
    "APause": "A paused: the race map with every Ark",
    "WorldStart": "The start: the Arks spread wide, each lane its own",
    "WorldHoops": "The hoops: the next one lit and turning, a passed one gone",
    "WorldSpeed": "The Ark: faster, a launch at GO, a surge through every hoop",
}
BOARDS = {"Compare": board_compare, "A": board_a, "B": board_b, "C": board_c, "AStart": board_start, "AGo": board_go,
          "AGullfold": board_gullfold, "AHookwater": board_hookwater, "AHit": board_hit, "ABank": board_bank, "APause": board_pause,
          "WorldStart": board_world_start, "WorldHoops": board_world_hoops, "WorldSpeed": board_world_speed}

if __name__ == "__main__":
    for key, fn in BOARDS.items():
        (ROOT / f"R{REV}{key}.dc.html").write_text(page(f"Rev {REV} {key} - {TITLES[key]}", fn()), encoding="utf-8")
    (ROOT / f"R{REV}Notes.dc.html").write_text(notes(), encoding="utf-8")
    print("wrote", len(BOARDS) + 1, "boards to", ROOT)
