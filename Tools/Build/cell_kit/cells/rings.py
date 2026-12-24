"""The rings of a giant world, seen from inside them: sixteen rings, each leaning a little further than the one within it, so that the
flat plain every picture shows is wound into a great twisted bowl.

No two neighbours are made alike: roads of smooth panes, braids of three strands, ribs that ripple, belts of loose boulders. Cratered
moons run in the gaps between them, and the ring beside each moon is raised in a wave that dies away behind it.
"""
import math

import numpy as np

import detail
import world as W

KEY = "rings"
SEED = 223
NAME = "Shepherd Moons"
DESCRIPTION = "The rings of a giant world, wound into a twisted bowl. Race a ring as if it were a road, cross to the next through the gaps, and chase the waves the little moons raise as they pass."
ORIGIN = {
    "maker": "a world that broke loose prisms off its moons, and moons that swept what was left into lanes",
    "today": "nothing in a cell circles the core for ever, and a creature does not herd loose prisms (ECOSYSTEM 41.3.3)",
    "needs": "loose mass that keeps an orbit, and a heavy body whose passing clears a lane and raises its edges",
}
POLE = W.unit([0.25, 1.0, 0.35])
RADII = np.linspace(470, 1122, 16)
KINDS = ("road", "ribs", "braid", "road", "belt", "ribs", "road", "braid", "ribs", "belt", "road", "braid", "ribs", "road", "belt", "braid")
#         after ring, along it (radians), how large
MOONS = ((1, 0.6, 32), (3, 3.4, 42), (4, 5.3, 38), (6, 1.9, 58), (8, 4.4, 62), (9, 0.2, 48), (11, 2.7, 74), (12, 5.6, 60), (13, 1.2, 66), (13, 3.9, 54))


def plane(i):
    """The two directions that span ring i, and its pole. The lean grows outward and its direction winds round."""
    lean, node = 0.10 + 0.074 * i, 0.30 * i
    u, v = W.tangent_pair(POLE)
    hinge = u * math.cos(node) + v * math.sin(node)
    n = W.unit(POLE * math.cos(lean) + np.cross(hinge, POLE) * math.sin(lean))
    return hinge, np.cross(n, hinge), n


def waves(i, a):
    """How far ring i is lifted at a by the moons on either side of it: a wave that dies away behind each."""
    h = 0.0
    for ring, at, big in MOONS:
        if ring in (i, i - 1):
            hinge, side, _n = plane(ring)
            m = hinge * math.cos(at) + side * math.sin(at)
            u, v, _k = plane(i)
            b = math.atan2(m @ v, m @ u)
            behind = (b - a) % math.tau
            if behind < 2.2:
                h += big * 0.55 * math.exp(-1.3 * behind) * math.sin(11 * behind) * min(1, behind / 0.15)
    return h


def on(i, a, out=0.0, up=0.0):
    u, v, n = plane(i)
    c = u * math.cos(a) + v * math.sin(a)
    return c * (RADII[i] + out) + n * (waves(i, a) + up)


def frame_at(i, a, out=0.0):
    """Where ring i runs at a, which way it runs, and the way its face looks."""
    p, q = on(i, a - 0.01, out), on(i, a + 0.01, out)
    go = W.unit(q - p)
    c = on(i, a, out)
    return c, go, W.unit(np.cross(W.unit(c), go))


def rings(w):
    for i, (r, kind) in enumerate(zip(RADII, KINDS)):
        w.part = kind
        own, other = W.TEAMS[i % 3], W.TEAMS[(i + 1) % 3]
        long = 46
        wide = 0.85 + 1.05 * i / 15                             # the outer rings are the broad ones
        n = round(math.tau * r / long)
        for j in range(n):
            a = math.tau * j / n
            if kind == "road":                                  # a broad pane between two pale kerbs
                c, go, face = frame_at(i, a)
                if j % 24 < 21:
                    w.plate(c, face, go, (25 * wide, 5, long * 0.92), own)
                for s in (-1, 1):
                    c, go, face = frame_at(i, a, s * 18.5 * wide)
                    w.plate(c, face, go, (6, 10, long * 0.90), W.BLUE if j % 8 else other)
            elif kind == "ribs":                                # short bars across the way, tilting in turn like a field in wind
                for k in (0, 1):
                    b = a + math.pi * k / n
                    c, go, face = frame_at(i, b)
                    tip = 0.7 * math.sin(9 * b)
                    w.plate(c, face * math.cos(tip) + go * math.sin(tip), np.cross(face, go), (15, 5, (28 + 18 * abs(math.sin(4.5 * b))) * wide), own if (j // 6) % 4 else other)
            elif kind == "belt":                                # loose boulders, each turned its own way, in three lanes
                for s in (-1, 0, 1):
                    f = w.rng.uniform(-0.3, 0.3)
                    c = on(i, a + f * math.tau / n, s * 17 * wide + w.rng.uniform(-3, 3), w.rng.uniform(-12, 12))
                    size = w.rng.uniform(8, 18) * wide
                    axis = W.unit(w.rng.normal(size=3))
                    w.plate(c, axis, W.unit(np.cross(axis, w.rng.normal(size=3))), (size, size * 0.7, size * 1.3), W.BLUE if (j + s) % 5 == 0 else own if s else other)
        if kind == "braid":
            for s, team in enumerate((own, W.BLUE, other)):
                loops = 14 + i % 3
                m = round(math.tau * r / 30)
                pts = [on(i, math.tau * j / m, 19 * wide * math.sin(loops * math.tau * j / m + s * math.tau / 3), 9 * math.cos(2 * (loops * math.tau * j / m + s * math.tau / 3))) for j in range(m)]
                w.rod(pts, 9 * wide, 6, 30, team, normal=lambda c, i=i: plane(i)[2], closed=True)
        for j in range(5):
            a = math.tau * (j + 0.37 * i) / 5
            c, _go, face = frame_at(i, a)
            w.sow(c + face * 6, face, (W.BED, W.LEDGE, W.BASKET)[(i + j) % 3])


def moons(w):
    for k, (ring, at, big) in enumerate(MOONS):
        u, v, n = plane(ring)
        c = (u * math.cos(at) + v * math.sin(at)) * (RADII[ring] + RADII[ring + 1]) / 2 + n * big * 1.25
        own = W.TEAMS[k % 3]
        pits = W.fibonacci(7) @ W.frame(W.unit([k + 1.0, 2, 3 - k]))
        w.part = "moon"
        for d in W.fibonacci(round(4 * math.pi * big ** 2 / 420)):
            near = np.arccos(np.clip(pits @ d, -1, 1)) / 0.36
            m = near.min()
            if m < 0.55:
                continue                                        # a crater: open, so that the light inside shows
            rim = m < 1.05
            s = W.tangent_pair(d)[0]
            w.plate(c + d * (big + (5 if rim else 0)), d, s, (15, 6 if rim else 4, 15), W.TEAMS[(k + 1) % 3] if rim else own)
        w.part = "heart"
        for d in W.fibonacci(8):
            w.plate(c + d * big * 0.45, d, W.tangent_pair(d)[0], (11, 5, 11), W.BLUE)
        w.sow(c + n * (big + 8), n, W.BED)


def craters(w):
    """The core is an old moon itself: ringed craters of every size, the large ones with rays."""
    rng = np.random.default_rng(SEED + 1)
    laid = []
    for size, count in ((0.30, 6), (0.19, 14), (0.115, 40), (0.07, 70)):
        for _ in range(4000):
            if count == 0:
                break
            d = W.unit(rng.normal(size=3))
            if any(math.acos(np.clip(d @ e, -1, 1)) < (size + s) * 1.12 for e, s in laid):
                continue
            laid.append((d, size))
            count -= 1
    w.part = "crater"
    for k, (d, size) in enumerate(laid):
        u, v = W.tangent_pair(d)
        own = W.TEAMS[k % 3]
        for q, wide, lift, team in ((1.0, 13, 12, own), (0.66, 10, 0, W.BLUE), (0.36, 10, -6, W.TEAMS[(k + 1) % 3])):
            if size * q < 0.045:
                continue
            m = max(6, round(math.tau * size * q * 436 / 28))
            for j in range(m):
                a = math.tau * j / m
                g = u * math.cos(a) + v * math.sin(a)
                c = W.unit(d * math.cos(size * q) + g * math.sin(size * q))
                lean = W.unit(c + g * 0.7) if q == 1 else c
                w.plate(c * (436 + lift), lean, np.cross(c, g), (wide, 5, math.tau * size * q * 436 / m * 0.84), team)
        if size > 0.15:                                         # a peak in the middle, where the ground sprang back
            for j in range(5):
                a = math.tau * j / 5
                g = u * math.cos(a) + v * math.sin(a)
                w.plate(d * 452 + g * 10, g, W.unit(d - g * 0.3), (10, 5, 34), own)
            w.sow(d * 442, d, W.CLIMB)
        else:
            w.sow(d * 440, d, W.BED)


def build(w):
    moons(w)
    rings(w)
    craters(w)


def ride(i, a, up, j, b, up2, fov=82):
    return {"pos": on(i, a, 0, up).tolist(), "target": on(j, b, 0, up2).tolist(), "fov": fov, "up": plane(i)[2].tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 34, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "road": ride(10, 2.3, 34, 10, 2.8, 4),
    "moon": ride(7, 1.4, 60, 6, 1.95, 60),
    "gap": ride(12, 5.0, -70, 8, 5.8, 0, 88),
    "bowl": {"pos": (POLE * 760 + W.tangent_pair(POLE)[0] * 260).tolist(), "target": (-POLE * 200).tolist(), "fov": 90, "up": W.tangent_pair(POLE)[1].tolist()},
}
PARTS = {"nucleus": "Shattered", "membrane": "Foam", "cytoplasm": ("Dust", "layers"), "sky": "Starfield"}
FLORA = [
    {"species": "Radiolarian", "element": "Space", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.7},
    {"species": "GlacierMouse", "element": "Mass", "count": 9, "cap": 13, "sites": W.BED, "scale": 1.0},
    {"species": "Snowflake", "element": "Space", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Spire", "element": "Charge", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.5},
    {"species": "MapLichen", "element": "Time", "count": 9, "cap": 13, "sites": W.BED, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Charge"), ("Ray", "Mass"), ("Salp", "Space"), ("Tern", "Time"), ("Glasscud", "Mass"), ("Copepod", "Space"))]
HIVES = []
