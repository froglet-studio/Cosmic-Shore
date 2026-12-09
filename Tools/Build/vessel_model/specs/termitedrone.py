"""
termitedrone - the Termite's DRONE, the worker caste the queen deploys (QueenDronesVesselAction / DeployDronesAction
spawn `Assets/_Prefabs/FloraAndFauna/TermiteDrone.prefab`). Until now the drone drew the shared spindle braid
(`bonita.fbx` BezierCurve.001, the mesh every living spindle draws), stretched (3.5, 2.5, 1) on its body transform.
Garrett, 2026-12-09: "a proper model for its hull and termites".

A spaceship inspired by a termite WORKER, never the insect: a small, blind, soft-bodied builder. Clade -> ship:
  round blind head    -> a domed sensor head with a dark visor band (workers have no eyes: no glass)
  short mandibles     -> two stubby grab jaws: the drone carries mass (its BoidBlock prism trails behind it)
  soft long abdomen   -> a core pod under three floating ring plates, the rear one a thruster collar
  legs                -> two pairs of short side skids, the only legs that read at this size
One material (the prefab's MeshRenderer has one): the shape carries the read, not the colour.

Contract (the drone prefab draws it by a MeshFilter):
  file      Assets/_Models/Fauna/TermiteDrone.fbx (new guid); TermiteDrone.prefab's MeshFilter swaps bonita.fbx's guid
            for this one, keeping the mesh fileID: the mesh node and geometry are named `BezierCurve.001`, as Unity
            derives a model's sub-asset ids from type + name (fileIdsGeneration 2, Docs/VesselModels: Goby LESSONS 48)
  frame     preset "yup_baked" (bonita's: Y-up, cm), modelled nose -Y, up +Z, left +X (Unity nose +Z)
  size      about the braid's drawn size under its old stretch (0.47 x 0.36 x 0.27 u): 0.36 wide, 0.24 tall, 0.66
            long, so the swarm keeps its density on screen; the body transform's stretch is reset to (1, 1, 1)
  rig       a single `hull` bone: nothing animates it (the Boid steers the whole drone)
"""

import math

NAME = "TermiteDrone"
OUTPUT = "Assets/_Models/Fauna/TermiteDrone.fbx"
ARMATURE = "rig"
MESH_NODE = "BezierCurve.001"
SLOTS = ("Material",)


def superellipse_pts(w, ht, hb, n=20, p=2.4):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        x = w * math.copysign(abs(c) ** (2 / p), c)
        z = (ht if s >= 0 else -hb) * abs(s) ** (2 / p)
        pts.append((x, z))
    return pts


def build(ctx):
    import bpy  # noqa: F401
    from mathutils import Vector
    from _common import box_uv
    f, rig = ctx.forms, ctx.rig
    Station = f.Station
    parts = []

    def new(obj):
        f.ensure_slots(obj, SLOTS)
        f.paint(obj, 0)
        parts.append(obj)
        return obj

    # head: a blind sensor dome with a visor band pressed in
    HEAD = [(-0.330, 0.050, 0.035, 0.030), (-0.310, 0.105, 0.075, 0.055), (-0.270, 0.135, 0.095, 0.070),
            (-0.215, 0.130, 0.090, 0.068), (-0.175, 0.095, 0.065, 0.050)]
    head = new(f.loft("head", [Station((0, y, 0.0), superellipse_pts(w, ht, hb)) for y, w, ht, hb in HEAD]))
    f.inset_faces(head, lambda c, n, k: n.y < -0.30 and 0.004 < c.z < 0.046, 0.005, depth=0.004)

    # grab jaws
    for s in (1, -1):
        jaw = f.tube_along("jaw.%s" % ("L" if s > 0 else "R"), [(0.060 * s, -0.345, -0.025), (0.050 * s, -0.385, -0.030), (0.018 * s, -0.405, -0.030)],
                           [0.018, 0.014, 0.006], segments=8)
        new(jaw)

    # thorax
    TH = [(-0.150, 0.080, 0.055, 0.045), (-0.110, 0.115, 0.070, 0.055), (-0.060, 0.105, 0.065, 0.052), (-0.030, 0.070, 0.048, 0.040)]
    new(f.loft("thorax", [Station((0, y, 0.0), superellipse_pts(w, ht, hb)) for y, w, ht, hb in TH]))

    # abdomen: a core pod under three floating ring plates
    CORE = [(0.000, 0.070, 0.050, 0.045), (0.050, 0.140, 0.095, 0.080), (0.150, 0.160, 0.108, 0.090),
            (0.250, 0.145, 0.098, 0.082), (0.315, 0.095, 0.065, 0.055), (0.335, 0.040, 0.030, 0.025)]
    new(f.loft("core", [Station((0, y, 0.0), superellipse_pts(w, ht, hb)) for y, w, ht, hb in CORE]))
    for i, (y0, y1) in enumerate(((0.045, 0.115), (0.135, 0.205), (0.225, 0.290))):
        sts = []
        for j in range(3):
            y = y0 + (y1 - y0) * j / 2
            w, ht, hb = (0.150, 0.102, 0.086) if i < 2 else (0.132, 0.090, 0.075)
            g, th = 0.014, 0.016 + 0.004 * j
            outer = superellipse_pts(w + g + th, ht + g + th, hb + g + th, n=24)
            inner = superellipse_pts(w + g, ht + g, hb + g, n=24)
            sts.append((y, outer, inner))
        # a ring: loft the outer skin and the inner skin and cap them as one closed band
        ring_o = f.loft("ring.%d" % i, [Station((0, y, 0.0), o) for y, o, _ in sts], cap_start=False, cap_end=False)
        ring_i = f.loft("ring.%d.in" % i, [Station((0, y, 0.0), list(reversed(n_))) for y, _, n_ in sts], cap_start=False, cap_end=False)
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(ring_o.data)
        bm.from_mesh(ring_i.data)
        bm.verts.ensure_lookup_table()
        nv = len(ring_o.data.vertices)
        m = 24
        for a, b in ((0, nv), (nv - m, 2 * nv - m)):  # front rims, back rims
            for k in range(m):
                k2 = (k + 1) % m
                try:
                    bm.faces.new((bm.verts[a + k], bm.verts[a + k2], bm.verts[b + (m - 1 - k2) % m], bm.verts[b + (m - 1 - k) % m]))
                except ValueError:
                    pass
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(ring_o.data)
        bm.free()
        bpy.data.objects.remove(ring_i, do_unlink=True)
        f.set_smooth(ring_o, False)
        new(ring_o)

    # thruster collar at the tail
    new(f.lathe("nozzle", [(0.000, 0.000), (0.035, 0.000), (0.050, 0.020), (0.048, 0.045), (0.030, 0.050), (0.000, 0.050)],
                segments=16, axis=(0, 1, 0), origin=(0, 0.350, 0.0)))

    # two pairs of short side skids
    for s in (1, -1):
        for i, y in enumerate((-0.120, -0.040)):
            hip = Vector((0.150 * s, y, -0.020))
            toe = Vector((0.215 * s, y + 0.050 * (i * 2 - 1), -0.085))
            new(f.tube_along("skid.%d.%s" % (i, "L" if s > 0 else "R"), [hip, (hip + toe) * 0.5 + Vector((0.01 * s, 0, 0.02)), toe], [0.016, 0.014, 0.008], segments=8))

    for p in parts:
        if p.name.startswith(("ring", "thorax", "nozzle")):
            f.bevel(p, width=0.004, segments=1, angle_deg=35)
    mesh = f.join(parts, MESH_NODE, SLOTS)
    mesh.data.name = MESH_NODE
    box_uv(mesh)

    arm = rig.build_armature(ARMATURE, [rig.BoneSpec("hull", (0, 0, 0), (0, -0.2, 0))])
    rig.skin_rigid(mesh, arm, group_to_bone={}, default_bone="hull", bake_park=False)
    lo, hi = f.bounds(mesh)
    ctx.log("bounds (blender) %s .. %s, %d tris" % (tuple(round(v, 3) for v in lo), tuple(round(v, 3) for v in hi), f.tri_count(mesh)))
    return {
        "armature": arm, "mesh": mesh,
        "spec": {
            "preset": "yup_baked", "armature": ARMATURE, "mesh_node": MESH_NODE,
            "bones": ["hull"], "takes": [], "pose_takes": [], "take_parity": False,
            "shapes": [], "slots": list(SLOTS),
            "bounds_blender": (tuple(lo), tuple(hi)), "bounds_tol": 0.05,
            "min_travel": 0.0, "min_slot_share": 0.0,
        },
    }
