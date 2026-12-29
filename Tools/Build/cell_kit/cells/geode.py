"""A geode as big as the cell, cracked open. Its rind is banded agate, its inside is lined with teeth of crystal, and beams
as long as a street cross the hollow from wall to wall.
"""
import math

import numpy as np

import quilt as Q
import world as W

KEY = "geode"
SEED = 37
NAME = "Geode"
DESCRIPTION = "Plain stone outside, and inside a hollow lined with crystal teeth. Beams as long as a street cross it from wall to wall. Dive in where the rind is cracked and thread between them."
ORIGIN = {
    "maker": "grown, not alive: hot water stood in a hollow for an age and laid down one crystal on another",
    "today": "a prism only grows as part of a plant or a trail; the world lays these full grown",
    "needs": "a crystal that lengthens for as long as nothing touches it, so that a quiet cell fills with beams",
}
_T = W.frame([0.62, 0.35, 0.7], [-0.3, 0.92, -0.2])
CRACKS = [(W.unit(np.array(v)) @ _T.T, a) for v, a in (((0, 0.12, 1), 0.60), ((0.95, -0.2, -0.45), 0.36), ((-0.8, -0.35, -0.6), 0.42), ((-0.1, 1, -0.25), 0.33))]
RIND = 1102.0


def edge(d):
    """How far, in radians, a direction lies inside the rind: negative over a crack. The cracks have ragged edges."""
    d = np.atleast_2d(d)
    out = np.full(len(d), 9.0)
    for k, (c, a) in enumerate(CRACKS):
        u, v = W.tangent_pair(c)
        f = np.arctan2(d @ v, d @ u)
        rag = 1 + 0.10 * np.sin(3 * f + k) + 0.06 * np.sin(7 * f + 2 * k) + 0.03 * np.sin(13 * f)
        out = np.minimum(out, np.arccos(np.clip(d @ c, -1, 1)) - a * rag)
    return out


def bands(d):
    """Which band of the rind shows on the outside: rings that run round the cracks, as they were laid."""
    return int((float(edge(d)[0]) - 0.16) / 0.115) + 1


def tooth(w, foot, up, height, half, dom, turn=0.0):
    """One six-sided crystal: two faces of its shaft crossed, then a point."""
    u, v = W.tangent_pair(up)
    s = u * math.cos(turn) + v * math.sin(turn)
    shaft = height * 0.62
    w.add(foot + up * shaft / 2, W.frame(up, s), (half * 1.7, half * 1.7, shaft * 0.97), dom)
    w.add(foot + up * (shaft + height * 0.13), W.frame(up, s), (half * 1.05, half * 1.05, height * 0.22), dom)
    w.add(foot + up * (shaft + height * 0.31), W.frame(up, s), (half * 0.5, half * 0.5, height * 0.11), dom)


def beams(rng):
    """[(end, end, half width)]: beams from rind to rind that miss the core and each other."""
    out = []
    for _ in range(60000):
        if len(out) >= 17:
            break
        a, b = W.unit(rng.normal(size=(2, 3)))
        if edge(a)[0] < 0.10 or edge(b)[0] < 0.10:
            continue
        half = float(rng.choice([44, 58, 74]))
        p, q = a * 1080, b * 1080
        L = np.linalg.norm(q - p)
        go = (q - p) / L
        if not 620 < L < 2000 or np.linalg.norm(p - go * (p @ go)) < 500 + half:
            continue
        ok = True
        for p2, q2, h2 in out:
            t = np.linspace(0, 1, 40)[:, None]
            A, B = p + (q - p) * t, p2 + (q2 - p2) * t
            if np.linalg.norm(A[:, None] - B[None], axis=2).min() < half + h2 + 70:
                ok = False
                break
        if ok:
            out.append((p, q, half))
    return out


def build(w):
    rng = np.random.default_rng(SEED)
    B = beams(rng)
    w.part = "beam"
    B.sort(key=lambda b: -b[2] * np.linalg.norm(b[1] - b[0]))
    for k, (p, q, half) in enumerate(B):
        go = W.unit(q - p)
        L = np.linalg.norm(q - p)
        whole = L < 1500                                       # the longest broke off part way and end in a point
        end = L if whole else L * 0.62
        u, v = W.tangent_pair(go)
        c = W.TEAMS[(0, 1, 2, 2, 1, 0)[k % 6]]
        n = int((end - 30) / 74)
        for f in range(6):
            a = math.tau * f / 6
            o = u * math.cos(a) + v * math.sin(a)
            for s in range(n):
                z = 15 + (end - 30) * (s + 0.5) / n
                tip = 1.0 if whole else min(1.0, (end - z) / 130)
                w.plate(p + go * z + o * half * 0.87 * tip, o, go, (half * 0.93 * tip, 5, (end - 30) / n * 0.93),
                        W.BLUE if s % 6 == 5 else c)
    w.part = "agate"                                           # the broken edge shows the rind's bands
    for c, a in CRACKS:
        u, v = W.tangent_pair(c)
        for band in range(6):
            pts = []
            for f in np.arange(0, 360, 2) * math.pi / 180:
                o = u * math.cos(f) + v * math.sin(f)
                t = np.linspace(a * 0.7, a * 1.35, 60)
                D = c * np.cos(t)[:, None] + o * np.sin(t)[:, None]
                e = edge(D)
                i = min(int((e > 0.012).argmax()), 59)
                pts.append(D[i] * (RIND + 22 - band * 19))
            w.rod(pts, 17, 11, 34, (W.BLUE, W.TEAMS[0], W.BLUE, W.TEAMS[1], W.BLUE, W.TEAMS[2])[band], closed=True, normal=lambda m, c=c: W.unit(c - W.unit(m) * (c @ W.unit(m))), fill=0.88)
    F, h = W.unit(rng.normal(size=(7, 3))) * 3.2, rng.uniform(0, 6, 7)
    C = W.fibonacci(12)                                        # each stretch of wall is one colour, and the colours share it evenly
    wall = [d for d in W.fibonacci(560) if edge(d)[0] > 0.075]
    near = lambda d: int(np.argmax(C @ W.unit(d + 0.10 * np.sin(5 * d[[1, 2, 0]]))))
    many, share, team = np.bincount([near(d) for d in wall], minlength=len(C)), [0, 0, 0], {}
    for k in np.argsort(-many):
        team[k] = int(np.argmin([share[t] + 0.35 * many.max() * sum(team.get(j) == t for j in np.argsort(-(C @ C[k]))[1:4]) for t in range(3)]))
        share[team[k]] += many[k]
    zone = lambda d: team[near(d)]
    w.part = "rind"
    for d in W.fibonacci(2300):
        if edge(d)[0] > 0.045:
            r = RIND + 18 + 6 * math.sin(d[0] * 9) * math.sin(d[1] * 11 + d[2] * 7)
            w.plate(d * r, W.unit(d + 0.07 * w.rng.normal(size=3)), W.tangent_pair(d)[0], (70, 10, 66), W.BLUE)
    w.part = "tooth"
    for i, d in enumerate(W.fibonacci(560)):
        e = edge(d)[0]
        if e < 0.075:
            continue
        roll = float(np.sin(F @ d + h).sum()) / 2.6
        height = 170 + 100 * roll + 60 * ((i * 0.618) % 1)
        lean = W.unit(-d + 0.13 * rng.normal(size=3))
        tooth(w, d * (RIND - 16), lean, max(80, height), 25 + height / 9, W.TEAMS[zone(d)], i)
    w.part = "druse"                                           # and a low crust of points over the core
    for i, d in enumerate(W.fibonacci(620)):
        roll = float(np.sin(F @ d * 1.6 + h).sum()) / 2.6
        if roll > -0.35:
            tooth(w, d * 428, W.unit(d + 0.16 * rng.normal(size=3)), 34 + 34 * max(0, roll), 9 + 4 * max(0, roll), W.BLUE, i)
    for i, d in enumerate(W.fibonacci(420)):
        if float(np.sin(F @ d * 1.6 + h).sum()) / 2.6 <= -0.35:
            w.sow(d * 424, d, W.BED)
        elif i % 3 == 0:
            w.sow(d * 440, d, W.CLIMB)
    for k, (p, q, half) in enumerate(B):
        go = W.unit(q - p)
        for t in (0.25, 0.5):
            m = p + (q - p) * t
            o = W.unit(m - go * (m @ go))
            w.sow(m + o * (half + 4), o, W.LEDGE)
            w.sow(m - o * (half + 4), -o, W.BASKET)


def eye(at, to, fov=84):
    return {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


_c = CRACKS[0][0]
_u, _v = W.tangent_pair(_c)
SHOTS = {
    "whole": {"azimuth": 33, "elevation": 29, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "crack": eye(_c * 1500 + _u * 300, _c * 300, 62),
    "hall": eye(W.unit(_c + _u * 0.9) * 800, W.unit(_v - _c * 0.3) * 800, 90),
    "teeth": eye(W.unit(-_c + _u * 0.4) * 720, W.unit(-_c - _u * 0.5 + _v * 0.3) * 1100, 90),
}
PARTS = {"nucleus": "Onemanband", "membrane": "Minecarts", "cytoplasm": ("Splinter", "clumps"), "sky": "Edge"}
FLORA = [
    {"species": "Snowflake", "element": "Space", "count": 9, "cap": 12, "sites": W.CLIMB, "scale": 1.5},
    {"species": "CaveFlower", "element": "Time", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 2.0},
    {"species": "GlowThreads", "element": "Time", "count": 9, "cap": 12, "sites": W.BASKET, "scale": 1.8},
    {"species": "MapLichen", "element": "Time", "count": 9, "cap": 12, "sites": W.BED, "scale": 1.5},
    {"species": "Radiolarian", "element": "Mass", "count": 7, "cap": 9, "sites": W.LEDGE, "scale": 1.0},
    {"species": "GlacierMouse", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Glasscud", "Mass"), ("Wisp", "Charge"), ("Spore", "Time"), ("Copepod", "Space"), ("Ammon", "Charge"), ("Tern", "Space"), ("Isopod", "Mass"))]
HIVES = []
