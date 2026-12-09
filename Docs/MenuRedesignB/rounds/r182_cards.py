#!/usr/bin/env python3
"""Rev 182 - the banner card, redrawn (Shombith, 2026-12-09: "I do not like the card designs yet I want different
variations the texts variations are cool. Confirm me the card design first and then start creating the new screens
with the card").

Four new card designs. Each keeps the title text styles he liked (one per family, r174_titles.tstyle) and the rarity
told without colour (frame lines and pips, the reward cards' language). Reuses the Rev 174-179 kit (r174_titles.py).

    python3 r182_cards.py <out project dir>
"""
import os
import sys

OUT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.argv = [sys.argv[0], OUT]
import r174_titles as K  # noqa: E402  (the kit; its own run list is behind __main__)

from r174_titles import (AVA, CAST, DOM, FAM, FRAME, HULL, RAR, T, at, badge, esc, heading, icon, lab, motif,  # noqa: E402
                         notes_board, pips, rgba, sea, tstyle, txt, write)

EM = {"Plate": .9, "Slant": .66, "Stamp": .74, "Outline": .84, "Spaced": 1.0, "Soft": .64}

# Three trackers per pilot (Apex's banner trackers): the numbers the profile already keeps or TITLE_DATA would.
TRACK = {
    "Kestrel": [("Jousts won", "1,032"), ("MVP", "88"), ("Best streak", "9")],
    "Marlo": [("Long Drifter", "112"), ("Hours", "74"), ("Wins", "406")],
    "Vey": [("Crystals", "25,840"), ("Manta games", "268"), ("MVP", "31")],
    "Orin": [("Hours", "512"), ("Matches", "2,210"), ("Scenic Route", "64")],
    "Sable": [("Prisms stolen", "1,486"), ("Mender", "58"), ("Wins", "322")],
    "Tamsin": [("MVP", "104"), ("Wins", "690"), ("Best streak", "7")],
}
ORDER = ["Kestrel", "Marlo", "Vey", "Orin", "Sable", "Tamsin"]


def fit(text, fam, width, cap):
    """The biggest size, up to cap, at which text in its family's style fits width."""
    return int(max(6, min(cap, width / (max(4, len(text)) * EM[FAM[fam]["text"]]))))


def title_block(t, width, cap, floor):
    """The title in its family's type: one line, or two when one line would fall under floor px."""
    one = fit(t["name"], t["fam"], width, cap)
    words = t["name"].split()
    if one >= floor or len(words) < 2:
        return f'<div style="{tstyle(t["fam"], one)}">{esc(t["name"])}</div>'
    cut = max(range(1, len(words)), key=lambda i: -abs(len(" ".join(words[:i])) - len(" ".join(words[i:]))))
    lines = [" ".join(words[:cut]), " ".join(words[cut:])]
    size = min(fit(ln, t["fam"], width, cap) for ln in lines)
    return "".join(f'<div style="{tstyle(t["fam"], size)};line-height:1.02">{esc(ln)}</div>' for ln in lines)


FACE = None  # Rev 184: the card's face by rarity, (w, h, rar, glow, family) -> html; None = the family's ground
BORDER = None  # Rev 183: a rarity border effect, (w, h, rar, glow) -> (behind, in front); None = the Rev 173 frames


def frame_shell(w, h, rar, inner, g, glow=True):
    """The rarity frame (reward cards' frames) round a clipped inner layer."""
    if BORDER:
        back, front = BORDER(w, h, rar, g)
        return (f'<div style="position:relative;width:{w}px;height:{h}px;flex:none">{back}'
                f'<div class="abs sls" style="inset:0;overflow:hidden;background:#00041F">{inner}</div>{front}</div>')
    filt = f"filter:drop-shadow(0 0 {max(6, int(w * .045))}px {rgba(g, .45)})" if glow else ""
    return (f'<div style="position:relative;width:{w}px;height:{h}px;flex:none;{filt}">{FRAME[rar]()}'
            f'<div class="abs sls" style="inset:2px;overflow:hidden">{inner}</div>'
            + ('<div class="abs sls" style="inset:2px;overflow:hidden;pointer-events:none"><div class="sheen"></div></div>' if rar == 3 else "")
            + '</div>')


def who(name, title=None):
    p = CAST[name]
    t = title or p["banner"]
    return p, t, FAM[t["fam"]], FAM[t["fam"]]["glow"]


# ------------------------------------------------------------------------------------------------ A: Standard
def card_a(name, w=400, h=648, rar=None, title=None, you=False, track=None):
    """Card A, Standard (picked by Shombith, 2026-12-09). title: a match title in place of the banner (scoreboard);
    track: the three trackers in place of the pilot's own."""
    p, t, f, g = who(name, title)
    rar = t["rar"] if rar is None else rar
    small = w < 170
    pad = max(8, int(w * .055))
    hz = int(h * (.62 if small else .6))
    tw = w - 2 * pad
    tsize = fit(t["name"], t["fam"], tw, int(w * .11))
    ic = max(14, int(w * .075))
    bs = max(16, int(w * .11))
    trk = "".join(f'<div style="flex:1;min-width:0"><div class="lab ell" style="font-size:{max(8, int(w * .028))}px">{esc(k)}</div>'
                  f'<div class="num" style="font-size:{max(11, int(w * .06))}px;line-height:1.2">{v}</div></div>' for k, v in (track or TRACK[name]))
    face = FACE(w, h, rar, g, f) if FACE else (
        f'<div class="abs" style="inset:0;background:linear-gradient(180deg,{rgba(g, .34)} 0,#0B1036 {int(hz / h * 100)}%,#00041F 100%)"></div>'
        f'<div class="abs" style="left:0;top:0;width:{w}px;height:{hz}px;overflow:hidden">{motif(f["motif"], w, hz, g, .32)}</div>')
    inner = (
        face +
        f'<div class="abs" style="right:{-int(w * .06)}px;top:{int(h * .12)}px;width:{int(w * .62)}px;opacity:.55"><img class="hull" src="{HULL[p["fav"]]}" alt="{p["fav"]}" style="--g:{rgba(g, .5)}"></div>'
        f'<div class="abs" style="left:0;right:0;top:{hz - 1}px;height:2px;background:linear-gradient(90deg,transparent,{g},transparent)"></div>'
        f'<div class="abs" style="left:0;right:0;top:{int(h * .1)}px;height:{hz - int(h * .1)}px;display:flex;justify-content:center">'
        f'<img src="{AVA[p["ava"]]}" alt="{p["ava"]}" style="height:100%;width:auto;display:block;filter:drop-shadow(0 8px 14px rgba(0,0,0,.6))"></div>'
        f'<div class="abs" style="left:{pad}px;top:{pad}px;right:{pad}px;display:flex;justify-content:space-between;align-items:flex-start">'
        f'<div><div class="lab" style="font-size:{max(8, int(w * .03))}px;color:#E6E9FF;display:flex;gap:6px;align-items:center"><span class="dia" style="width:{max(5, int(w * .018))}px;height:{max(5, int(w * .018))}px;background:{DOM[p["dom"]]}"></span>{p["dom"]}</div>'
        f'<div style="font-size:{max(12, int(w * .08))}px;line-height:1.1;margin-top:2px;display:flex;gap:8px;align-items:center">{esc(name)}{'<span class="you">You</span>' if you and not small else ""}</div></div>'
        f'<div style="display:flex;flex-direction:column;gap:{max(3, int(w * .015))}px">{"" if small else "".join(badge(b, bs) for b in p["badges"])}</div></div>'
        f'<div class="abs" style="left:{pad}px;right:{pad}px;top:{hz + int(h * .035)}px">'
        f'<div style="display:flex;gap:{max(5, int(w * .02))}px;align-items:center">{"" if small else icon(t["icon"], ic, g)}'
        f'<span class="lab" style="font-size:{max(8, int(w * .028))}px;display:flex;gap:6px;align-items:center">{pips(rar, max(5, int(w * .018)), 4)}{"" if small else RAR[rar] + " &#183; " + t["kind"]}</span></div>'
        f'<div style="margin-top:{max(4, int(h * .015))}px">{title_block(t, tw, int(w * .11), int(w * .075))}</div></div>'
        + ("" if small else f'<div class="abs" style="left:{pad}px;right:{pad}px;bottom:{pad}px;display:flex;gap:{max(6, int(w * .03))}px;padding-top:{max(5, int(h * .014))}px;box-shadow:inset 0 1px 0 #434C89">{trk}</div>')
    )
    return frame_shell(w, h, rar, inner, g)


# ------------------------------------------------------------------------------------------------ B: Cover
def card_b(name, w=400, h=648, rar=None):
    p, t, f, g = who(name)
    rar = t["rar"] if rar is None else rar
    pad = max(10, int(w * .055))
    words = t["name"].split()
    lines = words if len(words) <= 3 else [" ".join(words[i:i + 2]) for i in range(0, len(words), 2)]
    small = w < 170
    tw = w - 2 * pad
    size = min(fit(ln, t["fam"], tw, int(w * .3)) for ln in lines)
    stack = "".join(f'<div style="{tstyle(t["fam"], size)};line-height:.98">{esc(ln)}</div>' for ln in lines)
    bs = max(14, int(w * .1))
    inner = (
        f'<div class="abs" style="inset:0;background:radial-gradient(120% 70% at 50% 100%,{rgba(g, .38)} 0,#0B1036 55%,#00041F 100%)"></div>'
        f'<div class="abs" style="inset:0;overflow:hidden">{motif(f["motif"], w, h, g, .16)}</div>'
        f'<div class="abs" style="left:{pad}px;right:{pad}px;top:{int(h * .1)}px">{stack}</div>'
        f'<div class="abs" style="left:0;right:0;top:{int(h * .22)}px;bottom:0;display:flex;justify-content:center">'
        f'<img src="{AVA[p["ava"]]}" alt="{p["ava"]}" style="height:100%;width:auto;display:block;filter:drop-shadow(0 0 18px rgba(0,4,31,.9))"></div>'
        f'<div class="abs" style="left:0;right:0;bottom:0;height:{int(h * .32)}px;background:linear-gradient(180deg,rgba(0,4,31,0),rgba(0,4,31,.96) 62%)"></div>'
        f'<div class="abs" style="left:{pad}px;right:{pad}px;top:{pad}px;display:flex;justify-content:space-between;align-items:center">'
        f'<span class="lab" style="font-size:{max(8, int(w * .028))}px;display:flex;gap:6px;align-items:center">{pips(rar, max(5, int(w * .018)), 4)}{RAR[rar]}</span>'
        f'<span class="lab" style="font-size:{max(8, int(w * .028))}px">{"" if small else t["kind"]}</span></div>'
        f'<div class="abs" style="left:{pad}px;right:{pad}px;bottom:{pad}px;display:flex;justify-content:space-between;align-items:flex-end;gap:8px">'
        f'<div style="min-width:0"><div style="font-size:{max(12, int(w * .085))}px;line-height:1.1">{esc(name)}</div>'
        f'<div class="lab" style="font-size:{max(8, int(w * .028))}px;color:#B9C0EE;display:flex;gap:6px;align-items:center;margin-top:3px"><span class="dia" style="width:{max(5, int(w * .018))}px;height:{max(5, int(w * .018))}px;background:{DOM[p["dom"]]}"></span>{p["dom"]} &#183; {p["fav"]}</div></div>'
        f'<div style="display:flex;gap:{max(3, int(w * .015))}px">{"" if small else "".join(badge(b, bs) for b in p["badges"])}</div></div>'
    )
    return frame_shell(w, h, rar, inner, g)


# ------------------------------------------------------------------------------------------------ C: ID plate
def card_c(name, w=640, h=360, rar=None):
    p, t, f, g = who(name)
    rar = t["rar"] if rar is None else rar
    pad = max(10, int(h * .07))
    win = int(w * .38)
    sk = int(h * .16)
    tx = win + pad
    tw = w - tx - pad
    tsize = fit(t["name"], t["fam"], tw, int(h * .15))
    bs = max(14, int(h * .15))
    small = w < 260
    tsize = fit(t["name"], t["fam"], tw, int(h * .15))
    inner = (
        f'<div class="abs" style="inset:0;background:linear-gradient(90deg,#0B1036 0,#00041F 70%)"></div>'
        f'<div class="abs" style="inset:0;overflow:hidden;opacity:.6">{motif(f["motif"], w, h, g, .18)}</div>'
        f'<div class="abs" style="right:{-int(w * .04)}px;bottom:{-int(h * .06)}px;width:{int(w * .36)}px;opacity:.35"><img class="hull" src="{HULL[p["fav"]]}" alt="{p["fav"]}" style="--g:{rgba(g, .4)}"></div>'
        f'<div class="abs" style="left:0;top:0;width:{win}px;height:{h}px;clip-path:polygon(0 0,100% 0,calc(100% - {sk}px) 100%,0 100%);'
        f'background:linear-gradient(180deg,{rgba(g, .45)},{rgba(g, .08)});overflow:hidden">{motif(f["motif"], win, h, g, .4)}'
        f'<img src="{AVA[p["ava"]]}" alt="{p["ava"]}" style="position:absolute;left:50%;top:{int(h * .06)}px;height:{int(h * 1.55)}px;transform:translateX(-56%);filter:drop-shadow(0 8px 14px rgba(0,0,0,.6))"></div>'
        f'<div class="abs" style="left:{win - sk // 2}px;top:0;width:2px;height:{h}px;background:{g};transform:skewX({-(sk / h) * 57.3:.1f}deg);transform-origin:top;opacity:.8"></div>'
        f'<div class="abs" style="left:{tx}px;right:{pad}px;top:{pad}px">'
        f'<div class="lab" style="font-size:{max(8, int(h * .045))}px;color:#E6E9FF;display:flex;gap:6px;align-items:center"><span class="dia" style="width:{max(5, int(h * .028))}px;height:{max(5, int(h * .028))}px;background:{DOM[p["dom"]]}"></span>{p["dom"]} &#183; {p["fav"]}</div>'
        f'<div style="font-size:{max(12, int(h * .13))}px;line-height:1.1;margin-top:3px">{esc(name)}</div></div>'
        f'<div class="abs" style="left:{tx}px;right:{pad}px;top:{int(h * .42)}px">'
        f'<div class="lab" style="font-size:{max(8, int(h * .042))}px;display:flex;gap:6px;align-items:center">{icon(t["icon"], max(10, int(h * .07)), g)}{pips(rar, max(5, int(h * .028)), 4)}{RAR[rar]} &#183; {t["kind"]}</div>'
        f'<div style="margin-top:{max(3, int(h * .02))}px">{title_block(t, tw, int(h * .13), int(h * .1))}</div></div>'
        f'<div class="abs" style="left:{tx}px;bottom:{pad}px;display:flex;gap:{max(4, int(h * .025))}px">{"" if small else "".join(badge(b, bs) for b in p["badges"])}</div>'
    )
    return frame_shell(w, h, rar, inner, g)


# ------------------------------------------------------------------------------------------------ D: Vessel first
def card_d(name, w=400, h=648, rar=None):
    p, t, f, g = who(name)
    rar = t["rar"] if rar is None else rar
    pad = max(10, int(w * .055))
    tw = w - 2 * pad
    small = w < 170
    med = int(w * .3)
    bs = max(14, int(w * .1))
    inner = (
        f'<div class="abs" style="inset:0;background:linear-gradient(180deg,#00041F 0,#0B1036 30%,{rgba(g, .3)} 62%,#00041F 100%)"></div>'
        f'<div class="abs" style="inset:0;overflow:hidden">{motif(f["motif"], w, h, g, .26)}</div>'
        f'<div class="abs" style="left:{-int(w * .12)}px;top:{int(h * .2)}px;width:{int(w * 1.24)}px;transform:rotate(-9deg)"><img class="hull" src="{HULL[p["fav"]]}" alt="{p["fav"]}" style="--g:{rgba(g, .8)}"></div>'
        f'<div class="abs" style="left:{pad}px;right:{pad}px;top:{pad}px">'
        f'<span class="lab" style="font-size:{max(8, int(w * .028))}px;display:flex;gap:6px;align-items:center">{"" if small else icon(t["icon"], max(10, int(w * .045)), g)}{pips(rar, max(5, int(w * .018)), 4)}{"" if small else RAR[rar] + " &#183; " + t["kind"]}</span>'
        f'<div style="margin-top:{max(3, int(h * .012))}px">{title_block(t, tw, int(w * .1), int(w * .075))}</div></div>'
        f'<div class="abs lab" style="right:{pad}px;top:{int(h * .62)}px;font-size:{max(8, int(w * .028))}px;color:#B9C0EE">{p["fav"]}</div>'
        f'<div class="abs" style="left:0;right:0;bottom:0;height:{int(h * .25)}px;background:linear-gradient(180deg,rgba(0,4,31,0),rgba(0,4,31,.95) 45%)"></div>'
        f'<div class="abs" style="left:{pad}px;right:{pad}px;bottom:{pad}px;display:flex;align-items:center;gap:{max(6, int(w * .03))}px">'
        f'<div style="width:{med}px;height:{med}px;flex:none;border-radius:50%;overflow:hidden;background:{rgba(g, .22)};box-shadow:inset 0 0 0 {max(1, int(w * .005))}px {g}">'
        f'<img src="{AVA[p["ava"]]}" alt="{p["ava"]}" style="display:block;height:{int(med * 2.6)}px;margin:{int(med * .08)}px 0 0 50%;transform:translateX(-50%)"></div>'
        f'<div style="flex:1;min-width:0"><div style="font-size:{max(12, int(w * .075))}px;line-height:1.1" class="ell">{esc(name)}</div>'
        f'<div class="lab" style="font-size:{max(8, int(w * .028))}px;color:#B9C0EE;display:flex;gap:6px;align-items:center;margin-top:3px"><span class="dia" style="width:{max(5, int(w * .018))}px;height:{max(5, int(w * .018))}px;background:{DOM[p["dom"]]}"></span>{p["dom"]}</div>'
        f'<div style="display:flex;gap:{max(3, int(w * .015))}px;margin-top:{max(3, int(w * .015))}px">{"" if small else "".join(badge(b, bs) for b in p["badges"])}</div></div></div>'
    )
    return frame_shell(w, h, rar, inner, g)


CARDS = {"A": card_a, "B": card_b, "C": card_c, "D": card_d}
TALL = {"A": True, "B": True, "C": False, "D": True}


def option_board(key, title, line, short):
    fn = CARDS[key]
    b = [sea(), heading(f"Rev 182 {key}", short, line)]
    if TALL[key]:
        b.append(lab(72, 222, "Kestrel's card &#183; profile size"))
        b.append(at(72, 252, fn("Kestrel", 400, 648)))
        b.append(lab(560, 222, "Six families: each banner title brings its theme"))
        for i, n in enumerate(ORDER):
            b.append(at(560 + i * 218, 252, fn(n, 196, 318)))
        b.append(lab(560, 612, "Four rarities: the same card, told by frame and pips"))
        for r in range(4):
            b.append(at(560 + r * 218, 642, fn("Marlo", 196, 318, rar=r)))
        b.append(lab(1456, 612, "Match intro and lists"))
        b.append(at(1456, 642, fn("Vey", 150, 243)))
        b.append(at(1626, 642, fn("Orin", 110, 178)))
        b.append(txt(1456, 900, "At 150 and 110 px wide: the size of a 6-pilot match intro and a friends row.", 14, "#8D95C8", 390))
    else:
        b.append(lab(72, 222, "Kestrel's card &#183; profile size"))
        b.append(at(72, 252, fn("Kestrel", 640, 360)))
        b.append(lab(780, 222, "Six families: each banner title brings its theme"))
        for i, n in enumerate(ORDER):
            b.append(at(780 + (i % 3) * 362, 252 + (i // 3) * 214, fn(n, 340, 191)))
        b.append(lab(72, 690, "Four rarities: the same card, told by frame and pips"))
        for r in range(4):
            b.append(at(72 + r * 300, 720, fn("Marlo", 280, 158, rar=r)))
        b.append(lab(1300, 690, "Match intro and lists"))
        b.append(at(1300, 720, fn("Vey", 300, 169)))
        b.append(at(1300, 910, fn("Orin", 200, 112)))
        b.append(txt(1520, 912, "At 300 and 200 px wide: a match intro row and a friends row.", 14, "#8D95C8", 330))
    write(f"R182{key}.dc.html", f"Rev 182 {key} - {title}", "".join(b))


def compare():
    b = [sea(), heading("Rev 182", "The banner card, four ways", "The same pilot and banner title (Kestrel, Master Squirrel Jouster, Legendary) on each card. The title text styles stay as you liked them; the card around them is new.")]
    names = {"A": "A Standard (recommended)", "B": "B Cover", "C": "C ID plate", "D": "D Vessel first"}
    for i, k in enumerate("ABCD"):
        x = 72 + i * 452
        b.append(lab(x, 230, names[k], "#E6E9FF", 15))
        if TALL[k]:
            b.append(at(x, 266, CARDS[k]("Kestrel", 360, 583)))
            b.append(at(x, 880, CARDS[k]("Tamsin", 110, 178)))
            b.append(at(x + 126, 880, CARDS[k]("Sable", 110, 178, rar=0)))
        else:
            b.append(at(x, 266, CARDS[k]("Kestrel", 420, 236)))
            b.append(at(x, 530, CARDS[k]("Tamsin", 420, 236)))
            b.append(at(x, 880, CARDS[k]("Sable", 220, 124, rar=0)))
    b.append(txt(1700, 900, "Small: Tamsin (Victory, Epic) and Sable (Builder, Common).", 14, "#8D95C8", 200))
    write("R182Compare.dc.html", "Rev 182 - the four cards side by side, big and small", "".join(b))


def notes():
    notes_board("R182Notes.dc.html", "Rev 182 - notes: what each card keeps, sizes, what to confirm", [
        ("Asked", ["“I do not like the card designs yet I want different variations the texts variations are cool. Confirm me the card design first and then start creating the new screens with the card.”",
                   "So this round is the card alone. The five screens (customise, match intro, scoreboards, profile in friends and factions, rewards) are redrawn with the card you confirm."]),
        ("Kept on every card", ["The six title text styles (Plate, Slant, Stamp, Outline, Spaced, Soft) and the family themes.",
                                "Rarity told without colour: frame lines and four pips, an outer ring and a slow sheen at Legendary. No boxed title plate any more: the title is set straight on the card.",
                                "The pilot, the favourite vessel, the domain, the two badges."]),
        ("The four", ["A Standard (recommended): tall like an Apex banner. The pilot stands on a horizon line, the title sits under it in its own type, and three trackers sit at the foot. It reads at every size and holds the most.",
                      "B Cover: the title is the art, in giant type behind the pilot. The loudest; long titles break onto two lines.",
                      "C ID plate: landscape. It fits a friends row or a scoreboard line best, and is weakest as a tall intro card.",
                      "D Vessel first: the hull is the picture and the pilot a medallion. Best for players who care about their vessel; the title has least room."]),
        ("To confirm", ["Pick one (or one with a change). The trackers on A are three stats the player chooses, as Apex does; drawn here from the profile's numbers.",
                        "Then the five screens are drawn with that card, and the rewards screen adds the generic rewards (welcome, FTUE complete, 5 matches in one session)."]),
    ])


if __name__ == "__main__":
    compare()
    option_board("A", "Standard: a tall banner, the pilot on a horizon, the title in its own type, three trackers (recommended)",
                 "Like an Apex banner: name and badges at the top, the pilot over the theme, the title set under the horizon, three trackers at the foot.", "A Standard (recommended)")
    option_board("B", "Cover: the title in giant type behind the pilot",
                 "The banner title is the art, like a magazine cover. The pilot stands in front of it; name, domain, vessel and badges along the foot.", "B Cover")
    option_board("C", "ID plate: a landscape card, the pilot's window on the left, the title on the right",
                 "Wide, so it lies in a friends row, a scoreboard line or a match intro row. The favourite vessel is a faint watermark.", "C ID plate")
    option_board("D", "Vessel first: the favourite hull fills the card, the pilot in a medallion",
                 "The vessel is the picture, angled across the theme. The title sits at the top; the pilot, domain and badges at the foot.", "D Vessel first")
    notes()
