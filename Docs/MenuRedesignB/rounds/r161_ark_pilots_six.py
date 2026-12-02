#!/usr/bin/env python3
"""Rev 161 boards (Frogma v2, tab "Ark Pilots"): the Ark's Pilots screen reworked, six ways.

Shombith, 2026-12-02: "I want to rework on the pilots screen UI inside the ark ... Seperate threads sepearete frogma
boards and show me like 6 variations of each."

The screen today is section 248's ArkCrewScreen: the picked pilot's callsign scene fills the screen, their facts on the
left (callsign, name, Heritage, Faction, Class, Sight, Squad, Morale with the Crew morale button), three actions (Read
lore, Give to a seat, Full profile) and the crew as cards along the foot, twelve a page. The Compare board draws it as
built; A-F are six answers to the same screen with the SAME content: eight pilots, TALON picked (restless, thinking of
leaving), two squads (First Light sails next, Strike Wing), two pilots on the bench.

    python3 Docs/MenuRedesignB/rounds/r161_ark_pilots_six.py <scratch root> [rev]
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_root, _rev = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "161"
_spec = importlib.util.spec_from_file_location("r154", HERE / "r154_ark_pilots_morale.py")
r = importlib.util.module_from_spec(_spec)
sys.argv = [sys.argv[0], _root, _rev]
_spec.loader.exec_module(r)
REV, ROOT = r.REV, r.ROOT
INK, SOFT, MUTE, SEL, LINE, PANEL, RED, RED2 = r.INK, r.SOFT, r.MUTE, r.SEL, r.LINE, r.PANEL, r.RED, r.RED2
kc, P, name, first, band, meter, img = r.kc, r.P, r.name, r.first, r.band, r.meter, r.img
r146 = r.r148.r146
pic = r146.pic

# ── the sample crew (the same eight as Rev 154/155) and what the Pilots screen says about each ─────────────────────
JOINED = ["WINGMAN", "HORNET", "VOLT", "CITADEL", "NEEDLE", "RAMPART", "TALON", "BANDIT"]
FOCUS = "TALON"
JADE, RUBY, GOLD = "#00D4FF", "#A600FF", "#FFAE00"
FACTION = {cs: r.CREW[cs][1] for cs in JOINED}
DOMAIN = {"TALON": JADE, "BANDIT": RUBY, "RAMPART": GOLD, "NEEDLE": JADE, "CITADEL": RUBY, "VOLT": GOLD,
          "HORNET": JADE, "WINGMAN": GOLD}
CLASS = {"TALON": "Hunter", "BANDIT": "Pirate", "RAMPART": "Contractor", "NEEDLE": "Diplomat", "CITADEL": "Aristocrat",
         "VOLT": "Merchant", "HORNET": "Bounty hunter", "WINGMAN": "Sport"}
HERITAGE = {"TALON": "Heron and lynx", "BANDIT": "Rat and gull", "RAMPART": "Tortoise and ox", "NEEDLE": "Egret and eel",
            "CITADEL": "Crab and owl", "VOLT": "Otter and firefly", "HORNET": "Mantis and wasp", "WINGMAN": "Puffin and gull"}
SIGHT = {"TALON": "every predator", "BANDIT": "every opposing vessel", "RAMPART": "every shielded prism",
         "NEEDLE": "every ring that activates something", "CITADEL": "every super-shielded prism", "VOLT": "every Charge crystal",
         "HORNET": "every danger prism", "WINGMAN": "every vessel on your side"}
SQUADS = [("First Light", "Sails next", [("Lead", "Sparrow", "HORNET"), ("Seat 2", "Squirrel", "TALON"), ("Seat 3", "Manta", "VOLT")]),
          ("Strike Wing", "", [("Lead", "Swordfish", "WINGMAN"), ("Seat 2", "Thresher", "CITADEL"), ("Seat 3", "Dolphin", "NEEDLE")])]
SEAT = {cs: (sq, seat, v) for sq, _, seats in SQUADS for seat, v, cs in seats}
BENCH = [cs for cs in JOINED if cs not in SEAT]
LORE = ("Waveline grew up reading mud at sunrise in the Hollowfen brickyards: what walked through, how heavy, how long ago. "
        "The Trackers sent them after the thing that took the eastern weirs, and they never came back for the reward.")
LEAVING, REQUESTS = 1, 2


def squad_line(cs):
    s = SEAT.get(cs)
    return f"{s[0]}  ·  {s[1]}  ·  {s[2]}" if s else "Not in a squad"


def dot(cs, s=10):
    return f'<span style="display:inline-block;width:{s}px;height:{s}px;border-radius:50%;background:{DOMAIN[cs]};flex:none"></span>'


def ticks(m, n=10, w=6, h=14, gap=3):
    """The small morale mark on a crew card: ten ticks in one strip, filled to the pilot's morale."""
    col = RED if m <= 3 else INK
    seg = lambda c: f"repeating-linear-gradient(90deg,{c} 0 {w}px,rgba(0,0,0,0) {w}px {w + gap}px)"
    full = n * (w + gap) - gap
    return (f'<span role="img" aria-label="Morale {m} of 10" style="display:inline-block;flex:none;width:{full}px;height:{h}px;'
            f'background:{seg(col)} 0 0/{max(0, m * (w + gap) - gap)}px 100% no-repeat,{seg("#434C89")}"></span>')


def fact(label, value, extra=""):
    return (f'<span style="display:flex;gap:18px;align-items:baseline"><span class="lab" style="width:120px;flex:none">{label}</span>'
            f'<span style="font-size:18px;color:{INK};display:flex;align-items:center;gap:10px">{extra}{value}</span></span>')


def facts(cs, rows=("Heritage", "Faction", "Class", "Sight", "Squad")):
    out = {"Heritage": fact("Heritage", HERITAGE[cs]), "Faction": fact("Faction", FACTION[cs], dot(cs)),
           "Class": fact("Class", CLASS[cs]), "Sight": fact("Sight", f"Sees {SIGHT[cs]}"),
           "Squad": fact("Squad", squad_line(cs))}
    return "".join(out[k] for k in rows)


def morale_row(cs, s=26, h=10, button=True):
    p = P[cs]
    btn = (f'<button class="btn sm soft" type="button" style="width:200px">{kc("Y")}Crew morale</button>' if button else "")
    return (f'<span style="display:flex;flex-direction:column;gap:10px"><span style="display:flex;gap:18px;align-items:center">'
            f'<span class="lab" style="width:120px;flex:none">Morale</span>{meter(p["m"], s, h)}'
            f'<span style="font-size:18px;color:{RED if p["m"] <= 3 else INK}">{band(p["m"])}</span></span>'
            f'<span style="display:flex;gap:18px;align-items:center"><span style="width:120px;flex:none"></span>'
            f'{r.tag(cs, 14)}<span style="margin-left:auto"></span>{btn}</span></span>')


def actions(gap=16, give_w=300):
    return (f'<span class="row" style="gap:{gap}px">'
            f'<button class="btn sm soft" type="button" style="width:190px">{kc("X")}Read lore</button>'
            f'<button class="btn soft-cta" type="button" style="width:{give_w}px">{kc("A")}Give to a seat</button>'
            f'<button class="btn sm soft" type="button" style="width:200px">{kc("RS")}Full profile</button></span>')


def counts(size=15):
    return (f'<span style="font-size:{size}px;color:{RED2}">{LEAVING} thinking of leaving</span>'
            f'<span style="font-size:{size}px;color:{SOFT}">{REQUESTS} asking for a bunk</span>')


def shade(side="left", stop=.92):
    if side == "left":
        g = f"linear-gradient(90deg,rgba(0,4,31,{stop}) 0,rgba(0,4,31,{stop * .85:.2f}) 30%,rgba(0,4,31,0) 62%)"
    else:
        g = f"linear-gradient(180deg,rgba(0,4,31,0) 55%,rgba(0,4,31,{stop}) 82%)"
    return f'<div class="abs" style="inset:0;background:{g};pointer-events:none"></div>'


def full_scene(cs, dim=0.0):
    """The pilot's scene behind the whole window, held on their face."""
    inner = img(cs, (1920, 1080))
    fade = f'<div class="abs" style="inset:0;background:rgba(0,1,10,{dim})"></div>' if dim else ""
    return f'<div class="abs" style="left:0;top:0;width:1920px;height:1080px;overflow:hidden;z-index:0">{inner}{fade}</div>'


def foot(left, right):
    return (f'<div class="abs row" style="left:40px;right:40px;top:1000px;gap:24px;z-index:3"><span class="row" style="gap:20px">{left}</span>'
            f'<span style="margin-left:auto"></span>{right}</div>')


def headline(cs, size=56):
    return (f'<span class="cap" style="font-size:16px;color:{SOFT}">{name(cs)}</span>'
            f'<span class="cap" style="font-size:{size}px;line-height:1;letter-spacing:.08em">{cs}</span>')


def board(title, body):
    return r.board(title, body)


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Compare: the screen as built today (section 248)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
def built_card(cs, x, y, w=136, h=176):
    on = cs == FOCUS
    return (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;overflow:hidden;background:#00010A;'
            f'box-shadow:inset 0 0 0 {"2px " + SEL if on else "1px " + LINE}">'
            f'<button class="pick abs" type="button" aria-pressed="{str(on).lower()}" aria-label="{name(cs)}" style="inset:0;width:100%;height:100%;z-index:2"></button>'
            f'<span class="abs" style="inset:0;pointer-events:none">{img(cs)}</span>'
            f'<span class="abs" style="left:0;right:0;bottom:0;height:70px;background:linear-gradient(180deg,rgba(0,1,10,0),rgba(0,1,10,.92));pointer-events:none"></span>'
            f'<span class="abs cap" style="left:10px;bottom:10px;font-size:15px;pointer-events:none">{cs}</span></div>')


def compare():
    left = (f'<div class="abs" style="left:40px;top:220px;width:620px;display:flex;flex-direction:column;gap:14px;z-index:2">'
            f'{headline(FOCUS, 48)}{facts(FOCUS)}'
            f'<span style="display:flex;gap:18px;align-items:center"><span class="lab" style="width:120px;flex:none">Morale</span>'
            f'{meter(P[FOCUS]["m"], 26, 10)}<button class="btn sm soft" type="button" style="width:200px">Crew morale</button></span>'
            f'<span style="height:10px"></span>{actions()}</div>')
    cards = "".join(built_card(cs, 40 + i * 148, 780) for i, cs in enumerate(JOINED))
    pager = (f'<span class="abs row" style="left:{40 + 8 * 148 + 10}px;top:850px;gap:10px;z-index:2">'
             f'<button class="btn sm soft" type="button" style="width:56px">&lt;</button><span style="font-size:15px;color:{SOFT}">1 of 1</span>'
             f'<button class="btn sm soft" type="button" style="width:56px">&gt;</button></span>')
    note = (f'<div class="abs" style="left:1340px;top:220px;width:540px;padding:22px 26px;box-sizing:border-box;background:rgba(0,4,31,.86);'
            f'box-shadow:inset 0 0 0 1px {LINE};z-index:2;display:flex;flex-direction:column;gap:10px">'
            f'<span class="lab">Today, as built</span>'
            f'<span style="font-size:16px;line-height:1.5;color:{SOFT}">The pilot\'s scene fills the screen. Facts stack on the left at one '
            f'weight, the three actions sit under them, and the crew are cards along the foot, twelve a page. Morale is a bar with a '
            f'button beside it.</span>'
            f'<span style="font-size:16px;line-height:1.5;color:{SOFT}">What reads weakly: every fact looks equally important, the '
            f'cards say only the callsign, and nothing on a card tells you who is restless or which squad they fly in.</span></div>')
    return board("Today - the Pilots tab as built (section 248): the pilot's scene, the facts on the left, the crew cards at the foot",
                 full_scene(FOCUS) + shade("left") + shade("foot", .85) + left + note + cards + pager
                 + foot(f'<span style="font-size:15px;color:{SOFT}">Press a pilot for their scene</span>', ""))


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# A  Scene and filmstrip: the built screen tidied
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
def strip_face(cs, x, y, w=118, h=150):
    on, p = cs == FOCUS, P[cs]
    return (f'<div class="abs" style="left:{x}px;top:{y - (14 if on else 0)}px;width:{w}px;height:{h + 56}px">'
            f'<button class="pick abs" type="button" aria-pressed="{str(on).lower()}" aria-label="{name(cs)}" style="inset:0;width:100%;height:100%;z-index:2"></button>'
            f'<span class="abs" style="left:0;top:0;width:{w}px;height:{h}px;overflow:hidden;opacity:{1 if on else .72};pointer-events:none;'
            f'box-shadow:{"0 0 0 2px " + SEL if on else "none"}">{img(cs)}</span>'
            f'<span class="abs row" style="left:0;top:{h + 10}px;width:{w}px;justify-content:space-between;pointer-events:none">'
            f'<span class="cap" style="font-size:14px;color:{INK if on else SOFT}">{cs}</span>'
            f'{"" if p["m"] > 3 else f"<span style=\"width:8px;height:8px;border-radius:50%;background:{RED}\"></span>"}</span>'
            f'<span class="abs" style="left:0;top:{h + 34}px;pointer-events:none">{ticks(p["m"], w=9, h=6, gap=3)}</span></div>')


def a_board():
    col = (f'<div class="abs" style="left:40px;top:200px;width:640px;display:flex;flex-direction:column;gap:16px;z-index:2">'
           f'{headline(FOCUS, 72)}'
           f'<span style="font-size:20px;line-height:1.45;color:{INK};max-width:560px">Sees {SIGHT[FOCUS]}.</span>'
           f'<span style="height:4px"></span>{facts(FOCUS, ("Faction", "Class", "Heritage", "Squad"))}'
           f'<span style="height:4px"></span>{morale_row(FOCUS)}'
           f'<span style="height:10px"></span>{actions()}</div>')
    strip = "".join(strip_face(cs, 40 + i * 134, 776) for i, cs in enumerate(JOINED))
    return board("A - Scene and filmstrip: the built screen tidied: the callsign and their sight lead, one fact column, the crew a strip of faces with morale ticks",
                 full_scene(FOCUS) + shade("left") + shade("foot", .9) + col + strip
                 + foot(f'{kc("LB")}{kc("RB")}<span style="font-size:15px;color:{SOFT}">Step through the crew</span>', counts()))


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# B  Crew wall: every pilot a tall card, the picked pilot's file on the right
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
def wall_card(cs, x, y, w=278, h=360):
    on, p = cs == FOCUS, P[cs]
    ih = h - 112
    return (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{PANEL};overflow:hidden;'
            f'box-shadow:inset 0 0 0 {"2px " + SEL if on else "1px " + LINE}">'
            f'<button class="pick abs" type="button" aria-pressed="{str(on).lower()}" aria-label="{name(cs)}" style="inset:0;width:100%;height:100%;z-index:2"></button>'
            f'<span class="abs" style="left:0;top:0;width:{w}px;height:{ih}px;overflow:hidden;pointer-events:none">{img(cs, (w, ih))}</span>'
            f'<span class="abs" style="left:10px;top:10px;padding:2px 8px;background:rgba(0,4,31,.82);pointer-events:none;{"" if p["tag"] else "display:none"}">{r.tag(cs, 13)}</span>'
            f'<span class="abs row" style="left:14px;right:14px;top:{ih + 12}px;gap:8px;pointer-events:none">{dot(cs, 8)}'
            f'<span class="cap" style="font-size:18px">{cs}</span></span>'
            f'<span class="abs ell" style="left:14px;right:14px;top:{ih + 42}px;font-size:14px;color:{SOFT};pointer-events:none">Sees {SIGHT[cs]}</span>'
            f'<span class="abs row" style="left:14px;right:14px;top:{ih + 72}px;justify-content:space-between;pointer-events:none">'
            f'{ticks(p["m"], w=12, h=8, gap=3)}<span style="font-size:13px;color:{SOFT}">{SEAT[cs][0] if cs in SEAT else "Bench"}</span></span></div>')


def file_panel(cs, x=1262, y=200, w=618, h=770):
    inner = (f'<div class="abs" style="left:0;top:0;width:{w}px;height:260px;overflow:hidden">{img(cs, (w, 260))}'
             f'<div class="abs" style="left:0;right:0;bottom:0;height:110px;background:linear-gradient(180deg,rgba(0,4,31,0),rgba(0,4,31,.92))"></div></div>'
             f'<div class="abs" style="left:28px;right:28px;top:200px;display:flex;flex-direction:column;gap:12px">'
             f'{headline(cs, 44)}<span style="height:2px"></span>{facts(cs)}{morale_row(cs, 22, 8)}'
             f'<span style="font-size:15px;line-height:1.5;color:{SOFT}">{LORE[:118]}...</span></div>'
             f'<div class="abs row" style="left:28px;right:28px;bottom:24px;gap:12px">'
             f'<button class="btn soft-cta" type="button" style="flex:1">{kc("A")}Give to a seat</button>'
             f'<button class="btn sm soft" type="button" style="width:150px">{kc("X")}Lore</button>'
             f'<button class="btn sm soft" type="button" style="width:170px">{kc("RS")}Profile</button></div>')
    return r.r148.detail_panel(inner, x, y, w, h)


def b_board():
    grid = "".join(wall_card(cs, 40 + (i % 4) * 298, 200 + (i // 4) * 380) for i, cs in enumerate(JOINED))
    head = ""
    return board("B - Crew wall: every pilot a tall card with their sight, morale and squad; the picked pilot's file on the right",
                 grid + head + file_panel(FOCUS) + foot(f'<span style="font-size:15px;color:{MUTE}">8 of 8 bunks  ·  in the order they joined</span>' + counts(), ""))


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# C  Line-up: the crew stand in a row, the picked one steps forward to the middle
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
def c_board():
    order = ["CITADEL", "NEEDLE", "RAMPART", "TALON", "BANDIT", "WINGMAN", "HORNET"]
    mid = order.index(FOCUS)
    cards = ""
    for i, cs in enumerate(order):
        d = i - mid
        on = d == 0
        w, h = (360, 470) if on else (220, 320) if abs(d) == 1 else (170, 250) if abs(d) == 2 else (130, 190)
        cx = 960 + (1 if d > 0 else -1) * {0: 0, 1: 330, 2: 560, 3: 740}[abs(d)]
        x, y = int(cx - w / 2), 676 - h
        op = 1 if on else (.8 if abs(d) == 1 else .55 if abs(d) == 2 else .35)
        cards += (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;overflow:hidden;z-index:{10 - abs(d)};'
                  f'box-shadow:{"0 0 0 2px " + SEL + ",0 30px 80px rgba(0,0,0,.6)" if on else "0 0 0 1px " + LINE};opacity:{op}">'
                  f'<button class="pick abs" type="button" aria-pressed="{str(on).lower()}" aria-label="{name(cs)}" style="inset:0;width:100%;height:100%;z-index:2"></button>'
                  f'<span class="abs" style="inset:0;pointer-events:none">{img(cs, (w, h))}</span>'
                  f'<span class="abs" style="left:0;right:0;bottom:0;height:{h // 3}px;background:linear-gradient(180deg,rgba(0,1,10,0),rgba(0,1,10,.9));pointer-events:none"></span>'
                  f'<span class="abs cap" style="left:12px;bottom:10px;font-size:{22 if on else 14}px;pointer-events:none">{cs}</span>'
                  + (f'<span class="abs" style="right:10px;top:10px;width:10px;height:10px;border-radius:50%;background:{RED}"></span>' if P[cs]["m"] <= 3 and not on else "")
                  + '</div>')
    under = (f'<div class="abs" style="left:360px;width:1200px;top:706px;display:flex;flex-direction:column;align-items:center;gap:14px;text-align:center">'
             f'<span class="cap" style="font-size:16px;color:{SOFT}">{name(FOCUS)}  ·  {FACTION[FOCUS]}  ·  {CLASS[FOCUS]}</span>'
             f'<span style="font-size:22px">Sees {SIGHT[FOCUS]}.</span>'
             f'<span class="row" style="gap:40px;font-size:16px;color:{SOFT}"><span>Squad  <span style="color:{INK}">{squad_line(FOCUS)}</span></span>'
             f'<span class="row" style="gap:12px">Morale {meter(P[FOCUS]["m"], 16, 8)}<span style="color:{RED}">{band(P[FOCUS]["m"])}</span></span></span>'
             f'{r.tag(FOCUS, 14)}<span style="height:8px"></span>{actions()}</div>')
    arrows = (f'<span class="abs row" style="left:40px;top:500px;gap:10px">{kc("LB")}</span>'
              f'<span class="abs row" style="right:40px;top:500px;gap:10px">{kc("RB")}</span>')
    return board("C - Line-up: the crew stand in a row of portraits, LB / RB brings the next one forward to the middle; their facts under them",
                 full_scene(FOCUS, dim=.78) + cards + arrows + under
                 + foot(counts(), f'<button class="btn sm soft" type="button" style="width:200px">{kc("Y")}Crew morale</button>'))


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# D  Bunks: the Ark's crew quarters from above, each bunk a pilot
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
def bunk(cs, x, y, w=250, h=150, flip=False):
    on, p = cs == FOCUS, P[cs]
    face_x = w - 112 if flip else 0
    text_x = 14 if flip else 124
    return (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:rgba(0,4,31,.82);'
            f'box-shadow:inset 0 0 0 {"2px " + SEL if on else "1px rgba(184,192,240,.45)"}">'
            f'<button class="pick abs" type="button" aria-pressed="{str(on).lower()}" aria-label="{name(cs)}" style="inset:0;width:100%;height:100%;z-index:2"></button>'
            f'<span class="abs" style="left:{face_x}px;top:0;width:112px;height:{h}px;overflow:hidden;pointer-events:none">{img(cs)}</span>'
            f'<span class="abs" style="left:{text_x}px;top:16px;width:{w - 138}px;display:flex;flex-direction:column;gap:8px;pointer-events:none">'
            f'<span class="cap" style="font-size:16px">{cs}</span>'
            f'<span style="font-size:13px;color:{SOFT}">{SEAT[cs][0] if cs in SEAT else "Resting"}</span>'
            f'{ticks(p["m"], w=8, h=6, gap=2)}'
            f'{r.tag(cs, 12, True) if p["tag"] in ("Thinking of leaving", "Captain") else ""}</span></div>')


def d_board():
    deck = (f'<svg class="abs" style="left:40px;top:200px" width="1130" height="780" viewBox="0 0 1130 780" fill="none" stroke="rgba(184,192,240,.35)" stroke-width="2">'
            f'<path d="M80 40 H1050 Q1110 40 1110 100 V680 Q1110 740 1050 740 H80 Q20 740 20 680 V100 Q20 40 80 40 Z"/>'
            f'<path d="M330 70 V710 M800 70 V710 M330 390 H445 M685 390 H800" stroke-dasharray="6 8"/>'
            f'<circle cx="565" cy="390" r="120"/><circle cx="565" cy="390" r="70" stroke="rgba(184,192,240,.2)"/></svg>'
            f'<span class="abs lab" style="left:545px;top:578px;width:120px;text-align:center">Mess</span>')
    spots = [(90, 260), (90, 435), (90, 610), (90, 785), (860, 260), (860, 435), (860, 610), (860, 785)]
    bunks = "".join(bunk(cs, x, y, flip=x > 560) for cs, (x, y) in zip(JOINED, spots))
    gap = (f'<div class="abs" style="left:330px;top:430px;width:250px;height:150px;box-shadow:inset 0 0 0 1px rgba(184,192,240,.25);'
           f'display:flex;align-items:center;justify-content:center;font-size:14px;color:{MUTE};text-align:center">2 asking for<br>a bunk</div>') if False else ""
    panel = file_panel(FOCUS, x=1210, y=200, w=670, h=780)
    head = f'<span class="abs lab" style="left:80px;top:222px">Crew quarters  ·  8 of 8 bunks</span>'
    return board("D - Bunks: the Ark's crew quarters from above, each bunk a pilot with their morale; the captain's bunk at the head; the picked one's file beside it",
                 deck + head + bunks + gap + panel + foot(counts(), ""))


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# E  By squad: pilots under the squad and seat they fly in, the bench below
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
def seat_card(seat, v, cs, x, y, w=360, h=150):
    on, p = cs == FOCUS, P[cs]
    return (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{PANEL};overflow:hidden;'
            f'box-shadow:inset 0 0 0 {"2px " + SEL if on else "1px " + LINE}">'
            f'<button class="pick abs" type="button" aria-pressed="{str(on).lower()}" aria-label="{name(cs)}" style="inset:0;width:100%;height:100%;z-index:2"></button>'
            f'<span class="abs" style="left:0;top:0;width:120px;height:{h}px;overflow:hidden;pointer-events:none">{img(cs)}</span>'
            f'<span class="abs" style="right:8px;bottom:8px;pointer-events:none;opacity:.9">{pic(v, 110, 62)}</span>'
            f'<span class="abs" style="left:136px;top:14px;display:flex;flex-direction:column;gap:6px;pointer-events:none">'
            f'<span class="lab" style="font-size:12px">{seat}  ·  {v}</span><span class="cap" style="font-size:18px">{cs}</span></span>'
            f'<span class="abs" style="left:136px;top:{h - 50}px;right:14px;display:flex;flex-direction:column;gap:6px;pointer-events:none">'
            f'{ticks(p["m"], w=8, h=6, gap=3)}<span style="font-size:13px;color:{RED2 if p["m"] <= 3 else SOFT}">{band(p["m"])}</span></span></div>')


def e_board():
    out, y = "", 200
    for sq, note, seats in SQUADS:
        out += (f'<div class="abs row" style="left:40px;top:{y}px;gap:16px"><span class="cap" style="font-size:20px">{sq}</span>'
                f'<span style="font-size:14px;color:{INK if note else MUTE}">{note or "Saved squad"}</span></div>')
        out += "".join(seat_card(s, v, cs, 40 + i * 376, y + 40) for i, (s, v, cs) in enumerate(seats))
        y += 230
    out += f'<div class="abs row" style="left:40px;top:{y}px;gap:16px"><span class="cap" style="font-size:20px">On the bench</span><span style="font-size:14px;color:{MUTE}">In no squad</span></div>'
    for i, cs in enumerate(BENCH):
        x = 40 + i * 376
        out += (f'<div class="abs" style="left:{x}px;top:{y + 40}px;width:360px;height:150px;background:rgba(0,4,31,.6);'
                f'box-shadow:inset 0 0 0 1px {LINE}"><button class="pick abs" type="button" aria-pressed="false" aria-label="{name(cs)}" style="inset:0;width:100%;height:100%;z-index:2"></button>'
                f'<span class="abs" style="left:0;top:0;width:120px;height:150px;overflow:hidden;pointer-events:none">{img(cs)}</span>'
                f'<span class="abs" style="left:136px;top:14px;display:flex;flex-direction:column;gap:6px;pointer-events:none">'
                f'<span class="lab" style="font-size:12px">{P[cs]["tag"] or "Free"}</span><span class="cap" style="font-size:18px">{cs}</span></span>'
                f'<span class="abs" style="left:136px;top:100px;pointer-events:none">{ticks(P[cs]["m"], w=10, h=6, gap=3)}</span></div>')
    empty = (f'<div class="abs" style="left:{40 + 2 * 376}px;top:{y + 40}px;width:360px;height:150px;box-shadow:inset 0 0 0 1px rgba(184,192,240,.25);'
             f'display:flex;align-items:center;justify-content:center;gap:12px;font-size:15px;color:{SOFT}">{kc("Y")}Crew morale  ·  2 asking for a bunk</div>')
    return board("E - By squad: every pilot under the squad and seat they fly in, the hull beside them; the bench below; the picked pilot's file on the right",
                 out + empty + file_panel(FOCUS, x=1200, y=200, w=680, h=770) + foot(counts(), ""))


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# F  Pilot card: the picked pilot as one big card, the crew a list down the left, the lore on the right
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
def list_row(cs, y):
    on, p = cs == FOCUS, P[cs]
    return (f'<div class="abs" style="left:40px;top:{y}px;width:400px;height:86px;background:{"rgba(0,212,255,.08)" if on else "none"};'
            f'box-shadow:inset {"3px 0 0 " + SEL if on else "0 -1px 0 " + LINE}">'
            f'<button class="pick abs" type="button" aria-pressed="{str(on).lower()}" aria-label="{name(cs)}" style="inset:0;width:100%;height:100%;z-index:2"></button>'
            f'<span class="abs" style="left:12px;top:10px;width:56px;height:66px;overflow:hidden;pointer-events:none">{img(cs)}</span>'
            f'<span class="abs" style="left:84px;top:14px;display:flex;flex-direction:column;gap:8px;pointer-events:none">'
            f'<span class="row" style="gap:10px"><span class="cap" style="font-size:16px">{cs}</span>{r.tag(cs, 12) if p["tag"] == "Thinking of leaving" else ""}</span>'
            f'{ticks(p["m"], w=10, h=6, gap=3)}</span>'
            f'<span class="abs" style="right:12px;top:16px;font-size:13px;color:{SOFT};pointer-events:none">{SEAT[cs][0] if cs in SEAT else "Bench"}</span></div>')


def f_board():
    rows = "".join(list_row(cs, 200 + i * 94) for i, cs in enumerate(JOINED))
    cw, ch = 520, 760
    card = (f'<div class="abs" style="left:500px;top:200px;width:{cw}px;height:{ch}px;overflow:hidden;background:#00010A;'
            f'box-shadow:0 0 0 1px rgba(184,192,240,.6),0 30px 90px rgba(0,0,0,.55)">'
            f'<span class="abs" style="inset:0">{img(FOCUS, (cw, ch))}</span>'
            f'<span class="abs" style="left:0;right:0;top:0;height:120px;background:linear-gradient(180deg,rgba(0,1,10,.85),rgba(0,1,10,0))"></span>'
            f'<span class="abs" style="left:0;right:0;bottom:0;height:330px;background:linear-gradient(180deg,rgba(0,1,10,0),rgba(0,1,10,.94) 40%)"></span>'
            f'<span class="abs row" style="left:24px;right:24px;top:22px;justify-content:space-between">'
            f'<span class="row" style="gap:10px">{dot(FOCUS, 12)}<span class="cap" style="font-size:14px;color:{SOFT}">{FACTION[FOCUS]}</span></span>'
            f'<span class="cap" style="font-size:14px;color:{SOFT}">{CLASS[FOCUS]}</span></span>'
            f'<span class="abs" style="left:28px;right:28px;bottom:28px;display:flex;flex-direction:column;gap:12px">'
            f'<span class="cap" style="font-size:58px;line-height:1;letter-spacing:.08em">{FOCUS}</span>'
            f'<span style="font-size:16px;color:{SOFT}">{name(FOCUS)}  ·  {HERITAGE[FOCUS]}</span>'
            f'<span style="height:1px;background:rgba(184,192,240,.35)"></span>'
            f'<span class="lab">Sight</span><span style="font-size:20px;line-height:1.35">Sees {SIGHT[FOCUS]}.</span>'
            f'<span class="row" style="gap:14px;margin-top:6px">{meter(P[FOCUS]["m"], 24, 8)}<span style="font-size:15px;color:{RED}">{band(P[FOCUS]["m"])}</span></span>'
            f'</span></div>')
    side = (f'<div class="abs" style="left:1080px;top:200px;width:800px;display:flex;flex-direction:column;gap:18px">'
            f'<span class="lab">Lore</span><span style="font-size:22px;line-height:1.55;color:{INK}">{LORE}</span>'
            f'<button class="btn sm soft" type="button" style="width:200px;align-self:flex-start">{kc("X")}Read on</button>'
            f'<span style="height:18px"></span><span class="lab">Flies in</span>'
            f'<span class="row" style="gap:18px">{pic(SEAT[FOCUS][2], 200, 112)}<span style="display:flex;flex-direction:column;gap:6px">'
            f'<span style="font-size:20px">{SEAT[FOCUS][0]}</span><span style="font-size:15px;color:{SOFT}">{SEAT[FOCUS][1]}  ·  {SEAT[FOCUS][2]}  ·  sails next</span></span></span>'
            f'<span style="height:6px"></span>{r.leaving_note(FOCUS, 15)}</div>'
            f'<div class="abs row" style="left:1080px;top:880px;gap:16px">'
            f'<button class="btn soft-cta" type="button" style="width:300px">{kc("A")}Give to a seat</button>'
            f'<button class="btn sm soft" type="button" style="width:200px">{kc("RS")}Full profile</button>'
            f'<button class="btn sm soft" type="button" style="width:200px">{kc("Y")}Crew morale</button></div>')
    return board("F - Pilot card: the picked pilot as one big collectible card (callsign, faction, class, sight, morale); the crew a list down the left; the lore and squad on the right",
                 full_scene(FOCUS, dim=.86) + rows + card + side + foot(counts(), ""))


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
def notes():
    rows = [
        ("Asked", "Shombith, 2 Dec: rework the Pilots screen inside the Ark, on its own board, six variations."),
        ("Same content", "Every option draws the same eight pilots, TALON picked (Restless, thinking of leaving), two squads (First Light "
                         "sails next, Strike Wing) and two pilots on the bench. Heritage, Class, the squads' hulls and the lore line are "
                         "sample words; the game's own come from the pilot records."),
        ("Today", "The pilot's scene behind everything, the facts at one weight, the crew cards say only the callsign (section 248)."),
        ("A  Scene and filmstrip", "The smallest change from the build: callsign and sight lead, the facts drop to one column, the cards "
                                   "become a strip of faces with a morale tick bar and a red dot for trouble. Cheapest to build."),
        ("B  Crew wall", "Cards first: you see the whole crew, their sight, morale and squad at once; the file on the right. Rev 154 A's "
                         "roster, for the main tab."),
        ("C  Line-up", "The most theatrical: the crew stand in a row and the picked one steps forward. Best on a pad (LB / RB); shows "
                       "fewer pilots at once."),
        ("D  Bunks", "The Ark as a place: the crew quarters from above, the captain at the head. Reads the bunk limit (8 of 8) at a glance; "
                     "needs a deck plan drawn for the Ark."),
        ("E  By squad", "Answers 'who flies where': pilots under their squad and seat with the hull beside them, the bench below. Overlaps "
                        "the Squads tab."),
        ("F  Pilot card (recommended)", "The pilot as a collectible card: one strong picture, the sight as its ability, the lore given "
                                        "room on the right, the crew a list with morale. Keeps the painted scenes as the hero, reads "
                                        "on phone and PC, and makes each pilot feel like something you own."),
        ("Not changed", "Every action stays: Read lore, Give to a seat, Full profile, Crew morale. Lime only on Give to a seat."),
    ]
    html = r.ark_blobs(r.r133.notes_page("notes: the Ark's Pilots screen, six ways", rows))
    return html.replace("height: 1080px", "height: 900px").replace('"height":1080', '"height":900')


BOARDS = {"Compare": compare, "A": a_board, "B": b_board, "C": c_board, "D": d_board, "E": e_board, "F": f_board, "Notes": notes}

if __name__ == "__main__":
    ROOT.mkdir(parents=True, exist_ok=True)
    for key, fn in BOARDS.items():
        (ROOT / f"R{REV}{key}.dc.html").write_text(fn(), encoding="utf-8")
    print("wrote", len(BOARDS), "boards to", ROOT)
