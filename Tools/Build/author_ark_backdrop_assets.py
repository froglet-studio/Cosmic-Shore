#!/usr/bin/env python3
"""
Author the Ark screen's backdrops (Docs/MENU_REDESIGN_B.md section 190): the Frogma renders as video behind each Ark tab
(Shombith, 2026-11-12: "do exactly how you showed me on Frogma, no need to use the actual model, it can be a video").
ElementalConverterView plays them through ArkBackdrop from ArkBackdropConfigSO.

Writes (and with --check, compares; fails when a clip or a referenced script is missing):
    Assets/Resources/ArkBackdropConfig.asset (+ .meta)       the clips by room, run, colour set and domain
    Assets/_Graphics/Video/Ark/*.mp4.meta                     VideoClip importers, transcoding off (the clips play as encoded)
    Assets/_Scripts/ScriptableObjects/Toys/ArkBackdropConfigSO.cs.meta, Assets/_Scripts/UI/Elements/Ark/ArkBackdrop.cs.meta

Since Round 2 (Shombith, 2026-11-29: "quick still backgrounds, one per tab"; Docs/MENU_REDESIGN_B.md section 247) a room
may show a STILL instead of clips: Assets/_Graphics/Ark/Stills/ark_<tab>.jpg, from the drafts in the project files
(ark-backgrounds/, scene source in source/scenes.js). CONVERTER's still stands behind the live combine (on a plane at
the stage camera's far end, drawn with URP Unlit); SQUADS, ARTIFACTS and DECOR show theirs as the picture. PILOTS keeps
its bench clips until its new design is picked.

SQUADS had no clip since the quick Ark rework (Shombith, 2026-11-29; Docs/MENU_REDESIGN_B.md section 246): its hangar clips,
the live vessels over them and the camera they needed are gone.

The clips themselves are encoded by Docs/MenuRedesignB/rounds/r67_ark_backdrop_videos.py from the Frogma renders, and
the PILOTS tab's bench clips by Docs/MenuRedesignB/rounds/r99_pilots_bench_videos.py (Rev 99 C, section 191).

    python3 Tools/Build/author_ark_backdrop_assets.py           # write
    python3 Tools/Build/author_ark_backdrop_assets.py --check   # exit 1 on drift or a missing clip
"""
import argparse
import os
import re
import sys
import uuid

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
NS = uuid.UUID("2b7e5a61-4d0c-4f3a-9c1e-a8b4c2d0e6f1")   # fixed: the guids must never change

SO_CS = "Assets/_Scripts/ScriptableObjects/Toys/ArkBackdropConfigSO.cs"
PLAYER_CS = "Assets/_Scripts/UI/Elements/Ark/ArkBackdrop.cs"
ASSET = "Assets/Resources/ArkBackdropConfig.asset"
VIDEO_DIR = "Assets/_Graphics/Video/Ark"
PASS_SHADER = "Assets/_Graphics/Materials/Shaders/UI/ArkPass.shader"   # the HyperSea pass (MENU_REDESIGN_B.md section 197)
PASS_SECONDS = 0.5        # a pass from one room to another (Shombith, 2026-11-13: "the pass can be .50s")
PASS_STYLES = (0, 1, 2)   # membrane, ripple, caustic veil, picked at random per change until one is final
DISSOLVE_SECONDS = 0.3    # the pier's own runs: at rest, the conversion, the Omni made
ROOM = {"Hangar": 1, "Pier": 2, "Artifacts": 3, "Bench": 4, "Decor": 5}
STILL_DIR = "Assets/_Graphics/Ark/Stills"
STILLS = (("ark_converter.jpg", "Pier"), ("ark_squads.jpg", "Hangar"), ("ark_artifacts.jpg", "Artifacts"),
          ("ark_decor.jpg", "Decor"))
URP_UNLIT = "650dd9526735d5b46b79224bc6e94025"   # Universal Render Pipeline/Unlit (the package's fixed guid)
RUN = {"loop": 0, "convert": 1, "done": 2, "pickup": 3, "held": 4, "putdown": 5}
DOMAIN = {"Jade": 1, "Ruby": 2, "Gold": 4}
SETS = ("Nocturne", "Photic", "DartFrog")


def guid(path):
    return uuid.uuid5(NS, path).hex


def clips():
    """(file, room, run, set, domain or None)"""
    out = []
    for run in ("loop", "convert", "done"):
        out.append((f"converter_Nocturne_{run}.mp4", "Pier", run, "Nocturne", None))
    for run in ("loop", "pickup", "held", "putdown"):     # PILOTS: the crew PDA on the hangar's workbench (section 191)
        out.append((f"bench_Nocturne_{run}.mp4", "Bench", run, "Nocturne", None))
    return out


def num(v):
    return ("%.4f" % v).rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def yaml_value(key, v):
    if isinstance(v, list):
        return "\n" + "\n".join("    - " + yaml_value(key, x) for x in v)
    if isinstance(v, tuple):
        axes = ("r", "g", "b", "a") if key.endswith("Color") else ("x", "y", "z", "w")
        return "{" + ", ".join(f"{a}: {num(x)}" for a, x in zip(axes, v)) + "}"
    return num(v)


def asset_text():
    rows = []
    for f, room, run, s, d in clips():
        rows.append(f"""  - room: {ROOM[room]}
    run: {RUN[run]}
    colourSet: {s}
    domain: {DOMAIN.get(d, 1)}
    anyDomain: {0 if d else 1}
    clip: {{fileID: 32900000, guid: {guid(VIDEO_DIR + '/' + f)}, type: 3}}""")
    stills = "".join(f"""  - room: {ROOM[room]}
    texture: {{fileID: 2800000, guid: {guid(STILL_DIR + '/' + f)}, type: 3}}
""" for f, room in STILLS)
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
  m_Name: ArkBackdropConfig
  m_EditorClassIdentifier:
  clips:
{chr(10).join(rows)}
  stills:
{stills}  stillShader: {{fileID: 4800000, guid: {URP_UNLIT}, type: 3}}
  textureSize: {{x: 1920, y: 1080}}
  passShader: {{fileID: 4800000, guid: {guid(PASS_SHADER)}, type: 3}}
  passSeconds: {PASS_SECONDS}
  passStyles:{"".join(chr(10) + "  - " + str(x) for x in PASS_STYLES) if PASS_STYLES else " []"}
  dissolveSeconds: {DISSOLVE_SECONDS}
"""


def still_meta(path):
    """A room still: a plain 2D texture, no mipmaps (it is only ever drawn full screen), clamped, 2048 max."""
    return f"""fileFormatVersion: 2
guid: {guid(path)}
TextureImporter:
  internalIDToNameTable: []
  externalObjects: {{}}
  serializedVersion: 12
  mipmaps:
    mipMapMode: 0
    enableMipMap: 0
    sRGBTexture: 1
    linearTexture: 0
    fadeOut: 0
    borderMipMap: 0
    mipMapsPreserveCoverage: 0
    alphaTestReferenceValue: 0.5
    mipMapFadeDistanceStart: 1
    mipMapFadeDistanceEnd: 3
  bumpmap:
    convertToNormalMap: 0
    externalNormalMap: 0
    heightScale: 0.25
    normalMapFilter: 0
  isReadable: 0
  streamingMipmaps: 0
  streamingMipmapsPriority: 0
  vTOnly: 0
  ignoreMasterTextureLimit: 0
  grayScaleToAlpha: 0
  generateCubemap: 6
  cubemapConvolution: 0
  seamlessCubemap: 0
  textureFormat: 1
  maxTextureSize: 2048
  textureSettings:
    serializedVersion: 2
    filterMode: 1
    aniso: 1
    mipBias: 0
    wrapU: 1
    wrapV: 1
    wrapW: 1
  nPOTScale: 0
  lightmap: 0
  compressionQuality: 50
  spriteMode: 0
  spriteExtrude: 1
  spriteMeshType: 1
  alignment: 0
  spritePivot: {{x: 0.5, y: 0.5}}
  spritePixelsToUnits: 100
  spriteBorder: {{x: 0, y: 0, z: 0, w: 0}}
  spriteGenerateFallbackPhysicsShape: 1
  alphaUsage: 0
  alphaIsTransparency: 0
  spriteTessellationDetail: -1
  textureType: 0
  textureShape: 1
  singleChannelComponent: 0
  flipbookRows: 1
  flipbookColumns: 1
  maxTextureSizeSet: 0
  compressionQualitySet: 0
  textureFormatSet: 0
  ignorePngGamma: 0
  applyGammaDecoding: 0
  cookieLightType: 0
  platformSettings:
  - serializedVersion: 3
    buildTarget: DefaultTexturePlatform
    maxTextureSize: 2048
    resizeAlgorithm: 0
    textureFormat: -1
    textureCompression: 1
    compressionQuality: 50
    crunchedCompression: 0
    allowsAlphaSplitting: 0
    overridden: 0
    androidETC2FallbackOverride: 0
    forceMaximumCompressionQuality_BC6H_BC7: 0
  spriteSheet:
    serializedVersion: 2
    sprites: []
    outline: []
    physicsShape: []
    bones: []
    spriteID: 
    internalID: 0
    vertices: []
    indices: 
    edges: []
    weights: []
    secondaryTextures: []
    nameFileIdTable: {{}}
  spritePackingTag: 
  pSDRemoveMatte: 0
  pSDShowRemoveMatteOption: 0
  userData: 
  assetBundleName: 
  assetBundleVariant: 
"""


def folder_meta(path):
    return f"""fileFormatVersion: 2
guid: {guid(path)}
folderAsset: yes
DefaultImporter:
  externalObjects: {{}}
  userData: 
  assetBundleName: 
  assetBundleVariant: 
"""


def shader_meta():
    return f"""fileFormatVersion: 2
guid: {guid(PASS_SHADER)}
ShaderImporter:
  externalObjects: {{}}
  defaultTextures: []
  nonModifiableTextures: []
  preprocessorOverride: 0
  userData: 
  assetBundleName: 
  assetBundleVariant: 
"""


def video_meta(path):
    return f"""fileFormatVersion: 2
guid: {guid(path)}
VideoClipImporter:
  externalObjects: {{}}
  serializedVersion: 3
  frameRange: 0
  startFrame: -1
  endFrame: -1
  colorSpace: 0
  deinterlace: 0
  encodeAlpha: 0
  flipVertical: 0
  flipHorizontal: 0
  importAudio: 0
  targetSettings:
    :
      enableTranscoding: 0
      codec: 0
      resizeFormat: 0
      aspectRatio: 0
      customWidth: 1920
      customHeight: 1080
      bitrateMode: 2
      spatialQuality: 2
  userData: 
  assetBundleName: 
  assetBundleVariant: 
"""


def script_meta(path):
    return f"""fileFormatVersion: 2
guid: {guid(path)}
MonoImporter:
  externalObjects: {{}}
  serializedVersion: 2
  defaultReferences: []
  executionOrder: 0
  icon: {{instanceID: 0}}
  userData:
  assetBundleName:
  assetBundleVariant:
"""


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
    out = {ASSET: asset_text(), ASSET + ".meta": asset_meta(),
           SO_CS + ".meta": script_meta(SO_CS), PLAYER_CS + ".meta": script_meta(PLAYER_CS),
           PASS_SHADER + ".meta": shader_meta()}
    for f, *_ in clips():
        p = VIDEO_DIR + "/" + f
        out[p + ".meta"] = video_meta(p)
    out["Assets/_Graphics/Ark.meta"] = folder_meta("Assets/_Graphics/Ark")
    out[STILL_DIR + ".meta"] = folder_meta(STILL_DIR)
    for f, _ in STILLS:
        p = STILL_DIR + "/" + f
        out[p + ".meta"] = still_meta(p)
    return out


def validate():
    errors = []
    for f, *_ in clips():
        if not os.path.exists(os.path.join(REPO, VIDEO_DIR, f)):
            errors.append(f"clip {VIDEO_DIR}/{f} is missing (encode it: Docs/MenuRedesignB/rounds/r67_ark_backdrop_videos.py)")
    stray = sorted(set(os.listdir(os.path.join(REPO, VIDEO_DIR))) - {f for f, *_ in clips()} - {f + ".meta" for f, *_ in clips()}) \
        if os.path.isdir(os.path.join(REPO, VIDEO_DIR)) else []
    for f in stray:
        errors.append(f"{VIDEO_DIR}/{f} is not a backdrop this config names (ship it in the table or delete it)")
    for f, _ in STILLS:
        if not os.path.exists(os.path.join(REPO, STILL_DIR, f)):
            errors.append(f"still {STILL_DIR}/{f} is missing (the room stills, project files ark-backgrounds/)")
    if os.path.isdir(os.path.join(REPO, STILL_DIR)):
        for f in sorted(set(os.listdir(os.path.join(REPO, STILL_DIR))) - {f for f, _ in STILLS} - {f + ".meta" for f, _ in STILLS}):
            errors.append(f"{STILL_DIR}/{f} is not a still this config names (ship it in the table or delete it)")
    so = open(os.path.join(REPO, SO_CS)).read() if os.path.exists(os.path.join(REPO, SO_CS)) else ""
    for member, value in (("Bench", ROOM["Bench"]), ("Decor", ROOM["Decor"]), ("PickUp", RUN["pickup"]), ("Held", RUN["held"]), ("PutDown", RUN["putdown"])):
        if not re.search(r"\b" + member + r"\s*=\s*" + str(value) + r"\s*,", so):
            errors.append(f"the asset writes {member} = {value}, which ArkBackdropConfigSO's enums do not declare")
    for field in ("clips", "textureSize", "room", "run", "colourSet", "domain", "anyDomain", "clip", "passShader",
                  "passSeconds", "dissolveSeconds", "passStyles", "stills", "texture", "stillShader"):
        if not re.search(r"\b" + field + r"\s*[;=]", so):
            errors.append(f"the asset writes '{field}', which ArkBackdropConfigSO does not declare")
    if not os.path.exists(os.path.join(REPO, PASS_SHADER)):
        errors.append(f"{PASS_SHADER} is missing (the HyperSea pass)")
    elif 'Shader "CosmicShore/UI/ArkPass"' not in open(os.path.join(REPO, PASS_SHADER)).read():
        errors.append(f"{PASS_SHADER} is not the CosmicShore/UI/ArkPass shader")
    for cs in (PLAYER_CS,):
        if not os.path.exists(os.path.join(REPO, cs)):
            errors.append(f"{cs} is missing")
    return errors


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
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
        print("author_ark_backdrop_assets: " + ("OK" if ok else "FAILED"))
        return 0 if ok else 1
    print(f"author_ark_backdrop_assets: wrote {len(drift)} file(s)" + (f", {len(errors)} error(s)" if errors else ""))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
