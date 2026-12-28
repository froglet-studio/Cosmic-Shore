"""A snowman, made in a clearing in the firs by people who went in for their supper.

He is hollow, because he was rolled round something. There is a bare green road behind him where the snow used to be.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.cuckoo import bird
from cells.stavechurch import fir

KEY = "snowman"
SEED = 1531
NAME = "The Snowman"
DESCRIPTION = "They rolled him right round the clearing, and what he was rolled round is still inside. The core has kept him from getting cold and he is too polite to say what it is doing to his back. Go in where he has thawed, round the core and out by his shoulder, then up past the scarf and mind the carrot. The road of bare grass is where he came from."
ORIGIN = {
    "maker": "three children, two sticks, a carrot, and somebody's good hat",
    "today": "snow in a cell is a mote, and a mote never settles on anything",
    "needs": "a flora of settled snow that can be rolled up into a body, and that thins from the side where the core warms it",
}
U = W.unit(np.array([0.05, 0.99, -0.08]))
G = W.unit(np.array([0.7, 0.0, 0.71]) - U * (np.array([0.7, 0.0, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())


BELLY, FAT = -140.0, 628.0                                      # the big ball: its middle, and how big
HEAD, BIG = 690.0, 262.0


def land(s, g):
    r = math.hypot(s, g)
    return -min(775 + 16 * math.sin(s / 140 + 1) + 14 * math.cos(g / 120) - 30 * math.exp(-((r - 520) / 180) ** 2), math.sqrt(max(1.0, 1140 ** 2 - r * r)))


def ball(d, c, r):
    """A point on a hand-rolled ball: nearly round, and patted flat in places."""
    lump = 13 * math.sin(4 * d @ S + 2) * math.cos(5 * d @ G) + 10 * math.sin(7 * d @ U + 3 * d @ S)
    return U * c + d * (r + lump)


def rolled(w, c, r, n, m, dom, holes, thick):
    for j in range(m):
        b = math.pi * (j + 0.5) / m
        k = max(3, round(n * math.sin(b)))
        for i in range(k):
            a = math.tau * (i + 0.5 * (j % 2)) / k
            d = P(math.sin(b) * math.cos(a), math.cos(b), math.sin(b) * math.sin(a))
            near = min((math.acos(max(-1, min(1, d @ h))) / q for h, q in holes), default=9)
            if near < 1:
                continue
            east = np.cross(U, d)
            east = W.unit(east) if np.linalg.norm(east) > 1e-3 else S
            w.plate(ball(d, c, r), W.unit(d + 0.06 * east * math.sin(i * 3 + j)), east, (math.pi * r / m * 0.93, thick, math.tau * r * math.sin(b) / k * 0.94), dom(i, j, near))


def build(w):
    snow, wood, warm = W.TEAMS
    way = lambda s, v, g: W.unit(P(s, v, g))
    holes = [(way(-0.55, 0.05, -1.0), 0.58), (way(-1.0, 0.45, -0.25), 0.30), (way(0.66, 0.30, 0.70), 0.46), (way(-0.62, 0.12, 0.72), 0.27), (way(0.35, -0.55, -0.9), 0.24), (U, 0.30)]
    w.part = "ball"
    rolled(w, BELLY, FAT, 44, 23, lambda i, j, q: snow, holes, 13)
    w.part = "head"
    rolled(w, HEAD, BIG, 24, 13, lambda i, j, q: snow, [(-U, 0.62), (way(0.2, 0.0, -1.0), 0.42)], 15)
    # his face, looking along +G
    w.part = "face"
    on = lambda s, v, r=14: ball(way(s, v, 1.0), HEAD, BIG + r)
    for z in (-1, 1):
        T.turned(w, on(0.36 * z, 0.30), way(0.36 * z, 0.30, 1), lambda t: (36 * math.cos(t * 1.45), 30 * math.sin(t * 1.45)), 7, 3, wood, thick=14)
        w.plate(on(0.38 * z, 0.62), way(0.38 * z, 0.6, 1), W.unit(S + U * 0.35 * -z), (17, 14, 82), wood)
    for k in range(-3, 4):
        p = on(0.15 * k, -0.50 + 0.022 * k * k, 10)
        w.plate(p, W.unit(p - U * HEAD), W.unit(S + U * 0.14 * k), (24, 24, 27), wood)
    n0 = way(0.05, 0.0, 1.0)
    T.turned(w, U * HEAD + n0 * (BIG - 6), W.unit(n0 - U * 0.16 - S * 0.42), lambda t: (54 * (1 - t) ** 0.75 + 5, 330 * t), 9, 9, warm, thick=20)
    # the buttons down his front
    w.part = "buttons"
    for v in (0.42, 0.12, -0.20):
        d = way(0.03, v, 1.0)
        p = ball(d, BELLY, FAT + 22)
        T.turned(w, p, d, lambda t: (62 * math.cos(t * 1.4), 28 * math.sin(t * 1.4)), 9, 3, wood, thick=16)
    # somebody's good hat, a little to one side
    w.part = "hat"
    h = W.unit(U + S * 0.16 - G * 0.06)
    c = U * HEAD + h * 214
    T.turned(w, c, h, lambda t: (352 - 175 * t, 22 * (1 - t) ** 2), 26, 3, warm, thick=16)
    T.turned(w, c, h, lambda t: (178 + 14 * t, 14 + 190 * t), 20, 5, lambda i, j: wood if j == 0 else warm, thick=16, skip=lambda i, j: j == 3 and i in (4, 5))
    T.turned(w, c, h, lambda t: (188 * (1 - t) + 8, 212), 16, 3, warm, thick=16)
    # the scarf: twice round, and one end out on the wind
    w.part = "scarf"
    for z, (v, r) in enumerate(((444, 285), (494, 300))):
        f = lambda t, a: P(math.cos(a) * (r + 34 * math.cos(t)), v + 44 * math.sin(t) + 14 * math.sin(a + z), math.sin(a) * (r + 34 * math.cos(t)))
        T.sheet(w, f, np.linspace(-1.5, 1.5, 4), np.linspace(0, math.tau, 45), lambda i, j: wood if j % 6 < 2 else warm, thick=16)
    k0 = P(210, 470, 270)
    blow = lambda t, q: k0 + S * (60 + 560 * t) + G * (90 + 150 * t) + U * (20 + 90 * math.sin(4.2 * t) - 90 * t) + (U * 0.92 + G * 0.35) * (q - 0.5) * (120 + 40 * t)
    T.sheet(w, blow, np.linspace(0, 1, 16), np.linspace(0, 1, 4), lambda i, j: wood if i % 5 == 3 else warm, thick=16)
    fall = lambda t, q: k0 + G * (56 + 170 * math.sin(1.7 * t)) - U * (20 + 400 * t) + S * (150 * (q - 0.5) - 90 * t)
    T.sheet(w, fall, np.linspace(0, 1, 11), np.linspace(0, 1, 4), lambda i, j: wood if i % 5 == 3 else warm, thick=16)
    for q in range(6):
        for f in (blow, fall):
            a, b = f(1.0, q / 5), f(0.93, q / 5)
            w.plate(a + W.unit(a - b) * 34, W.unit(np.cross(a - b, f(1.0, 1) - f(1.0, 0))), W.unit(a - b), (13, 12, 58), warm)
    # two sticks for arms, forked at the ends
    w.part = "arms"
    for z in (-1, 1):
        a = P(560 * z, 80, 90)
        b = P(1000 * z, 330 + 70 * z, 260)
        path = [a + (b - a) * t + U * 46 * math.sin(math.pi * t) * -z + G * 20 * math.sin(7 * t) for t in np.linspace(0, 1, 9)]
        T.stem(w, path, lambda t: 27 - 11 * t, 6, 52, wood, thick=13)
        d = W.unit(b - a)
        for q, (x, y) in enumerate(((0.9, 0.2), (0.1, 1.0), (-0.8, 0.35))):
            h = W.unit(d + U * x * 0.8 + G * y * 0.5)
            w.rod([b + h * t for t in (-10, 30, 66, 100)], 17, 15, 40, wood, taper=lambda t: 1.1 - 0.6 * t)
        m = path[5]
        w.rod([m + W.unit(U + d * 0.7) * t for t in (0, 40, 80, 118)], 15, 13, 42, wood, taper=lambda t: 1.1 - 0.6 * t)
    w.part = "robin"
    bird(w, P(-800, 420, 210), W.unit(G + S * 0.5), U, 150, wood, warm, -0.7)
    # the ground, and the bare road the big ball left behind it
    w.part = "ground"
    road = [P(1040 * math.cos(x), 0, 1040 * math.sin(x)) * (0.93 - 0.50 * ((x + 2.2) / 5.2) ** 2.2) for x in np.linspace(-2.2, 3.0, 90)]
    for m in range(760):
        a, r = m * W.GOLDEN, 1125 * math.sqrt((m + 0.5) / 760)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g), g)
        flat = min(np.linalg.norm(P(s, 0, g) - q) for q in road)
        up = W.unit(U - P(s, 0, g) / 1140 * (0.9 if r > 820 else 0.1))
        if flat < 96:
            w.plate(p - up * 10, up, T.round_about(U, 1.3 * m), (54, 12, 60), warm)
            for q in range(3):
                h = W.unit(up + T.round_about(up, m + 2.1 * q) * 0.6)
                w.plate(p + h * 32, T.round_about(h, m), h, (12, 10, 54), warm)
        else:
            w.plate(p, up, T.round_about(U, 1.3 * m), (74, 10, 82), snow)
        if m % 80 == 0:
            w.sow(p + up * 14, up, W.BED)
    # the firs, each with last night's snow on it
    w.part = "firs"
    for x, r, H, R in ((-1.05, 860, 940, 250), (-1.75, 880, 1060, 270), (-2.45, 850, 860, 240), (-2.98, 850, 900, 240), (-0.35, 850, 900, 240), (0.55, 960, 400, 140), (2.45, 960, 380, 140), (-2.1, 1010, 500, 150), (-1.4, 1020, 480, 150)):
        s, g = r * math.cos(x), r * math.sin(x)
        foot = P(s, land(s, g), g)
        if clear(foot + U * H * 0.5, 330):
            fir(w, foot, H, R, wood, tiers=8, n=11, snow=snow)
    # what is coming down now
    w.part = "falling"
    for d in T.spread(110, 171, jitter=0.6):
        p = d * (760 + 330 * abs(math.sin(9 * d[0] + 7 * d[1])))
        if clear(p, 190) and p @ U > -500:
            for q in range(3):
                w.plate(p, d, T.round_about(d, q * math.pi / 3), (8, 8, 44), snow)
    for d in T.spread(14, 173, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(690, 260, 860).tolist(), "target": P(0, 60, 0).tolist(), "fov": 112},
    "arm": {"pos": P(-520, 40, 960).tolist(), "target": P(-40, 170, 0).tolist(), "fov": 106},
    "thaw": {"pos": P(-560, 40, -960).tolist(), "target": P(0, -60, 0).tolist(), "fov": 104},
    "above": {"pos": P(860, 660, 60).tolist(), "target": P(0, 100, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Snowpeople", "membrane": "Straightenthestar", "cytoplasm": ("Pinewood", "layers"), "sky": "Fjord"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Time"), ("Wisp", "Charge"), ("Hummingbird", "Mass"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Butterfly", "Charge"))]
HIVES = []
