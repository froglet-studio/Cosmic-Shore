#!/usr/bin/env python3
"""Rev 188: the title screens as built, each beside its Rev 186/187 board, for Shombith's approval or edits.

Shombith, 2026-12-09: "Once everything build unify the threads into this one and show each in frogma for my approval
or edits". Every proof image is an offline simulation the screen's thread drew from its generator's numbers (no Unity
in a cloud session); the images are uploads on the canvas (/_blob/ ids below), copies in /mnt/project-files/.

    python3 Docs/MenuRedesignB/rounds/r188_built.py <round root>     writes project/R188*.dc.html
"""
import html
import sys
from pathlib import Path

REPO = "https://github.com/froglet-studio/Cosmic-Shore/pull/"
IMG = {
    "custom_side": "da6bb1e58c83256619851c4fd02158d6",
    "home_side": "cc873465927c518f4fadd771d0a8b8ae",
    "intro_3v3": "fb36a3b2866758f5303251e728b761c7",
    "intro_9": "0a84bffd61f7986f33d1a905d03b6b00",
    "intro_board": "dd1dbd0fda07dc03e9036387f80efcbb",
    "intro_rising": "c952dbb5488e7dd3b6209f446f3bbfb7",
    "profile_side": "cd6fc4a574161b3dd8eb79c1b9f0ab1a",
    "score_arcade": "2553a451171af1c75049c3554625186e",
    "score_arena": "f48f50bc2f6ec93fbb7a23a873c1ff98",
    "score_side": "4c18db7682302fd573344753b2032469",
    "seen_side": "4399d46dd717dcb4cec6cba44b504d55",
}

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin="anonymous">
<link href="https://fonts.googleapis.com/css2?family=Aldrich&amp;family=Chakra+Petch:wght@500;600;700&amp;display=swap" rel="stylesheet">
<style>
body{{margin:0;background:#00010A}}
.lab{{font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:#747BAD}}
.h1{{font-family:'Aldrich',sans-serif;font-size:36px;color:#E6E9FF;margin:0}}
.p{{font-family:'Aldrich',sans-serif;font-size:17px;line-height:1.5;color:#C3C8EE;margin:0}}
.abs{{position:absolute}}
.shot{{position:absolute;border:1px solid #1E2560;background:#00010A;object-fit:contain;display:block}}
.cap{{position:absolute;font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:#747BAD}}
.list{{margin:0;padding-left:22px}}
.list li{{font-family:'Aldrich',sans-serif;font-size:16px;line-height:1.5;color:#C3C8EE;margin-bottom:6px}}
.pr{{color:#00D4FF;text-decoration:none;border-bottom:1px solid #00D4FF55}}
.rule{{position:absolute;left:64px;right:64px;height:1px;background:#1E2560}}
.tile{{position:absolute;width:560px;height:330px;border:1px solid #1E2560;background:#000318}}
.tile img{{position:absolute;left:0;top:0;width:560px;height:250px;object-fit:cover;object-position:left top;display:block}}
.tile .t{{position:absolute;left:16px;top:262px;font-family:'Aldrich',sans-serif;font-size:19px;color:#E6E9FF}}
.tile .s{{position:absolute;left:16px;top:294px;font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:13px;letter-spacing:.08em;color:#747BAD}}
table.k{{border-collapse:collapse;width:100%}}
table.k td,table.k th{{font-family:'Aldrich',sans-serif;font-size:16px;color:#C3C8EE;text-align:left;padding:10px 14px;border-bottom:1px solid #1E2560;vertical-align:top}}
table.k th{{font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:#747BAD}}
</style>
</helmet>
<div style="width: 1920px; height: 1080px; box-sizing: border-box; position: relative; overflow: hidden; background: #00041F; color: #E6E9FF; font-family: 'Aldrich', 'Chakra Petch', sans-serif">
"""

TAIL = """</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":1920,"height":1080}}'>
class Component extends DCLogic {
renderVals() {
return {};
}
}
</script>
</body>
</html>
"""

SIM = "Offline simulation drawn from the screen generator's numbers, not a Unity render."


def e(s):
    return html.escape(s, quote=True)


def img(key, x, y, w, h, alt):
    return f'<img class="shot" src="/_blob/{IMG[key]}" alt="{e(alt)}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">\n'


def header(kicker, title, pr, branch, extra=""):
    return (f'<span class="lab abs" style="left:64px;top:44px">{e(kicker)}</span>\n'
            f'<h1 class="h1 abs" style="left:64px;top:68px">{e(title)}</h1>\n'
            f'<p class="p abs" style="left:64px;top:122px">'
            f'<a class="pr" href="{REPO}{pr}" target="_blank" rel="noopener">PR #{pr}</a>'
            f' &#183; branch {e(branch)} &#183; not merged &#183; not run in Unity{e(extra)}</p>\n')


def block(x, y, w, head, items):
    lis = "".join(f"<li>{e(i)}</li>" for i in items)
    return (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px">'
            f'<span class="lab">{e(head)}</span><ul class="list" style="margin-top:10px">{lis}</ul></div>\n')


def board(title, body):
    return HEAD.format(title=e(title)) + body + TAIL


def custom():
    b = header("Rev 188 · built · Profile > Customize", "Customize: where you set your card", 2699,
               "claude/project-thread-pk1yjk")
    b += '<span class="cap" style="left:64px;top:166px">Left: the board (Rev 186 Custom). Right: the build.</span>\n'
    b += img("custom_side", 64, 190, 1792, 579, "Rev 186 Custom board beside the built Customize page")
    b += block(64, 800, 860, "What differs from the board", [
        "Badges show the title's monogram (MSJ, LD) where the board drew family icons: titles have no glyphs yet.",
        "No colour swatches in the Theme slot: pressing a title there wears its family, and the slot names it.",
        "The card on the right is cropped from the board's drawing: the real one is the TitleCardView shader.",
    ])
    b += block(990, 800, 866, "Questions in the spec", [
        "Badges, Theme and Trackers CHANGE reuse the one titles list on the right.",
        "Pilot CHANGE opens the Record tab's pilot picker. The header row is kept.",
        SIM,
    ])
    return board("Rev 188 Custom - Customize: the Profile tab where you set the card", b)


def intro():
    b = header("Rev 188 · built · match intro", "Match intro: the line-up before Ready", 2701,
               "claude/project-thread-si5cuu")
    b += '<span class="cap" style="left:64px;top:166px">The board (Rev 186 Intro)</span>\n'
    b += img("intro_board", 64, 190, 880, 495, "Rev 186 Intro board")
    b += '<span class="cap" style="left:976px;top:166px">Built: Regatta 3 v 3, the line holding</span>\n'
    b += img("intro_3v3", 976, 190, 880, 495, "Built line-up, 3 v 3")
    b += '<span class="cap" style="left:64px;top:712px">Built: 0.55 s in, cards rise a beat apart</span>\n'
    b += img("intro_rising", 64, 736, 480, 270, "Cards rising")
    b += '<span class="cap" style="left:576px;top:712px">Built: 3 v 3 v 3, cards shrink to fit</span>\n'
    b += img("intro_9", 576, 736, 480, 270, "Nine vessels")
    b += block(1100, 712, 756, "What differs from the board", [
        "It plays before Ready, not inside the countdown: the countdown starts after Ready and ends with you flying.",
        "The row is centred rather than left-aligned at 72 px.",
        "Each card is the board's card A on the Depth ground, placed by a line-for-line copy of the build's layout. "
        + SIM,
    ])
    return board("Rev 188 Intro - Match intro: the line-up before Ready", b)


def score():
    b = header("Rev 188 · built · end of match", "Scoreboard: every pilot leaves with a title", 2704,
               "claude/project-thread-wu5f87")
    b += '<span class="cap" style="left:64px;top:166px">Left: the board (Rev 186 Score). Middle: built, arcade, 4 pilots. Right: built, arena 3 v 3.</span>\n'
    b += img("score_side", 64, 190, 1792, 362, "Board beside the built scoreboard")
    b += '<span class="cap" style="left:64px;top:576px">Built, arcade</span>\n'
    b += img("score_arcade", 64, 600, 680, 383, "Built arcade scoreboard")
    b += '<span class="cap" style="left:776px;top:576px">Built, arena</span>\n'
    b += img("score_arena", 776, 600, 680, 383, "Built arena scoreboard")
    b += block(1490, 576, 366, "What differs from the board", [
        "The game keeps its own centred header (Jade victory), not Kestrel wins.",
        "No +7.83 gap: the title's rule gives none.",
        "The count line (12th time: Rare) shows under your own card only; others' counts are not sent.",
        "Buttons centred and lowered to 974 while cards show.",
        SIM,
    ])
    return board("Rev 188 Score - Scoreboard: every pilot leaves with a title", b)


def seen():
    b = header("Rev 188 · built · how others see you", "Friends and faction: the card others see", 2705,
               "claude/project-thread-rtzb1g")
    b += '<span class="cap" style="left:64px;top:166px">Left: the board (Rev 186 Seen). Right: the built layout; the card is drawn as a box.</span>\n'
    b += img("seen_side", 64, 190, 1792, 540, "Rev 186 Seen board beside the built layout")
    b += block(64, 760, 860, "What was built", [
        "Friends drawer rows show the friend's banner title; pressing a row opens their card (360 x 583) above the "
        "existing state, game and Join or Invite body.",
        "Faction: as you picked, a sender's card opens from the Faction chat, beside Report and Mute.",
    ])
    b += block(990, 760, 866, "What differs from the board", [
        "No faction roster: the game has no faction members list yet (your pick).",
        "No Profile (Y) button on a friend's card.",
        "The card here is a placeholder box; the real one is TitleCardView. " + SIM,
    ])
    return board("Rev 188 Seen - Friends and faction: the card others see", b)


def profile():
    b = header("Rev 188 · built · Profile > Record", "Profile Record tab: your card and record", 2705,
               "claude/project-thread-rtzb1g")
    b += '<span class="cap" style="left:64px;top:166px">Left: the board (Rev 186 Profile). Right: the built layout; the card is drawn as a box.</span>\n'
    b += img("profile_side", 64, 190, 1792, 540, "Rev 186 Profile board beside the built Record tab")
    b += block(64, 760, 860, "What was built", [
        "Record shows your card, six record numbers, the title streak, three ladders closest to their next step and "
        "your titles by rarity.",
        "As you picked, the old profile page moved to a new Stats tab beside Record.",
    ])
    b += block(990, 760, 866, "What differs from the board", [
        "No Wins number and no Last ten matches row: the title store keeps only the current run. A match history "
        "list on the backend would bring both back.",
        "Sessions, Titles held and Best rarity stand where Wins and Favourite were.",
        SIM,
    ])
    return board("Rev 188 Profile - Profile Record tab: your card and record", b)


def home():
    b = header("Rev 188 · built · Home", "Home chip: your title on the main menu", 2703,
               "claude/project-thread-nz5byv", " · board Rev 187 A")
    b += img("home_side", 210, 170, 1500, 547, "Rev 187 A board beside the built Home chip")
    b += block(64, 760, 860, "What was built", [
        "The 600 x 112 chip on the title card frame: name and Online, then a row of four rarity pips, the rarity, "
        "a chevron and your banner title.",
        "The title row opens your Profile; it will open Customize once that tab lands.",
        "A player with no title keeps today's plain chip.",
    ])
    b += block(990, 760, 866, "What differs from the board", [
        "A chevron where the board had a pencil: the icon set has no pencil.",
        "No small family icon before the pips: titles have no glyphs yet.",
        SIM,
    ])
    return board("Rev 188 Home - Home chip: your title on the main menu", b)


REWARDS = [
    ("Welcome reward", "Welcome to Cosmic Shore", "First time in the menu; on a new account, when the guided path ends", "Once ever"),
    ("FTUE reward", "Training complete", "The training quest finishes", "Once ever"),
    ("Milestone", "First win", "Your first arcade or arena win", "Once ever"),
    ("Session reward", "On a roll", "The 5th arcade or arena match in one session", "Once a session"),
    ("Title reward", "New ladder step", "A lifetime title reaches its next rarity", "Once per step"),
    ("Ten in a row", "Unbroken", "The same title ten matches running (5 omni crystals, paid by the server)", "Once per title"),
]


def rewards():
    b = header("Rev 188 · built · app shell", "Rewards: every reward through the reward cards", 2700,
               "claude/project-thread-1mhnys", " · stacked on #2649")
    rows = "".join(f"<tr><td>{e(k)}</td><td>{e(r)}</td><td>{e(w)}</td><td>{e(p)}</td></tr>" for k, r, w, p in REWARDS)
    b += ('<div class="abs" style="left:64px;top:180px;width:1100px">'
          '<span class="lab">The six rewards, each with its own header</span>'
          '<table class="k" style="margin-top:12px"><tr><th>Kicker</th><th>Header</th><th>When</th><th>Pays</th></tr>'
          f'{rows}</table></div>\n')
    b += block(1230, 180, 626, "What you will see", [
        "The reward cards you approved in Rev 173 (C Cards), unchanged: the same frame, reveals by rarity, stacked, "
        "granted on Continue.",
        "Each generic reward opens in its own popup with its own header; nothing is merged under it.",
        "Every card is a placeholder (omni crystals, a pilot, an artifact, a title) until you name the real rewards.",
    ])
    b += block(64, 690, 1100, "How to see it", [
        "No proof image: the look is the Rev 173 cards. In Play Mode: FrogletTools > Interface > Preview Generic "
        "Rewards opens each one.",
        "It ships switched off (Live off in GenericRewards.asset), so nothing is earned until you turn it on.",
        "The ledger is on the device for now; moving it to the backend goes through you.",
    ])
    b += block(1230, 690, 626, "What differs from the board", [
        "Welcome can't open right after the boot poster on a new account: the guided path holds popups, so it "
        "opens when training ends.",
        "The two title rewards are wired once #2655 and #2700 are both in.",
    ])
    return board("Rev 188 Rewards - Rewards: welcome, training, first win, on a roll, title rewards", b)


TILES = [
    ("custom_side", "Customize", "PR #2699 · after #2655", "Custom"),
    ("intro_3v3", "Match intro", "PR #2701 · after #2655", "Intro"),
    ("score_arcade", "Scoreboard", "PR #2704 · after #2655", "Score"),
    ("seen_side", "Friends and faction", "PR #2705 · after #2655, #2699", "Seen"),
    ("profile_side", "Profile Record tab", "PR #2705 · after #2655, #2699", "Profile"),
    ("home_side", "Home chip", "PR #2703 · after #2655", "Home"),
]


def overview():
    b = ('<span class="lab abs" style="left:64px;top:44px">Rev 188 · built · for your approval or edits</span>\n'
         '<h1 class="h1 abs" style="left:64px;top:68px">The title screens as built, each beside its board</h1>\n'
         '<p class="p abs" style="left:64px;top:122px;width:1790px">'
         'Each board below sets the build beside the board you approved. Leave a comment on a board for an edit, '
         'or say which screens are approved. None is a Unity render yet: every image is drawn offline from the '
         'build\'s own numbers.</p>\n')
    xs = [64, 680, 1296]
    for i, (k, t, s, _) in enumerate(TILES):
        x, y = xs[i % 3], 200 + (i // 3) * 360
        b += (f'<div class="tile" style="left:{x}px;top:{y}px"><img src="/_blob/{IMG[k]}" alt="{e(t)}">'
              f'<span class="t">{e(t)}</span><span class="s">{e(s)}</span></div>\n')
    b += block(64, 930, 900, "Also built", [
        "Rewards: welcome, training, first win, on a roll and the two title rewards (PR #2700, after #2649).",
        "The foundation all of them use: titles, the card and the backend script, not deployed (PR #2655).",
    ])
    b += block(1000, 930, 856, "Merge order, once you approve", [
        "#2655 first, then #2699, #2701, #2703, #2704; #2705 after #2699; #2649 then #2700.",
    ])
    return board("Rev 188 Compare - Overview: all seven builds, their PRs and the merge order", b)


BOARDS = {"Compare": overview, "Custom": custom, "Intro": intro, "Score": score, "Seen": seen,
          "Profile": profile, "Home": home, "Rewards": rewards}


def main():
    root = Path(sys.argv[1]) / "project"
    for key, fn in BOARDS.items():
        (root / f"R188{key}.dc.html").write_text(fn(), encoding="utf-8")
        print(f"wrote R188{key}.dc.html")


if __name__ == "__main__":
    main()
