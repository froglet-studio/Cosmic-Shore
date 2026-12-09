#!/usr/bin/env python3
"""effect.py - a world effect as a SPEC, and the builders that turn one into geometry the game draws
(Docs/Shaders/WORLD_LOOK_SKILL_PLAN.md section 7; the 3D twin of Tools/Build/icon_kit/author.py).

A spec (Tools/Build/look_kit/specs/<effect>.json) says what the effect is in the look language's terms
(.claude/skills/world-look/references/LOOK_LANGUAGE.md): the fact it shows, the owner it belongs to and the owner's
size every number is a share of (rule 3), the primitive it is made of, its motion on the clock (rules 6 and 13), its
payoff, its colour source (rule 7), its budget (rule 10) and its distances (rule 9). This module reads a spec, builds
the geometry for its primitive, poses it at any moment of its life (what the sheet and verify.py look at), and writes
the meshes as native Unity Mesh assets with stable guids (the /asset-surgery way: no editor, deterministic text).

    python3 Tools/Build/look_kit/effect.py crystal_capture             # describe the spec and what it builds
    python3 Tools/Build/look_kit/effect.py crystal_capture --write     # write the meshes (Assets/_Models/LookKit/)
    python3 Tools/Build/look_kit/effect.py crystal_capture --check     # exit 1 if a written mesh drifted from the spec
    python3 Tools/Build/look_kit/effect.py crystal_capture --layout    # the per-shard table as JSON (for the config writer)

Primitives built so far: shard_burst (a burst of prism-cut plates, each a chamfered n-gon with flat facets; R1, and the
Orca missile's burst in R3), swept_volume (a trail drawn as a volume: a prism-cut lozenge swept along the emitter's
path, tapering to a point; R2, the line-for-line mirror of Assets/_Scripts/Controller/FX/VolumeTrailGeometry.cs) and
shard_shell (prism-cut plates on the icosahedron's twenty face axes, beating in and out together: the Grizzly bomb's
casing ping, R3). The plan's others (a ring as a volume, a lance, a veil) get a builder when their round comes. A
swept_volume is built at runtime, so it writes no mesh: its --check reads the prefab instead (every VolumeTrail the spec
names carries the spec's numbers). The Grizzly bomb's braided comet and the Orca missile's plume are FacetedWake.cs (R3),
a C# wake with no spec yet.
numpy only.
"""
import argparse
import hashlib
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SPECS = os.path.join(HERE, "specs")
MESH_DIR_REL = os.path.join("Assets", "_Models", "LookKit")

sys.path.insert(0, os.path.dirname(HERE))
import author_primitive_meshes as PM  # noqa: E402  (the Unity Mesh .asset writer: Builder, emit, fmt)

PRIMITIVES = ("shard_burst", "swept_volume", "shard_shell")
SHAPES = ("triangle", "square", "rhombus", "pentagon", "kite")
MIXED_ORDER = ("triangle", "pentagon", "rhombus", "kite")   # Omni: the four element plates in turn (Space is the dart)
EASES_IN = ("eased", "born_inside_owner")   # born inside its owner's volume: nothing to pop in
EASES_OUT = ("dither", "eased", "taper")
RING_PRIMITIVES = ("ring", "arc", "bar")
REQUIRED = ("name", "fact", "owner", "primitive", "rules", "motion", "payoff_seconds", "colour", "budget", "distances")


# --------------------------------------------------------------------------------------------------------------------
# The spec
# --------------------------------------------------------------------------------------------------------------------

def spec_path(name_or_path: str) -> str:
    if os.path.isfile(name_or_path):
        return name_or_path
    return os.path.join(SPECS, f"{name_or_path}.json")


def load_spec(name_or_path: str) -> dict:
    with open(spec_path(name_or_path), encoding="utf-8") as f:
        spec = json.load(f)
    spec["_file"] = os.path.splitext(os.path.basename(spec_path(name_or_path)))[0]
    problems = validate(spec)
    if problems:
        raise ValueError("spec %s: %s" % (name_or_path, "; ".join(problems)))
    return spec


def validate(spec: dict) -> list:
    """The spec's SHAPE (verify.py judges its values against the language)."""
    out = [f"missing '{k}'" for k in REQUIRED if k not in spec]
    if out:
        return out
    if spec["primitive"] not in PRIMITIVES + RING_PRIMITIVES:
        out.append(f"unknown primitive '{spec['primitive']}' (built: {', '.join(PRIMITIVES)})")
    if spec["primitive"] in ("shard_burst", "shard_shell"):
        sh = spec.get("shards") or {}
        for k in ("shape_by_element", "count", "plate_radius", "thickness", "bevel", "seed"):
            if k not in sh:
                out.append(f"shards.{k} missing")
        for el, shape in (sh.get("shape_by_element") or {}).items():
            if shape not in SHAPES + ("mixed",):
                out.append(f"shards.shape_by_element.{el}: unknown shape '{shape}'")
    if spec["primitive"] == "shard_shell":
        beats = (spec.get("shell") or {}).get("beats") or {}
        for beat, keys in SHELL_BEAT_KEYS.items():
            for k in keys:
                if k not in (beats.get(beat) or {}):
                    out.append(f"shell.beats.{beat}.{k} missing")
    if spec["primitive"] == "swept_volume":
        sec = spec.get("section") or {}
        for k in ("head_width_units", "depth_ratio", "width_curve_end", "max_samples", "min_vertex_distance"):
            if k not in sec:
                out.append(f"section.{k} missing")
        if "swing" not in spec:
            out.append("swing missing (the sample path the gate and the sheet sweep)")
    m = spec["motion"]
    for k in ("life_seconds", "in", "out"):
        if k not in m:
            out.append(f"motion.{k} missing")
    return out


SHELL_BEAT_KEYS = {"flight": ("hz", "born_radius", "ping_radius", "in_share"),
                   "armed": ("hz", "from_radius", "to_radius", "in_share", "out_from")}


# --------------------------------------------------------------------------------------------------------------------
# Geometry: the prism-cut plate
# --------------------------------------------------------------------------------------------------------------------

def polygon(shape: str) -> np.ndarray:
    """The plate's outline in its own plane (XY), unit circumradius, centred."""
    if shape == "triangle":
        a = np.radians([90, 210, 330])
    elif shape == "square":
        a = np.radians([45, 135, 225, 315])
    elif shape == "pentagon":
        a = np.radians([90 + 72 * i for i in range(5)])
    elif shape == "rhombus":
        # a 60 degree rhombus (the Time crystal's rhombi): long diagonal on X
        return np.array([[1.0, 0.0], [0.0, 0.577], [-1.0, 0.0], [0.0, -0.577]])
    elif shape == "kite":
        # the Space dart: Resources/ElementPetals/space_petal.png traced (tip, wings, tail at 127,117 / 82,53 /
        # 173,53 / 127,20 px), long tip on +Y; counter-clockwise like the others
        return np.array([[0.0, 1.0], [-0.938, -0.320], [0.0, -1.0], [0.938, -0.320]])
    else:
        raise ValueError(shape)
    return np.stack([np.cos(a), np.sin(a)], axis=1)


def plate(shape: str, radius: float, thickness: float, bevel: float) -> np.ndarray:
    """A chamfered plate as a triangle soup (T, 3, 3), counter-clockwise seen from outside, flat facets.

    Top face (inset by `bevel`), a bevel ring down to the full outline, the sides, the bottom bevel ring, the bottom:
    8n - 4 triangles. The bevel is what makes a plate prism-cut rather than a slab: an edge-on facet between every pair
    of broad faces, so the facing two-tone puts a dark seam round a bright face."""
    p = polygon(shape) * radius
    n = len(p)
    h = thickness / 2.0
    bh = min(h * 0.5, bevel * radius * 0.6)
    inner = p * (1.0 - bevel)

    def ring(xy, z):
        return np.column_stack([xy, np.full(n, z)])

    top_in, top_out = ring(inner, h), ring(p, h - bh)
    bot_out, bot_in = ring(p, -h + bh), ring(inner, -h)
    tris = []
    for i in range(1, n - 1):                                  # top fan (faces +Z)
        tris.append((top_in[0], top_in[i], top_in[i + 1]))
    for i in range(n):
        j = (i + 1) % n
        tris += [(top_in[i], top_out[i], top_out[j]), (top_in[i], top_out[j], top_in[j])]     # top bevel
        tris += [(top_out[i], bot_out[i], bot_out[j]), (top_out[i], bot_out[j], top_out[j])]  # side
        tris += [(bot_out[i], bot_in[i], bot_in[j]), (bot_out[i], bot_in[j], bot_out[j])]     # bottom bevel
    for i in range(1, n - 1):                                  # bottom fan (faces -Z)
        tris.append((bot_in[0], bot_in[i + 1], bot_in[i]))
    soup = np.array(tris, dtype=np.float64)
    return _outward(soup)


def _outward(soup: np.ndarray) -> np.ndarray:
    """Flip any triangle whose normal points at the centroid (the plate is convex, so outward is unambiguous)."""
    c = soup.reshape(-1, 3).mean(axis=0)
    n = np.cross(soup[:, 1] - soup[:, 0], soup[:, 2] - soup[:, 0])
    inward = np.einsum("ij,ij->i", n, soup.mean(axis=1) - c) < 0
    soup[inward] = soup[inward][:, ::-1]
    return soup


def face_normals(soup: np.ndarray) -> np.ndarray:
    n = np.cross(soup[:, 1] - soup[:, 0], soup[:, 2] - soup[:, 0])
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def shard_shapes(spec: dict, element: str) -> list:
    sh = spec["shards"]
    shape = sh["shape_by_element"][element]
    if shape == "mixed":
        return [MIXED_ORDER[i % len(MIXED_ORDER)] for i in range(sh["count"])]
    return [shape] * sh["count"]


def shard_mesh(spec: dict, shape: str) -> np.ndarray:
    """One shard in OWNER units (radius 1 = one crystal radius): the game scales it by the crystal it came from."""
    sh = spec["shards"]
    return plate(shape, sh["plate_radius"], sh["thickness"], sh["bevel"])


# --------------------------------------------------------------------------------------------------------------------
# The burst: the per-shard table and a pose at any moment
# --------------------------------------------------------------------------------------------------------------------

def _rot(axis: np.ndarray, angle: float) -> np.ndarray:
    a = axis / np.linalg.norm(axis)
    c, s = math.cos(angle), math.sin(angle)
    x, y, z = a
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s],
                     [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                     [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])


def layout(spec: dict) -> list:
    """The per-shard table, deterministic from the spec's seed. Directions are in the burst's frame, where -Z is the
    wake (the way the vessel came from) and +Z the way it flies: a C# reader turns them by the vessel's heading.

    Each row: dir (unit), reach (owner radii), delay (share of life: the shards leave as a STRING, rule 6), spin axis
    (unit), revolutions, start orientation (axis, angle) so the shards do not all lie in one plane (rule 1)."""
    sh, m = spec["shards"], spec["motion"]
    rng = np.random.default_rng(sh["seed"])
    n = sh["count"]
    cone = m.get("wake_cone_degrees", [0, 70])
    lo, hi = (math.radians(c) for c in (cone if isinstance(cone, list) else [0, cone]))
    rows = []
    for i in range(n):
        # stratified azimuth so the burst is round, polar angle inside the wake cone
        az = 2 * math.pi * (i + rng.uniform(0.15, 0.85)) / n
        cos_t = rng.uniform(math.cos(hi), math.cos(lo))   # polar angle from the wake axis, inside [lo, hi]
        sin_t = math.sqrt(max(0.0, 1 - cos_t * cos_t))
        d = np.array([sin_t * math.cos(az), sin_t * math.sin(az), -cos_t])
        reach = rng.uniform(*m["reach"])
        delay = m.get("stagger", 0.0) * i / max(1, n - 1)
        spin = rng.normal(size=3)
        revs = rng.uniform(*m.get("tumble_revolutions", [0.5, 1.0])) * (1 if rng.uniform() < 0.5 else -1)
        o_axis = rng.normal(size=3)
        o_angle = rng.uniform(0, 2 * math.pi)
        rows.append({
            "dir": [round(float(x), 5) for x in d],
            "reach": round(float(reach), 4),
            "delay": round(float(delay), 4),
            "spin_axis": [round(float(x), 5) for x in spin / np.linalg.norm(spin)],
            "revolutions": round(float(revs), 4),
            "start_axis": [round(float(x), 5) for x in o_axis / np.linalg.norm(o_axis)],
            "start_angle": round(float(o_angle), 5),
        })
    return rows


def ease_out_cubic(u):
    return 1 - (1 - u) ** 3


def smoothstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a))) if b != a else float(x >= b)
    return t * t * (3 - 2 * t)


def shard_state(spec: dict, row: dict, u: float) -> tuple:
    """(offset in owner radii, rotation matrix, scale 0..1, opacity 0..1) of one shard at life share u in [0, 1].

    This is the motion the C# runtime must reproduce line for line (CrystalShardBurst): kept here once so the sheet,
    the gates and the game read one curve."""
    m = spec["motion"]
    span = max(1e-6, 1.0 - row["delay"])
    ul = min(1.0, max(0.0, (u - row["delay"]) / span))
    travel = ease_out_cubic(ul)
    offset = np.array(row["dir"]) * row["reach"] * travel
    rot = _rot(np.array(row["spin_axis"]), 2 * math.pi * row["revolutions"] * travel) @ \
        _rot(np.array(row["start_axis"]), row["start_angle"])
    scale = smoothstep(0.0, m.get("in_share", 0.15), u)
    opacity = 1.0 - smoothstep(m.get("out_from", 0.55), 1.0, u) if m["out"] in ("dither", "eased") else 1.0
    return offset, rot, scale, opacity


def pose(spec: dict, element: str, u: float, owner_radius: float = 1.0, course=(0.0, 0.0, 1.0)) -> list:
    """The burst at life share u: a list of (triangle soup in world units, opacity), one per visible shard.
    `course` is the vessel's heading; the burst's -Z (the wake) is turned to point against it."""
    fwd = np.asarray(course, dtype=np.float64)
    fwd = fwd / np.linalg.norm(fwd)
    up = np.array([0.0, 1.0, 0.0]) if abs(fwd[1]) < 0.95 else np.array([1.0, 0.0, 0.0])
    right = np.cross(up, fwd)
    right /= np.linalg.norm(right)
    up = np.cross(fwd, right)
    frame = np.column_stack([right, up, fwd])
    out = []
    for row, shape in zip(layout(spec), shard_shapes(spec, element)):
        offset, rot, scale, opacity = shard_state(spec, row, u)
        if scale <= 0 or opacity <= 0:
            continue
        mesh = shard_mesh(spec, shape) * scale
        soup = (mesh @ rot.T + offset) @ frame.T * owner_radius
        out.append((soup, opacity))
    return out


# --------------------------------------------------------------------------------------------------------------------
# The shell: plates on the icosahedron's twenty face axes, one beat for all (GrizzlyBombVisual mirrors this)
# --------------------------------------------------------------------------------------------------------------------

def shell_axes() -> np.ndarray:
    """The twenty face directions of the icosahedron (the dodecahedron's vertices), in GrizzlyBombVisual.ShellAxes'
    order: the eight cube corners, then the twelve (0, +-1/phi, +-phi) rotations."""
    phi = (1 + 5 ** 0.5) / 2
    axes = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    for a in (-1 / phi, 1 / phi):
        for b in (-phi, phi):
            axes += [(0, a, b), (a, b, 0), (b, 0, a)]
    v = np.array(axes, dtype=np.float64)
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def shell_state(spec: dict, u: float, collapsing: bool) -> tuple:
    """(radius, plate size), both in owner radii, at beat share u in [0, 1]. GrizzlyBombVisual.ShellState, line for line.
    Flying: a ping born just outside the spikes races out (ease-out) and its plates shrink away. Armed: a collapse from
    wide onto the bomb (ease-in), the plates growing as they close and shrinking away just before it does."""
    u = min(1.0, max(0.0, u))
    b = spec["shell"]["beats"]
    if collapsing:
        a = b["armed"]
        radius = a["from_radius"] + (a["to_radius"] - a["from_radius"]) * u * u
        size = smoothstep(0.0, a["in_share"], u) * (1 - smoothstep(a["out_from"], 1.0, u)) * (0.5 + 0.5 * u)
    else:
        f = b["flight"]
        radius = f["born_radius"] + (f["ping_radius"] - f["born_radius"]) * (1 - (1 - u) ** 2)
        size = smoothstep(0.0, f["in_share"], u) * (1 - u) ** 2
    return radius, size


def _look_rotation(fwd: np.ndarray) -> np.ndarray:
    up = np.array([0.0, 1.0, 0.0]) if abs(fwd[1]) < 0.95 else np.array([1.0, 0.0, 0.0])
    right = np.cross(up, fwd)
    right /= np.linalg.norm(right)
    return np.column_stack([right, np.cross(fwd, right), fwd])


def pose_shell(spec: dict, u: float, collapsing: bool = False, owner_radius: float = 1.0, centre=(0.0, 0.0, 0.0)) -> list:
    """The shell at beat share u: a list of (triangle soup in world units, 1.0), one per plate (none when the plates
    have shrunk to nothing)."""
    radius, size = shell_state(spec, u, collapsing)
    if size <= 0:
        return []
    shape = shard_shapes(spec, next(iter(spec["shards"]["shape_by_element"])))[0]
    mesh = shard_mesh(spec, shape)
    out = []
    for axis in shell_axes():
        soup = (mesh * size) @ _look_rotation(axis).T + axis * radius
        out.append((soup * owner_radius + np.asarray(centre), 1.0))
    return out


# Geometry: the swept volume (a trail drawn as a volume; VolumeTrailGeometry.cs line for line)
# --------------------------------------------------------------------------------------------------------------------

def _tangent(points: np.ndarray, i: int) -> np.ndarray:
    n = len(points)
    for k in range(1, n):
        d = points[min(i + k, n - 1)] - points[max(i - k, 0)]
        if d @ d > 1e-10:
            return d / np.linalg.norm(d)
    return np.array([0.0, 0.0, 1.0])


def lozenge(points: np.ndarray, axes: np.ndarray, widths: np.ndarray, i: int, depth_ratio: float) -> np.ndarray:
    """The section at point i: corners 0 and 2 on the width axis (kept square to the path), 1 and 3 across both."""
    t = _tangent(points, i)
    w = axes[i] - (axes[i] @ t) * t
    if w @ w < 1e-8:
        w = np.cross(t, [0.0, 1.0, 0.0] if abs(t[1]) < 0.9 else [1.0, 0.0, 0.0])
    w = w / np.linalg.norm(w)
    n = np.cross(t, w)
    hw = 0.5 * max(0.0, float(widths[i]))
    hd = hw * depth_ratio
    p = points[i]
    return np.array([p + w * hw, p + n * hd, p - w * hw, p - n * hd])


def swept_mesh(points, axes, widths, depth_ratio: float) -> np.ndarray:
    """The volume as a triangle soup (flat facets, wound outward); empty when the path has no length."""
    points, axes, widths = (np.asarray(x, dtype=float) for x in (points, axes, widths))
    if len(points) < 2 or np.sum(np.linalg.norm(np.diff(points, axis=0), axis=1)) < 1e-4:
        return np.zeros((0, 3, 3))
    tris = []

    def facet(a, b, c, d, inside):
        n = np.cross(b - a, c - a) + np.cross(c - a, d - a)
        if n @ n < 1e-12:
            return
        flip = n @ ((a + b + c + d) / 4 - inside) < 0
        for tri in ((a, b, c), (a, c, d)):
            tri = tri[::-1] if flip else tri
            if np.linalg.norm(np.cross(tri[1] - tri[0], tri[2] - tri[0])) > 1e-9:
                tris.append(tri)

    for i in range(len(points) - 1):
        a, b = lozenge(points, axes, widths, i, depth_ratio), lozenge(points, axes, widths, i + 1, depth_ratio)
        mid = 0.5 * (points[i] + points[i + 1])
        for k in range(4):
            facet(a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k], mid)
    h = len(points) - 1
    c = lozenge(points, axes, widths, h, depth_ratio)
    facet(c[0], c[1], c[2], c[3], points[h] - _tangent(points, h))
    return np.array(tris) if tris else np.zeros((0, 3, 3))


def max_triangles(spec: dict) -> int:
    """At most (max_samples + 1) segments of 4 facets (8 triangles), plus the head cap (2)."""
    return (spec["section"]["max_samples"] + 1) * 8 + 2


def width_at(spec: dict, age: float) -> float:
    """The authored taper: linear from the head width to section.width_curve_end over the life."""
    sec, life = spec["section"], spec["motion"]["life_seconds"]
    u = min(1.0, max(0.0, age / life))
    return sec["head_width_units"] * ((1 - u) + u * sec["width_curve_end"])


def swing_state(spec: dict, t: float, emitter: float) -> tuple:
    """Where an emitter `emitter` (0 hilt .. 1 tip) of the sample swing is at time t: (point, width axis).
    The swing is spec['swing']: a blade of length L yawing through `degrees` in `seconds`, eased, about the hull."""
    sw = spec["swing"]
    L, hilt = sw["blade_length_units"], sw["hilt_offset_units"]
    u = min(1.0, max(0.0, t / sw["seconds"]))
    eased = u * u * (3 - 2 * u)
    a = math.radians(sw["start_degrees"] + sw["degrees"] * eased)
    axis = np.array([math.sin(a), 0.0, math.cos(a)])
    return axis * (hilt + emitter * L), axis


def swept_pose(spec: dict, t: float, emitter: float, fps: float = 60.0) -> np.ndarray:
    """The streak behind one emitter of the spec's sample swing at time t."""
    return sample_trail(spec, lambda ft: swing_state(spec, ft, emitter), t, fps)


def sample_trail(spec: dict, path, t: float, fps: float = 60.0, built: bool = True):
    """The streak behind an emitter whose path(time) -> (point, width axis), sampled as VolumeTrail.cs does (a
    point per frame past min_vertex_distance, kept for the life, a zero-width point where the oldest ages out, the
    head). built=False returns the (points, axes, widths) instead of the mesh."""
    sec, life = spec["section"], spec["motion"]["life_seconds"]
    frames = [k / fps for k in range(int(t * fps) + 1)]
    kept, dropped = [], None
    for ft in frames:
        p, ax = path(ft)
        if not kept or np.linalg.norm(p - kept[-1][0]) >= sec["min_vertex_distance"]:
            kept.append((p, ax, ft))
        if len(kept) > sec["max_samples"]:
            dropped = kept.pop(0)
    while kept and t - kept[0][2] >= life:
        dropped = kept.pop(0)
    pts, axes, widths = [], [], []
    if dropped is not None and kept:
        span = kept[0][2] - dropped[2]
        u = min(1.0, max(0.0, (t - life - dropped[2]) / span)) if span > 1e-6 else 1.0
        pts.append(dropped[0] + (kept[0][0] - dropped[0]) * u)
        axes.append(dropped[1] + (kept[0][1] - dropped[1]) * u)
        widths.append(0.0)
    for p, ax, ft in kept:
        pts.append(p); axes.append(ax); widths.append(width_at(spec, t - ft))
    head, hax = path(t)
    if not kept or np.linalg.norm(head - kept[-1][0]) > 1e-4:
        pts.append(head); axes.append(hax); widths.append(width_at(spec, 0.0))
    if not built:
        return np.array(pts), np.array(axes), np.array(widths)
    return swept_mesh(pts, axes, widths, sec["depth_ratio"])


def prefab_check(spec: dict, root: str = ROOT) -> list:
    """Every VolumeTrail the spec names in its prefab carries the spec's numbers (a swept volume writes no mesh)."""
    pf = spec.get("prefab")
    if not pf:
        return ["prefab missing: a swept volume names the prefab and the VolumeTrail script it is drawn by"]
    path = os.path.join(root, pf["path"])
    if not os.path.exists(path):
        return [f"{pf['path']}: missing"]
    text = open(path, encoding="utf-8").read()
    with open(os.path.join(root, pf["script"] + ".meta"), encoding="utf-8") as f:
        guid = [ln.split()[1] for ln in f if ln.startswith("guid:")][0]
    blocks = [b for b in text.split("--- !u!") if f"guid: {guid}," in b]
    drift = []
    if len(blocks) != pf["count"]:
        drift.append(f"{pf['path']}: {len(blocks)} VolumeTrail(s), the spec names {pf['count']}")
    sec = spec["section"]
    want = {"time": spec["motion"]["life_seconds"], "headWidth": sec["head_width_units"],
            "depthRatio": sec["depth_ratio"], "maxSamples": sec["max_samples"],
            "minVertexDistance": sec["min_vertex_distance"]}
    for b in blocks:
        for k, v in want.items():
            line = [ln for ln in b.splitlines() if ln.startswith(f"  {k}: ")]
            if not line or abs(float(line[0].split(": ")[1]) - float(v)) > 1e-6:
                drift.append(f"{pf['path']}: a VolumeTrail's {k} is {line[0].split(': ')[1] if line else 'absent'}, "
                             f"the spec says {v}")
    return drift


# --------------------------------------------------------------------------------------------------------------------
# Writing the meshes (native Unity Mesh assets, stable guids)
# --------------------------------------------------------------------------------------------------------------------

def mesh_name(spec: dict, shape: str) -> str:
    base = "".join(w.capitalize() for w in spec["name"].split("_"))
    return f"{base}{shape.capitalize()}"


def mesh_guid(name: str) -> str:
    return hashlib.md5(f"CosmicShore/LookKit/{name}".encode()).hexdigest()


def builder_for(soup: np.ndarray) -> "PM.Builder":
    """Flat facets: every triangle gets its own face normal, so welding only joins coplanar corners of one facet."""
    b = PM.Builder()
    for tri, n in zip(soup, face_normals(soup)):
        # a planar UV from the facet's own frame; the crystal shaders shade by facing, not by texture
        idx = [b.v(tuple(float(c) for c in p), tuple(float(c) for c in n),
                   (float(p[0]) * 0.5 + 0.5, float(p[1]) * 0.5 + 0.5)) for p in tri]
        b.tri(*idx)
    return b


def mesh_texts(spec: dict) -> dict:
    """{relative path: text} for every shard mesh the spec's elements need."""
    out = {}
    shapes = sorted({s for el in spec["shards"]["shape_by_element"] for s in shard_shapes(spec, el)})
    for shape in shapes:
        name = mesh_name(spec, shape)
        body, _ = PM.emit(name, builder_for(shard_mesh(spec, shape)))
        meta = PM.META.format(guid=mesh_guid(name))
        rel = os.path.join(MESH_DIR_REL, f"{name}.asset")
        out[rel] = body
        out[rel + ".meta"] = meta
    return out


FOLDER_GUID = hashlib.md5(b"CosmicShore/LookKit/folder").hexdigest()


def write(spec: dict, root: str = ROOT) -> list:
    if spec["primitive"] == "swept_volume":
        return []   # built at runtime by VolumeTrail; nothing to write
    texts = mesh_texts(spec)
    folder = os.path.join(root, MESH_DIR_REL)
    os.makedirs(folder, exist_ok=True)
    if not os.path.exists(folder + ".meta"):
        with open(folder + ".meta", "w", encoding="utf-8", newline="\n") as f:
            f.write(PM.FOLDER_META.format(guid=FOLDER_GUID))
    for rel, text in texts.items():
        with open(os.path.join(root, rel), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    return sorted(texts)


def check(spec: dict, root: str = ROOT) -> list:
    if spec["primitive"] == "swept_volume":
        return prefab_check(spec, root)
    drift = []
    for rel, text in mesh_texts(spec).items():
        p = os.path.join(root, rel)
        if not os.path.exists(p):
            drift.append(f"{rel}: missing (run effect.py {spec.get('_file', spec['name'])} --write)")
            continue
        with open(p, encoding="utf-8") as f:
            if f.read() != text:
                drift.append(f"{rel}: differs from the spec")
    return drift


def describe(spec: dict) -> str:
    lines = [f"{spec['name']}: {spec['fact']}",
             f"  owner: {spec['owner']['what']} (every size a share of the {spec['owner']['size']})",
             f"  primitive: {spec['primitive']}, rules {', '.join(str(r) for r in spec['rules'])}",
             f"  life {spec['motion']['life_seconds']} s against a payoff of {spec['payoff_seconds']} s"]
    if spec["primitive"] in ("shard_burst", "shard_shell"):
        for el in spec["shards"]["shape_by_element"]:
            shapes = shard_shapes(spec, el)
            tris = sum(len(shard_mesh(spec, s)) for s in shapes)
            lines.append(f"  {el:7s} {len(shapes)} shards ({', '.join(sorted(set(shapes)))}), {tris} triangles")
    if spec["primitive"] == "swept_volume":
        sec = spec["section"]
        lines.append(f"  a lozenge {sec['head_width_units']} u across, {sec['depth_ratio']} deep, tapering to "
                     f"{sec['width_curve_end']} over {spec['motion']['life_seconds']} s; at most "
                     f"{max_triangles(spec)} triangles each, {spec['prefab']['count']} streaks")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("spec")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--layout", action="store_true")
    a = ap.parse_args(argv)
    spec = load_spec(a.spec)
    if a.layout:
        print(json.dumps(layout(spec), indent=1))
        return 0
    if a.check:
        drift = check(spec)
        for d in drift:
            print("DRIFT", d)
        print("effect.py --check:", "FAIL" if drift else "ok")
        return 1 if drift else 0
    if a.write:
        for rel in write(spec):
            print("wrote", rel)
        return 0
    print(describe(spec))
    return 0


if __name__ == "__main__":
    sys.exit(main())
