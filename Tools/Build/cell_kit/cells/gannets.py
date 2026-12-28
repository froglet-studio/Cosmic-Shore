"""Nine gannets going into the sea at once, wings shut, all of them aimed at the core.

They hit the water at sixty miles an hour and they do not blink.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "gannets"
SEED = 1021
NAME = "Everybody Had the Same Idea"
DESCRIPTION = "A gannet folds up in the air and goes into the sea like a dart. When one goes they all go. Here are nine of them, a moment after the splash, every one pointed at the core, and the fish leaving underneath in all directions. Fly down beside one from the ring it made in the water to the tip of its bill, and out between the fish."
PARTS = {"nucleus": "Pelicanpost", "membrane": "Doorstomanual", "cytoplasm": ("Quayside", "streams"), "sky": "Tallships"}
ORIGIN = {
    "maker": "living gannets and a shoal of living fish",
    "today": "each hunter finds its own food",
    "needs": "a signal: when one hunter commits, every other of its kind that can see it goes for the same place at the same moment",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SEA, BIRD, GOLD = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def gannet(w, d, k, r0, roll):
    """A dart with its bill at r0 from the middle, pointing in along -d."""
    d = W.unit(d)
    g = -d
    o = W.unit(Z * math.cos(roll) + X * math.sin(roll) - d * ((Z * math.cos(roll) + X * math.sin(roll)) @ d))
    s_ = np.cross(o, g)
    tip = d * r0
    w.part = "bill"
    for m in (-1, 1):
        w.rod([tip + d * L * k + o * m * 10 * k for L in (0, 30, 60, 90)], 33 * k, 15 * k, 28 * k, W.BLUE, normal=o, taper=lambda t: 0.5 + 0.8 * t)
    h = tip + d * 142 * k
    w.part = "head"
    ball(w, h, (s_, o, g), (46 * k, 46 * k, 66 * k), 44, (27 * k, 20, 27 * k), GOLD)
    for m in (-1, 1):
        w.part = "eye"
        w.plate(h + s_ * m * 50 * k + g * 24 * k, s_ * m, g, (22 * k, 18, 22 * k), W.BLUE)
    P = [tip + d * L * k for L in (196, 300, 420, 540)]
    b = tube(w, P, [(0, 46 * k), (0.35, 82 * k), (0.7, 66 * k), (1, 22 * k)], [(0, 46 * k), (0.35, 82 * k), (0.7, 62 * k), (1, 20 * k)], 9, 38 * k, lambda s, f, i, q: ("bird", W.BLUE if (3 * i + q) % 11 == 0 else BIRD), back=o, lo=480, hi=1135, thick=9)
    for m in (-1, 1):                                                      # wings folded back past the tail
        sh = tip + d * 250 * k + s_ * m * 84 * k
        el = tip + d * 400 * k + s_ * m * 158 * k
        en = tip + d * 640 * k + s_ * m * 62 * k
        R = np.array([hold(p, 480, 1130) for p in B.bezier([sh, el, el + d * 120 * k, en], 13)])
        n = len(R)
        for i in range(n - 1):
            g_ = W.unit(R[i + 1] - R[i])
            L = np.linalg.norm(R[i + 1] - R[i])
            if L < 12:
                continue
            for j in range(3):
                w.part = "wing"
                w.plate((R[i] + R[i + 1]) / 2 - s_ * m * 30 * k * j + o * 8 * j, W.unit(o + s_ * m * 0.25), g_, (27 * k, 9, L * 0.86), GOLD if i > n * 0.62 else W.BLUE if j == 0 and i % 3 == 0 else BIRD)
    for j in range(16):                                                    # the air it took down with it
        a = j * 2.4
        L = (330 + 26 * j) * k
        rr = (128 + 4.5 * j) * k
        p = tip + d * L + (s_ * math.cos(a) + o * math.sin(a)) * rr
        if np.linalg.norm(p) < 1120:
            w.part = "bubble"
            w.plate(p, W.unit(p - tip - d * L), d, (18 + (j % 4) * 6, 30, 18 + (j % 4) * 6), SEA)
    c = d * min(1085, r0 + 660 * k)                                         # and the hole it left in the top
    for r, wd in ((104 * k, 30), (160 * k, 24)):
        w.part = "splash"
        n = max(9, int(math.tau * r / 46))
        for q in range(n):
            f = math.tau * q / n
            v = s_ * math.cos(f) + o * math.sin(f)
            p = c + v * r
            if np.linalg.norm(p) < 1150:
                w.plate(p, W.unit(d + v * 0.4), W.unit(np.cross(d, v)), (wd, 44, 36), SEA if q % 3 else W.BLUE)


def shoal(w):
    for i, d in enumerate(W.fibonacci(120)):
        if d @ Y > -0.12:
            continue
        r = 560 + 420 * ((i * 0.618) % 1.0)
        p = d * r
        g = W.unit(d + W.unit(np.cross(d, Y)) * 0.45 * math.sin(i))
        o = W.unit(Y - g * (Y @ g))
        s_ = np.cross(o, g)
        w.part = "fish"
        for L, h_ in ((50, 24), (18, 46), (-16, 38), (-46, 18), (-72, 44)):
            w.plate(p + g * L, s_, g, (h_, 24, 29), GOLD if L != 18 else W.BLUE)


def build(w):
    for a, z, k, r0, roll in ((-1.42, 0.30, 0.86, 520, 0.1), (-1.02, 0.55, 0.92, 545, -0.4), (-0.60, 0.05, 0.86, 520, 0.5), (-0.22, 0.75, 0.90, 550, 0.0), (0.16, 0.10, 0.88, 520, 0.8),
                              (0.55, 0.62, 0.92, 540, 0.3), (0.95, 0.15, 0.86, 520, -0.3), (1.36, 0.50, 0.88, 530, 0.0), (0.2, -0.95, 0.88, 530, 0.4)):
        gannet(w, at(math.sin(a), math.cos(a), z), k, r0, roll)
    shoal(w)
    B.first(w, "eye", "bill", "head", "bird", "wing", "fish", "splash", "bubble")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 90, 1165).tolist(), "target": at(0, 100, 0).tolist(), "fov": 120},
    "dart": {"pos": at(-160, 420, 1060).tolist(), "target": at(260, 520, 330).tolist(), "fov": 92},
    "under": {"pos": at(-420, -560, 860).tolist(), "target": at(40, 180, 60).tolist(), "fov": 108},
    "above": {"pos": at(-260, 960, -560).tolist(), "target": at(0, 160, 0).tolist(), "fov": 108},
}
FLORA = [
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.0},
    {"species": "SeaFan", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Halimeda", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Time"), ("Gull", "Space"), ("Mola", "Mass"), ("Tern", "Charge"))]
HIVES = []
