"""The core has been under water a long time. Barnacles the size of houses have settled on it wall to wall, and the tide has just
come back: half have opened and thrown out their feathered legs to comb it, and the rest are still shut.

Each is a ring of six ribbed plates round an open well, so a crater to dive into. Between them stand goose barnacles, plated heads
on long bending stalks.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "barnacles"
SEED = 94
NAME = "Barnacles"
DESCRIPTION = "Ribbed craters crowd the whole core, and half of them have just opened. Dive into a well, burst out through the feathers, and weave the long stalks between."
PARTS = {"nucleus": "Divingbell", "membrane": "Hundredstrokes", "cytoplasm": ("Tideline", "streams"), "sky": "Itsaideverytenminutes"}
ORIGIN = {
    "maker": "a living crust of drifters that each chose a spot once, glued itself down by the head and never moved again",
    "today": "a hive opens and shuts for no one",
    "needs": "a lifeform that shuts its doors when a vessel comes near, so that a quiet flier gets in and a loud one does not",
}
_tide = D.wander(23, 0.9, lean=W.unit(np.array([0.5, 0.8, 0.1])))


def cone(w, d, R, H, team, open_, k, rng):
    """R: radius at the foot. H: height. open_: the doors stand apart and the legs are out."""
    u, v = W.tangent_pair(d)
    mouth = R * 0.50
    lean = _tide(d) * -0.16
    n = 6
    rows = max(4, int(H / 37))
    w.part = "plate"
    for m in range(n):
        f0 = m * math.tau / n + k
        proud = 9 if m % 2 else 0                            # every other plate overlaps its neighbours
        for i in range(rows):
            t = (i + 0.5) / rows
            r = R * (1 - t) ** 1.45 + mouth * (1 - (1 - t) ** 1.45) + proud
            top = 1 - 0.13 * (m % 3)
            ribs = max(3, int(round(math.tau / n * r / 33)))
            for j in range(ribs):
                f = f0 + ((j + 0.5) / ribs - 0.5) * math.tau / n * 0.95
                o = u * math.cos(f) + v * math.sin(f)
                bump = 5 * math.cos(math.tau * 0.5 * j)
                c = d * (433 + H * t * top) + (o + lean * t * 0.6) * (r + bump)
                c = c - d * (r * r / 900) * (1 - t)          # the foot follows the round of the core
                if np.linalg.norm(c) < 446:
                    c = W.unit(c) * 446
                slope = R * 1.45 * (1 - t) ** 0.45 * 0.5 / H
                w.plate(c, o + d * slope, d - o * slope, (math.tau / n * r / ribs * 0.88, 11, H * top / rows * 0.9 * math.hypot(1, slope)), W.BLUE if i == rows - 1 and m % 2 == 0 else team)
    # the doors: four plates that meet in a beak, or stand apart
    w.part = "door"
    for m in range(4):
        f = m * math.tau / 4 + k + 0.4
        o = u * math.cos(f) + v * math.sin(f)
        s = np.cross(d, o)
        for i in range(2):
            for j in (-1, 1):
                if open_:
                    c = d * (433 + H * (0.62 + 0.20 * i)) + o * mouth * 0.80 + s * j * mouth * 0.22
                    nn, al = o, d
                else:
                    c = d * (433 + H * (0.70 + 0.17 * i)) + o * mouth * (0.52 - 0.32 * i) + s * j * mouth * (0.26 - 0.12 * i)
                    nn, al = o + d * 0.6, d - o * 0.6
                w.plate(c, nn, al, (mouth * (0.40 - 0.16 * i * (not open_)), 10, H * 0.17), W.BLUE if i else W.TEAMS[(W.TEAMS.index(team) + 2) % 3])
    if open_:
        legs(w, d, d * (433 + H * 0.66), mouth, R * 1.75, W.TEAMS[(W.TEAMS.index(team) + 1) % 3], rng)
    w.sow(d * (433 + H * 0.12), d, W.BASKET)


def legs(w, d, root, mouth, long, team, rng):
    """Six pairs of feathered legs, tallest at the back, all cupped into the tide."""
    z = -_tide(d)
    b = np.cross(d, z)
    w.part = "cirrus"
    top = 1125 - np.linalg.norm(root)
    long = min(long, top * 0.92)
    for i in range(6):
        for m in (-1, 1):
            tall = long * (1 - 0.115 * i)
            splay = (0.16 + 0.15 * i) * m
            r = root - z * (mouth * 0.42 - mouth * 0.17 * i) + b * m * mouth * 0.13 * (1 + 0.3 * i)
            C = B.bezier([r, r + d * tall * 0.55 - z * tall * 0.10 + b * splay * tall * 0.4, r + d * tall * 1.0 + b * splay * tall * 0.9, r + d * tall * 1.0 + z * tall * 0.42 + b * splay * tall * 1.15], 15)
            w.rod(C, 13, 13, 27, lambda q, n: W.BLUE if q == n - 1 else team, normal=b, taper=lambda t: 1.3 - 0.7 * t)
            for q in range(4, 15):                           # the comb of bristles along its inner side
                g = W.unit(C[q] - C[q - 1])
                inner = W.unit(z - g * (z @ g) + 1e-6 * b)
                h = tall * 0.17 * math.sin(math.pi * (q - 2) / 14)
                if h > 9 and q % 2 == 0:
                    for e in (-1, 1):
                        a = W.unit(inner + b * e * 0.75)
                        w.add(C[q] + a * (h * 0.5 + 9), W.frame(a, g), (6, 7, h), team)


def goose(w, d, long, team, k, rng):
    """A goose barnacle: a wrinkled stalk that bends with the tide, and a head of five smooth plates."""
    z = -_tide(d)
    b = np.cross(d, z)
    side = rng.uniform(-0.3, 0.3)
    C = B.bezier([d * 438, d * (438 + long * 0.5), d * (438 + long * 0.85) - z * long * 0.15 + b * long * side, d * (438 + long) - z * long * 0.42 + b * long * side * 1.4], 30)
    path = lambda s: C[min(29, int(s * 29))] + (C[min(29, int(s * 29) + 1)] - C[min(29, int(s * 29))]) * ((s * 29) % 1)
    w.part = "stalk"
    st = B.Body(path, lambda s: 21 + 3 * math.sin(40 * s) - 4 * s, back=b)
    st.lay(w, max(6, int(long / 34)), 25, lambda s, f, i, q: W.BLUE if i % 4 == 3 else W.TEAMS[(W.TEAMS.index(team) + 1) % 3], thick=6)
    e, g = C[-1], W.unit(C[-1] - C[-3])
    n = W.unit(np.cross(g, b))
    w.part = "goose head"
    L = 128
    for m in (-1, 1):
        for i in range(5):
            t = (i + 0.5) / 5
            wide = 62 * math.sin(math.pi * (0.12 + 0.80 * t)) ** 0.8
            for j in range(3):
                c = e + g * (10 + L * t) + n * wide * (j - 1) * 0.68 + b * m * (25 * math.sin(math.pi * (0.1 + 0.8 * t)) - 7 * abs(j - 1))
                w.plate(c, b * m + n * 0.4 * (j - 1), g, (wide * 0.60, 8, L / 5 * 0.88), W.BLUE if j == 1 and i == 0 else team)
    if k % 2 == 0:
        w.part = "cirrus"
        for i in range(5):
            r = e + g * (L * 0.9) + n * 6 * (i - 2)
            w.rod(B.bezier([r, r + g * 50 + n * 14 * (i - 2), r + g * 78 + n * 42 * (i - 1.2)], 7), 7, 7, 20, W.TEAMS[(W.TEAMS.index(team) + 1) % 3], normal=b, taper=lambda t: 1.2 - 0.6 * t)
    w.sow(e + g * 20 + b * 48, b, W.LEDGE)


def settle(w):
    rng = np.random.default_rng(SEED)
    spots = []
    for want, a in ((9, 0.40), (15, 0.275), (26, 0.165)):
        got = 0
        for _ in range(9000):
            d = W.unit(rng.normal(size=3))
            if all(math.acos(float(np.clip(d @ e, -1, 1))) > (a + q) * 1.02 for e, q in spots):
                spots.append((d, a))
                got += 1
                if got == want:
                    break
    for k, (d, a) in enumerate(spots):
        R = 433 * math.sin(a)
        cone(w, d, R, R * (1.35, 1.6, 1.75)[k % 3], W.TEAMS[k % 3], k % 2 == 0 or a > 0.38 and k % 3 != 1, k * 1.3, rng)
    heads = []
    n = 0
    for _ in range(9000):
        d = W.unit(rng.normal(size=3))
        if all(math.acos(float(np.clip(d @ e, -1, 1))) > q + 0.055 for e, q in spots) and all(d @ e < math.cos(0.17) for e in heads):
            goose(w, d, rng.uniform(300, 480), W.TEAMS[n % 3], n, rng)
            heads.append(d)
            n += 1
            if n >= 22:
                break
    return spots, heads


def ground(w, spots, heads):
    """Between the barnacles, a skin of small mussels, all on edge and pointing down the tide."""
    w.part = "mussel"
    n = 0
    for d in D.scatter(np.random.default_rng(SEED + 1), 300, 0.066, ok=lambda d: all(math.acos(float(np.clip(d @ e, -1, 1))) > q + 0.035 for e, q in spots) and all(d @ e < math.cos(0.085) for e in heads), tries=16000):
        z = W.unit(_tide(d) + 0.35 * np.cross(d, _tide(d)) * math.sin(9 * d[0] + 7 * d[1]))
        b = np.cross(d, z)
        t = W.TEAMS[int(3 + 2.2 * math.sin(3 * d[0] + 2 * d[2])) % 3]
        for m in (-1, 1):
            w.plate(d * 442 + b * m * 6, b * m + d * 0.45, z + d * 0.25, (22, 5, 34), t if m > 0 or n % 3 else W.BLUE)
        n += 1
        if n % 9 == 0:
            w.sow(W.unit(d + z * 0.05) * 424, d, (W.BED, W.CLIMB)[n // 9 % 2])


def larvae(w):
    """Young ones still looking for a place: three-horned shields with paddles."""
    rng = np.random.default_rng(SEED + 5)
    rm = D.Room(w)
    w.part = "larva"
    n = 0
    for _ in range(7000):
        d = W.unit(rng.normal(size=3))
        p = d * rng.uniform(700, 1120)
        if not rm.free(p, 46, 30):
            continue
        z = W.unit(-_tide(d) + rng.normal(0, 0.4, 3))
        o = W.unit(d - z * (d @ z))
        b = np.cross(z, o)
        t = W.TEAMS[n % 3]
        for m in (-1, 1):
            w.plate(p + b * m * 9, o + b * m * 0.6, z, (17, 6, 36), t)
            w.add(p + b * m * 28 + z * 20, W.frame(b * m + z * 0.8, o), (6, 6, 25), W.BLUE)
            for q in range(3):
                a = W.unit(b * m - o * 0.5 + z * (0.8 - 0.8 * q))
                w.add(p + a * 30 - o * 9, W.frame(a, o), (5, 7, 28), t)
        w.add(p - z * 34, W.frame(z, o), (8, 8, 28), W.BLUE)
        rm.see()
        n += 1
        if n >= 60:
            break


def build(w):
    spots, heads = settle(w)
    ground(w, spots, heads)
    larvae(w)
    B.plots(w, W.WATER, 9, air=(760, 1090))
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    D.paint(w, plate=W.TEAMS[2], cirrus=W.TEAMS[0], door=W.TEAMS[1], larva=W.TEAMS[0], stalk=W.TEAMS[1], mussel=W.TEAMS[1], **{"goose head": W.TEAMS[1]})
    room.open_starts(w)


_big = W.unit(np.random.default_rng(SEED).normal(size=3))
_p, _q = W.tangent_pair(_big)
SHOTS = {
    "whole": {"pos": (W.unit(_big + _p * 0.8) * 1240).tolist(), "target": [0, 0, 0], "fov": 84},
    "well": {"pos": (_big * 960 + _p * 330).tolist(), "target": (_big * 600).tolist(), "fov": 80},
    "among": {"pos": (W.unit(_big + _q * 0.62) * 620).tolist(), "target": (W.unit(_big + _q * 1.7 + _p * 0.3) * 600).tolist(), "fov": 92},
    "far side": {"pos": (W.unit(-_big + _q * 0.5) * 1000).tolist(), "target": (-_big * 420).tolist(), "fov": 86},
}
FLORA = [
    {"species": "Coral", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.6},
    {"species": "Anemone", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.6},
    {"species": "TubeWorm", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.6},
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.6},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tadpole", "Time"), ("Tadpole", "Mass"), ("Ray", "Time"), ("Wisp", "Charge"), ("Turtle", "Time"), ("Beetle", "Space"))]
HIVES = []
