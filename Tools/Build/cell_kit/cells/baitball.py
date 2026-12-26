"""A bait ball: three thousand small fish turning round the core as one, and four sailfish cutting into them.

Every fish keeps its distance and swims the way its neighbours do, so the ball has a grain, and where a hunter comes in
the shoal parts and closes again behind it. Those hollows are the ways through.
"""
import math

import numpy as np

import ground as G
import world as W

KEY = "baitball"
SEED = 47
NAME = "Bait Ball"
DESCRIPTION = "Thousands of small fish wheel round the core as one shoal while sailfish cut in from outside. Join the turn, or follow a hunter down the hollow it has opened. Their bills are sharp."
PARTS = {"nucleus": "Radiolarian", "membrane": "Shoal", "cytoplasm": ("Minnow", "streams"),
         "sky": "Shafts"}
ORIGIN = {
    "maker": "one living shoal, packed tight by fear, with four living hunters at its edge",
    "today": "schools steer by their neighbours and flee a hunter (the schooling fauna); each cell caps its creatures at a few dozen",
    "needs": "a creature that counts as one but is drawn as a thousand: one crystal at the middle of a shoal of single prisms",
}
AXIS = W.unit(np.array([0.36, 0.84, 0.40]))
_U, _V = W.tangent_pair(AXIS)
HUNTERS = [(0.5, 0.25, 860), (2.3, -0.45, 900), (3.7, 0.50, 880), (5.2, -0.12, 850)]       # turn, height, how far out


def place(a, lat, r):
    return ((_U * math.cos(a) + _V * math.sin(a)) * math.cos(lat) + AXIS * math.sin(lat)) * r


def hunter(i):
    a, lat, r = HUNTERS[i]
    c = place(a, lat, r)
    n = W.unit(c)
    with_shoal = W.unit(np.cross(AXIS, n))
    go = W.unit(-n * 0.62 + with_shoal * 0.62 + AXIS * (-0.35 if lat > 0 else 0.35))
    up = W.unit(AXIS - go * float(AXIS @ go))
    return c, go, up


def shoal(w):
    hunts = [hunter(i) for i in range(4)]
    w.part = "fish"
    for lay in range(8):
        base = 470 + 72 * lay
        n = int(4 * math.pi * base * base / (119 ** 2) * (0.80 if lay in (0, 7) else 1.0))
        turn = lay * 0.37
        for k in range(n):
            z = 1 - 2 * (k + 0.5) / n
            lat = math.asin(z) * 0.95
            a = (k * W.GOLDEN + turn) % math.tau
            swirl = a + 0.9 * lat + 0.30 * lay
            r = base + 44 * math.sin(2 * swirl + 3 * lat) + 20 * math.sin(5 * a - 4 * lat)
            thin = math.sin(3 * swirl) + 0.8 * math.sin(4.0 * lat + 1.3 * a)
            if thin < -1.15:                                     # lanes where the shoal has pulled apart
                continue
            c = place(a, lat, r)
            o = W.unit(c)
            e = W.unit(np.cross(AXIS, o))
            nn = np.cross(o, e)
            go = W.unit(e + nn * (0.42 * math.cos(2 * swirl + 3 * lat) - 0.25 * math.sin(2 * lat)) + o * 0.30 * math.cos(2 * swirl))
            for h, hd, _hu in hunts:                             # the shoal parts round a hunter and along the way it is going
                q = c - h
                s = float(q @ hd)
                near = q - hd * s
                d = np.linalg.norm(near)
                bore = 185 * math.exp(-((s - 40) / 330) ** 2)
                if d < bore:
                    c = c + W.unit(near) * (bore - d) * 0.9
                    go = W.unit(go + W.unit(near) * 0.8 + hd * 0.5)
            side = W.unit(np.cross(go, o))
            tall = np.cross(side, go)
            dom = W.TEAMS[int((swirl / math.tau * 3) % 3)]
            size = 1.22 + 0.18 * math.sin(k * 2.3)
            w.plate(c + go * 5 * size, side, go, (12.5 * size, 4.5, 25 * size), dom)
            wag = 0.35 * math.sin(k * 1.7)
            for m in (-1, 1):
                t = W.unit(-go + tall * m * 0.75 + side * wag)
                w.plate(c - go * 9.5 * size + t * 7 * size, side, t, (4.2, 2.4, 12 * size), W.BLUE if m > 0 else dom)


def sailfish(w, i):
    c, go, up = hunter(i)
    side = np.cross(go, up)
    own = i % 3
    at = lambda s, h=0.0, x=0.0: c + go * s + up * (h - 16 * math.sin(s / 95 + i)) * 1.0 + side * (x + 13 * math.sin(s / 70 + 1.2 * i))
    w.part = "bill"
    w.rod([at(s) for s in np.linspace(150, 268, 8)], 7, 7, 20, W.TEAMS[own], W.DANGER, taper=lambda t: 1.3 - 0.9 * t)
    w.part = "hunter"
    S = np.linspace(-175, 146, 40)
    R = np.interp(S, (-175, -120, -30, 60, 115, 146), (6, 15, 31, 36, 25, 9))
    G.loft(w, [at(s) for s in S], R, lambda a, k, m, n: W.BLUE if n * 0.55 < k < n * 0.95 else W.TEAMS[own if a % 4 else (own + 1) % 3], step=18, pane=16, thick=4, ref=up, squash=0.72)
    for k in range(17):                                          # the sail, ray by ray, highest behind the head
        s = 95 - 13.2 * k
        h = 108 * math.sin(math.pi * (0.20 + 0.72 * k / 16)) ** 0.8
        r0 = float(np.interp(s, S, R)) + 5
        for j in range(3):
            a, b = r0 + h * j / 3, r0 + h * (j + 1) / 3
            w.plate(at(s - 7 * j, (a + b) / 2), side, up - go * 0.22, (10.8, 3, h / 3 * 0.86), W.TEAMS[(own + 1) % 3] if (k + j) % 4 else W.BLUE)
    for m in (-1, 1):
        for j in range(6):                                       # the crescent tail
            t = (j + 0.5) / 6
            w.plate(at(-184 - 34 * t * t, m * (6 + 92 * t)), side, up * m - go * (0.15 + 0.9 * t), (19 - 14 * t, 4, 16), W.TEAMS[own])
        for j in range(4):                                       # breast fins held flat
            w.plate(at(62 - 9 * j, -10 - 5 * j, m * (30 + 15 * j)), up, side * m - go * 0.5, (17 - 3 * j, 3, 15), W.BLUE)
        e = at(112, 7, m * 21)
        w.ring(e, side * m, 7, 4, 4, 6, W.TEAMS[(own + 2) % 3], face="axis")


def scales(w):
    """Scales knocked loose, glinting down each hollow after the hunter."""
    w.part = "scale"
    for i in range(4):
        c, go, up = hunter(i)
        side = np.cross(go, up)
        for k in range(44):
            s = 210 + 6.5 * k
            a = k * W.GOLDEN
            p = c + go * s + (up * math.cos(a) + side * math.sin(a)) * (18 + 62 * ((k * 7) % 11) / 10)
            f = W.unit(up * math.sin(k) + side * math.cos(k * 1.7) + go * 0.4)
            w.plate(p, f, W.tangent_pair(f)[0], (8, 2, 8), W.BLUE if k % 3 else W.TEAMS[k // 3 % 3])


def build(w):
    for i in range(4):
        sailfish(w, i)
    scales(w)
    shoal(w)
    for k, d in enumerate(W.fibonacci(72)):
        w.sow(d * 424, d, (W.BED, W.CLIMB, W.BED, W.BASKET)[k % 4])
    for k, d in enumerate(W.fibonacci(24)):
        w.sow(d * 1075, d, (W.LEDGE, W.WATER)[k % 2])


_c, _g, _u = hunter(0)
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1010, "distance": 0.94, "centreOrigin": True, "fov": 48},
    "hunter": {"pos": (_c - _g * 420 + _u * 210 + np.cross(_g, _u) * 260).tolist(), "target": (_c + _g * 90).tolist(), "fov": 66},
    "hollow": {"pos": (_c + _g * 330 + _u * 20).tolist(), "target": _c.tolist(), "fov": 86},
    "turn": {"pos": place(1.4, 0.05, 700).tolist(), "target": place(2.0, 0.12, 720).tolist(), "fov": 84},
}
FLORA = [
    {"species": "GiantKelp", "element": "Space", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 2.6},
    {"species": "Coral", "element": "Time", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.0},
    {"species": "Anemone", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.7},
    {"species": "BrainCoral", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.9},
    {"species": "Reed", "element": "Mass", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.8},
    {"species": "StarMoss", "element": "Time", "count": 5, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "BeardLichen", "element": "Space", "count": 5, "cap": 6, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Shark", "Time"), ("Tern", "Time"), ("Whale", "Mass"), ("Copepod", "Space"), ("Salp", "Time"), ("Ray", "Charge"))]
HIVES = []
