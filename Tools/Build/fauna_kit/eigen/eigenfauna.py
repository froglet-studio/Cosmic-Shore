#!/usr/bin/env python3
"""Eigenfauna: the principal body plans of the HyperSea's creatures, and new creatures grown from them.

    python3 Tools/Build/fauna_kit/eigen/eigenfauna.py fit            # every spec -> a body-plan vector; PCA; report
    python3 Tools/Build/fauna_kit/eigen/eigenfauna.py spawn 24 [seed] # 24 new creatures from the eigenfauna, each checked
    python3 Tools/Build/fauna_kit/eigen/eigenfauna.py export <json>  # plan-only data (the page draws surface.py export)

Skeleton first, as eigenfaces are pixels first: a creature is read as its limbs, not its outline, so a part means
the same thing in every body. The vector has a trunk (how far the body runs behind the crystal, how thick) and four
RING slots. A ring is one limb and the copies of it round the travel axis (the celestial law L6), or a mirrored pair
on a shipped creature; slots are filled largest ring first. Each slot holds: present, how many copies, the limb's
path as eight 3D points along its length (shares of the body's length), turned so its farthest point lies on +x
(so the copies share it), whether the copies are a mirrored pair, the phase of the first copy,
its girth at root and tip, whether a membrane is woven on it, and whether it grows from another ring. PCA of those
vectors over every grown and shipped spec gives the eigenfauna; any point in that space decodes to a spec, which the
kit's own laws (celestial.check) then judge, so a new creature is only kept if it is lawful.

The surface (what the game draws round those bones) is surface.py: eigen-trunks and eigen-limbs laid along each bone,
and `surface.py export` writes what the page draws (eigenfauna.json; `node build.js` inlines it into index.html).
"""
import glob
import importlib.util
import json
import pprint
import math
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
sys.path.insert(0, KIT)
sys.path.insert(0, os.path.join(KIT, "specs"))
import celestial as C  # noqa: E402
import organic  # noqa: E402
import _kit as K  # noqa: E402

SLOTS, PTS = 4, 8
SLOT_KEYS = ["present", "count", "mirror", *[f"{c}{i}" for i in range(PTS) for c in "xyz"], "pc", "ps", "g_root", "g_tip", "membrane", "branch"]
GLOBAL_KEYS = ["log_len", "trunk", "lead", "core_g"]
KEYS = GLOBAL_KEYS + [f"s{s}.{k}" for s in range(SLOTS) for k in SLOT_KEYS]
DIM = len(KEYS)
# how much one unit of each key matters, against a point moving one body length (1.0)
_W = {"log_len": 3.0, "trunk": 1.0, "lead": 1.0, "core_g": 0.04, "present": 0.3, "count": 0.3, "mirror": 0.3, "pc": 0.25, "ps": 0.25,
      "g_root": 0.05, "g_tip": 0.05, "membrane": 0.12, "branch": 0.12}
WEIGHT = np.array([_W.get(k.split(".")[-1], 1.0) for k in KEYS])


# ---------------------------------------------------------------- reading specs

def load_specs():
    out = []
    for p in sorted(glob.glob(os.path.join(KIT, "specs", "*.py")) + glob.glob(os.path.join(KIT, "specs", "shipped", "*.py"))):
        name = os.path.basename(p)[:-3]
        if name.startswith("_"):
            continue
        spec = importlib.util.spec_from_file_location("eig_" + name, p)
        m = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(m)
        except Exception as e:  # a spec that does not build is not read
            print("skip", name, e, file=sys.stderr)
            continue
        out.append((name, "shipped" in p, m.SPEC))
    return out


def limbs_of(spec, shipped):
    """Every limb as (name, parent, points, girth, design), points in the creature's space."""
    if shipped:
        limbs = [[list(map(float, q)) for q in L["at"]] for L in spec.get("limbs", [])]
        if not limbs:
            return []
        return [(f"L{i}", None, pts, None, None) for i, pts in enumerate(orient(limbs))]
    out = []
    for s in spec["spindles"]:
        pts = s.get("path") or [s["from"], s["to"]]
        g = s.get("girth")
        g = list(g) if isinstance(g, (list, tuple)) else [float(g or 0.5), float(g or 0.5) * 0.4]
        out.append((s["name"], s.get("parent"), [list(map(float, q)) for q in pts], g, s.get("design")))
    return out


AXES = {"z": lambda q: q, "y": lambda q: [q[0], q[2], -q[1]], "x": lambda q: [q[2], q[1], -q[0]]}


def orient(limbs):
    """A shipped body was modelled with an up. Turn it so its axis of most repetition is the travel axis, as a grown
    body's is (law L6): the brittlestar's five arms lie in a plane, so its axis is the one through that plane."""
    def rings(ls):
        prof = [np.stack([np.hypot(R[:, 0], R[:, 1]), R[:, 2]], 1) for R in (resample(x) for x in ls)]
        L = max(1.0, max(abs(c) for x in ls for q in x for c in q))
        groups = []
        for p in prof:
            for g in groups:
                if np.abs(g - p).max() < 0.08 * L:
                    break
            else:
                groups.append(p)
        return len(groups)
    best = orient_axis(limbs, rings)
    return [[AXES[best](q) for q in x] for x in limbs]


def orient_axis(limbs, rings=None):
    """Which of AXES orient() turns a shipped body by (its meshes must be turned the same way)."""
    if rings is None:
        return orient_axis(limbs, lambda ls: _ring_count(ls))
    return min(AXES, key=lambda a: (rings([[AXES[a](q) for q in x] for x in limbs]), a != "z"))


def _ring_count(ls):
    prof = [np.stack([np.hypot(R[:, 0], R[:, 1]), R[:, 2]], 1) for R in (resample(x) for x in ls)]
    L = max(1.0, max(abs(c) for x in ls for q in x for c in q))
    groups = []
    for p in prof:
        for g in groups:
            if np.abs(g - p).max() < 0.08 * L:
                break
        else:
            groups.append(p)
    return len(groups)


def resample(pts, n=PTS):
    P = np.array(pts, float)
    if len(P) == 1:
        return np.repeat(P, n, 0)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    if s[-1] < 1e-9:
        return np.repeat(P[:1], n, 0)
    t = np.linspace(0, s[-1], n)
    return np.stack([np.interp(t, s, P[:, c]) for c in range(3)], 1)


def rotz(P, a):
    c, s = math.cos(a), math.sin(a)
    return np.stack([c * P[:, 0] - s * P[:, 1], s * P[:, 0] + c * P[:, 1], P[:, 2]], 1)


def mirx(P):
    return P * np.array([-1.0, 1.0, 1.0])


def ref_angle(P):
    """The angle round the travel axis of a limb's farthest point: the copies of a ring are told apart by it."""
    r = np.hypot(P[:, 0], P[:, 1])
    i = int(np.argmax(r))
    return math.atan2(P[i, 1], P[i, 0])


def place(canon, n, mirror, theta0):
    """A ring's copies in the creature's space: the canonical limb turned round the axis to theta0 and on by a step
    per copy, or a mirrored pair (theta0 is then the angle of the copy on +x)."""
    if mirror and n == 2:
        a = rotz(canon, theta0)
        return [a, mirx(a)]
    step = 2 * math.pi / n
    return [rotz(canon, theta0 + k * step) for k in range(n)]


def theta0_of(d, n):
    """The first copy's angle from a slot's (pc, ps) = (cos n.theta0, sin n.theta0)."""
    return math.atan2(d["ps"], d["pc"]) / n


def rings_of(spec, shipped):
    """(L, lead, trunk, core_g, axial limbs, rings). A ring: its copies (in placement order), canonical path, phase,
    mirror flag, girth, design, parent, membrane flag. Coordinates are shares of the body's length L."""
    limbs = limbs_of(spec, shipped)
    if not limbs:
        return None
    allp = np.array([q for L in limbs for q in L[2]], float)
    L = max(-allp[:, 2].min(), np.hypot(allp[:, 0], allp[:, 1]).max(), 1.0)   # the body's size: its reach back or out
    lead = max(allp[:, 2].max(), 0.0) / L
    axial, off = [], []
    for name, par, pts, g, des in limbs:
        R = resample(pts) / L
        r = np.hypot(R[:, 0], R[:, 1])
        (axial if r.max() < 0.06 else off).append({"name": name, "par": par, "R": R, "g": g, "des": des})
    trunk = -min([a["R"][:, 2].min() for a in axial] + [0.0])
    core_g = next((a["g"][0] for a in axial if a["g"]), 1.3)
    rings = []
    for lb in off:                      # copies share their (radius, z) path
        R = lb["R"]
        prof = np.stack([np.hypot(R[:, 0], R[:, 1]), R[:, 2]], 1)
        for ring in rings:
            if np.abs(ring["prof"] - prof).max() < (0.1 if shipped else 0.02):
                ring["copies"].append(lb)
                break
        else:
            rings.append({"prof": prof, "copies": [lb], "g": lb["g"] or [0.6, 0.2], "par": lb["par"], "des": lb["des"]})
    membraned = {n for m in spec.get("membranes", []) for n in (m["a"], m["b"])}
    names_axial = {a["name"] for a in axial}
    ring_of = {c["name"]: i for i, ring in enumerate(rings) for c in ring["copies"]}
    for ring in rings:
        cs, n = ring["copies"], len(ring["copies"])
        ring["mirror"] = 0.0
        if n == 2:
            A, B = cs[0]["R"], cs[1]["R"]
            if np.abs(mirx(A) - B).max() < 0.7 * np.abs(rotz(A, math.pi) - B).max():
                ring["mirror"] = 1.0
        if ring["mirror"]:
            if cs[0]["R"][:, 0].mean() < cs[1]["R"][:, 0].mean():
                cs.reverse()
            th = ref_angle(cs[0]["R"])
            ring["theta0"] = th
            ring["canon"] = 0.5 * (rotz(cs[0]["R"], -th) + rotz(mirx(cs[1]["R"]), -th))
        else:
            step = 2 * math.pi / n
            ths = [ref_angle(c["R"]) for c in cs]
            ph0 = min(t % step for t in ths)
            order = np.argsort([(t - ph0) % (2 * math.pi) for t in ths])
            ring["copies"] = [cs[i] for i in order]
            ring["theta0"] = ph0
            ring["canon"] = np.mean([rotz(cs[i]["R"], -ths[i]) for i in order], 0)
        arc = np.linalg.norm(np.diff(ring["canon"], axis=0), axis=1).sum()
        ring["size"] = n * (arc + 0.02)
        ring["membrane"] = 1.0 if any(c["name"] in membraned for c in ring["copies"]) else 0.0
        ring["branch"] = 1.0 if (ring["par"] is not None and ring["par"] not in names_axial and ring["par"] in ring_of) else 0.0
    rings.sort(key=lambda r: -r["size"])
    return {"L": L, "lead": lead, "trunk": trunk, "core_g": core_g, "axial": axial, "rings": rings}


def encode(spec, shipped):
    """A spec -> (vector, notes). Coordinates are shares of the body's length L, so size is one number (log_len)."""
    b = rings_of(spec, shipped)
    if b is None:
        return None, {"why": "no limbs measured (a skinned mesh only)"}
    v = np.zeros(DIM)
    v[:4] = [math.log(b["L"]), b["trunk"], b["lead"], b["core_g"]]
    for s, ring in enumerate(b["rings"][:SLOTS]):
        n = len(ring["copies"])
        vals = [1.0, n, ring["mirror"], *ring["canon"].reshape(-1), math.cos(n * ring["theta0"]),
                math.sin(n * ring["theta0"]), ring["g"][0], ring["g"][1],
                ring["membrane"], ring["branch"]]
        v[4 + s * len(SLOT_KEYS): 4 + (s + 1) * len(SLOT_KEYS)] = vals
    return v, {"length": b["L"], "rings": len(b["rings"]), "dropped": max(0, len(b["rings"]) - SLOTS)}


# ---------------------------------------------------------------- PCA

class Eigen:
    def __init__(self, X):
        self.mean = X.mean(0)
        self.scale = 1.0 / WEIGHT             # every key in body units: a share of the body's length is the yardstick
        Z = (X - self.mean) / self.scale
        U, S, Vt = np.linalg.svd(Z, full_matrices=False)
        self.modes, self.sd = Vt, S / math.sqrt(max(1, len(X) - 1))
        self.var = self.sd ** 2 / (self.sd ** 2).sum()

    def code(self, x, k=None):
        w = self.modes @ ((x - self.mean) / self.scale)
        return w if k is None else w[:k]  # noqa

    def decode(self, w):
        w = np.asarray(w, float)
        return self.mean + self.scale * (w @ self.modes[: len(w)])


# ---------------------------------------------------------------- decoding a vector to a lawful spec

def _slot(v, s):
    o = 4 + s * len(SLOT_KEYS)
    d = dict(zip(SLOT_KEYS, v[o: o + len(SLOT_KEYS)]))
    d["slot"] = s
    d["canon"] = np.array([[d[f"x{i}"], d[f"y{i}"], d[f"z{i}"]] for i in range(PTS)])
    d["prof"] = np.stack([np.hypot(d["canon"][:, 0], d["canon"][:, 1]), d["canon"][:, 2]], 1)
    d["ang"] = np.arctan2(d["canon"][:, 1], d["canon"][:, 0])
    return d


def decode_spec(v, name="Eigen", premise=None):
    """A body-plan vector -> a spec, made lawful where a law is plain geometry (snap roots onto parents, keep the body
    behind the crystal, round the copies to the symmetry, seat the prisms). Returns (spec, notes)."""
    L = float(np.clip(math.exp(v[0]), 18, 90))
    trunk = float(np.clip(v[1], 0.3, 1.0)) * L
    core_g = float(np.clip(v[3], 0.6, 1.8))
    slots = [_slot(v, s) for s in range(SLOTS)]
    slots = [d for d in slots if d["present"] > 0.5 and d["count"] > 1.2]
    if not slots:
        return None, "no ring of limbs"
    N = int(np.clip(round(slots[0]["count"]), 2, 6))
    core_end = -0.62 * trunk
    core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, core_end * 0.35], [0, 0, core_end * 0.7], [0, 0, core_end]],
                   girth=(core_g, core_g * 0.35), design="core")
    tail_end = -trunk
    tail = K.grown("Tail", "Core", [[0, 0, core_end], [0, 0, (core_end + tail_end) / 2], [0, 0, tail_end]], girth=(0.3, 0.08),
                   design="whip", sway={"dir": [0, 1, 0], "amp": 3.0, "waves": 1.2})
    spindles, membranes, rings = [core], [], []
    floor_z = tail_end + 3.0           # nothing behind the tail, so the sting stays the rearmost prism
    for s, d in enumerate(slots):
        n = int(np.clip(N * max(1, round(d["count"] / N)), N, 12))
        prof = d["prof"] * L
        prof[:, 0] = np.clip(prof[:, 0], 0.0, 0.9 * L)
        prof[:, 1] = np.clip(np.minimum(prof[:, 1], -1.6 - 0.12 * prof[:, 0]), floor_z, 0.0)   # the body trails the heart (L1)
        parent_ring = next((r for r in rings if r["n"] == n), None) if d["branch"] > 0.5 else None
        g0 = float(np.clip(d["g_root"], 0.15, 1.2))
        g1 = float(np.clip(d["g_tip"], 0.05, g0 / 2.5))
        design = "rib" if d["membrane"] > 0.5 else ("whip" if g0 < 0.3 else "spar")
        phase = math.degrees(theta0_of(d, n))
        ang = d["ang"] if d["prof"][:, 0].max() > 0.04 else np.zeros(PTS)
        names = []
        for k, a in enumerate(K.angles(n, phase=phase)):
            pts = []
            for i in range(PTS):
                pts.append(K.polar(float(prof[i, 0]), a + float(ang[i]), float(prof[i, 1])))
            if parent_ring:
                par = parent_ring["names"][k]
                root = K.along(next(x for x in spindles if x["name"] == par), 0.75)[0]
                pts[0] = root
                parent = par
            else:
                zr = float(np.clip(pts[0][2], core_end, -1.6))
                pts[0] = K.polar(min(1.0, prof[0, 0]), a, zr)
                parent = "Core"
            # a limb is a curve: nudge a straight one so its middle leaves the line
            nm = f"R{s}Arm{k}" if not parent_ring else f"R{s}Barb{k}"
            spindles.append(K.grown(nm, parent, pts, girth=(g0, g1), design=design,
                                    sway={"dir": "radial", "amp": 2.0 + 2.0 * s, "waves": 0.7}))
            names.append(nm)
        rings.append({"n": n, "names": names, "slot": s})
        if d["membrane"] > 0.5 and not parent_ring:
            # a vane, as the corpus weaves them (the Ray's leading and hind edges): a trailing edge behind each arm, a
            # sheet between the two. Never a sheet between neighbouring copies, which makes a parasol, not a creature.
            for k, a in enumerate(K.angles(n, phase=phase)):
                arm = next(x for x in spindles if x["name"] == names[k])
                pts = [arm["path"][0]]
                for i in range(1, PTS):
                    pts.append(K.polar(float(prof[i, 0]) * (1 - 0.25 * i / (PTS - 1)), a + float(ang[i]) + 0.18 * (2 * math.pi / n) * i / (PTS - 1), max(floor_z, float(prof[i, 1]) - 0.12 * L * i / (PTS - 1))))
                nm = f"R{s}Edge{k}"
                spindles.append(K.grown(nm, arm["parent"], pts, girth=(g0 * 0.6, g1), design="rib",
                                        sway={"dir": "radial", "amp": 2.0 + 2.0 * s, "waves": 0.7}))
                membranes.append({"name": f"Vane{s}_{k}", "a": names[k], "b": nm, "across": 6})
    spindles.append(tail)
    # lawful symmetry: every ring a multiple of N (done); prisms ride the outermost rings
    prisms = []
    for ring in sorted(rings, key=lambda r: -max(abs(q[0]) + abs(q[1]) for nm in r["names"] for q in next(x for x in spindles if x["name"] == nm)["path"])):
        if len([p for p in prisms if p["kind"] == "health"]) >= 3:
            break
        for t in (0.6, 0.75, 0.45, 0.9, 0.3):
            trial = []
            for nm in ring["names"]:
                limb = next(x for x in spindles if x["name"] == nm)
                at, axis = K.along(limb, t)
                trial.append({"name": f"Plate_{nm}", "spindle": nm, "kind": "health", "at": at, "size": [0.5, 1.4, 2.6], "axis": axis})
            ok = all(C.box_point_dist(p, [0, 0, 0]) >= 4.33 and max(c[2] for c in C.box_corners(p)) <= -1.78 for p in trial)
            ok = ok and not any(C.obb_overlap(p, q, slack=1e-4) for p in trial for q in prisms + [x for x in trial if x is not p])
            if ok:
                prisms += trial
                break
    z = -6.0                           # if the rings cannot carry three plates, the core carries the rest, on its axis
    while len([p for p in prisms if p["kind"] == "health"]) < 3 and z - 3.0 > core_end:
        p = {"name": f"Keel{-int(z)}", "spindle": "Core", "kind": "health", "at": [0, 0, z], "size": [1.2, 1.2, 2.6], "axis": [0, 0, 1]}
        if not any(C.obb_overlap(p, q, slack=1e-4) for q in prisms):
            prisms.append(p)
        z -= 3.2
    prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, tail_end - 3.0],
                   "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})
    spec = {"species": name, "premise": premise or "A creature grown from the eigenfauna, not drawn by hand.",
            "role": "omnivore", "symmetry": N, "sway_hz": 0.5, "steering_up": "carried", "mouth": "front",
            "spindles": spindles, "membranes": membranes, "prisms": prisms}
    if len([p for p in prisms if p["kind"] == "health"]) < 3:
        return spec, "nowhere to seat three health prisms"
    spec["elements"] = K.elements(prisms)
    chains = C.limb_chains(spec)
    spec["possession"] = {"top_speed": round(float(np.clip(34 - 0.18 * L, 18, 34)), 1), "mouth_reach": 34.0,
                          "attack": "whip" if chains >= 3 else "lunge", "turn_rate": 6.0}
    return plain(spec), None


def plain(o):
    """Numbers as plain Python floats, so a spec file reads back without numpy."""
    if isinstance(o, dict):
        return {k: plain(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [plain(v) for v in o]
    if isinstance(o, (np.floating, np.integer)):
        return round(float(o), 6)
    return o


def lawful(spec):
    return [] if spec is None else C.check(spec)


_VIEWS = {}
NEW_BAR = 0.41     # silhouette.py: a new species stands further from every body than three in four shipped bodies do (0.41)


def views_of(key, spec):
    """The kit's own three-view outline of a body (silhouette.py), cached by name."""
    import body as BODY
    import silhouette as SIL
    if key not in _VIEWS:
        _VIEWS[key] = SIL.views(SIL.body_points(BODY.from_spec(spec)))
    return _VIEWS[key]


def mesh_verts(spec):
    import body as BODY
    import spindle as SP
    return sum(len(SP.mesh(w)[0]) for w in BODY.from_spec(spec)["wires"] if w.get("source") == "grown")


def judge(spec, others):
    """The kit's gates on a newborn: the laws, the mesh bar, and its outline against every body in `others`
    ([(name, views)]). Returns (errors, verts, nearest name, distance)."""
    import silhouette as SIL
    import spindle as SP
    errs = lawful(spec)
    verts = mesh_verts(spec)
    if verts > SP.CREATURE_VERTS:
        errs.append(f"mesh {verts} vertices, over the bar of {SP.CREATURE_VERTS}")
    v = SIL.views(SIL.body_points(__import__("body").from_spec(spec)))
    near, d = min(((n, SIL.distance(v, o)) for n, o in others), key=lambda t: t[1]) if others else (None, 1.0)
    if d < NEW_BAR:
        errs.append(f"outline {d:.2f} from the {near}: too alike (a new species stands {NEW_BAR} apart)")
    return errs, verts, near, d, v


# ---------------------------------------------------------------- commands

def fit():
    specs = load_specs()
    rows, meta = [], []
    for name, shipped, spec in specs:
        v, notes = encode(spec, shipped)
        if v is None:
            print("not read:", name, notes["why"], file=sys.stderr)
            continue
        rows.append(v)
        meta.append({"name": spec.get("species", name), "file": name, "shipped": shipped, "spec": spec, **notes})
    X = np.array(rows)
    return Eigen(X), X, meta, specs


def errors(E, X):
    """[(K, rms of limb points off, % of the body's size)]: how well K eigenfauna rebuild the corpus."""
    geo = np.array([i for i, k in enumerate(KEYS) if k.split(".")[-1][0] in "xyz" and k.split(".")[-1][1:].isdigit()])
    return [(k, round(100 * float(np.mean([math.sqrt(np.mean((E.decode(E.code(x, k)) - x)[geo] ** 2)) for x in X])), 1))
            for k in (0, 3, 5, 8, 12, 20)]


def report():
    E, X, meta, _ = fit()
    print(f"{len(X)} creatures ({sum(m['shipped'] for m in meta)} shipped), {DIM} numbers each")
    print("variance of the first 10 eigenfauna:", " ".join(f"{100 * v:.1f}" for v in E.var[:10]))
    print("cumulative at 3/5/8/12:", " ".join(f"{100 * E.var[:k].sum():.0f}%" for k in (3, 5, 8, 12)))
    for k in range(6):
        top = np.argsort(-np.abs(E.modes[k]))[:5]
        print(f"  mode {k + 1}:", ", ".join(f"{KEYS[i]} {E.modes[k][i]:+.2f}" for i in top))
    geo = np.array([KEYS.index(k) for k in KEYS if k.split(".")[-1][0] in "xyz" and k.split(".")[-1][1:].isdigit()])
    for K_ in (0, 3, 5, 8, 12, 20):
        err = [math.sqrt(np.mean((E.decode(E.code(x, K_)) - x)[geo] ** 2)) for x in X]
        print(f"  K={K_:2d}: limb points off by {100 * np.mean(err):.1f}% of the body's length (rms)")
    ok = 0
    for x, m in zip(X, meta):
        spec, why = decode_spec(x, m["name"])
        errs = lawful(spec) if not why else [why]
        ok += not errs
    print(f"corpus decoded back to specs and judged by the laws: {ok} of {len(X)} lawful")


def spawn(n, seed=1, k=8, temp=1.0, outline=True):
    """n new creatures: draw k eigenfauna coefficients from the corpus's own spread, decode, and keep a body only if
    it passes the laws, the mesh bar and stands apart in outline from every grown body and every newborn before it."""
    E, X, meta, _ = fit()
    others = [(m["name"], views_of(m["name"], m["spec"])) for m in meta if not m["shipped"]] if outline else []
    rng = random.Random(seed)
    out, tries, why_not = [], 0, {}
    while len(out) < n and tries < n * 30:
        tries += 1
        w = [rng.gauss(0, temp) * E.sd[i] for i in range(k)]
        x = E.decode(w)
        spec, why = decode_spec(x, f"Eigen{len(out) + 1:02d}")
        if why:
            why_not[why] = why_not.get(why, 0) + 1
            continue
        errs, verts, near, d, v = judge(spec, others) if outline else (lawful(spec), 0, None, 1.0, None)
        if errs:
            key = errs[0].split(" ")[0]
            why_not[key] = why_not.get(key, 0) + 1
            continue
        out.append((w, x, spec, {"verts": verts, "near": near, "dist": round(d, 3)}))
        if outline:
            others.append((spec["species"], v))
    return E, X, meta, out, tries, why_not


def export(path):
    E, X, meta, specs = fit()
    _, _, _, born, tries, why_not = spawn(24, seed=7)
    near = lambda x: meta[int(np.argmin([np.linalg.norm((x - y) / E.scale) for y in X]))]["name"]
    corpus = []
    for m, x in zip(meta, X):
        shipped, spec = m["shipped"], m["spec"]
        limbs = limbs_of(spec, shipped)
        corpus.append({"name": m["name"], "shipped": shipped, "sym": spec.get("symmetry", 0), "n0": int(round(x[5])), "mir": [int(round(x[6 + s * len(SLOT_KEYS)])) for s in range(SLOTS)],
                       "limbs": [{"p": [[round(c, 2) for c in q] for q in L[2]], "g": L[3] or [0.7, 0.25], "n": L[0]} for L in limbs],
                       "webs": [[m_["a"], m_["b"]] for m_ in spec.get("membranes", [])],
                       "code": [round(float(c), 4) for c in E.code(x)]})
    def body(spec):
        return {"limbs": [{"p": [[round(c, 2) for c in q] for q in s["path"]], "g": s["girth"], "n": s["name"]} for s in spec["spindles"]],
                "webs": [[m["a"], m["b"]] for m in spec["membranes"]],
                "prisms": [{"at": p["at"], "size": p["size"], "axis": p["axis"], "kind": p["kind"]} for p in spec["prisms"]],
                "sym": spec["symmetry"]}
    data = {"keys": KEYS, "mean": E.mean.round(5).tolist(), "scale": E.scale.round(5).tolist(), "modes": E.modes[:20].round(5).tolist(),
            "sd": E.sd[:20].round(5).tolist(), "var": E.var[:20].round(5).tolist(), "corpus": corpus,
            "born": [{"name": s["species"], "code": [round(float(c), 4) for c in w], "plan": near(x), **j, **body(s)} for w, x, s, j in born],
            "born_tries": tries, "why_not": why_not, "err": errors(E, X)}
    with open(path, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    born_dir = os.path.join(HERE, "born")
    os.makedirs(born_dir, exist_ok=True)
    for w, x, spec, j in born:      # each newborn as a spec file the kit can read (not in specs/, so no gate counts it yet)
        with open(os.path.join(born_dir, spec["species"].lower() + ".py"), "w") as f:
            f.write(f'"""{spec["species"]}: grown from the eigenfauna (eigen/eigenfauna.py export), not drawn by hand.\n\n'
                    f'Coefficients: {[round(float(c), 3) for c in w]}\nNearest body plan: {near(x)}; outline {j["dist"]} from the {j["near"]}; '
                    f'{j["verts"]} vertices. It passes celestial.check. Whether it is a creature is a person\'s to judge.\n"""\n')
            f.write("SPEC = " + pprint.pformat(spec, width=120, sort_dicts=False) + "\n")
    print("wrote", path, os.path.getsize(path) // 1024, "KB;", len(born), "lawful newborns from", tries, "draws")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "fit"
    if cmd == "fit":
        report()
    elif cmd == "spawn":
        E, X, meta, out, tries, why_not = spawn(int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 1)
        print(f"{len(out)} creatures from {tries} draws; turned away: {why_not}")
        for w, x, s_, j in out:
            print(f"  {s_['species']}: symmetry {s_['symmetry']}, {len(s_['spindles'])} limbs, {j['verts']} vertices, nearest {j['near']} at {j['dist']}")
    elif cmd == "export":
        export(sys.argv[2])
