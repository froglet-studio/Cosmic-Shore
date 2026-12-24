"""One centipede wound twice round the core, standing on a hundred and twenty legs, with her eggs held under her.

The legs arch down to the core on both sides, so the space beneath her is a colonnade two turns long: the line to fly.
Her stride runs down them as a wave. Halfway along she has curled her legs in round a clutch of eggs.
"""
import math

import numpy as np

import detail as D
import ground as G
import bodies as B
import world as W

KEY = "centipede"
SEED = 100
NAME = "Centipede"
DESCRIPTION = "A giant centipede circles the core twice on more than a hundred legs. Race the arcade beneath her from tail to head, weave round the eggs she guards, and mind the fangs at the end."
PARTS = {"nucleus": "Rootball", "membrane": "Roots", "cytoplasm": ("Burr", "layers"),
         "sky": "Starfield"}
ORIGIN = {
    "maker": "one living centipede, stopped to guard her eggs",
    "today": "a colony of members in a line follows its head (the serpent colonies); no creature lays or guards a clutch",
    "needs": "a long creature that walks on the core, and one that stops moving and curls round its young until they hatch",
}
AXIS = W.unit(np.array([0.30, 0.88, 0.36]))
_U, _V = W.tangent_pair(AXIS)
SEG, TURNS, NEST = 62, 2.15, 30


def back(t):
    """Her middle line, t from the tail (0) to the head (1)."""
    a = t * TURNS * math.tau
    lat = -0.98 + 1.92 * t + 0.10 * math.sin(3 * a + 0.5)
    r = 655 + 42 * math.sin(a * 2.0 + 1) + 70 * max(0, (t - 0.94) / 0.06) ** 1.5
    return (( _U * math.cos(a) + _V * math.sin(a)) * math.cos(lat) + AXIS * math.sin(lat)) * r


_dense = np.array([back(t) for t in np.linspace(0, 1, 1200)])
_line = W.resample(_dense, 20)
_cum = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_line, axis=0), axis=1))]


def frame_at(q):
    """Middle, way forward, up and right at a share q of her length."""
    s = q * _cum[-1]
    p = np.array([np.interp(s, _cum, _line[:, i]) for i in range(3)])
    b = np.array([np.interp(min(_cum[-1], s + 15), _cum, _line[:, i]) for i in range(3)])
    a = np.array([np.interp(max(0, s - 15), _cum, _line[:, i]) for i in range(3)])
    go = W.unit(b - a)
    up = W.unit(p)
    up = W.unit(up - go * float(up @ go))
    return p, go, up, np.cross(go, up)


def width(q):
    return float(np.interp(q, (0, .06, .3, .8, .95, 1), (44, 60, 80, 84, 72, 66)))


def body(w):
    L = _cum[-1] / SEG
    for k in range(SEG):
        q = (k + 0.5) / SEG
        big = k % 2
        half = width(q) * (1.0 if big else 0.90)
        own = k // 2 % 3
        w.part = "back"
        for row in range(3):                                     # each plate of armour is an arch that overlaps the next
            p, go, up, right = frame_at(q + (row - 1) * 0.30 / SEG)
            lift = 7 * (1 - row) + (5 if big else 0)
            for j in range(9):
                b = (j - 4) * 0.34
                o = up * math.cos(b) + right * math.sin(b)
                c = p + right * math.sin(b) * half * 1.02 + up * (math.cos(b) * half * 0.52 + lift)
                dom = W.BLUE if row == 0 or (j == 4 and big) else W.TEAMS[own] if abs(j - 4) < 3 else W.TEAMS[(own + 1) % 3]
                w.plate(c, up * math.cos(b) * 1.4 + right * math.sin(b), go - o * 0.10, (half * 0.31, 5, L * 0.29), dom)
        p, go, up, right = frame_at(q)
        w.part = "belly"
        for j in range(5):
            w.plate(p + right * (j - 2) * half * 0.36 - up * (16 - 3 * abs(j - 2)), up, go, (half * 0.32, 4, L * 0.70), W.TEAMS[(own + 2) % 3] if j % 2 else W.BLUE)
        w.part = "spine"
        for m in (-1, 1):
            w.plate(p + right * m * half * 1.12 + up * 12 - go * L * 0.25, up, right * m - go * 1.1, (9, 5, 40), W.BLUE)
        if k % 5 == 2 and 3 < k < SEG - 4:
            w.sow(p + up * (half * 0.52 + 16), up, W.LEDGE)
        if k % 5 == 0 and k:
            w.sow(p - up * 26, -up, W.WATER)


def leg(w, k, m):
    q = (k + 0.5) / SEG
    p, go, up, right = frame_at(q)
    half, own = width(q), W.TEAMS[(k // 2 + (1 if m > 0 else 0)) % 3]
    out = right * m
    beat = math.sin(k * 0.62 + (0 if m > 0 else math.pi))
    curl = math.exp(-((k - NEST) / 3.4) ** 2)
    hip = p + out * half * 0.92 - up * 6
    knee = p + out * (half + 118 - 40 * curl) + up * (62 - 90 * curl) + go * beat * 22
    shin = W.unit(p + out * (half + 185 - 120 * curl) + go * beat * 70) * (545 - 10 * curl)
    foot = W.unit(p + out * (half + 150 - 170 * curl) + go * beat * 92) * 432
    line = G.smooth(np.array([hip, knee, shin, foot]), 30)
    w.part = "leg"
    w.rod(line, 17, 13, 31, lambda i, n: W.BLUE if i in (n // 3, 2 * n // 3) else own, normal=lambda c: np.cross(c - p, go), taper=lambda t: 1.25 - 0.8 * t)
    for j, t in ((9, 0.8), (19, 0.6)):
        c, d = line[j], W.unit(line[j + 1] - line[j])
        w.plate(c + out * 12, go, d + out * 0.9, (5, 4, 30 * t), W.BLUE)


def head(w):
    p, go, up, right = frame_at(1.0)
    p = p + go * 52
    w.part = "head"
    for i in range(7):                                           # a round shield, plated in rings
        r = 14 + 13 * i
        n = max(5, int(r * 0.42))
        for k in range(n):
            a = (k + 0.5 * (i % 2)) * math.tau / n
            x, y = math.cos(a) * r, math.sin(a) * r
            w.plate(p + go * x * 0.95 + right * y + up * (42 - (r / 92) ** 2 * 38), up + (go * x + right * y) / 120, go * -math.sin(a) + right * math.cos(a), (12, 5, math.tau * r / n * 0.84), W.BLUE if i == 6 else W.TEAMS[(i // 2) % 3])
    for m in (-1, 1):
        for k in range(12):                                      # a patch of single eyes on each side
            e = p + go * (38 + 9 * (k % 4)) + right * m * (62 - 3 * (k % 4) + 6 * (k // 4)) + up * (24 + 10 * (k // 4))
            w.add(e, W.frame(right * m + up * 0.5, go), (8, 8, 8), W.BLUE if k % 2 else W.TEAMS[k % 3])
        w.part = "fang"
        f = [p + right * m * 78 - up * 18 - go * 30, p + right * m * 122 - up * 30 + go * 48, p + right * m * 88 - up * 42 + go * 118, p + right * m * 24 - up * 48 + go * 140]
        w.rod(G.smooth(np.array(f[:3]), 14), 34, 26, 23, W.TEAMS[0 if m > 0 else 1], normal=up, taper=lambda t: 1.1 - 0.4 * t)
        w.rod(G.smooth(np.array(f[1:]), 14)[7:], 17, 13, 17, W.TEAMS[2], W.DANGER, normal=up, taper=lambda t: 1.1 - 0.7 * t)
        w.part = "feeler"
        pts = [p + go * 82 + right * m * 28 + up * 16]
        for i in range(34):
            t = i / 33
            d = go * (1 - 1.05 * t) + right * m * (0.75 + 0.5 * math.sin(3 * t)) + up * (0.42 - 0.8 * t)
            pts.append(pts[-1] + W.unit(d) * 16)
        for i, c in enumerate(pts[1:]):
            d = W.unit(pts[i + 1] - pts[i])
            w.add(c, W.frame(d, up), (12 - 0.22 * i, 12 - 0.22 * i, 12), W.TEAMS[i // 3 % 3] if i % 3 else W.BLUE)
        w.part = "tail"                                          # her last legs trail like a second pair of feelers
        t0, g0, u0, r0 = frame_at(0.0)
        w.rod(G.smooth(np.array([t0 + r0 * m * 30, t0 - g0 * 110 + r0 * m * 95 + u0 * 34, t0 - g0 * 230 + r0 * m * 120 - u0 * 8, t0 - g0 * 330 + r0 * m * 80 - u0 * 60]), 30), 20, 15, 28, lambda i, n: W.BLUE if i % 4 == 3 else W.TEAMS[(i // 4 + (m > 0)) % 3], normal=u0, taper=lambda t: 1.2 - 0.8 * t)
        w.part = "head"


def eggs(w):
    w.part = "egg"
    p, go, up, right = frame_at((NEST + 0.5) / SEG)
    d = W.unit(p)
    k = 0
    for layer, (n, ring) in enumerate(((1, 0), (6, 60), (11, 116), (4, 34), (7, 88), (1, 0))):
        z = 456 + 40 * (0 if layer < 3 else 1 if layer < 5 else 2)
        for i in range(n):
            a = (i + 0.5 * layer) * math.tau / n
            c = d * z + (go * math.cos(a) * 1.25 + right * math.sin(a) * 0.9) * ring
            if np.linalg.norm(c) < 448:
                c = W.unit(c) * 448
            for j, th in enumerate((0.45, 1.1, 1.75, 2.4)):
                m = (5, 8, 8, 5)[j]
                for q in range(m):
                    b = (q + 0.5 * (j % 2)) * math.tau / m
                    x, y = W.tangent_pair(W.unit(c))
                    o = W.unit(c) * math.cos(th) + (x * math.cos(b) + y * math.sin(b)) * math.sin(th)
                    w.plate(c + o * 24, o, np.cross(W.unit(c), o), (15, 3, 24 * math.tau * math.sin(th) / m * 0.8), W.TEAMS[k % 3] if j else W.BLUE)
            k += 1


def tracks(w):
    """What her feet have done to the core: comma-shaped scratches, two rows for each time she has passed."""
    w.part = "track"
    for k in range(0, 2 * SEG):
        q = (k + 0.5) / (2 * SEG)
        p, go, up, right = frame_at(q)
        for m in (-1, 1):
            for j in range(3):
                e = p + right * m * (110 + 50 * j + 12 * math.sin(k * 0.8)) + go * (j * 14)
                n = W.unit(e)
                w.plate(n * 434, n, go * m * (0.5 + 0.3 * j) + right * (1 - 0.3 * j), (7, 4, 30 - 5 * j), W.TEAMS[(k // 6 + j) % 3] if j else W.BLUE)
        if k % 3 == 0:
            for m in (-1, 1):
                n = W.unit(p + right * m * 300)
                w.sow(n * 424, n, (W.BED, W.CLIMB, W.BASKET)[k // 3 % 3])


def litter(w):
    """Dead leaves settling round her: she lives under them."""
    w.part = "leaf"
    rng = np.random.default_rng(SEED)
    mid = _line[::6]
    k = 0
    for d in W.fibonacci(150):
        c = d * rng.uniform(800, 1070)
        if np.linalg.norm(mid - c, axis=1).min() < 190:
            continue
        n = W.unit(d + rng.normal(size=3) * 0.45)
        go = W.unit(np.cross(n, rng.normal(size=3)))
        side = np.cross(n, go)
        size, curl = rng.uniform(0.8, 1.35), rng.uniform(0.3, 0.9)
        for j in range(6):
            x = (j - 2.5) * 22 * size
            half = 40 * size * math.sin(math.pi * (0.14 + 0.78 * j / 5)) ** 0.8
            p = c + go * x + n * curl * 24 * size * ((j - 2.5) / 2.5) ** 2
            w.plate(p, side, go, (6, 5, 20 * size), W.BLUE)
            for m in (-1, 1):
                if rng.random() < 0.07:                          # a hole something has eaten
                    continue
                w.plate(p + side * m * (half * 0.5 + 4) + n * curl * half * 0.35, n - side * m * curl, side * m + go * 0.35, (18 * size, 3, half * 0.95), W.TEAMS[(k + (j > 2)) % 3])
        w.plate(c - go * 78 * size + n * curl * 34 * size, side, go - n * 0.4, (5, 5, 40 * size), W.BLUE)
        k += 1


def build(w):
    litter(w)
    head(w)
    eggs(w)
    body(w)
    for k in range(1, SEG):
        for m in (-1, 1):
            leg(w, k, m)
    tracks(w)
    a, b, c = W.TEAMS
    D.paint(w, back=b, belly=b, leg=lambda at, _i: c if np.linalg.norm(at) > 600 else W.BLUE, leaf=a, track=a, head=c, tail=c, feeler=c)      # pale from the knee down
    B.first(w, "spine")


def under(q, ahead, drop, fov, side=0.0):
    a, b = frame_at(q), frame_at(q + ahead)
    return {"pos": (a[0] - a[2] * drop + a[3] * side).tolist(), "target": (b[0] - b[2] * drop * 0.8).tolist(), "fov": fov}


_h = frame_at(1.0)
SHOTS = {
    "whole": {"azimuth": 40, "elevation": 22, "radius": 900, "distance": 0.96, "centreOrigin": True, "fov": 48},
    "arcade": under(0.30, 0.05, 110, 86, 30),
    "head": {"pos": (_h[0] + _h[1] * 430 + _h[2] * 150 + _h[3] * 190).tolist(), "target": (_h[0] - _h[1] * 40).tolist(), "fov": 62},
    "eggs": under((NEST - 4) / SEG, 0.07, 95, 84, 95),
}
FLORA = [
    {"species": "Fiddlehead", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.1},
    {"species": "Morel", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.0},
    {"species": "GlacierMouse", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 1.0},
    {"species": "Earthstar", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.9},
    {"species": "LanternCap", "element": "Mass", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.8},
    {"species": "StarMoss", "element": "Space", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.6},
    {"species": "BeardLichen", "element": "Mass", "count": 6, "cap": 8, "sites": W.WATER, "scale": 0.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Centipede", "Charge"), ("Centipede", "Mass"), ("Spore", "Time"), ("Weaver", "Time"), ("Rootvole", "Mass"), ("Wisp", "Space"))]
HIVES = []
