#!/usr/bin/env python3
"""Rev 148 boards: the Voyages pick screens drawn again from nothing - choosing a seat's VESSEL, choosing its PILOT, and
looking through the nine ARCHETYPES (Frogma tab "Voyages", Docs/MENU_REDESIGN_B.md).

Shombith, 2026-11-28: "The UI screens for selecting the vessel or the pilot or watching archetypes completely bugged
need completely new UI mockups with different variations for this one."

Four ways, each the same three screens with the same content (Seat 2, Rook, the Salvage job asking this seat for a
Harraser; the Squirrel in the seat now):

  A  Stage and strip        one vessel, pilot or archetype big in the middle; every choice on one strip under it
  B  Cards and detail       a grid of cards on the left, the focused one in full on the right (recommended)
  C  List and stage         a grouped list on the left, the focused one standing large on the right
  D  Side by side           what is in the seat now beside what you are trying; the choices in a row under them;
                            the archetypes as one fleet chart

One board per screen (the canvas has room again), plus a Compare board and the notes.

    python3 Docs/MenuRedesignB/rounds/r148_voyage_picks.py <scratch root> [rev]
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_root, _rev = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "148"
_spec = importlib.util.spec_from_file_location("r146", HERE / "r146_voyages_roles.py")
r146 = importlib.util.module_from_spec(_spec)
sys.argv = [sys.argv[0], _root, _rev]
_spec.loader.exec_module(r146)
r133, r134 = r146.r133, r146.r134

REV = int(_rev)
ROOT = r146.ROOT
INK, MUTE, SOFT, SEL, RED2 = r146.INK, r146.MUTE, r146.SOFT, r146.SEL, r146.RED2
LINE = r146.LINE
PANEL = "rgba(67,76,137,.16)"
page, window, kc, face, CREW = r146.page, r146.window, r146.kc, r146.face, r146.CREW
ARCH, ROLES, ROLE_OF, ROLE_GOAL, DESC = r146.ARCH, r146.ROLES, r146.ROLE_OF, r146.ROLE_GOAL, r146.DESC
rglyph, atag, met, meets, pic, fit_meter = r146.rglyph, r146.atag, r146.met, r146.meets, r146.pic, r146.fit_meter
beats, beaten_by, primary, also = r146.beats, r146.beaten_by, r146.primary, r146.also
mood_tag, mood_mark, rank_tag, MOOD_SAY, MOOD_WHY = r133.mood_tag, r133.mood_mark, r133.rank_tag, r133.MOOD_SAY, r133.MOOD_WHY
SEES = {p[0]: p[3] for p in r133.r108.PILOTS}
FADE = r146.FADE

# ── the seat being filled ───────────────────────────────────────────────────────────────────────────────────────────
JOBNAME = r146.J[1]
ASK = "Harraser"                       # Salvage asks Nuke, Sapper, Harraser; Seat 2 fills the Harraser
NOW_V, NOW_P = "Squirrel", "VOLT"      # in Seat 2 now: Squirrel (Harraser second: half) flown by VOLT
FOCUS_V, FOCUS_P, FOCUS_A = "Starling", "HORNET", "Harraser"
OWNED = set(r146.STARTERS) | {"Starling"}          # the mockup's hangar: the six starters and one Starling
FIT, NEW_FIT = r146.FIT, r146.FIT - meets(NOW_V, ASK) + meets(FOCUS_V, ASK)      # 2.5 to 3


def order(vs=None):
    """Owned first, then how fully it meets the ask, then by name."""
    vs = list(ARCH) if vs is None else vs
    return sorted(vs, key=lambda v: (v not in OWNED, -meets(v, ASK), v))


VESSELS = order()
FITTING = [v for v in VESSELS if meets(v, ASK) > 0]

# Pilots for this job (Salvage): mood, rank in Stow (0 = new)
PILOTS = [("HORNET", "Keen", 2), ("TALON", "Keen", 3), ("GALLEON", "Keen", 2), ("BANDIT", "Keen", 1), ("VOLT", "Steady", 2),
          ("WINGMAN", "Steady", 2), ("OPAL", "Steady", 1), ("FLUME", "Steady", 1), ("ANVIL", "Steady", 1), ("RAMPART", "Steady", 1),
          ("MANGER", "Steady", 0), ("ZODIAC", "Steady", 0), ("SUNDIAL", "Steady", 0), ("ENSIGN", "Reluctant", 1),
          ("CITADEL", "Reluctant", 0), ("IVY", "Reluctant", 0), ("DOE", "Reluctant", 0), ("NEEDLE", "Refuses", 1)]
MOOD = {cs: (m, r) for cs, m, r in PILOTS}
SEATED = {"TALON": "Leader", "OPAL": "Seat 3"}          # pilots already in another seat


# ── small pieces ────────────────────────────────────────────────────────────────────────────────────────────────────
def lock(s=16, col=MUTE):
    return (f'<svg width="{s}" height="{s}" viewBox="0 0 20 20" aria-hidden="true" style="flex:none"><rect x="4" y="9" width="12" height="9" rx="1" '
            f'fill="none" stroke="{col}" stroke-width="1.6"></rect><path d="M7 9V6a3 3 0 0 1 6 0v3" fill="none" stroke="{col}" stroke-width="1.6"></path></svg>')


def arrow(s=18, col=SOFT, left=False):
    d = "M15 10H5M9 6l-4 4 4 4" if left else "M5 10h10M11 6l4 4-4 4"
    return (f'<svg width="{s}" height="{s}" viewBox="0 0 20 20" aria-hidden="true" style="flex:none"><path d="{d}" fill="none" stroke="{col}" '
            f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"></path></svg>')


def rank_word(r):
    return rank_tag("Stow", r, 14) if r else f'<span style="font-size:14px;color:{MUTE}">New to Stow</span>'


def arch_words(v, size=14):
    aa = ARCH[v]
    return "  ·  ".join(f'<span style="color:{INK if i == 0 else SOFT}">{a}</span>' for i, a in enumerate(aa))


def fit_words(v):
    m = meets(v, ASK)
    return (f"Leads with {ASK}: meets the ask" if m >= 1 else f"Has {ASK} second: half the ask" if m > 0 else f"No {ASK}: does not meet the ask")


def owned_line(v):
    return "" if v in OWNED else f'<span class="row" style="gap:6px;font-size:13px;color:{MUTE}">{lock(14)}Not in your hangar yet</span>'


def top(title, right=""):
    """The pick screen's title line: which seat, which job, what you pick."""
    return (f'<div class="abs row" style="left:40px;right:40px;top:170px;justify-content:space-between">'
            f'<span style="display:flex;flex-direction:column;gap:6px"><span class="cap2">Seat 2  ·  Rook  ·  {JOBNAME}</span>'
            f'<span style="font-size:26px">{title}</span></span>{right}</div>')


def asks():
    return f'<span class="row" style="gap:14px"><span class="lab">This seat is asked for</span>{atag(ASK, 16)}</span>'


def tabs(words, on=0, y=246, x=40):
    out = f'<div class="abs row" style="left:{x}px;top:{y}px;gap:6px">{kc("LB")}'
    for i, w in enumerate(words):
        out += (f'<button class="pick" type="button" aria-pressed="{str(i == on).lower()}" style="height:40px;padding:0 16px;background:none;'
                f'font-size:15px;color:{INK if i == on else SOFT};box-shadow:inset 0 -{2 if i == on else 0}px 0 {SEL}">{w}</button>')
    return out + f'{kc("RB")}</div>'


def bar(cta, frm=FIT, to=NEW_FIT, back="Back", left=None):
    lhs = left if left is not None else fit_meter(to, 180, frm)
    return (f'<div class="abs row" style="left:40px;right:40px;top:990px;gap:24px">{lhs}'
            f'<button class="btn sm soft" type="button" style="width:180px;margin-left:auto">{kc("B")}{back}</button>'
            f'<button class="btn soft-cta" type="button" style="width:380px">{kc("A")}{cta}</button></div>')


def board(title, body):
    return page(title, window(3, body))


def counters_line(a, size=15):
    b, by = beats(a), beaten_by(a)
    return (f'<span style="font-size:{size}px;color:{SOFT};line-height:1.5">Counters <span style="color:{INK}">{", ".join(b) or "no one"}</span>.'
            f'  Countered by <span style="color:{INK}">{", ".join(by) or "no one"}</span>.</span>')


def scene(cs, w, h, pos="50% 20%"):
    return (f'<img src="{CREW[cs][3]}" alt="" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:{pos}">')


def pilot_facts(cs, name_size=32):
    m, r = MOOD[cs]
    return (f'<span style="font-size:{name_size}px">{CREW[cs][0]}</span>'
            f'<span style="font-size:15px;color:{SOFT}">{cs}  ·  {CREW[cs][1]}</span>'
            f'<span style="font-size:18px;line-height:1.45">"{MOOD_SAY[m]}"</span>'
            f'<span class="row" style="gap:28px">{mood_tag(m)}{rank_word(r)}</span>'
            f'<span style="font-size:15px;color:{SOFT}">{MOOD_WHY[m]}</span>'
            f'<span style="font-size:15px;color:{SOFT};line-height:1.5">Sees: <span style="color:{INK}">{SEES[cs]}</span></span>')


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# A  Stage and strip: the focused one big in the middle, every choice on one strip under it
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
def strip_vessel(v, x, y, w=190):
    h = w * 9 // 16
    on, now, have = v == FOCUS_V, v == NOW_V, v in OWNED
    return (f'<button class="pick abs" type="button" aria-pressed="{str(on).lower()}" style="left:{x}px;top:{y}px;width:{w}px;height:{h + 40}px;'
            f'background:{PANEL};box-shadow:inset 0 {"-2" if on else "0"}px 0 {SEL if on else "transparent"},inset 0 0 0 1px {SEL if now else LINE}">'
            f'<span class="abs" style="left:0;top:0">{pic(v, w, h, False, 1 if have else .35)}</span>'
            f'<span class="abs row" style="left:10px;right:10px;top:{h + 8}px;gap:8px"><span style="font-size:15px;color:{INK if have else MUTE};flex:1;text-align:left">{v}</span>'
            f'{met(meets(v, ASK), 16) if have else lock(16)}</span></button>')


def a_vessels():
    v = FOCUS_V
    stage = (f'<span aria-hidden="true" class="abs" style="left:520px;top:600px;width:880px;height:90px;border-radius:50%;'
             f'background:radial-gradient(ellipse,rgba(150,172,252,.2),rgba(150,172,252,0) 70%)"></span>'
             f'<div class="abs" style="left:460px;top:230px">{pic(v, 1000, 480)}</div>')
    info = (f'<div class="abs" style="left:40px;top:320px;width:400px;display:flex;flex-direction:column;gap:14px">'
            f'<span style="font-size:40px">{v}</span>'
            + "".join(f'<span class="row" style="gap:10px;font-size:16px">{met(1 if i == 0 else .5, 18)}{a}<span style="color:{SOFT};font-size:14px">'
                      f'{["first", "second", "third"][i]}</span></span>' for i, a in enumerate(ARCH[v]))
            + f'<span style="font-size:16px;line-height:1.45;margin-top:8px">{fit_words(v)}.</span>'
              f'<span style="font-size:15px;color:{SOFT};line-height:1.5">{DESC[ARCH[v][0]]}</span></div>')
    now = (f'<div class="abs" style="left:1500px;top:320px;width:380px;display:flex;flex-direction:column;gap:10px">'
           f'<span class="cap2">In this seat now</span>{pic(NOW_V, 380, 214, False, .8)}'
           f'<span style="font-size:18px">{NOW_V}</span><span style="font-size:14px;color:{SOFT}">{fit_words(NOW_V)}</span></div>')
    strip = tabs([f"Meets the ask  {len(FITTING)}", f"All  {len(VESSELS)}", "Cultivator", "Destroyer", "Guardian"], 0, 760)
    strip += "".join(strip_vessel(s, 40 + i * 206, 820) for i, s in enumerate(FITTING[:9]))
    return board(f"Rev {REV} A Vessels - Stage and strip: the vessel big in the middle, every choice on one strip under it",
                 top("Choose the vessel", asks()) + stage + info + now + strip + bar(f"Take {v}"))


def strip_face(cs, x, y):
    m, _ = MOOD[cs]
    on, now, off = cs == FOCUS_P, cs == NOW_P, m == "Refuses"
    seat = SEATED.get(cs)
    return (f'<button class="pick abs" type="button" aria-pressed="{str(on).lower()}" style="left:{x}px;top:{y}px;width:96px;height:150px;background:none;'
            f'box-shadow:inset 0 {"-2" if on else "0"}px 0 {SEL}">'
            f'<span class="abs" style="left:0;top:0;box-shadow:{"0 0 0 1px " + SEL if now else "none"}">{face(cs, 96, 112, .4 if off or seat else 1)}</span>'
            f'<span class="abs row" style="left:0;right:0;top:120px;gap:6px;justify-content:center">{mood_mark(m, 16)}'
            f'<span style="font-size:13px;color:{MUTE if off else INK}">{cs.title()}</span></span></button>')


def a_pilots():
    cs = FOCUS_P
    stage = (f'<div class="abs" style="left:620px;top:220px;width:680px;height:530px;overflow:hidden;background:#00010A">{scene(cs, 680, 530)}'
             f'<div class="abs" style="left:0;right:0;bottom:0;height:120px;background:linear-gradient(180deg,rgba(0,4,31,0),rgba(0,4,31,.9))"></div></div>')
    info = (f'<div class="abs" style="left:40px;top:300px;width:540px;display:flex;flex-direction:column;gap:14px">{pilot_facts(cs)}'
            f'<span style="font-size:14px;color:{SOFT};line-height:1.5">Flown by the AI, a Keen pilot plays the seat one rung up.</span></div>')
    now = (f'<div class="abs" style="left:1340px;top:300px;width:540px;display:flex;flex-direction:column;gap:12px">'
           f'<span class="cap2">In this seat now</span><div class="row" style="gap:16px">{face(NOW_P, 84, 100)}'
           f'<span style="display:flex;flex-direction:column;gap:8px"><span style="font-size:18px">{CREW[NOW_P][0]}</span>'
           f'{mood_tag(MOOD[NOW_P][0], 14)}</span></div></div>')
    strip = tabs(["For this job", "All 18", "Crystals", "Prisms", "Life", "Vessels", "Paths"], 0, 770)
    strip += "".join(strip_face(p, 40 + i * 110, 822) for i, (p, _, _) in enumerate(PILOTS[:17]))
    return board(f"Rev {REV} A Pilots - Stage and strip: the pilot's scene in the middle, every pilot on one strip of faces",
                 top("Who flies the Squirrel", asks()) + stage + info + now + strip
                 + bar(f"Seat {CREW[cs][0].split()[0]}", left=f'<span style="font-size:15px;color:{SOFT}">Greyed: refuses this job, or already in another seat</span>'))


def strip_arch(a, x, y, on):
    n = len(primary(a))
    return (f'<button class="pick abs" type="button" aria-pressed="{str(on).lower()}" style="left:{x}px;top:{y}px;width:186px;height:110px;'
            f'background:{PANEL};box-shadow:inset 0 {"-2" if on else "0"}px 0 {SEL if on else "transparent"},inset 0 0 0 1px {LINE}">'
            f'<span class="abs" style="left:14px;top:16px;font-size:18px;color:{INK}">{a}</span>'
            f'<span class="abs" style="left:14px;top:56px;font-size:13px;color:{SOFT}">{n} lead  ·  {len(also(a))} second</span></button>')


def a_archetypes():
    a = FOCUS_A
    r = ROLE_OF[a]
    lead = primary(a)
    info = (f'<div class="abs" style="left:40px;top:300px;width:520px;display:flex;flex-direction:column;gap:14px">'
            f'<span class="row" style="gap:12px">{rglyph(r, 26)}<span class="cap2" style="font-size:15px">{r}  ·  {ROLE_GOAL[r]}</span></span>'
            f'<span style="font-size:40px">{a}</span><span style="font-size:18px;line-height:1.45">{DESC[a]}</span>{counters_line(a, 16)}</div>')
    hulls = "".join(f'<div class="abs" style="left:{620 + i * 430}px;top:270px;width:410px;display:flex;flex-direction:column;gap:10px">'
                    f'{pic(v, 410, 230, True, 1 if v in OWNED else .45)}<span style="font-size:20px">{v}</span>'
                    f'<span style="font-size:14px;color:{SOFT}">Leads with {a}</span>{owned_line(v)}</div>' for i, v in enumerate(lead[:3]))
    second = (f'<span class="abs" style="left:620px;top:650px;font-size:15px;color:{SOFT}">Has it second or third: '
              f'<span style="color:{INK}">{", ".join(also(a))}</span></span>')
    strip = ""
    x = 40
    for role, aa in ROLES.items():
        strip += (f'<span class="abs row" style="left:{x}px;top:745px;gap:10px">{rglyph(role, 20)}<span class="cap2">{role}</span></span>')
        for i, b in enumerate(aa):
            strip += strip_arch(b, x + i * 196, 790, b == a)
        x += 3 * 196 + 30
    return board(f"Rev {REV} A Archetypes - Stage and strip: one archetype, its vessels standing big; all nine on a strip by role",
                 top("Every archetype", f'<span style="font-size:15px;color:{SOFT}">Each vessel has a first archetype, a second, sometimes a third</span>')
                 + info + hulls + second + strip + bar(f"See {a} vessels", left=""))


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# B  Cards and detail (recommended): a grid of cards on the left, the focused one in full on the right
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
def card_vessel(v, x, y, w=285, h=200):
    on, now, have = v == FOCUS_V, v == NOW_V, v in OWNED
    ph = 140
    corner = (f'<span class="abs row" style="left:10px;top:10px;gap:6px;font-size:13px;color:{SEL}">In this seat</span>' if now else
              f'<span class="abs" style="left:10px;top:10px">{lock(18)}</span>' if not have else "")
    return (f'<button class="pick abs" type="button" aria-pressed="{str(on).lower()}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;'
            f'background:{PANEL};overflow:hidden;box-shadow:inset 0 {"-2" if on else "0"}px 0 {SEL if on else "transparent"},inset 0 0 0 1px {SEL if now else LINE}">'
            f'<span class="abs" style="left:0;top:0">{pic(v, w, ph, False, 1 if have else .35)}</span>{corner}'
            f'<span class="abs" style="right:10px;top:10px">{met(meets(v, ASK), 18)}</span>'
            f'<span class="abs" style="left:14px;right:14px;top:{ph + 8}px;font-size:18px;text-align:left;color:{INK if have else MUTE}">{v}</span>'
            f'<span class="abs" style="left:14px;right:14px;top:{ph + 34}px;font-size:13px;text-align:left;white-space:nowrap;overflow:hidden">'
            f'{arch_words(v)}</span></button>')


def detail_panel(inner, x=1262, y=236, w=618, h=730):
    return (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{PANEL};box-shadow:inset 0 0 0 1px {LINE};overflow:hidden">'
            f'{inner}</div>')


def scroll_hint(shown, total, y=944):
    return f'<span class="abs" style="left:40px;top:{y}px;font-size:14px;color:{MUTE}">{shown} of {total}  ·  scroll for more</span>'


def b_vessels():
    v = FOCUS_V
    grid = "".join(card_vessel(s, 40 + (i % 4) * 299, 300 + (i // 4) * 212) for i, s in enumerate(VESSELS[:12]))
    inner = (f'<div class="abs" style="left:0;top:0">{pic(v, 618, 348)}</div>'
             f'<div class="abs" style="left:30px;right:30px;top:360px;display:flex;flex-direction:column;gap:12px">'
             f'<span style="font-size:32px">{v}</span>'
             + "".join(f'<span class="row" style="gap:10px;font-size:16px">{met(1 if i == 0 else .5, 18)}{a}<span style="color:{SOFT};font-size:14px">'
                       f'{["first", "second", "third"][i]}</span></span>' for i, a in enumerate(ARCH[v]))
             + f'<span style="font-size:16px;line-height:1.45;margin-top:6px">{fit_words(v)}.</span>'
               f'<span style="font-size:15px;color:{SOFT};line-height:1.5">{DESC[ARCH[v][0]]}</span>{counters_line(ARCH[v][0], 14)}</div>')
    return board(f"Rev {REV} B Vessels - Cards and detail (recommended): every vessel a card, owned first; the focused one in full on the right",
                 top("Choose the vessel", asks())
                 + tabs([f"Meets the ask  {len(FITTING)}", f"All  {len(VESSELS)}", "Cultivator", "Destroyer", "Guardian"], 1)
                 + grid + scroll_hint(12, len(VESSELS)) + detail_panel(inner) + bar(f"Take {v}"))


def card_pilot(cs, x, y, w=186, h=212):
    m, r = MOOD[cs]
    on, now, off, seat = cs == FOCUS_P, cs == NOW_P, m == "Refuses", SEATED.get(cs)
    corner = (f'<span class="abs" style="left:8px;top:8px;font-size:13px;color:{SEL}">In this seat</span>' if now else
              f'<span class="abs" style="left:8px;top:8px;font-size:13px;color:{SOFT}">In {seat}</span>' if seat else "")
    return (f'<button class="pick abs" type="button" aria-pressed="{str(on).lower()}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;'
            f'background:{PANEL};overflow:hidden;box-shadow:inset 0 {"-2" if on else "0"}px 0 {SEL if on else "transparent"},inset 0 0 0 1px {SEL if now else LINE}">'
            f'<span class="abs" style="left:0;top:0">{face(cs, w, 150, .35 if off or seat else 1).replace("border-radius:4px", "border-radius:0")}</span>{corner}'
            f'<span class="abs" style="left:12px;right:12px;top:158px;font-size:15px;text-align:left;white-space:nowrap;overflow:hidden;color:{MUTE if off else INK}">{CREW[cs][0]}</span>'
            f'<span class="abs row" style="left:12px;top:184px;gap:8px;font-size:13px;color:{RED2 if off else SOFT}">{mood_mark(m, 14)}{m}</span></button>')


def b_pilots():
    cs = FOCUS_P
    grid = "".join(card_pilot(p, 40 + (i % 6) * 199, 300 + (i // 6) * 222) for i, (p, _, _) in enumerate(PILOTS))
    inner = (f'<div class="abs" style="left:0;top:0;width:618px;height:360px;overflow:hidden">{scene(cs, 618, 360)}'
             f'<div class="abs" style="left:0;right:0;bottom:0;height:100px;background:linear-gradient(180deg,rgba(0,4,31,0),rgba(0,4,31,.85))"></div></div>'
             f'<div class="abs" style="left:30px;right:30px;top:380px;display:flex;flex-direction:column;gap:12px">{pilot_facts(cs, 28)}</div>')
    return board(f"Rev {REV} B Pilots - Cards and detail (recommended): every pilot a card with their mood for this job; the scene and facts on the right",
                 top("Who flies the Squirrel", asks())
                 + tabs(["For this job", "All 18", "Crystals", "Prisms", "Life", "Vessels", "Paths"], 1)
                 + grid + detail_panel(inner) + bar(f"Seat {CREW[cs][0].split()[0]}", left=f'<span style="font-size:15px;color:{SOFT}">Keen first; who refuses is last</span>'))


def card_arch(a, x, y, w=320, h=196):
    on = a == FOCUS_A
    lead = primary(a)
    thumbs = "".join(f'<span style="flex:none">{pic(v, 88, 50, False, 1 if v in OWNED else .45)}</span>' for v in lead[:3])
    more = f'<span style="font-size:13px;color:{SOFT}">+{len(lead) - 3}</span>' if len(lead) > 3 else ""
    none = f'<span style="font-size:13px;color:{MUTE}">No vessel leads with it yet</span>' if not lead else ""
    return (f'<button class="pick abs" type="button" aria-pressed="{str(on).lower()}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;'
            f'background:{PANEL};box-shadow:inset 0 {"-2" if on else "0"}px 0 {SEL if on else "transparent"},inset 0 0 0 1px {LINE}">'
            f'<span class="abs" style="left:16px;top:14px;font-size:20px">{a}</span>'
            f'<span class="abs" style="left:16px;right:16px;top:48px;font-size:14px;color:{SOFT};text-align:left;line-height:1.4">{DESC[a]}</span>'
            f'<span class="abs row" style="left:16px;right:16px;top:124px;gap:8px">{thumbs}{more}{none}</span>'
            f'<span class="abs" style="left:16px;top:{h - 0}px"></span></button>')


def b_archetypes():
    a = FOCUS_A
    rows = ""
    for i, (role, aa) in enumerate(ROLES.items()):
        y = 250 + i * 220
        rows += (f'<div class="abs" style="left:40px;top:{y}px;width:170px;display:flex;flex-direction:column;gap:10px">{rglyph(role, 30)}'
                 f'<span style="font-size:20px">{role}</span><span style="font-size:14px;color:{SOFT};line-height:1.4">{ROLE_GOAL[role]}</span></div>')
        rows += "".join(card_arch(b, 224 + j * 334, y) for j, b in enumerate(aa))
    lead = primary(a)
    inner = (f'<div class="abs" style="left:30px;right:30px;top:28px;display:flex;flex-direction:column;gap:14px">'
             f'<span class="row" style="gap:10px">{rglyph(ROLE_OF[a], 22)}<span class="cap2">{ROLE_OF[a]}</span></span>'
             f'<span style="font-size:32px">{a}</span><span style="font-size:17px;line-height:1.45">{DESC[a]}</span>'
             f'<span class="row" style="gap:10px;font-size:15px">{arrow()}<span style="color:{SOFT}">Counters</span>{", ".join(beats(a)) or "no one"}</span>'
             f'<span class="row" style="gap:10px;font-size:15px">{arrow(left=True)}<span style="color:{SOFT}">Countered by</span>{", ".join(beaten_by(a)) or "no one"}</span>'
             f'<span class="cap2" style="margin-top:12px">Leads with it</span><div class="row" style="gap:14px">'
             + "".join(f'<span style="display:flex;flex-direction:column;gap:6px">{pic(v, 270, 152, False, 1 if v in OWNED else .45)}'
                       f'<span style="font-size:16px">{v}</span>{owned_line(v)}</span>' for v in lead[:2])
             + f'</div><span class="cap2" style="margin-top:8px">Has it second or third</span>'
               f'<span style="font-size:15px;line-height:1.5">{", ".join(also(a))}</span></div>')
    return board(f"Rev {REV} B Archetypes - Cards and detail (recommended): the nine as a three-by-three by role, each card with its lead vessels; "
                 "the focused one with its counters on the right",
                 top("Every archetype", f'<span style="font-size:15px;color:{SOFT}">Each vessel has a first archetype, a second, sometimes a third</span>')
                 + rows + detail_panel(inner) + bar(f"See {a} vessels", left=""))


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# C  List and stage: a grouped list on the left, the focused one standing large on the right
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
def row_vessel(v, y):
    on, now, have = v == FOCUS_V, v == NOW_V, v in OWNED
    note = (f'<span style="font-size:13px;color:{SEL}">In this seat</span>' if now else owned_line(v))
    return (f'<button class="pick abs row" type="button" aria-pressed="{str(on).lower()}" style="left:40px;top:{y}px;width:700px;height:62px;gap:16px;padding:0 14px 0 0;'
            f'background:{"rgba(0,212,255,.06)" if on else "none"};box-shadow:inset {2 if on else 0}px 0 0 {SEL}">'
            f'<span style="flex:none">{pic(v, 110, 62, False, 1 if have else .35)}</span>'
            f'<span style="display:flex;flex-direction:column;gap:4px;flex:1;text-align:left"><span style="font-size:18px;color:{INK if have else MUTE}">{v}</span>'
            f'<span style="font-size:13px">{arch_words(v)}</span></span>{note}{met(meets(v, ASK), 18)}</button>')


def c_vessels():
    v = FOCUS_V
    groups = [("Leads with " + ASK, [s for s in VESSELS if meets(s, ASK) >= 1]),
              ("Has it second or third", [s for s in VESSELS if 0 < meets(s, ASK) < 1]),
              ("Other vessels", [s for s in VESSELS if meets(s, ASK) == 0])]
    lst, y = "", 250
    for head, vs in groups:
        if y > 900:
            break
        lst += f'<span class="abs cap2" style="left:40px;top:{y}px">{head}  ·  {len(vs)}</span>'
        y += 30
        for s in vs:
            if y > 880:
                break
            lst += row_vessel(s, y)
            y += 68
        y += 12
    stage = (f'<span aria-hidden="true" class="abs" style="left:820px;top:700px;width:1040px;height:90px;border-radius:50%;'
             f'background:radial-gradient(ellipse,rgba(150,172,252,.2),rgba(150,172,252,0) 70%)"></span>'
             f'<div class="abs" style="left:800px;top:220px">{pic(v, 1080, 520)}</div>'
             f'<div class="abs" style="left:820px;right:40px;top:780px;display:flex;flex-direction:column;gap:10px">'
             f'<span class="row" style="gap:20px"><span style="font-size:36px">{v}</span><span style="font-size:16px">{arch_words(v)}</span></span>'
             f'<span style="font-size:16px">{fit_words(v)}.  <span style="color:{SOFT}">{DESC[ARCH[v][0]]}</span></span>{counters_line(ARCH[v][0], 14)}</div>')
    return board(f"Rev {REV} C Vessels - List and stage: vessels grouped by how they meet the ask, the focused one standing large",
                 top("Choose the vessel", asks()) + lst + stage + bar(f"Take {v}"))


def row_pilot(cs, y):
    m, r = MOOD[cs]
    on, now, off, seat = cs == FOCUS_P, cs == NOW_P, m == "Refuses", SEATED.get(cs)
    note = (f'<span style="font-size:13px;color:{SEL};width:110px">In this seat</span>' if now else
            f'<span style="font-size:13px;color:{SOFT};width:110px">In {seat}</span>' if seat else '<span style="width:110px"></span>')
    return (f'<button class="pick abs row" type="button" aria-pressed="{str(on).lower()}" style="left:40px;top:{y}px;width:700px;height:66px;gap:16px;padding:0 14px 0 0;'
            f'background:{"rgba(0,212,255,.06)" if on else "none"};box-shadow:inset {2 if on else 0}px 0 0 {SEL}">'
            f'{face(cs, 56, 66, .4 if off or seat else 1).replace("border-radius:4px", "border-radius:0")}'
            f'<span style="display:flex;flex-direction:column;gap:4px;flex:1;text-align:left"><span style="font-size:17px;color:{MUTE if off else INK}">{CREW[cs][0]}</span>'
            f'<span style="font-size:13px;color:{SOFT}">{CREW[cs][1]}</span></span>{note}'
            f'<span style="width:120px">{mood_tag(m, 14)}</span></button>')


def c_pilots():
    cs = FOCUS_P
    lst, y = "", 250
    for head, ms in (("Keen", ("Keen",)), ("Steady", ("Steady",)), ("Reluctant or refuses", ("Reluctant", "Refuses"))):
        ps = [p for p, m, _ in PILOTS if m in ms]
        if y > 880:
            break
        lst += f'<span class="abs cap2" style="left:40px;top:{y}px">{head}  ·  {len(ps)}</span>'
        y += 30
        for p in ps:
            if y > 880:
                break
            lst += row_pilot(p, y)
            y += 70
        y += 12
    stage = (f'<div class="abs" style="left:800px;top:220px;width:1080px;height:740px;overflow:hidden;background:#00010A">{scene(cs, 1080, 740, "50% 18%")}'
             f'<div class="abs" style="left:0;right:0;bottom:0;height:420px;background:linear-gradient(180deg,rgba(0,4,31,0),rgba(0,4,31,.95) 55%)"></div>'
             f'<div class="abs" style="left:40px;right:40px;bottom:36px;display:flex;flex-direction:column;gap:12px">{pilot_facts(cs, 32)}</div></div>')
    return board(f"Rev {REV} C Pilots - List and stage: pilots grouped by their mood for this job, the focused pilot's scene filling the right",
                 top("Who flies the Squirrel", asks()) + lst + stage
                 + bar(f"Seat {CREW[cs][0].split()[0]}", left=""))


def node(a, x, y, on=False):
    return (f'<span class="abs" style="left:{x - 90}px;top:{y - 26}px;width:180px;height:52px;display:flex;align-items:center;justify-content:center;gap:8px;'
            f'background:{PANEL};box-shadow:inset 0 0 0 {2 if on else 1}px {SEL if on else LINE};font-size:{18 if on else 15}px">{rglyph(ROLE_OF[a], 18)}{a}</span>')


def c_archetypes():
    a = FOCUS_A
    lst, y = "", 250
    for role, aa in ROLES.items():
        lst += (f'<span class="abs row" style="left:40px;top:{y}px;gap:10px">{rglyph(role, 22)}<span style="font-size:18px">{role}</span>'
                f'<span style="font-size:14px;color:{SOFT}">{ROLE_GOAL[role]}</span></span>')
        y += 40
        for b in aa:
            on = b == a
            n = len(primary(b))
            lst += (f'<button class="pick abs row" type="button" aria-pressed="{str(on).lower()}" style="left:40px;top:{y}px;width:640px;height:48px;gap:14px;'
                    f'padding:0 14px 0 34px;background:{"rgba(0,212,255,.06)" if on else "none"};box-shadow:inset {2 if on else 0}px 0 0 {SEL}">'
                    f'<span style="font-size:17px;flex:1;text-align:left">{b}</span>'
                    f'<span style="font-size:14px;color:{SOFT if n else MUTE}">{f"{n} lead" if n else "none lead yet"}  ·  {len(also(b))} second</span></button>')
            y += 52
        y += 18
    # the counter diagram: what beats it on the left, the archetype in the middle, what it beats on the right
    cx, cy = 1340, 380
    dia = node(a, cx, cy, True)
    lines = ""
    for i, b in enumerate(beaten_by(a) or []):
        yy = cy + (i - (len(beaten_by(a)) - 1) / 2) * 70
        dia += node(b, 960, yy)
        lines += f'<path d="M1050 {yy} L{cx - 92} {cy}" stroke="{SOFT}" stroke-width="1.4" fill="none" marker-end="url(#ah)"></path>'
    for i, b in enumerate(beats(a) or []):
        yy = cy + (i - (len(beats(a)) - 1) / 2) * 70
        dia += node(b, 1720, yy)
        lines += f'<path d="M{cx + 92} {cy} L1630 {yy}" stroke="{SOFT}" stroke-width="1.4" fill="none" marker-end="url(#ah)"></path>'
    svg = (f'<svg class="abs" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080" aria-hidden="true">'
           f'<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
           f'<path d="M0 0L10 5L0 10z" fill="{SOFT}"></path></marker></defs>{lines}</svg>')
    labs = (f'<span class="abs cap2" style="left:880px;top:270px">Countered by</span><span class="abs cap2" style="left:1640px;top:270px">Counters</span>'
            f'<span class="abs" style="left:820px;top:470px;width:1060px;font-size:17px;line-height:1.45;text-align:center">{DESC[a]}</span>')
    lead = primary(a)
    hulls = "".join(f'<div class="abs" style="left:{820 + i * 360}px;top:560px;width:340px;display:flex;flex-direction:column;gap:8px">'
                    f'{pic(v, 340, 191, True, 1 if v in OWNED else .45)}<span style="font-size:18px">{v}</span>{owned_line(v)}</div>' for i, v in enumerate(lead[:3]))
    sec = (f'<span class="abs" style="left:820px;top:900px;font-size:15px;color:{SOFT}">Has it second or third: '
           f'<span style="color:{INK}">{", ".join(also(a))}</span></span>')
    return board(f"Rev {REV} C Archetypes - List and stage: the nine listed by role, the focused one as a counter diagram with its vessels",
                 top("Every archetype", "") + lst + svg + dia + labs + hulls + sec + bar(f"See {a} vessels", left=""))


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# D  Side by side: in the seat now beside what you are trying; the archetypes as one fleet chart
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
def side(x, label, v, on):
    m = meets(v, ASK)
    return (f'<div class="abs" style="left:{x}px;top:240px;width:880px;height:470px;background:{PANEL};'
            f'box-shadow:inset 0 0 0 1px {SEL if on else LINE}">'
            f'<span class="abs cap2" style="left:24px;top:20px;color:{SEL if on else MUTE}">{label}</span>'
            f'<div class="abs" style="left:60px;top:44px">{pic(v, 760, 290)}</div>'
            f'<div class="abs" style="left:24px;right:24px;top:340px;display:flex;flex-direction:column;gap:10px">'
            f'<span class="row" style="gap:18px"><span style="font-size:28px">{v}</span><span style="font-size:15px">{arch_words(v)}</span></span>'
            f'<span class="row" style="gap:10px;font-size:16px">{met(m, 18)}{fit_words(v)}</span>'
            f'<span style="font-size:14px;color:{SOFT}">{DESC[ARCH[v][0]]}</span></div></div>')


def row_card(v, x, y, w=214):
    on, now, have = v == FOCUS_V, v == NOW_V, v in OWNED
    h = w * 9 // 16
    return (f'<button class="pick abs" type="button" aria-pressed="{str(on).lower()}" style="left:{x}px;top:{y}px;width:{w}px;height:{h + 44}px;background:none;'
            f'box-shadow:inset 0 {"-2" if on else "0"}px 0 {SEL}">'
            f'<span class="abs" style="left:0;top:0;box-shadow:{"0 0 0 1px " + SEL if now else "none"}">{pic(v, w, h, False, 1 if have else .35)}</span>'
            f'<span class="abs row" style="left:0;right:0;top:{h + 10}px;gap:8px"><span style="font-size:15px;flex:1;text-align:left;color:{INK if have else MUTE}">{v}</span>'
            f'{met(meets(v, ASK), 16) if have else lock(16)}</span></button>')


def d_vessels():
    swap = (f'<span class="abs" style="left:944px;top:455px">{arrow(32, INK)}</span>')
    row = tabs([f"Meets the ask  {len(FITTING)}", f"All  {len(VESSELS)}", "Cultivator", "Destroyer", "Guardian"], 0, 730)
    row += "".join(row_card(s, 40 + i * 230, 786) for i, s in enumerate(FITTING[:8]))
    return board(f"Rev {REV} D Vessels - Side by side: the vessel in the seat now beside the one you are trying, and the squad fit it changes",
                 top("Choose the vessel", asks()) + side(40, "In this seat now", NOW_V, False) + swap + side(1000, "Trying", FOCUS_V, True)
                 + row + bar(f"Take {FOCUS_V}"))


def side_pilot(x, label, cs, on):
    m, r = MOOD[cs]
    return (f'<div class="abs" style="left:{x}px;top:240px;width:880px;height:470px;background:{PANEL};overflow:hidden;'
            f'box-shadow:inset 0 0 0 1px {SEL if on else LINE}">'
            f'<div class="abs" style="left:0;top:0;width:380px;height:470px;overflow:hidden">{scene(cs, 380, 470)}</div>'
            f'<div class="abs" style="left:410px;right:24px;top:24px;display:flex;flex-direction:column;gap:12px">'
            f'<span class="cap2" style="color:{SEL if on else MUTE}">{label}</span>{pilot_facts(cs, 26)}</div></div>')


def d_pilots():
    swap = f'<span class="abs" style="left:944px;top:455px">{arrow(32, INK)}</span>'
    row = tabs(["For this job", "All 18", "Crystals", "Prisms", "Life", "Vessels", "Paths"], 0, 730)
    row += "".join(strip_face(p, 40 + i * 116, 786) for i, (p, _, _) in enumerate(PILOTS[:16]))
    return board(f"Rev {REV} D Pilots - Side by side: the pilot in the seat now beside the one you are trying, mood and rank face to face",
                 top("Who flies the Squirrel", asks()) + side_pilot(40, "In this seat now", NOW_P, False) + swap
                 + side_pilot(1000, "Trying", FOCUS_P, True) + row + bar(f"Seat {CREW[FOCUS_P][0].split()[0]}", left=""))


def d_archetypes():
    a = FOCUS_A
    cols = [b for aa in ROLES.values() for b in aa]
    vs = sorted(ARCH, key=lambda v: (v not in OWNED, v))
    half = (len(vs) + 1) // 2
    out = ""
    for t, chunk in enumerate((vs[:half], vs[half:])):
        x0 = 40 + t * 930
        cw = 80
        for j, b in enumerate(cols):
            on = b == a
            out += (f'<span class="abs" style="left:{x0 + 180 + j * cw}px;top:246px;width:{cw}px;height:{36 + len(chunk) * 46}px;'
                    f'background:{"rgba(0,212,255,.06)" if on else "none"}"></span>')
            out += (f'<span class="abs" style="left:{x0 + 180 + j * cw}px;top:250px;width:{cw}px;font-size:13px;text-align:center;'
                    f'color:{INK if on else SOFT}">{b}</span>')
        for j, role in enumerate(ROLES):
            out += (f'<span class="abs row" style="left:{x0 + 180 + j * 3 * cw}px;top:222px;width:{3 * cw}px;justify-content:center;gap:6px;'
                    f'font-size:13px;color:{MUTE}">{rglyph(role, 14, MUTE)}{role}</span>')
        for i, v in enumerate(chunk):
            y = 286 + i * 46
            have = v in OWNED
            out += (f'<span class="abs row" style="left:{x0}px;top:{y}px;width:170px;height:40px;gap:8px;font-size:15px;color:{INK if have else MUTE}">'
                    f'{"" if have else lock(14)}{v}</span>'
                    f'<span class="abs" style="left:{x0}px;top:{y + 42}px;width:{180 + 9 * cw}px;height:1px;background:{LINE}"></span>')
            for j, b in enumerate(cols):
                aa = ARCH[v]
                if b in aa:
                    out += (f'<span class="abs" style="left:{x0 + 180 + j * cw + cw // 2 - 10}px;top:{y + 10}px">'
                            f'{met(1 if aa[0] == b else .5, 20)}</span>')
    key = (f'<div class="abs row" style="left:40px;top:916px;gap:28px;font-size:15px;color:{SOFT}">'
           f'<span class="row" style="gap:8px">{met(1)}First archetype</span><span class="row" style="gap:8px">{met(.5)}Second or third</span>'
           f'<span class="row" style="gap:8px">{lock(16)}Not in your hangar yet</span>'
           f'<span style="color:{INK}">{a}:</span><span>{DESC[a]}</span></div>')
    return board(f"Rev {REV} D Archetypes - Side by side: the fleet chart, every vessel against the nine archetypes; the column pressed lights",
                 top("Every archetype", f'<span style="font-size:15px;color:{SOFT}">Press a column for the archetype, a row for the vessel</span>')
                 + out + key + bar(f"See {a} vessels", left=""))


# ── Compare and notes ───────────────────────────────────────────────────────────────────────────────────────────────
def compare():
    v = FOCUS_V
    frag = {
        "A": f'<div style="position:relative;width:206px;height:157px">{strip_vessel(v, 0, 0).replace("pick abs", "pick")}</div>',
        "B": f'<div style="position:relative;width:285px;height:200px">{card_vessel(v, 0, 0).replace("pick abs", "pick")}</div>',
        "C": f'<div style="position:relative;width:560px;height:62px">{row_vessel(v, 0).replace("left:40px;", "left:0;").replace("width:700px", "width:560px")}</div>',
        "D": f'<div style="position:relative;width:214px;height:164px">{row_card(v, 0, 0).replace("pick abs", "pick")}</div>',
    }
    cols = [("A  Stage and strip", "A", [
                ("Vessel", "One hull, 1000 px wide, in the middle; the seat's current vessel on the right; every choice on one strip of nine."),
                ("Pilot", "The pilot's scene in the middle, their mood and what they see on the left; a strip of faces."),
                ("Archetypes", "One archetype with its lead vessels standing; the nine on a strip by role."),
                ("Weak spot", "The strip shows nine at a time: 25 vessels is three pages.")]),
            ("B  Cards and detail (recommended)", "B", [
                ("Vessel", "A grid of twelve cards, owned first, each with its archetypes and whether it meets the ask; the focused one in full on the right."),
                ("Pilot", "All eighteen pilots on one screen as cards with their mood; the scene and facts on the right."),
                ("Archetypes", "Three rows by role, three cards each, each card with the vessels that lead with it; counters on the right."),
                ("Weak spot", "Most to look at on one screen.")]),
            ("C  List and stage", "C", [
                ("Vessel", "A list grouped by how each vessel meets the ask; the focused one standing large."),
                ("Pilot", "A list grouped by mood; the focused pilot's scene fills the right."),
                ("Archetypes", "The nine listed by role; the focused one as a counter diagram with its vessels."),
                ("Weak spot", "Small hulls in the list: you choose by name.")]),
            ("D  Side by side", "D", [
                ("Vessel", "The seat's vessel beside the one you are trying, both large; the choices in a row under them."),
                ("Pilot", "The seat's pilot beside the one you are trying; faces in a row."),
                ("Archetypes", "The fleet chart: every vessel against the nine archetypes, first and second marked."),
                ("Weak spot", "The chart is dense on a phone.")])]
    out = ""
    for i, (head, k, rows) in enumerate(cols):
        x = 40 + i * 470
        out += (f'<div class="abs" style="left:{x}px;top:130px;width:440px;display:flex;flex-direction:column;gap:16px">'
                f'<span class="hd" style="font-size:22px">{head}</span><span class="cap2">The focused vessel</span>'
                f'<div style="height:210px;display:flex;align-items:flex-start;overflow:hidden">{frag[k]}</div>'
                + "".join(f'<div style="display:flex;flex-direction:column;gap:6px;padding-bottom:12px;box-shadow:inset 0 -1px 0 {LINE}">'
                          f'<span class="lab">{a}</span><span style="font-size:15px;line-height:1.45;color:{SOFT}">{b}</span></div>' for a, b in rows)
                + '</div>')
    key = (f'<div class="abs row" style="left:40px;top:1000px;gap:28px;font-size:15px;color:{SOFT}">'
           f'<span class="row" style="gap:8px">{met(1)}Meets the ask (first archetype)</span><span class="row" style="gap:8px">{met(.5)}Half (second or third)</span>'
           f'<span class="row" style="gap:8px">{met(0)}Does not</span><span class="row" style="gap:8px">{lock(16)}Not in your hangar yet</span></div>')
    return page(f"Rev {REV} Compare - the vessel, pilot and archetype screens, four ways",
                f'<span class="abs hd" style="left:40px;top:60px;font-size:32px">Choosing a vessel, a pilot, and the archetypes: four ways</span>' + out + key)


def notes():
    rows = [
        ("Asked", "Shombith, 28 Nov: the screens for selecting the vessel or the pilot, or watching archetypes, are completely bugged and "
                  "need completely new mockups with different variations."),
        ("What is wrong today", "In the built Vessels page the hulls are drawn about 120 px wide on a dark floor, names are cut short "
                                "(\"Goby and Pis...\"), the floor splits into two bands with no heading, and the archetype tabs sit at the foot of the "
                                "page, far from the hulls they change. The pilot picker leaves half its panel empty around a small scene."),
        ("The same content in all four", f"Seat 2 (Rook) on {JOBNAME}, asked for a {ASK}; the {NOW_V} and {CREW[NOW_P][0]} in the seat now; "
                                         f"focused: {FOCUS_V}, {CREW[FOCUS_P][0]}, {FOCUS_A}. The hangar here is the six starters and one Starling, "
                                         "so locked vessels show. Text sizes are the game's own. One layout for every device."),
        ("Recommended: B", "Cards and detail: every choice is readable at once (twelve vessels, all eighteen pilots, all nine "
                           "archetypes), nothing is cut, the focused one is always on the right in the same place on all three "
                           "screens, and it is the hangar's pattern players already know. A is the most cinematic but pages through "
                           "the fleet nine at a time; C chooses by name; D's fleet chart is the clearest map of archetypes but dense on a phone."),
        ("Mix", "D's fleet chart could be B's archetype screen; say so with the pick."),
        ("Not on this board", "The Ark's collider (vessels get stuck in it) is a fix in the game, not a mockup."),
    ]
    html = r133.notes_page("notes: the vessel, pilot and archetype screens", rows)
    return html.replace("height: 1080px", "height: 900px").replace('"height":1080', '"height":900')


BOARDS = {
    "AVessels": a_vessels, "APilots": a_pilots, "AArchetypes": a_archetypes,
    "BVessels": b_vessels, "BPilots": b_pilots, "BArchetypes": b_archetypes,
    "CVessels": c_vessels, "CPilots": c_pilots, "CArchetypes": c_archetypes,
    "DVessels": d_vessels, "DPilots": d_pilots, "DArchetypes": d_archetypes,
    "Compare": compare, "Notes": notes,
}

if __name__ == "__main__":
    only = [a for a in sys.argv[3:] if not a.startswith("-")]
    for key, fn in BOARDS.items():
        if only and key not in only:
            continue
        (ROOT / f"R{REV}{key}.dc.html").write_text(fn(), encoding="utf-8")
    print("wrote", len(BOARDS), "boards to", ROOT)
