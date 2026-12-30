"""A manatee holding the core in her flippers and trying it with her lips, with her calf above.

She eats greens all day and this is round and has turned up in the river. It might be a sort of lettuce.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "manatee"
SEED = 937
NAME = "Worth a Nibble"
DESCRIPTION = "A manatee weighs as much as a car and lives on salad. She has found the core, taken hold of it with both flippers and is feeling it all over with her lips to see if it is one. Her calf is waiting to hear. Fly in under her chin and between her flippers, along that enormous belly, and up round the paddle at the end."
PARTS = {"nucleus": "Paddlefaster", "membrane": "Bigtank", "cytoplasm": ("Slowlane", "streams"), "sky": "Moonroad"}
ORIGIN = {
    "maker": "a living manatee and her calf, in warm water",
    "today": "a creature knows at once whether a thing is food",
    "needs": "a creature that tries things: it takes hold of something new, feels it all over for a while, and either eats it or carries it about",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WEED, HIDE, LIPS = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def cow(w, P, k, dom, reach=None):
    """One manatee along P, tail first."""
    b = tube(w, P, [(0, 40 * k), (0.10, 74 * k), (0.28, 180 * k), (0.52, 268 * k), (0.74, 236 * k), (0.88, 176 * k), (1, 150 * k)], [(0, 34 * k), (0.10, 64 * k), (0.28, 168 * k), (0.52, 246 * k), (0.74, 216 * k), (0.88, 168 * k), (1, 146 * k)], int(40 * k ** 0.45), 58 * k ** 0.6,
             lambda s, f, i, q: ("body", W.BLUE if (i % 6 == 5 and abs(f) > 0.7) or (3 * i + q) % 19 == 0 else dom), lo=505, hi=1135, thick=4.8)
    e, z, o, s_ = b.frame(0.02)
    for i in range(7):                                                     # the paddle
        x = 40 + 46 * i
        wd = 235 * math.sin(math.pi * (0.16 + 0.76 * i / 6)) ** 0.6
        n = max(2, int(2 * wd * k / 54))
        for j in range(n):
            y = (2 * (j + 0.5) / n - 1) * wd
            w.part = "paddle"
            c = e - z * x * k + s_ * y * k
            if np.linalg.norm(c) < 1130:
                w.plate(c, o, z, (2 * wd * k / n * 0.86, 13 * k, 40 * k), W.BLUE if i == 2 else dom)
    e, z, o, s_ = b.frame(0.985)                                           # the face
    k0, k = k, 1.42 * k
    h = e + z * 70 * k
    w.part = "head"
    ball(w, h, (s_, o, z), (128 * k, 118 * k, 138 * k), int(130 * k ** 0.5), (46 * k ** 0.7, 12 * k ** 0.5, 46 * k ** 0.7), lambda q, d: W.BLUE if q % 11 == 0 else dom)
    for m in (-1, 1):
        w.part = "lips"                                                    # two fat halves, all bristle
        c = h + z * 138 * k - o * 42 * k + s_ * m * 58 * k
        ball(w, c, (s_, o, z), (70 * k, 84 * k, 66 * k), int(56 * k ** 0.5), (36 * k ** 0.7, 34 * k ** 0.5, 36 * k ** 0.7), LIPS)
        w.part = "bristle"
        for i in range(7):
            d = W.unit(z * 0.7 + s_ * m * (0.35 + 0.12 * (i % 3)) - o * (0.5 - 0.24 * i))
            w.plate(c + d * 112 * k, s_, d, (16, 16, 44 * k), LIPS)
        w.part = "nose"
        w.ring(h + z * 124 * k + o * 62 * k + s_ * m * 30 * k, W.unit(z + o), 17 * k, 15 * k, 14, 6, W.BLUE, face="axis")
        w.part = "eye"
        q = h + s_ * m * 118 * k + o * 34 * k + z * 34 * k
        ball(w, q, (s_, o, z), (22 * k, 22 * k, 22 * k), 14, (18 * k, 11, 18 * k), LIPS)
        r = b.at(0.80, m * 1.95, 0)                                        # the flippers
        if reach:
            K = reach(m)
        else:
            K = [r + (s_ * m * 0.8 - o * 0.7 - z * 0.3) * 80 * k0, r + (s_ * m * 0.8 - o * 0.7 - z * 0.6) * 190 * k0]
    return b



def cow(w, P, k, dom, reach=None):
    """One manatee along P, tail first."""
    b = tube(w, P, [(0, 40 * k), (0.10, 74 * k), (0.28, 180 * k), (0.52, 268 * k), (0.74, 236 * k), (0.88, 176 * k), (1, 150 * k)], [(0, 34 * k), (0.10, 64 * k), (0.28, 168 * k), (0.52, 246 * k), (0.74, 216 * k), (0.88, 168 * k), (1, 146 * k)], int(40 * k ** 0.45), 58 * k ** 0.6,
             lambda s, f, i, q: ("body", W.BLUE if (i % 6 == 5 and abs(f) > 0.7) or (3 * i + q) % 19 == 0 else dom), lo=505, hi=1135, thick=4.8)
    e, z, o, s_ = b.frame(0.02)
    for i in range(7):                                                     # the paddle
        x = 40 + 46 * i
        wd = 235 * math.sin(math.pi * (0.16 + 0.76 * i / 6)) ** 0.6
        n = max(2, int(2 * wd * k / 54))
        for j in range(n):
            y = (2 * (j + 0.5) / n - 1) * wd
            w.part = "paddle"
            c = e - z * x * k + s_ * y * k
            if np.linalg.norm(c) < 1130:
                w.plate(c, o, z, (2 * wd * k / n * 0.86, 13 * k, 40 * k), W.BLUE if i == 2 else dom)
    e, z, o, s_ = b.frame(0.985)                                           # the face
    k0, k = k, 1.42 * k
    h = e + z * 70 * k
    w.part = "head"
    ball(w, h, (s_, o, z), (128 * k, 118 * k, 138 * k), int(130 * k ** 0.5), (46 * k ** 0.7, 12 * k ** 0.5, 46 * k ** 0.7), lambda q, d: W.BLUE if q % 11 == 0 else dom)
    for m in (-1, 1):
        w.part = "lips"                                                    # two fat halves, all bristle
        c = h + z * 138 * k - o * 42 * k + s_ * m * 58 * k
        ball(w, c, (s_, o, z), (70 * k, 84 * k, 66 * k), int(56 * k ** 0.5), (36 * k ** 0.7, 34 * k ** 0.5, 36 * k ** 0.7), LIPS)
        w.part = "bristle"
        for i in range(7):
            d = W.unit(z * 0.7 + s_ * m * (0.35 + 0.12 * (i % 3)) - o * (0.5 - 0.24 * i))
            w.plate(c + d * 112 * k, s_, d, (16, 16, 44 * k), LIPS)
        w.part = "nose"
        w.ring(h + z * 124 * k + o * 62 * k + s_ * m * 30 * k, W.unit(z + o), 17 * k, 15 * k, 14, 6, W.BLUE, face="axis")
        w.part = "eye"
        q = h + s_ * m * 118 * k + o * 34 * k + z * 34 * k
        ball(w, q, (s_, o, z), (22 * k, 22 * k, 22 * k), 14, (18 * k, 11, 18 * k), LIPS)
        r = b.at(0.80, m * 1.95, 0)                                        # the flippers
        if reach:
            K = reach(m)
        else:
            K = [r + (s_ * m * 0.8 - o * 0.7 - z * 0.3) * 80 * k0, r + (s_ * m * 0.8 - o * 0.7 - z * 0.6) * 190 * k0]
        tube(w, [r] + [hold(q, 505, 1120) for q in K], [(0, 46 * k), (0.5, 62 * k), (0.85, 74 * k), (1, 40 * k)], [(0, 36 * k), (0.5, 26 * k), (1, 15 * k)], max(6, int(13 * k)), 40 * k ** 0.6,
             lambda s, f, i, q: ("nail", LIPS) if s > 0.88 else ("flipper", W.BLUE if i % 5 == 4 else dom), lo=490, hi=1130)
    return b


def weed(w, b):
    """She has been still for long enough that some of it grows on her."""
    for i in range(34):
        s, f = 0.22 + 0.55 * ((i * 0.618) % 1), 1.2 * math.sin(i * 2.4)
        p, o = b.at(s, f, 14), b.out(s, f)
        for j in range(3):
            q = p + o * (20 + 36 * j) + X * 9 * math.sin(i + j)
            if 520 < np.linalg.norm(q) < 1130:
                w.part = "moss"
                w.plate(q, np.cross(o, Z + X * 0.3), W.unit(o + X * 0.3 * math.sin(i + j)), (30 - 6 * j, 24, 34), WEED)


def bed(w):
    """Eel grass, and what is left of breakfast."""
    for q, d in enumerate(W.fibonacci(430)):
        if d @ Y > -0.72:
            continue
        a, b = W.tangent_pair(d)
        n = 3 + q % 4
        g = W.unit(-d + a * 0.35 * math.sin(d @ X * 9 + 1) + b * 0.12)
        for j in range(n):
            c = d * 1108 + g * (40 * j + 10) + a * 14 * math.sin(j * 0.9 + q)
            if np.linalg.norm(c) < 470:
                break
            w.part = "grass"
            w.plate(c, b, W.unit(g + a * 0.2 * math.cos(j * 0.9 + q)), (36, 34, 38), WEED if (q + j) % 6 else W.BLUE)


def build(w):
    def reach(m):
        return [at(560, -430, 200 + m * 330), at(330, -210, 60 + m * 510), at(90, -130, 20 + m * 545)]
    b = cow(w, (at(-930, -40, -130), at(-760, -440, -80), at(-430, -730, 0), at(20, -825, 60), at(450, -700, 120), at(730, -370, 160), at(752, -120, 175), at(650, 40, 190)), 1.0, HIDE, reach)
    cow(w, (at(-480, 600, 330), at(-300, 760, 300), at(-60, 830, 260), at(150, 790, 230), at(280, 700, 230)), 0.56, HIDE)
    weed(w, b)
    bed(w)
    B.first(w, "eye", "lips", "nose", "nail", "head", "flipper", "paddle", "body", "moss", "bristle", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-40, 60, 1165).tolist(), "target": at(0, -30, 0).tolist(), "fov": 118},
    "face": {"pos": at(330, 330, 1010).tolist(), "target": at(560, 0, 160).tolist(), "fov": 92},
    "tail": {"pos": at(-1040, 60, 420).tolist(), "target": at(-120, -240, 0).tolist(), "fov": 108},
    "calf": {"pos": at(-460, 980, 420).tolist(), "target": at(60, 480, 100).tolist(), "fov": 104},
}
FLORA = [
    {"species": "WaterHyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GiantPad", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Manatee", "Mass"), ("Manatee", "Time"), ("Heron", "Space"), ("Turtle", "Charge"))]
HIVES = []
