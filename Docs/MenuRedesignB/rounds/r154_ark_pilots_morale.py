#!/usr/bin/env python3
"""Rev 154 boards (Frogma v2, tab "Ark"): the Ark's Pilots tab redrawn for crew morale, four ways.

Shombith, 2026-11-29: "Now we need to recreate the arks pilot screen with this new morale and everything. Can you on
that start creating vartiation with the UI for me to check and approve".

The system the boards show is the Crew Morale proposal (Docs/Voyages/CREW_MORALE.md,
https://claude.ai/artifact/GQunEpijVVGQZxpcYo6esJ): a drive and a temper per pilot, morale 0-10 in five bands that moves
at the dock, "Thinking of leaving", join requests, former crew. Its decisions are unanswered, so the boards use its
recommended defaults (8 bunks, the captain never leaves, a request waits three voyages).

Every option draws the SAME crew: eight pilots in eight bunks, Wyvendo Waveline restless, two requests, one former pilot.

    python3 Docs/MenuRedesignB/rounds/r154_ark_pilots_morale.py <scratch root> [rev]
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_root, _rev = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "154"
_spec = importlib.util.spec_from_file_location("r149", HERE / "r149_voyage_picks_b.py")
r149 = importlib.util.module_from_spec(_spec)
sys.argv = [sys.argv[0], _root, _rev]
_spec.loader.exec_module(r149)
r148 = r149.r148
r133 = r148.r133

REV = int(_rev)
ROOT = r148.ROOT
INK, MUTE, SOFT, SEL, LINE, PANEL = r148.INK, r148.MUTE, r148.SOFT, r148.SEL, r148.LINE, r148.PANEL
RED, RED2 = r133.RED, r148.RED2      # Lime is the call to action only (style guide): good news is white
CREW, kc = r148.CREW, r148.kc

# ── the crew every option draws: callsign -> morale, drive, temper, status, the last change and why ────────────────
P = {
    "TALON":   dict(m=2, drive="Glory", temper="Hothead", tag="Thinking of leaving", d=-3, why="The Verdigris Vigil: steady, failed, too easy"),
    "BANDIT":  dict(m=4, drive="Plunder", temper="Fickle", tag="New", d=0, why="Came aboard from Black Tide"),
    "RAMPART": dict(m=5, drive="Duty", temper="Easygoing", tag="Resting", d=1, why="Rested on the bench"),
    "NEEDLE":  dict(m=5, drive="Duty", temper="Proud", tag="", d=-1, why="On the bench twice in a row"),
    "CITADEL": dict(m=6, drive="Plunder", temper="Proud", tag="", d=1, why="Old Jaw's Burning Heart: the haul docked"),
    "VOLT":    dict(m=7, drive="Duty", temper="Cautious", tag="", d=1, why="Lanterns Home: the Ark came home whole"),
    "HORNET":  dict(m=8, drive="Vendetta", temper="Fickle", tag="", d=2, why="The Grin Runs Last: beat the Rusted Grin"),
    "WINGMAN": dict(m=9, drive="Kinship", temper="Steadfast", tag="Captain", d=1, why="Flew beside Karenth"),
}
ORDER = list(P)                    # lowest morale first
FOCUS = "TALON"
DRIVE = {"Glory": "Wants hard fights won. Keener on difficulty 7 and up.", "Plunder": "Wants a haul. Keener on Salvage and Heist.",
         "Duty": "Wants the Ark and its people safe. Keener on Escort and Hold.", "Kinship": "Wants to fly with their people.",
         "Vendetta": "Wants the Rusted Grin beaten.", "Wanderlust": "Wants somewhere new."}
TEMPER = {"Hothead": "A voyage of difficulty 1 to 3 costs 1.", "Fickle": "Every gain and loss is doubled.",
          "Easygoing": "Rests twice as fast on the bench.", "Proud": "Two voyages on the bench in a row cost 1.",
          "Cautious": "A failed voyage costs 1 more.", "Steadfast": "Every loss is halved."}
HISTORY = [(-3, "The Verdigris Vigil", "steady, failed, too easy"), (-2, "Spindrift's Last Glitter", "won, too easy"),
           (2, "The Grin Runs Last", "won at difficulty 8")]
REQUESTS = [("GALLEON", "Impressed by Old Jaw's Burning Heart", "Difficulty 7 and you made it look planned. Is there a bunk?",
             "Kinship", "Steadfast", 7, 2),
            ("FLUME", "Impressed by Lanterns Home", "You brought everyone home. That is the only kind of crew I fly for.",
             "Wanderlust", "Easygoing", 7, 1)]
FORMER = ("DOE", "Left after Ironmouth Holds: sent reluctant while restless.", "Now flying with Longwake Lodge.")
LOG = [("Voyage 12", "The Verdigris Vigil", "failed", [("TALON", -3, "steady, failed, too easy"), ("VOLT", -2, "failed, Cautious"), ("CITADEL", 0, "keen, failed")]),
       ("Voyage 11", "Black Tide Rising", "won", [("HORNET", 2, "keen, won"), ("WINGMAN", 1, "won"), ("VOLT", 1, "won")]),
       ("Voyage 10", "Ironmouth Holds", "won", [("NEEDLE", 2, "keen, the Ark came home whole"), ("RAMPART", 2, "keen, won")])]


def name(cs):
    return CREW[cs][0]


def first(cs):
    return name(cs).split()[0]


def band(m):
    return "Devoted" if m >= 9 else "Content" if m >= 6 else "Uneasy" if m >= 4 else "Restless" if m >= 1 else "Gone"


def mcol(m):
    return RED if m <= 3 else INK if m >= 9 else INK


def meter(m, s=10, h=8):
    """Ten segments, `s` px each with a 2 px gap: the morale bar every option uses."""
    w = 10 * (s + 2) - 2
    seg = lambda c: f"repeating-linear-gradient(90deg,{c} 0 {s}px,rgba(0,0,0,0) {s}px {s + 2}px)"
    return (f'<span role="img" aria-label="Morale {m} of 10" style="display:block;width:{w}px;height:{h}px;flex:none;background:{seg("#434C89")}">'
            f'<span style="display:block;width:{(m * (s + 2) - 2) if m else 0}px;height:100%;background:{seg(mcol(m))}"></span></span>')


def delta(d, size=15):
    col = INK if d > 0 else RED2 if d < 0 else SOFT
    sign = "+" if d > 0 else "−" if d < 0 else ""
    return f'<span class="big num" style="font-size:{size}px;color:{col};width:{size * 2}px;flex:none">{sign}{abs(d)}</span>'


def tag(cs, size=14, wrap=False):
    t = P[cs]["tag"]
    if not t:
        return ""
    col = {"Thinking of leaving": RED2, "New": INK, "Resting": SEL, "Captain": INK}[t]
    return f'<span class="cap" style="font-size:{size}px;color:{col};{"line-height:1.25;display:block" if wrap else "white-space:nowrap"}">{t}</span>'


# The four scenes Frogma v2 had no copy of, uploaded for this round from Assets/Resources/Pilots/Scenes/<CALLSIGN>.jpg.
SCENE_V2 = {"TALON": "d3f7fc7ca01468af5b10142ca3dd1350", "NEEDLE": "ea473d6dd42495a8b462b3673a1f6fe9",
            "CITADEL": "d30701a96cde929ee0a4215a5a7ba197", "VOLT": "d307dc05072388e873b03e677dade7bd"}
SCENES = json.loads((HERE.parents[1] / "Pilots/art/scenes/scenes.json").read_text())["scenes"]


def scene_pos(cs, w, h):
    """Where to hold a 1536x864 scene so the pilot's face (the scene kit's `close` box) sits in a w x h cover crop."""
    x0, y0, x1, y1 = SCENES[cs]["close"]
    s = max(w / 1536, h / 864)
    px = lambda c, full, box: 50 if full * s - box < 1 else max(0, min(100, 100 * (c * s - box / 2) / (full * s - box)))
    return f"{px((x0 + x1) / 2, 1536, w):.0f}% {px((y0 + y1) / 2, 864, h):.0f}%"


def img(cs, tall=None, pos="50% 22%", op=1.0):
    """The pilot's close-up, or with tall=(w, h) their scene held on their face for a box of that size."""
    src = CREW[cs][2]
    if tall:
        src, pos = ("/_blob/" + SCENE_V2[cs] if cs in SCENE_V2 else CREW[cs][3]), scene_pos(cs, *tall)
    return (f'<img src="{src}" alt="" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;'
            f'object-position:{pos};opacity:{op}">')


def traits(cs, size=14):
    p = P[cs]
    box = lambda k, v, words: (f'<span style="flex:1;box-sizing:border-box;padding:10px 12px;box-shadow:inset 0 0 0 1px {LINE};display:flex;flex-direction:column;gap:4px">'
                               f'<span class="cap2">{k}  ·  {v}</span><span style="font-size:{size}px;line-height:1.4;color:{SOFT}">{words}</span></span>')
    return f'<span style="display:flex;gap:10px">{box("Drive", p["drive"], DRIVE[p["drive"]])}{box("Temper", p["temper"], TEMPER[p["temper"]])}</span>'


def history(size=14):
    return "".join(f'<span class="row" style="gap:8px;font-size:{size}px;line-height:1.5">{delta(d, size)}<span><span style="color:{INK}">{v}</span>'
                   f'<span style="color:{SOFT}">  ·  {why}</span></span></span>' for d, v, why in HISTORY)


def leaving_note(cs, size=15):
    return (f'<span style="display:block;padding:10px 14px;background:rgba(255,75,58,.10);box-shadow:inset 3px 0 0 {RED};font-size:{size}px;line-height:1.45">'
            f'{first(cs)} is thinking of leaving.<span style="color:{SOFT}"> One more reluctant voyage and they go when you dock. '
            f'A voyage on the bench or a keen job brings them back.</span></span>')


def subtabs(on=0):
    words = [f"Crew  {len(P)}", f"Requests  {len(REQUESTS)}", "Former crew  1"]
    out = f'<span class="row" style="gap:6px">{kc("LB")}'
    for i, w in enumerate(words):
        out += (f'<button class="pick" type="button" aria-pressed="{str(i == on).lower()}" style="height:40px;padding:0 16px;background:none;font-size:15px;'
                f'color:{INK if i == on else SOFT};box-shadow:inset 0 -{2 if i == on else 0}px 0 {SEL}">{w}</button>')
    return out + f'{kc("RB")}</span>'


def top(title, right=""):
    return (f'<div class="abs row" style="left:40px;right:40px;top:170px;justify-content:space-between">'
            f'<span style="display:flex;flex-direction:column;gap:6px"><span class="cap2">Pilots  ·  Bunks {len(P)} of 8</span>'
            f'<span style="font-size:26px">{title}</span></span>{right}</div>')


def bar(left, buttons):
    return (f'<div class="abs row" style="left:40px;right:40px;top:990px;gap:16px"><span style="font-size:15px;color:{SOFT}">{left}</span>'
            f'<span style="margin-left:auto"></span>{buttons}</div>')


def btn(key, words, cls="soft", w=220):
    return f'<button class="btn sm {cls}" type="button" style="width:{w}px">{kc(key)}{words}</button>'


FILE_BUTTONS = btn("X", "Rest next voyage", w=250) + btn("Y", "Let go", "commit", 170) + \
    f'<button class="btn soft-cta" type="button" style="width:300px">{kc("A")}Full profile</button>'

ARK_TABS = ["Converter", "Squads", "Pilots", "Artifacts", "Decor"]


def ark(html):
    """The Voyage window's chrome turned into the Ark's: ARK lit on the nav band, the Ark's five tabs for the three steps."""
    tabs = "".join(f'<span class="cap" style="font-size:14px;color:{INK if t == "Pilots" else MUTE};padding-bottom:6px;'
                   f'border-bottom:2px solid {INK if t == "Pilots" else "rgba(0,0,0,0)"};white-space:nowrap">{t}</span>' for t in ARK_TABS)
    head = (f'<header class="abs" style="left:40px;right:40px;top:104px;height:48px;display:flex;align-items:center;justify-content:space-between;z-index:4">'
            f'<span style="font-size:28px;width:340px">The Ark</span><nav aria-label="Ark tabs" style="display:flex;align-items:center;gap:44px">{tabs}</nav>'
            f'<div style="width:340px;display:flex;justify-content:flex-end"><button class="btn sm soft" type="button" style="width:180px">{kc("B")}Back</button></div></header>')
    html, n = re.subn(r"<header class=\"abs\".*?</header>", lambda _m: head, html, count=1, flags=re.S)
    assert n == 1, "no window header to replace"
    lit = re.search(r'(<span style="position:relative[^>]*?color:#E6E9FF">)(<img[^>]*?)opacity:1(">)HOME<span class="abs"[^>]*></span></span>', html)
    dim = re.search(r'(<span style="position:relative[^>]*?color:)#747BAD(">)(<img[^>]*?)opacity:0\.7(">)ARK</span>', html)
    assert lit and dim, "the nav band changed shape"
    under = re.search(r'<span class="abs"[^>]*></span>', lit.group(0)).group(0)
    new_ark = f'{dim.group(1)}#E6E9FF{dim.group(2)}{dim.group(3)}opacity:1{dim.group(4)}ARK{under}</span>'
    new_home = lit.group(0).replace("color:#E6E9FF", "color:#747BAD").replace("opacity:1", "opacity:0.7").replace(under, "")
    html = html.replace(dim.group(0), new_ark).replace(lit.group(0), new_home)
    missing = [m for m in re.findall(r"/_blob/([0-9a-f]{32})", html) if m not in r149.BLOBS and m not in r149.BLOBS.values() and m not in SCENE_V2.values()]
    assert not missing, f"no Frogma v2 copy of {sorted(set(missing))}"
    return re.sub(r"/_blob/([0-9a-f]{32})", lambda m: "/_blob/" + r149.BLOBS.get(m.group(1), m.group(1)), html)


def board(title, body):
    return ark(r148.board(f"Rev {REV} {title}", body))


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# A  Roster and file: every pilot a card, lowest morale first; the focused pilot's file on the right
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
def a_card(cs, x, y, w=290, h=334):
    p, on = P[cs], cs == FOCUS
    return (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{PANEL};overflow:hidden;'
            f'box-shadow:inset 0 {"-2" if on else "0"}px 0 {SEL if on else "transparent"},inset 0 0 0 1px {SEL if on else LINE}">'
            f'<button class="pick abs" type="button" aria-pressed="{str(on).lower()}" aria-label="{name(cs)}" style="inset:0;width:100%;height:100%"></button>'
            f'<span class="abs" style="left:0;top:0;width:{w}px;height:204px;overflow:hidden;pointer-events:none">{img(cs, (w, 204))}</span>'
            f'<span class="abs" style="left:10px;top:10px;padding:2px 8px;background:rgba(0,4,31,.82);pointer-events:none;{"" if p["tag"] else "display:none"}">{tag(cs)}</span>'
            f'<span class="abs ell" style="left:14px;right:14px;top:214px;font-size:18px;pointer-events:none">{name(cs)}</span>'
            f'<span class="abs ell" style="left:14px;right:14px;top:242px;font-size:14px;color:{SOFT};pointer-events:none">{cs}  ·  {p["drive"]}  ·  {p["temper"]}</span>'
            f'<span class="abs" style="left:14px;top:274px;pointer-events:none">{meter(p["m"], 24)}</span>'
            f'<span class="abs row" style="left:14px;right:14px;top:294px;justify-content:space-between;font-size:14px;pointer-events:none">'
            f'<span style="color:{mcol(p["m"])}">{band(p["m"])}</span><span class="num" style="white-space:nowrap;flex:none;color:{SOFT}">{p["m"]} of 10</span></span></div>')


def file_panel(cs, x=1262, y=236, w=618, h=730):
    p = P[cs]
    inner = (f'<div class="abs" style="left:0;top:0;width:{w}px;height:230px;overflow:hidden">{img(cs, (w, 230))}'
             f'<div class="abs" style="left:0;right:0;bottom:0;height:90px;background:linear-gradient(180deg,rgba(0,4,31,0),rgba(0,4,31,.88))"></div></div>'
             f'<div class="abs" style="left:28px;right:28px;top:206px;display:flex;flex-direction:column;gap:12px">'
             f'<span style="font-size:28px">{name(cs)}</span>'
             f'<span style="font-size:15px;color:{SOFT};margin-top:-6px">{cs}  ·  {CREW[cs][1]}</span>'
             f'{traits(cs)}'
             f'<span class="row" style="gap:16px"><span style="font-size:20px;color:{mcol(p["m"])}">{band(p["m"])}</span>{meter(p["m"], 30, 10)}'
             f'<span class="num" style="white-space:nowrap;flex:none;font-size:15px;color:{SOFT}">{p["m"]} of 10</span></span>'
             f'{leaving_note(cs)}'
             f'<span class="cap2">Last voyages</span><span style="display:flex;flex-direction:column;gap:2px;margin-top:-6px">{history()}</span>'
             f'<span style="font-size:14px;color:{SOFT}">Flies best with <span style="color:{INK}">{name("HORNET")}</span>: five voyages together.</span></div>')
    return r148.detail_panel(inner, x, y, w, h)


def a_board():
    grid = "".join(a_card(cs, 40 + (i % 4) * 302, 246 + (i // 4) * 346) for i, cs in enumerate(ORDER))
    return board("A - Roster and file (recommended): every pilot a card, lowest morale first; the focused pilot's file on the right",
                 top("Your crew", subtabs()) + grid
                 + f'<span class="abs" style="left:40px;top:944px;font-size:14px;color:{MUTE}">Lowest morale first  ·  a new pilot needs a free bunk</span>'
                 + file_panel(FOCUS) + bar("", FILE_BUTTONS))


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# B  The muster: the crew stands in a line; the pilot you pick slides open into their file
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
def b_closed(cs, x, y, w, h):
    p = P[cs]
    return (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;overflow:hidden;background:{PANEL};box-shadow:inset 0 0 0 1px {LINE}">'
            f'<button class="pick abs" type="button" aria-pressed="false" aria-label="{name(cs)}" style="inset:0;width:100%;height:100%"></button>'
            f'<span class="abs" style="inset:0;pointer-events:none">{img(cs, (w, h))}</span>'
            f'<span class="abs" style="left:0;right:0;bottom:0;height:300px;background:linear-gradient(180deg,rgba(0,4,31,0),rgba(0,4,31,.94) 55%);pointer-events:none"></span>'
            f'<span class="abs" style="left:10px;top:10px;max-width:{w - 36}px;padding:3px 8px;background:rgba(0,4,31,.82);pointer-events:none;{"" if p["tag"] else "display:none"}">{tag(cs, 14, True)}</span>'
            f'<span class="abs" style="left:14px;right:10px;bottom:92px;font-size:18px;line-height:1.25;pointer-events:none">{name(cs).replace(" ", "<br>")}</span>'
            f'<span class="abs ell" style="left:14px;right:10px;bottom:66px;font-size:14px;color:{SOFT};pointer-events:none">{cs}</span>'
            f'<span class="abs" style="left:14px;bottom:44px;pointer-events:none">{meter(p["m"], 12)}</span>'
            f'<span class="abs row" style="left:14px;right:14px;bottom:16px;justify-content:space-between;font-size:14px;pointer-events:none">'
            f'<span style="color:{mcol(p["m"])}">{band(p["m"])}</span><span class="num" style="white-space:nowrap;flex:none;color:{SOFT}">{p["m"]}</span></span></div>')


def b_open(cs, x, y, w, h):
    p = P[cs]
    pic = 200
    return (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;overflow:hidden;background:{PANEL};box-shadow:inset 0 -2px 0 {SEL},inset 0 0 0 1px {SEL}">'
            f'<span class="abs" style="left:0;top:0;width:{pic}px;height:{h}px;overflow:hidden">{img(cs, (pic, h))}'
            f'<span class="abs" style="left:0;right:0;bottom:0;height:160px;background:linear-gradient(180deg,rgba(0,4,31,0),rgba(0,4,31,.9))"></span></span>'
            f'<span class="abs" style="left:10px;top:10px;padding:2px 8px;background:rgba(0,4,31,.82)">{tag(cs, 14)}</span>'
            f'<div class="abs" style="left:{pic + 24}px;right:24px;top:22px;display:flex;flex-direction:column;gap:12px">'
            f'<span style="font-size:26px">{name(cs)}</span>'
            f'<span style="font-size:14px;color:{SOFT};margin-top:-6px">{cs}  ·  {CREW[cs][1]}</span>'
            f'<span class="row" style="gap:14px"><span style="font-size:20px;color:{mcol(p["m"])}">{band(p["m"])}</span>{meter(p["m"], 18, 10)}'
            f'<span class="num" style="white-space:nowrap;flex:none;font-size:14px;color:{SOFT}">{p["m"]} of 10</span></span>'
            f'{leaving_note(cs, 14)}'
            f'<span class="cap2">Drive  ·  {p["drive"]}</span><span style="font-size:14px;color:{SOFT};line-height:1.4;margin-top:-8px">{DRIVE[p["drive"]]}</span>'
            f'<span class="cap2">Temper  ·  {p["temper"]}</span><span style="font-size:14px;color:{SOFT};line-height:1.4;margin-top:-8px">{TEMPER[p["temper"]]}</span>'
            f'<span class="cap2">Last voyages</span><span style="display:flex;flex-direction:column;gap:2px;margin-top:-6px">{history(14)}</span>'
            f'<span style="font-size:14px;color:{SOFT}">Flies best with <span style="color:{INK}">{name("HORNET")}</span>.</span></div></div>')


def b_board():
    y, h, cw, gap = 246, 716, 172, 10
    ow = 1840 - 7 * (cw + gap)
    out, x = "", 40
    for cs in ORDER:
        if cs == FOCUS:
            out += b_open(cs, x, y, ow, h)
            x += ow + gap
        else:
            out += b_closed(cs, x, y, cw, h)
            x += cw + gap
    return board("B - The muster: the crew stands in a line, lowest morale first; the pilot you pick slides open into their file",
                 top("Your crew", subtabs()) + out + bar("Left and right walk the line  ·  the open pilot shows their file", FILE_BUTTONS))


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# C  The mood deck: the crew sorted into four columns by how they feel; requests and former crew always in view
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
def c_row(cs, x, y, w=330, h=132):
    p, on = P[cs], cs == FOCUS
    return (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{PANEL};overflow:hidden;box-shadow:inset 0 0 0 1px {SEL if on else LINE}">'
            f'<button class="pick abs" type="button" aria-pressed="{str(on).lower()}" aria-label="{name(cs)}" style="inset:0;width:100%;height:100%"></button>'
            f'<span class="abs" style="left:0;top:0;width:96px;height:{h}px;overflow:hidden;pointer-events:none">{img(cs, (96, h))}</span>'
            f'<span class="abs ell" style="left:110px;right:10px;top:10px;font-size:15px;pointer-events:none">{name(cs)}</span>'
            f'<span class="abs ell" style="left:110px;right:10px;top:36px;font-size:14px;color:{SOFT};pointer-events:none">{cs}  ·  {p["drive"]}  ·  {p["temper"]}</span>'
            f'<span class="abs row" style="left:110px;top:62px;gap:10px;pointer-events:none">{meter(p["m"], 12)}<span class="num" style="white-space:nowrap;flex:none;font-size:14px;color:{SOFT}">{p["m"]}</span></span>'
            f'<span class="abs row" style="left:110px;right:8px;top:84px;gap:2px;font-size:14px;line-height:1.3;align-items:flex-start;pointer-events:none">{delta(p["d"], 14)}'
            f'<span style="color:{SOFT}">{p["why"]}</span></span></div>')


def c_request(i, x, y, w=454, h=204):
    cs, kind, say, drive, temper, m, waits = REQUESTS[i]
    return (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{PANEL};box-shadow:inset 0 0 0 1px {INK};overflow:hidden">'
            f'<span class="abs" style="left:0;top:0;width:96px;height:{h}px;overflow:hidden">{img(cs)}</span>'
            f'<div class="abs" style="left:110px;right:12px;top:10px;display:flex;flex-direction:column;gap:5px">'
            f'<span class="cap" style="font-size:14px;color:{INK}">{kind}</span>'
            f'<span style="font-size:15px">{name(cs)}<span style="font-size:14px;color:{SOFT}">  ·  {cs}</span></span>'
            f'<span style="font-size:14px;color:{SOFT};line-height:1.35">"{say}"</span>'
            f'<span style="font-size:14px">{drive}  ·  {temper}  ·  starts Content {m}</span>'
            f'<span style="font-size:14px;color:{RED2}">No free bunk<span style="color:{SOFT}">  ·  waits {waits} more voyages</span></span></div>'
            f'<div class="abs row" style="left:110px;bottom:10px;gap:8px">'
            f'<button class="btn sm def" type="button" style="height:34px;padding:0 14px;font-size:14px;opacity:.5" disabled>Welcome aboard</button>'
            f'<button class="btn sm def" type="button" style="height:34px;padding:0 14px;font-size:14px">No</button></div></div>')


def c_board():
    cols = [("Thinking of leaving", RED2, [c for c in ORDER if P[c]["m"] <= 3]), ("Uneasy", INK, [c for c in ORDER if 4 <= P[c]["m"] <= 5]),
            ("Content", INK, [c for c in ORDER if 6 <= P[c]["m"] <= 8]), ("Devoted", INK, [c for c in ORDER if P[c]["m"] >= 9])]
    out = ""
    for i, (title, col, who) in enumerate(cols):
        x = 40 + i * 344
        out += (f'<div class="abs row" style="left:{x}px;top:246px;width:330px;height:36px;justify-content:space-between;box-shadow:inset 0 -1px 0 {LINE}">'
                f'<span class="cap" style="font-size:14px;color:{col}">{title}</span><span class="num" style="white-space:nowrap;flex:none;font-size:14px;color:{SOFT}">{len(who)}</span></div>')
        out += "".join(c_row(cs, x, 296 + j * 144) for j, cs in enumerate(who))
        if i == 0:
            out += (f'<div class="abs" style="left:{x}px;top:{296 + 144}px;width:330px">{leaving_note(FOCUS, 14)}</div>')
    rx = 1426
    out += (f'<div class="abs row" style="left:{rx}px;top:246px;width:454px;height:36px;justify-content:space-between;box-shadow:inset 0 -1px 0 {LINE}">'
            f'<span class="cap" style="font-size:14px;color:{INK}">Asking for a bunk</span><span class="num" style="white-space:nowrap;flex:none;font-size:14px;color:{SOFT}">{len(REQUESTS)}</span></div>')
    out += c_request(0, rx, 296) + c_request(1, rx, 510)
    fy = 730
    out += (f'<div class="abs row" style="left:{rx}px;top:{fy}px;width:454px;height:36px;justify-content:space-between;box-shadow:inset 0 -1px 0 {LINE}">'
            f'<span class="cap" style="font-size:14px;color:{SOFT}">Former crew</span><span class="num" style="white-space:nowrap;flex:none;font-size:14px;color:{SOFT}">1</span></div>'
            f'<div class="abs" style="left:{rx}px;top:{fy + 50}px;width:454px;height:110px;background:{PANEL};box-shadow:inset 0 0 0 1px {LINE};overflow:hidden">'
            f'<span class="abs" style="left:0;top:0;width:96px;height:110px;overflow:hidden">{img(FORMER[0], op=.45)}</span>'
            f'<div class="abs" style="left:110px;right:12px;top:10px;display:flex;flex-direction:column;gap:5px"><span style="font-size:15px;color:{SOFT}">{name(FORMER[0])}</span>'
            f'<span style="font-size:14px;color:{SOFT};line-height:1.35">{FORMER[1]} {FORMER[2]}</span></div></div>')
    return board("C - The mood deck: the crew in four columns by how they feel, trouble on the left; requests and former crew always in view",
                 top("Your crew, by mood") + out
                 + bar("Each pilot shows their last change and why  ·  press one for their file", FILE_BUTTONS))


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# D  Bunks and the log: the eight bunks as a berth plan, the ship's log of every voyage beside it
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
def d_bunk(cs, n, x, y, w=300, h=150):
    p, on = P[cs], cs == FOCUS
    plate = "padding:1px 7px;background:rgba(0,4,31,.82);pointer-events:none"
    return (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{PANEL};overflow:hidden;box-shadow:inset 0 {"-2" if on else "0"}px 0 {SEL if on else "transparent"},inset 0 0 0 1px {SEL if on else LINE}">'
            f'<button class="pick abs" type="button" aria-pressed="{str(on).lower()}" aria-label="{name(cs)}" style="inset:0;width:100%;height:100%"></button>'
            f'<span class="abs" style="left:0;top:0;width:96px;height:{h}px;overflow:hidden;pointer-events:none">{img(cs, (96, h))}</span>'
            f'<span class="abs cap2" style="left:6px;top:6px;{plate}">Bunk {n}</span>'
            f'<span class="abs cap2" style="left:6px;bottom:8px;color:{INK};{plate}">{cs}</span>'
            f'<span class="abs" style="left:108px;top:9px;pointer-events:none">{tag(cs, 14)}</span>'
            f'<span class="abs ell" style="left:108px;right:8px;top:34px;font-size:15px;pointer-events:none">{name(cs)}</span>'
            f'<span class="abs ell" style="left:108px;right:8px;top:60px;font-size:14px;color:{SOFT};pointer-events:none">{p["drive"]}  ·  {p["temper"]}</span>'
            f'<span class="abs" style="left:108px;top:92px;pointer-events:none">{meter(p["m"], 12)}</span>'
            f'<span class="abs row" style="left:108px;right:12px;top:112px;justify-content:space-between;font-size:14px;pointer-events:none">'
            f'<span style="color:{mcol(p["m"])}">{band(p["m"])}</span><span class="num" style="white-space:nowrap;flex:none;color:{SOFT}">{p["m"]} of 10</span></span></div>')


def d_log(x=1302, y=236, w=578, h=730):
    inner = f'<div class="abs" style="left:26px;right:26px;top:22px;display:flex;flex-direction:column;gap:9px"><span class="cap2">The ship\'s log</span>'
    for i, (n, v, out, lines) in enumerate(LOG):
        inner += (f'<span class="row" style="gap:10px;margin-top:{8 if i else 0}px"><span class="cap" style="font-size:14px;color:{SOFT}">{n}</span>'
                  f'<span style="font-size:18px">{v}</span><span class="cap" style="font-size:14px;color:{INK if out == "won" else RED2}">{out}</span></span>')
        inner += "".join(f'<span class="row" style="gap:6px;font-size:14px;line-height:1.4">{delta(d, 14)}<span style="color:{INK};width:86px;flex:none">{first(cs)}</span>'
                         f'<span style="color:{SOFT}">{why}</span></span>' for cs, d, why in lines)
        if i == 0:
            inner += (f'<span style="display:block;padding:8px 12px;background:rgba(255,75,58,.10);box-shadow:inset 3px 0 0 {RED};font-size:14px;line-height:1.4">'
                      f'{first("TALON")} is thinking of leaving.</span>')
        if i == 1:
            inner += (f'<span style="display:block;padding:8px 12px;background:rgba(230,233,255,.07);box-shadow:inset 3px 0 0 {INK};font-size:14px;line-height:1.4">'
                      f'{name("BANDIT")} came aboard from Black Tide.</span>')
        if i == 2:
            inner += (f'<span style="display:block;padding:8px 12px;background:rgba(255,75,58,.10);box-shadow:inset 3px 0 0 {RED};font-size:14px;line-height:1.4">'
                      f'{name(FORMER[0])} left the Ark: sent reluctant while restless.</span>')
    inner += (f'<span class="row" style="gap:10px;margin-top:10px;padding-top:12px;box-shadow:inset 0 1px 0 {LINE}"><span class="cap" style="font-size:14px;color:{INK}">Asking for a bunk  ·  2</span>'
              f'<span style="font-size:14px;color:{SOFT}">{name("GALLEON")}, {name("FLUME")}</span></span></div>')
    return r148.detail_panel(inner, x, y, w, h)


def d_board():
    bunks = "".join(d_bunk(cs, i + 1, 40 + (i % 4) * 310, 246 + (i // 4) * 160) for i, cs in enumerate(ORDER))
    p = P[FOCUS]
    strip = (f'<div class="abs" style="left:40px;top:578px;width:1230px;height:388px;background:{PANEL};box-shadow:inset 0 0 0 1px {LINE};overflow:hidden">'
             f'<span class="abs" style="left:0;top:0;width:270px;height:388px;overflow:hidden">{img(FOCUS, (270, 388))}</span>'
             f'<div class="abs" style="left:296px;top:20px;width:430px;display:flex;flex-direction:column;gap:12px">'
             f'<span style="font-size:26px">{name(FOCUS)}</span><span style="font-size:14px;color:{SOFT};margin-top:-6px">{FOCUS}  ·  {CREW[FOCUS][1]}</span>'
             f'<span class="row" style="gap:14px"><span style="font-size:20px;color:{mcol(p["m"])}">{band(p["m"])}</span>{meter(p["m"], 18, 10)}'
             f'<span class="num" style="white-space:nowrap;flex:none;font-size:14px;color:{SOFT}">{p["m"]} of 10</span></span>{leaving_note(FOCUS, 14)}'
             f'<span style="font-size:14px;color:{SOFT}">Flies best with <span style="color:{INK}">{name("HORNET")}</span>: five voyages together.</span></div>'
             f'<div class="abs" style="left:760px;right:24px;top:24px;display:flex;flex-direction:column;gap:12px">'
             f'<span class="cap2">Drive  ·  {p["drive"]}</span><span style="font-size:14px;color:{SOFT};line-height:1.4;margin-top:-8px">{DRIVE[p["drive"]]}</span>'
             f'<span class="cap2">Temper  ·  {p["temper"]}</span><span style="font-size:14px;color:{SOFT};line-height:1.4;margin-top:-8px">{TEMPER[p["temper"]]}</span>'
             f'<span class="cap2">Last voyages</span><span style="display:flex;flex-direction:column;gap:2px;margin-top:-6px">{history(14)}</span></div></div>')
    return board("D - Bunks and the log: the eight bunks as a berth plan, the picked pilot under them, and the ship's log of every voyage beside it",
                 top("Your crew") + bunks + strip + d_log() + bar("The log is the crew's story: every change, arrival and farewell", FILE_BUTTONS))


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
def compare():
    cs = FOCUS
    cols = [("A  Roster and file", a_card(cs, 0, 0), 334, "A card in a grid. Eighteen fit a page, as the tab holds today."),
            ("B  The muster", b_closed(cs, 0, 0, 172, 420), 420, "A figure in a line. Eight fit; more scroll sideways."),
            ("C  The mood deck", c_row(cs, 0, 0), 132, "A row in the column for how they feel, with the last change and why."),
            ("D  Bunks and the log", d_bunk(cs, 1, 0, 0), 150, "A numbered bunk; the story is in the log beside it.")]
    body = top("The same pilot, four ways", "")
    for i, (label, frag, h, words) in enumerate(cols):
        x = 40 + i * 465
        body += (f'<div class="abs" style="left:{x}px;top:262px;width:440px"><span class="cap" style="font-size:15px">{label}</span>'
                 f'<div style="position:relative;width:440px;height:{h}px;margin-top:18px">{frag}</div>'
                 f'<p style="font-size:15px;color:{SOFT};line-height:1.5;margin:18px 0 0">{words}</p></div>')
    rows = [("Trouble shows as", "A red tag on the card, sorted first", "A red tag, first in the line", "Its own column on the left", "A red line in the log"),
            ("The file opens", "On the right, always", "Inside the card, in place", "On a press, full screen", "Under the bunks"),
            ("Requests live", "On their own tab", "On their own tab", "On the right, always in view", "At the foot of the log"),
            ("At 18 pilots", "One page, six by three", "Scrolls sideways", "Columns scroll", "Three more rows of bunks")]
    for j, r in enumerate(rows):
        y = 770 + j * 44
        body += f'<span class="abs cap2" style="left:40px;top:{y - 22}px">{r[0]}</span>'
        body += "".join(f'<span class="abs" style="left:{40 + i * 465}px;top:{y}px;width:440px;font-size:15px">{w}</span>' for i, w in enumerate(r[1:]))
    return board("Compare - one restless pilot as each option draws them, and where the file, the requests and a bigger crew go", body)


def notes():
    rows = [
        ("Asked", "Shombith, 29 Nov: recreate the Ark's pilot screen with the new morale and everything, in variations to check and approve."),
        ("Same content", "Every option draws one crew: eight pilots in eight bunks, lowest morale first, Wyvendo Waveline restless and thinking of "
                         "leaving, Rosh Rusthook new from Black Tide, two pilots asking for a bunk, one former pilot."),
        ("Assumed", "The Crew Morale page's decisions are not answered, so its recommended defaults are drawn: 8 bunks; the captain never "
                    "leaves; a join request waits three voyages; a pilot who left can be met again; morale does not change how a pilot flies."),
        ("Recommended", "A. It is the Rev 149 seat picker's own layout, so the two pilot screens read as one, and it holds eighteen pilots a "
                        "page as the built tab does. B is the best looking at eight pilots and the weakest at eighteen. C answers "
                        "\"who needs me\" fastest. D tells the story best."),
        ("Differs from the build", "The built tab is a six by three grid of faces with a name and a callsign, and a press opens the full-screen "
                                   "profile. Every option adds morale, the drive and temper, the status tags, the reasons, Rest and Let go, and "
                                   "the Requests and Former crew lists. The full-screen profile stays, behind A."),
        ("Colour", "Morale is white, red only when restless. Lime stays the one call to action on each screen. Let go is the Ruby commit button: no way back."),
    ]
    html = r133.notes_page("notes: the Ark's Pilots tab with morale, four ways", rows)
    html = ark_blobs(html)
    return html.replace("height: 1080px", "height: 900px").replace('"height":1080', '"height":900')


def ark_blobs(html):
    return re.sub(r"/_blob/([0-9a-f]{32})", lambda m: "/_blob/" + r149.BLOBS.get(m.group(1), m.group(1)), html)


BOARDS = {"Compare": compare, "A": a_board, "B": b_board, "C": c_board, "D": d_board, "Notes": notes}

if __name__ == "__main__":
    ROOT.mkdir(parents=True, exist_ok=True)
    for key, fn in BOARDS.items():
        (ROOT / f"R{REV}{key}.dc.html").write_text(fn(), encoding="utf-8")
    print("wrote", len(BOARDS), "boards to", ROOT)
