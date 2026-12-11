#!/usr/bin/env python3
"""More lifeform concepts for the neural eigenlifeforms, beyond the fauna kit and the alpine and reef flora.

    python3 Tools/Build/fauna_kit/eigen/concepts.py          # list what is read

Each record is a body in the eigen frame (travel or growth axis along -z, heart or holdfast at the origin) given as
either a triangle mesh ("mesh": (v, t)) or a signed distance function on points ("sdf": callable, with "box": the
half-size of the cube it lives in). neural.py turns either into a signed distance grid.

  Mandelbulb flora   the four species MandelbulbFlora grows (mandelbulb_flora_model.py, the shipped walk), in each
                     element, cut at a quarter, half, three quarters and all of its prism budget.
  Tandava swarms     the swarm cell's Tandava bodies (antlion, dancer, great serpent, many-headed), every pose plan
                     (coil, eight, feed, gape, rear, snap, strike, wrap) at four of its eight animation frames. A
                     swarm is drawn as its prisms; its body here is the smooth envelope of them (a soft union one
                     prism-spacing wide), since what reads as the creature is the shape the swarm makes.
  Swarm plans        the four element swarm plans (Mass, Space, Charge, Time) the same way.
  Fungi              the NCA fungi lab's fourteen glowing fungi (out of the game), grown from the ground in four stages.
"""
import glob
import json
import math
import os
import sys
from collections import deque

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.dirname(os.path.dirname(HERE))
REPO = os.path.abspath(os.path.join(BUILD, "..", ".."))
sys.path.insert(0, BUILD)
ELEMENTS = ("Time", "Charge", "Mass", "Space")
STAGES = (0.25, 0.5, 0.75, 1.0)
SWARM = os.path.join(REPO, "Assets", "_SO_Assets", "Swarm Fauna")
SWARM_ELEMENT = {0: "Charge", 1: "Mass", 2: "Space", 3: "Time"}


def up_to_back(v):
    return np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)


def boxes_mesh(C, A, B, N, H):
    """Oriented boxes: centres C, unit axes A (long), B, N, half-extents H (along A, B, N) -> one triangle mesh."""
    s = np.array([(sx, sy, sz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], float)
    V = C[:, None, :] + (s[None, :, 0:1] * H[:, None, 0:1]) * A[:, None, :] + (s[None, :, 1:2] * H[:, None, 1:2]) * B[:, None, :] + (s[None, :, 2:3] * H[:, None, 2:3]) * N[:, None, :]
    T0 = np.array([(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)])
    T = (T0[None, :, :] + 8 * np.arange(len(C))[:, None, None]).reshape(-1, 3)
    return V.reshape(-1, 3), T


def frame_of(fwd, up_hint):
    a = fwd / np.maximum(np.linalg.norm(fwd, axis=1, keepdims=True), 1e-9)
    u = up_hint - (up_hint * a).sum(1, keepdims=True) * a
    bad = np.linalg.norm(u, axis=1) < 1e-4
    alt = np.where(np.abs(a[:, :1]) < 0.9, np.array([[1.0, 0, 0]]), np.array([[0, 1.0, 0]]))
    u[bad] = (alt - (alt * a).sum(1, keepdims=True) * a)[bad]
    n = u / np.linalg.norm(u, axis=1, keepdims=True)
    b = np.cross(n, a)
    return a, b, n


# ---------------------------------------------------------------- mandelbulb flora

def mandelbulb_flora():
    import mandelbulb_flora_model as M
    degree, tables = M.load_tables()
    out = []
    for sp in M.SPECIES:
        for e in ELEMENTS:
            surface = M.surface_for(e, tables=tables, degree=degree, width=M.FIELD_WIDTH)
            rules = M.rules_for(e, sp)
            budget = M.budget_for(sp)
            raw, _, _ = M.grow(surface, rules, 12345, budget * 4)
            shell = M.shell_for(e, species=sp)
            cen = [M._mul(M.pose(surface, p)[0], shell) for p in raw]
            kept = M.claim_filter(raw, cen, shell=shell)[:budget]
            cx, cy, step, _ = M.elemental_prism(sp, e)
            poses = [M.pose(surface, p) for p in kept]
            C = np.array([np.array(q[0]) * shell for q in poses])
            F = np.array([q[1] for q in poses], float)
            U = np.array([q[2] for q in poses], float)
            H = np.array([(p.length * shell / 2, cx * shell * p.girth / 2, cy * shell * p.girth / 2) for p in kept])
            a, b, n = frame_of(F, U)
            label = sp if e == "Time" else f"{sp} {e}"
            for st in STAGES:      # the walk is lane-major: a cut budget is the whole bulb drawn thinly, as the game grows it
                k = max(1, int(round(len(kept) * st)))
                v, t = boxes_mesh(C[:k], a[:k], b[:k], n[:k], H[:k])
                out.append({"name": f"{label}, {int(st * 100)}% grown", "species": sp, "kind": "flora", "concept": "Mandelbulb flora",
                            "family": "Mandelbulb flora (in the game)", "element": e, "stage": st, "pose": None, "in_game": True,
                            "mesh": (up_to_back(v), t)})
    return out


# ---------------------------------------------------------------- swarms

def _swarm_plan(path):
    d = json.load(open(path))
    n, F = d["n"], d["frames"]
    P = np.array(d["pos"], float).reshape(F, n, 3)
    Fa = np.array(d["face"], float).reshape(F, n, 3)
    Hh = np.array(d.get("halfF") or d["half"] * F, float).reshape(F, n, 3)
    swim = np.array(d["swimAxis"], float)
    up = np.array(d["upAxis"], float)
    side = np.cross(up, swim)
    R = np.stack([side, up, swim], 0)       # rows: world axes of the eigen frame's x, y, z
    return d, P @ R.T, Fa @ R.T, Hh


def swarm_sdf(P, Fa, Hh, soft):
    """The soft union of a swarm's prisms (oriented boxes): smooth minimum with width `soft`."""
    a, b, n = frame_of(Fa, np.tile(np.array([[0.0, 1.0, 0.0]]), (len(Fa), 1)))
    from scipy.spatial import cKDTree
    tree = cKDTree(P)
    rad = float(np.linalg.norm(Hh, axis=1).max())

    def f(X):
        X = np.asarray(X, float)
        k = min(12, len(P))
        _, idx = tree.query(X, k=k)
        acc = np.zeros(len(X))
        best = np.full(len(X), np.inf)
        ds = []
        for j in range(k):
            i = idx[:, j]
            q = X - P[i]
            lx = np.abs((q * a[i]).sum(1)) - Hh[i, 0]
            ly = np.abs((q * b[i]).sum(1)) - Hh[i, 1]
            lz = np.abs((q * n[i]).sum(1)) - Hh[i, 2]
            o = np.sqrt(np.maximum(lx, 0) ** 2 + np.maximum(ly, 0) ** 2 + np.maximum(lz, 0) ** 2) + np.minimum(np.maximum(np.maximum(lx, ly), lz), 0)
            ds.append(o)
            best = np.minimum(best, o)
        for o in ds:                      # exponential smooth minimum, anchored at the nearest box
            acc += np.exp(-(o - best) / soft)
        return best - soft * np.log(acc)
    lo, hi = P.min(0) - rad - 2 * soft, P.max(0) + rad + 2 * soft
    return f, lo, hi


def swarms():
    out = []
    files = sorted(glob.glob(os.path.join(SWARM, "Tandava", "SwarmPlan_tandava_*.json"))) + sorted(glob.glob(os.path.join(SWARM, "Plans", "SwarmPlan_*.json")))
    for path in files:
        d, P, Fa, Hh = _swarm_plan(path)
        key = os.path.basename(path)[len("SwarmPlan_"):-5]
        tandava = key.startswith("tandava_")
        if tandava:
            rest = key[len("tandava_"):]
            parts = rest.split("_")
            num = next(i for i, p in enumerate(parts) if p.isdigit())
            body = " ".join(parts[:num]).replace("many headed", "many-headed").capitalize()
            pose = " ".join(parts[num + 1:]) or "rest"
            species = f"{body} {parts[num]}"
        else:
            species = f"{key.capitalize()} swarm"
            pose = "rest"
        major = SWARM_ELEMENT.get(int(np.bincount(np.array(d["elem"])).argmax()), "Time")
        step = float(np.median(np.linalg.norm(np.diff(P[0], axis=0), axis=1)))
        for fr in (0, 2, 4, 6):
            c = P[fr].mean(0)
            f, lo, hi = swarm_sdf(P[fr] - c, Fa[fr], Hh[fr], soft=0.6 * step)
            name = f"{species}, {pose}" + (f", frame {fr + 1}" if True else "")
            out.append({"name": name, "species": species, "kind": "fauna", "concept": "Swarm bodies",
                        "family": "Tandava swarm bodies (the swarm cell)" if tandava else "Element swarm plans (the swarm cell)",
                        "element": major, "stage": None, "pose": pose, "frame": fr, "in_game": True, "sdf": f, "lo": lo, "hi": hi})
    return out


# ---------------------------------------------------------------- fungi

def fungi(size=56, world=40.0):
    sys.path.insert(0, os.path.join(BUILD, "nca_fungi_lab"))
    import fungi_targets as FT
    out = []
    for name, fn in FT.SPECIES.items():
        T = np.asarray(fn(size))
        occ = T[3] > 0.5                                  # (D, H, W) = (z up, y, x)
        idx = np.argwhere(occ)
        if not len(idx):
            continue
        dist = -np.ones(occ.shape, int)
        q = deque()
        zmin = idx[:, 0].min()
        for d, h, w in idx[idx[:, 0] <= zmin + 1]:
            dist[d, h, w] = 0
            q.append((d, h, w))
        while q:
            d, h, w = q.popleft()
            for dd, hh, ww in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                a, b, c = d + dd, h + hh, w + ww
                if 0 <= a < size and 0 <= b < size and 0 <= c < size and occ[a, b, c] and dist[a, b, c] < 0:
                    dist[a, b, c] = dist[d, h, w] + 1
                    q.append((a, b, c))
        reach = dist >= 0
        far = max(1, dist.max())
        for st in STAGES:
            grown = reach & (dist <= st * far)
            if st == 1.0:
                grown = occ                                   # unreached islands (spores, orbs) join when fully grown
            label = name.replace("_", " ").capitalize()
            # voxel (d, h, w) -> eigen frame: x across (w), y across (h), z = -(height above the ground)
            out.append({"name": f"{label}, {int(st * 100)}% grown", "species": label, "kind": "flora", "concept": "Fungi",
                        "family": "Glowing fungi (NCA lab, not in the game)", "element": None, "stage": st, "pose": None,
                        "in_game": False, "vox": grown, "vox_map": ("dhw_zup", world, int(zmin))})
    return out


def all_concepts():
    out = []
    for fn in (mandelbulb_flora, swarms, fungi):
        try:
            got = fn()
        except Exception as e:
            import traceback
            traceback.print_exc()
            print(f"{fn.__name__}: not read ({type(e).__name__}: {e})", file=sys.stderr)
            got = []
        out += got
    return out


if __name__ == "__main__":
    from collections import Counter
    L = all_concepts()
    print(len(L), "lifeforms")
    for fam, n in Counter(r["family"] for r in L).most_common():
        print(f"  {n:4d}  {fam}")
    print(sorted({r["species"] for r in L if r["concept"] == "Swarm bodies"}))
