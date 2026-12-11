#!/usr/bin/env python3
"""Write the Charge standard (Garrett, 2026-12-09) into every Charge arcade game, from charge_wildlife.json.

"The arcade charge games are all quite fun, but we need to standardize them all and ensure that every charge game has
some fauna that players can score small points off of in order to end a game between two highly defensive opponents.
so other vessels should be worth more points [...] the fauna in the scarab charge game are too numerous and easy [...]
lets really tone down the quad fish and start using the new manta fauna and others."

Two halves, one table:
  * POINTS: each listed game's scoring rule gets `creaturesPerPayout` (the table's creatures_per_hit) and
    `creaturePayoutPoints` (that game's signature hit), so N creature kills pay one hit (ScoringRuleSO,
    CombatHitScoring.CreditCreatureKill). Its card gets one authored line saying so.
  * WILDLIFE: Assets/Resources/ChargeWildlife.asset (ChargeWildlifeSO) names the games and a varied roster of small
    populations, cloned from the shipped Lifeforms configs into Assets/_SO_Assets/Charge Wildlife/. Cell.FaunaRoster
    swaps an arena's own species for it in those games (or adds it, where the arena's creatures are a mechanic).

The rule and card fields are also owned by each mode's own generator, so the fill below runs inside
arcade_mode_lib.shared_fills: a mode generator's write and --check agree with this table.

    python3 Tools/Build/author_charge_wildlife.py            # write
    python3 Tools/Build/author_charge_wildlife.py --check    # fail if the tree differs from the table
    python3 Tools/Build/author_charge_wildlife.py --self-test
    python3 Tools/Build/author_charge_wildlife.py --report   # kills a team needs to win on wildlife alone, per game
"""
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = Path(__file__).resolve().parents[2]
TABLE = ROOT / "Tools/Build/charge_wildlife.json"
RULES = "Assets/_SO_Assets/Scoring Rules"
CARDS = "Assets/_SO_Assets/Games"
LIFEFORMS = ROOT / "Assets/_SO_Assets/Lifeforms"
SPECIES_DIR = "Assets/_SO_Assets/Charge Wildlife"
ROSTER = "Assets/Resources/ChargeWildlife.asset"
SCRIPT = "Assets/_Scripts/ScriptableObjects/ChargeWildlifeSO.cs"
OVERRIDES = ROOT / "Assets/Resources/EndConditionOverrides.asset"

_GOLF = re.compile(r"^  golfRules: \d+\n", re.M)
_OURS = re.compile(r"^  creaturesPerPayout: \d+\n  creaturePayoutPoints: \d+\n", re.M)
_DESC = re.compile(r"^  Description:.*\n(?:    .*\n)*", re.M)

_table = None


def table():
    global _table
    if _table is None:
        _table = json.loads(TABLE.read_text(encoding="utf-8"))
    return _table


def card_line(t=None):
    t = t or table()
    line = t["card_line"].replace("{n}", str(t["creatures_per_hit"]))
    assert not re.search(r": |#|^[-?\[\]{}&*!|>%@`'\"]", line), f"needs YAML quoting, reword it: {line!r}"
    return line


# ── the fills (also called by arcade_mode_lib.shared_fills) ─────────────────────────────────────────────────────────

def with_rule_fields(text, per, points):
    """A scoring rule's YAML with the two wildlife fields right after golfRules (the base class declares them there,
    so that is where Unity serializes them)."""
    block = f"  creaturesPerPayout: {per}\n  creaturePayoutPoints: {points}\n"
    text = _OURS.sub("", text)
    m = _GOLF.search(text)
    assert m, "no golfRules line to place the wildlife fields after"
    return text[:m.end()] + block + text[m.end():]


def with_card_line(text, line):
    """A card's YAML with `line` as the last sentence of its Description (once)."""
    m = _DESC.search(text)
    assert m, "no Description field"
    block = m.group(0)
    misplaced = f"'\n    {line}\n"
    if block.startswith("  Description: '") and block.endswith(misplaced):
        # Written after the closing quote by the first version of this fill: move it inside.
        return text[:m.start()] + block[:-len(misplaced)] + f"\n    {line}'\n" + text[m.end():]
    if line in " ".join(l.strip() for l in block.splitlines()):
        return text
    # A single-quoted Description ends on its closing quote: the line goes INSIDE it (a folded continuation), or the
    # card is no longer YAML (a line after a closed scalar). The line itself carries no quote (card_line asserts it).
    if block.startswith("  Description: '") and block.rstrip("\n").endswith("'"):
        body = block.rstrip("\n")[:-1]
        return text[:m.start()] + body + f"\n    {line}'\n" + text[m.end():]
    return text[:m.end()] + f"    {line}\n" + text[m.end():]


def fill(rel, content):
    """`content` (a file a mode generator emits) with what this table owns in it. Other files come back unchanged."""
    rel = rel.replace(os.sep, "/")
    try:
        t = table()
    except (OSError, ValueError):
        return content
    m = re.match(rf"{re.escape(RULES)}/(\w+)ScoringRule\.asset$", rel)
    if m and m.group(1) in t["games"]:
        return with_rule_fields(content, t["creatures_per_hit"], t["games"][m.group(1)]["payout"])
    m = re.match(rf"{re.escape(CARDS)}/ArcadeGame(\w+)\.asset$", rel)
    if m and m.group(1) in t["games"]:
        return with_card_line(content, card_line(t))
    return content


# ── the authored files ───────────────────────────────────────────────────────────────────────────────────────────────

def species_asset(spec, lib):
    src = (LIFEFORMS / f"{spec['source']}.asset").read_text(encoding="utf-8")
    name = f"Charge Wildlife {spec['name']}"
    text = re.sub(r"^  m_Name: .*$", f"  m_Name: {name}", src, count=1, flags=re.M)
    for field, value in (("InitialSpawnCount", spec["floor"]), ("PopulationSize", spec["floor"]),
                         ("MaxLivePopulation", spec["cap"])):
        text, n = re.subn(rf"^  {field}: \d+$", f"  {field}: {value}", text, count=1, flags=re.M)
        assert n == 1, f"{spec['source']}: no {field}"
    return f"{SPECIES_DIR}/{name}.asset", lib.guid(f"charge-wildlife/{spec['name']}"), text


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

    script_guid = lib.guid("script/ChargeWildlifeSO")
    files[SCRIPT + ".meta"] = lib.script_meta_text(script_guid)
    games = sorted(t["games"])
    modes = "".join(f"  - {mode_of(gm)}\n" for gm in games)
    keep = "".join(f"  - {mode_of(gm)}\n" for gm in games if t["games"][gm].get("keep_arena_fauna"))
    files[ROSTER] = (lib.header_for(script_guid, "ChargeWildlife")
                     + "  Modes:\n" + modes
                     + ("  KeepArenaFaunaModes:\n" + keep if keep else "  KeepArenaFaunaModes: []\n")
                     + "  Species:\n" + "".join(f"  - {{fileID: 11400000, guid: {g}, type: 2}}\n" for g in species))
    files[ROSTER + ".meta"] = lib.asset_meta_text(lib.guid("charge-wildlife/roster"))

    for gm in games:
        for rel in (f"{RULES}/{gm}ScoringRule.asset", f"{CARDS}/ArcadeGame{gm}.asset"):
            files[rel] = fill(rel, (ROOT / rel).read_text(encoding="utf-8"))
    return files


def errors_in(t):
    errs = []
    if t["creatures_per_hit"] < 2:
        errs.append("creatures_per_hit under 2: a creature would be worth a whole hit on a pilot")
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
        if not 1 <= s["floor"] <= s["cap"]:
            errs.append(f"{s['name']}: floor must be 1..cap")
    for gm, row in t["games"].items():
        if row["payout"] < 1:
            errs.append(f"{gm}: payout under 1")
        if not (ROOT / RULES / f"{gm}ScoringRule.asset").exists():
            errs.append(f"{gm}: no scoring rule asset")
        if not (ROOT / CARDS / f"ArcadeGame{gm}.asset").exists():
            errs.append(f"{gm}: no card")
    return errs


def report():
    """Kills a team needs to reach each game's target on wildlife alone, at the shipped targets (I1 column)."""
    t = table()
    ov = OVERRIDES.read_text(encoding="utf-8") if OVERRIDES.exists() else ""
    print(f"{'game':12} {'payout':>6} {'target':>6} {'kills to win on wildlife alone':>32}")
    for gm in sorted(t["games"]):
        m = re.search(rf"^  {gm[0].lower() + gm[1:]}\w*Target: (\d+)$", ov, re.M)
        target = int(m.group(1)) if m else None
        pay = t["games"][gm]["payout"]
        kills = "?" if target is None else -(-target // pay) * t["creatures_per_hit"]
        print(f"{gm:12} {pay:>6} {str(target or '?'):>6} {kills:>32}")


def self_test():
    rule = ("  m_EditorClassIdentifier:\n  metric: 8\n  golfRules: 1\n  strikePoints: 1\n")
    once = with_rule_fields(rule, 5, 1)
    assert "  golfRules: 1\n  creaturesPerPayout: 5\n  creaturePayoutPoints: 1\n  strikePoints: 1\n" in once, once
    assert with_rule_fields(once, 5, 1) == once, "rule fill is not idempotent"
    assert "creaturePayoutPoints: 3" in with_rule_fields(once, 5, 3), "rule fill does not retune"
    card = "  DisplayName: X\n  Description: Hit them.\n    Twice.\n  ShortDescription: Hi\n"
    c1 = with_card_line(card, "Creatures score too.")
    assert c1 == "  DisplayName: X\n  Description: Hit them.\n    Twice.\n    Creatures score too.\n  ShortDescription: Hi\n", c1
    assert with_card_line(c1, "Creatures score too.") == c1, "card fill is not idempotent"
    quoted = "  Description: 'Hit them, it''s fun.\n    Twice.'\n  ShortDescription: Hi\n"
    q1 = with_card_line(quoted, "Creatures score too.")
    assert q1 == "  Description: 'Hit them, it''s fun.\n    Twice.\n    Creatures score too.'\n  ShortDescription: Hi\n", q1
    assert with_card_line(q1, "Creatures score too.") == q1, "quoted card fill is not idempotent"
    broken = "  Description: 'Hit them.\n    Twice.'\n    Creatures score too.\n  ShortDescription: Hi\n"
    assert with_card_line(broken, "Creatures score too.") == \
        "  Description: 'Hit them.\n    Twice.\n    Creatures score too.'\n  ShortDescription: Hi\n", "a misplaced line stayed"
    bad = dict(table(), creatures_per_hit=1)
    assert any("creatures_per_hit" in e for e in errors_in(bad)), "a 1:1 ratio passed"
    quad = dict(table(), species=[{"name": "Q", "source": "QuadFish Fauna Time", "floor": 1, "cap": 9}])
    assert any("QuadFish" in e for e in errors_in(quad)), "a QuadFish-only roster passed"
    assert fill("Assets/_SO_Assets/Scoring Rules/RegattaScoringRule.asset", rule) == rule, "an unlisted rule changed"
    assert not errors_in(table()), errors_in(table())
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
            print(f"--check: {len(changed)} file(s) differ from charge_wildlife.json:")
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
