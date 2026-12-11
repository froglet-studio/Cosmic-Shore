"""Games view: every game card (Assets/_SO_Assets/Games/ArcadeGame*.asset) by where a player meets it.

games > Arcade (by element: Time, Charge, Mass+Space, Party) / Arena / Other lists / Not listed > a card > its facts,
the vessels it seats (`V:`), its scene, its loop. Element from the game's own ModeGenre.cs (via the analytics
server's reader, Tools/Analytics/server/mode_elements.py); hulls and lists from vessel_mode_chart.cards().
"""
import re
import sys

import froglet_atlas as fa

EL_COLOR = {"Time": "#58b4f0", "Charge": "#f7c948", "Mass": "#e8452c", "Space": "#a978f2", "Party": "#e478c0"}
# which loop of the Loop Atlas a card's round belongs to
EL_LOOP = {"Time": "L:round.time", "Charge": "L:round.charge", "Mass": "L:round.ms", "Space": "L:round.ms",
           "Party": "L:round.party"}
ARENA_LOOP = {"Regatta": "L:round.regatta", "Broadside": "L:round.broadside", "BroodRush": "L:round.broodrush",
              "AstroLeague": "L:round.astro"}


def field(text, key):
    m = re.search(rf"^  {key}: (.*(?:\n    .*)*)", text, re.M)
    return re.sub(r"\s+", " ", m.group(1)).strip().strip("'\"") if m else ""


def build(ctx):
    sys.path.insert(0, str(ctx.repo / "Tools/Build"))
    sys.path.insert(0, str(ctx.repo / "Tools/Analytics/server"))
    import mode_elements
    import vessel_mode_chart as vmc
    genre = mode_elements.build()
    modes = genre.get("modes", {})
    party = set(genre.get("party", []) or [])
    v = fa.View("games", "Games", "games", order=40, root_name="Every game",
                blurb="Every game card: arcade by element, the arena, party, with the vessels each seats.",
                kinds={"list": {"label": "Where you find it"}, "element": {"label": "Element"},
                       "game": {"label": "Game card"}},
                status={"listed": "#5bd38a", "unlisted": "#9aa7b8"},
                rels={"vessels": "Vessels", "loops": "Loop", "code": "Code", "docs": "Docs"},
                src=["Assets/_SO_Assets/Games/", "Assets/_Scripts/Data/ModeGenre.cs"], color="#f7c948")
    arcade = v.add("games/arcade", "list", "Arcade", "games", d="The Arcade grid: one vessel's game, by element.")
    for el in ("Time", "Charge", "Mass", "Space", "Party"):
        v.add(f"games/arcade/{el}", "element", el if el != "Party" else "Party (no element)", "games/arcade",
              x=[f"E:{el}"] if el != "Party" else None)
    v.add("games/arena", "list", "Arena", "games", d="Cards that seat several vessel classes.")
    v.add("games/other", "list", "Other lists", "games", d="Training, missions, leaderboard and party lists only.")
    v.add("games/unlisted", "list", "Not listed", "games", d="Cards in no game list: retired, in development or hidden.")
    counts = {}
    by_name = {}
    for p in ctx.files("Assets/_SO_Assets/Games", "ArcadeGame*.asset"):
        by_name.setdefault(field(p.read_text(errors="replace"), "DisplayName"), p)
    for c in vmc.cards():
        mode = c["mode"]
        path = by_name.get(c["name"] or "")
        text = path.read_text(errors="replace") if path else ""
        key = path.stem.replace("ArcadeGame", "") if path else mode
        gid = f"G:{key}"
        el = modes.get(mode, [None, None])
        prim = el[0] if el else None
        if mode in party or prim is None:
            prim = prim or "Party"
        lists = c.get("lists", [])
        if "ArenaGames" in lists:
            parent = "games/arena"
        elif "ArcadeGames" in lists:
            parent = f"games/arcade/{prim if prim in EL_COLOR else 'Party'}"
        else:
            parent = "games/unlisted"
        facts = [["Mode", mode], ["Element", " + ".join(e for e in el if e) if el and el[0] else "none (Party)"],
                 ["Vessels", ", ".join(c["hulls"]) or "any"], ["Lists", ", ".join(lists) or "none"],
                 ["Scene", field(text, "SceneName")],
                 ["Players", f"{field(text, 'MinPlayersAllowed')}–{field(text, 'MaxPlayersAllowed')}"],
                 ["Intensity", f"I{field(text, 'MinIntensity')}–I{field(text, 'MaxIntensity')}"],
                 ["Short", field(text, "ShortDescription")]]
        rel = ctx.rel(path) if path else None
        v.add(gid, "game", c["name"] or key, parent, x=[f"GM:{mode}"], d=field(text, "Description"),
              f=[f for f in facts if f[1]], st="listed" if lists else "unlisted", path=rel,
              tg=[mode, key] + ([prim] if prim else []) + c["hulls"],
              m={"vessels": len(c["hulls"]), "maxPlayers": int(field(text, "MaxPlayersAllowed") or 0)})
        r = v.records[gid].setdefault("r", {})
        if c["hulls"]:
            r["vessels"] = [f"V:{h.replace(' ', '')}" for h in c["hulls"]]  # the fleet's id has no space (V:BrittleStar)
        loop = ARENA_LOOP.get(key) or (EL_LOOP.get(prim) if parent.startswith("games/arcade") else None)
        if loop:
            r["loops"] = [loop]
        if rel:
            r["code"] = ["f:" + rel] + ([f"f:Assets/_Scenes/{field(text, 'SceneName')}.unity"]
                                        if ctx.exists(f"Assets/_Scenes/{field(text, 'SceneName')}.unity") else [])
        counts[parent] = counts.get(parent, 0) + 1
    # Froglet's other games in the same world: Tumult, the web tabletop game (its own view, `tumult`)
    if ctx.exists("Docs/LoopAtlas/views-in/tumult/tumult.json"):
        v.add("games/sister", "list", "Other games in this world", "games",
              d="Froglet's other games set in the same world, which share Cosmic Shore's accounts and pilots.")
        v.add("games/tumult", "game", "Tumult (tabletop)", "games/sister", x=["tumult"], st="listed",
              d="The web tabletop game. Sign in with your Cosmic Shore account and the pilots you make there join "
                "your crew. Open it in the Tumult view.", url="https://github.com/froglet-studio/TumultTTG",
              tg=["Tumult", "tabletop", "TTG"], path="Docs/Pilots/TUMULT_PILOTS.md")
        v.rel("games/tumult", "same", "tumult:link", reverse=False)
        v.rel("games/tumult", "docs", "f:Docs/Pilots/TUMULT_PILOTS.md", reverse=False)
    # empty element buckets are still informative; drop only empty "other"
    if not v.records["games/other"].get("c"):
        v.records["games"]["c"].remove("games/other")
        del v.records["games/other"]
    v.lens_add("game-vessels", "Vessels seated", {g: r["m"]["vessels"] for g, r in v.records.items() if r["k"] == "game" and "m" in r},
               unit="vessels")
    v.lens = "game-vessels"
    v.loops_back = "games"  # a loop lists the game cards that play it under Games
    return v
