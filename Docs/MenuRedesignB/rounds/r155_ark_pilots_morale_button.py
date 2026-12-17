#!/usr/bin/env python3
"""Rev 155: the Ark's Pilots tab stays as built, and a Crew morale button on it opens Rev 154 A (Shombith, 2026-11-29:
"I want the old ark's pilot tab to remain where we could see each pilot this can be opened with a button from that
screen showing your pilot morale or your crew something like that" and "I like A tho").

    python3 Docs/MenuRedesignB/rounds/r155_ark_pilots_morale_button.py <root> 155
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_root, _rev = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "155"
_spec = importlib.util.spec_from_file_location("r154", HERE / "r154_ark_pilots_morale.py")
r = importlib.util.module_from_spec(_spec)
sys.argv = [sys.argv[0], _root, _rev]
_spec.loader.exec_module(r)
REV, ROOT = r.REV, r.ROOT
INK, SOFT, MUTE, LINE, PANEL, RED2 = r.INK, r.SOFT, r.MUTE, r.LINE, r.PANEL, r.RED2
JOINED = ["WINGMAN", "HORNET", "VOLT", "CITADEL", "NEEDLE", "RAMPART", "TALON", "BANDIT"]      # the built tab's order: as they joined


def cell(cs, x, y, w=294, h=226):
    return (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{PANEL};overflow:hidden;box-shadow:inset 0 0 0 1px {LINE}">'
            f'<button class="pick abs" type="button" aria-pressed="false" aria-label="{r.name(cs)}" style="inset:0;width:100%;height:100%"></button>'
            f'<span class="abs" style="left:0;top:0;width:{w}px;height:{h - 64}px;overflow:hidden;pointer-events:none">{r.img(cs, (w, h - 64))}</span>'
            f'<span class="abs ell" style="left:14px;right:14px;top:{h - 56}px;font-size:18px;pointer-events:none">{r.name(cs)}</span>'
            f'<span class="abs cap" style="left:14px;top:{h - 28}px;font-size:14px;color:{SOFT};pointer-events:none">{cs}</span></div>')


def tab_board():
    grid = "".join(cell(cs, 40 + (i % 6) * 308, 246 + (i // 6) * 238) for i, cs in enumerate(JOINED))
    head = (f'<div class="abs row" style="left:40px;right:40px;top:170px;justify-content:space-between">'
            f'<span style="display:flex;flex-direction:column;gap:6px"><span class="cap2">Pilots: {len(JOINED)}</span>'
            f'<span style="font-size:26px">Your crew</span></span></div>')
    notice = (f'<span style="font-size:15px;color:{RED2};margin-right:8px">1 thinking of leaving</span>'
              f'<span style="font-size:15px;color:{SOFT};margin-right:16px">2 asking for a bunk</span>')
    button = f'<button class="btn soft-cta" type="button" style="width:300px">{r.kc("Y")}Crew morale</button>'
    return r.board("Pilots tab - kept as built: every pilot's face, a press opens their full-screen profile; one new button, Crew morale",
                   head + grid + r.bar("Press a pilot for their profile", notice + button))


def crew_board():
    grid = "".join(r.a_card(cs, 40 + (i % 4) * 302, 246 + (i // 4) * 346) for i, cs in enumerate(r.ORDER))
    return r.board("Crew morale - what the button opens (Rev 154 A): lowest morale first, the focused pilot's file on the right; Back returns to the Pilots tab",
                   r.top("Crew morale", r.subtabs()) + grid
                   + f'<span class="abs" style="left:40px;top:944px;font-size:14px;color:{MUTE}">Lowest morale first  ·  a new pilot needs a free bunk</span>'
                   + r.file_panel(r.FOCUS) + r.bar("", r.FILE_BUTTONS))


def notes():
    rows = [
        ("Asked", "Shombith, 29 Nov: keep the old Ark's Pilots tab where each pilot can be seen; open the morale screen with a button from it. \"I like A tho.\""),
        ("The tab", "Unchanged: the crew's faces in the order they joined, a press opens the full-screen profile. New: the Crew morale button at "
                    "the foot, with a red count beside it only when someone is thinking of leaving and a white count of join requests."),
        ("The page", "Rev 154 A as picked, opened over the tab. Back returns to the Pilots tab. Full profile opens the same full-screen profile."),
        ("Still assumed", "8 bunks; the captain never leaves; a join request waits three voyages; a pilot who left can be met again; morale "
                          "does not change how a pilot flies."),
    ]
    html = r.ark_blobs(r.r133.notes_page("notes: the Pilots tab kept, Crew morale behind a button", rows))
    return html.replace("height: 1080px", "height: 700px").replace('"height":1080', '"height":700')


BOARDS = {"Tab": tab_board, "Crew": crew_board, "Notes": notes}

if __name__ == "__main__":
    ROOT.mkdir(parents=True, exist_ok=True)
    for key, fn in BOARDS.items():
        (ROOT / f"R{REV}{key}.dc.html").write_text(fn(), encoding="utf-8")
    print("wrote", len(BOARDS), "boards to", ROOT)
