"""A stoat in the middle of its dance, going over the core, and three rabbits who ought to have left.

It twists as it goes, so that first it is brown and then it is white and then it is brown.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "stoat"
SEED = 1057
NAME = "Nobody Look at the Stoat"
DESCRIPTION = "The stoat has gone mad. It leaps, it turns over in the air, it chases the end of its tail, and three rabbits have stopped eating to watch. That is the whole idea. It is a little nearer than it was. Follow the white stripe as it winds round the long body over the core, from the dark end of the tail to the nose."
PARTS = {"nucleus": "Nowtherace", "membrane": "Theatre", "cytoplasm": ("Lawn", "streams"), "sky": "Longears"}
ORIGIN = {
    "maker": "a living stoat and the rabbits that have forgotten what stoats are for",
    "today": "a hunter hides, and then it is too late",
    "needs": "a hunter that is watched on purpose: it puts on a show, everybody comes a little closer, and it is always the same distance from the end",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
COAT, DARK, WHITE = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def polar(keys, n=60):
    """A line round the core from (degrees, distance, depth) keys. 0 degrees is +X, 90 is up."""
    k = np.asarray(keys, float)
    t = np.linspace(0, 1, len(k))
    out = []
    for s in np.linspace(0, 1, n):
        a, r, z = (float(np.interp(s, t, k[:, j])) for j in range(3))
        a = math.radians(a)
        out.append(hold(at(r * math.cos(a), r * math.sin(a), z), 480, 1125))
    out = np.array(out)
    for _ in range(3):
        out[1:-1] = (out[:-2] + 2 * out[1:-1] + out[2:]) / 4
    return B.path(out, 40)


def body(w, line, wide, tall, n, pane, look, thick=16):
    b = B.Body(line, wide, tall)
    skin(w, b, n, pane, thick, look)
    return b


LINE = polar([(236, 780, 330), (212, 760, 300), (184, 690, 220), (150, 650, 110), (116, 680, 20), (82, 700, -10), (50, 690, 20), (20, 700, 110), (-6, 740, 230), (-20, 760, 330)])


def beast(w):
    W_ = [(0, 22), (0.10, 52), (0.24, 56), (0.30, 92), (0.42, 128), (0.60, 112), (0.78, 118), (0.90, 80), (1, 74)]

    def look(s, f, i, q):
        if s < 0.13:
            return "tip", DARK
        if s < 0.27:
            return "tail", W.BLUE if (i + q) % 6 == 0 else COAT
        turn = math.pi + (s - 0.27) / 0.73 * math.tau                       # its white front winds once round it as it rolls
        d = (f - turn + math.pi) % math.tau - math.pi
        if abs(d) < 0.95:
            return "white", W.BLUE if abs(d) < 0.25 and i % 2 else WHITE
        return "coat", W.BLUE if (3 * i + q) % 13 == 0 else COAT
    b = body(w, LINE, W_, W_, 74, 40, look, thick=9)
    for s, fs, reach in ((0.40, (0.9, 2.0), 0.55), (0.78, (-0.8, -2.1), -0.55)):
        c, z, o, s_ = b.frame(s)
        for f in fs:                                                       # short legs, going every way
            r = b.at(s, f, -20)
            n = b.out(s, f)
            d = W.unit(n + z * reach * (1 if f == fs[0] else -0.6) + Z * 0.35)
            P = (r, r + d * 170, r + d * 290 + z * 90 * reach)
            tube(w, P, [(0, 66), (1, 44)], [(0, 66), (1, 44)], 7, 34, lambda s, f, i, q: ("leg", COAT), back=Z, lo=500, hi=1125, thick=13)
            e = P[2]
            for j in range(4):
                v = W.unit(d + z * reach * 0.6 + np.cross(d, z) * (-0.6 + 0.4 * j))
                w.part = "paw"
                w.rod([hold(e + v * L, 500, 1132) for L in (30, 62)], 24, 24, 30, DARK, normal=z)
    # the face
    c = LINE(1.0)
    g = W.unit(LINE(1.0) - LINE(0.96))
    g = W.unit(g + Z * 0.55 - X * 0.45)
    o = W.unit(c - g * (c @ g) + Y * 500 - g * (Y @ g) * 500)
    s_ = np.cross(o, g)
    h = c + g * 60
    w.part = "head"
    ball(w, h, (s_, o, g), (146, 124, 164), 140, (47, 20, 47), lambda q, d: WHITE if d[1] < -0.25 else W.BLUE if q % 12 == 0 else COAT, keep=lambda d: d[2] > -0.8)
    w.part = "snout"
    ball(w, h + g * 160 - o * 30, (s_, o, g), (74, 58, 78), 40, (30, 18, 30), lambda q, d: WHITE if d[1] < 0 else COAT, keep=lambda d: d[2] > -0.4)
    w.part = "nose"
    ball(w, h + g * 240 - o * 14, (s_, o, g), (34, 26, 26), 12, (20, 18, 20), DARK)
    for m in (-1, 1):
        w.part = "eye"
        n_ = W.unit(g * 0.9 + s_ * m * 0.75 + o * 0.35)
        e = h + s_ * m * 88 + g * 126 + o * 62
        ball(w, e, (s_, o, n_), (40, 40, 34), 24, (28, 20, 28), DARK)
        w.part = "ear"
        r = h + s_ * m * 118 + o * 112 - g * 10
        w.ring(r, W.unit(g + s_ * m * 0.3), 50, 38, 32, 12, COAT, face="axis")
        w.plate(r, W.unit(g + s_ * m * 0.3), o, (38, 16, 38), WHITE)
        for j in range(3):
            v = W.unit(s_ * m + g * 0.25 + o * (-0.35 + 0.3 * j))
            w.part = "whisker"
            w.rod([hold(h + g * 140 - o * 20 + s_ * m * 50 + v * L, 480, 1132) for L in (40, 80, 120)], 10, 10, 38, W.BLUE, normal=g)


def rabbit(w, c, look_at, k, dom):
    """Sitting up, and not thinking."""
    o = W.unit(Y * 0.9 - W.unit(c) * 0.25)
    g = W.unit(look_at - c)
    g = W.unit(g - o * (g @ o))
    s_ = np.cross(o, g)
    w.part = "rabbit"
    ball(w, c, (s_, o, g), (92 * k, 118 * k, 104 * k), 70, (42 * k, 18, 42 * k), lambda q, d: W.BLUE if q % 9 == 0 else dom)
    h = c + o * 158 * k + g * 40 * k
    ball(w, h, (s_, o, g), (62 * k, 60 * k, 76 * k), 44, (34 * k, 18, 34 * k), dom)
    for m in (-1, 1):
        for i in range(4):
            w.part = "long ear"
            w.plate(h + s_ * m * (30 + 7 * i) * k + o * (68 + 40 * i) * k - g * 14 * i * k, W.unit(g + s_ * m * 0.2), o, (32 * k * (1.15 - 0.2 * abs(i - 1.4)), 20 * k, 38 * k), dom)
        w.part = "stare"
        n_ = W.unit(s_ * m + g * 0.7 + o * 0.3)
        w.ring(h + s_ * m * 54 * k + g * 30 * k + o * 16 * k, n_, 22 * k, 16 * k, 22 * k, 11 * k, DARK, face="axis")
    w.part = "scut"
    ball(w, c - g * 112 * k - o * 60 * k, (s_, o, g), (34 * k, 34 * k, 34 * k), 16, (26 * k, 18, 26 * k), DARK)


def meadow(w):
    rng = np.random.default_rng(9)
    for i in range(130):
        a = rng.uniform(0, math.tau)
        r = 800 * math.sqrt(rng.uniform(0.01, 1))
        p = at(r * math.cos(a), -math.sqrt(1100 ** 2 - r * r), r * math.sin(a))
        w.part = "grass"
        w.plate(p + Y * 24, W.unit(X * math.cos(i) + Z * math.sin(i)), W.unit(Y + X * rng.normal(0, 0.25) + Z * rng.normal(0, 0.25)), (30, 24, 100), W.BLUE if i % 3 == 0 else DARK)


def build(w):
    beast(w)
    for x, y, z, k in ((-60, -740, 420, 1.25), (400, -760, 180, 1.1), (-520, -700, 200, 1.1)):
        rabbit(w, at(x, y, z), LINE(0.6), k, WHITE)
    meadow(w)
    B.first(w, "eye", "nose", "snout", "ear", "head", "whisker", "paw", "leg", "tip", "tail", "white", "coat", "stare", "long ear", "rabbit", "scut", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, -360, 1020).tolist(), "target": at(660, -180, 380).tolist(), "fov": 100},
    "rabbits": {"pos": at(-160, -520, 980).tolist(), "target": at(0, -640, 0).tolist(), "fov": 108},
    "back": {"pos": at(-300, 900, 640).tolist(), "target": at(40, 500, 0).tolist(), "fov": 110},
}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Lupin", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Mouse", "Time"), ("Kestrel", "Charge"), ("Butterfly", "Space"))]
HIVES = []
