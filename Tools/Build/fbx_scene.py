#!/usr/bin/env python3
"""Read a binary FBX as a scene: every mesh part placed by its node transforms, with UVs and material slots.

    python3 Tools/Build/fbx_scene.py <file.fbx>        # print the parts, their slots and triangle counts
    python3 Tools/Build/fbx_scene.py self-test

A READER (the repo's own codec, Tools/Build/fbx_binary.py; no Blender, no new packages). Used by
Tools/Build/asset_previews.py for the atlas's model viewer. What it returns, per part:

  name, M (4x4 world matrix in file space), V (n,3 vertices), polys (list of vertex-index lists),
  slot (per polygon: an index into `materials`), uv (per polygon-vertex, aligned with polys; None without UVs),
  materials (the part's material names in slot order, as Unity reads them for its externalObjects remap).

Transforms: T * Rpre * R * S, then the geometric offset, chained up the Model parents. The topmost ancestor's
rotation is dropped when it is only the exporter's axis turn (+-90 about X, Blender's), so every file stays in the
frame the rest of the kit assumes (file +Z up, +Y the nose). Pivots and post-rotations are not applied (none of the
repo's models use them, measured 2026-12-09).
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "vessel_model"))
import fbx_binary as F  # noqa: E402
from fbx_probe import arr, name_of, obj_id, props70, subclass_of  # noqa: E402


def euler_xyz(deg) -> np.ndarray:
    """FBX's default rotation order (eEulerXYZ): X first, then Y, then Z, so R = Rz @ Ry @ Rx."""
    x, y, z = (math.radians(float(a)) for a in deg)
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def trs(t=(0, 0, 0), r=(0, 0, 0), s=(1, 1, 1), pre=(0, 0, 0)) -> np.ndarray:
    M = np.eye(4)
    M[:3, :3] = euler_xyz(pre) @ euler_xyz(r) @ np.diag([float(v) for v in s])
    M[:3, 3] = [float(v) for v in t]
    return M


def _vec(p, key, default):
    v = p.get(key)
    if isinstance(v, (tuple, list)) and len(v) >= 3:
        return tuple(float(a) for a in v[-3:])
    return default


def axis_turn(r) -> bool:
    """Only the exporter's axis conversion: +-90 about X and nothing else."""
    x, y, z = r
    return abs(abs(x) - 90) < 1e-3 and abs(y) < 1e-3 and abs(z) < 1e-3


def read(path: str) -> list[dict]:
    nodes, _version, _footer = F.read(path)
    top = {n.name: n for n in nodes}
    objects = top["Objects"]
    conns = top.get("Connections")
    by_id = {obj_id(o): o for o in objects.children}
    parent, kids = {}, {}
    for c in conns.children if conns else []:
        if c.name != "C" or len(c.props) < 3 or c.props[0][1] not in ("OO", b"OO"):
            continue
        child, par = c.props[1][1], c.props[2][1]
        parent.setdefault(child, []).append(par)
        kids.setdefault(par, []).append(child)

    def model_of(oid):
        return next((p for p in parent.get(oid, []) if p in by_id and by_id[p].name == "Model"), None)

    def local(mid, is_top):
        p = props70(by_id[mid])
        r = _vec(p, "Lcl Rotation", (0, 0, 0))
        pre = _vec(p, "PreRotation", (0, 0, 0))
        if is_top and axis_turn(r) and pre == (0, 0, 0):
            r = (0, 0, 0)
        if is_top and axis_turn(pre) and r == (0, 0, 0):
            pre = (0, 0, 0)
        return trs(_vec(p, "Lcl Translation", (0, 0, 0)), r, _vec(p, "Lcl Scaling", (1, 1, 1)), pre)

    def world(mid):
        chain = []
        m = mid
        while m is not None and len(chain) < 64:
            chain.append(m)
            m = model_of(m)
        M = np.eye(4)
        for i, m in enumerate(reversed(chain)):
            M = M @ local(m, i == 0)
        return M

    parts = []
    for o in objects.children:
        if o.name != "Geometry" or subclass_of(o) != "Mesh":
            continue
        V = np.array(arr(o, "Vertices"), dtype=float).reshape(-1, 3)
        idx = arr(o, "PolygonVertexIndex")
        polys, cur = [], []
        for i in idx:
            if i < 0:
                cur.append(~i)
                polys.append(cur)
                cur = []
            else:
                cur.append(i)
        mid = model_of(obj_id(o))
        M = np.eye(4)
        mats = []
        name = name_of(o)
        if mid is not None:
            M = world(mid)
            mp = props70(by_id[mid])
            g = trs(_vec(mp, "GeometricTranslation", (0, 0, 0)), _vec(mp, "GeometricRotation", (0, 0, 0)),
                    _vec(mp, "GeometricScaling", (1, 1, 1)))
            M = M @ g
            name = name_of(by_id[mid]) or name
            mats = [name_of(by_id[k]) for k in kids.get(mid, []) if k in by_id and by_id[k].name == "Material"]
        # material slot per polygon
        slot = np.zeros(len(polys), dtype=np.int32)
        le = o.first("LayerElementMaterial")
        if le is not None:
            m = arr(le, "Materials")
            mode = le.first("MappingInformationType")
            mode = mode.props[0][1] if mode is not None and mode.props else b"AllSame"
            mode = mode.decode() if isinstance(mode, bytes) else mode
            if m and mode == "ByPolygon" and len(m) >= len(polys):
                slot = np.asarray(m[:len(polys)], dtype=np.int32)
            elif m:
                slot[:] = int(m[0])
        # UVs per polygon-vertex
        uv = None
        lu = o.first("LayerElementUV")
        if lu is not None:
            U = np.array(arr(lu, "UV"), dtype=float).reshape(-1, 2)
            ui = arr(lu, "UVIndex")
            mode = lu.first("MappingInformationType")
            mode = mode.props[0][1] if mode is not None and mode.props else b""
            mode = mode.decode() if isinstance(mode, bytes) else mode
            flat = [v for p in polys for v in p]
            if len(U):
                if mode == "ByPolygonVertex":
                    sel = np.asarray(ui, dtype=np.int64) if len(ui) == len(flat) else np.arange(len(flat))
                elif mode in ("ByVertice", "ByVertex", "ByControlPoint"):
                    base = np.asarray(flat, dtype=np.int64)
                    sel = np.asarray(ui, dtype=np.int64)[base] if len(ui) else base
                else:
                    sel = None
                if sel is not None and sel.max(initial=0) < len(U):
                    uv = U[sel]
        Vh = np.c_[V, np.ones(len(V))] @ M.T
        parts.append({"name": name, "M": M, "V": Vh[:, :3], "polys": polys, "slot": slot, "uv": uv,
                      "materials": mats})
    return parts


def triangles(parts: list[dict]):
    """Fan-triangulate every part: (T (n,3,3) positions, UV (n,3,2) or None, slot (n,) global slot ids, names)."""
    T, UV, S, names = [], [], [], []
    has_uv = any(p["uv"] is not None for p in parts)
    for p in parts:
        base = len(names)
        mats = p["materials"] or [p["name"]]
        names += mats
        V, k = p["V"], 0
        for pi, poly in enumerate(p["polys"]):
            n = len(poly)
            s = base + min(int(p["slot"][pi]), len(mats) - 1) if len(p["slot"]) else base
            for i in range(1, n - 1):
                T.append((V[poly[0]], V[poly[i]], V[poly[i + 1]]))
                if has_uv:
                    if p["uv"] is not None:
                        UV.append((p["uv"][k], p["uv"][k + i], p["uv"][k + i + 1]))
                    else:
                        UV.append(((0, 0), (0, 0), (0, 0)))
                S.append(s)
            k += n
    T = np.asarray(T, dtype=float).reshape(-1, 3, 3)
    return T, (np.asarray(UV, dtype=float).reshape(-1, 3, 2) if has_uv else None), np.asarray(S, dtype=np.int32), names


def self_test() -> int:
    ok = True
    R = euler_xyz((90, 0, 0))
    good = np.allclose(R @ [0, 1, 0], [0, 0, 1])
    print(("  ok   " if good else "  FAIL ") + "a 90-degree X turn takes +Y to +Z")
    ok &= good
    M = trs((1, 2, 3), (0, 0, 90), (2, 2, 2))
    good = np.allclose(M @ [1, 0, 0, 1], [1, 4, 3, 1])
    print(("  ok   " if good else "  FAIL ") + "translate, rotate and scale apply in FBX order")
    ok &= good
    good = axis_turn((-90, 0, 0)) and not axis_turn((-90, 10, 0))
    print(("  ok   " if good else "  FAIL ") + "only a pure X axis turn counts as the exporter's")
    ok &= good
    return 0 if ok else 1


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "self-test":
        return self_test()
    for p in read(argv[0]):
        print(f"{p['name']}: {len(p['polys'])} polys, slots {p['materials']}, uv {'yes' if p['uv'] is not None else 'no'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
