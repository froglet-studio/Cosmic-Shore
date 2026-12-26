"""A pangolin curled once and a third round the core, asleep on top of the ants it came for.

Every scale is a real overlapping blade, rooted under the row before it. Along the middle of the back they are raised,
high enough to fly beneath. A pup rides on the tail, and the long tongue lies unrolled across the core among the ants.
"""
import math

import numpy as np

import bodies as B
import room
import detail as D
import world as W

KEY = "pangolin"
SEED = 67
NAME = "Pangolin"
DESCRIPTION = "A great scaled sleeper has curled up round the core. Race along its back, duck under the raised scales, then drop into the warm hollow by its belly where the ants run. Its claws hurt."
PARTS = {"nucleus": "DesertRose", "membrane": "Scales", "cytoplasm": ("Drought", "layers"),
         "sky": "Marbling"}
ORIGIN = {
    "maker": "a living pangolin, curled round the one warm thing it found",
    "today": "a colony circles a cell on its own path (ECOSYSTEM 71), and never settles",
    "needs": "a giant that curls round the core and sleeps, lifts its scales when a vessel comes close, and wakes to feed on ants",
}
UP = W.unit(np.array([-0.18, 0.95, -0.26]))
_F, _S = W.tangent_pair(UP)
TURN = 1.32 * math.tau


def spine(s):
    """Head low, tail high: the coil climbs from one side of the core to the other."""
    a, lat = TURN * s, math.radians(-34 + 76 * (s * s * (3 - 2 * s)) + 5 * math.sin(9 * s))
    r = 862 - 62 * max(0, math.sin(math.pi * min(1, s / 0.8)))  - 40 * max(0, 1 - abs(s - 0.78) / 0.22)
    return (_F * math.cos(a) * math.cos(lat) + _S * math.sin(a) * math.cos(lat) + UP * math.sin(lat)) * r


def girth(s):
    return float(np.interp(s, (0, 0.03, 0.08, 0.12, 0.17, 0.27, 0.42, 0.54, 0.66, 0.84, 0.96, 1), (22, 48, 112, 122, 160, 218, 238, 205, 158, 116, 60, 14)))


def pup(s):
    """The pup lies along the root of the tail, holding on, its head toward its mother's."""
    m = 0.70 + 0.150 * s
    c, t, o, b = frame(spine, m)
    return c + o * (girth(m) + 88 + 10 * math.sin(3 * s)) + b * 34 * math.sin(5.5 * s)


def pup_girth(s):
    return girth(s) * 0.31


def frame(path, s):
    c, t = path(s), W.unit(path(min(1, s + 0.004)) - path(max(0, s - 0.004)))
    o = W.unit(c - t * np.dot(c, t))
    return c, t, o, np.cross(t, o)


def skin(path, wide, s, f, out=0.0):
    c, t, o, b = frame(path, s)
    r = wide(s) + out
    flat = 1 + 0.35 * min(1, max(0, (s - 0.62) / 0.15))          # the tail is broad and flat
    return c + o * r * math.cos(f) / flat ** 0.5 + b * r * math.sin(f) * flat ** 0.5


def bristle(s, f):
    """How far a scale is raised. The middle of the back is lifted in one long wave."""
    return max(0, math.sin(math.pi * (s - 0.24) / 0.34)) ** 1.4 * max(0, math.cos(f * 0.8)) if 0.24 < s < 0.58 else 0.0


def scales(w, path, wide, length, size, first, detail, lifted):
    rows = int(length * (1 - first) / (0.60 * size))
    for i in range(rows):
        s = first + (0.985 - first) * (i + 0.5) / rows
        near = size * (0.40 + 0.60 * min(1, wide(s) / wide(0.4)))
        n = max(3, int(round(4.5 * wide(s) / (0.80 * near))))
        for j in range(n):
            f = ((j + 0.5 * (1 + (i % 2) * 0.9)) / n - 0.5) * 4.5
            if abs(f) > 2.3:
                continue
            raised = bristle(s, f) if lifted else 0.0
            c, t, o, b = frame(path, s)
            root = skin(path, wide, s, f, 5)
            up = W.unit(o * math.cos(f) + b * math.sin(f))
            side = np.cross(t, up)
            a = 0.25 + 0.44 * raised
            along, lift = W.unit(t * math.cos(a) + up * math.sin(a)), W.unit(up * math.cos(a) - t * math.sin(a))
            long, half = near * (1.34 + 0.16 * raised), near * 0.50
            dom = W.TEAMS[2 if abs(f) < 1.0 else 1 if abs(f) < 1.85 else 0] if detail else W.TEAMS[(i // 2) % 3]
            nu = 5 if detail else 2
            for u in range(nu):
                x = (u + 0.5) / nu
                full = half * (1 - x ** 2.2) ** 0.72
                m = (3, 3, 3, 2, 1)[u] if detail else (2, 1)[u]
                for k in range(m):
                    q = (k + 0.5) / m * 2 - 1
                    p = root + along * long * x + side * q * full + lift * (near * 0.17 * (1 - q * q) + near * 0.10 * x * x)
                    w.plate(p, lift + side * q * 0.45, along, (2 * full / m * 0.92, 6 if detail else 4, long / nu * 0.93),
                            W.BLUE if u == nu - 1 or (detail and u == nu - 2) else dom)
            if detail and raised > 0.45 and (i + j) % 4 == 0:
                w.sow(root + up * 10 + t * 30, up, W.BASKET)
            elif detail and raised == 0 and (i * 7 + j) % 17 == 0:
                w.sow(root + along * long * 0.6 + lift * near * 0.32, lift, (W.LEDGE, W.CLIMB)[i % 2])


def belly(w):
    w.part = "belly"                                             # soft folds, and a fringe of coarse hair where the scales stop
    for i in range(110):
        s = 0.10 + 0.88 * (i + 0.5) / 110
        n = max(3, int(wide_belly(s) / 40))
        for j in range(n):
            f = math.pi + ((j + 0.5) / n - 0.5) * 1.72
            c, t, o, b = frame(spine, s)
            up = o * math.cos(f) + b * math.sin(f)
            w.plate(skin(spine, girth, s, f, 4 * math.sin(i * 1.3)), up, t, (wide_belly(s) / n * 0.86, 5, 48), W.TEAMS[(i // 6 + (j % 3 == 1)) % 3] if i % 6 else W.BLUE)
    c, t, o, b = frame(spine, 1)                                 # the last scale closes the tail
    for k in range(7):
        a = k * math.tau / 7
        v = o * math.cos(a) + b * math.sin(a)
        w.plate(c + v * 15 + t * 20, v + t * 0.5, t - v * 0.45, (17, 6, 60), W.BLUE if k % 3 == 0 else W.TEAMS[k % 3])
    w.part = "hair"
    for i in range(150):
        s = 0.14 + 0.80 * (i + 0.5) / 150
        for m in (-1, 1):
            f = m * 2.32
            c, t, o, b = frame(spine, s)
            up = o * math.cos(f) + b * math.sin(f)
            p = skin(spine, girth, s, f, 4)
            w.plate(p + up * 26 - t * 6, np.cross(up, t), W.unit(up + t * 0.5 * math.sin(i * 2.1)), (6, 5, 48), W.TEAMS[(i // 5 + m) % 3])


def wide_belly(s):
    return 1.72 * girth(s)


def limbs(w):
    """Four arms folded inward, each with the long digging claws laid along the core."""
    for s, m in ((0.215, -1), (0.225, 1), (0.545, -1), (0.555, 1)):
        c, t, o, b = frame(spine, s)
        a = skin(spine, girth, s, m * 2.05, -10)
        d = W.unit(a + b * m * 60)
        P = [a, a + b * m * 95 - o * 20, d * 640 + b * m * 130 - t * 70, d * 520 + b * m * 70 - t * 190]
        P = [np.array(p) for p in P]
        Q = [(1 - x) ** 3 * P[0] + 3 * x * (1 - x) ** 2 * P[1] + 3 * x * x * (1 - x) * P[2] + x ** 3 * P[3] for x in np.linspace(0, 1, 13)]
        w.part = "arm"
        for k in range(12):
            p, g = (Q[k] + Q[k + 1]) / 2, W.unit(Q[k + 1] - Q[k])
            e1, e2 = W.tangent_pair(g)
            r = 52 - 1.7 * k
            for q in range(7):
                v = e1 * math.cos(q * math.tau / 7 + k * 0.45) + e2 * math.sin(q * math.tau / 7 + k * 0.45)
                w.plate(p + v * r, v + g * 0.28, g, (r * 0.80, 6, 40), W.BLUE if (k + q) % 5 == 0 else W.TEAMS[(k // 3 + (m > 0)) % 3])
        w.part = "claw"
        end = Q[-1]
        side = W.unit(np.cross(end, t))
        for q in range(5):
            lo = 1 - 0.16 * abs(q - 2)
            C = [end + side * (q - 2) * 21 - t * 150 * lo * x - W.unit(end) * (62 * x * x) + W.unit(end) * 26 * math.sin(math.pi * x) for x in np.linspace(0, 1, 8)]
            w.rod(C, 15, 13, 24, W.BLUE if q % 2 else W.TEAMS[(q // 2 + (m > 0)) % 3], kind=W.DANGER, normal=lambda p: p)


def head(w):
    w.part = "face"                                              # a long bare snout, small eyes, folded ears
    for i in range(20):
        s = 0.002 + 0.10 * (i + 0.5) / 20
        n = max(5, int(math.tau * girth(s) / 34))
        for j in range(n):
            f = (j + 0.5 * (i % 2)) * math.tau / n
            c, t, o, b = frame(spine, s)
            up = o * math.cos(f) + b * math.sin(f)
            w.plate(skin(spine, girth, s, f), up, t, (math.tau * girth(s) / n * 0.86, 6, 33), W.BLUE if i in (0, 1, 13) else W.TEAMS[(i // 4 + (abs(math.sin(f)) > 0.7)) % 3])
    for m in (-1, 1):
        c, t, o, b = frame(spine, 0.066)
        up = W.unit(o * math.cos(1.0) + b * m * math.sin(1.0))
        p = skin(spine, girth, 0.066, m * 1.0, 8)
        w.part = "eye"
        w.ring(p, up, 25, 10, 10, 9, W.TEAMS[1 + (m > 0)], face="axis")
        w.add(p + up * 10, W.frame(up, t), (24, 24, 16), W.BLUE)
        w.part = "ear"
        c, t, o, b = frame(spine, 0.112)
        up = W.unit(o * math.cos(1.25) + b * m * math.sin(1.25))
        p = skin(spine, girth, 0.112, m * 1.25, 10)
        for k in range(9):
            a = (k - 4) * 0.36
            w.plate(p + up * 42 * math.cos(a) + t * 42 * math.sin(a) + up * 14, b * m, up * math.cos(a) + t * math.sin(a), (17, 6, 52), W.TEAMS[k % 3])


def supper(w):
    """The tongue, unrolled one and a half times round the core, and the ants that have not noticed."""
    tip = spine(0)
    d0 = W.unit(tip)
    a0 = math.atan2(np.dot(d0, _S), np.dot(d0, _F))
    P = [tip] + [W.unit(tip) * (np.linalg.norm(tip) * (1 - x) + 470 * x) + np.cross(d0, UP) * 90 * math.sin(math.pi * x) for x in np.linspace(0.08, 1, 14)]
    lat0 = math.asin(np.dot(d0, UP))
    for t in np.linspace(0.01, 1, 130):
        lat, a = lat0 + 1.75 * t ** 1.2 + 0.10 * math.sin(26 * t), a0 - 8.6 * t
        P.append((_F * math.cos(a) * math.cos(lat) + _S * math.sin(a) * math.cos(lat) + UP * math.sin(lat)) * (452 + 9 * math.sin(33 * t)))
    w.part = "tongue"
    w.rod(P, 24, 8, 30, lambda i, n: W.BLUE if i % 5 == 4 else W.TEAMS[(i // 15) % 3], normal=lambda p: p)
    w.part = "mound"                                             # anthills: a ring of pellets round every door
    doors = W.fibonacci(46)
    for k, d in enumerate(doors):
        e1, e2 = W.tangent_pair(d)
        big = 1 + 0.55 * ((k * 7) % 5) / 4
        for q in range(3):
            n = 6 + 3 * q
            for j in range(n):
                a = (j + 0.5 * (q % 2)) * math.tau / n + k
                v = e1 * math.cos(a) + e2 * math.sin(a)
                rr = (18 + 17 * q) * big
                w.plate(W.unit(d * 440 + v * rr) * (452 - 8 * q), d * 0.8 + v * 0.7, np.cross(d, v), (13 * big, 9, 15 * big), W.BLUE if q == 0 else W.TEAMS[(k + q) % 3])
        w.sow(d * 440, d, (W.BED, W.CLIMB)[k % 2])
    w.part = "ant"
    for k in range(46):                                          # files of them, from door to door
        d = doors[k]
        e = min((x for i, x in enumerate(doors) if i != k and (i - k) % 3 == 0), key=lambda x: np.linalg.norm(x - d))
        for j in range(3):
            p = W.unit(d + (e - d) * (0.27 + 0.23 * j))
            go = W.unit((e - d) - p * np.dot(e - d, p))
            for x, sz in ((-9, 9), (0, 6), (8, 8)):
                w.plate(p * 447 + go * x, p, go, (sz, 7, sz + 2), W.TEAMS[(k // 3) % 3])


def breath(w):
    """Loose hairs and down turning slowly over its back."""
    w.part = "down"
    rng = np.random.default_rng(SEED)
    for k in range(230):
        t = (k + 0.5) / 230
        a, lat = 3.2 * math.tau * t, math.radians(-62 + 130 * t)
        r = 700 + 330 * (0.5 + 0.5 * math.sin(2.6 * a))
        p = (_F * math.cos(a) * math.cos(lat) + _S * math.sin(a) * math.cos(lat) + UP * math.sin(lat)) * r + rng.normal(0, 26, 3)
        s = np.array([np.linalg.norm(p - x) - g for x, g in CLEAR]).min()
        if s < 60 or not 480 < np.linalg.norm(p) < 1140:
            continue
        w.plate(p, rng.normal(size=3), rng.normal(size=3), (6, 5, 30), W.TEAMS[(k // 12) % 3])
        if k % 16 == 0:
            w.sow(p, W.unit(p), W.WATER)


CLEAR = [(spine(s), girth(s) * 1.25) for s in np.linspace(0, 1, 60)]


def build(w):
    w.part = "scale"
    scales(w, spine, girth, 7100, 205, 0.105, True, True)
    w.part = "pup"
    scales(w, pup, pup_girth, 1000, 44, 0.06, False, False)
    belly(w)
    limbs(w)
    head(w)
    supper(w)
    breath(w)
    B.first(w, "eye", "ear")
    room.open_starts(w)                                          # a few small windows, so every pilot starts in clear air
    B.plots(w, W.LEDGE, 6, ('scale',), apart=95)
    A = W.TEAMS[0]
    D.paint(w, belly=A, arm=A, face=A, mound=A, hair=W.TEAMS[1], tongue=W.TEAMS[1], pup=W.TEAMS[2])


def _at(s, f, out):
    return skin(spine, girth, s, f, out)


SHOTS = {
    "whole": {"pos": (-_F * 1750 + _S * 700 + UP * 1050).tolist(), "target": [0, 0, 0], "fov": 56},
    "back": {"pos": _at(0.52, 0.5, 210).tolist(), "target": _at(0.36, 0.1, 40).tolist(), "fov": 84},
    "belly": {"pos": (W.unit(_at(0.36, 2.9, 90)) * 540).tolist(), "target": _at(0.52, 2.8, 40).tolist(), "fov": 95},
    "face": {"pos": (_at(0.03, 0.5, 420)).tolist(), "target": _at(0.07, 0.4, 0).tolist(), "fov": 74},
}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "MossCampion", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Thistledown", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.7},
    {"species": "MapLichen", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
    {"species": "BeardLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Manis", "Mass"), ("Manis", "Space"), ("Beetle", "Time"), ("Weaver", "Space"), ("Wisp", "Charge"), ("Dragonfly", "Time"), ("Spore", "Mass"))]
HIVES = []
