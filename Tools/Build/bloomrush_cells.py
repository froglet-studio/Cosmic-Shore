#!/usr/bin/env python3
"""Bloomrush's four reef cells, for author_bloomrush_assets.py (which writes and checks them).

The reef, the nuclei and the phase ladder are Rampage's model (rampage_intensity.py), so there is one arena model.
Bloomrush owns its copies because seven other scenes share Rampage's, and because its creatures are the SCORE:
SpawnProfileSO.ScoredWaveClock births a full wave every 30 s and raises one wave event for it, the food gate is off
so that clock never stalls, and no species reproduces, so every birth is a wave. I1-I3 hatch Brood Rush's tadpoles;
I4 hatches a Space piranha that grazes the reef and a Mass shark that hunts.

`build(root, guid_for)` returns (files by repo path, the four cell config guids, errors). It writes nothing.
"""
import os
import re

import rampage_intensity as ri

CELLS = "Assets/_SO_Assets/Cell Configs"
DIR = f"{CELLS}/Bloomrush Cell"
MASS, SPACE = 2, 3
BROOD = "b749ab154e34455d90af765d8f8faff4"      # Nucleus Rush tadpole: 6 a wave, cap 24, no reproduction
LIVE_CAP = 23                                   # the standard I4 roster's cap (ElementLadderFauna)

FOLDER_META = """fileFormatVersion: 2
guid: {guid}
folderAsset: yes
DefaultImporter:
  externalObjects: {{}}
  userData:
  assetBundleName:
  assetBundleVariant:
"""


def _sub(text, old, new, label):
    assert text.count(old) == 1, f"{label}: expected one match, found {text.count(old)}"
    return text.replace(old, new)


def _set_key(text, key, value):
    out, n = re.subn(rf"(?m)^  {key}:.*$", f"  {key}: {value}", text)
    assert n == 1, f"{key}: expected one line, found {n}"
    return out


def _element_sibling(root, text, element):
    """The palette asset for this element (its Variant block is the tuned one), or None."""
    wanted = set(re.findall(r"guid: ([0-9a-f]{32})", text.split("  ElementPalette:", 1)[1]))
    for base, _dirs, files in os.walk(os.path.join(root, "Assets/_SO_Assets/Lifeforms")):
        for name in files:
            if not wanted or not name.endswith(".asset.meta"):
                continue
            meta = os.path.join(base, name)
            with open(meta, encoding="utf-8") as fh:
                found = re.search(r"guid: ([0-9a-f]{32})", fh.read())
            if not found or found.group(1) not in wanted:
                continue
            with open(meta[:-5], encoding="utf-8") as fh:
                sibling = fh.read()
            if re.search(rf"(?m)^  Element: {element}$", sibling):
                return sibling
    return None


def _species(root, source, name, element):
    """A one-element copy of a Harvest I4 creature with reproduction off."""
    with open(os.path.join(root, CELLS, "Harvest Cell", source + ".asset"), encoding="utf-8") as fh:
        text = fh.read()
    sibling = _element_sibling(root, text, element)
    if sibling:
        block = r"(?m)^  Variant:\n(?:    .*(?:\n|\Z))+"        # by indentation: a sibling may end on it
        variant = re.search(block, sibling)
        assert variant, f"{source}: its element sibling has no Variant block"
        text, n = re.subn(block, lambda _m: variant.group(0).rstrip("\n") + "\n", text)
        assert n == 1, f"{source}: expected one Variant block, found {n}"
    for key, value in (("m_Name", name), ("Element", element), ("SpreadElements", 0), ("FeedsPerOffspring", 0)):
        text = _set_key(text, key, value)
    return re.sub(r"(?ms)^  ElementPalette:.*\Z", "  ElementPalette: []\n", text)


def build(root, guid_for):
    files, errors = {}, []

    def emit(name, guid, text):
        files[f"{DIR}/{name}.asset"] = text
        files[f"{DIR}/{name}.asset.meta"] = ri.META.format(guid=guid)

    files[DIR + ".meta"] = FOLDER_META.format(guid=guid_for("folder/Bloomrush Cell"))

    piranha_guid, shark_guid = guid_for("fauna/piranha"), guid_for("fauna/shark")
    piranha_name, shark_name = "Bloomrush I4 Piranha Fauna Config Data", "Bloomrush I4 Shark Fauna Config Data"
    piranha = _species(root, "Harvest I4 Piranha Fauna Config Data", piranha_name, SPACE)
    shark = _species(root, "Harvest I4 Shark Fauna Config Data", shark_name, MASS)
    emit(piranha_name, piranha_guid, piranha)
    emit(shark_name, shark_guid, shark)

    cell_guids = [guid_for(f"cell/{i}") for i in range(1, 5)]
    old_fauna = "\n".join(f"  - {{fileID: 11400000, guid: {g}, type: 2}}" for g in ri.FAUNA_GUIDS)
    for i in range(1, 5):
        profile_guid = guid_for(f"profile/{i}")
        radius = int(round(ri.NUCLEI[i - 1][0] * ri.NUCLEUS_MESH_HALF_EXTENT))
        cell = ri.cell_config_yaml(i)
        cell = _sub(cell, f"m_Name: Rampage Cell Config {i}", f"m_Name: Bloomrush Cell Config {i}", "cell asset name")
        cell = _sub(cell, "CellName: Rampage\n", "CellName: Bloomrush\n", "cell name")
        cell = _sub(cell, ri.PROFILE_GUIDS[i - 1], profile_guid, "profile reference")
        description = ri._wrap_yaml_scalar(
            f"Bloomrush arena, intensity {i} of 4: the cactus reef round a ~{radius}u nucleus. Trail laid inside the "
            "nucleus claims it, and every 30 s wave hatches in the holder's colour and scores that team a brood. The "
            "reef, nucleus and thresholds are Rampage's model; regenerate with Tools/Build/author_bloomrush_assets.py.")
        cell, n = re.subn(r"(?ms)^  Description: .*?(?=^  Icon:)", lambda _m: f"  Description: {description}\n", cell)
        assert n == 1, "cell description"

        profile = ri.spawn_profile_yaml(i)
        profile = _sub(profile, f"m_Name: Rampage Spawn Profile {i}", f"m_Name: Bloomrush Spawn Profile {i}",
                       "profile asset name")
        for key, value in (("InitialFaunaSpawnWaitTime", 30), ("FaunaPopulationScale", "1.0"), ("FaunaFoodFloor", 0)):
            profile = _set_key(profile, key, value)
        profile = _sub(profile, "  BaseFaunaSpawnTime: 30\n",
                       "  BaseFaunaSpawnTime: 30\n  SeedFullWaveEveryTick: 1\n  ScoredWaveClock: 1\n", "wave clock")
        species = [piranha_guid, shark_guid] if i == 4 else [BROOD]
        profile = _sub(profile, old_fauna,
                       "\n".join(f"  - {{fileID: 11400000, guid: {g}, type: 2}}" for g in species), "species")
        emit(f"Bloomrush Cell Config {i}", cell_guids[i - 1], cell)
        emit(f"Bloomrush Spawn Profile {i}", profile_guid, profile)

        for need in ("  ScoredWaveClock: 1\n", "  BaseFaunaSpawnTime: 30\n", "  InitialFaunaSpawnWaitTime: 30\n",
                     "  FaunaFoodFloor: 0\n"):
            if need not in profile:
                errors.append(f"I{i} profile: missing {need.strip()}")
        if ri.NUCLEI[i - 1][2] not in cell:
            errors.append(f"I{i}: no nucleus, so nothing could be claimed")
        for g in ri.FAUNA_GUIDS + ri.PROFILE_GUIDS + ri.CELL_GUIDS:
            if g in profile or g in cell:
                errors.append(f"I{i}: still references Rampage's {g}")

    live = sum(int(re.search(r"(?m)^  MaxLivePopulation: (\d+)$", t).group(1)) for t in (piranha, shark))
    if live > LIVE_CAP:
        errors.append(f"I4: {live} creatures can be alive, over the standard roster's {LIVE_CAP}")
    return files, cell_guids, errors
