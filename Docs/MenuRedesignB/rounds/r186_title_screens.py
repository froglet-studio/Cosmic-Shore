#!/usr/bin/env python3
"""Rev 186 - the five title screens redrawn with card A Standard (Shombith picked A on Rev 182, 2026-12-09), with the finished rarity card
(Rev 184 A for the rarity as a colour set, Rev 185 B Depth for the ground; Shombith, 2026-12-09: "B lets go").

He asked (2026-12-09): "Confirm me the card design first and then start creating the new screens with the card
1. Profile card customisation screen 2. Match intro screen 3. SCoreboards 4. Profile how it is shown in friends or
factions tab 5. Rewards. So there should be generic rewards as well like welcome rewards like welcome to the game,
completing ftue, playing 5 matches in a single session common rewards like this. Everytime a reward is given it is
given in app shell using the rewards UI."

One board per screen (the layouts of the A options recommended on Rev 175-179, rebuilt round the new card), plus the
generic rewards and notes. Reuses the r174 kit and r182's card_a.

    python3 r183_title_screens.py <out project dir>
"""
import os
import sys

OUT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.argv = [sys.argv[0], OUT]
import r182_cards as C  # noqa: E402

from r174_titles import (ART, AVA, CAST, DOM, FAM, FRAME, HULL, OMNI, RAR, SKIM, TEAMS, T, at, badge, esc, heading,  # noqa: E402
                         icon, lab, nav, notes_board, ORD, pips, profile_head, rgba, sea, tstyle, txt, write)

import r183_borders as BD  # noqa: E402
import r185_grounds as G  # noqa: E402  (the finished card: Rev 184 A Nocturne rarity, Rev 185 B Depth ground)

G.use(os.environ.get("GROUND", "B"))
write = BD.write_fx  # noqa: F811  (the border effects' keyframes ride in each board's style)
card = C.card_a
R = 186


def title_row(t, w=420, sel=False, note=""):
    """A title as a list row: badge, the name in its own type, rarity in words and pips."""
    f = FAM[t["fam"]]
    size = C.fit(t["name"], t["fam"], w - 200, 22)
    ring = "box-shadow:inset 0 0 0 2px #00D4FF" if sel else "box-shadow:inset 0 0 0 1px #262E66"
    return (f'<div class="sls" style="position:relative;width:{w}px;height:64px;box-sizing:border-box;background:rgba(0,4,31,.82);{ring};'
            f'display:flex;align-items:center;gap:14px;padding:0 14px">{badge(t, 44)}'
            f'<div style="flex:1;min-width:0"><div style="{tstyle(t["fam"], size)}">{esc(t["name"])}</div>'
            f'<div class="lab" style="font-size:11px;margin-top:5px;display:flex;gap:8px;align-items:center">{pips(t["rar"], 6, 3)}{RAR[t["rar"]]} &#183; {t["kind"]}</div></div>'
            f'<span class="sm" style="font-size:12px">{note}</span></div>')


# ------------------------------------------------------------------------------------------------ 1 Customize
OWNED = [T("Master Squirrel Jouster"), T("Expert Jouster"), T("Champion"), T("Contender"), T("Drifter"), T("Long Drifter", 1),
         T("MVP", 2), T("Jouster", 1), T("Crystal Magpie"), T("Prism Breaker"), T("Long Hauler"), T("First Flight")]


def slot(label, inner, sel=False, w=620, h=84):
    ring = "box-shadow:inset 0 0 0 2px #00D4FF" if sel else "box-shadow:inset 0 0 0 1px #434C89"
    return (f'<div class="sls" style="width:{w}px;height:{h}px;box-sizing:border-box;background:rgba(0,4,31,.88);{ring};display:flex;align-items:center;gap:18px;padding:0 20px">'
            f'<span class="lab" style="width:120px;flex:none">{label}</span>{inner}<span class="lab" style="margin-left:auto">Change</span></div>')


def b_custom():
    b = [sea(), profile_head("Customize")]
    b.append(at(90, 260, card("Kestrel", 400, 648, you=True)))
    b.append(lab(72, 1000, "This is what Friends, your faction and the match intro see"))
    x = 580
    t = T("Master Squirrel Jouster")
    b.append(at(x, 220, slot("Banner title", f'<span style="{tstyle(t["fam"], 22)}">{esc(t["name"])}</span>', True)))
    b.append(at(x, 316, slot("Badges", badge(T("Champion"), 52) + badge(T("Long Drifter", 1), 52) + '<span class="sm">Champion, Long Drifter</span>')))
    sw = "".join(f'<span style="width:28px;height:28px;flex:none;background:{rgba(FAM[f]["glow"], .25)};box-shadow:inset 0 0 0 {"2px #E6E9FF" if f == "combat" else "1px " + FAM[f]["glow"]}"></span>' for f in FAM)
    b.append(at(x, 412, slot("Theme", f'<span style="font-size:19px;width:110px">Lance</span><span class="row" style="gap:8px">{sw}</span>')))
    b.append(at(x, 508, slot("Pilot, vessel", '<span style="font-size:19px">Delmira &#160;&#183;&#160; Squirrel</span>')))
    trk = "".join(f'<span class="sls" style="padding:8px 12px;box-shadow:inset 0 0 0 1px #434C89"><span class="lab" style="font-size:11px">{k}</span> <span class="num" style="font-size:16px;margin-left:6px">{v}</span></span>'
                  for k, v in C.TRACK["Kestrel"])
    b.append(at(x, 604, slot("Trackers", f'<span class="row" style="gap:8px">{trk}</span>', h=84)))
    b.append(txt(x, 712, "Three numbers at the foot of the card, picked from your record: jousts won, MVPs, best streak, hours, wins, any ladder's count.", 15, "#8D95C8", 620))
    b.append(at(x, 960, '<div class="row" style="gap:16px"><button class="btn def" type="button"><span class="kc">X</span>Reset</button>'
                        '<button class="btn cta" type="button" style="width:260px"><span class="kc">A</span>Save</button></div>'))
    # owned titles, by rarity
    rx = 1300
    chips = "".join(f'<span class="lab{" w" if i == 0 else ""}" style="padding:8px 12px;box-shadow:inset 0 0 0 1px {"#E6E9FF" if i == 0 else "#434C89"};font-size:12px">{c}</span>'
                    for i, c in enumerate(["All 12", "Common 7", "Rare 3", "Epic 2", "Legendary 1"]))
    b.append(at(rx, 220, f'<div class="lab w" style="font-size:15px">Your titles</div><div class="sm" style="margin-top:4px">12 of 157 earned &#160;&#183;&#160; press one to set it as the banner</div>'
                         f'<div class="row" style="gap:8px;margin-top:14px">{chips}</div>'))
    order = sorted(OWNED, key=lambda t: -t["rar"])
    for i, tt in enumerate(order[:10]):
        b.append(at(rx, 330 + i * 72, title_row(tt, 548, sel=(tt["name"] == "Master Squirrel Jouster"), note="On the card" if tt["name"] == "Master Squirrel Jouster" else "")))
    write(f"R{R}Custom.dc.html", f"Rev {R} - 1 Profile, Customize: the card, its slots and your titles", "".join(b))


# ------------------------------------------------------------------------------------------------ 2 Match intro
def b_intro():
    b = [sea(img=ART["Regatta"], op=.45),
         lab(72, 54, "Arena &#160;&#183;&#160; Regatta &#160;&#183;&#160; Jade v Ruby &#160;&#183;&#160; 3 v 3"),
         '<div class="abs" style="left:72px;top:76px;font-size:44px;line-height:1">The pilots</div>',
         at(1600, 60, '<div class="row" style="gap:14px"><span class="lab">Launching in</span><span class="num" style="font-size:40px">5</span></div>')]
    x = 72
    for k, (team, dom) in enumerate([(TEAMS[0], "Jade"), (TEAMS[1], "Ruby")]):
        b.append(at(x, 168, f'<div class="lab" style="color:{DOM[dom]};font-size:15px">{dom}</div><div style="height:2px;width:{3 * 286 - 42}px;background:{DOM[dom]};margin-top:8px"></div>'))
        for i, n in enumerate(team):
            d = 0.15 * (i + 3 * k)
            b.append(f'<div class="abs rise" style="left:{x + i * 286}px;top:236px;animation-delay:{d:.2f}s">{card(n, 244, 395, you=(n == "Kestrel"))}</div>')
        x += 3 * 286 + 52
    b.append(txt(72, 720, "Each card rises in turn, Jade first, one beat each, and the line holds for the countdown. Every pilot's card is their own: banner title, theme, badges and three trackers.", 17, "#8D95C8", 1300))
    b.append(at(72, 790, '<div class="row" style="gap:16px"><span class="lab">Hold</span><span class="kc" style="color:#747BAD">A</span><span class="sm">to skip</span></div>'))
    # the AI seat
    b.append(lab(72, 870, "An AI pilot's card: the same card, its title from the AI's own pilot, no trackers"))
    b.append(at(72, 902, '<div class="row" style="gap:14px"><span class="lab" style="padding:6px 10px;box-shadow:inset 0 0 0 1px #434C89">AI</span><span class="sm">Shown with an AI tag beside the name; AI titles are on screen only and never saved.</span></div>'))
    write(f"R{R}Intro.dc.html", f"Rev {R} - 2 Match intro: every pilot's card, Regatta 3 v 3", "".join(b))


# ------------------------------------------------------------------------------------------------ 3 Scoreboard
def b_score():
    b = [sea(img=ART["Skim Race"], op=.45), lab(72, 54, "Arcade &#160;&#183;&#160; Skim Race"),
         '<div class="abs rise" style="left:72px;top:76px;font-size:56px;line-height:1;color:#00D4FF">Kestrel wins</div>',
         txt(72, 146, "Every pilot leaves with a title: the card turns to show this match's title in place of the banner, with what earned it.", 18, "#B9C0EE", 1200)]
    counts = {"MVP": (2, "88th time: Epic"), "Long Drifter": (1, "12th time: Rare"), "Jouster": (1, "31st time: Rare"), "Scenic Route": (0, "First time")}
    track = {"Kestrel": [("Time", "2:41.07"), ("Crystals", "14"), ("Jousts", "5")], "Marlo": [("Time", "2:48.90"), ("Crystals", "11"), ("Drift", "6.9 s")],
             "Vey": [("Time", "2:55.13"), ("Crystals", "9"), ("Jousts", "7")], "Orin": [("Time", "3:04.62"), ("Crystals", "6"), ("Jousts", "0")]}
    x = 72
    for r in SKIM:
        w = 400 if r["rank"] == 1 else 340
        h = int(w * 1.62)
        y = 230 if r["rank"] == 1 else 230 + (648 - h)
        rar, why2 = counts[r["title"]]
        tt = T(r["title"], rar)
        p = CAST[r["n"]]
        b.append(at(x, y - 44, f'<div class="row" style="gap:14px"><span class="lab" style="font-size:16px;color:{DOM[p["dom"]]}">{ORD[r["rank"]]}</span>'
                               f'<span class="num" style="font-size:{30 if r["rank"] == 1 else 24}px">{r["score"]}</span><span class="sm num">{r["gap"]}</span></div>'))
        b.append(f'<div class="abs flipin" style="left:{x}px;top:{y}px;animation-delay:{0.8 + r["rank"] * 0.25:.2f}s">{card(r["n"], w, h, title=tt, you=bool(p.get("you")), track=track[r["n"]])}</div>')
        b.append(at(x, 896, f'<div style="width:{w}px"><div class="bd" style="font-size:16px">{esc(r["why"])}</div><div class="sm" style="margin-top:2px">{why2}</div></div>'))
        x += w + 36
    b.append(at(1290, 990, '<div class="row" style="gap:20px"><button class="btn def" type="button"><span class="kc">Y</span>Main menu</button>'
                           '<button class="btn commit" type="button" style="width:300px"><span class="kc">A</span>Play again</button></div>'))
    write(f"R{R}Score.dc.html", f"Rev {R} - 3 Scoreboard: each pilot's card turns to their match title", "".join(b))


# ------------------------------------------------------------------------------------------------ 4 Profile, yours and seen
REC = [("Matches", "1,846"), ("Wins", "612"), ("Hours flown", "86 h 12 m"), ("Titles earned", "1,204"), ("Best streak", "9, Jouster"), ("Favourite", "Squirrel")]


def b_profile():
    b = [sea(), profile_head("Record")]
    b.append(at(90, 260, card("Kestrel", 400, 648, you=True)))
    b.append(at(600, 230, "".join(f'<div style="display:inline-block;width:280px;margin:0 0 24px"><div class="lab">{k}</div><div class="num" style="font-size:32px;margin-top:6px">{v}</div></div>' for k, v in REC), "width:840px"))
    names = ["Jouster", "Jouster", "MVP", "Jouster", "Long Drifter", "Jouster", "Jouster", "Jouster", "Jouster", "Jouster"]
    cells = "".join(f'<div style="display:flex;flex-direction:column;align-items:center;gap:6px">{badge(T(n), 58)}<span class="sm" style="font-size:11px">{n if i in (0, 2, 4) else "&#160;"}</span></div>' for i, n in enumerate(names))
    b.append(at(600, 460, f'<div class="lab">Your last ten matches &#160;&#183;&#160; newest on the left</div><div class="row" style="gap:20px;margin-top:12px">{cells}</div>'
                          '<div class="row" style="gap:12px;margin-top:8px"><span class="sm">Jouster streak</span><span class="num" style="font-size:20px">2 of 10</span></div>'))
    b.append(lab(600, 650, "Ladders closest to the next step"))
    for i, (n, cur, nxt, pc) in enumerate([("Champion", "88 MVPs", "Captain of the Shore at 100", .88), ("Drifter", "41", "Slipstreamer at 50", .82), ("Collector", "4,120", "Hoarder at 5,000", .82)]):
        b.append(at(600 + i * 400, 686, f'<div style="width:370px"><div class="row" style="gap:12px">{badge(T(n), 40)}<span style="font-size:18px">{esc(nxt)}</span></div>'
                                        f'<div style="height:6px;background:#222645;margin-top:12px"><div style="height:6px;width:{pc * 100:.0f}%;background:#E6E9FF"></div></div>'
                                        f'<div class="sm num" style="margin-top:6px">{esc(cur)}</div></div>'))
    b.append(lab(600, 810, "Titles by rarity"))
    b.append(at(600, 842, '<div class="row" style="gap:40px">' + "".join(f'<div class="row" style="gap:10px">{pips(r, 8, 4)}<span class="lab">{RAR[r]}</span><span class="num" style="font-size:26px">{n}</span></div>'
                                                                       for r, n in enumerate([7, 3, 2, 1])) + '<span class="lab" style="margin-left:20px">Customize the card</span></div>'))
    write(f"R{R}Profile.dc.html", f"Rev {R} - 4a Your profile: the card, your record, streak and ladders", "".join(b))


def friend_row(n, status, w=520, open_=False):
    p = CAST[n]
    t = p["banner"]
    ring = "box-shadow:inset 0 0 0 2px #00D4FF" if open_ else "box-shadow:inset 0 0 0 1px #262E66"
    return (f'<div class="sls" style="width:{w}px;height:84px;box-sizing:border-box;background:rgba(0,4,31,.86);{ring};display:flex;align-items:center;gap:14px;padding:0 16px">'
            f'<div style="width:56px;height:56px;flex:none;border-radius:50%;overflow:hidden;background:{rgba(FAM[t["fam"]]["glow"], .2)};box-shadow:inset 0 0 0 2px {DOM[p["dom"]]}"><img src="{AVA[p["ava"]]}" alt="" style="height:150px;margin:4px 0 0 50%;transform:translateX(-50%)"></div>'
            f'<div style="flex:1;min-width:0"><div style="font-size:19px">{n}</div><div style="margin-top:4px;{tstyle(t["fam"], C.fit(t["name"], t["fam"], 250, 15))}">{esc(t["name"])}</div></div>'
            f'<span class="lab" style="font-size:11px">{status}</span></div>')


def b_seen():
    b = [sea(), heading("How others see you", "4b In Friends and in your faction", "The same card everywhere. A row carries the banner title in its own type; pressing a row opens the full card beside it.")]
    # Friends drawer (Rev 172 A) on the left
    b.append(lab(72, 232, "Friends &#183; the drawer (Rev 172 A), a row opened"))
    b.append(f'<div class="abs sl" style="left:72px;top:262px;width:560px;height:760px;background:rgba(0,4,31,.9);box-shadow:inset 0 0 0 1px #434C89"></div>')
    for i, (n, s) in enumerate([("Marlo", "In Skim Race"), ("Vey", "In the menu"), ("Orin", "Online"), ("Sable", "Online"), ("Tamsin", "Away")]):
        b.append(at(92, 292 + i * 100, friend_row(n, s, 520, open_=(n == "Vey"))))
    b.append(at(690, 280, card("Vey", 340, 551)))
    b.append(at(668, 868, '<div class="row" style="gap:12px"><button class="btn commit sm" type="button" style="width:160px"><span class="kc">A</span>Join</button>'
                          '<button class="btn def sm" type="button"><span class="kc">Y</span>Profile</button></div>'))
    b.append(txt(668, 930, "Vey is in the menu, so the verb is Join. The card is Vey's own; Profile opens their record.", 14, "#8D95C8", 360))
    # faction roster on the right
    b.append(lab(1110, 226, "Your faction &#183; the roster, by role"))
    names = ["Tamsin", "Kestrel", "Marlo", "Orin", "Sable", "Vey"]
    for i, n in enumerate(names):
        cx = 1130 + (i % 3) * 256
        cy = 290 + (i // 3) * 384
        b.append(at(cx, cy, card(n, 200, 324, you=(n == "Kestrel"))))
    b.append(txt(1110, 1036, "Captain first (Tamsin), then by matches played this week. Six of 24 shown.", 14, "#8D95C8", 740))
    write(f"R{R}Seen.dc.html", f"Rev {R} - 4b Seen by others: Friends and your faction", "".join(b))


# ------------------------------------------------------------------------------------------------ 5 Rewards
def reward_card(w, h, rar, kind, name, sub):
    """A reward card face up in the Rev 173 C language: rarity in the frame and pips, never colour. Placeholders."""
    if kind == "omni":
        art = f'<img src="{OMNI}" alt="Omni crystals" style="position:absolute;left:{(w - int(w * .62)) // 2}px;top:{int(h * .12)}px;width:{int(w * .62)}px;height:{int(w * .62)}px;object-fit:contain">'
    elif kind == "pilot":
        art = f'<div class="abs" style="left:0;right:0;top:{int(h * .06)}px;height:{int(h * .56)}px;display:flex;justify-content:center;overflow:hidden"><img src="{AVA["Fenlia"]}" alt="" style="height:100%"></div>'
    elif kind == "title":
        art = f'<div class="abs" style="left:{(w - int(w * .46)) // 2}px;top:{int(h * .16)}px">{badge(T("First Flight", rar), int(w * .46))}</div>'
    else:
        s = int(w * .42)
        art = (f'<div class="abs" style="left:{(w - s) // 2}px;top:{int(h * .16)}px;width:{s}px;height:{s}px;display:flex;align-items:center;justify-content:center">'
               f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="#B9C9FA" stroke-width="1.2"><polygon points="12,2 21,7 21,17 12,22 3,17 3,7"/><polygon points="12,7 16.5,9.5 16.5,14.5 12,17 7.5,14.5 7.5,9.5"/><line x1="12" y1="2" x2="12" y2="7"/><line x1="12" y1="17" x2="12" y2="22"/></svg></div>')
    back, front = C.BORDER(w, h, rar, "#B9C9FA") if C.BORDER else ("", "")
    back = ""  # a reward has no family: the band and the rarity only, no theme halo
    ring = f'<div class="abs sl" style="inset:-8px;box-shadow:inset 0 0 0 1px rgba(150,172,252,.6)"></div>' if (rar == 3 and not C.BORDER) else ""
    edge = ["#434C89", "#758FFB", "#96ACFC", "#E6E9FF"][rar]
    inner = f'<div class="abs sl" style="inset:6px;box-shadow:inset 0 0 0 1px rgba(150,172,252,.55)"></div>' if rar >= 2 else ""
    sheen = '<div class="abs sl" style="inset:2px;overflow:hidden"><div class="sheen"></div></div>' if rar == 3 else ""
    return (f'<div style="position:relative;width:{w}px;height:{h}px;flex:none">{back}{ring}'
            f'<div class="abs sl" style="inset:0;background:{edge}"></div><div class="abs sl" style="inset:{2 if rar >= 2 else 1.5}px;background:linear-gradient(180deg,#14183A,#00041F)"></div>{inner}{sheen}{art}'
            f'<div class="abs" style="left:{int(w * .08)}px;right:{int(w * .08)}px;bottom:{int(h * .06)}px;display:flex;flex-direction:column;gap:6px">'
            f'<span class="lab" style="font-size:{max(9, int(w * .04))}px">{kind.title() if kind != "omni" else "Omni crystal"}</span>'
            f'<span style="font-size:{max(13, int(w * .075))}px;line-height:1.1">{name}</span><span class="sm ell" style="font-size:{max(10, int(w * .045))}px">{sub}</span>'
            f'<span class="row" style="gap:10px">{pips(rar, max(5, int(w * .025)), 4)}<span class="lab" style="font-size:{max(9, int(w * .038))}px;color:#B9C9FA">{RAR[rar]}</span></span></div>{front}</div>')


def b_rewards():
    # the welcome reward, over the home screen (the app shell)
    b = [sea(), nav("HOME"), '<div class="abs" style="inset:0;background:rgba(0,1,10,.74)"></div>']
    b.append(at(0, 140, '<div style="width:1920px;text-align:center"><div class="lab" style="font-size:16px">Welcome reward</div>'
                        '<div style="font-size:52px;margin-top:10px">Welcome to Cosmic Shore</div>'
                        '<div class="bd" style="margin-top:10px">Three gifts to start with. They are yours when you continue.</div></div>'))
    cards = (reward_card(300, 430, 0, "omni", "Omni crystals x 3", "To spend in the Port")
             + reward_card(300, 430, 1, "pilot", "Fenlia", "A pilot for your crew")
             + reward_card(300, 430, 0, "title", "First Flight", "Your first title"))
    b.append(at(0, 330, f'<div class="row" style="justify-content:center;gap:48px;width:1920px">{cards}</div>'))
    b.append(at(0, 840, '<div class="row" style="justify-content:center;gap:20px;width:1920px"><span class="sm">3 rewards added</span>'
                        '<button class="btn cta" type="button" style="width:300px"><span class="kc">A</span>Continue</button></div>'))
    b.append(txt(72, 960, "The reward cards (Rev 173 C, built in PR 2649): the same frame for every reward, only the header changes. No Claim step: Continue grants them. The rewards drawn are placeholders until you name them.", 15, "#8D95C8", 1300))
    write(f"R{R}Rewards.dc.html", f"Rev {R} - 5a Rewards: the welcome reward in the app shell", "".join(b))


GENERIC = [
    ("Welcome to Cosmic Shore", "Welcome reward", "First launch, after the boot poster", [(0, "omni"), (1, "pilot"), (0, "title")]),
    ("Training complete", "FTUE reward", "The last FTUE step, back in the menu", [(1, "omni"), (0, "artifact")]),
    ("First win", "Milestone", "The first match won, after the scoreboard", [(1, "omni")]),
    ("On a roll", "Session reward", "5 matches finished in one session, after the 5th scoreboard", [(0, "omni"), (0, "artifact")]),
    ("New ladder step", "Title reward", "A lifetime title reached, after the scoreboard", [(2, "title")]),
    ("Unbroken", "Ten in a row", "The same match title 10 matches running, once per title", [(3, "title"), (3, "omni")]),
]


def b_reward_types():
    b = [sea(), heading("Rewards", "5b Every reward opens the same way, from the app shell",
                        "Generic rewards beside the title rewards. Each one is queued (RewardCardsQueue.Enqueue) and opens over whatever screen is up when it is earned: the same cards, its own header.")]
    for i, (head, kick, when, cards) in enumerate(GENERIC):
        x = 72 + (i % 3) * 600
        y = 240 + (i // 3) * 400
        mini = "".join(reward_card(130, 186, r, k, {"omni": "Omni crystals", "pilot": "A pilot", "title": "A title", "artifact": "An artifact"}[k], "Placeholder") for r, k in cards)
        b.append(at(x, y, f'<div style="width:560px;height:370px;position:relative"><div class="abs sl" style="inset:0;background:rgba(0,4,31,.86);box-shadow:inset 0 0 0 1px #434C89"></div>'
                          f'<div class="abs" style="left:26px;top:22px;right:26px"><div class="lab" style="font-size:12px">{kick}</div><div style="font-size:28px;margin-top:6px">{head}</div>'
                          f'<div class="sm" style="margin-top:6px">{when}</div></div>'
                          f'<div class="abs row" style="left:26px;bottom:26px;gap:16px">{mini}</div></div>'))
    b.append(txt(72, 1040, "Which rewards each one gives, and how many, waits on you: every card here is a placeholder.", 15, "#8D95C8", 1300))
    write(f"R{R}RewardTypes.dc.html", f"Rev {R} - 5b The generic rewards and when they open", "".join(b))


def b_notes():
    notes_board(f"R{R}Notes.dc.html", f"Rev {R} - notes: the five screens with card A, and what waits on you", [
        ("Asked", ["“Confirm me the card design first and then start creating the new screens with the card 1. Profile card customisation screen 2. Match intro screen 3. SCoreboards 4. Profile how it is shown in friends or factions tab 5. Rewards.”",
                   "The card: A Standard (Rev 182), its rarity as a colour set in Nocturne with the effect inside and the family theme as a halo outside (Rev 184 A), on the Depth ground (Rev 185 B, \u201cB lets go\u201d). One board per screen, built on the layout recommended for each on Rev 175-179."]),
        ("What changed", ["Customize: a Trackers slot (card A's three numbers) and the title list sorted by rarity, with rarity chips.",
                          "Match intro: six A cards, Jade then Ruby. An AI pilot gets an AI tag and no trackers.",
                          "Scoreboard: each pilot's card flips to the match title with this match's numbers as trackers; the line under it says what earned it and how often.",
                          "Profile: your card beside your record, streak, ladders and a count by rarity. Friends and faction show the same card; a Friends row carries the banner title in its type."]),
        ("Rewards", ["Generic rewards: Welcome to Cosmic Shore, Training complete, First win, On a roll (5 matches in one session), New ladder step, Unbroken. Every one opens through the reward cards in the app shell, queued and shown over the current screen.",
                     "What each gives is a placeholder until you name it (your rule from Rev 169)."]),
        ("Next", ["Approve or change any screen. The build goes through /frogma-to-unity: the card first (one prefab used everywhere), then the screens. TITLE_DATA and the server reward triggers go through you first."]),
    ])


if __name__ == "__main__":
    for fn in [b_custom, b_intro, b_score, b_profile, b_seen, b_rewards, b_reward_types, b_notes]:
        fn()
