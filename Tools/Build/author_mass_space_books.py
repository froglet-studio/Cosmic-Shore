#!/usr/bin/env python3
"""Put the Mass-Space build games on the volume books (Garrett, 2026-12-09), from mass_space_books.json.

"please modify every mass-space arcade game to respect these changes for scoring [...]"

Each listed game's scoring rule scores ScoringMetric.VolumeBooks (14): VC + VD on the books (IRoundStats.BooksTotal,
StatsManager mirrors GameDataSO.VolumeLedger into it), and its card says so in one authored line. The game's controller
ranks and snapshots through MassSpaceBooks, which follows the rule, so the rule asset is the one switch.

The rule and card are also owned by each mode's own generator, so the fill below runs inside
arcade_mode_lib.shared_fills: a mode generator's write and --check agree with this table.

    python3 Tools/Build/author_mass_space_books.py            # write
    python3 Tools/Build/author_mass_space_books.py --check    # fail if the tree differs from the table
    python3 Tools/Build/author_mass_space_books.py --self-test
"""
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = Path(__file__).resolve().parents[2]
TABLE = ROOT / "Tools/Build/mass_space_books.json"
RULES = "Assets/_SO_Assets/Scoring Rules"
CARDS = "Assets/_SO_Assets/Games"
HELPER = "Assets/_Scripts/Controller/Arcade/Scoring/MassSpaceBooks.cs"
VOLUME_REMAINING, VOLUME_BOOKS = 12, 14

_METRIC = re.compile(r"^  metric: (\d+)$", re.M)
_table = None


def table():
    global _table
    if _table is None:
        _table = json.loads(TABLE.read_text(encoding="utf-8"))
    return _table


def card_line(t=None):
    t = t or table()
    line = t["card_line"]
    assert not re.search(r": |#|'|\"|^[-?\[\]{}&*!|>%@`]", line), f"needs YAML quoting, reword it: {line!r}"
    return line


def with_books_metric(text):
    """A scoring rule's YAML scoring the books. Only a rule on volume standing (or already on the books) moves."""
    m = _METRIC.search(text)
    assert m, "no metric line"
    assert int(m.group(1)) in (VOLUME_REMAINING, VOLUME_BOOKS), f"metric {m.group(1)} is not volume standing"
    return text[:m.start()] + f"  metric: {VOLUME_BOOKS}" + text[m.end():]


def fill(rel, content):
    """`content` (a file a mode generator emits) with what this table owns in it. Other files come back unchanged."""
    rel = rel.replace(os.sep, "/")
    try:
        t = table()
    except (OSError, ValueError):
        return content
    m = re.match(rf"{re.escape(RULES)}/(\w+)ScoringRule\.asset$", rel)
    if m and m.group(1) in t["games"]:
        return with_books_metric(content)
    m = re.match(rf"{re.escape(CARDS)}/ArcadeGame(\w+)\.asset$", rel)
    if m and m.group(1) in t["games"]:
        import author_charge_wildlife as acw
        return acw.with_card_line(content, card_line(t))
    return content


def build():
    import arcade_mode_lib as lib
    t = table()
    files = {HELPER + ".meta": lib.script_meta_text(lib.guid("script/MassSpaceBooks"))}
    for gm in t["games"]:
        for rel in (f"{RULES}/{gm}ScoringRule.asset", f"{CARDS}/ArcadeGame{gm}.asset"):
            files[rel] = fill(rel, (ROOT / rel).read_text(encoding="utf-8"))
    return files


def errors_in(t):
    errs = []
    for gm in t["games"]:
        rule = ROOT / RULES / f"{gm}ScoringRule.asset"
        if not rule.exists():
            errs.append(f"{gm}: no scoring rule asset")
            continue
        m = _METRIC.search(rule.read_text(encoding="utf-8"))
        if not m or int(m.group(1)) not in (VOLUME_REMAINING, VOLUME_BOOKS):
            errs.append(f"{gm}: its rule is not scored on volume standing; the books replace only that")
        if not (ROOT / CARDS / f"ArcadeGame{gm}.asset").exists():
            errs.append(f"{gm}: no card")
        if gm in t.get("pending", {}):
            errs.append(f"{gm}: both moved and pending")
    return errs


def self_test():
    rule = "  m_EditorClassIdentifier:\n  metric: 12\n  golfRules: 0\n"
    once = with_books_metric(rule)
    assert "  metric: 14\n" in once and with_books_metric(once) == once, once
    try:
        with_books_metric(rule.replace("metric: 12", "metric: 5"))
        raise AssertionError("a PrismsDestroyed rule was moved onto the books")
    except AssertionError as e:
        assert "not volume standing" in str(e), e
    assert fill(f"{RULES}/RampageScoringRule.asset", rule) == rule, "an unlisted rule changed"
    assert fill(f"{RULES}/PalisadeScoringRule.asset", rule) == once
    card = "  DisplayName: X\n  Description: 'Build, it''s fun.'\n  ShortDescription: Hi\n"
    c1 = fill(f"{CARDS}/ArcadeGamePalisade.asset", card)
    assert c1.endswith(f"\n    {card_line()}'\n  ShortDescription: Hi\n"), c1
    assert fill(f"{CARDS}/ArcadeGamePalisade.asset", c1) == c1, "card fill is not idempotent"
    assert not errors_in(table()), errors_in(table())
    print("self-test: OK")


def main():
    if "--self-test" in sys.argv:
        self_test()
        return
    errs = errors_in(table())
    if errs:
        print("VALIDATION FAILED:")
        for e in errs:
            print("  -", e)
        sys.exit(1)
    files = build()
    changed = [rel for rel, c in files.items()
               if not (ROOT / rel).exists() or (ROOT / rel).read_text(encoding="utf-8") != c]
    if "--check" in sys.argv:
        if changed:
            print(f"--check: {len(changed)} file(s) differ from mass_space_books.json:")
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
