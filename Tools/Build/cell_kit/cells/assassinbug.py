"""An assassin bug with all the ants it has eaten stuck on its back, and the core under the heap.

It keeps the skins. A spider that is looking for a bug sees a pile of ants, and thinks better of it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "assassinbug"
SEED = 859
NAME = "It Is Wearing Them"
DESCRIPTION = "An assassin bug eats ants, and then puts them on. It has the core on its back with eight of them stuck over it, and is walking home as if nothing had happened. Fly up over the heap and in between the ants, down past the head with the beak folded under it, and out through the legs. Do not count them from the front."
PARTS = {"nucleus": "Leaveitwithme", "membrane": "Beetlemarch", "cytoplasm": ("Cobweb", "even"), "sky": "Fairyring"}
ORIGIN = {
    "maker": "a living assassin bug, and what is left of eight ants",
    "today": "a creature that has been eaten leaves its prisms where it fell",
    "needs": "a disguise: a hunter that sticks what is left of its meals to its own back, looks like something else to whatever hunts it, and can shed the lot and run",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAF, HUSK, BUG = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


def little_ant(w, c, g, o, k, dom, feet=None, spread=1.0):
    """An ant: c its waist, g the way it looks, o the way its back faces, k its size."""
    s_ = np.cross(o, g)
    for part, x, r, L, n in (("ant chest", 40, 46, 78, 26), ("ant head", 158, 64, 60, 30), ("ant tail", -136, 78, 104, 44)):
        w.part = part
        ball(w, c + g * x * k, (s_, o, g), (r * k, r * k, L * k), n, (46 * k, 22 * k, 46 * k), lambda q, d: dom)
    for m in (-1, 1):
        for j, x in enumerate((86, 40, -4)):
            r = c + g * x * k + s_ * m * 36 * k
            f = feet(m, j) if feet else r + (s_ * m * 170 * spread + g * (110 - 115 * j) - o * 80) * k
            P = B.bezier([r, r + (s_ * m * 80 + o * 80) * k, f + o * 60 * k, f], 14)
            w.part = "ant leg"
            w.rod(W.resample(np.array([hold(q, 480, 1130) for q in P]), 40), 15 * k, 14 * k, 38, LEAF, normal=g)
        w.part = "ant feeler"
        r = c + (g * 206 + s_ * m * 26) * k
        w.rod(W.resample(np.array([hold(q, 480, 1130) for q in B.bezier([r, r + (s_ * m * 64 + o * 60) * k, r + (s_ * m * 80 + g * 110 + o * 10) * k], 10)]), 30), 14 * k, 13 * k, 28, LEAF, normal=o)



def heap(w):
    """Stuck on any way up."""
    for q, d in enumerate(W.fibonacci(12)):
        if d @ Y < -0.34:
            continue
        a, b = W.tangent_pair(d)
        f = q * 2.4
        g = W.unit(a * math.cos(f) + b * math.sin(f))
        k = 1.32 + 0.08 * math.sin(q * 1.7)
        little_ant(w, d * (690 + 40 * math.sin(q * 2.9)), g, d, k, HUSK, spread=0.62)


def body(w):
    b = tube(w, (at(-560, -500, 0), at(-300, -660, 0), at(160, -700, 0), at(620, -480, 0)), [(0, 92), (0.22, 128), (0.32, 104), (0.6, 270), (0.85, 215), (1, 50)], [(0, 76), (0.22, 104), (0.32, 86), (0.6, 100), (0.85, 84), (1, 24)], 32, 42,
             lambda s, f, i, q: ("belly", LEAF if i % 3 == 0 else W.BLUE) if abs(f) > 1.9 else ("rim", LEAF if i % 2 else BUG) if 1.2 < abs(f) and s > 0.4 else ("back", W.BLUE if i in (7, 10) else BUG), lo=560)
    g = W.unit(-X * 0.90 - Y * 0.12 + Z * 0.38)
    up = W.unit(Y - g * (Y @ g))
    s_ = np.cross(up, g)
    r = b.path(0.0)
    H = [r - g * 10, r + g * 110 + up * 40, r + g * 230 + up * 40, r + g * 330 + up * 10]
    h = tube(w, H, [(0, 66), (0.35, 54), (0.6, 88), (1, 44)], [(0, 66), (0.35, 50), (0.6, 84), (1, 38)], 13, 32, lambda s, f, i, q: ("head", W.BLUE if i % 5 == 4 else BUG), back=up, thick=17)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, h.at(0.60, m * 1.25, 10), (s_, up, g), (46, 52, 52), 36, (26, 14, 26), LEAF)
        w.part = "feeler"
        e = h.path(0.92)
        P = B.bezier([e + s_ * m * 34, e + g * 150 + s_ * m * 150 + up * 240, e + g * 60 + s_ * m * 330 + up * 420, e + g * 190 + s_ * m * 470 + up * 330], 30)
        for i, p in enumerate(W.resample(np.array([hold(q, 500, 1115) for q in P]), 40)[1:-1]):
            w.plate(p, W.unit(p), W.unit(P[min(29, 2 * i + 2)] - P[min(28, 2 * i)]), (20, 18, 33), LEAF if i % 4 == 3 else BUG)
        for j, (s, fx, fy, fz) in enumerate(((0.12, -760, -760, 330), (0.30, -260, -930, 520), (0.42, 520, -820, 560))):
            p = b.at(s, m * 1.7, -6)
            foot = hold(at(fx, fy, m * fz), 500, 1090)
            k = hold((p + foot) / 2 + at((-130, -40, 170)[j], 260 - 40 * j, m * 230), 540, 1100)
            tube(w, (p, p + (k - p) * 0.7 + Y * 40, k, k + (foot - k) * 0.5 + Z * m * 50, foot), [(0, 46), (0.5, 31), (1, 13)], [(0, 46), (0.5, 31), (1, 13)], 21, 30, lambda u, a, i, q: ("leg", LEAF if i in (6, 7, 14) else BUG), lo=500, hi=1115, thick=15)
    e = h.path(1.0)                                                        # the beak, folded under
    R = B.bezier([e, e + g * 90 - up * 20, e + g * 70 - up * 170, e - g * 90 - up * 170], 20)
    w.part = "beak"
    w.rod(W.resample(np.array([hold(p, 480, 1120) for p in R]), 32), 40, 38, 31, LEAF, normal=s_, taper=lambda t: 1.2 - 0.85 * t)


def ground(w):
    """Leaf litter."""
    for q, d in enumerate(W.fibonacci(150)):
        if d @ Y > -0.66:
            continue
        c = d * (1068 + 16 * math.sin(q * 2.3))
        a, b = W.tangent_pair(d)
        f = q * 2.1
        g = W.unit(a * math.cos(f) + b * math.sin(f))
        s_ = np.cross(d, g)
        for i in range(5):
            wd = (40, 96, 116, 88, 32)[i]
            for t in (-1, 1):
                p = c + g * 44 * (i - 2) + s_ * t * wd / 4 - d * 14
                if 480 < np.linalg.norm(p) < 1128:
                    w.part = "leaf"
                    w.plate(p, W.unit(d - s_ * t * 0.35), g, (wd / 2 * 0.86, 14, 38), LEAF if q % 3 else W.BLUE)


def build(w):
    body(w)
    heap(w)
    ground(w)
    B.first(w, "eye", "beak", "head", "feeler", "ant head", "ant chest", "ant tail", "leg", "rim", "back", "belly", "ant leg", "ant feeler", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-330, 80, 1120).tolist(), "target": at(-20, -40, 0).tolist(), "fov": 114},
    "face": {"pos": at(-1000, -260, 560).tolist(), "target": at(-640, -400, 60).tolist(), "fov": 92},
    "heap": {"pos": at(200, 1000, 560).tolist(), "target": at(0, 120, 0).tolist(), "fov": 106},
    "behind": {"pos": at(1010, -60, 560).tolist(), "target": at(120, -200, 0).tolist(), "fov": 106},
}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "PixieCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Morel", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Mass"), ("Ant", "Charge"), ("WhipSpider", "Space"), ("Beetle", "Time"))]
HIVES = []
