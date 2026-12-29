#!/usr/bin/env python3
"""A vessel's identity: the player-facing words and the controls it supports, beside the engineer's ability matrix.

The vessel workbench (vessels.html) shows and edits these boxes for every vessel; a change to them is a rework like
any other (change key `vessel`, the `vessel_fields` of Docs/LoopAtlas/model/rework.yaml). The loop model keeps the
Current values in the vessel's own file (`Docs/LoopAtlas/model/fleet/<Vessel>.yaml`, key `identity`):

  playerPitch  the description players read on the vessel's card (the class asset's Description, SO_Class_<V>.asset)
  superlative  the one thing it is the most of ("the fastest hull in the fleet")
  vibe         how it feels to fly, in a few words
  identity     who it is in the fleet and who picks it
  controls     the control schemes it supports (ids from rework.yaml `controls`)

`playerPitch` and `controls` also live in the game, so this reads them from the shipped files and the workbench says where
the model and the game disagree (the same drift notes the ability matrix has):
  playerPitch <- Assets/_SO_Assets/Classes/SO_Class_<V>.asset  Description
  controls  <- one stick or two (the transformer that sets IsSingleStickControls), the phone's profile
               (Tools/Build/author_touch_profiles.py: tilt steering or the one-to-one gyro roll), mouse and keyboard
               as InputController picks them (one mouse on a one-stick hull, two mice on a two-stick hull).

  python3 Tools/Build/vessel_identity.py              # print what the game says, vessel by vessel
  python3 Tools/Build/vessel_identity.py --drift      # where the model's identity and the game disagree
  python3 Tools/Build/vessel_identity.py --seed       # write the game's player pitch and controls into fleet/*.yaml where empty
"""
from __future__ import annotations

import argparse
import functools
import glob
import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
FLEET_DIR = REPO / "Docs" / "LoopAtlas" / "model" / "fleet"
FIELDS = ("playerPitch", "superlative", "vibe", "identity", "controls")


def _unescape(body: str) -> str:
    esc = {"n": "\n", "t": "\t", '"': '"', "\\": "\\", "/": "/", "0": "\0"}
    return re.sub(r"\\(?:u([0-9a-fA-F]{4})|(.))",
                  lambda m: chr(int(m.group(1), 16)) if m.group(1) else esc.get(m.group(2), m.group(0)), body)


def _scalar(text: str, key: str) -> str:
    """A top-level (2-space) scalar of a Unity asset, folded lines joined, quotes undone (as fleet_codex.py reads it)."""
    m = re.search(rf"^  {key}:[ ]?(.*(?:\n    .*)*)", text, re.M)
    if not m:
        return ""
    raw = " ".join(part.strip() for part in m.group(1).split("\n")).strip()
    if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in "'\"":
        raw = raw[1:-1].replace("''", "'") if raw[0] == "'" else _unescape(raw[1:-1])
    return raw


def pitch(vessel: str, repo: Path = REPO) -> str:
    p = repo / "Assets" / "_SO_Assets" / "Classes" / f"SO_Class_{vessel}.asset"
    return _scalar(p.read_text(encoding="utf-8"), "Description") if p.exists() else ""


@functools.lru_cache(maxsize=4)
def _scripts(repo: Path):
    """(class -> base class, script guid -> class, the classes that always set IsSingleStickControls = true)."""
    bases, by_guid, one = {}, {}, set()
    for cs in glob.glob(str(repo / "Assets" / "_Scripts" / "**" / "*.cs"), recursive=True):
        try:
            text = open(cs, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        for name, base in re.findall(r"\bclass\s+(\w+)\s*(?:<[^>]*>)?\s*:\s*([\w.]+)", text):
            bases.setdefault(name, base.split(".")[-1])
        # a transformer that sets it outright (the Gun transformer sets it only with its trigger throttle: not counted)
        if any("IsSingleStickControls = true" in ln and "if " not in ln for ln in text.splitlines()):
            one.add(os.path.basename(cs)[:-3])
        meta = cs + ".meta"
        if os.path.exists(meta):
            m = re.search(r"^guid: (\w+)", open(meta, encoding="utf-8").read(400), re.M)
            if m:
                by_guid[m.group(1)] = os.path.basename(cs)[:-3]
    return bases, by_guid, frozenset(one)


def one_stick(vessel: str, repo: Path = REPO) -> bool | None:
    """True when the vessel steers off one stick, False for two, None when its prefab is not here."""
    path = repo / "Assets" / "_Prefabs" / "Spacevessels" / f"{vessel}.prefab"
    if not path.exists():
        return None
    bases, by_guid, one = _scripts(repo)
    for g in set(re.findall(r"m_Script: \{fileID: 11500000, guid: (\w+)", path.read_text(encoding="utf-8"))):
        name, seen = by_guid.get(g), set()
        if not name or "Transformer" not in name:
            continue
        while name and name not in seen:
            if name in one:
                return True
            seen.add(name)
            name = bases.get(name)
    return False


def _touch(repo: Path) -> dict:
    sys.path.insert(0, str(repo / "Tools" / "Build"))
    try:
        import author_touch_profiles as atp  # noqa: PLC0415
    except Exception:  # noqa: BLE001  (the phone table is optional: then gyro is not claimed)
        return {}
    by_value = {v: k for k, v in atp.VESSEL.items()}
    return {by_value[p["vessel"]]: p for p in atp.PROFILES if p["vessel"] in by_value}


def controls(vessel: str, repo: Path = REPO, touch: dict | None = None) -> list[str]:
    """The control schemes the game gives this vessel today, as rework.yaml `controls` ids."""
    os_ = one_stick(vessel, repo)
    if os_ is None:
        return []
    out = ["one-stick", "one-mouse", "keyboard", "one-thumb"] if os_ else ["two-stick", "two-mice", "keyboard", "two-thumbs"]
    p = (touch if touch is not None else _touch(repo)).get(vessel) or {}
    if p.get("tiltSteer") or p.get("tiltRoll"):
        out.append("gyro")
    return out


def game(repo: Path = REPO, vessels=None) -> dict:
    """{vessel: {playerPitch, controls}} as the game ships it."""
    touch = _touch(repo)
    names = vessels or sorted(p.stem for p in FLEET_DIR.glob("*.yaml"))
    return {v: {"playerPitch": pitch(v, repo), "controls": controls(v, repo, touch)} for v in names}


def as_list(val) -> list[str]:
    """controls as a list, from a list or the comma-separated text a rework carries."""
    if isinstance(val, list):
        return [str(x).strip() for x in val if str(x).strip()]
    return [x.strip() for x in str(val or "").split(",") if x.strip()]


def drift(model_identity: dict, shipped: dict, labels: dict | None = None) -> list[str]:
    """Where the model's identity and the game disagree, one line each (empty model fields are not drift)."""
    out, labels = [], labels or {}
    mi = model_identity or {}
    if mi.get("playerPitch") and shipped.get("playerPitch") and mi["playerPitch"].strip() != shipped["playerPitch"].strip():
        out.append("The card in the game reads differently: " + shipped["playerPitch"])
    if mi.get("controls") and shipped.get("controls"):
        want, have = set(as_list(mi["controls"])), set(shipped["controls"])
        if want - have:
            out.append("Not in the game yet: " + ", ".join(labels.get(c, c) for c in sorted(want - have)))
        if have - want:
            out.append("The game also supports: " + ", ".join(labels.get(c, c) for c in sorted(have - want)))
    return out


def seed(repo: Path = REPO) -> list[str]:
    """Write the game's pitch and controls into each fleet/<V>.yaml `identity` where the model has none. Edits the
    text (keeps comments and layout): the identity block goes right after `label:`."""
    import yaml  # noqa: PLC0415
    done = []
    for path in sorted(FLEET_DIR.glob("*.yaml")):
        text = path.read_text(encoding="utf-8")
        data = yaml.safe_load(text)
        if data.get("identity"):
            continue
        g = game(repo, [path.stem])[path.stem]
        block = {k: v for k, v in (("playerPitch", g["playerPitch"]), ("controls", g["controls"])) if v}
        if not block:
            continue
        dumped = yaml.safe_dump({"identity": block}, sort_keys=False, allow_unicode=True, width=118)
        new, n = re.subn(r"^(label: .*\n)", lambda m: m.group(1) + dumped, text, count=1, flags=re.M)
        if not n:
            continue
        path.write_text(new, encoding="utf-8")
        done.append(path.stem)
    return done


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--drift", action="store_true", help="where the model's identity and the game disagree")
    ap.add_argument("--seed", action="store_true", help="write the game's pitch and controls where the model has none")
    a = ap.parse_args(argv)
    if a.seed:
        print("seeded: " + (", ".join(seed()) or "nothing (every vessel has an identity)"))
        return 0
    import yaml  # noqa: PLC0415
    bad = 0
    for v, g in game().items():
        if a.drift:
            mi = (yaml.safe_load((FLEET_DIR / f"{v}.yaml").read_text(encoding="utf-8")) or {}).get("identity") or {}
            for line in drift(mi, g):
                print(f"{v}: {line}")
                bad += 1
        else:
            print(f"{v}: {', '.join(g['controls']) or '(no prefab)'}\n    {g["playerPitch"] or "(no card description)"}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
