#!/usr/bin/env python3
"""Write the Diorama card's acts: Assets/_SO_Assets/Arcade Game Config/CardActLibrary.asset (CardActLibrarySO).

Frogma Rev 132 M3, picked by Shombith 2026-11-29 ("Lets build m3 + dioroma"; Docs/MENU_REDESIGN_B.md section 222.5):
every arcade card is three planes - the level's own picture at the back, a prop in the middle, the hull in front - and
on hover or pad focus the planes part and the hull acts out the mode (KitDioramaAct).

Two tables:
  LOOKS (here): how each kind of act moves - the hull's path, the prop, the shot, the panes - in the board's card units
         (341 x 296, y down), copied from the board's paths (Docs/MenuRedesignB/rounds/r130_card_pictures.py PATHS).
  Tools/Build/card_acts.json: which act and word each card plays, keyed by its SO_ArcadeGame asset.

    python3 Tools/Build/author_card_acts.py              # write the asset
    python3 Tools/Build/author_card_acts.py --check      # fail if the asset drifted from the tables
    python3 Tools/Build/author_card_acts.py --self-test  # prove the validation fires
"""
import argparse
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TABLE = os.path.join(ROOT, "Tools", "Build", "card_acts.json")
CARDS = os.path.join(ROOT, "Assets", "_SO_Assets", "Games")
OUT = "Assets/_SO_Assets/Arcade Game Config/CardActLibrary.asset"
SCRIPT = "Assets/_Scripts/UI/Kit/CardActLibrarySO.cs"
KINDS = {"None": 0, "Reach": 1, "Gate": 2, "Score": 3, "Shoot": 4, "Smash": 5, "Ram": 6}
MAX_WORD = 10
PERIOD = 2.6
REFERENCE = (341, 296)


def meta_guid(rel):
    with open(os.path.join(ROOT, rel + ".meta")) as f:
        return re.search(r"^guid: ([0-9a-f]{32})", f.read(), re.M).group(1)


def kit(name):
    return meta_guid(f"Assets/_Graphics/UI/Kit/{name}.png")


def line(p0, p1):
    """A straight segment as a cubic Bezier."""
    (x0, y0), (x1, y1) = p0, p1
    return [p0, (x0 + (x1 - x0) / 3, y0 + (y1 - y0) / 3), (x0 + 2 * (x1 - x0) / 3, y0 + 2 * (y1 - y0) / 3), p1]


HEDGE = [(214 + (k % 2) * 16 + 7, 64 + k * 11 + 5) for k in range(10)]
HEDGE_FLY = [(40 + (k * 7) % 30, (k - 5) * 9) for k in range(10)]


def looks():
    hoop, ball, crystal, box = kit("kit_hoop_line"), kit("kit_ring_fill"), kit("kit_diamond_line"), kit("kit_box_line")
    base = dict(hull=[], target=(0, 0), target_sprite=None, target_size=(40, 72), rival=False, bursts=False,
                fly=(0, 0), spin=0, shot=[], shot_sprite=None, shot_size=(16, 16), shots=0, window=(0.4, 0.72),
                stagger=0, homes=[], piece_fly=[], piece_sprite=None, piece_size=(14, 10), impact=0.7, word_at=(0, 0))
    out = {
        # No act: the hull drifts a little while the planes part.
        "None": dict(hull=[(64, 150), (90, 142), (118, 134), (146, 128)], target=(146, 128), impact=1.0),
        # Skim Race: the hull skims the trail to the crystal and takes it.
        "Reach": dict(hull=[(36, 170), (80, 150), (110, 100), (160, 90), (210, 80), (240, 64), (268, 52)],
                      target=(284, 42), target_sprite=crystal, target_size=(28, 36), bursts=True, impact=0.62,
                      word_at=(236, 22)),
        # A ring race: the hull threads the ring.
        "Gate": dict(hull=[(40, 170), (100, 150), (160, 110), (200, 92), (240, 76), (280, 60), (320, 40)],
                     target=(200, 92), target_sprite=hoop, target_size=(30, 56), impact=0.35, word_at=(200, 36)),
        # Scarab Scramble: the hull bats the ball through the hoop.
        "Score": dict(hull=[(44, 162), (80, 150), (110, 124), (140, 120)], target=(286, 74), target_sprite=hoop,
                      shot=[(150, 118), (190, 108), (240, 90), (276, 76)], shot_sprite=ball, shot_size=(18, 18),
                      shots=1, window=(0.4, 0.72), impact=0.72, word_at=(276, 22)),
        # Dog Fight: the hull fires a volley on a rival.
        "Shoot": dict(hull=[(44, 160), (80, 140), (100, 122), (120, 114)], target=(268, 76), target_size=(64, 64),
                      rival=True, shot=line((148, 106), (240, 76)), shot_sprite=ball, shot_size=(6, 6), shots=3,
                      window=(0.2, 0.52), stagger=0.04, impact=0.56, word_at=(280, 24)),
        # Headlong: the hull ploughs straight through the hedge.
        "Smash": dict(hull=line((40, 118), (300, 118)), target=(228, 118), homes=HEDGE, piece_fly=HEDGE_FLY,
                      piece_sprite=box, impact=0.42, word_at=(236, 40)),
        # Joust: the hull rams a rival off.
        "Ram": dict(hull=[(44, 150), (100, 140), (160, 110), (220, 96)], target=(262, 86), target_size=(64, 64),
                    rival=True, fly=(60, -50), spin=200, impact=0.62, word_at=(262, 30)),
    }
    return {k: {**base, **v} for k, v in out.items()}


def v2(p):
    return "{x: %s, y: %s}" % (fmt(p[0]), fmt(p[1]))


def fmt(x):
    x = round(float(x), 4)
    return str(int(x)) if x == int(x) else repr(x)


def arr(name, pts, ind="    "):
    if not pts:
        return f"{ind}{name}: []\n"
    return f"{ind}{name}:\n" + "".join(f"{ind}- {v2(p)}\n" for p in pts)


def sprite(g):
    return "{fileID: 21300000, guid: %s, type: 3}" % g if g else "{fileID: 0}"


def yaml_word(w):
    return "''" if w == "" else ("'%s'" % w.replace("'", "''") if re.search(r"[:#+'\"{}\[\],&*!|>%@`-]", w[:1] + w) else w)


def load_table():
    with open(TABLE) as f:
        return json.load(f)["acts"]


def mode_of(stem):
    path = os.path.join(CARDS, stem + ".asset")
    with open(path) as f:
        m = re.search(r"^  Mode: (\d+)$", f.read(), re.M)
    return int(m.group(1)) if m else None


def validate(acts):
    errors = []
    for stem, a in acts.items():
        if a.get("kind") not in KINDS:
            errors.append(f"{stem}: kind {a.get('kind')!r} is not one of {sorted(KINDS)}")
        w = a.get("word", "")
        if len(w) > MAX_WORD:
            errors.append(f"{stem}: word {w!r} is longer than {MAX_WORD}")
        if not os.path.exists(os.path.join(CARDS, stem + ".asset")):
            errors.append(f"{stem}: no such card in {os.path.relpath(CARDS, ROOT)}")
        elif mode_of(stem) is None:
            errors.append(f"{stem}: the card names no Mode")
    modes = [mode_of(s) for s in acts if os.path.exists(os.path.join(CARDS, s + ".asset"))]
    if len(modes) != len(set(modes)):
        errors.append("two cards in the table share a Mode")
    return errors


def render(acts):
    body = ["%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n--- !u!114 &11400000\nMonoBehaviour:\n"
            "  m_ObjectHideFlags: 0\n  m_CorrespondingSourceObject: {fileID: 0}\n  m_PrefabInstance: {fileID: 0}\n"
            "  m_PrefabAsset: {fileID: 0}\n  m_GameObject: {fileID: 0}\n  m_Enabled: 1\n  m_EditorHideFlags: 0\n"
            f"  m_Script: {{fileID: 11500000, guid: {meta_guid(SCRIPT)}, type: 3}}\n"
            "  m_Name: CardActLibrary\n  m_EditorClassIdentifier: \n"
            f"  Period: {PERIOD}\n  ReferenceSize: {v2(REFERENCE)}\n  Looks:\n"]
    for kind, L in looks().items():
        body.append(
            f"  - Kind: {KINDS[kind]}\n" + arr("HullPath", L["hull"]) +
            f"    Target: {v2(L['target'])}\n    TargetSprite: {sprite(L['target_sprite'])}\n"
            f"    TargetSize: {v2(L['target_size'])}\n    TargetIsRival: {int(L['rival'])}\n"
            f"    TargetBursts: {int(L['bursts'])}\n    TargetFly: {v2(L['fly'])}\n    TargetSpin: {fmt(L['spin'])}\n"
            + arr("ShotPath", L["shot"]) +
            f"    ShotSprite: {sprite(L['shot_sprite'])}\n    ShotSize: {v2(L['shot_size'])}\n"
            f"    ShotCount: {L['shots']}\n    ShotWindow: {v2(L['window'])}\n    ShotStagger: {fmt(L['stagger'])}\n"
            + arr("PieceHomes", L["homes"]) + arr("PieceFly", L["piece_fly"]) +
            f"    PieceSprite: {sprite(L['piece_sprite'])}\n    PieceSize: {v2(L['piece_size'])}\n"
            f"    Impact: {fmt(L['impact'])}\n    WordAt: {v2(L['word_at'])}\n")
    body.append("  Modes:\n")
    for stem in sorted(acts, key=mode_of):
        a = acts[stem]
        body.append(f"  - Mode: {mode_of(stem)}\n    Kind: {KINDS[a['kind']]}\n    Word: {yaml_word(a.get('word', ''))}\n")
    return "".join(body)


def meta():
    g = hashlib.md5(b"CosmicShore/UI/CardActLibrary").hexdigest()
    return (f"fileFormatVersion: 2\nguid: {g}\nNativeFormatImporter:\n  externalObjects: {{}}\n"
            "  mainObjectFileID: 11400000\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")


def outputs():
    acts = load_table()
    errors = validate(acts)
    if errors:
        sys.exit("card acts: INVALID\n  " + "\n  ".join(errors))
    return {OUT: render(acts), OUT + ".meta": meta()}


def self_test():
    acts = load_table()
    assert not validate(acts), validate(acts)
    stem = next(iter(acts))
    plants = {
        "an unknown kind": {**acts, stem: {**acts[stem], "kind": "Dance"}},
        "a long word": {**acts, stem: {**acts[stem], "word": "Spectacular"}},
        "a missing card": {**acts, "ArcadeGameNoSuchMode": {"kind": "Reach", "word": ""}},
    }
    for name, table in plants.items():
        assert validate(table), f"self-test: {name} was not caught"
    text = render(acts)
    assert text.count("  - Kind: ") == len(KINDS), "self-test: one look per kind"
    assert text.count("  - Mode: ") == len(acts), "self-test: one entry per card"
    assert yaml_word("+1") == "'+1'" and yaml_word("") == "''" and yaml_word("First") == "First"
    print(f"self-test OK: {len(plants)} planted defects caught, {len(KINDS)} looks, {len(acts)} cards")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return 0
    files = outputs()
    drift = [rel for rel, text in files.items()
             if not os.path.exists(os.path.join(ROOT, rel)) or open(os.path.join(ROOT, rel)).read() != text]
    if args.check:
        if drift:
            print("card acts: DRIFT " + ", ".join(drift) + " - run without --check")
            return 1
        print(f"card acts: OK {len(load_table())} cards")
        return 0
    for rel in drift:
        with open(os.path.join(ROOT, rel), "w", newline="\n") as f:
            f.write(files[rel])
    print(f"card acts: wrote {len(drift)} file(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
