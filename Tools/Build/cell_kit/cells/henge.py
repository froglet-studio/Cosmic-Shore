"""Stones stood on end in rings, by people who had worked out something about the sun and wanted to be sure of it.

One ring goes the whole way round the world, and the others lie each side of it with roads of small stones between them. On one morning of the year
a pilot who stands in the right place sees the light come up exactly in a doorway.
"""
import math

import numpy as np

import land
import world as W

KEY = "henge"
SEED = 1129
NAME = "The Longest Day"
DESCRIPTION = "A ring of standing stones runs right round the world, two uprights and a lintel at a time, with smaller circles and burial mounds on either side. Weave in and out of the doorways, and find the one that has the midsummer sun in it."
ORIGIN = {
    "maker": "slow giants that stood still to watch the light and forgot to stop",
    "today": "a fallen giant leaves bones and they stay as they fell (the fallen fauna cells)",
    "needs": "bodies that stand after death, in a ring, facing in",
}
H = W.frame([0.26, 0.64, 0.72], [0.9, -0.3, 0.0])
G0 = 456.0
SUNWARD = 0.62                                                   # where on the great ring the sun comes up


def on(e, la, h=0.0):
    d = H @ np.array([math.cos(la) * math.cos(e), math.cos(la) * math.sin(e), math.sin(la)])
    return d * (G0 + h)


def stone(w, foot, d, across, wide, deep, tall, colour, rng, part="stone"):
    """One upright: four courses of weathered block, each a little narrower and a little turned from the one below."""
    out = np.cross(across, d)
    w.part = part
    n = max(2, round(tall / 50))
    lean = 0.05 * rng.normal()
    for j in range(n):
        t = (j + 0.5) / n
        s = 1.05 - 0.22 * t + 0.05 * rng.normal()
        e = 0.05 * rng.normal()
        x = across * math.cos(e) + out * math.sin(e)
        w.plate(foot + d * tall * t + across * lean * tall * t, np.cross(x, d), d, (wide * s, deep * (1.02 - 0.15 * t), tall / n * 0.95), colour if j != n - 2 else W.BLUE)
    return foot + d * tall + across * lean * tall


def spiral(w, c, n, up, r, team):
    """A spiral pecked into the face of a stone."""
    s = np.cross(up, n)
    pts = [c + (s * math.cos(e) + up * math.sin(e)) * r * (0.16 + 0.84 * e / 15.0) for e in np.linspace(1.0, 15.0, 60)]
    w.part = "carving"
    w.rod(np.array(pts), 4.2, 4, 10.5, team, normal=lambda q: n, fill=0.9)


def great_ring(w, rng):
    m = 26
    for k in range(m):
        e = SUNWARD + math.tau * k / m
        t = H @ np.array([-math.sin(e), math.cos(e), 0.0])
        pole = H[:, 2]
        d = W.unit(on(e, 0))
        tall = 292 if k in (0, 1, m - 1) else 238 + 18 * math.sin(2.2 * k)
        gone = k in (7, 15, 16)
        team = W.TEAMS[(k * 3 // m) % 3]
        tops = []
        for z in (1, -1):                                        # the two legs stand across the road, and the road is the ring
            if gone and z > 0:
                foot = on(e, 0.20, 18)                           # fallen outward
                w.part = "stone"
                for j in range(4):
                    q = on(e + 0.03, 0.16 + 0.10 * j, 14)
                    w.plate(q, W.unit(q), pole, (56, 34, 42), team if j != 2 else W.BLUE)
                continue
            u = W.unit(d + pole * z * 0.150)
            across = W.unit(pole - u * (pole @ u))
            tops.append(stone(w, u * (G0 - 14), u, across, 50, 36, tall + 14, team, rng))
            if k % 2 == 0:
                spiral(w, u * (G0 + tall * 0.44) + t * (19 + 3), t, u, 19, W.TEAMS[((k * 3 // m) + 1) % 3])
        if len(tops) == 2:
            w.part = "lintel"
            c = (tops[0] + tops[1]) / 2
            g = W.unit(tops[0] - tops[1])
            L = np.linalg.norm(tops[0] - tops[1]) + 62
            for j in range(4):
                w.plate(c + W.unit(c) * (19 + 2 * math.sin(3 * j + k)) + g * ((j + 0.5) / 4 - 0.5) * L, W.unit(c), g, (42, 33, L / 4 * 0.94), team if (j + k) % 4 else W.BLUE)


def circle(w, rng, d, r, n, tall, k, kind):
    a, b = W.tangent_pair(d)
    team, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    for i in range(n):
        if (i * 5 + k) % 11 == 0:
            continue
        e = math.tau * i / n
        o = a * math.cos(e) + b * math.sin(e)
        u = W.unit(d * G0 + o * r)
        h = tall * (0.78 + 0.30 * abs(math.sin(2.1 * i + k)))
        across = W.unit(np.cross(u, o))
        top = stone(w, u * (G0 - 10), u, across, 32, 21, h, team if i % 4 else other, rng)
        if kind == 1:                                            # a ring with its lintels still up
            e2 = math.tau * (i + 1) / n
            if (i * 5 + 5 + k) % 11:
                q = W.unit(d * G0 + (a * math.cos(e2) + b * math.sin(e2)) * r) * (G0 + tall * 1.14)
                p = u * (G0 + tall * 1.14)
                w.part = "lintel"
                w.plate((p + q) / 2, W.unit(p + q), q - p, (24, 16, np.linalg.norm(q - p) * 0.90), other)

    if kind == 2:                                                # one tall stone in the middle
        stone(w, d * (G0 - 10), d, a, 44, 34, tall * 1.9, other, rng)
        spiral(w, d * (G0 + tall * 0.9) + b * -21, -b, d, 16, team)
    elif kind == 0:                                              # a table: three legs and a cap
        for i in range(3):
            e = math.tau * i / 3 + 0.4
            o = a * math.cos(e) + b * math.sin(e)
            stone(w, d * (G0 - 8) + o * 34, d, W.unit(np.cross(d, o)), 27, 17, 74, W.BLUE, rng)
        w.part = "lintel"
        for x in (-1, 0, 1):
            w.plate(d * (G0 + 79 + 5 * x) + a * x * 36, W.unit(d - 0.14 * a), b, (34, 19, 92 - 22 * abs(x)), other)
    w.sow(d * (G0 + 2) + a * r * 0.55, d, (W.BED, W.CLIMB, W.WATER)[k % 3])


def barrow(w, d, turn, k):
    """A long mound with a stone door at one end and a passage down the middle to fly along."""
    a, b = W.tangent_pair(d)
    f = a * math.cos(turn) + b * math.sin(turn)
    s = np.cross(d, f)
    team = W.TEAMS[k % 3]
    for i in range(7):
        z = (i - 3) * 29
        R = 64 - 5.5 * i
        w.part = "mound"
        for j in range(9):
            e = math.pi * (j + 0.5) / 9
            u = W.unit(d * G0 + f * z)
            o = s * math.cos(e) + u * math.sin(e)
            w.plate(u * (G0 - 8) + o * R, o, f, (math.pi * R / 9 * 0.9, 7, 27), team if (i + j) % 5 == 0 else W.BLUE)
    c = W.unit(d * G0 - f * 112)
    for x in (-1, 1):
        w.part = "stone"
        w.plate(c * (G0 + 32) + s * x * 33, f, c, (25, 17, 78), team)
        w.plate(c * (G0 + 24) + s * x * 68, W.unit(f + 0.3 * x * s), c, (31, 14, 60), W.BLUE)
    w.part = "lintel"
    w.plate(c * (G0 + 82), c, s, (26, 17, 104), team)
    w.sow(d * (G0 + 62), d, W.BED)


def raised(w, rng):
    """Two rings that were never set down. The stones hang where they were let go of, one behind another, still being carried."""
    for j, (r, m, tilt, turn) in enumerate(((800, 22, 0.62, 0.9), (985, 26, -0.80, 2.6))):
        x = H[:, 0] * math.cos(turn) + H[:, 1] * math.sin(turn)
        y = np.cross(H[:, 2], x) * math.cos(tilt) + H[:, 2] * math.sin(tilt)
        sun_at = on(SUNWARD + 1.08, 0, 470)
        for i in range(m):
            e = math.tau * i / m
            d = x * math.cos(e) + y * math.sin(e)
            t = y * math.cos(e) - x * math.sin(e)
            c = d * (r + 16 * math.sin(3 * e + j))
            if np.linalg.norm(c - sun_at) < 290:
                continue
            tall = 118 + 22 * math.sin(2.3 * i)
            n = np.cross(d, t)
            team = W.TEAMS[(i * 3 // m + j) % 3]
            stone(w, c - d * tall / 2, d, n, 52, 31, tall, team, rng)
            if i % 2 == 0:
                spiral(w, c + t * 19, t, d, 20, W.TEAMS[(i * 3 // m + j + 1) % 3])
            if i % 2:                                            # a lintel travelling along above its pair
                w.part = "lintel"
                for z in (-1, 1):
                    w.plate(c + d * (tall / 2 + 34) + t * z * 34, d, t, (40, 25, 64), team if z > 0 else W.BLUE)


def sun(w):
    """The sun, coming up in the doorway: a disc of rays that widen, low over the edge of the world."""
    d = W.unit(on(SUNWARD, 0))
    t = H @ np.array([-math.sin(SUNWARD), math.cos(SUNWARD), 0.0])
    c = on(SUNWARD + 1.08, 0, 470)
    n = W.unit(on(SUNWARD, 0, 120) - c)
    x = W.unit(np.cross(n, H[:, 2]))
    y = np.cross(n, x)
    w.part = "sun"
    for j, r in enumerate((24, 52, 80)):
        m = 6 + 6 * j
        for i in range(m):
            e = math.tau * (i + 0.5 * (j % 2)) / m
            o = x * math.cos(e) + y * math.sin(e)
            w.plate(c + o * r + n * (16 - 5 * j), W.unit(n + 0.12 * (j + 1) * o), np.cross(n, o), (24, 6, math.tau * r / m * 0.88), W.TEAMS[0 if (i + j) % 2 else 1])
    for i in range(24):
        e = math.tau * i / 24
        o = x * math.cos(e) + y * math.sin(e)
        for j in range(4 if i % 2 else 3):
            w.plate(c + o * (118 + 31 * j), n, o, (13 + 3.5 * j, 6, 27), W.TEAMS[(i % 2) if j < 2 else 2] if j != 3 else W.BLUE)
    w.part = "light"                                             # the bar of light through the doorway and along the road
    p, q = on(SUNWARD + 0.60, 0, 250), on(SUNWARD - 0.72, 0, 60)
    for i in range(24):
        m = p + (q - p) * (i + 0.5) / 24
        r = np.linalg.norm(m)
        if r > G0 + 26:
            for z in (-1, 0, 1):
                w.plate(m + H[:, 2] * z * (12 + 0.5 * i), W.unit(m), q - p, (4, 4, 30), W.TEAMS[1] if z else W.BLUE)


def turf(w):
    """Chalk under grass, with the banks and ditches that go round each ring."""
    N, R = land.noise(SEED, 2.1), land.noise(SEED + 4, 7.0)
    for i, d in enumerate(W.fibonacci(2050) @ H.T):
        v = H.T @ d
        la = math.asin(max(-1, min(1, v[2])))
        a, b = W.tangent_pair(d)
        h = -12 + 5 * N(d)
        colour = W.BLUE
        for c, r in CIRCLES:
            s = math.acos(max(-1, min(1, c @ d))) * G0
            if abs(s - r * 1.42) < 15:
                h += 19
                colour = W.TEAMS[2] if i % 3 == 0 else W.BLUE
        if abs(la) < 0.07:
            h, colour = -13, W.TEAMS[1] if i % 4 == 0 else W.BLUE   # the road
        w.part = "turf"
        w.plate(d * (G0 + h), W.unit(d + 0.035 * (a * R(d) + b * N(d))), a, (27, 8, 27), colour)
        if i % 61 == 0 and abs(la) > 0.3:
            w.sow(d * (G0 + h + 5), d, (W.CLIMB, W.BED, W.WATER)[(i // 61) % 3])


CIRCLES = [(W.unit(H @ np.array([math.cos(la) * math.cos(e), math.cos(la) * math.sin(e), math.sin(la)])), r)
           for e, la, r in ((0.5, 0.72, 118), (2.3, 0.80, 104), (4.3, 0.74, 126), (1.3, -0.78, 122), (3.4, -0.70, 112), (5.4, -0.76, 116))]


def build(w):
    rng = np.random.default_rng(SEED)
    great_ring(w, rng)
    for k, (d, r) in enumerate(CIRCLES):
        circle(w, rng, d, r, (13, 11, 15)[k % 3], (92, 116, 80)[k % 3], k, k % 3)
    for k, (e, la) in enumerate(((1.45, 0.62), (3.35, 0.66), (5.45, 0.62), (0.25, -0.62), (2.4, -0.66), (4.4, -0.62))):
        barrow(w, W.unit(on(e, la)), 1.1 * k, k)
    for z in (1, -1):                                            # and a last tall one at each end of the world
        d = H[:, 2] * z
        stone(w, d * (G0 - 10), d, H[:, 0], 66, 50, 330, W.TEAMS[0 if z > 0 else 2], rng)
        for i in range(9):
            e = math.tau * i / 9
            u = W.unit(d * G0 + (H[:, 0] * math.cos(e) + H[:, 1] * math.sin(e)) * 150)
            stone(w, u * (G0 - 8), u, W.unit(np.cross(u, d)), 30, 20, 62, W.BLUE, rng)
    raised(w, rng)
    sun(w)
    # small stones two by two from the great ring to each circle
    for k, (d, r) in enumerate(CIRCLES):
        v = H.T @ d
        e = math.atan2(v[1], v[0])
        z = 1 if v[2] > 0 else -1
        for i in range(4):
            la = z * (0.30 + 0.075 * i)
            for s in (-1, 1):
                q = on(e + s * 0.085 / math.cos(la), la)
                stone(w, q * (1 - 8 / G0), W.unit(q), H @ np.array([-math.sin(e), math.cos(e), 0.0]), 20, 14, 44, W.TEAMS[k % 3], rng)
    turf(w)
    land.first(w, "carving", "lintel", "stone", "sun", "light", "mound", "turf")


def look(e, la, h, e2, la2, h2, fov=86):
    return {"pos": on(e, la, h).tolist(), "target": on(e2, la2, h2).tolist(), "fov": fov, "up": W.unit(on(e2, la2)).tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 40, "radius": 960, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "sunrise": look(SUNWARD - 0.55, 0.0, 130, SUNWARD + 0.3, 0, 170, 84),
    "ring": look(2.2, 0.45, 330, 2.5, 0.0, 90),
    "circle": look(0.18, 0.95, 230, 0.5, 0.72, 40),
    "tall": look(4.0, 0.38, 210, 4.3, 0.74, 70),
    "raised": look(3.0, 0.3, 420, 3.5, 0.1, 330),
    "barrow": look(5.95, 0.45, 150, 5.45, 0.62, 20),
}
PARTS = {"nucleus": "Ziggurat", "membrane": "Tracery", "cytoplasm": ("Pappus", "streams"), "sky": "Apointtomake"}
FLORA = [
    {"species": "Foxglove", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Cattail", "element": "Space", "count": 3, "cap": 6, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 6), ("Swallow", "Space", 6), ("Firefly", "Charge", 6), ("Ram", "Mass", 4))]
HIVES = []
