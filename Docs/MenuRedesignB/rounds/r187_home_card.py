#!/usr/bin/env python3
"""Rev 187 - the Home screen's top-left pilot chip shows the pilot's title card, four ways.

Shombith asked (2026-12-09): "we also need to rework the profile card in the main menu home the top left to add the
title cards there as another way".

Read as: the pilot chip at Home's top left (section 21.1: avatar with the Rev 127 D ripple ring, name, Online,
crystals; 600 x 112 at 40, 108, the Up next cards docked under it) shows the same title card the rest of the game shows
(card A Standard, Rev 182; rarity as a colour set in Nocturne, Rev 184 A; Depth ground, Rev 185 B), and pressing it is
another way into Profile > Customize, where the title and card are changed.

Every option keeps the rest of Home as built (nav band, Settings, the Up next cards, the fly hint, the hub row, the
Friends tab) and the chip's own jobs: the avatar and name open the profile, the lamp asks to go offline, the crystals.

    A Title plate (recommended)  the chip becomes a wide plate on the card's own face and border: avatar, name and
                                 the banner title in its type, badges and crystals beside them
    B Mini card                  the whole card, small and upright, in the corner; crystals and status beside it
    C Ribbon                     today's chip kept, the card's title band hanging under it; tap unfolds the card
    D Showcase                   the card large, turned a little in 3D like a card on a stand

    python3 r187_home_card.py <out project dir>
"""
import os
import sys

OUT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.argv = [sys.argv[0], OUT]
import r182_cards as C  # noqa: E402

from r174_titles import (AVA, CAST, DOM, FAM, RAR, at, badge, esc, icon, lab, nav, pips, rgba, sea, tstyle, txt)  # noqa: E402

import r183_borders as BD  # noqa: E402
import r185_grounds as G  # noqa: E402

G.use("B")   # the finished card: Rev 184 A Nocturne rarity, Rev 185 B Depth ground
write = BD.write_fx
R = int(os.environ.get("REV", "187"))
ME = "Kestrel"
HOME_BG = "/_blob/6d7fff28fd9bbc2498d7147bc3ae6650"   # the Home board's own cell picture (Home.dc.html)
CHIP_X, CHIP_Y = 40, 108

BD.EXTRA_CSS += """
@keyframes rip{0%{transform:scale(1);opacity:.85}100%{transform:scale(1.3);opacity:0}}
.rip{position:absolute;inset:0;border-radius:50%;animation:rip 2.4s cubic-bezier(.22,1,.36,1) infinite}
@keyframes lamp{0%,100%{opacity:1}50%{opacity:.45}}
@keyframes hint{0%,100%{opacity:.55}50%{opacity:1}}
@keyframes stand{0%,100%{transform:perspective(1400px) rotateY(16deg) rotateX(3deg)}50%{transform:perspective(1400px) rotateY(10deg) rotateX(1deg) translateY(-6px)}}
.stand{transform-origin:0 50%;animation:stand 9s ease-in-out infinite}
@keyframes unfold{from{transform:scaleY(.15);opacity:0}to{transform:none;opacity:1}}
.unfold{transform-origin:50% 0;animation:unfold .32s cubic-bezier(.22,1,.36,1) both}
"""

GL = {
    "gear": '<circle cx="12" cy="12" r="3.2"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1"/><circle cx="12" cy="12" r="6.4"/>',
    "cube": '<polygon points="12,3 20,7.5 20,16.5 12,21 4,16.5 4,7.5"/><polyline points="4,7.5 12,12 20,7.5"/><line x1="12" y1="12" x2="12" y2="21"/>',
    "pad": '<path d="M7 8h10a4 4 0 0 1 4 4v1a4 4 0 0 1-7 2.6h-4A4 4 0 0 1 3 13v-1a4 4 0 0 1 4-4z"/><line x1="7" y1="10.5" x2="7" y2="14.5"/><line x1="5" y1="12.5" x2="9" y2="12.5"/>',
    "blades": '<line x1="4" y1="4" x2="20" y2="20"/><line x1="20" y1="4" x2="4" y2="20"/><line x1="3" y1="17" x2="7" y2="21"/><line x1="17" y1="21" x2="21" y2="17"/>',
    "target": '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4"/><circle cx="12" cy="12" r="1"/>',
    "crystal": '<polygon points="12,2 19,9 12,22 5,9"/><line x1="5" y1="9" x2="19" y2="9"/>',
    "down": '<polyline points="6,9 12,15 18,9"/>',
    "edit": '<path d="M4 20h4L19 9l-4-4L4 16z"/><line x1="13" y1="7" x2="17" y2="11"/>',
    "friends": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.8-4 3.4-6 6.5-6s5.7 2 6.5 6"/><circle cx="17" cy="9" r="2.6"/><path d="M16 14.2c3 .2 4.8 2.2 5.5 5.3"/>',
}


def gl(k, s=24, col="#E6E9FF", sw=1.8):
    return (f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="{col}" stroke-width="{sw}" '
            f'stroke-linejoin="miter" stroke-linecap="square" aria-hidden="true" style="display:block;flex:none">{GL[k]}</svg>')


def me():
    p = CAST[ME]
    t = p["banner"]
    return p, t, FAM[t["fam"]], FAM[t["fam"]]["glow"]


# ------------------------------------------------------------------------------------------------ pieces of Home
def avatar(s, dom="Jade", lamp=True):
    """The avatar in its Rev 127 D ripple border (round mask, ring, two waves to the halo's rim) and the lamp."""
    col = DOM[dom]
    ring = max(2, int(s * .016 + 1.6))
    lamp_html = (f'<button type="button" aria-label="Go offline?" style="position:absolute;right:{-int(s * .02)}px;bottom:{-int(s * .02)}px;width:28px;height:28px;border:0;padding:0;'
                 f'background:#00010A;clip-path:polygon(50% 0,100% 50%,50% 100%,0 50%);display:grid;place-items:center;cursor:pointer">'
                 f'<span style="display:block;width:13px;height:13px;background:#99FF80;transform:rotate(45deg);animation:lamp 2.6s ease-in-out infinite"></span></button>') if lamp else ""
    return (f'<div style="position:relative;width:{s}px;height:{s}px;flex:none">'
            f'<div class="abs" style="inset:{-int(s * .15)}px;border-radius:50%;background:radial-gradient(circle,{rgba(col, .45)} 0,{rgba(col, .45)} 62%,{rgba(col, 0)} 77%)"></div>'
            f'<div class="rip" style="box-shadow:0 0 0 {max(1, ring - 1)}px {col}"></div>'
            f'<div class="rip" style="box-shadow:0 0 0 {max(1, ring - 1)}px {col};animation-delay:1.2s"></div>'
            f'<button type="button" aria-label="Open your profile" style="position:absolute;inset:0;border:0;padding:0;border-radius:50%;overflow:hidden;background:#222645;'
            f'box-shadow:0 0 0 {ring}px {col};cursor:pointer"><img src="{AVA[CAST[ME]["ava"]]}" alt="Your avatar" style="width:100%;height:100%;object-fit:cover;display:block"></button>'
            f'{lamp_html}</div>')


def crystals(size=22, label=True):
    lb = '<span class="lab" style="font-size:12px">Crystals</span>' if label else ""
    return (f'<span style="display:flex;flex-direction:column;gap:6px">{lb}<span style="display:flex;align-items:center;gap:8px;color:#FFAE00">'
            f'{gl("crystal", 20, "#FFAE00")}<span class="num" style="font-size:{size}px">1,250</span></span></span>')


def status(word="Online"):
    return f'<span class="lab" style="color:#99FF80;font-size:12px">{word}</span>'


def change_link():
    return (f'<span class="lab" style="font-size:11px;display:inline-flex;gap:6px;align-items:center;color:#B9C0EE">'
            f'{gl("edit", 14, "#B9C0EE")}Change</span>')


def settings():
    return at(1920 - 40 - 96, 108,
              '<div style="display:flex;flex-direction:column;align-items:center;gap:8px">'
              '<button type="button" aria-label="Settings" style="width:96px;height:84px;border:0;padding:0;cursor:pointer;background:#434C89;'
              'clip-path:polygon(25% 0,75% 0,100% 50%,75% 100%,25% 100%,0 50%);display:grid;place-items:center">'
              '<span style="width:92px;height:80px;display:grid;place-items:center;background:rgba(0,4,31,.9);clip-path:polygon(25% 0,75% 0,100% 50%,75% 100%,25% 100%,0 50%)">'
              f'{gl("gear", 36)}</span></button><span class="kc" style="color:#747BAD;font-size:12px">X</span></div>')


def up_next(x, y, w=480):
    """The two docked Up next cards, folded (section 36): the Tide and the quest."""
    rows = [("The Tide", "Week 3 of 6 &#183; Skim Race"), ("Quest", "First Flight &#183; 2 of 5")]
    out = []
    for i, (eb, sm) in enumerate(rows):
        out.append(at(x, y + i * 66,
                      f'<button type="button" class="sl" style="width:{w}px;height:56px;border:0;padding:0 22px;cursor:pointer;background:rgba(0,4,31,.9);'
                      f'box-shadow:inset 0 0 0 1px #222645;display:flex;align-items:center;gap:18px;color:#E6E9FF">'
                      f'<span class="lab w" style="font-size:13px;width:110px;text-align:left">{eb}</span>'
                      f'<span class="num ell" style="font-size:15px;color:#B9C0EE">{sm}</span>'
                      f'<span style="margin-left:auto">{gl("down", 16, "#747BAD")}</span></button>'))
    return "".join(out)


def hubs():
    items = [("Toy Box", "cube", False, False), ("Arcade", "pad", True, False), ("Arena", "blades", False, False), ("Mission", "target", False, True)]
    btns = []
    for name, g, play, off in items:
        if play:
            btns.append(f'<button type="button" class="btn cta" style="height:66px;min-width:210px;gap:14px">{gl(g, 26, "#00041F")}{name}'
                        f'<span class="kc" style="color:#00041F;margin-left:6px">A</span></button>')
        else:
            col = "#5C5F70" if off else "#E6E9FF"
            btns.append(f'<button type="button" class="btn def" style="height:66px;min-width:210px;gap:14px;color:{col}{";box-shadow:inset 0 0 0 1px #434C89" if off else ""}">'
                        f'{gl(g, 26, col)}{name}</button>')
    return at(0, 960, f'<div class="row" style="width:1920px;justify-content:center;gap:30px">{"".join(btns)}</div>')


def friends_tab():
    return at(1920 - 52, 420, '<button type="button" aria-label="Friends" style="width:52px;height:200px;border:0;padding:0;cursor:pointer;background:rgba(0,4,31,.9);'
              'box-shadow:inset 1px 0 0 #434C89,inset 0 1px 0 #434C89,inset 0 -1px 0 #434C89;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px">'
              f'{gl("friends", 22, "#B9C0EE")}<span class="lab" style="writing-mode:vertical-rl;font-size:12px;color:#B9C0EE">Friends</span></button>')


def fly_hint():
    return at(810, 640, '<div class="sl" style="width:300px;height:36px;background:rgba(0,4,31,.6);box-shadow:inset 0 0 0 1px #434C89;display:grid;place-items:center;'
              'animation:hint 3.2s ease-in-out infinite"><span class="lab w" style="font-size:13px">Tap the cell to fly</span></div>')


def home(corner, caption):
    """The full Home screen with `corner` in the pilot chip's place."""
    return (sea(img=HOME_BG, op=.95) + nav("HOME") + fly_hint() + settings() + friends_tab() + hubs() + corner
            + lab(40, 1048, caption, "#8D95C8", 12))


# ------------------------------------------------------------------------------------------------ the corners
def shell(w, h, rar, inner, g, ref_w=300):
    """card A's frame_shell, with the halo outside drawn at the margin of a card ref_w wide (a wide plate would
    otherwise get a halo sized to its width, Rev 184's border_fn scales with w)."""
    html = C.frame_shell(w, h, rar, inner, g)
    hm, hm2 = int(26 * w / 400) + 6, int(26 * ref_w / 400) + 6
    return html.replace(f"inset:-{hm}px", f"inset:-{hm2}px")


def plate(w=760, h=210, rar=None, with_badges=True):
    """A: the chip as a wide plate on the card's own face and rarity border (Rev 184 A + Rev 185 B)."""
    p, t, f, g = me()
    rar = t["rar"] if rar is None else rar
    s = w / 760
    av = int(124 * s)
    pad = int(26 * s)
    col_x = pad + av + int(30 * s)
    right_w = int(190 * s)
    tw = w - col_x - right_w - int(30 * s)
    face = C.FACE(w, h, rar, g, f)
    scrim = f'<div class="abs" style="inset:0;background:linear-gradient(90deg,rgba(0,1,10,.35) 0,rgba(0,1,10,.1) 45%,rgba(0,1,10,.5) 100%)"></div>'
    badges = "".join(badge(b, int(46 * s)) for b in p["badges"]) if with_badges else ""
    inner = (face + scrim
             + f'<div class="abs" style="left:{pad}px;top:{(h - av) // 2}px">{avatar(av, p["dom"])}</div>'
             + f'<div class="abs" style="left:{col_x}px;top:{int(22 * s)}px;width:{tw}px">'
             + f'<div style="display:flex;align-items:baseline;gap:14px"><span style="font-size:{int(30 * s)}px;line-height:1">{esc(ME)}</span>{status()}</div>'
             + f'<div style="margin-top:{int(14 * s)}px;display:flex;gap:8px;align-items:center">{icon(t["icon"], int(18 * s), g)}'
             + f'<span class="lab" style="font-size:{max(10, int(11 * s))}px;display:flex;gap:6px;align-items:center;color:#B9C0EE">{pips(rar, max(5, int(7 * s)), 4)}{RAR[rar]} &#183; {t["kind"]}</span></div>'
             + f'<div style="margin-top:{int(6 * s)}px">{C.title_block(t, tw, int(40 * s), int(24 * s))}</div></div>'
             + f'<div class="abs" style="right:{pad}px;top:{int(20 * s)}px;bottom:{int(20 * s)}px;width:{right_w - pad}px;display:flex;flex-direction:column;justify-content:space-between;align-items:flex-end">'
             + f'<div style="display:flex;gap:{int(8 * s)}px">{badges}</div>{crystals(int(22 * s))}</div>'
             + f'<div class="abs" style="right:{right_w + int(6 * s)}px;top:{int(28 * s)}px;bottom:{int(28 * s)}px;width:1px;background:rgba(230,233,255,.16)"></div>'
             + f'<button type="button" aria-label="Change your title and card" style="position:absolute;left:{col_x}px;bottom:{int(16 * s)}px;border:0;padding:0;background:none;cursor:pointer">{change_link()}</button>')
    return shell(w, h, rar, inner, g)


def plate_small(w=600, h=112, rar=None):
    """A at today's chip size (Shombith, 2026-12-09: "A but this is too big the original size it had was nice"):
    the chip's own 600 x 112, on the card's face and rarity border; the badges stay on the card itself."""
    p, t, f, g = me()
    rar = t["rar"] if rar is None else rar
    av, pad, right_w = 76, 24, 150
    col_x = pad + av + 22
    tw = w - col_x - right_w - 16
    face = C.FACE(w, h * 3, rar, g, f)
    scrim = '<div class="abs" style="inset:0;background:linear-gradient(90deg,rgba(0,1,10,.35) 0,rgba(0,1,10,.12) 45%,rgba(0,1,10,.55) 100%)"></div>'
    inner = (f'<div class="abs" style="left:0;top:{-h}px;width:{w}px;height:{h * 3}px">{face}</div>' + scrim
             + f'<div class="abs" style="left:{pad}px;top:{(h - av) // 2}px">{avatar(av, p["dom"])}</div>'
             + f'<div class="abs" style="left:{col_x}px;top:16px;width:{tw}px">'
             + f'<div style="display:flex;align-items:baseline;gap:12px"><span style="font-size:24px;line-height:1">{esc(ME)}</span>{status()}</div>'
             + f'<button type="button" aria-label="Change your title and card" style="margin-top:10px;border:0;padding:0;background:none;cursor:pointer;display:block;text-align:left;width:{tw}px;color:#E6E9FF">'
             + f'<span style="display:flex;gap:6px;align-items:center">{icon(t["icon"], 14, g)}<span class="lab" style="font-size:10px;display:flex;gap:5px;align-items:center;color:#B9C0EE">{pips(rar, 5, 3)}{RAR[rar]}</span>'
             + f'<span style="margin-left:auto">{gl("edit", 13, "#B9C0EE")}</span></span>'
             + f'<span style="display:block;margin-top:3px;{tstyle(t["fam"], C.fit(t["name"], t["fam"], tw, 26))};white-space:nowrap">{esc(t["name"])}</span></button></div>'
             + f'<div class="abs" style="right:{right_w}px;top:28px;width:1px;height:56px;background:rgba(230,233,255,.16)"></div>'
             + f'<div class="abs" style="right:20px;top:0;bottom:0;display:flex;align-items:center">{crystals(22)}</div>')
    return shell(w, h, rar, inner, g, 200)


def ribbon(w=600, h=74, rar=None):
    """C: the card's title band, hanging under today's chip."""
    p, t, f, g = me()
    rar = t["rar"] if rar is None else rar
    face = C.FACE(w, h * 3, rar, g, f)
    inner = (f'<div class="abs" style="left:0;top:{-h}px;width:{w}px;height:{h * 3}px">{face}</div>'
             + f'<div class="abs" style="left:22px;right:22px;top:0;bottom:0;display:flex;align-items:center;gap:16px">'
             + f'{icon(t["icon"], 26, g)}<div style="flex:1;min-width:0">'
             + f'<div class="lab" style="font-size:10px;display:flex;gap:6px;align-items:center;color:#B9C0EE">{pips(rar, 6, 4)}{RAR[rar]} &#183; {t["kind"]}</div>'
             + f'<div style="margin-top:4px">{C.title_block(t, w - 180, 28, 20)}</div></div>'
             + f'<span class="lab" style="font-size:11px;display:inline-flex;gap:6px;align-items:center;color:#E6E9FF">Card{gl("down", 16)}</span></div>')
    return shell(w, h, rar, inner, g, 200)


def today_chip(w=600, h=112, title_line=False):
    """Today's chip as built (section 21.1, the avatar in its Rev 127 D ring)."""
    p = CAST[ME]
    return (f'<div class="sl" style="width:{w}px;height:{h}px;box-sizing:border-box;background:#222645;padding:1px">'
            f'<div class="sl" style="height:100%;box-sizing:border-box;background:rgba(0,4,31,.86);display:flex;align-items:center;gap:22px;padding:0 30px 0 16px">'
            f'{avatar(80, p["dom"])}<div style="display:flex;flex-direction:column;gap:8px;flex:1"><span style="font-size:28px;line-height:1">{esc(ME)}</span>{status()}</div>'
            f'<span style="width:1px;height:56px;background:#222645"></span>{crystals()}</div></div>')


def corner_a():
    return at(CHIP_X, CHIP_Y, plate_small()) + up_next(CHIP_X, CHIP_Y + 112 + 36)


def corner_b():
    p = CAST[ME]
    w, h = 270, 437
    card = (f'<button type="button" aria-label="Your card: change it in Profile" style="display:block;border:0;padding:0;background:none;cursor:pointer">'
            f'{C.card_a(ME, w, h, you=False)}</button>')
    side = (f'<div class="sl" style="width:480px;height:84px;box-sizing:border-box;background:rgba(0,4,31,.86);box-shadow:inset 0 0 0 1px #222645;'
            f'display:flex;align-items:center;gap:20px;padding:0 24px">'
            f'{avatar(52, p["dom"])}<div style="display:flex;flex-direction:column;gap:6px"><span style="font-size:22px;line-height:1">{esc(ME)}</span>{status()}</div>'
            f'<span style="width:1px;height:44px;background:#222645;margin-left:auto"></span>{crystals(20)}</div>')
    return (at(CHIP_X, CHIP_Y, card) + at(CHIP_X + w + 28, CHIP_Y, side)
            + at(CHIP_X + w + 28, CHIP_Y + 100, change_link()) + up_next(CHIP_X + w + 28, CHIP_Y + 140))


def corner_c(open_=False):
    out = at(CHIP_X, CHIP_Y, today_chip()) + at(CHIP_X, CHIP_Y + 112 + 14, ribbon())
    if open_:
        out += at(CHIP_X + 100, CHIP_Y + 112 + 14 + 74 + 12, f'<div class="unfold">{C.card_a(ME, 400, 648)}</div>')
    else:
        out += up_next(CHIP_X, CHIP_Y + 112 + 14 + 74 + 44)
    return out


def corner_d():
    p = CAST[ME]
    w, h = 330, 534
    card = f'<div class="stand">{C.card_a(ME, w, h)}</div>'
    under = (f'<div class="sl" style="width:{w + 60}px;height:64px;box-sizing:border-box;background:rgba(0,4,31,.86);box-shadow:inset 0 0 0 1px #222645;'
             f'display:flex;align-items:center;gap:14px;padding:0 22px"><button type="button" aria-label="Go offline?" style="width:24px;height:24px;border:0;padding:0;cursor:pointer;background:none;display:grid;place-items:center">'
             f'<span style="display:block;width:12px;height:12px;background:#99FF80;transform:rotate(45deg);animation:lamp 2.6s ease-in-out infinite"></span></button>{status()}'
             f'<span style="margin-left:8px">{change_link()}</span>'
             f'<span style="width:1px;height:36px;background:#222645;margin-left:auto"></span>{crystals(20, False)}</div>')
    # the stand: a soft floor light under the card, the card's own glow on it
    floor = f'<div style="width:{w + 80}px;height:40px;border-radius:50%;background:radial-gradient(closest-side,{rgba(FAM[p["banner"]["fam"]]["glow"], .28)},rgba(0,0,0,0))"></div>'
    return (at(CHIP_X + 10, CHIP_Y + 6, card) + at(CHIP_X - 20, CHIP_Y + h - 6, floor)
            + at(CHIP_X, CHIP_Y + h + 40, under) + up_next(CHIP_X + w + 110, CHIP_Y))


# ------------------------------------------------------------------------------------------------ boards
OPTS = {
    "A": ("Title plate (picked, at today's chip size)", corner_a,
          "The chip becomes a wide plate on the card's own face and rarity border: avatar, name, the banner title in its type, badges and crystals."),
    "B": ("Mini card", corner_b,
          "The whole card, small and upright, in the corner; a slim chip beside it keeps the avatar, Online and crystals."),
    "C": ("Ribbon", corner_c,
          "Today's chip kept; the card's title band hangs under it. Tap Card and the full card unfolds over the cell."),
    "D": ("Showcase", corner_d,
          "The card large, turned a little in 3D like a card on a stand, its light on the floor; Up next moves beside it."),
}


def option(key):
    name, fn, line = OPTS[key]
    write(f"R{R}{key}.dc.html", f"Rev {R} {key} - {name}: {line}", home(fn(), f"Rev {R} {key} &#183; {name}"))


def compare():
    b = [sea(1920, 1080, None)]
    b.append(lab(72, 48, f"Rev {R} &#183; the Home pilot chip with the title card"))
    b.append(txt(72, 72, "The top-left corner only, at the size it is drawn on each board. Kestrel's banner title is drawn at each rarity under A.", 17, "#B9C0EE", 1500))
    b.append(lab(72, 130, "Today (section 21.1)", "#E6E9FF", 14))
    b.append(at(72, 160, today_chip()))
    b.append(lab(72, 300, "A Title plate (picked), at today's chip size, at the four rarities", "#E6E9FF", 14))
    for r in range(4):
        x, y = 90 + (r % 2) * 640, 380 + (r // 2) * 200
        b.append(lab(x, y - 40, RAR[r], "#8D95C8", 12))
        b.append(at(x, y, plate_small(rar=r)))
    cx = 1380
    b.append(lab(cx, 130, "C Ribbon, at rest and unfolded", "#E6E9FF", 14))
    b.append(at(cx, 160, f'<div style="transform:scale(.6);transform-origin:0 0">{today_chip()}<div style="height:14px"></div>{ribbon()}</div>'))
    b.append(at(cx + 20, 330, C.card_a(ME, 200, 324)))
    b.append(lab(cx + 250, 340, "Pressing the ribbon unfolds the full card in place; pressing again, or anywhere else, folds it.", "#8D95C8", 12, "width:270px;line-height:1.6;text-transform:none;letter-spacing:.04em"))
    b.append(lab(cx + 250, 480, "In every option the avatar and name open Profile, the lamp asks to go offline, and the title or Change opens Profile &gt; Customize.", "#8D95C8", 12, "width:270px;line-height:1.6;text-transform:none;letter-spacing:.04em"))
    b.append(lab(72, 830, "Notes", "#E6E9FF", 14))
    notes = ["Asked: &#8220;rework the profile card in the main menu home the top left to add the title cards there as another way&#8221;.",
             "Every option draws the finished card (A Standard, Nocturne rarity, Depth ground) and keeps the rest of Home as built.",
             "A picked (Shombith, 2026-12-09: &#8220;A but this is too big the original size it had was nice&#8221;): redrawn at today's 600 x 112; the badges stay on the card itself.",
             "B and D show the whole card, pilot art and trackers included, at the cost of the corner's space; C keeps today's chip and adds the least."]
    b.append(at(72, 858, "".join(f'<p class="bd" style="margin:0 0 6px;font-size:15px;width:1760px">{n}</p>' for n in notes)))
    write(f"R{R}Compare.dc.html", f"Rev {R} - Compare: today's chip, A at four rarities, C at rest and unfolded, and notes", "".join(b))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    compare()
    for k in OPTS:
        option(k)
