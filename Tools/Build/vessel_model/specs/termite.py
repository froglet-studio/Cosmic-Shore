"""
termite - a NEW hull (no artist file) for the Termite, the queen who commands a colony (VesselClassType.Termite = 8,
Docs/Studios/TERMITE_LAB.md). Until now the Termite flew in the Manta's model (Termite.prefab is a Manta clone: its
MantaAnimation puppetry, its colliders on the Manta's bones, its fusion bakes). Garrett, 2026-12-09: "revive the
termite, but not just with a proper model for its hull and termites".

The brief: a spaceship inspired by a termite QUEEN in her nuptial flight, never the insect (Garrett, 2026-10-18).
The read from the chase camera is the swollen, banded abdomen, the long swept wings laid back along it, the
beaded antennae and the mandibles. Clade -> ship:
  head capsule        -> a rounded command module; the compound eyes are the canopy glass on its flanks, a visor
                         strip across its brow, a domain stripe down its crown (the fontanelle)
  mandibles           -> two sickle blades ahead of the head, their inner cutting edges in the domain colour
  beaded antennae     -> sensor masts of floating beads (moniliform: the termite's tell), a running light at the tip
  pronotum            -> a flat saddle shield over the thorax, the domain stripe running on down the back
  six legs            -> three pairs of short jointed landing struts splayed under the thorax
  physogastric abdomen-> the hull: a core with SEVEN floating tergite plates over it and sternite plates under it,
                         a broken domain racing stripe down the spine, a glowing spiracle port on each plate's
                         flank (the running lights), the main engine at its tip
  alate wings         -> two pairs of long narrow vanes laid back along the abdomen, a domain costa line on each
                         leading edge and a long sunken glass cell in each (the translucent membrane)
  cerci               -> four segmented thruster nacelles at the abdomen's rear flanks (MantaAnimation's thrusters)

Built ON the Manta's rig, which is what Termite.prefab binds (the borrowed-rig path, PIPELINE.md): the armature
`Armature.002`, its 15 bones at their rest, the mesh node `manta`, the geometry `Sphere.018`, the four slot names
(accent, BASE, windsheild, N) and the four shape names are the Manta's exactly, so this file under its own guid
binds every reference Termite.prefab makes into the Manta model (the skinned renderer, its 15-entry bone array,
MantaAnimation's seven parts, the wing and fin colliders) by swapping the model's guid in the prefab alone.
  file      Assets/_Models/Vessel Models/Termite.fbx (new guid; its .meta is the Manta's with that guid)
  frame     preset "yup_baked", the Manta's: the mesh node identity with the cm baked in; modelled in the Blender
            import frame, nose -Y, up +Z, the pilot's left +X
  bones     chassis   the head, mandibles, antennae, thorax, legs, abdomen and its engine (MantaAnimation's Fusilage)
            Wing.L/R  the two wing pairs, hinged at the Manta's wing pivot (LeftWing / RightWing: throttle sweeps
                      them +-45 degrees, so the boost folds them back along the abdomen like a landing alate's)
            WingT.L/R, WingB.L/R  the four cerci nacelles (the four Thruster* parts), each a lathe along its bone
  rest      the bind IS the drawn pose: Termite.prefab's hold bones are reset to the bind in the same change (the
            Manta clone swung its wings 18 degrees forward and flipped its fins into an X, Docs/VesselModels/
            Manta.md 3.2; an axisymmetric nacelle and a vane laid back along the body want the bind)
  size      the Manta's drawn hull within the tolerance below (x +-1.98, y -0.42 .. 1.86, z -0.36 .. 0.23): the
            colliders, camera, skimmer and tail were tuned to it; the antennae and mandibles reach 0.1 further
            forward than the Manta's nose
  slots     the Manta's names in its order (0 accent = Domain, 1 BASE = Body, 2 windsheild = Window, 3 N = Engine),
            and the Manta's FIRST-USE polygon order (BASE, windsheild, accent, N): Unity orders submeshes by first
            use, and the prefab's renderer array [BlueBase, Screen, GreenAccent, Engine] is written in that order
            (domain_share.py). The domain is racing stripes (Garrett, 2026-12-02): crown, spine, costae, mandible edges
  shapes    the Manta file's names and case (Mass, charge, space, time) at the convention's 4-12 %:
            time   = speed: the wings sweep back, the nacelles and the engine draw out (Alates / Surge)
            charge = weapon: the mandibles grow and open, the head widens into a soldier's (Soldiers / Autothysis)
            Mass   = volume: the abdomen swells, physogastry (Workers / Mound)
            space  = reach: the antennae reach out and the wings spread (Sappers / Tunnel)
  takes     none (MantaAnimation puppets in code; the Manta file carries none)
"""

import math
import os
from _common import box_uv

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))

NAME = "Termite"
OUTPUT = "Assets/_Models/Vessel Models/Termite.fbx"
RIG_FROM = "Assets/_Models/Vessel Models/Manta_shapekey_rigged.fbx"   # the rig Termite.prefab binds

ARMATURE = "Armature.002"
MESH_NODE = "manta"
GEOMETRY = "Sphere.018"
SLOTS = ("accent", "BASE", "windsheild", "N")
D, H, W, J = 0, 1, 2, 3
FIRST_USE = (H, W, D, J)          # Unity's submesh order, which the prefab's renderer array is written in

# the Manta's drawn hull (Blender frame), which the colliders, jets and camera were tuned to
SIZE_REF = ((-1.976, -0.418, -0.357), (1.976, 1.857, 0.228))

HEAD_FRONT, HEAD_BACK = -0.300, -0.060
THORAX = (-0.030, 0.200)
ABDOMEN = (0.240, 1.520)
CORE_Z = 0.010
GAP = 0.024                       # the floating gap between a plate and the core (0.5 % of the 4.4 diagonal)

# (y, half-width, top, bottom) of the abdomen's core: the queen's swollen abdomen
CORE = [(0.240, 0.150, 0.095, 0.085), (0.300, 0.255, 0.160, 0.135), (0.420, 0.325, 0.205, 0.170),
        (0.700, 0.350, 0.220, 0.180), (1.000, 0.335, 0.205, 0.170), (1.250, 0.285, 0.170, 0.140),
        (1.420, 0.200, 0.120, 0.100), (1.500, 0.120, 0.075, 0.062), (1.520, 0.060, 0.040, 0.034)]
TERGITES = 7

# the wings: root leading-edge point, axis, length; the Manta's wing hinge (Wing.L head) sits at (0.998, 0.257)
WING_ROOT = (0.600, -0.010, 0.075)
WING_AXIS_DEG = 54.0              # swept back from the lateral, the Manta wing bone's own direction
WING_LEN = 2.12
WING_WIDTH = 0.355

# the nacelles (cerci): the WingT / WingB bone heads and directions, read from the rig at build time
NACELLE = [(0.000, 0.000), (0.030, 0.012), (0.058, 0.050), (0.074, 0.110), (0.078, 0.160), (0.068, 0.172),
           (0.068, 0.190), (0.080, 0.205), (0.082, 0.300), (0.090, 0.312), (0.090, 0.362), (0.078, 0.374),
           (0.076, 0.470), (0.090, 0.520), (0.094, 0.562), (0.062, 0.585), (0.000, 0.585)]
NACELLE_START = 0.045


def superellipse_pts(w, ht, hb, n=32, p_top=2.6, p_bot=2.2, start=0.0, end=2 * math.pi):
    """A closed or partial superellipse outline in (x, z), from `start` to `end` radians (0 = +x, pi/2 = top)."""
    closed = end - start >= 2 * math.pi - 1e-6
    pts = []
    for i in range(n + (0 if closed else 1)):
        t = start + (end - start) * i / n
        c, s = math.cos(t), math.sin(t)
        p = p_top if s >= 0 else p_bot
        x = w * math.copysign(abs(c) ** (2 / p), c)
        z = (ht if s >= 0 else -hb) * abs(s) ** (2 / p)
        pts.append((x, z))
    return pts


def core_at(y):
    """The core's (half-width, top, bottom) at y, interpolated (smoothstep) between the stations."""
    if y <= CORE[0][0]:
        return CORE[0][1:]
    for a, b in zip(CORE, CORE[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            t = t * t * (3 - 2 * t)
            return tuple(a[i] + (b[i] - a[i]) * t for i in (1, 2, 3))
    return CORE[-1][1:]


def band_outline(w, ht, hb, off, th, a0, a1, n=36):
    """A closed cross-section of a plate band hugging a superellipse: the outer arc out, the inner arc back."""
    outer = superellipse_pts(w + off + th, ht + off + th, hb + off + th, n=n, start=a0, end=a1)
    inner = superellipse_pts(w + off, ht + off, hb + off, n=n, start=a0, end=a1)
    return outer + list(reversed(inner))


def build(ctx):
    import bpy
    from mathutils import Vector, Matrix
    f, rig, morphs, takes = ctx.forms, ctx.rig, ctx.morphs, ctx.takes
    Station = f.Station
    parts = []
    g2b = {}

    # ------------------------------------------------------------------ THE MANTA'S RIG, as Termite.prefab binds it
    rig_from = os.path.join(REPO, RIG_FROM)
    arm, donor = rig.import_shipped_model(rig_from)
    assert arm.name == ARMATURE, arm.name
    assert donor.name == MESH_NODE, donor.name
    assert [m.name for m in donor.data.materials] == list(SLOTS), [m.name for m in donor.data.materials]
    shape_names = [k.name for k in donor.data.shape_keys.key_blocks][1:]
    baked = rig.bake_parked_pose(donor, arm, deform_mesh=True)
    donor_mw = donor.matrix_world.copy()
    donor_parent = donor.parent
    donor_data = donor.data
    bpy.data.objects.remove(donor, do_unlink=True)          # its skin and slot colours were read; the termite is new
    bpy.data.meshes.remove(donor_data)                      # free the datablock that holds the name Sphere.018
    bpy.context.view_layer.update()
    bone_names = [b.name for b in arm.data.bones]
    ctx.log("the Manta's rig: %d bones, parked pose baked on %d, shapes %s" % (len(bone_names), len(baked), shape_names))

    def head(b):
        return Vector(rig.bone_world_head(arm, b))

    def tail(b):
        bone = arm.data.bones[b]
        return arm.matrix_world @ bone.tail_local

    def new(obj, slot=H, bone="chassis"):
        f.ensure_slots(obj, SLOTS)
        if slot is not None:                  # None: the part painted itself (its stripes and glass are already on)
            f.paint(obj, slot)
        parts.append(obj)
        g2b[obj.name] = bone
        return obj

    def mirror(obj, name, bone):
        m = f.mirror_part(obj, name, axis="X")
        parts.append(m)
        g2b[m.name] = bone
        return m

    # ------------------------------------------------------------------ HEAD: the command module
    HEAD = [(HEAD_FRONT, 0.080, 0.050, 0.040), (HEAD_FRONT + 0.018, 0.150, 0.092, 0.070), (-0.240, 0.200, 0.122, 0.090),
            (-0.170, 0.225, 0.136, 0.100), (-0.105, 0.215, 0.130, 0.095), (HEAD_BACK, 0.160, 0.100, 0.075)]
    head_m = new(f.loft("head", [Station((0, y, 0.020), superellipse_pts(w, ht, hb, n=48)) for y, w, ht, hb in HEAD]))
    f.inset_faces(head_m, lambda c, n, k: abs(n.x) > 0.45 and -0.262 < c.y < -0.105 and -0.030 < c.z < 0.118, 0.010, depth=0.012, slot=W)
    f.inset_faces(head_m, lambda c, n, k: n.z > 0.55 and n.y < -0.25 and abs(c.x) < 0.110 and k == H, 0.008, depth=0.008, slot=W)
    f.inset_faces(head_m, lambda c, n, k: n.z > 0.80 and abs(c.x) < 0.035 and c.y > -0.210 and k == H, 0.004, depth=0.006, slot=D)

    # mandibles: sickle blades ahead of the head, crossing in front of the mouth
    def sickle(root, ctrl, tip, w0, n=10):
        pts_c = []
        for i in range(n + 1):
            t = i / n
            p = [(1 - t) ** 2 * root[j] + 2 * (1 - t) * t * ctrl[j] + t * t * tip[j] for j in (0, 1)]
            pts_c.append(p)
        left, right = [], []
        for i, p in enumerate(pts_c):
            a = pts_c[max(i - 1, 0)]
            b = pts_c[min(i + 1, n)]
            tx, ty = b[0] - a[0], b[1] - a[1]
            ln = math.hypot(tx, ty) or 1.0
            nx, ny = -ty / ln, tx / ln
            hw = 0.5 * w0 * (1.0 - (i / n) ** 1.6) + 0.002
            left.append((p[0] + nx * hw, p[1] + ny * hw))
            right.append((p[0] - nx * hw, p[1] - ny * hw))
        return left + list(reversed(right))[1:-1]

    mand = f.plate("mandible.L", sickle((0.095, -0.330), (0.150, -0.410), (0.030, -0.470), 0.062), 0.034, origin=(0, 0, -0.012))
    new(mand)
    f.paint(mand, D, lambda c, n, k: abs(n.z) < 0.5 and (n.x < -0.35 or n.y < -0.85) and c.y < -0.39)
    mirror(mand, "mandible.R", "chassis")

    # antennae: beaded sensor masts, each bead its own floating shell, the tip bead a running light
    def bezier(p0, p1, p2, t):
        return Vector(tuple((1 - t) ** 2 * p0[j] + 2 * (1 - t) * t * p1[j] + t * t * p2[j] for j in range(3)))
    a0, a1, a2 = (0.130, -0.235, 0.190), (0.215, -0.420, 0.300), (0.360, -0.520, 0.235)
    radii = [0.030, 0.025, 0.024, 0.023, 0.022, 0.021, 0.020, 0.019, 0.018, 0.020]
    # walk the curve placing beads with a hairline seam between them
    samples = [bezier(a0, a1, a2, i / 400) for i in range(401)]
    arc = [0.0]
    for p, q in zip(samples, samples[1:]):
        arc.append(arc[-1] + (q - p).length)
    s = 0.0
    centres = []
    for i, r in enumerate(radii):
        if i:
            s += radii[i - 1] + r + 0.007
        k = min(range(len(arc)), key=lambda j: abs(arc[j] - s))
        centres.append(samples[k])
    beads = []
    for i, (c, r) in enumerate(zip(centres, radii)):
        nxt = centres[min(i + 1, len(centres) - 1)]
        prv = centres[max(i - 1, 0)]
        d = (nxt - prv).normalized()
        b = f.sphere("antenna.%d.L" % i, r, center=(0, 0, 0), segments=10, rings=6, scale=(1.0, 1.28, 1.0))
        b.data.transform(Vector((0, 1, 0)).rotation_difference(d).to_matrix().to_4x4())
        b.data.transform(Matrix.Translation(c))
        new(b, J if i == len(radii) - 1 else H)
        beads.append(b)
    for b in beads:
        mirror(b, b.name[:-2] + ".R", "chassis")

    # ------------------------------------------------------------------ THORAX: the pronotum saddle shield
    TH = [(THORAX[0], 0.150, 0.070, 0.062), (THORAX[0] + 0.03, 0.215, 0.090, 0.075), (0.090, 0.245, 0.096, 0.080),
          (0.160, 0.230, 0.090, 0.076), (THORAX[1], 0.170, 0.070, 0.060)]
    thorax = new(f.loft("thorax", [Station((0, y, 0.005), superellipse_pts(w, ht, hb, n=48, p_top=3.2)) for y, w, ht, hb in TH]))
    f.inset_faces(thorax, lambda c, n, k: n.z > 0.80 and abs(c.x) < 0.045, 0.004, depth=0.006, slot=D)

    # legs: three pairs of short jointed landing struts
    for i, (y, dy) in enumerate(((-0.015, -0.070), (0.075, 0.000), (0.165, 0.085))):
        hip = Vector((0.290, y, -0.040))
        knee = Vector((0.400, y + dy * 0.6, 0.010))
        foot = Vector((0.470, y + dy, -0.150))
        femur = f.tube_along("leg.%d.L" % i, [hip, (hip + knee) * 0.5, knee], [0.022, 0.024, 0.019], segments=10)
        tibia = f.tube_along("shin.%d.L" % i, [knee + (foot - knee).normalized() * 0.030, (knee + foot) * 0.5, foot], [0.017, 0.016, 0.010], segments=10)
        new(femur)
        new(tibia)
        mirror(femur, "leg.%d.R" % i, "chassis")
        mirror(tibia, "shin.%d.R" % i, "chassis")

    # ------------------------------------------------------------------ ABDOMEN: core, tergites, sternites, engine
    ys = [ABDOMEN[0] + (ABDOMEN[1] - ABDOMEN[0]) * i / 26 for i in range(27)]
    core = new(f.loft("core", [Station((0, y, CORE_Z), superellipse_pts(*core_at(y), n=32)) for y in ys]))

    seg_lo, seg_hi, seam = 0.290, 1.455, 0.026
    seg_len = (seg_hi - seg_lo - seam * (TERGITES - 1)) / TERGITES
    tergites, sternites = [], []
    for i in range(TERGITES):
        y0 = seg_lo + i * (seg_len + seam)
        y1 = y0 + seg_len
        sts_t, sts_s = [], []
        for j in range(5):
            y = y0 + (y1 - y0) * j / 4
            w, ht, hb = core_at(y)
            flare = 0.006 * j / 4                         # each plate's rear lip stands proud: shingles
            sts_t.append(Station((0, y, CORE_Z), band_outline(w, ht, hb, GAP + flare, 0.024, math.radians(-24), math.radians(204), n=30)))
            sts_s.append(Station((0, y, CORE_Z), band_outline(w * 0.97, ht, hb, GAP, 0.020, math.radians(222), math.radians(318), n=16)))
        t = new(f.loft("tergite.%d" % i, sts_t, smooth=False))
        f.sharpen_by_angle(t, 40)
        ymid = 0.5 * (y0 + y1)
        f.inset_faces(t, lambda c, n, k: n.z > 0.80 and abs(c.x) < 0.050 and abs(c.y - ymid) < 0.40 * seg_len, 0.004, depth=0.006, slot=D)
        f.inset_faces(t, lambda c, n, k, ym=ymid: abs(n.x) > 0.80 and abs(c.y - ym) < 0.028 and -0.035 < c.z - CORE_Z < 0.035, 0.006, depth=0.008, slot=J)
        tergites.append(t)
        sn = new(f.loft("sternite.%d" % i, sts_s, smooth=False))
        f.sharpen_by_angle(sn, 40)
        sternites.append(sn)

    nozzle = new(f.lathe("engine", [(0.000, 0.000), (0.050, 0.000), (0.080, 0.025), (0.088, 0.070), (0.078, 0.095), (0.058, 0.100), (0.000, 0.100)],
                         segments=24, axis=(0, 1, 0), origin=(0, ABDOMEN[1] + 0.030, CORE_Z)))
    f.paint(nozzle, J, lambda c, n, k: n.y > 0.45)

    # ------------------------------------------------------------------ WINGS: two pairs of long vanes (Wing.L / Wing.R)
    def vane(name, root, axis_deg, length, width, z_tilt=0.0):
        ax = Vector((math.cos(math.radians(axis_deg)), math.sin(math.radians(axis_deg)), 0.0))
        lead = Vector((ax.y, -ax.x, 0.0))                 # perpendicular, toward the front and out
        up = Vector((0, 0, 1))
        sts = []
        N = 16
        for i in range(N + 1):
            t = i / N
            if t < 0.22:
                wf = 0.30 + 0.70 * math.sin(0.5 * math.pi * t / 0.22)
            elif t < 0.80:
                wf = 1.0
            else:
                wf = max(0.12, math.cos(0.5 * math.pi * (t - 0.80) / 0.20)) ** 0.7
            hw = 0.5 * width * wf
            th = 0.013 * (1.0 - 0.45 * t) + 0.004
            # a lens section: thicker toward the leading edge (the costa)
            prof = []
            M = 14
            for k in range(M + 1):
                u = -1.0 + 2.0 * k / M
                prof.append((hw * u, th * (0.55 + 0.45 * (u + 1) / 2) * math.sqrt(max(0.0, 1 - u * u)) + 0.0015))
            for k in range(M - 1, 0, -1):
                u = -1.0 + 2.0 * k / M
                prof.append((hw * u, -th * 0.6 * math.sqrt(max(0.0, 1 - u * u)) - 0.0015))
            c = Vector(root) + ax * (length * t) + Vector((0, 0, z_tilt * t))
            sts.append(Station(c, prof, right=lead, up=up))
        obj = f.loft(name, sts)
        f.ensure_slots(obj, SLOTS)
        f.paint(obj, H)

        def frac(c):
            d = c - Vector(root)
            return d.dot(ax) / length, d.dot(lead)
        f.inset_faces(obj, lambda c, n, k: n.z > 0.5 and 0.18 < frac(c)[0] < 0.86 and -0.30 * width < frac(c)[1] < 0.20 * width, 0.010, depth=0.004, slot=W)
        f.paint(obj, D, lambda c, n, k: k == H and frac(c)[1] > 0.5 * width * 0.70 and 0.06 < frac(c)[0] < 0.92)
        return obj

    fore = new(vane("wing.fore.L", WING_ROOT, WING_AXIS_DEG, WING_LEN, WING_WIDTH, z_tilt=0.060), None, bone="Wing.L")
    hind = new(vane("wing.hind.L", (WING_ROOT[0] - 0.035, WING_ROOT[1] + 0.090, WING_ROOT[2] - 0.042), WING_AXIS_DEG + 5.0, WING_LEN * 0.94, WING_WIDTH * 0.96, z_tilt=0.035), None, bone="Wing.L")
    mirror(fore, "wing.fore.R", "Wing.R")
    mirror(hind, "wing.hind.R", "Wing.R")

    # ------------------------------------------------------------------ NACELLES: the four cerci thrusters on the fin bones
    for b in ("WingT.L", "WingB.L", "WingT.R", "WingB.R"):
        h, tl = head(b), Vector(tail(b))
        d = (tl - h).normalized()
        nac = f.lathe("nacelle.%s" % b, [(r, z + NACELLE_START) for r, z in NACELLE], segments=24, axis=tuple(d), origin=tuple(h))
        new(nac, H, bone=b)
        f.paint(nac, J, lambda c, n, k, d=d, h=h: n.dot(d) > 0.55 and (c - h).dot(d) > NACELLE_START + 0.55)
        f.paint(nac, D, lambda c, n, k, d=d, h=h: NACELLE_START + 0.300 < (c - h).dot(d) < NACELLE_START + 0.362 and abs(n.dot(d)) < 0.6)

    # ------------------------------------------------------------------ FINISH: bevel the hard parts, join, order the slots
    for p in parts:
        if p.name.startswith(("tergite", "sternite", "mandible", "thorax", "engine", "nacelle")):
            f.bevel(p, width=0.006, segments=1, angle_deg=35)
    for p in parts:
        f.ensure_slots(p, SLOTS)
    hist = {}
    for p in parts:
        key = p.name.split(".")[0]
        h = hist.setdefault(key, [0, 0, 0, 0])
        for poly in p.data.polygons:
            h[poly.material_index] += 1
    ctx.log("faces per slot (accent, BASE, windsheild, N) by part: %s" % hist)
    mesh = f.join(parts, MESH_NODE, SLOTS)
    mesh.data.name = GEOMETRY
    me = mesh.data
    box_uv(mesh)

    # Unity orders submeshes by first polygon use: sort the faces into (BASE, windsheild, accent, N)
    order = {s: i for i, s in enumerate(FIRST_USE)}
    back = {i: s for s, i in order.items()}
    me.polygons.foreach_set("material_index", [order[p.material_index] for p in me.polygons])
    bpy.ops.object.select_all(action="DESELECT")
    mesh.select_set(True)
    bpy.context.view_layer.objects.active = mesh
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.sort_elements(type="MATERIAL", elements={"FACE"})
    bpy.ops.object.mode_set(mode="OBJECT")
    me.polygons.foreach_set("material_index", [back[p.material_index] for p in me.polygons])
    me.update()
    first = []
    for p in me.polygons:
        if p.material_index not in first:
            first.append(p.material_index)
    assert tuple(first) == FIRST_USE, first

    # ------------------------------------------------------------------ MORPHS (the Manta file's names; 4-12 % of the ~4.4 diagonal)
    # built while the mesh still sits at identity, so every pivot below is in the Blender modelling frame
    ms = morphs.MaskSet(mesh)

    def grp(*prefixes):
        names = [n for n in ms.names if n.startswith(prefixes)]
        assert names, "no part group starts with %s" % (prefixes,)
        return ms.mask(*names)
    abd = grp("core", "tergite.", "sternite.", "engine")
    headm = grp("head")
    mandm = grp("mandible.")
    antm = {1: grp(*["antenna.%d.L" % i for i in range(len(radii))]), -1: grp(*["antenna.%d.R" % i for i in range(len(radii))])}
    wing = {1: grp("wing.fore.L", "wing.hind.L"), -1: grp("wing.fore.R", "wing.hind.R")}
    nac = {b: grp("nacelle.%s" % b) for b in ("WingT.L", "WingB.L", "WingT.R", "WingB.R")}
    eng = grp("engine")
    root = Vector(WING_ROOT)
    shapes = {
        "time": [   # speed: the vanes sweep back, the nacelles and the engine draw out
            morphs.sweep((1, 0, 0), (root.x, 0, 0), (0, 0.30, 0), wing[1]),
            morphs.sweep((-1, 0, 0), (-root.x, 0, 0), (0, 0.30, 0), wing[-1]),
            morphs.stretch_along((0, 1, 0), (0, ABDOMEN[1], 0), 2.2, eng),
        ] + [morphs.stretch_along(tuple((Vector(tail(b)) - head(b)).normalized()), tuple(head(b)), 1.40, nac[b]) for b in nac],
        "charge": [  # weapon: the mandibles grow and open, the head widens into a soldier's
            morphs.scale_about(2.10, (0.0, HEAD_FRONT, -0.012), mandm),
            morphs.scale_about(1.38, (0.0, -0.18, 0.02), headm, axes=(1, 0.6, 1)),
            morphs.translate((0, -0.05, 0), headm),
        ],
        "Mass": [   # volume: physogastry, the abdomen swells
            morphs.scale_about(1.55, (0.0, 0.85, CORE_Z), abd, axes=(1, 0.06, 1)),
        ],
        "space": [  # reach: the antennae reach out and the vanes spread
            morphs.stretch_along((0.45, -0.75, 0.35), (0.13, -0.235, 0.19), 1.60, antm[1]),
            morphs.stretch_along((-0.45, -0.75, 0.35), (-0.13, -0.235, 0.19), 1.60, antm[-1]),
            morphs.sweep((0, 1, 0), (0, 0.0, 0), (0.18, 0, 0), wing[1]),
            morphs.sweep((0, 1, 0), (0, 0.0, 0), (-0.18, 0, 0), wing[-1]),
        ],
    }
    by_lower = {n.lower(): n for n in shape_names}
    for key in ("time", "charge", "Mass", "space"):
        nm = by_lower[key.lower()]
        kb, mx, frac, moved = morphs.add_shape(mesh, nm, shapes[key])
        ctx.log("shape %s: travel %.3f (%.1f%% of diag), %d verts" % (nm, mx, 100 * frac, moved))

    # ------------------------------------------------------------------ RIG: rigid by part on the Manta's bones
    rig.skin_rigid(mesh, arm, group_to_bone=g2b, default_bone="chassis", bake_park=False)
    skinned = {mesh.vertex_groups[g.group].name for v in me.vertices for g in v.groups if g.weight > 0}
    want = {"chassis", "Wing.L", "Wing.R", "WingT.L", "WingT.R", "WingB.L", "WingB.R"}
    assert want <= skinned, "bones that skin nothing: %s" % sorted(want - skinned)

    # ------------------------------------------------------------------ THE MANTA'S NODE FRAME
    # the Manta's mesh node sits under the armature with its own transform (the cm baked in on export): move the
    # geometry, shape keys included, into that frame so the world positions stay where they were modelled
    lo, hi = f.bounds(mesh)
    mesh.data.transform(donor_mw.inverted() @ mesh.matrix_world, shape_keys=True)
    mesh.parent = donor_parent
    mesh.matrix_world = donor_mw
    me.update()
    bpy.context.view_layer.update()

    # ------------------------------------------------------------------ TAKES: whatever the Manta file carries (none, measured 2026-10-18)
    acts = takes.retarget_from(arm, rig_from)
    takes.clear_pose(arm)
    take_names = [ARMATURE + "|" + a.name for a in acts.values()]
    ctx.log("takes: %d retargeted from the Manta" % len(acts))

    ctx.log("bounds (blender) %s .. %s" % (tuple(round(v, 3) for v in lo), tuple(round(v, 3) for v in hi)))
    return {
        "armature": arm, "mesh": mesh,
        "spec": {
            "preset": "yup_baked", "armature": ARMATURE, "mesh_node": MESH_NODE,
            "bones": bone_names,
            "takes": take_names,
            "pose_takes": take_names,
            "take_parity": False,    # new geometry on the Manta's bones
            "shapes": [by_lower[k] for k in ("mass", "charge", "space", "time")],
            "slots": list(SLOTS),
            "size_ref_blender": SIZE_REF, "size_tol": (0.08, 0.08, 0.25),
            "bounds_blender": (tuple(lo), tuple(hi)), "bounds_tol": 0.05,
            "min_travel": 0.035,
        },
    }
