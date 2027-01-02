"""A koala asleep on the core, in the fork of a gum tree. It was up for four hours.

It eats one thing, which is poisonous and has nothing in it, and it has arranged its day accordingly.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "koala"
SEED = 709
NAME = "Not Before Thursday"
DESCRIPTION = "A koala has its arms and legs round the core and its chin on top, and is fast asleep. Koalas sleep for twenty hours a day, and this one is behind. Fly round the edges of its ears, past the big smooth nose, and down among the gum leaves. You may be as loud as you like."
PARTS = {"nucleus": "Movealongplease", "membrane": "Shoal", "cytoplasm": ("Bedtime", "even"), "sky": "Nothingtoday"}
ORIGIN = {
    "maker": "a living koala and a tree that did its best to be left alone",
    "today": "sleep is something that happens to a creature for a moment",
    "needs": "a sleeper: a creature that spends nearly all of its life holding on to one thing with its eyes shut, and that everything else can live round",
}
Y = W.unit(np.array([0.08, 0.98, 0.14]))
Z = W.unit(np.array([0.10, 0.0, -0.99]) - Y * (np.array([0.10, 0.0, -0.99]) @ Y))
X = np.cross(Y, Z)
FUR, NOSE, GUM = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


def head(w):
    c = at(20, 690, 180)
    look = W.unit(Z * 0.93 - Y * 0.24 + X * 0.05)
    up = W.unit(Y * 0.97 + X * 0.20 - look * ((Y * 0.97 + X * 0.20) @ look))
    x = np.cross(up, look)
    ax = (x, up, look)
    w.part = "nose"
    for i in range(6):                                                     # the nose, which is most of it
        for t in (-1, 0, 1):
            wd = (58, 80, 90, 88, 78, 54)[i]
            u = -98 + 38 * i
            w.plate(c + look * (262 - 14 * abs(t) - 0.0022 * u * u) + up * (u - 14) + x * t * wd * 0.68, W.unit(look + x * t * 0.55 + up * u * 0.0035), up, (wd * 0.66, 26, 35), NOSE)
    for m in (-1, 1):
        w.part = "lid"                                                     # shut
        E = [c + x * m * (92 + 26 * j) + up * (50 - 15 * math.sin(math.pi * j / 4)) + look * (232 - 9 * j - 1.7 * j * j) for j in range(5)]
        w.rod(E, 18, 20, 24, NOSE, normal=look)
        for j in range(1, 5):
            w.plate(E[j] - up * 26 + look * 4, W.unit(look + x * m * 0.4), up, (11, 12, 26), NOSE)
        w.part = "nostril"
        w.plate(c + look * 272 - up * 100 + x * m * 34, look - up * 0.3, up + x * m * 0.4, (17, 14, 32), W.BLUE)
        # ears: a disc, a pale middle and a great deal of fringe
        q = c + x * m * 330 + up * 168 - look * 40
        n = W.unit(look + x * m * 0.30)
        a, b = W.tangent_pair(n)
        w.part = "inner"
        w.ring(q + n * 14, n, 34, 44, 16, 6, W.BLUE, face="axis")
        w.ring(q + n * 12, n, 84, 44, 16, 13, W.BLUE, face="axis")
        w.part = "ear"
        w.ring(q, n, 136, 48, 22, 19, FUR, face="axis")
        w.part = "fringe"
        for j in range(30):
            f = math.tau * j / 30
            d = a * math.cos(f) + b * math.sin(f)
            if d @ (x * m * 0.9 - up * 0.2) < -0.72:
                continue
            L = 74 + 22 * math.sin(j * 2.4)
            p = q + d * (166 + L / 2) + n * 14 * math.sin(j * 1.7)
            if np.linalg.norm(p) < 1120:
                w.plate(p, n + d * 0.2, d + np.cross(n, d) * 0.12 * math.sin(j * 3.3), (24, 14, L), FUR if j % 4 else W.BLUE)
    w.part = "head"
    for q, d in enumerate(W.fibonacci(520)):
        if d[1] < -0.9 or d[2] < -0.85:
            continue
        out = W.unit(x * d[0] / 282 + up * d[1] / 238 + look * d[2] / 226)
        pale = d[1] < -0.45 and d[2] > 0.1
        w.part = "chin" if pale else "head"
        w.plate(c + x * d[0] * 282 + up * d[1] * 238 + look * d[2] * 226, out, W.unit(up - out * (up @ out) + x * 1e-3), (42, 19, 48), W.BLUE if pale else FUR)


def limbs(w):
    fur = lambda s, f, i, q: W.BLUE if (3 * i + 5 * q) % 19 == 0 else FUR
    for m in (-1, 1):
        for name, P, r, sd in (("arm", (at(m * 330, 470, -170), at(m * 820, 330, 20), at(m * 800, -40, 420), at(m * 250, -30, 570)), (150, 118, 84), 3),
                               ("leg", (at(m * 300, -470, -360), at(m * 860, -620, -60), at(m * 820, -560, 440), at(m * 270, -460, 570)), (190, 140, 88), 7)):
            b = B.Body(B.path([hold(p, 580, 1010) for p in B.bezier(P, 40)], 30), [(0, r[0]), (0.45, r[1]), (1, r[2])], [(0, r[0]), (0.45, r[1]), (1, r[2] * 0.8)], back=Z)
            w.part = name
            B.tufts(w, b, 23, 48, fur, along=1, out=0.13, long=1.5, thick=14, seed=sd + m)
            c, g = b.path(1.0), W.unit(b.path(1.0) - b.path(0.93))
            o = W.unit(c - g * (c @ g))
            s_ = np.cross(o, g)
            for j in range(4):
                a = (j - 1.5) * 0.34
                d = W.unit(g * math.cos(a) + s_ * math.sin(a))
                w.part = "claw"
                w.rod([hold(c + s_ * (j - 1.5) * 36 + d * e - o * 0.0011 * e * e, 478, 1120) for e in (66, 102, 136, 166)], 24, 23, 34, NOSE, normal=o, taper=lambda v: 1.25 - 0.7 * v)
    w.part = "back"
    for q, d in enumerate(W.fibonacci(620)):
        if d[2] > 0.10:
            continue
        p = at(d[0] * 560, 30 + d[1] * 760, -230 + d[2] * 660)
        out = W.unit(X * d[0] / 560 + Y * d[1] / 760 + Z * d[2] / 660)
        if 520 < np.linalg.norm(p) < 1110:
            w.plate(p, out, W.unit(-Y - out * (-Y @ out) + out * 0.12), (58, 14, 78), W.BLUE if q % 17 == 0 else FUR)


def gum(w):
    """The fork, and leaves that hang edge down so that nobody gets any shade."""
    bark = lambda s, f, i, q: ("bark", W.BLUE if math.sin(i * 0.9 + 2.2 * math.sin(f)) > 0.72 else NOSE)
    tube(w, (at(40, -1000, 60), at(10, -900, 30), at(0, -800, 0), at(0, -700, -20)), [(0, 190), (1, 150)], [(0, 190), (1, 150)], 6, 58, bark, back=Z, lo=600, hi=1080, thick=22)
    for m, P in ((1, (at(60, -800, 0), at(560, -900, 0), at(1010, -460, -60), at(1030, 160, -100), at(840, 640, -120))), (-1, (at(-60, -800, 0), at(-540, -900, 0), at(-1010, -500, -20), at(-1030, -40, -100), at(-960, 420, -140)))):
        b = tube(w, P, [(0, 112), (0.5, 72), (1, 34)], [(0, 112), (0.5, 72), (1, 34)], 32, 46, bark, back=Z, lo=640, hi=1050, thick=20)
        for k in range(15):
            s = 0.22 + 0.76 * k / 14
            p, z, u, v = b.frame(s)
            o = W.unit(u * math.cos(k * 2.4) + v * math.sin(k * 2.4) + Z * 1.1)
            stalk = hold(p + o * (b.wide(s) + 60), 520, 1060)
            w.part = "twig"
            w.rod([p + o * (b.wide(s) + 14), stalk], 13, 12, 30, NOSE, normal=Z)
            if k % 3 == 1:                                                 # and it is in flower
                w.part = "blossom"
                e = stalk + Z * 40
                for j, d in enumerate(W.fibonacci(38)):
                    if d[1] > -0.5 and 520 < np.linalg.norm(e + d * 62) < 1110:
                        w.plate(e + d * 62, np.cross(d, X + Y * 0.3), d, (15, 13, 74), NOSE if j % 3 else W.BLUE)
            for j in range(3):                                             # a sickle, hanging
                side = W.unit(X * math.cos(k + 2.1 * j) + Z * math.sin(k + 2.1 * j))
                n = np.cross(side, Y)
                for i in range(7):
                    t = (i + 0.5) / 7
                    q = stalk - Y * 236 * t + side * (30 + 92 * math.sin(1.9 * t))
                    if 500 < np.linalg.norm(q) < 1125:
                        w.part = "leaf"
                        w.plate(q, n, -Y * 236 + side * 92 * 1.9 * math.cos(1.9 * t), (66 * math.sin(math.pi * (0.10 + 0.86 * t)) + 6, 20, 36), GUM if j else W.BLUE)


def build(w):
    head(w)
    limbs(w)
    gum(w)
    B.first(w, "nose", "lid", "nostril", "inner", "ear", "claw", "fringe", "chin", "head", "arm", "leg", "back", "twig", "leaf", "bark", "blossom")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 60, 1160).tolist(), "target": at(0, 20, 0).tolist(), "fov": 110},
    "face": {"pos": at(-60, 640, 1060).tolist(), "target": at(20, 660, 200).tolist(), "fov": 86},
    "ear": {"pos": at(900, 640, 620).tolist(), "target": at(240, 640, 120).tolist(), "fov": 92},
    "leaves": {"pos": at(-560, -360, 960).tolist(), "target": at(-560, -240, -100).tolist(), "fov": 100},
}
FLORA = [
    {"species": "Banksia", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fuchsia", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Koala", "Mass"), ("Koala", "Space"), ("Moth", "Time"), ("Macaw", "Charge"))]
HIVES = []
