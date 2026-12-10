#!/usr/bin/env python3
"""clip.py - the crystal capture side by side (today | with the R1 juice), rendered offline, as an MP4.

    python3 Tools/Build/look_kit/clip.py --out /tmp/crystal_capture_side_by_side.mp4

Two scenes, each played at real speed and then at quarter speed, the two panels in lockstep:

  1. A vessel's OWN elemental capture: the Manta x Charge hull fusion (the crystal's 60 faces peel, fly and mate
     onto the hull), reproduced from its shipped bake (Assets/_SO_Assets/CrystalHullFusion/Manta_Charge_*), its
     template mesh and its entry in Resources/CrystalHullFusionConfig, with the phase curves of CrystalHullFusion.cs.
     The right panel keeps that animation untouched and layers the subtle juice on it.
  2. The shared capture (a crystal with no bespoke morph: the generic snatch, suction and absorb of
     ElementalCrystalImpactor with Resources/CrystalCaptureConfig's numbers, then the husk). The right panel swaps
     the husk for the small shard burst of specs/crystal_capture.json.

NOT the game's renderer and NOT the game's code: an approximation drawn in the fleet's facing two-tone by sheet.py's
rasteriser. Faces land flat on their patch (the game bends them to the skin), the hull is drawn from its 60 fusion
patches, and the face-to-patch assignment is greedy where the game's is optimal. Judge the beat, the scale and the
motion here; judge the look in the editor.
"""
import argparse
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
import effect as E  # noqa: E402
import sheet as S  # noqa: E402

BAKE = "Assets/_SO_Assets/CrystalHullFusion/Manta_Charge_HullFusionBake.asset"
TEMPLATE = "Assets/_SO_Assets/CrystalHullFusion/Charge_FusionTemplate.asset"
FPS = 15
W, H = 560, 420

LIME_B, LIME_D = S.BRIGHT, S.DULL
JADE_B, JADE_D = np.array([0.20, 0.88, 0.62]), np.array([0.04, 0.30, 0.20])   # the pilot's domain pair (illustrative)
HULL_B, HULL_D = np.array([0.30, 0.42, 0.70]), np.array([0.05, 0.07, 0.15])   # the Blue body

# Resources/CrystalHullFusionConfig, Manta x Charge (vessel 1, element 1)
FUSION = dict(approach=0.22, peel=0.16, flight=0.42, mate=0.30, dissolve=0.30, peelDistance=0.45, flightBow=0.9,
              flightStagger=0.45, tileFill=1.15, flareGain=2.6, sinkDepth=0.12, standoff=2.5)
# Resources/CrystalCaptureConfig defaults (CrystalCaptureConfigSO.cs)
CAPTURE = dict(snatch=0.08, suction=0.26, absorb=0.10, snatchScale=1.5, recoil=0.9, accel=2.6, arc=1.6,
               endScale=0.55, spin=2.25, flare=3.0)

# THE JUICE (right panel), kept small on purpose (Garrett 2026-12-09: "a bit more juice, but i don't want to over do it")
JUICE = dict(
    mate_face_gain=1.5,      # at the mate the faces brighten 1.5x and the body darkens, in place of 2.6x on both
    mate_body_gain=0.7,
    hull_pulse=0.035,        # the hull swells 3.5 % at the mate and settles in 0.18 s (a hull's fact is its morph)
    hull_pulse_seconds=0.18,
    hull_light=0.35,         # the hull's own facets take the domain's light for the same 0.18 s (light the mass)
    spark_count=5,           # five small shards flick off the first face to touch, 0.22 s
    spark_seconds=0.22,
    spark_size=0.10,         # crystal radii
    spark_reach=0.7,
)


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def ease_in(u):
    u = min(1.0, max(0.0, u))
    return u * u


def ease_out(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) * (1 - u)


def vecs(text, name):
    i = text.index(name + ":")
    out = []
    for line in text[i + len(name) + 1:].split("\n")[1:]:
        m = re.match(r"\s*- \{x: ([^,]+), y: ([^,]+), z: ([^}]+)\}", line)
        if not m:
            break
        out.append([float(m.group(k)) for k in (1, 2, 3)])
    return np.array(out)


def scalar(text, name):
    return re.search(r"^\s+" + name + r": ([-\d.eE]+)", text, re.M).group(1)


def template_faces(path):
    t = open(os.path.join(ROOT, path)).read()
    n = int(re.search(r"m_VertexCount: (\d+)", t).group(1))
    raw = np.frombuffer(bytes.fromhex(re.search(r"_typelessdata: ([0-9a-f]+)", t).group(1)), dtype=np.uint8)
    pos = np.frombuffer(raw.reshape(n, len(raw) // n)[:, :12].tobytes(), dtype="<f4").reshape(n, 3).astype(float)
    ib = np.frombuffer(bytes.fromhex(re.search(r"m_IndexBuffer: ([0-9a-f]+)", t).group(1)), dtype="<u2")
    fb, ic = [(int(a), int(b)) for a, b in re.findall(r"firstByte: (\d+)\n\s+indexCount: (\d+)", t)][0]
    tris = pos[ib[fb // 2: fb // 2 + ic].reshape(-1, 3)]
    return tris.reshape(60, -1, 3, 3)      # 60 faces


def to_world(p):
    """Bake hull space (x span, y length, z height) -> world (x right, y up, z forward)."""
    p = np.asarray(p)
    return p[..., [0, 2, 1]] * np.array([1, 1, 1])


def rot_between(a, b):
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    v = np.cross(a, b)
    c = float(a @ b)
    if np.linalg.norm(v) < 1e-9:
        return np.eye(3) if c > 0 else -np.eye(3)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k * (1 / (1 + c))


def axis_angle(R):
    ang = math.acos(max(-1.0, min(1.0, (np.trace(R) - 1) / 2)))
    if ang < 1e-6:
        return np.array([0, 0, 1.0]), 0.0
    ax = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (2 * math.sin(ang))
    return ax, ang


def rot(ax, ang):
    ax = ax / np.linalg.norm(ax)
    x, y, z = ax
    c, s = math.cos(ang), math.sin(ang)
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s],
                     [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                     [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])


HULL_FBX = "Assets/_Models/Vessel Models/mantis_shapekey_with_animations.fbx"   # the Manta's hull (Sphere.018)


def hull_mesh(radius):
    """The Manta's hull mesh from its FBX (the bake's hullMesh), scaled so its mean radius is `radius`."""
    sys.path.insert(0, os.path.dirname(HERE))
    import fbx_binary as F
    nodes, _, _ = F.read(os.path.join(ROOT, HULL_FBX))
    objs = [n for n in nodes if n.name == "Objects"][0]
    geo = [g for g in objs.children if g.name == "Geometry" and b"Sphere.018" in g.props[1][1]][0]
    v = np.array(geo.first("Vertices").props[0][1], float).reshape(-1, 3)
    faces, cur = [], []
    for idx in geo.first("PolygonVertexIndex").props[0][1]:
        if idx < 0:
            cur.append(-idx - 1)
            faces.append(cur)
            cur = []
        else:
            cur.append(idx)
    v = v[:, [0, 2, 1]]                       # Blender Z-up -> world Y-up; the hull's length runs along Z
    v -= (v.min(axis=0) + v.max(axis=0)) / 2
    v *= radius / np.linalg.norm(v, axis=1).mean()
    tris = np.array([(v[f[0]], v[f[i]], v[f[i + 1]]) for f in faces for i in range(1, len(f) - 1)])
    return tris


def sample_patches(tris, count, seed=11):
    """`count` patches spread evenly over the hull's skin (farthest-point sampling, area-weighted candidates).
    The game solves its patches over the same skin; this layout is re-sampled offline, not read from the bake."""
    rng = np.random.default_rng(seed)
    n = E.face_normals(tris)
    area = 0.5 * np.linalg.norm(np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]), axis=1)
    pick = rng.choice(len(tris), size=3000, p=area / area.sum())
    a, b = rng.uniform(size=(2, 3000))
    flip = a + b > 1
    a[flip], b[flip] = 1 - a[flip], 1 - b[flip]
    cand = tris[pick, 0] + a[:, None] * (tris[pick, 1] - tris[pick, 0]) + b[:, None] * (tris[pick, 2] - tris[pick, 0])
    chosen = [int(np.argmax(cand[:, 1]))]
    d = np.linalg.norm(cand - cand[chosen[0]], axis=1)
    for _ in range(count - 1):
        k = int(np.argmax(d))
        chosen.append(k)
        d = np.minimum(d, np.linalg.norm(cand - cand[k], axis=1))
    radius = math.sqrt(area.sum() / count / math.pi)
    return cand[chosen], n[pick[chosen]], radius


def disc(centre, normal, radius, n=7):
    normal = normal / np.linalg.norm(normal)
    t = np.cross(normal, [0, 1, 0] if abs(normal[1]) < 0.9 else [1, 0, 0])
    t /= np.linalg.norm(t)
    b = np.cross(normal, t)
    ring = [centre + radius * (math.cos(2 * math.pi * k / n) * t + math.sin(2 * math.pi * k / n) * b) for k in range(n)]
    return np.array([(centre, ring[k], ring[(k + 1) % n]) for k in range(n)])


class Fusion:
    """The Manta x Charge fusion, set up the way CrystalHullFusion.Begin sets it up, in world units."""

    def __init__(self, hull_radius=3.2, crystal_radius=1.6):
        t = open(os.path.join(ROOT, BAKE)).read()
        lay = t[t.index("    Layout:"):]
        sol = t[t.index("  solution:"):t.index("    Layout:")]
        self.hull_tris = hull_mesh(hull_radius)
        self.hull_radius = hull_radius
        self.patch_pos, self.patch_nrm, self.patch_r = sample_patches(self.hull_tris, 60)
        cr = float(scalar(sol, "CrystalRadius"))
        self.rc = crystal_radius
        faces = template_faces(TEMPLATE) / cr * crystal_radius
        radial = vecs(sol, "FaceRadial")
        radial /= np.linalg.norm(radial, axis=1, keepdims=True)
        fn = vecs(sol, "FaceNormal")
        fn /= np.linalg.norm(fn, axis=1, keepdims=True)
        # the crystal waits at the standoff beside the hull (Carry), ahead, right and a little up
        d = np.array([0.55, 0.35, 0.75])
        self.cc = d / np.linalg.norm(d) * FUSION["standoff"] * hull_radius
        self.faces = faces + self.cc
        self.radial = radial
        self.fn = fn
        pole = self.cc / np.linalg.norm(self.cc)
        self.delay = 0.5 * (1 + radial @ (-pole))     # the face nearest the hull (radial toward it) lands first
        # greedy min-cost assignment of faces to patches by direction (the game's is optimal: AssignMinCost)
        pd = self.patch_pos / np.linalg.norm(self.patch_pos, axis=1, keepdims=True)
        cost = 1 - radial @ pd.T
        self.patch = -np.ones(60, int)
        taken = set()
        for i, k in sorted(((i, k) for i in range(60) for k in range(60)), key=lambda ik: cost[ik]):
            if self.patch[i] < 0 and k not in taken:
                self.patch[i] = k
                taken.add(k)
        self.contact = int(np.argmin(self.delay))
        self.centroid = self.faces.reshape(60, -1, 3).mean(axis=1)
        fr = np.linalg.norm(self.faces.reshape(60, -1, 3) - self.centroid[:, None], axis=2).max(axis=1)
        self.fit = self.patch_r * FUSION["tileFill"] / fr
        self.total = FUSION["approach"] + FUSION["peel"] + FUSION["flight"] + FUSION["mate"] + FUSION["dissolve"]
        self.mate_at = FUSION["approach"] + FUSION["peel"] + FUSION["flight"]

    def hull(self, pulse=0.0, light=0.0):
        return [(self.hull_tris * (1 + pulse), HULL_B + (JADE_B - HULL_B) * light,
                 HULL_D + (JADE_D - HULL_D) * light * 0.5, 1.0, True)]

    def phase(self, t):
        f = FUSION
        if t < f["approach"]:
            return "approach", t / f["approach"]
        t -= f["approach"]
        for name in ("peel", "flight", "mate", "dissolve"):
            if t < f[name]:
                return name, t / f[name]
            t -= f[name]
        return "done", 1.0

    def faces_at(self, t, juice):
        ph, u = self.phase(t)
        if ph == "done":
            return []
        conv = {"approach": 0, "peel": 0, "flight": smooth(u)}.get(ph, 1.0)
        flare = {"approach": 1.0, "peel": 1 + 0.3 * u, "flight": 1.3 + 0.3 * u,
                 "mate": FUSION["flareGain"] + (1.4 - FUSION["flareGain"]) * ease_out(u),
                 "dissolve": 1.4 - 0.4 * u}[ph]
        bright = LIME_B + (JADE_B - LIME_B) * conv
        dull = LIME_D + (JADE_D - LIME_D) * conv
        if juice and ph in ("mate", "dissolve"):
            k = 1 - ease_out(u) if ph == "mate" else 0.0
            bright = bright * (1 + (JUICE["mate_face_gain"] - 1) * k)
            dull = dull * (1 + (JUICE["mate_body_gain"] - 1) * k)
        else:
            bright, dull = bright * flare, dull * flare
        opacity = 1 - ease_in(u) if ph == "dissolve" else 1.0
        items = []
        for i in range(60):
            face = self.faces[i]
            if ph in ("approach", "peel"):
                lift = self.radial[i] * self.rc * FUSION["peelDistance"] * (ease_out(u) if ph == "peel" else 0)
                items.append((face + lift, bright, dull, opacity, True))
                continue
            k = self.patch[i]
            tgt_pos, tgt_n = self.patch_pos[k], self.patch_nrm[k]
            if ph == "flight":
                stagger = FUSION["flightStagger"]
                fp = smooth(min(1, max(0, (u - self.delay[i] * stagger) / (1 - stagger))))
            else:
                fp = 1.0
            start = self.centroid[i] + self.radial[i] * self.rc * FUSION["peelDistance"]
            ctrl = tgt_pos + tgt_n * self.hull_radius * FUSION["flightBow"]
            g = 1 - fp
            pos = g * g * start + 2 * g * fp * ctrl + fp * fp * tgt_pos
            R = rot_between(self.fn[i], tgt_n)
            ax, ang = axis_angle(R)
            Rf = rot(ax, ang * fp)
            sc = 1 + (self.fit[i] - 1) * fp
            sink = FUSION["sinkDepth"] * self.patch_r * ease_in(u) if ph == "dissolve" else 0
            local = (face - self.centroid[i]) @ Rf.T * sc
            lift = tgt_n * self.patch_r * 0.15 * fp     # surfaceLift: the face rides just above the skin
            items.append((local + pos + lift - tgt_n * sink, bright, dull, opacity, True))
        return items

    def sparks(self, t):
        dt = t - self.mate_at
        if dt < 0 or dt > JUICE["spark_seconds"]:
            return []
        u = dt / JUICE["spark_seconds"]
        k = self.patch[self.contact]
        p, n = self.patch_pos[k], self.patch_nrm[k]
        rng = np.random.default_rng(3)
        out = []
        for s in range(JUICE["spark_count"]):
            d = n + rng.normal(size=3) * 0.6
            d /= np.linalg.norm(d)
            shard = E.plate(["triangle", "pentagon"][s % 2], JUICE["spark_size"] * self.rc, 0.05 * self.rc, 0.22)
            spin = rot(rng.normal(size=3), 2 * math.pi * 0.8 * ease_out(u))
            sc = smooth(u / 0.15) * (1 - smooth((u - 0.5) / 0.5))
            pos = p + d * JUICE["spark_reach"] * self.rc * ease_out(u)
            out.append((shard @ spin.T * max(sc, 1e-3) + pos, JADE_B, JADE_D, 1 - smooth((u - 0.55) / 0.45), False))
        return out

    def frame(self, t, juice):
        pulse = light = 0.0
        if juice:
            dt = t - self.mate_at
            if 0 <= dt <= JUICE["hull_pulse_seconds"]:
                w = math.sin(math.pi * dt / JUICE["hull_pulse_seconds"])
                pulse, light = JUICE["hull_pulse"] * w, JUICE["hull_light"] * w
        items = self.hull(pulse, light) + self.faces_at(t, juice)
        if juice:
            items += self.sparks(t)
        return items


class Shared:
    """The generic capture (ElementalCrystalImpactor.RunCapture) toward a stand-in hull, then the husk."""

    def __init__(self, fusion, crystal_radius=1.6):
        import sheet
        self.hull = fusion.hull
        self.r = crystal_radius
        self.crystal = sheet.fbx_soup("Assets/_Models/MassCrystalExport1_10-16-25.fbx", crystal_radius)
        self.husk = sheet.fbx_soup("Assets/_Models/masscrystal.fbx", crystal_radius)
        self.start = fusion.cc
        self.target = np.zeros(3)
        to = self.target - self.start
        self.anchor = self.start - to / np.linalg.norm(to) * CAPTURE["recoil"] * crystal_radius
        self.arc = np.cross(to, [0, 1, 0])
        self.arc /= np.linalg.norm(self.arc)
        self.spin_axis = np.array([0.3, 0.8, 0.5]) / np.linalg.norm([0.3, 0.8, 0.5])
        c = CAPTURE
        self.burst_at = c["snatch"] + c["suction"]
        self.total = self.burst_at + c["absorb"]
        spec = E.load_spec("crystal_capture")
        self.spec = spec
        self.speed = 30.0
        self.husk_life = 3.0 / (0.07 * self.speed)

    def crystal_at(self, t):
        c = CAPTURE
        if t >= self.total:
            return []
        if t < c["snatch"]:
            u = t / c["snatch"]
            pos = self.start + (self.anchor - self.start) * smooth(u)
            sc = 1 + (c["snatchScale"] - 1) * ease_out(u)
            fl = 1 + (c["flare"] - 1) * 0.35 * ease_out(u)
            spin = c["spin"] * 0.15 * ease_out(u)
            op = 1.0
        elif t < self.burst_at:
            u = (t - c["snatch"]) / c["suction"]
            f = u ** c["accel"]
            pos = self.anchor + (self.target - self.anchor) * f + self.arc * math.sin(math.pi * u) * c["arc"] * self.r
            sc = c["snatchScale"] + (c["endScale"] - c["snatchScale"]) * smooth(u)
            fl = 1 + (c["flare"] - 1) * 0.35 + (c["flare"] - 1) * 0.65 * ease_in(u)
            spin = c["spin"] * (0.15 + 0.85 * ease_in(u))
            op = 1.0
        else:
            u = (t - self.burst_at) / c["absorb"]
            pos, sc, fl, spin, op = self.target, c["endScale"] * (1 - ease_in(u)), c["flare"], c["spin"], 1 - ease_in(u)
        return pos, sc, fl, spin, op

    def frame(self, t, juice):
        items = self.hull()
        st = self.crystal_at(t)
        if st:
            pos, sc, fl, spin, op = st
            R = rot(self.spin_axis, 2 * math.pi * spin)
            if juice:
                spec_fl = self.spec["flare"]
                k = (fl - 1) / (CAPTURE["flare"] - 1)       # the same curve, reaching the contrast gains
                b, d = LIME_B * (1 + (spec_fl["face_gain"] - 1) * k), LIME_D * (1 + (spec_fl["body_gain"] - 1) * k)
            else:
                b, d = LIME_B * fl, LIME_D * fl
            if sc > 1e-3:
                items.append(((self.crystal @ R.T) * sc + pos, b, d, op, False))
        dt = t - self.burst_at
        if dt >= 0:
            if juice:
                life = self.spec["motion"]["life_seconds"]
                if dt <= life:
                    # the burst is left in the world behind the hull: course is the hull's forward (+z)
                    for soup, o in E.pose(self.spec, "Mass", dt / life, self.r, course=(0, 0, 1)):
                        items.append((soup + self.target, LIME_B, LIME_D, o, False))
            else:
                if dt <= self.husk_life:
                    dist = 0.07 * self.speed * dt
                    travel = sum(0.07 * self.speed * k / 60.0 for k in range(int(dt * 60)))
                    op = max(0.0, 1 - dist / 3.0)
                    items.append((self.husk + self.target + np.array([0, 0, travel + dist]), LIME_B, LIME_D, op, True))
        return items


def render_panel(cam, items):
    img = np.tile(S.BG, (H, W, 1))
    zbuf = np.full((H, W), np.inf)
    bayer = np.tile(S.BAYER, (H // 4 + 1, W // 4 + 1))[:H, :W]
    for soup, bright, dull, opacity, double in items:
        if opacity <= 0 or len(soup) == 0:
            continue
        n = E.face_normals(soup)
        view = cam.eye - soup.mean(axis=1)
        view /= np.linalg.norm(view, axis=1, keepdims=True)
        facing = np.einsum("ij,ij->i", n, view)
        scr = cam.project(soup.reshape(-1, 3)).reshape(-1, 3, 3)
        for t in range(len(soup)):
            fa = facing[t]
            if fa <= 0 and not double:
                continue
            col = np.clip(dull + (bright - dull) * min(1.0, abs(fa)), 0, 1)
            p = scr[t]
            if (p[:, 2] <= 0.1).any():
                continue
            x0, x1 = int(max(0, math.floor(p[:, 0].min()))), int(min(W - 1, math.ceil(p[:, 0].max())))
            y0, y1 = int(max(0, math.floor(p[:, 1].min()))), int(min(H - 1, math.ceil(p[:, 1].max())))
            if x1 < x0 or y1 < y0:
                continue
            xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = p
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-9:
                continue
            w0 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / den
            w1 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / den
            w2 = 1 - w0 - w1
            inside = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
            z = w0 * az + w1 * bz + w2 * cz
            sub = zbuf[y0:y1 + 1, x0:x1 + 1]
            keep = inside & (z < sub) & (bayer[y0:y1 + 1, x0:x1 + 1] < opacity)
            sub[keep] = z[keep]
            img[y0:y1 + 1, x0:x1 + 1][keep] = col
    return img


class WideCamera(S.Camera):
    def project(self, p):
        d = p - self.eye
        z = d @ self.f
        return np.stack([W / 2 + self.focal * (d @ self.r) / z, H / 2 - self.focal * (d @ self.u) / z, z], axis=-1)


def compose(left, right, title, sub, t, speed):
    pad, top = 10, 54
    im = Image.new("RGB", (W * 2 + pad * 3, H + top + 26), (14, 16, 24))
    im.paste(S.to_image(left), (pad, top))
    im.paste(S.to_image(right), (W + 2 * pad, top))
    d = ImageDraw.Draw(im)
    d.text((pad, 8), title, fill=(235, 235, 235))
    d.text((pad, 26), sub, fill=(170, 170, 170))
    d.text((pad, top + H + 6), "TODAY", fill=(225, 200, 200))
    d.text((W + 2 * pad, top + H + 6), "WITH THE R1 JUICE", fill=(200, 225, 160))
    d.text((W * 2 + pad * 3 - 210, top + H + 6), f"t = {t:4.2f} s   {speed}", fill=(170, 170, 170))
    return im


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--frames-dir")
    a = ap.parse_args(argv)
    fusion = Fusion()
    shared = Shared(fusion)
    eye = np.array([0.0, 6.5, -16.0])          # the chase camera: 17 u behind and above the hull
    cam = WideCamera(eye, (2.0, 1.0, 4.0), frame_h=1080)
    cam.focal = (1080 / 2) / math.tan(math.radians(60) / 2) * (H / 1080) * 1.6   # a 1080p frame's crop, 1.6x
    tmp = a.frames_dir or tempfile.mkdtemp(prefix="ccclip_")
    os.makedirs(tmp, exist_ok=True)
    n = 0
    scenes = [
        (fusion, "1. A vessel's own elemental capture: Manta takes a Charge crystal (its hull fusion, kept as is)",
         "right: the same fusion + a contrast flare at the mate, a 3.5 % hull swell lit in the domain colour, 5 small "
         "shards off the first face", fusion.total + 0.25),
        (shared, "2. The shared capture (a crystal with no bespoke morph): snatch, suction, absorb, then the husk",
         f"left: flare x3 then the flat husk ({shared.husk_life:.1f} s at speed 30)   right: contrast flare, "
         f"then {shared.spec['shards']['count']} small prism shards gone in {shared.spec['motion']['life_seconds']} s", 0.44 + 1.2),
    ]
    for scene, title, sub, length in scenes:
        for speed, label in ((1.0, "real speed"), (0.25, "1/4 speed")):
            for _ in range(4):          # a short hold so each pass starts clean
                left = render_panel(cam, scene.frame(0.0, False))
                compose(left, left, title, sub, 0.0, label).save(os.path.join(tmp, f"f{n:05d}.png"))
                n += 1
            steps = int(length / speed * FPS)
            for k in range(steps):
                t = k * speed / FPS
                l = render_panel(cam, scene.frame(t, False))
                r = render_panel(cam, scene.frame(t, True))
                compose(l, r, title, sub, t, label).save(os.path.join(tmp, f"f{n:05d}.png"))
                n += 1
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "f%05d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", a.out], check=True)
    if not a.frames_dir:
        shutil.rmtree(tmp)
    print(f"wrote {a.out}: {n} frames, {n / FPS:.1f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
