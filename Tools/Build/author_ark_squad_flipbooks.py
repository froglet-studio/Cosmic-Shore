#!/usr/bin/env python3
"""author_ark_squad_flipbooks.py - the 2D flipbooks of the vessels on the Ark's Squads pads.

Shombith, 2026-11-29: "I want it in 2D ... the tiger moth starting to flap its wings also the vessels are not
respective the domain or the color set" (Docs/MENU_REDESIGN_B.md section 248.3).

Each hull's frames are rendered from its own model by Tools/Build/ark_squad_flipbooks/flip.js (three.js in software
GL, about 3 s a hull; fleet.json says which model, view and takes): an idle loop (the authored wingbeat takes where the
hull has them) and one clip per element (the hull's own element morph with a take), in two layers of the same frames:
the hull in greys with its domain parts cut out, and the domain parts alone in white. ArkHangarMotion tints the domain
layer with the squad domain's colour from the worn colour set, so the picture follows the domain and the set.

Writes:
    Assets/_Graphics/Ark/SquadFlipbooks/<Class>_hull.png, <Class>_domain.png (+ .meta)   (with --from <render dir>)
    Assets/_SO_Assets/Ark/ArkSquadFlipbooks.asset (+ .meta)                              every hull with both layers
    Assets/_Scripts/UI/Elements/Ark/ArkSquadFlipbooksSO.cs.meta

    python3 Tools/Build/author_ark_squad_flipbooks.py --from Tools/Build/ark_squad_flipbooks/out   # take a render
    python3 Tools/Build/author_ark_squad_flipbooks.py --check                                      # drift + validation
"""

import argparse
import json
import os
import re
import sys
import uuid

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.dirname(__file__))
import author_ark_backdrop_assets as backdrop  # noqa: E402  (the still importer and the folder meta)

NS = uuid.UUID("6c1f0e2a-93b4-4d7e-a5c2-1f8e3b7d9a40")   # fixed: the guids must never change
FLEET = "Tools/Build/ark_squad_flipbooks/fleet.json"
TEX_DIR = "Assets/_Graphics/Ark/SquadFlipbooks"
ASSET = "Assets/_SO_Assets/Ark/ArkSquadFlipbooks.asset"
SO_CS = "Assets/_Scripts/UI/Elements/Ark/ArkSquadFlipbooksSO.cs"
ENUM_CS = "Assets/_Scripts/Data/Enums/VesselClassType.cs"
LAYOUT = dict(columns=8, cellWidth=256, cellHeight=192, idleFrames=12, clipFrames=8)
FPS = 12
LAYERS = ("hull", "domain")


def guid(path):
    return uuid.uuid5(NS, path).hex


def fleet():
    with open(os.path.join(REPO, FLEET)) as f:
        return json.load(f)


def vessel_values():
    text = open(os.path.join(REPO, ENUM_CS)).read()
    return {m.group(1): int(m.group(2)) for m in re.finditer(r"^\s*(\w+)\s*=\s*(-?\d+)", text, re.M)}


def tex(name, layer):
    return f"{TEX_DIR}/{name}_{layer}.png"


def present():
    return [n for n in sorted(fleet()) if all(os.path.exists(os.path.join(REPO, tex(n, l))) for l in LAYERS)]


def tex_meta(path):
    """A flipbook atlas: the room still's importer (no mipmaps, clamped, 2048 max), alpha as transparency."""
    text = backdrop.still_meta(path).replace(f"guid: {backdrop.guid(path)}", f"guid: {guid(path)}")
    # alphaUsage 1 = the alpha FROM THE FILE. The still's importer says 0 (none: a jpg has no alpha), which made every
    # frame an opaque rectangle and the white domain layer cover the hull (Shombith's screenshot, 2026-11-29).
    assert "alphaUsage: 0" in text, "the still importer changed: check the flipbook's alpha by hand"
    return text.replace("alphaIsTransparency: 0", "alphaIsTransparency: 1").replace("alphaUsage: 0", "alphaUsage: 1")


def asset_text():
    values = vessel_values()
    rows = "".join(
        f"  - vessel: {values[n]}\n"
        f"    hull: {{fileID: 2800000, guid: {guid(tex(n, 'hull'))}, type: 3}}\n"
        f"    domain: {{fileID: 2800000, guid: {guid(tex(n, 'domain'))}, type: 3}}\n" for n in present())
    return f"""%YAML 1.1
%TAG !u! tag:unity3d.com,2011:
--- !u!114 &11400000
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: 0}}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {{fileID: 11500000, guid: {guid(SO_CS)}, type: 3}}
  m_Name: ArkSquadFlipbooks
  m_EditorClassIdentifier:
  columns: {LAYOUT['columns']}
  cellWidth: {LAYOUT['cellWidth']}
  cellHeight: {LAYOUT['cellHeight']}
  idleFrames: {LAYOUT['idleFrames']}
  clipFrames: {LAYOUT['clipFrames']}
  framesPerSecond: {FPS}
  entries:
{rows}"""


def asset_meta():
    return f"""fileFormatVersion: 2
guid: {guid(ASSET)}
NativeFormatImporter:
  externalObjects: {{}}
  mainObjectFileID: 11400000
  userData:
  assetBundleName:
  assetBundleVariant:
"""


def outputs():
    out = {ASSET: asset_text(), ASSET + ".meta": asset_meta(), SO_CS + ".meta": backdrop.script_meta(SO_CS).replace(
        f"guid: {backdrop.guid(SO_CS)}", f"guid: {guid(SO_CS)}")}
    out[TEX_DIR + ".meta"] = backdrop.folder_meta(TEX_DIR).replace(f"guid: {backdrop.guid(TEX_DIR)}", f"guid: {guid(TEX_DIR)}")
    if not os.path.exists(os.path.join(REPO, "Assets/_SO_Assets/Ark.meta")):
        out["Assets/_SO_Assets/Ark.meta"] = backdrop.folder_meta("Assets/_SO_Assets/Ark").replace(
            f"guid: {backdrop.guid('Assets/_SO_Assets/Ark')}", f"guid: {guid('Assets/_SO_Assets/Ark')}")
    for n in present():
        for l in LAYERS:
            out[tex(n, l) + ".meta"] = tex_meta(tex(n, l))
    return out


def take(render_dir):
    """Copies a render into the project: the hull layer as grey + alpha (LA), the domain layer the same."""
    from PIL import Image
    w = LAYOUT["columns"] * LAYOUT["cellWidth"]
    for n in sorted(fleet()):
        for l in LAYERS:
            src = os.path.join(render_dir, f"{n}_{l}.png")
            if not os.path.exists(src):
                print("MISSING", src)
                continue
            im = Image.open(src)
            assert im.size[0] == w, f"{src} is {im.size[0]} wide, not {w}"
            dst = os.path.join(REPO, tex(n, l))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            im.convert("LA").save(dst, optimize=True)


def validate():
    errors = []
    values = vessel_values()
    f = fleet()
    for n, spec in f.items():
        if n not in values:
            errors.append(f"{n} is not a VesselClassType")
        if not os.path.exists(os.path.join(REPO, spec.get("model", ""))):
            errors.append(f"{n}'s model {spec.get('model')} is gone")
    have = present()
    if not have:
        errors.append("no flipbook in " + TEX_DIR)
    for n in ("TigerMoth",):
        if n not in have:
            errors.append(f"{n} has no flipbook (Shombith asked for its wings to beat)")
        elif "beat" not in f[n]:
            errors.append(f"{n}'s idle loop does not beat its wings")
    stray = sorted(set(os.listdir(os.path.join(REPO, TEX_DIR))) - {os.path.basename(tex(n, l)) + e for n in have
                                                                      for l in LAYERS for e in ("", ".meta")}) \
        if os.path.isdir(os.path.join(REPO, TEX_DIR)) else []
    errors += [f"stray file {TEX_DIR}/{s}" for s in stray]
    for n in have:
        for l in LAYERS:
            meta = open(os.path.join(REPO, tex(n, l) + ".meta")).read()
            if "alphaUsage: 1" not in meta:
                errors.append(f"{tex(n, l)} does not import its alpha (alphaUsage must be 1): the frame draws as an opaque box")
    rows = LAYOUT["idleFrames"] + 4 * LAYOUT["clipFrames"]
    if rows > LAYOUT["columns"] * 6:
        errors.append("the frames do not fit the 6 rows the renderer writes")
    return errors


def self_test():
    """Negative controls: each plant must make validate() fail."""
    global fleet
    real = fleet
    cases = {
        "a hull that is not a class": lambda f: f.update({"Moth": f["TigerMoth"]}),
        "the Tiger Moth without its wingbeat": lambda f: f["TigerMoth"].pop("beat"),
        "a model that is gone": lambda f: f["Rhino"].update({"model": "Assets/_Models/none.fbx"}),
    }
    ok = True
    for name, plant in cases.items():
        data = json.loads(json.dumps(real()))
        plant(data)
        fleet = lambda d=data: d  # noqa: E731
        caught = bool(validate())
        fleet = real
        print(("  caught: " if caught else "  MISSED: ") + name)
        ok &= caught
    print("OK: every negative control fires" if ok else "FAIL: a negative control did not fire")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--from", dest="render", help="a render directory from flip.js to take into the project")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if a.render and not a.check:
        take(a.render)
    errors = validate()
    drift = []
    for rel, text in outputs().items():
        p = os.path.join(REPO, rel)
        old = open(p).read() if os.path.exists(p) else None
        if old != text:
            drift.append(rel)
            if not a.check:
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, "w", newline="\n") as f:
                    f.write(text)
    for e in errors:
        print("ERROR", e)
    if a.check:
        for d in drift:
            print("DRIFT", d)
        ok = not errors and not drift
        print("author_ark_squad_flipbooks: " + ("OK" if ok else "FAILED"))
        return 0 if ok else 1
    print(f"author_ark_squad_flipbooks: wrote {len(drift)} file(s), {len(present())} hulls"
          + (f", {len(errors)} error(s)" if errors else ""))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
