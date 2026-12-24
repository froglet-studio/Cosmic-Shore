"""A basket star holding the core: five arms that fork, and fork, and fork again until the tips are curls of thread.

It sits under the core and has thrown its arms up round it to sift what drifts by. Between the lace and the core is one
open room, wide at the bottom among the thick arms and closing overhead in a thicket of curls.
"""
import math

import numpy as np

import world as W

KEY = "basketstar"
SEED = 325
NAME = "Basket Star"
DESCRIPTION = "Five arms, each forking until its tips are curls of lace, have closed into a basket round the core. Dive in between two arms, circle inside the net, and find a gap in the curls."
PARTS = {"nucleus": "Gyroid", "membrane": "Cilia", "cytoplasm": ("Spore", "even"),
         "sky": "Abyss"}
ORIGIN = {
    "maker": "one living basket star, arms up in the current at night, feeding",
    "today": "a plant forks as it grows (the limb rules of ECOSYSTEM 26); no creature has arms that branch",
    "needs": "a creature whose arms fork and curl shut when something touches them, slowly, a tip at a time",
}
AXIS = W.unit(np.array([0.33, 0.90, -0.28]))
_U, _V = W.tangent_pair(AXIS)
LONG = (330, 255, 205, 165, 135, 112)                            # how far an arm runs before each fork
WIDE = (44, 32, 23, 16, 11, 8)
OPEN = (0.0, 0.42, 0.44, 0.44, 0.46, 0.50)


def around(a):
    return _U * math.cos(a) + _V * math.sin(a)


def arm(w, d, go, r, climb, level, own, rng):
    """One length of an arm walked over the sphere: d where it is, go which way it heads, r how far out."""
    pts, wide = [d * r], WIDE[level]
    sway = rng.normal() * 0.30
    n = 9
    for i in range(n):
        step = LONG[level] / n
        side = np.cross(d, go)
        go = W.unit(go + side * sway * 0.12 * math.sin(3 * i / n) + W.unit(AXIS - d * float(AXIS @ d)) * 0.035)
        d2 = W.unit(d + go * step / r)
        go = W.unit(go - d2 * float(go @ d2))
        d, r = d2, min(1075, max(560, r + climb * step))
        pts.append(d * r)
    own2 = W.TEAMS[own]
    w.part = "arm" if level < 3 else "twig"
    if level < 3:                                                # the thick arms are jointed: a tile above, a tile below, a knob each side
        P = W.resample(pts, 25 - 2 * level)
        for i in range(len(P) - 1):
            c, f = (P[i] + P[i + 1]) / 2, W.unit(P[i + 1] - P[i])
            o = W.unit(c)
            s = np.cross(f, o)
            t = np.linalg.norm(P[i + 1] - P[i])
            band = W.BLUE if i % 4 == 3 else own2
            w.plate(c + o * wide * 0.34, o, f, (wide * 0.72, wide * 0.24, t * 0.86), band)
            w.plate(c - o * wide * 0.34, o, f, (wide * 0.72, wide * 0.24, t * 0.86), W.TEAMS[(own + 1) % 3])
            for m in (-1, 1):
                w.plate(c + s * m * wide * 0.52, s, f, (wide * 0.5, wide * 0.22, t * 0.7), own2 if i % 2 else W.BLUE)
                if i % 2 == 0:                                   # little hooks underneath
                    w.plate(c - o * wide * 0.70 + s * m * wide * 0.35, f, -o + s * m * 0.6 + f * 0.4, (4, 4, wide * 0.55), W.TEAMS[(own + 2) % 3])
    else:
        w.rod(pts, wide, wide * 0.8, 25, lambda i, m: W.BLUE if i % 4 == 3 else own2, normal=lambda p: p, taper=lambda t: 1.1 - 0.25 * t)
    if level == 5:                                               # and at the end, a curl
        w.part = "curl"
        o = W.unit(d)
        s = np.cross(go, o) * (1 if rng.random() < 0.5 else -1)
        lean = W.unit(o * rng.uniform(-1.0, 0.5) + s * 0.8)
        lean = W.unit(lean - go * float(lean @ go))
        R = rng.uniform(30, 46)
        c = d * r + lean * R
        curl = [c + (-lean * math.cos(b) + go * math.sin(b)) * R * (1 - 0.75 * b / 8.2) for b in np.linspace(0, 8.2, 40)]
        w.rod(curl, 7, 6, 17, lambda i, m: W.BLUE if i % 5 == 4 else own2, normal=np.cross(lean, go), taper=lambda t: 1.15 - 0.6 * t)
        return
    if level == 2 or (level == 3 and rng.random() < 0.3):
        w.sow(d * r - W.unit(d) * (wide + 8), -d, W.WATER)
        w.sow(d * r + W.unit(d) * (wide + 6), d, W.LEDGE)
    side = np.cross(d, go)
    for m in (-1, 1):
        spread = OPEN[level + 1] * (1.0 + 0.25 * rng.normal())
        spread = min(0.75, max(0.25, spread))
        arm(w, d, W.unit(go * math.cos(spread) + side * m * math.sin(spread)), r, (0.10, 0.34, -0.10, 0.22, 0.10)[level] * (1 if m > 0 else 0.4) + 0.10 * rng.normal(), level + 1, (own + (1 if m > 0 and level in (1, 3) else 0)) % 3, rng)


def disc(w):
    """Its body, under the core: a five-sided cushion of plates with a pair of ribs running to each arm."""
    c0 = -AXIS
    w.part = "disc"
    for j in range(11):
        th = 0.035 + 0.046 * j
        n = max(5, int(math.tau * math.sin(th) * 600 / 27))
        for k in range(n):
            a = (k + 0.5 * (j % 2)) * math.tau / n
            star = 0.5 + 0.5 * math.cos(5 * a)
            if j > 8 and star < 0.45:
                continue
            d = c0 * math.cos(th) + around(a) * math.sin(th)
            rib = max(0, math.cos(5 * a)) ** 10
            for deep, dom in ((612 + 26 * math.cos(th * 3.2) + 16 * rib, W.BLUE if rib > 0.55 else W.TEAMS[int(a / math.tau * 5 + 0.5) % 5 % 3] if j % 4 else W.TEAMS[(j // 4) % 3]),
                              (566, W.TEAMS[(j // 2 + 1) % 3])):
                if deep == 566 and (j < 3 or j > 9):             # the mouth is open, on the side toward the core
                    continue
                w.plate(d * deep, d, np.cross(d, c0), (24, 5, math.tau * math.sin(th) * deep / n * 0.85), dom)
    w.part = "tooth"
    for k in range(25):
        a = k * math.tau / 25
        d = c0 * math.cos(0.15) + around(a) * math.sin(0.15)
        w.plate(d * 548, d, c0 * 0.3 - around(a), (10, 6, 40), W.BLUE if k % 5 else W.TEAMS[k // 5 % 3])


def polyps(w):
    """The coral it has settled on covers the core: soft stars, thickest where the light falls."""
    w.part = "polyp"
    for k, d in enumerate(W.fibonacci(330)):
        if d @ AXIS < -0.80:
            continue
        x, y = W.tangent_pair(d)
        big = 0.8 + 0.4 * math.sin(3 * d[0] + 5 * d[1])
        if k % 5 == 0:
            w.sow(d * 424, d, (W.BED, W.CLIMB, W.BASKET)[k // 5 % 3])
            continue
        dom = W.TEAMS[int(2.5 * math.sin(3 * d[0]) + 2.5 * math.cos(2.6 * d[2] + 1) + 6) % 3]
        for q in range(6):
            a = q * math.tau / 6 + k
            o = x * math.cos(a) + y * math.sin(a)
            w.plate(d * 434 + o * 15 * big, d - o * 0.6, o + d * 0.7, (11 * big, 4, 27 * big), dom)
        w.add(d * 434, W.frame(d), (9, 9, 24), W.BLUE)


def build(w):
    disc(w)
    rng = np.random.default_rng(SEED)
    for k in range(5):
        a = k * math.tau / 5
        d = -AXIS * math.cos(0.50) + around(a) * math.sin(0.50)
        go = W.unit(-AXIS * -math.sin(0.50) + around(a) * math.cos(0.50))
        go = W.unit(go - d * float(go @ d))
        arm(w, d, go, 605, 0.34, 0, k % 3, rng)
    polyps(w)


def out(a, lat, r):
    return (around(a) * math.cos(lat) + AXIS * math.sin(lat)) * r


SHOTS = {
    "whole": {"pos": out(0.6, 0.15, 2200).tolist(), "target": [0.0, 0.0, 0.0], "fov": 54},
    "under": {"pos": out(0.3, -0.95, 1500).tolist(), "target": (-AXIS * 420).tolist(), "fov": 62},
    "inside": {"pos": out(1.0, 0.0, 560).tolist(), "target": out(2.0, 0.45, 740).tolist(), "fov": 92},
    "curls": {"pos": out(0.2, 0.75, 1180).tolist(), "target": out(0.8, 0.85, 800).tolist(), "fov": 78},
}
FLORA = [
    {"species": "Coral", "element": "Time", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 0.9},
    {"species": "Anemone", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.9},
    {"species": "BrainCoral", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Radiolarian", "element": "Time", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.7},
    {"species": "Reed", "element": "Space", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.7},
    {"species": "StarMoss", "element": "Mass", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.6},
    {"species": "BeardLichen", "element": "Space", "count": 5, "cap": 6, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Time"), ("Brittlestar", "Time"), ("Salp", "Time"), ("Glasscud", "Mass"), ("Gorgon", "Space"), ("Gorgon", "Charge"), ("Ray", "Space"))]
HIVES = []
