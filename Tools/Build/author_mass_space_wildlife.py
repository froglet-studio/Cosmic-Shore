#!/usr/bin/env python3
"""Write the Mass-Space standard's wildlife (Garrett, 2026-12-09) into every Mass-Space arcade game, from
mass_space_wildlife.json.

"please modify every mass-space arcade game to respect these changes for scoring and to give them more reasonable and
diverse ecology."

Assets/Resources/MassSpaceWildlife.asset (MassSpaceWildlifeSO) names the games and a varied roster of small
populations of the Mass and Space forms, cloned from the shipped Lifeforms configs into
Assets/_SO_Assets/Mass-Space Wildlife/. Cell.FaunaRoster swaps an arena's own species for it in those games (or adds it,
where the arena's creatures are a mechanic). The twin of author_charge_wildlife.py, which does the same for the Charge
games; a game is in one table or the other, never both.

    python3 Tools/Build/author_mass_space_wildlife.py            # write
    python3 Tools/Build/author_mass_space_wildlife.py --check    # fail if the tree differs from the table
    python3 Tools/Build/author_mass_space_wildlife.py --self-test
    python3 Tools/Build/author_mass_space_wildlife.py --report   # each game's arena species before, and the roster after
"""
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = Path(__file__).resolve().parents[2]
TABLE = ROOT / "Tools/Build/mass_space_wildlife.json"
CHARGE_TABLE = ROOT / "Tools/Build/charge_wildlife.json"
CARDS = "Assets/_SO_Assets/Games"
LIFEFORMS = ROOT / "Assets/_SO_Assets/Lifeforms"
SPECIES_DIR = "Assets/_SO_Assets/Mass-Space Wildlife"
ROSTER = "Assets/Resources/MassSpaceWildlife.asset"
SCRIPT = "Assets/_Scripts/ScriptableObjects/MassSpaceWildlifeSO.cs"
BASE_SCRIPT = "Assets/_Scripts/ScriptableObjects/WildlifeStandardSO.cs"
ELEMENT = {"Charge": 1, "Mass": 2, "Space": 3, "Time": 4}


def table():
    return json.loads(TABLE.read_text(encoding="utf-8"))


def species_asset(spec, lib):
    src = (LIFEFORMS / f"{spec['source']}.asset").read_text(encoding="utf-8")
    name = f"Mass-Space Wildlife {spec['name']}"
    text = re.sub(r"^  m_Name: .*$", f"  m_Name: {name}", src, count=1, flags=re.M)
    for field, value in (("InitialSpawnCount", spec["floor"]), ("PopulationSize", spec["floor"]),
                         ("MaxLivePopulation", spec["cap"])):
        text, n = re.subn(rf"^  {field}: \d+$", f"  {field}: {value}", text, count=1, flags=re.M)
        assert n == 1, f"{spec['source']}: no {field}"
    return f"{SPECIES_DIR}/{name}.asset", lib.guid(f"mass-space-wildlife/{spec['name']}"), text


def mode_of(game):
    card = (ROOT / CARDS / f"ArcadeGame{game}.asset").read_text(encoding="utf-8")
    return int(re.search(r"^  Mode: (\d+)$", card, re.M).group(1))


def build():
    import arcade_mode_lib as lib
    t = table()
    files = {}
    species = []
    files[SPECIES_DIR + ".meta"] = (f"fileFormatVersion: 2\nguid: {lib.guid('folder/' + SPECIES_DIR)}\n"
                                    f"folderAsset: yes\nDefaultImporter:\n  externalObjects: {{}}\n"
                                    f"  userData:\n  assetBundleName:\n  assetBundleVariant:\n")
    for spec in t["species"]:
        rel, g, text = species_asset(spec, lib)
        files[rel] = text
        files[rel + ".meta"] = lib.asset_meta_text(g)
        species.append(g)

    script_guid = lib.guid("script/MassSpaceWildlifeSO")
    files[SCRIPT + ".meta"] = lib.script_meta_text(script_guid)
    files[BASE_SCRIPT + ".meta"] = lib.script_meta_text(lib.guid("script/WildlifeStandardSO"))
    games = sorted(t["games"], key=mode_of)
    modes = "".join(f"  - {mode_of(gm)}\n" for gm in games)
    keep = "".join(f"  - {mode_of(gm)}\n" for gm in games if t["games"][gm].get("keep_arena_fauna"))
    files[ROSTER] = (lib.header_for(script_guid, "MassSpaceWildlife")
                     + "  Modes:\n" + modes
                     + ("  KeepArenaFaunaModes:\n" + keep if keep else "  KeepArenaFaunaModes: []\n")
                     + "  Species:\n" + "".join(f"  - {{fileID: 11400000, guid: {g}, type: 2}}\n" for g in species))
    files[ROSTER + ".meta"] = lib.asset_meta_text(lib.guid("mass-space-wildlife/roster"))
    return files


def is_mass_space(game):
    """The card's category, read the way ModeGenre reads it: its scoring rule's metric (Mass or Space), or one of the
    modes ModeGenre names (Tollway, Brood Rush)."""
    if game in ("Tollway", "BroodRush"):
        return True
    rule = ROOT / "Assets/_SO_Assets/Scoring Rules" / f"{game}ScoringRule.asset"
    if not rule.exists():
        return False
    m = re.search(r"^  metric: (\d+)$", rule.read_text(encoding="utf-8"), re.M)
    return bool(m) and int(m.group(1)) in (5, 6, 7, 10, 11, 12, 14)


def errors_in(t):
    errs = []
    caps = sum(s["cap"] for s in t["species"])
    if caps > 30:
        errs.append(f"the roster's live caps sum to {caps} (over 30): the wildlife would crowd out the pilots")
    quad = sum(s["cap"] for s in t["species"] if s["source"].startswith("QuadFish"))
    if quad * 5 > caps:
        errs.append("QuadFish over a fifth of the roster: Garrett asked for them toned way down")
    if len({s["source"].split(" Fauna")[0] for s in t["species"]}) < 6:
        errs.append("fewer than six kinds of creature: Garrett asked for variety")
    for s in t["species"]:
        if not (LIFEFORMS / f"{s['source']}.asset").exists():
            errs.append(f"no Lifeforms config {s['source']}")
        elif s["source"].split()[-1] not in ("Mass", "Space"):
            errs.append(f"{s['name']}: a Mass-Space game flies the Mass and Space forms, not {s['source']}")
        if not 1 <= s["floor"] <= s["cap"]:
            errs.append(f"{s['name']}: floor must be 1..cap")
    charge = set(json.loads(CHARGE_TABLE.read_text(encoding="utf-8"))["games"]) if CHARGE_TABLE.exists() else set()
    for gm in t["games"]:
        if not (ROOT / CARDS / f"ArcadeGame{gm}.asset").exists():
            errs.append(f"{gm}: no card")
            continue
        if gm in charge:
            errs.append(f"{gm}: also in charge_wildlife.json; a game flies one standard")
        if not is_mass_space(gm):
            errs.append(f"{gm}: not a Mass-Space game (its scoring rule's metric is not Mass or Space)")
    listed = set(t["games"]) | set(t.get("not_covered", {}))
    arcade = (ROOT / CARDS / "GameLists/ArcadeGames.asset").read_text(encoding="utf-8")
    for card in sorted((ROOT / CARDS).glob("ArcadeGame*.asset")):
        gm = card.stem[len("ArcadeGame"):]
        g = re.search(r"guid: (\w+)", (card.parent / (card.name + ".meta")).read_text(encoding="utf-8")).group(1)
        if g in arcade and is_mass_space(gm) and gm not in listed:
            errs.append(f"{gm}: a Mass-Space arcade game in neither 'games' nor 'not_covered'")
    return errs


def report():
    t = table()
    print(f"{len(t['games'])} games; roster: " + ", ".join(f"{s['name']} {s['floor']}-{s['cap']}" for s in t["species"]))
    print(f"seeded {sum(s['floor'] for s in t['species'])}, live cap {sum(s['cap'] for s in t['species'])}")
    for gm in sorted(t["games"]):
        how = "keeps its own creatures, plus the roster" if t["games"][gm].get("keep_arena_fauna") else "the roster"
        print(f"  {gm:14} {how}")
    for gm, why in t.get("not_covered", {}).items():
        print(f"  {gm:14} not covered: {why}")


def self_test():
    t = table()
    assert not errors_in(t), errors_in(t)
    quad = dict(t, species=[{"name": "Q", "source": "QuadFish Fauna Mass", "floor": 1, "cap": 9}])
    assert any("QuadFish" in e for e in errors_in(quad)), "a QuadFish-only roster passed"
    time = dict(t, species=t["species"] + [{"name": "T", "source": "Ray Fauna Time", "floor": 1, "cap": 1}])
    assert any("Mass and Space forms" in e for e in errors_in(time)), "a Time form passed"
    both = dict(t, games=dict(t["games"], Undertow={}))
    assert any("Undertow" in e for e in errors_in(both)), "a Charge game passed"
    missing = dict(t, games={k: v for k, v in t["games"].items() if k != "Haul"})
    assert any("Haul" in e for e in errors_in(missing)), "an uncovered Mass-Space game passed"
    print("self-test: OK")


def main():
    if "--self-test" in sys.argv:
        self_test()
        return
    if "--report" in sys.argv:
        report()
        return
    errs = errors_in(table())
    if errs:
        print("VALIDATION FAILED:")
        for e in errs:
            print("  -", e)
        sys.exit(1)
    files = build()
    changed = []
    for rel, content in files.items():
        full = ROOT / rel
        on_disk = full.read_text(encoding="utf-8") if full.exists() else None
        if on_disk != content:
            changed.append(rel)
    if "--check" in sys.argv:
        if changed:
            print(f"--check: {len(changed)} file(s) differ from mass_space_wildlife.json:")
            for c in changed:
                print("  -", c)
            sys.exit(1)
        print(f"--check: OK, {len(files)} file(s) match.")
        return
    for rel in changed:
        full = ROOT / rel
        full.parent.mkdir(parents=True, exist_ok=True)
        full.write_text(files[rel], encoding="utf-8", newline="\n")
        print("  wrote", rel)
    print(f"Wrote {len(changed)} of {len(files)} file(s).")


if __name__ == "__main__":
    main()
