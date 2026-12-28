"""A spinnaker full of wind with the core in its belly: a great striped balloon of cloth in curved panels, three lines from its corners, the boat heeled over underneath, somebody's weight out on the rail, and the sea going by.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "holdontosomething"
SEED = 2357
NAME = "Hold On to Something"
DESCRIPTION = "Nobody has said anything for a minute because nobody dares. The core is the wind. You cannot see wind, you can only see what it is doing to other people, and it has got into a sail the size of a church and it is trying to take it to Denmark. There are only three bits of string. The boat is just going along underneath because it is tied on. Get in behind the cloth, where it is quite still, and it is all coloured light in there and humming. Look at the edge, just there, it is beginning to curl. That means let it out. No, that means pull it in. She has got her whole self hung over the side with her toes under a strap and her hair full of the sea. The kettle has gone. Something has gone. Hold on to something."
ORIGIN = {
    "maker": "a man who sewed all of the washing together to win a cup",
    "today": "down wind, too much of it, second place and gaining",
    "needs": "a great deal of cloth, three lines, and something behind it that will not stop",
}
STRIPE, HULL, FOAM = (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0])
UP = np.array([0.0, 1.0, 0.0])
A = W.unit([0.62, 0.18, 0.76])                                               # the way that the wind goes, and the boat
S = W.unit(np.cross(UP, A))                                                  # across the boat
T = np.cross(A, S)


def at(a, s, t):
    return A * a + S * s + T * t


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def cloth(u, v):
    """The sail: u across from -1 to 1, v up from 0 to 1. Round in front of the core, with narrow shoulders and two low corners."""
    half = 1.42 * (1 - 0.72 * v ** 2.3)
    f = u * half
    e = -0.62 + 1.72 * v
    r = 590 + 60 * math.cos(f) + 26 * math.sin(7 * f + 5 * v) * abs(u) ** 5
    p = A * math.cos(e) * math.cos(f) + S * math.cos(e) * math.sin(f) * 1.18 + T * math.sin(e) * 1.18
    return p * r


def sail(w):
    rows = 21
    for i in range(rows):
        v = (i + 0.5) / rows
        n = max(3, int(np.linalg.norm(cloth(0.02, v) - cloth(-0.02, v)) / 0.04 * 2 / 72))
        for j in range(n):
            u = (j + 0.5) / n * 2 - 1
            if 0.30 < u < 0.42 and 0.28 < v < 0.5:                           # a panel has split from too much of a good thing
                continue
            p = cloth(u, v)
            du, dv = cloth(min(1, u + 0.02), v) - cloth(max(-1, u - 0.02), v), cloth(u, v + 0.01) - cloth(u, v - 0.01)
            k = int((u + 1) / 2 * 9 + 0.0001)
            wide, tall = np.linalg.norm(cloth(u + 1 / n, v) - cloth(u - 1 / n, v)), np.linalg.norm(cloth(u, v + 0.5 / rows) - cloth(u, v - 0.5 / rows))
            if ok(p):
                w.part = "sail"
                w.plate(p, np.cross(du, dv), dv, (wide * 0.94, 9, tall * 0.94), W.BLUE if i in (0, rows - 1) or abs(u) > 0.97 else STRIPE if k % 2 == 0 else FOAM if i < 15 else W.BLUE)


def lines(w):
    """The three lines, bar tight; the mast, bending; and the pole that holds one corner out."""
    foot, head = at(-120, 0, -700), at(-560, -160, 900)
    mast = [foot + (head - foot) * t + A * 60 * math.sin(math.pi * t) for t in np.linspace(0, 1, 32)]
    mast = [p if np.linalg.norm(p) > 500 else p * 500 / np.linalg.norm(p) for p in mast]
    w.part = "mast"
    w.rod([p for p in mast if ok(p, 470, 1130)], 40, 40, 56, HULL)
    for a, b, r, col in ((cloth(0, 1), mast[-3], 14, W.BLUE), (cloth(-1, 0), at(-640, -210, -740), 14, FOAM), (cloth(1, 0), at(-640, 210, -760), 14, FOAM), (mast[-1], at(-760, 0, -700), 9, W.BLUE), (mast[-1], at(-160, -300, -740), 9, W.BLUE)):
        pts = []
        for t in np.linspace(0, 1, 34):
            p = a + (b - a) * t
            m = np.linalg.norm(p)
            pts.append(p * 505 / m if m < 505 else p)
        w.part = "line"
        w.rod([p for p in pts if ok(p, 470, 1130)], r, r, 50, col)
    pole = [foot + T * 170 + (cloth(-1, 0) - foot - T * 170) * t for t in np.linspace(0, 1, 14)]
    pole = [p if np.linalg.norm(p) > 500 else p * 500 / np.linalg.norm(p) for p in pole]
    w.part = "pole"
    w.rod([p for p in pole if ok(p, 470, 1130)], 28, 28, 50, HULL)


H = W.unit(T + S * 0.42)                                                     # the boat's own up: it is heeling
B = W.unit(np.cross(H, A))
if float(B @ S) < 0:
    B = -B
KEEL = at(-150, 0, -905)


def boat(w):
    n = 19
    for i in range(n):
        t = (i + 0.5) / n
        x = -640 + 1230 * t
        half = 205 * math.sin(math.pi * min(1, 0.36 + 0.64 * t)) ** 0.8
        lift = 40 * max(0, t - 0.6) ** 1.5 * 4
        for k in range(-4, 5):
            f = k / 4
            y = 150 * abs(f) ** 2.2 + lift
            p = KEEL + A * x + B * half * f + H * y
            n0 = W.unit(-H * (1 - abs(f) * 0.8) + B * f)
            if ok(p):
                w.part = "hull"
                w.plate(p, n0, A, (max(24, half * 0.27 + 14 * abs(f)), 13, 60), W.BLUE if abs(k) == 4 else HULL)
        if i % 2 == 0 and 3 < i < 16:
            for f in (-0.45, 0, 0.45):
                p = KEEL + A * x + B * half * f + H * (118 + lift)
                if ok(p):
                    w.part = "deck"
                    w.plate(p, H, B, (56, 12, half * 0.42), STRIPE if f else W.BLUE)
    c = KEEL - A * 180 - B * 250 + H * 190                                   # the one who is hanging out over the side
    g = W.unit(-B + H * 0.35)
    for i in range(6):
        for s in (-1, 1):
            q = c + g * (-70 + 48 * i) + A * s * (15 if i < 3 else 26)
            if ok(q):
                w.part = "crew"
                w.plate(q, A * s, g, (36 if i > 2 else 24, 15, 45), STRIPE if i > 2 else HULL)
    for d in W.fibonacci(12):
        q = c + g * 250 + d * 36
        if ok(q):
            w.part = "crew"
            w.plate(q, d, W.tangent_pair(d)[0], (31, 12, 31), W.BLUE if d[1] > 0.2 else STRIPE)


def sea(w):
    """The sea, in long rollers on their way the same way, with a white wake opening out behind the boat."""
    rng = np.random.default_rng(SEED)
    for i in range(-12, 13):
        for j in range(-12, 13):
            q = A * [1, 0, 1]
            q = W.unit(q)
            x, z = i * 80.0, j * 80.0
            y = -960 + 46 * math.sin(x / 105 + 0.4 * math.sin(z / 200)) + 0.00020 * (x * x + z * z)
            p = q * x + S * z + UP * y
            sl = 46 / 105 * math.cos(x / 105)
            wake = x < -80 and abs(abs(z) - (60 - 0.34 * x)) < 62
            if ok(p, 700):
                w.part = "wake" if wake else "sea"
                w.plate(p, UP - q * sl, q + UP * sl, (75, 20 if wake else 10, 75), W.BLUE if wake or sl > 0.38 else FOAM)
    for k in range(80):
        t, s = rng.uniform(0, 1), rng.choice([-1, 1])
        p = KEEL + A * (560 - 700 * t) + B * s * (90 + 330 * t) + H * (40 + 330 * t * (1 - t) * rng.uniform(0.4, 1.6))
        if ok(p, 600):
            z = rng.uniform(13, 27)
            w.part = "spray"
            w.plate(p, rng.normal(size=3), B * s - A * 0.6 + UP * (0.6 - t), (z, z * 0.8, z * 1.7), W.BLUE if k % 3 else FOAM)


def build(w):
    sail(w)
    boat(w)
    lines(w)
    sea(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "sail", "crew", "hull", "deck", "mast", "pole", "line", "wake", "sea", "spray")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(330, 1040, 60), at(60, 0, -60), 118),
    "behind": eye(at(-1040, 300, 60), at(100, 0, 40), 112),
    "boat": eye(at(-60, -960, -480), at(-120, 0, -640), 104),
    "front": eye(at(1080, -200, -130), at(0, 0, 0), 114),
}
PARTS = {"nucleus": "Runcible", "membrane": "Whaleinside", "cytoplasm": ("Puddle", "swell"), "sky": "Kiteflyers"}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Tern", "Space", 5), ("Koi", "Time", 3), ("Crab", "Charge", 3), ("Penguin", "Mass", 2))]
HIVES = []
