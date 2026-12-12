#!/usr/bin/env python3
"""Rev 189: the notes board beside Shombith's gathered picks (section 268.14). Run from the repo root."""
import sys
sys.path.insert(0,'Docs/MenuRedesignB/rounds')
import r188_built as K
from pathlib import Path
def board():
    b=('<span class="lab abs" style="left:64px;top:44px">Rev 189 · your picks · what is still missing</span>\n'
       '<h1 class="h1 abs" style="left:64px;top:68px">What the picks above don\'t cover yet</h1>\n'
       '<p class="p abs" style="left:64px;top:122px;width:1790px">Everything above is what you picked or approved for titles and rewards. '
       'These are the screens and states no board has drawn yet. Each would get its own board before anything is built.</p>\n')
    b+=K.block(64,200,880,"First time in the game",[
        "One Welcome reward, one card: the Welcome title (your ask, 2026-12-12). The reward board above shows three placeholder cards.",
        "From the reward, Wear it takes you to Customize, which shows how to pick a banner, badges and a theme.",
        "A new pilot's card holding only Welcome. Every board shows a Legendary veteran, never a beginner.",
        "A card with no title at all (a friend on an old build, an AI pilot).",
    ])
    b+=K.block(990,200,866,"Screens that moved or have no board",[
        "The line-up on the loading screen after Ready (5 s, then the cinematic). The intro board above shows it inside the intro.",
        "The arena (team) scoreboard; the board shows arcade only.",
        "The ten-in-a-row reward (Rev 179 was never picked) and the new ladder step reward.",
    ])
    b+=K.block(64,620,880,"How to get a title, in the game",[
        "Locked titles in the Customize list, each with how you earn it (the Title Codex lives outside the game today).",
        "A title's progress: 7 of 10 to Rare, and so on.",
    ])
    b+=K.block(990,620,866,"Devices",[
        "Phone portrait for Customize, Profile and the reward. Every board is drawn at 1920 x 1080.",
        "Gamepad focus on the Customize list and slots.",
    ])
    return K.board("Rev 189 Missing - what the picks don't cover yet", b)
Path(sys.argv[1] if len(sys.argv) > 1 else '.') / 'project' / 'R189Missing.dc.html'.write_text(board(),encoding='utf-8')
