#!/usr/bin/env python3
"""Rev 190 - the first time in the game: one Welcome reward that gives a Welcome title, then Customize shows how to wear it.

Shombith, 2026-12-12 (by voice): "as soon as I go in right now, you're showing me three rewards. It shouldn't be three
rewards. It should be just one reward that welcome to the game. And let's say I get a title or something like that.
Welcome title. Yeah, we should get a title. And then we go to the title screen and we can see how we select titles."
And on the build: "It was a placeholder. Even the UI says it's a placeholder."

A states round on the finished card (Rev 182 A, 184 A, 185 B; r186 kit): the reward, Customize with the guide, the
Home chip after, and the flow. The pilot is a new player: Kestrel holding only the Welcome title.

    python3 r190_welcome.py <out project dir>
"""
import os
import sys

OUT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r186_title_screens as S  # noqa: E402  (sets up the finished card: Rev 184 A colours, Rev 185 B Depth ground)
from r174_titles import (FAM, T, at, badge, esc, heading, icon, lab, nav, pips, profile_head, sea, tstyle, txt, RAR)  # noqa: E402

C = S.C
R = 190
WELCOME = dict(name="Welcome Aboard", fam="spirit", icon="first", rar=0, kind="Gift")

# A new player: the same callsign as every board, holding only the Welcome title.
C.CAST["Kestrel"] = dict(C.CAST["Kestrel"], banner=WELCOME, badges=[], theme="spirit")
C.TRACK["Kestrel"] = [("Matches", "0"), ("Titles", "1"), ("Hours", "0")]
card = C.card_a
write = S.write

# Titles a new player can see but not wear yet, each with how it is earned (the Title Codex's words).
LOCKED = [("First Flight", "Fly your first match of any game"), ("MVP", "Win a match"),
          ("Drifter", "The longest drift in a match"), ("Jouster", "The most jousts in a match"),
          ("Wingman", "On the winning team, with no other title")]


def welcome_row(w=548, sel=True):
    f = FAM[WELCOME["fam"]]
    ring = "box-shadow:inset 0 0 0 2px #00D4FF" if sel else "box-shadow:inset 0 0 0 1px #262E66"
    return (f'<div class="sls" style="position:relative;width:{w}px;height:64px;box-sizing:border-box;background:rgba(0,4,31,.82);{ring};'
            f'display:flex;align-items:center;gap:14px;padding:0 14px">{badge(WELCOME, 44)}'
            f'<div style="flex:1;min-width:0"><div style="{tstyle(WELCOME["fam"], 22)}">{esc(WELCOME["name"])}</div>'
            f'<div class="lab" style="font-size:11px;margin-top:5px;display:flex;gap:8px;align-items:center">{pips(0, 6, 3)}{RAR[0]} &#183; Gift</div></div>'
            f'<span class="sm" style="font-size:12px;color:{f["glow"]}">On the card</span></div>')


def locked_row(name, how, w=548):
    t = T(name)
    return (f'<div class="sls" style="position:relative;width:{w}px;height:64px;box-sizing:border-box;background:rgba(0,4,31,.6);'
            f'box-shadow:inset 0 0 0 1px #1E2560;display:flex;align-items:center;gap:14px;padding:0 14px;opacity:.72">'
            f'<div style="filter:grayscale(1);opacity:.55">{badge(t, 44)}</div>'
            f'<div style="flex:1;min-width:0"><div style="{tstyle(t["fam"], 20)};color:#8D95C8">{esc(name)}</div>'
            f'<div class="sm" style="font-size:12px;margin-top:4px">{esc(how)}</div></div>'
            f'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#747BAD" stroke-width="1.8" aria-hidden="true">'
            f'<rect x="5" y="11" width="14" height="10"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg></div>')


def guide(x, y, n, head, body, w=420):
    return at(x, y, f'<div class="sls" style="width:{w}px;box-sizing:border-box;padding:16px 20px;background:rgba(0,4,31,.94);'
                    f'box-shadow:inset 0 0 0 2px #FFAE00">'
                    f'<div class="row" style="gap:12px;align-items:center"><span class="num" style="width:30px;height:30px;display:flex;'
                    f'align-items:center;justify-content:center;background:#FFAE00;color:#00041F;font-size:17px">{n}</span>'
                    f'<span style="font-size:20px">{head}</span></div>'
                    f'<div class="sm" style="margin-top:8px;font-size:15px;line-height:1.45">{body}</div></div>')


# ------------------------------------------------------------------------------------------------ 1 the reward
def b_reward():
    b = [sea(), nav("HOME"), '<div class="abs" style="inset:0;background:rgba(0,1,10,.78)"></div>']
    b.append(at(0, 130, '<div style="width:1920px;text-align:center"><div class="lab" style="font-size:16px">Welcome reward</div>'
                        '<div style="font-size:52px;margin-top:10px">Welcome to Cosmic Shore</div>'
                        '<div class="bd" style="margin-top:10px">Your first title. It goes on your card, and every pilot you fly with sees it.</div></div>'))
    b.append(at(810, 300, card("Kestrel", 300, 486, you=True)))
    b.append(at(0, 812, f'<div style="width:1920px;text-align:center"><div class="lab" style="font-size:13px;display:inline-flex;gap:8px;align-items:center">'
                        f'{pips(0, 7, 4)}Common &#183; Gift title</div>'
                        f'<div style="{tstyle("spirit", 30)};margin-top:8px">Welcome Aboard</div></div>'))
    b.append(at(0, 930, '<div class="row" style="justify-content:center;gap:20px;width:1920px">'
                        '<button class="btn def" type="button" style="width:220px"><span class="kc">B</span>Later</button>'
                        '<button class="btn cta" type="button" style="width:300px"><span class="kc">A</span>Wear it</button></div>'))
    write(f"R{R}Reward.dc.html", f"Rev {R} Reward - 1 One welcome reward: the Welcome Aboard title, on your own card", "".join(b))


# ------------------------------------------------------------------------------------------------ 2 Customize, guided
def b_customize():
    b = [sea(), profile_head("Customize")]
    b.append(at(90, 260, card("Kestrel", 400, 648, you=True)))
    b.append(lab(72, 1000, "This is what Friends, your faction and the match intro see"))
    x = 580
    b.append(at(x, 220, S.slot("Banner title", f'<span style="{tstyle("spirit", 22)}">Welcome Aboard</span>', True)))
    b.append(at(x, 316, S.slot("Badges", '<span class="sm">Earn more titles to add up to three</span>')))
    b.append(at(x, 412, S.slot("Theme", '<span style="font-size:19px">Lantern</span><span class="sm" style="margin-left:12px">from your banner</span>')))
    b.append(at(x, 508, S.slot("Pilot, vessel", '<span style="font-size:19px">Delmira &#160;&#183;&#160; Squirrel</span>')))
    b.append(at(x, 604, S.slot("Trackers", '<span class="sm">Matches, Titles, Hours</span>')))
    b.append(at(x, 960, '<div class="row" style="gap:16px"><button class="btn def" type="button"><span class="kc">X</span>Reset</button>'
                        '<button class="btn cta" type="button" style="width:260px"><span class="kc">A</span>Save</button></div>'))
    rx = 1300
    chips = "".join(f'<span class="lab{" w" if i == 0 else ""}" style="padding:8px 12px;box-shadow:inset 0 0 0 1px {"#E6E9FF" if i == 0 else "#434C89"};font-size:12px">{c}</span>'
                    for i, c in enumerate(["Earned 1", "To earn 156"]))
    b.append(at(rx, 220, f'<div class="lab w" style="font-size:15px">Your titles</div><div class="sm" style="margin-top:4px">1 of 157 earned &#160;&#183;&#160; press one to wear it</div>'
                         f'<div class="row" style="gap:8px;margin-top:14px">{chips}</div>'))
    b.append(at(rx, 330, welcome_row()))
    b.append(lab(rx, 412, "To earn next"))
    for i, (n, how) in enumerate(LOCKED):
        b.append(at(rx, 438 + i * 72, locked_row(n, how)))
    # the guide, shown once, the first time Customize opens from the reward
    b.append(guide(1300, 820, 1, "Your banner", "The big title on your card. Press any title you have earned to wear it.", 548))
    b.append(guide(580, 700, 2, "Earn more", "Every match gives every pilot a title. The list says how to earn each one.", 620))
    b.append(guide(580, 836, 3, "Save", "Friends, your faction and the match intro see your card.", 620))
    write(f"R{R}Customize.dc.html", f"Rev {R} Customize - 2 Customize opens on the banner, with a three-step guide", "".join(b))


# ------------------------------------------------------------------------------------------------ 3 the flow
def b_flow():
    b = [sea(), heading("First time in the game", "From the welcome reward to your card",
                        "One reward, one title, then the place you choose titles. Each step is a board on this page.")]
    steps = [("1", "The guided path ends", "Training, as today. No reward covers it."),
             ("2", "Welcome reward", "One card: the Welcome Aboard title on your own card. Wear it, or Later."),
             ("3", "Customize", "Opens on the banner with the guide: wear a title, earn more, save."),
             ("4", "Home", "Your chip shows Welcome Aboard. The title row opens Customize again.")]
    for i, (n, head, body) in enumerate(steps):
        x = 72 + i * 450
        b.append(at(x, 300, f'<div class="sls" style="width:410px;height:300px;box-sizing:border-box;padding:24px;background:rgba(0,4,31,.88);box-shadow:inset 0 0 0 1px #434C89">'
                            f'<div class="num" style="font-size:44px;color:#FFAE00">{n}</div><div style="font-size:26px;margin-top:10px">{head}</div>'
                            f'<div class="sm" style="margin-top:10px;font-size:16px;line-height:1.5">{body}</div></div>'))
    b.append(at(72, 660, card("Kestrel", 160, 259)))
    b.append(txt(260, 670, "Later keeps the title: it is yours either way, and the banner wears it until you pick another.", 17, "#B9C0EE", 1100))
    b.append(txt(260, 720, "The other first-time rewards (training complete, first win, on a roll) wait until you name what they give, so nothing shows a placeholder.", 17, "#B9C0EE", 1100))
    b.append(txt(260, 770, "Words to confirm: the title's name (Welcome Aboard), Wear it and Later.", 17, "#FFAE00", 1100))
    write(f"R{R}Flow.dc.html", f"Rev {R} Flow - the first time in the game, step by step", "".join(b))


if __name__ == "__main__":
    for fn in [b_reward, b_customize, b_flow]:
        fn()
