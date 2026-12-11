"""Game cards, read from the shipped assets, for the atlas workbenches (vessels.html, games.html).

Every card (`Assets/_SO_Assets/Games/ArcadeGame*.asset`): its name, pitch, description, element (from ModeGenre.cs via
Tools/Analytics/server/mode_elements.py), the vessels it seats and the lists it is in (vessel_mode_chart.cards()),
players, teams, intensities, scoring, the element levels each hull starts at, and where each vessel x element stands
in the elemental loop (Docs/ElementalLoop/loop.json). Nothing here is typed by hand.

  python3 Tools/Build/game_cards.py [--name Undermine]   # print the cards as JSON
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
LOOP_STEPS = {"0": "game kit", "1": "fun", "2": "I1-I4 ladder", "3": "AI"}


def key(name: str) -> str:
    """The name a fleet file, a card and a mode share once case, spaces and dashes are gone."""
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def _field(text: str, k: str) -> str:
    m = re.search(rf"^  {k}: (.*(?:\n    .*)*)", text, re.M)
    if not m:
        return ""
    v = re.sub(r"\s+", " ", m.group(1)).strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "'\"":
        v = v[1:-1].replace("''", "'") if v[0] == "'" else v[1:-1]
    return v


def _int(text: str, k: str) -> int | None:
    v = _field(text, k)
    return int(v) if re.fullmatch(r"-?\d+", v) else None


def _starting(text: str) -> list[dict]:
    """StartingElements rows: the element levels a hull starts at, per intensity (0.5 = level 5 of 10)."""
    out = []
    block = re.search(r"^  StartingElements:\n((?:  [- ].*\n)+)", text, re.M)
    if not block:
        return out
    for row in re.split(r"\n  - ", "\n" + block.group(1).strip("\n"))[1:]:
        cls = re.search(r"Class: (\d+)", row)
        inten = re.search(r"Intensity: (\d+)", row)
        lv = {e: float(x) for e, x in re.findall(r"(Mass|Charge|Space|Time): ([\d.]+)", row) if float(x) > 0}
        if lv:
            out.append({"class": int(cls.group(1)) if cls else None, "intensity": int(inten.group(1)) if inten else None,
                        "levels": {e: round(x * 10) for e, x in lv.items()}})
    return out


def cards(repo: Path = REPO) -> dict:
    """{key(name): card}. A card is reachable by its display name, its asset name and its mode."""
    sys.path.insert(0, str(repo / "Tools" / "Build"))
    sys.path.insert(0, str(repo / "Tools" / "Analytics" / "server"))
    import mode_elements  # noqa: WPS433
    import vessel_mode_chart as vmc  # noqa: WPS433
    genre = mode_elements.build()
    modes, party = genre.get("modes", {}), set(genre.get("party", []) or [])
    by_name = {}
    for p in sorted((repo / "Assets" / "_SO_Assets" / "Games").glob("ArcadeGame*.asset")):
        by_name.setdefault(_field(p.read_text(errors="replace"), "DisplayName"), p)
    loop = {}
    lp = repo / "Docs" / "ElementalLoop" / "loop.json"
    if lp.exists():
        loop = json.loads(lp.read_text(encoding="utf-8")).get("vessels", {})
    out = {}
    for c in vmc.cards():
        path = by_name.get(c["name"] or "")
        text = path.read_text(errors="replace") if path else ""
        stem = path.stem.replace("ArcadeGame", "") if path else c["mode"]
        el = [e for e in (modes.get(c["mode"]) or []) if e]
        lists = c.get("lists", [])
        where = ("Arena" if "ArenaGames" in lists else "Arcade" if "ArcadeGames" in lists
                 else ", ".join(lists) if lists else "Not listed")
        steps = {}
        if len(c["hulls"]) == 1 and el:
            for n, s in ((loop.get(c["hulls"][0]) or {}).get(el[0]) or {}).items():
                if n in LOOP_STEPS:
                    steps[n] = {"step": LOOP_STEPS[n], "state": s.get("state", ""), "date": s.get("date", ""),
                                "by": s.get("by", ""), "evidence": str(s.get("evidence", ""))[:400]}
        card = {"name": c["name"] or stem, "asset": stem, "mode": c["mode"], "elements": el,
                "party": c["mode"] in party or not el, "where": where, "lists": lists, "hulls": c["hulls"],
                "short": _field(text, "ShortDescription"), "desc": _field(text, "Description"),
                "scene": _field(text, "SceneName"),
                "players": [_int(text, "MinPlayersAllowed"), _int(text, "MaxPlayersAllowed")],
                "teams": [_int(text, "MinDomainsAllowed"), _int(text, "MaxDomainsAllowed")],
                "intensity": [_int(text, "MinIntensity"), _int(text, "MaxIntensity")],
                "golf": _field(text, "GolfScoring") == "1", "multiplayer": _field(text, "IsMultiplayer") == "1",
                "starts": _starting(text), "loop": steps,
                "path": str(path.relative_to(repo)) if path else ""}
        for k in {key(card["name"]), key(stem), key(c["mode"])}:
            out.setdefault(k, card)
    return out


def unique(cs: dict) -> list[dict]:
    seen, out = set(), []
    for c in cs.values():
        if id(c) not in seen:
            seen.add(id(c))
            out.append(c)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", help="one card, by display name, asset name or mode")
    a = ap.parse_args(argv)
    cs = cards()
    if a.name:
        c = cs.get(key(a.name))
        if not c:
            print(f"no card named {a.name}", file=sys.stderr)
            return 1
        print(json.dumps(c, indent=2, ensure_ascii=False))
    else:
        print(json.dumps(unique(cs), indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
