"""A field of radio dishes on a round moor, every one leaning toward the same faint star, with the wave coming in on them.

A dish is a bowl whose every part throws what it catches at one point, and a box stands at that point on four legs. The wave is drawn as
the rings it closes in: wide out in the sky, and small by the time it reaches the box.
"""
import math

import numpy as np

import land
import world as W

KEY = "dishes"
SEED = 623
NAME = "The Array"
DESCRIPTION = "Twelve great dishes stand on their rails and all listen to one star. Fall in with the wave, ring after ring, down to the box where it is heard, then swing out under the rim."
ORIGIN = {
    "maker": "a colony that has learned that many small ears far apart hear as well as one ear as wide as the ground between them",
    "today": "a hive's members share food and nothing they sense (ECOSYSTEM 41.3)",
    "needs": "a creature that senses for its whole colony",
}
STAR = W.unit([0.42, 0.66, 0.62])


def field():
    out = []
    for k, d in enumerate(W.fibonacci(12)):
        d = W.unit(W.frame([0.3, 0.9, 0.2], [1, 0, 0]) @ d)
        side = STAR - d * (STAR @ d)
        lean = W.unit(d + 0.75 * side)                           # as far over as the ground allows
        out.append((d, lean, (178, 150, 165)[k % 3]))
    return out


FIELD = field()


def dish(w, k, d, n, R):
    team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    hub = d * (456 + 60 + R * 0.62)
    u, v = W.tangent_pair(n)
    f = R * 0.62                                                 # where the bowl throws the wave
    z = lambda r: r * r / (4 * f)
    w.part = "bowl"
    rows = 5
    for j in range(rows):
        r0, r1 = R * (0.10 + 0.90 * j / rows), R * (0.10 + 0.90 * (j + 1) / rows)
        m = (7, 12, 17, 22, 27)[j]
        r = (r0 + r1) / 2
        for i in range(m):
            e = math.tau * (i + 0.5 * (j % 2)) / m
            o = u * math.cos(e) + v * math.sin(e)
            up = W.unit(o * (r1 - r0) + n * (z(r1) - z(r0)))
            w.plate(hub + o * r + n * z(r), np.cross(up, np.cross(n, o)), up, (2 * r0 * math.tan(math.pi / m) * 0.97 + 2, 6, math.hypot(r1 - r0, z(r1) - z(r0)) * 0.93), W.BLUE if j == 1 or j == 3 else team)
    w.part = "rim"
    m = 26
    for i in range(m):
        e = math.tau * (i + 0.5) / m
        o = u * math.cos(e) + v * math.sin(e)
        w.plate(hub + o * (R + 11) + n * (z(R) + 7), W.unit(o + n), np.cross(n, o), (15, 9, math.tau * (R + 11) / m * 0.92), trim)
    w.part = "feed"
    top = hub + n * f
    for i in range(4):
        o = u * math.cos(math.tau * (i + 0.5) / 4) + v * math.sin(math.tau * (i + 0.5) / 4)
        w.rod([hub + o * R * 0.72 + n * (z(R * 0.72) + 7), top + o * 20], 6, 6, 40, trim)
    for i in range(6):
        o = u * math.cos(math.tau * i / 6) + v * math.sin(math.tau * i / 6)
        w.plate(top + n * 12 + o * 17, o, n, (18, 6, 40), trim)
    w.sow(top + n * 36, n, W.BASKET)
    w.part = "stand"                                             # a wheeled truss that turns on its own ring of rail
    a, b = W.tangent_pair(d)
    under = hub - n * 15
    for i in range(6):
        e = math.tau * (i + 0.5) / 6
        o = a * math.cos(e) + b * math.sin(e)
        w.rod([d * 474 + o * 92, under - d * 10 + o * 20], 12, 12, 48, W.BLUE if i % 2 else trim)
        w.plate(d * 466 + o * 92, d, np.cross(d, o), (18, 10, 30), trim)
    for i in range(16):
        e = math.tau * i / 16
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(W.unit(d * 456 + o * 92) * 460, d, np.cross(d, o), (13, 6, math.tau * 92 / 16 * 0.92), W.BLUE)
    w.sow(W.unit(d * 456 + a * 130) * 458, d, W.BED)
    w.sow(W.unit(d * 456 - b * 130) * 458, d, W.LEDGE)
    w.part = "wave"                                              # the wave, closing in
    for q in range(4):
        far = f + 70 + 62 * q
        r = 34 + 27 * q
        if np.linalg.norm(hub + n * far) + r > 1165:
            break
        m = 8 + 3 * q
        for i in range(m):
            o = u * math.cos(math.tau * i / m) + v * math.sin(math.tau * i / m)
            w.plate(hub + n * far + o * r, o, np.cross(n, o), (9, 5, math.tau * r / m * (0.86 if q % 2 else 0.62)), W.TEAMS[(k + 2) % 3])


def moor(w):
    """Rails from each dish to its neighbours, and the moor in long low swells between."""
    w.part = "rail"
    D = [x[0] for x in FIELD]
    for a in range(len(D)):
        near = sorted((math.acos(np.clip(D[a] @ D[b], -1, 1)), b) for b in range(len(D)) if b != a)[:3]
        for g, b in near:
            if b < a and a in [x[1] for x in sorted((math.acos(np.clip(D[b] @ D[c], -1, 1)), c) for c in range(len(D)) if c != b)[:3]]:
                continue
            f0 = 118 / 460 / g
            pts = [W.unit(D[a] * math.sin((1 - f) * g) + D[b] * math.sin(f * g)) for f in np.linspace(f0, 1 - f0, 24)]
            side = W.unit(np.cross(D[a], D[b]))
            for s in (-1, 1):
                w.rod(np.array([p * 462 + side * 13 * s for p in pts]), 7, 7, 46, W.TEAMS[(a + b) % 3], normal=lambda c: c)
            for p in pts[1::2]:
                w.plate(p * 456, p, side, (11, 5, 46), W.BLUE)
    w.part = "moor"
    V, _f = land.ball()
    h = land.noise(SEED, 3.4)(V) + 0.35 * land.noise(SEED + 1, 8.0)(V)
    lo, hi = np.quantile(h, 0.04), np.quantile(h, 0.96)
    for j in range(15):
        for run in land.lines(h, lo + (hi - lo) * j / 14):
            if land.span(run) < 0.20:
                continue
            C, G, L = land.even(run, max(3, round(land.span(run) * 446 / 46)))
            for i, (c, g, l) in enumerate(zip(C, G, L)):
                w.plate(c * 446, W.unit(c + 0.3 * np.cross(c, g)), g, (22, 5, l * 446 * 0.92), W.BLUE if j % 3 else W.TEAMS[(j // 3) % 3])
                if (i * 3 + j * 5) % 47 == 0:
                    w.sow(c * 454, c, (W.CLIMB, W.WATER, W.BED)[j % 3])


def build(w):
    for k, (d, n, R) in enumerate(FIELD):
        dish(w, k, d, n, R)
    moor(w)


def by(k, x, y, z, tx, ty, tz, fov=86):
    """Stand beside dish k: x and y across its mouth, z out along the way it looks."""
    d, n, R = FIELD[k]
    u, v = W.tangent_pair(n)
    hub = d * (516 + R * 0.62)
    return {"pos": (hub + (u * x + v * y) * R + n * z * R).tolist(), "target": (hub + (u * tx + v * ty) * R + n * tz * R).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "field": by(2, 2.3, 1.2, 0.9, 0, 0, 0.3, 84),
    "wave": by(5, 0.25, 0.1, 2.6, 0, 0, 0, 92),
    "bowl": by(8, 0.75, 0.2, 0.75, -0.5, -0.1, 0.45, 100),
    "under": by(3, 1.3, -1.0, -0.8, 0, 0, 0.1, 90),
}
PARTS = {"nucleus": "Satellites", "membrane": "Hewashesyoudry", "cytoplasm": ("Stargazing", "layers"), "sky": "Listeners"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "Blowball", "element": "Space", "count": 7, "cap": 10, "sites": W.CLIMB, "scale": 0.8},
    {"species": "RockJasmine", "element": "Charge", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 5), ("Moose", "Mass", 3), ("Swallow", "Space", 5), ("Firefly", "Charge", 6), ("Ram", "Mass", 4), ("Crane", "Space", 3))]
HIVES = []
