"""Inside a living trunk, at the size of a drop of water: the vessels that carry it up.

Wood is a bundle of pipes, and a plant builds them five ways as it grows: rings to begin with, then a spiral that can
still stretch, then ladders, nets, and last whole walls pierced with pits. All five are here, side by side as they stand
in the trunk, bending round the core together. Water goes up them, and so does a pilot.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "sapwood"
SEED = 223
NAME = "Sapwood"
DESCRIPTION = "Inside a living tree, bundles of giant water pipes bend round the core. Ride one from end to end, then slip through a gap in its wall into the next."
ORIGIN = {
    "maker": "a living trunk: cells that build a pipe about themselves, then die and leave it open",
    "today": "nothing in the game builds a wall and leaves; every plant keeps its body",
    "needs": "a plant whose growing layer lays a ring of pipes each season, the old ones staying as standing wood",
}
AXIS = W.unit(np.array([0.42, 0.80, 0.43]))
UA, VA = W.tangent_pair(AXIS)
KINDS = ("rings", "spiral", "ladder", "net", "pits")


def line(a, r0, reach_=1090.0):
    """A pipe's middle line: along the axis, bending out round the core and in again at both ends."""
    o = UA * math.cos(a) + VA * math.sin(a)
    s = np.cross(AXIS, o)
    out = []
    for z in np.linspace(-1, 1, 60):
        h = z * 900
        r = r0 * (0.60 + 0.40 * math.cos(z * 1.35) ** 1.2) if r0 < 700 else r0 * math.cos(z * 0.86)
        t = 0.55 * z
        p = AXIS * h + (o * math.cos(t) + s * math.sin(t)) * r
        if np.linalg.norm(p) < 1105:
            out.append(p)
    return out


def pipe(w, path, R, kind, dom, k):
    p, _g, x, y = T.frames(W.resample(path, 10))
    m = len(p) - 1
    at = lambda s, a, r=R: p[int(np.clip(round(s), 0, m))] + (x[int(np.clip(round(s), 0, m))] * math.cos(a) + y[int(np.clip(round(s), 0, m))] * math.sin(a)) * r
    lay = lambda a, b, c, wide, thick, d: w.add((a + b) / 2, W.frame(b - a, (a + b) / 2 - c), (wide, thick, np.linalg.norm(b - a) * 0.90), d)
    w.part = kind
    if kind == "rings":
        for s in range(3, m, 7):
            for i in range(11):
                lay(at(s, i * math.tau / 11), at(s, (i + 1) * math.tau / 11), p[s], 13, 7, W.BLUE if s % 28 == 3 and i % 2 else dom)
    elif kind == "spiral":
        for h in range(2):
            n = int(m / 8.5 * 11)
            for i in range(n):
                s0, s1 = i / n * m, (i + 1) / n * m
                a = i * math.tau / 11 * 0.62 + h * math.pi
                lay(at(s0, a), at(s1, a + math.tau / 11 * 0.62), p[int(s0)], 12, 7, W.BLUE if i % 19 == h else dom)
    elif kind == "ladder":
        for f in range(5):
            a0 = f * math.tau / 5
            for s in range(0, m - 5, 6):
                q0, q1 = at(s, a0, R * 1.05), at(s + 6, a0, R * 1.05)
                lay(q0, q1, p[s], 9, 9, dom)
                if (s // 6 + f) % 9:
                    b0, b1 = at(s + 3, a0 + 0.13), at(s + 3, a0 + math.tau / 5 - 0.13)
                    lay(b0, b1, p[s + 3], 9, 5, W.BLUE if (s // 6 + 2 * f) % 13 == 0 else dom)
    elif kind == "net":
        n = 8
        for j, s in enumerate(range(0, m - 8, 8)):
            for i in range(n):
                a = (i + 0.5 * (j % 2)) * math.tau / n
                for g in (-1, 1):
                    if (i * 7 + j * 3 + g) % 11:
                        lay(at(s, a), at(s + 8, a + g * math.pi / n), p[s + 4], 9, 6, W.BLUE if (i + j) % 12 == 0 else dom)
    else:
        n = 9
        for j, s in enumerate(range(0, m - 7, 7)):
            for i in range(n):
                a = (i + 0.5 * (j % 2)) * math.tau / n
                if (i * 4 + j * 5 + k) % 7 in (0, 1):           # a pit: a hole with a lit rim
                    continue
                lay(at(s, a), at(s + 7, a), p[s + 3], R * math.tau / n * 0.86, 5, W.BLUE if (i * 4 + j * 5 + k) % 7 == 2 and j % 2 else dom)
    for s in range(16, m - 8, 34):
        a = k + s * 0.11
        o = W.unit(at(s, a) - p[s])
        w.sow(p[s] + o * (R + 9), o, (W.CLIMB, W.BED)[(s // 34) % 2])


def build(w):
    k = 0
    held = dict.fromkeys(W.TEAMS, 0.0)                          # a pitted pipe weighs three of the others: each goes to the lightest team
    for ring, (n, r0, R) in enumerate(((8, 560, 55), (12, 850, 72))):
        for i in range(n):
            a = (i + 0.5 * ring + 0.13 * math.sin(i * 2.7)) * math.tau / n
            order = [W.TEAMS[(k + j) % 3] for j in range(3)]
            dom, was = min(order, key=lambda d: held[d]), len(w.s)
            pipe(w, line(a, r0), R * (1 + 0.12 * math.sin(i * 1.9)), KINDS[(k * 2 + ring) % 5], dom, k)
            held[dom] += sum(float(np.prod(s)) for s in w.s[was:])
            k += 1
    w.part = "ray"                                              # short bricks laid from the heart outward, between the pipes
    for i in range(12):
        a = i * math.tau / 12
        o, s = UA * math.cos(a) + VA * math.sin(a), -UA * math.sin(a) + VA * math.cos(a)
        for z in (-230, 0, 230):
            for j in range(8):
                c = o * (505 + 66 * j) + AXIS * (z + 24 * math.sin(j * 0.9 + i)) + s * 10 * math.sin(j)
                for lift in (-13, 13):
                    if np.linalg.norm(c) < 1080:
                        w.add(c + AXIS * lift + o * lift * 0.9, W.frame(o, AXIS), (20, 7, 59), W.TEAMS[(i + (z > 0) - (z < 0)) % 3] if j % 4 else W.BLUE)
            w.sow(o * 760 + AXIS * (z + 38), AXIS, W.LEDGE)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, pits=W.TEAMS[0], ladder=W.TEAMS[2], rings=W.TEAMS[2], net=W.TEAMS[1], spiral=W.TEAMS[1], ray=W.TEAMS[1])


A0 = (2 + 0.13 * math.sin(5.4)) * math.tau / 8
Q = line(A0, 560)
SHOTS = {
    "whole": {"azimuth": 28, "elevation": 14, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "inside": {"pos": Q[len(Q) // 2 - 8].tolist(), "target": Q[len(Q) // 2 + 2].tolist(), "fov": 96},
    "end": {"pos": (AXIS * 1080 + UA * 260).tolist(), "target": (AXIS * 500 + UA * 420).tolist(), "fov": 82},
    "between": {"pos": (UA * 700 + VA * 60 - AXIS * 220).tolist(), "target": (UA * 560 + VA * 420 + AXIS * 200).tolist(), "fov": 90},
}
PARTS = {"nucleus": "Itisawoodenone", "membrane": "Owls", "cytoplasm": ("Shaving", "streams"), "sky": "Notcomingdown"}
FLORA = [
    {"species": "Diatom", "element": "Time", "count": 14, "cap": 20, "sites": W.CLIMB, "scale": 0.8},
    {"species": "ShelfStair", "element": "Time", "count": 12, "cap": 16, "sites": W.CLIMB, "scale": 0.8},
    {"species": "PixieCup", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.0},
    {"species": "StarMoss", "element": "Space", "count": 16, "cap": 22, "sites": W.BED, "scale": 1.4},
    {"species": "GhostBells", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Beetle", "Space"), ("Ant", "Time"), ("Ant", "Charge"), ("Copepod", "Time"), ("Glasscud", "Mass"), ("Wisp", "Time"))]
HIVES = []
