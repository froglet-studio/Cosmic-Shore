"""An island in a lake on an island in a lake on an island.

A mountain blows its middle out and falls into the hole. Rain fills it. Then the fire comes back, because it was never really gone, and builds a smaller
mountain in the middle of the lake, and that one blows its middle out too. There is at least one place where this has been done four times over.
"""
import math

import numpy as np

import land
import world as W

KEY = "caldera"
SEED = 1423
NAME = "An Island in a Lake on an Island"
DESCRIPTION = "Five drowned volcanoes stand round the world, each a ring of cliffs with a still lake in it, and in the lake an island, and in the island a smaller lake. Come in over the rim or through the one gap where the sea got in, go round the island, and drop down the hole in the middle of everything."
ORIGIN = {
    "maker": "a colony that builds up its walls, eats out its own middle, and begins again inside",
    "today": "one mountain on fire (Eruption, Firefalls)",
    "needs": "a mountain when it is over, and full of water",
}
H = W.frame([0.63, 0.44, 0.64], [0.8, 0.2, -0.6])
G0 = 456.0
SPOTS = [W.unit(H @ d) for d in W.fibonacci(5)]


def axes(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 0.6 + 1.7 * k
    x = a * math.cos(t) + b * math.sin(t)
    return d, x, np.cross(d, x)


def at(k, r, e, h):
    """`r` out along the ball from the middle of a mountain, `h` above the sea."""
    d, x, y = axes(k)
    o = x * math.cos(e) + y * math.sin(e)
    return (d * math.cos(r / G0) + o * math.sin(r / G0)) * (G0 + h)


# how far out, how high, and what it is made of: outer shore, outside slope, rim, cliff, lake shore, island, its rim, and its own lake
RINGS = (
    ("slope", (322, 0), (292, 26), (262, 66), (238, 118), (222, 172)),
    ("cliff", (213, 178), (207, 120), (203, 62)),
    ("island", (112, 52), (96, 78), (78, 112), (62, 142)),
    ("crater", (55, 144), (47, 116), (40, 90)),
)


def gap(k, e, wide):
    return abs((e - 0.0 + math.pi) % math.tau - math.pi) < wide


def mountain(w, k):
    team = [W.TEAMS[(k + i) % 3] for i in range(3)]
    size = 1.17 + 0.05 * math.sin(2.2 * k)
    tall = (1.05, 0.85, 1.2, 0.9, 1.1)[k]
    bays = [(n, 1.7 * n + k, s) for n, s in ((3, 0.030), (5, 0.026), (8, 0.018), (13, 0.012))]

    def wob(e):
        return 1 + sum(s * math.cos(n * e + q) for n, q, s in bays)

    def crest(e):                                                # the rim is higher on one side, and notched
        return 1 + 0.20 * math.cos(e - 2.4) + 0.07 * math.sin(6 * e + k) + 0.04 * math.sin(11 * e)
    for name, *line in RINGS:
        w.part = name
        inner = name in ("island", "crater")
        for (r0, h0), (r1, h1) in zip(line, line[1:]):
            f0 = 1.0 if inner else crest(0)
            L = math.hypot(r1 - r0, (h1 - h0) * tall)
            m = max(1, round(L / 40))
            for q in range(m):
                f = (q + 0.5) / m
                r = (r0 + (r1 - r0) * f) * size
                n = max(6, round(math.tau * r / 33))
                for i in range(n):
                    e = math.tau * (i + 0.5) / n                 # ribs one above another: gullies, not bricks
                    if not inner and gap(k, e, 0.20):
                        continue
                    if inner and name == "crater" and gap(k, e - 2.6, 0.45) and h0 > 130:
                        continue
                    c = lambda z, e: at(k, (r0 + (r1 - r0) * z) * size * wob(e if not inner else 2 * e), e, (h0 + (h1 - h0) * z) * tall * (crest(e) if not inner else 1))
                    a, b = c(q / m, e), c((q + 1) / m, e)
                    u = b - a
                    s = c(f, e + 0.03) - c(f, e - 0.03)
                    N = W.unit(np.cross(s, u))
                    if N @ W.unit(a) < 0 and name in ("slope", "island"):
                        N = -N
                    h = (h0 + (h1 - h0) * f)
                    if name == "slope":
                        hue = team[0] if h > 118 or i % 7 == 3 else W.BLUE
                    elif name == "cliff":                        # layers of it, each an old eruption
                        hue = team[1] if h > 120 else W.BLUE
                    elif name == "island":
                        hue = team[2] if h > 88 else W.BLUE if i % 3 else team[2]
                    else:
                        hue = team[1]
                    low = np.linalg.norm(s) / 0.06 * math.tau / n
                    w.plate((a + b) / 2 + N * (3.5 if i % 2 else 0), N, W.unit(u), (low * 0.86, 10, np.linalg.norm(u) * 0.94), hue)
    # two lakes, lying quite flat, in rings that spread from the middle
    for name, r0, r1, h in (("lake", 124, 196, 50), ("pool", 8, 36, 88)):
        w.part = name
        rows = max(1, round((r1 - r0) / 26))
        for j in range(rows):
            r = r0 + (r1 - r0) * (j + 0.5) / rows
            n = max(4, round(math.tau * r / 29))
            for i in range(n):
                e = math.tau * (i + 0.5 * (j % 2)) / n
                p = at(k, r * size, e, h * tall)
                t = at(k, r * size, e + 0.05, h * tall) - at(k, r * size, e - 0.05, h * tall)
                w.plate(p, W.unit(p), W.unit(t), ((r1 - r0) / rows * 0.92, 5, math.tau * max(6, r - 11) * size / n * 0.95), (team[1] if j % 2 else W.BLUE) if name == "lake" else team[0])
    # where the sea got in: two bare shoulders, and the water going through
    w.part = "gate"
    for z in (1, -1):
        for j, h in enumerate((18, 52, 86, 120)):
            for i, r in enumerate((226, 258)):
                if i and j > 2:
                    continue
                e = z * 0.235
                p = at(k, r * size, e, h * tall)
                g = W.unit(at(k, r + 5, e, h) - at(k, r - 5, e, h))
                w.plate(p, np.cross(W.unit(p), g), W.unit(p), (29, 13, 32 * tall), team[0] if j == 3 else W.BLUE)
    w.part = "fall"
    P = [at(k, r, 0.0, h * tall) for r, h in ((200, 50), (226, 46), (252, 26), (290, 6), (320, -4))]
    P = W.resample(np.array(P), 26)
    for i in range(len(P) - 1):
        g = W.unit(P[i + 1] - P[i])
        up = W.unit(P[i])
        s = W.unit(np.cross(up, g))
        for z in (-1, 0, 1):
            w.plate((P[i] + P[i + 1]) / 2 + s * z * 23, np.cross(g, s), g, (20, 6, 24), team[1] if z == 0 else W.BLUE)
    # steam, going up out of the innermost hole in a slow twist
    w.part = "steam"
    d, x, y = axes(k)
    for z in range(3):
        pts = []
        for f in np.linspace(0, 1, 60):
            t = z * math.tau / 3 + 3.4 * f + k
            r = 22 + 66 * f ** 1.4
            pts.append(d * (G0 + 104 * tall + (1085 - G0 - 104 * tall) * f) + (x * math.cos(t) + y * math.sin(t)) * r)
        Q = W.resample(np.array(pts), 27)
        for i in range(len(Q) - 1):
            g = W.unit(Q[i + 1] - Q[i])
            o = Q[i] - d * (Q[i] @ d)
            o = W.unit(o - g * (o @ g))
            wide = 8 + 20 * i / len(Q)
            w.plate((Q[i] + Q[i + 1]) / 2, o, g, (wide, 4, 25), team[z] if i % 6 < 3 else W.BLUE)
    # a village on the rim, white boxes stepping down the cliff, and boats under it
    w.part = "house"
    for i in range(22):
        e = 2.4 + 0.052 * (i - 10.5) + 0.0
        for j in range(1 + (i * 7) % 3):
            r = (212 - 9 * j) * size * wob(e)
            p = at(k, r, e, (186 - 24 * j) * tall * crest(e) + 9)
            g = W.unit(at(k, r, e + 0.05, 0) - at(k, r, e - 0.05, 0))
            w.plate(p, W.unit(p), g, (13, 15 + (i * 5) % 9, 9), W.BLUE if (i + j) % 4 else team[2])
    w.part = "boat"
    for i in range(6):
        e = 1.0 + 0.95 * i
        p = at(k, (158 + 14 * (i % 2)) * size, e, 50 * tall + 9)
        up = W.unit(p)
        g = W.unit(at(k, 158, e + 0.05, 0) - at(k, 158, e - 0.05, 0))
        s = np.cross(up, g)
        for z in (1, -1):
            w.plate(p + s * z * 4.5, W.unit(s * z - up * 0.5), g, (8, 3, 27), team[2])
        w.plate(p + up * 24, s, up, (3, 3, 38), W.BLUE)
        w.plate(p + up * 26 - g * 9, s, W.unit(up + g * 0.35), (14, 3, 29), team[0])
    for i in range(9):
        e = 0.7 + i * 0.63
        p = at(k, 300 * size, e, 24)
        w.sow(p, W.unit(p), (W.CLIMB, W.BED, W.LEDGE)[i % 3])


def ground(w):
    """The sea, with the swell bending round every island as it does."""
    for i, d in enumerate(W.fibonacci(2250) @ H.T):
        k = int(np.argmax([s @ d for s in SPOTS]))
        q = math.acos(min(1, SPOTS[k] @ d)) * G0
        if q < 318:
            continue
        t = W.unit(np.cross(SPOTS[k], d))
        phase = q / 15.5 + 1.2 * math.sin(3 * math.atan2(d @ axes(k)[2], d @ axes(k)[1]))
        up = math.sin(phase)
        w.part = "sea"
        w.plate(d * (G0 - 16 + 5 * up), d, t, (25, 6, 29), W.TEAMS[(k + 1) % 3] if up > 0.72 else W.BLUE)
        if i % 31 == 0 and q > 385:
            w.sow(d * (G0 - 8), d, W.WATER)


def build(w):
    for k in range(5):
        mountain(w, k)
    ground(w)
    land.first(w, "boat", "house", "steam", "fall", "gate", "crater", "island", "cliff", "slope", "pool", "lake", "sea")


def by(k, r, e, h, look=(0, 0, 110), fov=82):
    p = at(k, r, e, h)
    return {"pos": p.tolist(), "target": at(k, *look).tolist(), "fov": fov, "up": W.unit(p).tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "over": by(0, 360, 0.7, 430, (0, 0, 60)),
    "gate": by(1, 450, 0.0, 110, (0, 0, 90), 84),
    "lake": by(2, 185, 0.9, 120, (60, 2.6, 130), 94),
    "down": by(3, 60, 0.5, 430, (0, 0, 60), 92),
    "village": by(4, 110, 2.0, 300, (245, 2.4, 190), 84),
}
PARTS = {"nucleus": "Volcano", "membrane": "Eitherendofit", "cytoplasm": ("Tropical", "streams"), "sky": "Donotlookround"}
FLORA = [
    {"species": "Lupin", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Lotus", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 6), ("Ram", "Mass", 4), ("Ray", "Time", 4), ("Firefly", "Charge", 5))]
HIVES = []
