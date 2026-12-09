#!/usr/bin/env python3
"""Build the Title Codex artifact page (Shombith, 2026-12-08: "make the title codex as a separate artifact with more
details and not inside frogma v2").

Reads Docs/Titles/titles.json (written by Docs/MenuRedesignB/rounds/r174_titles.py) and adds the detail below: the floor
a lead must reach, the modes whose scoring counts the stat (read from the controllers that write it), a one-line
flavour. Writes <out>/index.html; the images in <out>/img are made by hand from the pilot sources and hull renders.

    python3 Docs/Titles/build_codex.py <out dir>
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
D = json.load(open(os.path.join(HERE, "titles.json"), encoding="utf-8"))

# id: (floor a lead must reach, modes that count it, flavour)
DETAIL = {
    "mvp": ("Finish first", "Every arcade and arena game", "The one everyone came for."),
    "photo": ("Within 2% of the winner's score or time", "Every arcade and arena game", "So close the camera had to decide."),
    "drifter": ("A drift of 3 s or more", "Every game; most of all Skim Race, Regatta, the gate races", "Sideways is a direction."),
    "burner": ("A boost held 4 s or more", "Every game with boost", "Never let go of the throttle."),
    "shave": ("3 skims or more", "Skim Race, Joust, the races", "Close enough to read their hull number."),
    "needle": ("3 switches or more", "Regatta, the gate races, Tandava Severing", "Through the eye, every time."),
    "clean": ("A clean run of 10 or more", "Squirrel games: Skim Race, Joust, Hedgerow", "Not one scrape."),
    "jouster": ("2 jousts or more", "Joust, Skim Race and every Squirrel game", "Lance first, questions later."),
    "sharp": ("5 hits or more", "Dog Fight, Flatline, Bends", "They never saw it land."),
    "petal": ("1 petal or more", "PvP games (petals only)", "One petal at a time."),
    "wrecker": ("10 rival prisms or more", "Prism games: Hedgerow, Breakwater, Maelstrom", "Their walls, your rubble."),
    "hunter": ("3 lifeforms or more", "Wildlife Liberation, Tandava Severing", "The cell noticed."),
    "fuse": ("1 fuse or more", "Bloomrush", "Faster than the spark."),
    "architect": ("The most volume built, any amount", "Prism games", "Built it, so they would come."),
    "thief": ("5 prisms or more", "Haul, Hijack, Treeline, Den Builder, Starweave", "Finders keepers."),
    "mender": ("Any volume restored", "Prism games with repair", "Put it back better."),
    "goal": ("1 goal or more", "Astro League, Brood Rush, Scarab Scramble, Tollway", "Back of the net."),
    "magpie": ("3 crystals or more", "Every game with crystals", "Shiny. Mine."),
    "omni": ("1 omni crystal or more", "Every game with omni crystals", "The rare one, again."),
    "keeper": ("3 elemental crystals or more", "Every game with elemental crystals", "Four elements, one pocket."),
    "scenic": ("Last place and still finished", "Every arcade and arena game", "Took the long way. Saw everything."),
    "neverquit": ("Furthest behind at the half, still flying at the end", "Every timed game (needs a score at the half)", "Down, never out."),
    "wingman": ("On the winning team with no other title", "Team games (arena, Regatta, Broadside)", "Every winner needs one."),
    "busy": ("The most time with an ability held, any amount", "Every game", "All buttons, all the time."),
    "first": ("Your first match of this game", "Every arcade and arena game", "Everyone starts somewhere."),
}

CAST = [
    dict(n="Kestrel", ava="delmira", hull="squirrel", dom="Jade", fam="combat", banner="Master Squirrel Jouster", rar=3),
    dict(n="Marlo", ava="rosh", hull="rhino", dom="Ruby", fam="flight", banner="Drift Lord", rar=2),
    dict(n="Vey", ava="ilia", hull="manta", dom="Jade", fam="collector", banner="Crystal Baron", rar=2),
    dict(n="Orin", ava="obelo", hull="serpent", dom="Ruby", fam="spirit", banner="Tide Elder", rar=3),
    dict(n="Sable", ava="fenlia", hull="dolphin", dom="Jade", fam="builder", banner="Prism Bandit", rar=1),
    dict(n="Tamsin", ava="haradek", hull="sparrow", dom="Ruby", fam="victory", banner="Captain of the Shore", rar=2),
]

data = {
    "fam": D["families"],
    "match": [dict(m, floor=DETAIL[m["id"]][0], modes=DETAIL[m["id"]][1], flavour=DETAIL[m["id"]][2]) for m in D["match_titles"]],
    "life": D["lifetime_ladders"],
    "cast": CAST,
    "tiers": D["rarity"]["tiers"],
    "answers": D["answers"],
}

tpl = open(os.path.join(HERE, "codex_page.html"), encoding="utf-8").read()
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as fh:
    fh.write(tpl.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False)))
print("wrote", os.path.join(OUT, "index.html"))
