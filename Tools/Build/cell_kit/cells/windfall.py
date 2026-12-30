"""It let go in the night, all at once, the way they do.

Everybody eats the outside and throws the core away. The core is the only part the tree cared about.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "windfall"
SEED = 1319
NAME = "The Windfall"
DESCRIPTION = "One apple in the long grass, and the core is the core. Somebody has taken a bite, the wasps have made it a doorway, and a grub has bored a road right through. Take the grub's road in, round the five rooms where the pips are, and come out by the bite. In spring there will be a tree here, and nobody will know who planted it."
ORIGIN = {
    "maker": "an old tree, a high wind, and whoever took one bite",
    "today": "a flora's seed is a thing it drops, with nothing round it",
    "needs": "a flora that wraps its seed in something worth stealing, and a fauna that carries it off",
}
U = W.unit(np.array([0.34, 0.93, 0.14]))
G = W.unit(np.array([-0.25, 0.0, 0.97]) - U * (np.array([-0.25, 0.0, 0.97]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def out(a):
    return G * math.cos(a) + S * math.sin(a)


def skin(a, t, r=0.0):
    """t 0 at the blossom end, 1 at the stalk: an apple, dimpled at both ends, with five shoulders."""
    b = math.pi * t
    k = (770 + r) * math.sin(b) ** 0.82 * (1 + 0.035 * math.cos(5 * a) * (0.3 + 0.7 * abs(math.cos(b)))) * (1 + 0.05 * (t - 0.5))
    v = -(690 + r) * math.cos(b) * (1 - 0.42 * math.exp(-(math.sin(b) / 0.42) ** 2))
    return out(a) * max(12.0, k) + U * v


BITE = [(0.05, 0.60, 0.34), (0.42, 0.52, 0.30), (-0.30, 0.50, 0.28)]


def bitten(a, t):
    p = skin(a, t)
    for b, c, r in BITE:
        if np.linalg.norm(p - skin(b, c, 40)) < 880 * r:
            return True
    return False


def road(t):
    """The grub's way through: in at one cheek, round the core, out at the other."""
    a = 2.0 + 2.55 * t
    r = 900 - 330 * math.sin(math.pi * t) ** 0.6
    return out(a) * r + U * (-150 + 330 * t + 60 * math.sin(6 * t))


def build(w):
    leafy, red, flesh = W.TEAMS
    n = 52
    an = [i * math.tau / n for i in range(n + 1)]
    ts = np.linspace(0.05, 0.955, 31)
    ends = [road(0.06), road(0.94)]

    def cut(i, j):
        a, t = (an[i] + an[i + 1]) / 2, (ts[j] + ts[j + 1]) / 2
        p = skin(a, t)
        return bitten(a, t) or any(np.linalg.norm(p - e) < 150 for e in ends)

    def paint(i, j):                                            # red where the sun was, streaked into green
        a, t = (an[i] + an[i + 1]) / 2, (ts[j] + ts[j + 1]) / 2
        sun = math.cos(a - 1.0) + 1.1 * (t - 0.45) + 0.35 * math.sin(i * 2.4)
        return red if sun > -0.35 else leafy
    w.part = "skin"
    T.sheet(w, skin, an, ts, paint, thick=12, skip=cut, fill=0.95)
    w.part = "flesh"                                            # the walls of the bite: toothmarks, row on row
    for b, c, r in BITE:
        c0 = skin(b, c, 40)
        R = 880 * r
        for q, d in enumerate(W.fibonacci(260)):
            p = c0 + d * R
            x = p - U * (p @ U)
            a = math.atan2(x @ S, x @ G)
            v = p @ U
            out_r = np.linalg.norm(skin(a, min(0.95, max(0.05, math.acos(max(-1, min(1, -v / 690))) / math.pi)), 0))
            if np.linalg.norm(p) > out_r - 26 or np.linalg.norm(p) < 610 or any(np.linalg.norm(p - skin(b2, c2, 40)) < 880 * r2 - 5 for b2, c2, r2 in BITE):
                continue
            w.plate(p, d, np.cross(d, U) if abs(d @ U) < 0.9 else S, (52, 13, 62), flesh)
    w.part = "road"                                             # crumbs packed round the grub's tunnel
    path = [road(t) for t in np.linspace(0.05, 0.95, 60)]
    T.stem(w, path, lambda t: 108 + 10 * math.sin(30 * t), 13, 54, lambda k, i: flesh if (k + i) % 3 else red, thick=13, fill=0.92, skip=lambda t, a, k, i: (k * 5 + i * 3) % 17 == 0 or 0.40 < t < 0.60 and i in (0, 1, 2, 3))
    w.part = "grub"
    q = np.array(W.resample([road(t) for t in np.linspace(0.70, 0.86, 30)], 34))
    for k in range(len(q) - 1):
        d = W.unit(q[k + 1] - q[k])
        T.turned(w, (q[k] + q[k + 1]) / 2, d, lambda v: (50 * math.sin(math.pi * (0.25 + 0.50 * v)) * (0.8 + 0.2 * math.sin(math.pi * (k + 0.5) / len(q))), -14 + 28 * v), 9, 2, leafy if k < len(q) - 2 else red, thick=9)
    # the five rooms, standing round the core, each with two pips
    for k in range(5):
        a = k * math.tau / 5 + 0.63
        o, x = out(a), np.cross(U, out(a))
        w.part = "room"
        for z in (-1, 1):
            f = lambda u, v, z=z: o * (438 + 168 * u) + U * (330 * (2 * v - 1) * (1 - 0.55 * u)) + x * z * 88 * math.sin(math.pi * min(1, 0.06 + 0.94 * v)) ** 0.8 * (1 - u ** 2)
            T.sheet(w, f, np.linspace(0, 0.97, 4), np.linspace(0, 1, 12), flesh, thick=10, skip=lambda i, j: (i * 3 + j) % 6 == 0 or np.linalg.norm(f((i + 0.5) / 3, (j + 0.5) / 11)) > 690)
        w.part = "pip"
        for z in (-1, 1):
            c = o * 492 + U * (z * 96) + x * 14 * z
            T.turned(w, c, W.unit(U * z + o * 0.25), lambda v: (44 * math.sin(math.pi * (0.06 + 0.90 * v ** 1.3)) ** 0.8, -76 + 160 * v), 9, 7, red, thick=11)
    # stalk, one leaf, and what is left of the flower
    w.part = "stalk"
    f = lambda t: U * (400 + 560 * t) + S * 150 * t * t + G * 40 * math.sin(3 * t)
    pts = [p for p in (f(t) for t in np.linspace(0, 1, 30)) if 440 < np.linalg.norm(p) < 1120]
    w.rod(W.resample(pts, 44), 48, 48, 44, flesh, taper=lambda t: 1.1 - 0.35 * t + 0.6 * max(0, t - 0.85) / 0.15)
    w.part = "leaf"
    c = f(0.62)
    d = W.unit(-S * 0.9 + G * 0.35 + U * 0.12)
    nn = W.unit(U - d * (U @ d))
    x = np.cross(nn, d)
    lf = lambda u, v: (lambda p: p * min(1, 1140 / np.linalg.norm(p)))(c + d * (40 + 620 * v) + x * u * 185 * math.sin(math.pi * min(1, 0.05 + 0.93 * v)) ** 0.75 + nn * (50 * u * u + 40 * math.sin(3 * v) - 190 * v * v))
    T.sheet(w, lf, np.linspace(-1, 1, 9), np.linspace(0, 1, 15), leafy, thick=14, skip=lambda i, j: (i, j) in ((1, 8), (2, 8), (6, 5)))
    w.part = "calyx"
    for k in range(5):
        o = out(k * math.tau / 5 + 0.3)
        e = W.unit(-U + o * 0.75)
        T.leaf(w, -U * 455 + o * 36, e, W.unit(o + U * 0.7), 150, 74, leafy, fold=0.3, thick=13)
    # the long grass it came down in, and the wasps
    w.part = "grass"
    for k in range(120):
        a = k * W.GOLDEN
        r = 330 + 620 * math.sqrt((k + 0.5) / 120)
        foot = out(a) * r - U * math.sqrt(max(0, 1120 ** 2 - r * r)) * 0.94
        H = 520 + 260 * math.sin(k * 2.3)
        o = W.unit(out(a) + np.cross(U, out(a)) * 0.6 * math.sin(k * 1.1))
        g = lambda t: foot + U * H * (t - 0.25 * t * t) + o * 200 * t ** 2.2
        pts = []
        for p in (g(t) for t in np.linspace(0, 1, 10)):
            s2 = p - U * (p @ U)
            if np.linalg.norm(p) > 1150 or (np.linalg.norm(s2) / 810) ** 2 + ((p @ U) / 680) ** 2 < 1:
                break
            pts.append(p)
        if len(pts) > 2:
            w.rod(pts, 30, 10, H / 9, leafy, normal=lambda p: o, taper=lambda t: 1.2 - 0.85 * t)
        if k % 5 == 0:
            w.sow(foot * 0.985, U, W.BED)
    w.part = "wasp"
    for k in range(7):
        c = skin(0.05 + 0.75 * math.sin(k * 1.9), 0.55 + 0.20 * math.sin(k * 2.7), 150 + 40 * (k % 3))
        if any(np.linalg.norm(c - np.array(s["pos"])) < 230 for s in SHOTS.values()):
            continue
        go = W.unit(skin(0.05, 0.55) * 0.6 - c + S * 200 * math.sin(k) + U * 160 * math.cos(k * 1.4))
        up = W.unit(U - go * (U @ go))
        sd = np.cross(up, go)
        T.turned(w, c - go * 52, go, lambda v: (24 * math.sin(math.pi * (0.03 + 0.90 * v)) ** 0.8, -52 + 104 * v), 7, 6, lambda i, j: red if j % 2 else flesh, thick=7)
        T.turned(w, c + go * 34, go, lambda v: (22 * math.sin(math.pi * (0.1 + 0.8 * v)), -24 + 52 * v), 7, 3, red, thick=7)
        for z in (-1, 1):
            for e in (0.35, 0.8):
                h = W.unit(sd * z - go * e + up * 0.5)
                w.plate(c + go * 26 + up * 24 + h * 62, np.cross(h, go) * z, h, (26, 5, 108), flesh)
    for i in range(18):
        a, t = i * W.GOLDEN, 0.55 + 0.33 * (i + 0.5) / 18
        if not bitten(a, t):
            p = skin(a, t, 10)
            w.sow(p, W.unit(p), W.BED)
    for d in T.spread(14, 91, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": (out(0.75) * 1080 + U * 330).tolist(), "target": (U * 20).tolist(), "fov": 112},
    "bite": {"pos": (out(0.05) * 1080 + U * 90).tolist(), "target": (out(0.05) * 300 + U * 60).tolist(), "fov": 96},
    "road": {"pos": road(0.12).tolist(), "target": road(0.30).tolist(), "fov": 104},
    "rooms": {"pos": (out(1.15) * 640 + U * 160).tolist(), "target": (out(2.2) * 500 + U * -60).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Acorns", "membrane": "Trellis", "cytoplasm": ("Personalbest", "layers"), "sky": "Vigil"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "LanternCap", "element": "Charge", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hornet", "Charge"), ("Beetle", "Mass"), ("Ant", "Time"), ("Ant", "Mass"), ("Butterfly", "Space"), ("Wisp", "Time"))]
HIVES = []
