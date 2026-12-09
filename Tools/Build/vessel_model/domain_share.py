#!/usr/bin/env python3
"""
domain_share - what each vessel prefab REALLY paints with its team colour, measured offline, and the gate that keeps
every hull "mostly the base material, with the domain as racing stripes" (Garrett, 2026-12-02: "A vessel should be
mostly the base material and the domain material should be like racing stripes on a tron lightcycle. some vessels
seem to have this relationship swapped like the manta").

    python3 Tools/Build/vessel_model/domain_share.py              the table: per vessel, every slot as Unity orders it
    python3 Tools/Build/vessel_model/domain_share.py --check      exit 1 when a hull paints the wrong slot or too much
    python3 Tools/Build/vessel_model/domain_share.py --self-test  prove the order rule and the gate fire

WHY THIS EXISTS. Two things decide which surface wears the team colour, and neither is visible in a file:

1. UNITY'S SUBMESH ORDER IS NOT THE FBX'S MATERIAL ORDER. Unity makes one submesh per material in the order the
   POLYGONS first use them, not in the order the materials are listed on the model. The Manta's file lists
   (accent, BASE, windsheild, N) but its first polygon is BASE, so Unity's slots are (BASE, windsheild, accent, N).
   The evidence: the Manta renderer's original, editor-written array was [BlueBase, Screen, GreenAccent, Lime],
   exactly the .meta's by-name remap in first-use order; the Ark's first build "painted the bulkhead with the engine
   ember" by trusting the list order (Docs/Voyages/night/ark_feel_DONE.md); and a 2026-10-18 pass that "fixed" the
   Manta array into list order swapped its body and domain, which is what the owner saw.
   A position-keyed array (a renderer's own m_Materials) therefore has to be written in FIRST-USE order. Anything
   keyed by NAME (the .meta's externalObjects) or by material IDENTITY (VesselCustomization._domainReplacesMaterials)
   does not care, which is why identity is the rule.

2. THE LEGACY PAINT PATH IS POSITIONAL. With _domainReplacesMaterials empty, ShipHelper.ApplyShipMaterial paints a
   SkinnedMeshRenderer's materials[0] - Unity's first submesh, which on every hull whose first polygon is body is
   the BODY. The Goby, Honeyguide, Orca, Wrasse and Serpent wore their team colour over the whole hull this way.

So this reads each vessel prefab the way the game does: VesselCustomization's ship geometries -> the renderer (a
child skinned mesh for a model root, as ResolveModelGeometries does) -> each slot's material (the renderer's own array,
an instance's material override, or the model .meta's by-name remap) in Unity's order -> the slots the domain repaint
reaches -> each slot's share of the hull's surface area (polygon area from the FBX, Tools/Build/fbx_binary.py).

THE GATE (--check), per drawn hull:
  - the domain repaint reaches the model's DOMAIN material (named Domain or accent*) and no other;
  - no slot keeps a Domain placeholder unpainted (GreenAccent or the Squirrel's RedAccent: one colour on every team);
  - no slot wears a model's EMBEDDED material (a slot the .fbx.meta does not remap is outside the colour set);
  - the boost flare (VesselAnimation.FlareEngine) finds the hull's ENGINE material through
    VesselCustomization._engineMaterials and lights nothing else. It used to light slot 3, which Unity's first-use
    order made the engine on fewer than half the hulls, and the velocity flare lit slot 0, the body on most.
  - the painted share is at most MAX_DOMAIN_SHARE and the body is at least MIN_BODY_SHARE of the surface.
Reader only: writes nothing.
"""
import argparse
import glob
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.dirname(HERE))
import fbx_binary as F  # noqa: E402

PREFABS = "Assets/_Prefabs/Spacevessels/*.prefab"
DOMAIN_PLACEHOLDER = "539a8c65974bf0b48aae77d83884c13b"   # GreenAccentVesselMaterial: the slot the domain replaces
RED_PLACEHOLDER = "5e4677e2359056046839d737e79d18cc"      # RedAccentVesselMaterial: the Squirrel's domain placeholder
PLACEHOLDERS = {DOMAIN_PLACEHOLDER: "jade", RED_PLACEHOLDER: "ruby"}
ENGINE_MATERIAL = "0c127fffc48780b4d93a10811a37ae8a"      # EngineVesselMaterial: what the boost flare finds
ROOT_GO_FILEID = "919132149155446097"                     # a model's root GameObject in every Unity model import
# Racing stripes, not paint jobs. The fleet's measured band after this change: 6.7 % (Manta) .. 30 % (Squirrel).
MAX_DOMAIN_SHARE = 0.30
MIN_BODY_SHARE = 0.55


def _role_of_name(name):
    """The role an FBX material NAME claims (the fleet names Domain/Body/Window/Engine, the artist files
    accent/BASE/windsheild/N, either with a Blender '.00n' suffix)."""
    base = name.split(".")[0].lower()
    return {"domain": "domain", "accent": "domain", "body": "body", "base": "body", "window": "window",
            "windsheild": "window", "windshield": "window", "engine": "engine", "n": "engine"}.get(base, "?")


def _v(node, i=0):
    x = node.props[i][1]
    return x.decode("utf-8", "replace") if isinstance(x, (bytes, bytearray)) else x


def _tri_area(p0, p1, p2):
    u = [p1[k] - p0[k] for k in range(3)]
    w = [p2[k] - p0[k] for k in range(3)]
    c = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
    return 0.5 * math.sqrt(c[0] * c[0] + c[1] * c[1] + c[2] * c[2])


def unity_slots(materials_listed, poly_materials):
    """Unity's submesh order: each material index in the order a polygon first uses it."""
    order = []
    for m in poly_materials:
        if m not in order:
            order.append(m)
    return [materials_listed[i] if i < len(materials_listed) else "slot%d" % i for i in order], order


_FBX = {}


def fbx_meshes(path):
    """Per mesh: [(name, area share)] in UNITY's slot order. Cached."""
    if path in _FBX:
        return _FBX[path]
    nodes = F.read(path)[0]
    top = {n.name: n for n in nodes}
    objs = top["Objects"]
    geoms = {_v(g): g for g in objs.find("Geometry") if _v(g, 2) == "Mesh"}
    models = {_v(m) for m in objs.find("Model")}
    mats = {_v(m): _v(m, 1).split("\x00")[0] for m in objs.find("Material")}
    geom_model, model_mats = {}, {}
    for c in top["Connections"].find("C"):
        if _v(c) != "OO":
            continue
        a, b = _v(c, 1), _v(c, 2)
        if a in geoms and b in models:
            geom_model[a] = b
        if a in mats and b in models:
            model_mats.setdefault(b, []).append(mats[a])
    out = []
    for gid, g in geoms.items():
        verts = _v(g.first("Vertices"))
        idx = _v(g.first("PolygonVertexIndex"))
        lem = g.first("LayerElementMaterial")
        by_poly = lem is not None and _v(lem.first("MappingInformationType")) == "ByPolygon"
        mlist = list(_v(lem.first("Materials"))) if lem is not None else [0]
        areas, polys, poly = {}, [], []
        for k in idx:
            poly.append(~k if k < 0 else k)
            if k < 0:
                pi = len(polys)
                m = mlist[pi] if by_poly else mlist[0]
                polys.append(m)
                p = [(verts[3 * i], verts[3 * i + 1], verts[3 * i + 2]) for i in poly]
                areas[m] = areas.get(m, 0.0) + sum(_tri_area(p[0], p[j], p[j + 1]) for j in range(1, len(p) - 1))
                poly = []
        names, order = unity_slots(model_mats.get(geom_model.get(gid), []), polys)
        total = sum(areas.values()) or 1.0
        out.append([(names[s], areas[m] / total, areas[m]) for s, m in enumerate(order)])
    _FBX[path] = out
    return out


_GUIDS = None


def guid_paths():
    global _GUIDS
    if _GUIDS is None:
        _GUIDS = {}
        for meta in glob.glob(os.path.join(REPO, "Assets/**/*.meta"), recursive=True):
            if meta.lower().endswith((".mat.meta", ".fbx.meta")):
                with open(meta, errors="replace") as f:
                    for line in f:
                        if line.startswith("guid:"):
                            _GUIDS[line.split()[1]] = meta[:-5]
                            break
    return _GUIDS


def mat_name(guid):
    p = guid_paths().get(guid or "", "")
    return os.path.basename(p)[:-4] if p.endswith(".mat") else (guid or "none")


def meta_remap(fbx):
    with open(fbx + ".meta", errors="replace") as f:
        meta = f.read()
    return {m.group(1).strip(): m.group(2) for m in re.finditer(
        r"type: UnityEngine:Material\n.*\n\s+name: (.*)\n\s+second: \{fileID: \d+, guid: ([0-9a-f]+)", meta)}


_DOC = re.compile(r"^--- !u!(\d+) &(-?\d+)( stripped)?\n", re.M)
_REF = re.compile(r"\{fileID: (-?\d+)(?:,\s+guid: ([0-9a-f]+),\s+type: \d+)?\}")


def _docs(text):
    out, ms = {}, list(_DOC.finditer(text))
    for i, m in enumerate(ms):
        out[m.group(2)] = (int(m.group(1)), bool(m.group(3)),
                           text[m.end(): ms[i + 1].start() if i + 1 < len(ms) else len(text)])
    return out


def _field(body, key):
    m = re.search(r"^  %s: (.*(?:\n    \S.*)*)" % key, body, re.M)
    return m.group(1) if m else None


def _list(body, key):
    m = re.search(r"^  %s:\s*(\[\])?\n((?:  - .*\n(?:    .*\n)*)*)" % key, body, re.M)
    if not m or m.group(1):
        return []
    return [_REF.search(item).groups() for item in m.group(2).split("\n  - ") if _REF.search(item)]


def _name(body):
    m = re.search(r"m_Name: (.*)", body)
    return m.group(1).strip() if m else "?"


def resolve(prefab):
    """[{hull, model, slots: [(fbx name, material guid, share, painted)]}] for every ship geometry that draws."""
    with open(prefab, errors="replace") as f:
        D = _docs(f.read())
    vc = next((b for c, s, b in D.values() if c == 114 and "_shipGeometries:" in b), None)
    if vc is None:
        return None
    geoms = [fid for fid, _g in _list(vc, "_shipGeometries")]
    identities = [g for _f, g in _list(vc, "_domainReplacesMaterials") if g]
    slot_index = int(_field(vc, "_domainMaterialSlot") or 1)
    engines = [g for _f, g in _list(vc, "_engineMaterials") if g]
    instances = {}
    for iid, (c, _s, body) in D.items():
        if c != 1001:
            continue
        src = _REF.search(_field(body, "m_SourcePrefab")).group(2)
        over = {}
        # Unity QUOTES this path ('m_Materials.Array.data[0]'); an unquoted-only pattern silently read the Squirrel's
        # and the Goby's overrides as absent.
        for m in re.finditer(r"- target: \{fileID: (-?\d+),\s+guid: ([0-9a-f]+),\s+type: 3\}\n\s+propertyPath: "
                             r"'?m_Materials\.Array\.data\[(\d+)\]'?\n\s+value: ?\n\s+objectReference: "
                             r"\{fileID: -?\d+(?:,\s+guid: ([0-9a-f]+))?", body):
            if m.group(2) == src:   # an override on this instance's own model (not a nested prefab's)
                over.setdefault(m.group(1), {})[int(m.group(3))] = m.group(4)
        parent = re.search(r"m_TransformParent: \{fileID: (-?\d+)\}", body).group(1)
        instances[iid] = (guid_paths().get(src, ""), over, parent)

    hulls = []
    for gid in geoms:
        if gid not in D:
            hulls.append({"hull": "missing " + gid, "error": "a ship geometry points at nothing"})
            continue
        c, stripped, body = D[gid]
        if stripped:
            src_id, src_g = _REF.search(_field(body, "m_CorrespondingSourceObject")).groups()
            iid = _REF.search(_field(body, "m_PrefabInstance")).group(1)
            path, over, _p = instances.get(iid, ("", {}, ""))
            if path.lower().endswith(".fbx"):
                hulls.append(_model_hull(os.path.basename(path), path, over))
            continue
        comps = re.findall(r"component: \{fileID: (-?\d+)\}", body)
        rend = next((D[x] for x in comps if x in D and D[x][0] in (23, 137)), None)
        if rend is not None:
            mesh = _REF.search(_field(rend[2], "m_Mesh") or "{fileID: 0}") if rend[0] == 137 else None
            if rend[0] == 23:
                mf = next((D[x] for x in comps if x in D and D[x][0] == 33), None)
                mesh = _REF.search(_field(mf[2], "m_Mesh")) if mf else None
            path = guid_paths().get(mesh.group(2) if mesh else "", "")
            if not path.lower().endswith(".fbx"):
                continue   # a primitive or generated part: no FBX to measure (no vessel hull is drawn that way today)
            array = [g for _f, g in _list(rend[2], "m_Materials")]
            hulls.append(_array_hull(_name(body), path, array, rend[0] == 137))
            continue
        # no renderer on the geometry: ResolveModelGeometries paints the model nested under it
        trs = [x for x in comps if x in D and D[x][0] == 4]
        for path, over, parent in instances.values():
            if trs and parent == trs[0] and path.lower().endswith(".fbx"):
                hulls.append(_model_hull(_name(body) + "/" + os.path.basename(path), path, over))
                break
    for h in hulls:
        if "slots" not in h:
            continue
        skinned = h.pop("skinned", True)
        if identities:
            painted = {i for i, s in enumerate(h["slots"]) if s[1] in identities}
        else:
            painted = {0 if skinned else min(slot_index, len(h["slots"]) - 1)}
        h["slots"] = [(n, g, share, i in painted) for i, (n, g, share) in enumerate(h["slots"])]
        h["by_identity"] = bool(identities)
        h["engines"] = engines
    return hulls


def _model_hull(label, path, over):
    mesh = fbx_meshes(path)[0]
    remap = meta_remap(path)
    if len(over) > 1:
        raise ValueError("%s: material overrides on %d renderers of one model; this reader expects one" % (label, len(over)))
    over = next(iter(over.values()), {})
    slots = [(n, over.get(i) or remap.get(n) or "embedded:" + n, share) for i, (n, share, _a) in enumerate(mesh)]
    return {"hull": label, "model": os.path.basename(path), "slots": slots, "skinned": True}


def _array_hull(label, path, array, skinned):
    mesh = fbx_meshes(path)[0]
    slots = [(n, array[i] if i < len(array) else "none", share) for i, (n, share, _a) in enumerate(mesh)]
    return {"hull": label, "model": os.path.basename(path), "slots": slots, "skinned": skinned, "array": True}


def problems(h):
    out = []
    dom = sum(s[2] for s in h["slots"] if s[3])
    body = sum(s[2] for s in h["slots"] if not s[3] and _role_of_name(s[0]) == "body")
    for n, g, share, painted in h["slots"]:
        role = _role_of_name(n)
        if painted and role != "domain":
            out.append("the team colour lands on '%s' (%s, %.0f%% of the hull)" % (n, role, share * 100))
        if not painted and role == "domain":
            out.append("the domain stripes '%s' are never repainted (they wear %s)" % (n, mat_name(g)))
        if not painted and g in PLACEHOLDERS:
            out.append("'%s' keeps the %s placeholder on every team" % (n, PLACEHOLDERS[g]))
        if g.startswith("embedded:"):
            out.append("'%s' wears the model's embedded material (no remap in the .fbx.meta), outside the colour set" % n)
        # The boost flare (VesselAnimation.FlareEngine) lights every slot wearing one of _engineMaterials.
        engines = h.get("engines")
        if engines is not None:
            if role == "engine" and g not in engines:
                out.append("the engine '%s' wears %s, so the boost flare never lights it" % (n, mat_name(g)))
            if role != "engine" and g in engines:
                out.append("the boost flare lights '%s' (%s, %.0f%% of the hull)" % (n, role, share * 100))
    if dom > MAX_DOMAIN_SHARE:
        out.append("the domain covers %.0f%% of the hull (racing stripes stay under %.0f%%)" % (dom * 100, MAX_DOMAIN_SHARE * 100))
    if body < MIN_BODY_SHARE:
        out.append("the base material covers %.0f%% of the hull (a hull is mostly base: at least %.0f%%)" % (body * 100, MIN_BODY_SHARE * 100))
    return out, dom, body


def fleet():
    rows = []
    for p in sorted(glob.glob(os.path.join(REPO, PREFABS))):
        hulls = resolve(p)
        if hulls:
            rows.append((os.path.basename(p)[:-7], hulls))
    return rows


def self_test():
    names, order = unity_slots(["accent", "BASE", "windsheild", "N"], [1, 1, 2, 1, 0, 3, 0])
    assert names == ["BASE", "windsheild", "accent", "N"] and order == [1, 2, 0, 3], names
    swapped = {"hull": "t", "slots": [("BASE", "x", 0.86, True), ("accent", DOMAIN_PLACEHOLDER, 0.07, False),
                                      ("N", "y", 0.07, False)]}
    p, dom, _b = problems(swapped)
    assert dom == 0.86 and any("lands on 'BASE'" in x for x in p) and any("jade placeholder" in x for x in p), p
    good = {"hull": "t", "slots": [("BASE", "x", 0.86, False), ("accent", "d", 0.07, True), ("N", "y", 0.07, False)]}
    assert problems(good)[0] == [], problems(good)
    broad = {"hull": "t", "slots": [("Body", "x", 0.54, False), ("Domain", "d", 0.41, True), ("Window", "w", 0.05, False)]}
    assert any("covers 41%" in x for x in problems(broad)[0]), problems(broad)
    red = {"hull": "t", "slots": [("Domain", RED_PLACEHOLDER, 0.2, False), ("Body", "x", 0.8, False)]}
    assert any("ruby placeholder" in x for x in problems(red)[0]), problems(red)
    raw = {"hull": "t", "slots": [("Body", "x", 0.8, False), ("Domain", "d", 0.15, True), ("Engine", "embedded:Engine", 0.05, False)]}
    assert any("embedded material" in x for x in problems(raw)[0]), problems(raw)
    lit = dict(good, engines=[ENGINE_MATERIAL])
    assert any("never lights" in x for x in problems(lit)[0]), problems(lit)
    lit = {"hull": "t", "engines": ["y"], "slots": [("BASE", "y", 0.86, False), ("accent", "d", 0.07, True), ("N", "y", 0.07, False)]}
    assert any("boost flare lights 'BASE'" in x for x in problems(lit)[0]), problems(lit)
    lit = {"hull": "t", "engines": ["y"], "slots": [("BASE", "x", 0.86, False), ("accent", "d", 0.07, True), ("N", "y", 0.07, False)]}
    assert problems(lit)[0] == [], problems(lit)
    print("self-test: unity order, the wrong-slot, placeholder, embedded, engine-flare and share gates all fire")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        self_test()
        return 0
    bad = 0
    for vessel, hulls in fleet():
        for h in hulls:
            if "error" in h:
                print("%-12s %s" % (vessel, h["error"]))
                bad += 1
                continue
            p, dom, body = problems(h)
            mark = "FAIL" if p else "ok  "
            print("%s %-11s %-38s domain %3.0f%%  base %3.0f%%  %s" % (
                mark, vessel, h["model"], dom * 100, body * 100, "identity" if h["by_identity"] else
                ("array" if h.get("array") else "slot 0")))
            if not a.check or p:
                print("       " + " | ".join("%s=%s %.0f%%%s" % (n, mat_name(g).replace("VesselMaterial", ""), s * 100,
                                                                 " <TEAM>" if pt else "") for n, g, s, pt in h["slots"]))
            for x in p:
                print("       - " + x)
            bad += 1 if p else 0
    if a.check and bad:
        print("domain_share: %d hull(s) fail. Fix the wiring (use _domainReplacesMaterials, write a renderer's own "
              "array in first-use order) or move domain faces to the body." % bad)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
