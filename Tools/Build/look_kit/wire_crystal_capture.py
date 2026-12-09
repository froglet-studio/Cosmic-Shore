#!/usr/bin/env python3
"""wire_crystal_capture.py - takes world-look round R1 (the crystal capture) into the game, from the look kit's specs.

    python3 Tools/Build/look_kit/wire_crystal_capture.py            # write everything below
    python3 Tools/Build/look_kit/wire_crystal_capture.py --check    # exit 1 if any written asset drifted

Garrett approved the side by side on 2026-12-09 ("this seems fine"): every vessel keeps its own omni morph and its
own elemental hull fusion; the shared husk becomes a small burst of the crystal's own prism-cut facets; the fusion
gets a contrast flare and a small spark as its first face mates. What this writes (nothing else is touched):

  Assets/_Models/LookKit/*.asset                 the shard meshes (effect.py, both specs)
  Assets/_SO_Assets/LookKit/CrystalCaptureShardBurst.asset   the burst look (specs/crystal_capture.json)
  Assets/_SO_Assets/LookKit/CrystalFusionMateSpark.asset     the spark look (specs/crystal_fusion_spark.json)
  Assets/_Prefabs/Environment/{Mass,CrystalCharge,Space,CrystalTime}Dandruff.prefab
                                                 rebuilt IN PLACE: same guid, same root GameObject, Transform and
                                                 Impact fileIDs (so every crystal and pool reference holds), the
                                                 flat fragment mesh replaced by a CrystalShardBurst of 8 shards
  Assets/_Prefabs/LookKit/CrystalShardBurstOmni.prefab       the omni crystal's burst (mixed plates)
  Assets/_Prefabs/LookKit/CrystalFusionMateSpark.prefab      the fusion's mate spark
  Assets/_Prefabs/Environment/Crystal.prefab, CrystalTime.prefab   SpentCrystalPrefab repointed (omni -> the omni
                                                 burst, Time -> its own Time burst; both used the dummy husk, which
                                                 the mine and the maze crystal keep)
  Assets/_Prefabs/Environment/PrismManagers.prefab           a pool for the omni burst (a copy of the dummy's)
  Assets/Resources/CrystalHullFusionConfig.asset             mateBodyGain and mateSpark
"""
import argparse
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
import effect as E  # noqa: E402

CAPTURE_SPEC, SPARK_SPEC = "crystal_capture", "crystal_fusion_spark"
SO_DIR = "Assets/_SO_Assets/LookKit"
PREFAB_DIR = "Assets/_Prefabs/LookKit"
ENV = "Assets/_Prefabs/Environment"

IMPACT_GUID = "fd126f9f2002d9e4c901852da93c2211"
BURST_GUID = "6f0c5b8e2d4a4c1f9b7e3a1d5c8f2e40"         # CrystalShardBurst.cs.meta
CONFIG_GUID = "a3d1e7c94b2f4e6a8c5d0b9f1e2a7c63"        # CrystalShardBurstConfigSO.cs.meta
POOL_SCRIPT_GUID = "5220ec8453d948b3a0a50e9aa1e4a1ef"   # SpentCrystalPoolManager

# element -> (husk prefab rebuilt in place, the crystal's explodingMaterial guid as the editor default)
HUSKS = {
    "Mass": ("MassDandruff", "68b2d5aac3944624938d347a870b7a25"),
    "Charge": ("CrystalChargeDandruff", "b4387bb80465e9748a9fb1a58d328ad8"),
    "Space": ("SpaceDandruff", "18c297a89c0d43e46bd4ea5bd6143ffb"),
    "Time": ("CrystalTimeDandruff", "bc67b03dfd422ad4fb508754690fe75d"),
}
OMNI_MATERIAL = "383f21e8586fd7243a19e1d0f26110d0"
DUMMY_GUID = "f39596c98ed9d644a834f2fa27ec90ca"


def guid(seed: str) -> str:
    return hashlib.md5(f"CosmicShore/LookKit/{seed}".encode()).hexdigest()


def fid(seed: str) -> int:
    return int(hashlib.md5(f"CosmicShore/LookKit/fid/{seed}".encode()).hexdigest()[:15], 16) + 1000


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def fmt(x: float) -> str:
    return E.PM.fmt(float(x))


def vec(v) -> str:
    return "{x: %s, y: %s, z: %s}" % tuple(fmt(c) for c in v)


# --------------------------------------------------------------------------------------------------------------------
# The configs
# --------------------------------------------------------------------------------------------------------------------

def config_text(spec: dict, name: str) -> str:
    m = spec["motion"]
    rows = []
    for r in E.layout(spec):
        rows.append(
            "  - direction: %s\n    reach: %s\n    delay: %s\n    spinAxis: %s\n    revolutions: %s\n"
            "    startAxis: %s\n    startAngleDegrees: %s\n"
            % (vec(r["dir"]), fmt(r["reach"]), fmt(r["delay"]), vec(r["spin_axis"]), fmt(r["revolutions"]),
               vec(r["start_axis"]), fmt(r["start_angle"] * 180.0 / 3.141592653589793)))
    return ("%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n--- !u!114 &11400000\nMonoBehaviour:\n"
            "  m_ObjectHideFlags: 0\n  m_CorrespondingSourceObject: {fileID: 0}\n  m_PrefabInstance: {fileID: 0}\n"
            "  m_PrefabAsset: {fileID: 0}\n  m_GameObject: {fileID: 0}\n  m_Enabled: 1\n  m_EditorHideFlags: 0\n"
            f"  m_Script: {{fileID: 11500000, guid: {CONFIG_GUID}, type: 3}}\n  m_Name: {name}\n"
            "  m_EditorClassIdentifier: \n"
            f"  lifeSeconds: {fmt(m['life_seconds'])}\n  inShare: {fmt(m.get('in_share', 0.15))}\n"
            f"  outFrom: {fmt(m.get('out_from', 0.55))}\n  shards:\n" + "".join(rows))


NATIVE_META = ("fileFormatVersion: 2\nguid: {guid}\nNativeFormatImporter:\n  externalObjects: {{}}\n"
               "  mainObjectFileID: {main}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
PREFAB_META = "fileFormatVersion: 2\nguid: {guid}\nPrefabImporter:\n  externalObjects: {{}}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n"
SCRIPT_META = ("fileFormatVersion: 2\nguid: {guid}\nMonoImporter:\n  externalObjects: {{}}\n  serializedVersion: 2\n"
               "  defaultReferences: []\n  executionOrder: 0\n  icon: {{instanceID: 0}}\n  userData: \n"
               "  assetBundleName: \n  assetBundleVariant: \n")


# --------------------------------------------------------------------------------------------------------------------
# The prefabs
# --------------------------------------------------------------------------------------------------------------------

RENDERER = """--- !u!23 &{mr}
MeshRenderer:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: {go}}}
  m_Enabled: 0
  m_CastShadows: 0
  m_ReceiveShadows: 0
  m_DynamicOccludee: 1
  m_StaticShadowCaster: 0
  m_MotionVectors: 1
  m_LightProbeUsage: 0
  m_ReflectionProbeUsage: 0
  m_RayTracingMode: 2
  m_RayTraceProcedural: 0
  m_RenderingLayerMask: 1
  m_RendererPriority: 0
  m_Materials:
  - {{fileID: 2100000, guid: {mat}, type: 2}}
  m_StaticBatchInfo:
    firstSubMesh: 0
    subMeshCount: 0
  m_StaticBatchRoot: {{fileID: 0}}
  m_ProbeAnchor: {{fileID: 0}}
  m_LightProbeVolumeOverride: {{fileID: 0}}
  m_ScaleInLightmap: 1
  m_ReceiveGI: 1
  m_PreserveUVs: 0
  m_IgnoreNormalsForChartDetection: 0
  m_ImportantGI: 0
  m_StitchLightmapSeams: 1
  m_SelectedEditorRenderState: 3
  m_MinimumChartSize: 4
  m_AutoUVMaxDistance: 0.5
  m_AutoUVMaxAngle: 89
  m_LightmapParameters: {{fileID: 0}}
  m_SortingLayerID: 0
  m_SortingLayer: 0
  m_SortingOrder: 0
  m_AdditionalVertexStreams: {{fileID: 0}}
"""


def go_doc(go, comps, name):
    lines = "".join(f"  - component: {{fileID: {c}}}\n" for c in comps)
    return (f"--- !u!1 &{go}\nGameObject:\n  m_ObjectHideFlags: 0\n  m_CorrespondingSourceObject: {{fileID: 0}}\n"
            f"  m_PrefabInstance: {{fileID: 0}}\n  m_PrefabAsset: {{fileID: 0}}\n  serializedVersion: 6\n  m_Component:\n"
            f"{lines}  m_Layer: 0\n  m_Name: {name}\n  m_TagString: Untagged\n  m_Icon: {{fileID: 0}}\n"
            f"  m_NavMeshLayer: 0\n  m_StaticEditorFlags: 0\n  m_IsActive: 1\n")


def tr_doc(tr, go, children, father):
    kids = "".join(f"  - {{fileID: {c}}}\n" for c in children) if children else ""
    kid_line = "  m_Children:\n" + kids if children else "  m_Children: []\n"
    return (f"--- !u!4 &{tr}\nTransform:\n  m_ObjectHideFlags: 0\n  m_CorrespondingSourceObject: {{fileID: 0}}\n"
            f"  m_PrefabInstance: {{fileID: 0}}\n  m_PrefabAsset: {{fileID: 0}}\n  m_GameObject: {{fileID: {go}}}\n"
            "  serializedVersion: 2\n  m_LocalRotation: {x: 0, y: 0, z: 0, w: 1}\n  m_LocalPosition: {x: 0, y: 0, z: 0}\n"
            "  m_LocalScale: {x: 1, y: 1, z: 1}\n  m_ConstrainProportionsScale: 0\n"
            f"{kid_line}  m_Father: {{fileID: {father}}}\n  m_LocalEulerAnglesHint: {{x: 0, y: 0, z: 0}}\n")


def mono_doc(fid_, go, script, body):
    return (f"--- !u!114 &{fid_}\nMonoBehaviour:\n  m_ObjectHideFlags: 0\n  m_CorrespondingSourceObject: {{fileID: 0}}\n"
            f"  m_PrefabInstance: {{fileID: 0}}\n  m_PrefabAsset: {{fileID: 0}}\n  m_GameObject: {{fileID: {go}}}\n"
            f"  m_Enabled: 1\n  m_EditorHideFlags: 0\n  m_Script: {{fileID: 11500000, guid: {script}, type: 3}}\n"
            f"  m_Name: \n  m_EditorClassIdentifier: \n{body}")


def burst_prefab(name, spec, element, material, config_guid, ids=None, impact=None, destroy=False):
    """ids: (root GameObject, root Transform, Impact) to keep from an existing prefab; impact: its body lines."""
    seed = f"{name}"
    go, tr, imp = ids if ids else (fid(seed + "/go"), fid(seed + "/tr"), fid(seed + "/impact"))
    burst = fid(seed + "/burst")
    shapes = E.shard_shapes(spec, element)
    kids = []
    docs = []
    for i, shape in enumerate(shapes):
        k = f"{seed}/shard{i}"
        cgo, ctr, cmf, cmr = fid(k + "/go"), fid(k + "/tr"), fid(k + "/mf"), fid(k + "/mr")
        kids.append((ctr, cmr))
        mesh = E.mesh_guid(E.mesh_name(spec, shape))
        docs.append(go_doc(cgo, [ctr, cmf, cmr], f"Shard{i}_{shape.capitalize()}"))
        docs.append(tr_doc(ctr, cgo, [], tr))
        docs.append(f"--- !u!33 &{cmf}\nMeshFilter:\n  m_ObjectHideFlags: 0\n  m_CorrespondingSourceObject: {{fileID: 0}}\n"
                    f"  m_PrefabInstance: {{fileID: 0}}\n  m_PrefabAsset: {{fileID: 0}}\n  m_GameObject: {{fileID: {cgo}}}\n"
                    f"  m_Mesh: {{fileID: 4300000, guid: {mesh}, type: 2}}\n")
        docs.append(RENDERER.format(mr=cmr, go=cgo, mat=material))
    comps = [tr] + ([imp] if impact is not None else []) + [burst]
    head = [go_doc(go, comps, name), tr_doc(tr, go, [c for c, _ in kids], 0)]
    if impact is not None:
        head.append(mono_doc(imp, go, IMPACT_GUID, impact))
    shard_refs = "".join(f"  - {{fileID: {mr}}}\n" for _, mr in kids)
    head.append(mono_doc(burst, go, BURST_GUID,
                         f"  config: {{fileID: 11400000, guid: {config_guid}, type: 2}}\n  shards:\n{shard_refs}"
                         f"  destroyWhenFinished: {1 if destroy else 0}\n"))
    return "%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n" + "".join(head + docs), go, imp


def existing_ids(rel):
    """(root GameObject, root Transform, Impact) fileIDs and the Impact's serialized body, kept across rebuilds."""
    t = read(rel)
    m = re.search(r"--- !u!1 &(\d+)\nGameObject:(?:.*\n)*?  m_Component:\n((?:  - component: .*\n)+)", t)
    go = m.group(1)
    tr = re.search(r"--- !u!4 &(\d+)\nTransform:\n(?:  .*\n)*?  m_GameObject: \{fileID: %s\}" % go, t).group(1)
    im = re.search(r"--- !u!114 &(\d+)\nMonoBehaviour:\n(?:  .*\n)*?  m_Script: \{fileID: 11500000, guid: %s, type: 3\}\n"
                   r"  m_Name: \n  m_EditorClassIdentifier: \n((?:  [a-zA-Z].*\n)*)" % IMPACT_GUID, t)
    body = im.group(2) if im else "  positionScale: 1\n  maxDistance: 3\n"
    return (int(go), int(tr), int(im.group(1))), body


def husk_ids(rel):
    """The ids to keep: read from the prefab, or (once rebuilt) from the record this writer keeps beside it."""
    record = os.path.join(HERE, "husk_ids.json")
    known = json.load(open(record)) if os.path.exists(record) else {}
    if rel in known:
        k = known[rel]
        return (k["go"], k["tr"], k["impact"]), k["body"]
    ids, body = existing_ids(rel)
    return ids, body


# --------------------------------------------------------------------------------------------------------------------
# The edits to existing assets
# --------------------------------------------------------------------------------------------------------------------

def repoint_spent(text, root_fid, guid_):
    new, n = re.subn(r"(  SpentCrystalPrefab: )\{fileID: -?\d+, guid: [0-9a-f]+,\s+type: 3\}",
                     r"\g<1>{fileID: %d, guid: %s, type: 3}" % (root_fid, guid_), text)
    if n != 1:
        raise RuntimeError(f"expected one SpentCrystalPrefab, found {n}")
    return new


def with_omni_pool(text, impact_fid, guid_):
    if "SpentCrystalOmniBurstPool" in text:
        text = re.sub(r"(  m_Name: SpentCrystalOmniBurstPool\n(?:.*\n)*?  prefab: )\{[^}]*\}",
                      r"\g<1>{fileID: %d, guid: %s, type: 3}" % (impact_fid, guid_), text)
        return text
    m = re.search(r"--- !u!1 &7354419363716200001\n(?:.*\n)*?(?=--- !u!1 &7354419363716200002\n)", text)
    block = m.group(0)
    block = (block.replace("7354419363716200001", "7354419363716200006")
             .replace("29521603721090001", "29521603721090006")
             .replace("1847103263696200001", "1847103263696200006")
             .replace("SpentCrystalDummyPool", "SpentCrystalOmniBurstPool"))
    block = re.sub(r"  prefab: \{[^}]*\}", "  prefab: {fileID: %d, guid: %s, type: 3}" % (impact_fid, guid_), block)
    at = text.find("&1847103263696200005")
    nxt = text.find("\n--- ", at) if at >= 0 else -1
    end = nxt + 1 if nxt >= 0 else len(text)
    text = text[:end] + block + text[end:]
    text = text.replace("  - {fileID: 29521603721090005}\n", "  - {fileID: 29521603721090005}\n  - {fileID: 29521603721090006}\n", 1)
    return text


def with_fusion_juice(text, spark_root_burst_fid, spark_guid, body_gain):
    text = re.sub(r"\n  mateBodyGain: .*\n  mateSpark: .*\n?$", "\n", text)
    if not text.endswith("\n"):
        text += "\n"
    return text + f"  mateBodyGain: {fmt(body_gain)}\n  mateSpark: {{fileID: {spark_root_burst_fid}, guid: {spark_guid}, type: 3}}\n"


# --------------------------------------------------------------------------------------------------------------------

def outputs() -> dict:
    cap, spark = E.load_spec(CAPTURE_SPEC), E.load_spec(SPARK_SPEC)
    out = {}
    for spec in (cap, spark):
        out.update(E.mesh_texts(spec))
    cap_cfg, spark_cfg = guid("config/capture"), guid("config/spark")
    out[f"{SO_DIR}/CrystalCaptureShardBurst.asset"] = config_text(cap, "CrystalCaptureShardBurst")
    out[f"{SO_DIR}/CrystalCaptureShardBurst.asset.meta"] = NATIVE_META.format(guid=cap_cfg, main=11400000)
    out[f"{SO_DIR}/CrystalFusionMateSpark.asset"] = config_text(spark, "CrystalFusionMateSpark")
    out[f"{SO_DIR}/CrystalFusionMateSpark.asset.meta"] = NATIVE_META.format(guid=spark_cfg, main=11400000)

    record = {}
    for element, (name, mat) in HUSKS.items():
        rel = f"{ENV}/{name}.prefab"
        ids, body = husk_ids(rel)
        text, _, _ = burst_prefab(name, cap, element, mat, cap_cfg, ids=ids, impact=body)
        out[rel] = text
        record[rel] = {"go": ids[0], "tr": ids[1], "impact": ids[2], "body": body}
    out["Tools/Build/look_kit/husk_ids.json"] = json.dumps(record, indent=1, sort_keys=True) + "\n"

    omni_guid = guid("prefab/omni")
    text, omni_go, omni_imp = burst_prefab("CrystalShardBurstOmni", cap, "Omni", OMNI_MATERIAL, cap_cfg,
                                           impact="  positionScale: 1\n  maxDistance: 3\n")
    out[f"{PREFAB_DIR}/CrystalShardBurstOmni.prefab"] = text
    out[f"{PREFAB_DIR}/CrystalShardBurstOmni.prefab.meta"] = PREFAB_META.format(guid=omni_guid)

    spark_guid = guid("prefab/spark")
    text, _, _ = burst_prefab("CrystalFusionMateSpark", spark, "Fusion", HUSKS["Charge"][1], spark_cfg, destroy=True)
    out[f"{PREFAB_DIR}/CrystalFusionMateSpark.prefab"] = text
    out[f"{PREFAB_DIR}/CrystalFusionMateSpark.prefab.meta"] = PREFAB_META.format(guid=spark_guid)
    spark_burst = fid("CrystalFusionMateSpark/burst")

    for rel, guid_ in ((f"{SO_DIR}.meta", guid("folder/so")), (f"{PREFAB_DIR}.meta", guid("folder/prefab"))):
        out[rel] = E.PM.FOLDER_META.format(guid=guid_)

    time_rel = f"{ENV}/CrystalTimeDandruff.prefab"
    time_guid = re.search(r"guid: ([0-9a-f]+)", read(time_rel + ".meta")).group(1)
    out[f"{ENV}/CrystalTime.prefab"] = repoint_spent(read(f"{ENV}/CrystalTime.prefab"), record[time_rel]["go"], time_guid)
    out[f"{ENV}/Crystal.prefab"] = repoint_spent(read(f"{ENV}/Crystal.prefab"), omni_go, omni_guid)
    out[f"{ENV}/PrismManagers.prefab"] = with_omni_pool(read(f"{ENV}/PrismManagers.prefab"), omni_imp, omni_guid)
    out["Assets/Resources/CrystalHullFusionConfig.asset"] = with_fusion_juice(
        read("Assets/Resources/CrystalHullFusionConfig.asset"), spark_burst, spark_guid, 0.7)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    out = outputs()
    drift = []
    for rel, text in sorted(out.items()):
        path = os.path.join(ROOT, rel)
        current = open(path, encoding="utf-8").read() if os.path.exists(path) else None
        if current == text:
            continue
        if a.check:
            drift.append(rel)
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("wrote", rel)
    if a.check:
        for d in drift:
            print("DRIFT", d)
        print("wire_crystal_capture.py --check:", "FAIL" if drift else "ok")
        return 1 if drift else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
