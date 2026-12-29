#!/usr/bin/env python3
"""hud_icons.py - which ability icon the game shows for each vessel and element, read from the HUD prefabs.

The Hangar's ability rows and the in-flight ability lockup both take a vessel's icons from its HUD prefab
(`VesselHUDView.abilityIcons`: element -> an Image; `HangarAbilitiesPage` calls `hud.TryGetAbilityIcon`), so this is
the one source the Fleet Codex, the Hangar and the atlas workbench should agree on. A READER: it writes nothing.

    python3 Tools/Build/hud_icons.py [--hull Squirrel] [--json]

For each hull: {Element: {"sprite": path | None, "parts": [paths of child sprites, for a card drawn as a pair or
live parts], "upgraded": path | None, "prefab": path}}. An element with no icon and no parts is LOCKED on the HUD.
The binding contract: .claude/skills/ability-icon/references/CONTRACT.md.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ELEMENT = {1: "Charge", 2: "Mass", 3: "Space", 4: "Time", 5: "Omni"}
DOC = re.compile(r"^--- !u!(\d+) &(-?\d+)( stripped)?\n", re.M)
GUID_IN_META = re.compile(r"^guid: ([0-9a-f]{32})", re.M)
REF = r"\{fileID: (-?\d+)(?:, guid: ([0-9a-f]{32}))?"


@lru_cache(maxsize=1)
def guid_paths(repo: str = str(REPO)) -> dict:
    out = {}
    for meta in Path(repo, "Assets").rglob("*.meta"):
        try:
            m = GUID_IN_META.search(meta.read_text(errors="replace")[:300])
        except OSError:
            continue
        if m:
            out[m.group(1)] = meta.relative_to(repo).as_posix()[:-5]
    return out


@lru_cache(maxsize=256)
def docs(path: str) -> dict:
    """{fileID: (classId, stripped, text)} of one Unity YAML file."""
    try:
        text = Path(REPO, path).read_text(errors="replace")
    except OSError:
        return {}
    out, ms = {}, list(DOC.finditer(text))
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(text)
        out[m.group(2)] = (m.group(1), bool(m.group(3)), text[m.end():end])
    return out


def _sprite_in(body: str) -> str | None:
    m = re.search(r"m_Sprite: " + REF, body)
    return m.group(2) if m and m.group(2) else None


def resolve_sprite(path: str, fid: str, depth: int = 0) -> str | None:
    """The sprite guid an Image (by fileID in `path`) shows, following prefab variants to their base."""
    d = docs(path).get(fid)
    if not d or depth > 6:
        return None
    cls, stripped, body = d
    if not stripped:
        return _sprite_in(body)
    src = re.search(r"m_CorrespondingSourceObject: " + REF, body)
    inst = re.search(r"m_PrefabInstance: \{fileID: (-?\d+)", body)
    if not src or not src.group(2):
        return None
    if inst:  # an override on the variant wins
        pi = docs(path).get(inst.group(1))
        if pi:
            mods = pi[2]
            pat = re.compile(r"- target: \{fileID: " + re.escape(src.group(1)) + r", guid: " + src.group(2) +
                             r", type: 3\}\n\s+propertyPath: m_Sprite\n\s+value: ?\n\s+objectReference: " + REF)
            m = pat.search(mods)
            if m:
                return m.group(2)
    base = guid_paths().get(src.group(2))
    return resolve_sprite(base, src.group(1), depth + 1) if base else None


def child_sprites(path: str, fid: str) -> list[str]:
    """The sprites of the Images under an Image's GameObject (a card drawn as a pair or as live parts)."""
    d = docs(path).get(fid)
    if not d or d[1]:
        return []
    go = re.search(r"m_GameObject: \{fileID: (-?\d+)", d[2])
    if not go:
        return []
    all_docs = docs(path)
    rt = next((k for k, (c, s, b) in all_docs.items() if c == "224" and f"m_GameObject: {{fileID: {go.group(1)}}}" in b), None)
    if not rt:
        return []
    kids = re.findall(r"- \{fileID: (-?\d+)\}", all_docs[rt][2].split("m_Children:")[1].split("m_Father")[0]) \
        if "m_Children:" in all_docs[rt][2] else []
    out = []
    for k in kids:
        kd = all_docs.get(k)
        if not kd:
            continue
        kgo = re.search(r"m_GameObject: \{fileID: (-?\d+)", kd[2])
        if not kgo:
            continue
        for c, s, b in all_docs.values():
            if c == "114" and f"m_GameObject: {{fileID: {kgo.group(1)}}}" in b:
                g = _sprite_in(b)
                if g:
                    out.append(g)
    return out


def hud_prefabs() -> dict:
    out = {}
    for p in sorted(Path(REPO, "Assets/_Prefabs").rglob("*.prefab")):
        try:
            t = p.read_text(errors="replace")
        except OSError:
            continue
        if "abilityIcons:" not in t:
            continue
        hull = re.sub(r"HUDVariant$", "", p.stem)
        out.setdefault(hull, p.relative_to(REPO).as_posix())
    return out


def icons(hull: str | None = None) -> dict:
    gp, out = guid_paths(), {}
    for h, path in hud_prefabs().items():
        if hull and h != hull:
            continue
        text = Path(REPO, path).read_text(errors="replace")
        block = text.split("abilityIcons:", 1)[1]
        block = re.split(r"\n  [A-Za-z]", block, maxsplit=1)[0]
        row = {}
        for m in re.finditer(r"- element: (\d+)\n\s+icon: \{fileID: (-?\d+)\}\n\s+upgradedSprite: " + REF, block):
            el = ELEMENT.get(int(m.group(1)))
            if not el:
                continue
            fid, up = m.group(2), m.group(4)
            sg = resolve_sprite(path, fid) if fid != "0" else None
            parts = [gp[g] for g in child_sprites(path, fid) if g in gp] if fid != "0" and not sg else []
            row[el] = {"sprite": gp.get(sg) if sg else None, "parts": parts, "upgraded": gp.get(up) if up else None,
                       "prefab": path}
        omni = re.search(r"omniAbilitySprite: " + REF, text)
        if omni and omni.group(2) in gp:
            row["Omni"] = {"sprite": gp[omni.group(2)], "parts": [], "upgraded": None, "prefab": path}
        out[h] = row
    return out


def hud_of_vessel(vessel: str) -> str | None:
    """The HUD (a key of icons()) a vessel flies with: the HUD prefab its vessel prefab references, else its own name."""
    huds = hud_prefabs()
    if vessel in huds:
        return vessel
    vp = Path(REPO, "Assets/_Prefabs/Spacevessels", f"{vessel}.prefab")
    if vp.exists():
        by_path = {v: k for k, v in huds.items()}
        gp = guid_paths()
        for g in dict.fromkeys(re.findall(r"guid: ([0-9a-f]{32})", vp.read_text(errors="replace"))):
            if gp.get(g) in by_path:
                return by_path[gp[g]]
    return None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--hull")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    data = icons(a.hull)
    if a.json:
        print(json.dumps(data, indent=1))
        return 0
    for h, row in data.items():
        print(h)
        for el, x in row.items():
            what = x["sprite"] or (f"{len(x['parts'])} parts" if x["parts"] else "LOCKED (no icon)")
            print(f"  {el:<7} {what}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
