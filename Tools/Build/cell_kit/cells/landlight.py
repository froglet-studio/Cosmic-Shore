"""The lamp room of a lighthouse, standing in a wood, with the core for a lamp and rings of glass round it.

The sea went out one evening and has not come back. The light is kept going, in case.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.stavechurch import fir

KEY = "landlight"
SEED = 1831
NAME = "In Case It Comes Back"
DESCRIPTION = "The sea went out one evening, further than usual, and a wood came up where it had been. The keeper has written it down every night since, under Remarks. The glass is cut in rings, each one leaning a little, so that all the light goes the same way. Fly in through the bull's eye, round the core, and out over the rail. The trees have learned to look the other way when it comes round."
ORIGIN = {
    "maker": "a man who worked out that a lens is only its edges",
    "today": "every prism in a cell is lit by its own colour",
    "needs": "a dead flora of cut glass, that gathers what the core gives off and sends it out as one beam",
}
U = W.unit(np.array([-0.08, 0.99, 0.07]))
G = W.unit(np.array([0.68, 0.11, 0.72]) - U * (np.array([0.68, 0.11, 0.72]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 940.0


def land(s, g):
    r = math.hypot(s, g)
    return -min(DEEP + 14 * math.sin(s / 105) * math.cos(g / 95), math.sqrt(max(1.0, 1135 ** 2 - r * r)))


def fern(w, p, up, m, L, dom):
    """A shuttlecock of fronds, each with its pinnae in pairs."""
    for q in range(6):
        h = T.round_about(up, 1.047 * q + m)
        b = [p + up * L * 0.8 * math.sin(1.9 * t) + h * L * t for t in np.linspace(0.05, 1, 6)]
        if max(np.linalg.norm(x) for x in b) > 1140 or min(np.linalg.norm(x) for x in b) < 450:
            continue
        w.rod(b, 11, 11, L * 0.25, dom)
        for k, (x, y) in enumerate(zip(b[1:], b)):
            for z in (-1, 1):
                d = W.unit(np.cross(up, h) * z + W.unit(x - y) * 0.5)
                e = L * 0.21 * (1 - 0.13 * k)
                w.plate(x + d * e, W.unit(np.cross(d, x - y)), d, (L * 0.075, 11, e), dom)


def floor(w, turf, n=560, seed=0.0, skip=0.0):
    for m in range(n):
        a, r = m * W.GOLDEN + seed, 1105 * math.sqrt((m + 0.5) / n)
        s, g = r * math.cos(a), r * math.sin(a)
        if r < skip:
            continue
        up = W.unit(U - P(s, 0, g) / 1140 * (0.9 if r > 780 else 0.1))
        p = P(s, land(s, g), g)
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 6, 66), turf)
        if m % 50 == 0:
            w.sow(p + up * 14, up, W.BED)


def tree(w, foot, H, girth, bark, leaves, k, low=0.45, n=22, L=230):
    """A broad tree of the wood's edge: a trunk, boughs, and leaves in sprays."""
    lean = T.round_about(U, k * 2.1) * 0.10
    f = lambda t: foot + (U + lean * t) * H * t + T.round_about(U, k) * 18 * math.sin(5 * t)
    path = [p for p in (f(t) for t in np.linspace(0, 1, 13)) if np.linalg.norm(p) < 1120]
    T.stem(w, path, lambda t: girth * (1 - 0.62 * t), 8, 64, bark, thick=15, furrow=0.10)
    m = len(path) - 1
    for q in range(n):
        x = low + (0.99 - low) * q / (n - 1)
        p = path[int(m * x)]
        o = T.round_about(U, q * W.GOLDEN + k)
        d = W.unit(o + U * 0.55)
        e = L * (1.15 - 0.6 * abs(x - 0.72) / 0.3)
        b = [p + d * e * t - U * e * 0.22 * t * t for t in np.linspace(0, 1, 5)]
        if any(not 640 < np.linalg.norm(y) < 1135 or not clear(y, 280) for y in b):
            continue
        w.rod(b, 15, 13, e / 4.2, bark)
        for j, y in enumerate(b[1:]):
            for z in (-1, 1):
                h = W.unit(np.cross(U, o) * z + d * 0.6)
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=8)


SIDES = 6


def build(w):
    leaf_, glass, iron = W.TEAMS
    o_ = lambda a: P(math.sin(a), 0, math.cos(a))
    w.part = "lens"                                             # six panels, each a bull's eye in rings of prisms
    F_ = 500.0
    for q in range(SIDES):
        n = o_(math.tau * q / SIDES)
        x = np.cross(U, n)
        half = F_ * math.tan(math.pi / SIDES) - 8
        for r, k_ in ((52, 11), (92, 19), (132, 27), (172, 35), (212, 43), (252, 51)):
            lean = 0.12 + r / 420
            for k in range(k_):
                a = math.tau * (k + 0.5) / k_
                d = x * math.cos(a) + U * math.sin(a)
                if q == 0 and r < 200:                          # one bull's eye has gone: that is the way in
                    continue
                w.plate(n * F_ + d * r, W.unit(n + d * lean), np.cross(n, d), (29, 20, math.tau * r / k_ * 0.93), glass)
        for z in (-1, 1):                                       # and the prisms above and below, that catch the rest
            for j in range(6):
                u = 300 + 46 * j
                r = F_ - 10 - 30 * j - 2.4 * j * j
                hw = r * math.tan(math.pi / SIDES) - 6
                m = 7 - j // 2
                for i in range(m):
                    w.plate(n * r + U * z * u + x * hw * (2 * (i + 0.5) / m - 1), W.unit(n * 0.7 + U * z * (0.5 + 0.12 * j)), x, (34, 20, 2 * hw / m * 0.94), glass)
        e = o_(math.tau * (q + 0.5) / SIDES)                    # the brass that holds them
        w.rod([e * (F_ / math.cos(math.pi / SIDES) + 6) + U * u for u in np.linspace(-296, 296, 14)], 24, 24, 43, iron)
        for z in (-1, 1):
            w.rod([e * ((F_ - 10 - 30 * j - 2.4 * j * j) / math.cos(math.pi / SIDES) + 14) + U * z * (300 + 46 * j) for j in np.linspace(0, 5.4, 8)], 20, 20, 40, iron)
    # the room: a floor, a rail, posts and a roof
    w.part = "gallery"
    R = 800
    for r, wd in ((650, 88), (742, 84), (826, 74)):
        k_ = int(math.tau * r / 80)
        for k in range(k_):
            o = o_(math.tau * (k + 0.5) / k_)
            w.plate(o * r - U * 520, U, np.cross(U, o), (wd, 14, math.tau * r / k_ * 0.94), iron if (k + r) % 5 else leaf_)
    for u, wd in ((-430, 17), (-360, 17), (-290, 28)):
        k_ = 88
        for k in range(k_):
            o = o_(math.tau * (k + 0.5) / k_)
            w.plate(o * (R + 34) + U * u, U, np.cross(U, o), (wd, 17, math.tau * (R + 34) / k_ * 0.95), iron)
    for k in range(24):
        o = o_(math.tau * k / 24)
        w.rod([o * (R + 34) + U * u for u in np.linspace(-505, -300, 6)], 18, 18, 38, iron)
    w.part = "roof"
    n_ = 48
    def roof(v, a):
        return o_(a) * (690 * math.cos(1.44 * v) ** 0.9 + 6) + U * (520 + 390 * math.sin(1.44 * v))
    T.sheet(w, roof, np.linspace(0, 1, 9), np.linspace(0, math.tau, n_ + 1), lambda i, j: iron if j % 6 == 0 else leaf_, thick=11, skip=lambda i, j: 2 <= i <= 4 and j in (20, 21, 22, 26, 27))
    for k in range(n_):
        o = o_(math.tau * (k + 0.5) / n_)
        w.plate(o * 704 + U * 512, o, np.cross(U, o), (34, 24, math.tau * 704 / n_ * 0.95), iron)
    T.turned(w, U * 920, U, lambda t: (84 * math.sin(math.pi * (0.1 + 0.8 * t)), 120 * t), 14, 5, iron, thick=14)
    w.rod([U * u for u in (1050, 1085, 1120)], 18, 18, 30, iron)
    for q in range(SIDES * 2):                                  # storm panes, most of them gone
        e = o_(math.tau * (q + 0.5) / (SIDES * 2))
        w.rod([e * 690 + U * u for u in np.linspace(-500, 500, 22)], 24, 24, 43, iron)
        if q in (4, 7, 9):
            b = o_(math.tau * (q + 1) / (SIDES * 2))
            y = np.cross(U, b)
            for i in range(5):
                for j in range(12):
                    if (i * 3 + j * 5 + q) % 7:
                        w.plate(b * 668 + y * 66 * (i - 2) + U * (74 * j - 407), b, U, (62, 9, 69), glass)
    w.part = "tower"                                            # and what it stands on, going down into the wood
    def wall(u, a):
        return o_(a) * (520 + 120 * ((-560 - u) / 400) ** 1.6) + U * u
    T.sheet(w, wall, np.linspace(-925, -560, 7), np.linspace(0, math.tau, 45), lambda i, j: glass if i in (1, 4) else iron, thick=12, skip=lambda i, j: i < 4 and j in (2, 3, 4))
    for k in range(22):                                         # brackets under the gallery
        o = o_(math.tau * k / 22)
        w.rod([o * r - U * u for r, u in ((545, 700), (600, 640), (680, 580), (790, 552))], 26, 24, 50, iron)
    w.part = "beam"                                             # two of them, going round once in ten seconds
    for z in (0, 3):
        n = o_(math.tau * z / SIDES + 0.0)
        x = np.cross(U, n)
        for j in range(3):
            r = 880 + 92 * j
            for k in range(13 + 2 * j):
                a = math.tau * k / (13 + 2 * j) + 0.1 * j
                d = x * math.cos(a) + U * math.sin(a)
                p = n * r + d * (240 + 12 * j)
                if np.linalg.norm(p) < 1140 and p @ U > -270:
                    w.plate(p, d, n, (15, 11, 74), glass)
    w.part = "things"                                           # what it left: an anchor, and a boat in a tree
    A = P(-660, land(-660, 560) + 30, 560)
    up = W.unit(U + S * 0.35)
    if np.linalg.norm(A + up * 300) < 1150:
        side = W.unit(np.cross(up, G))
        w.rod([A + up * v for v in np.linspace(20, 290, 8)], 34, 34, 38, iron)
        w.rod([A + up * 240 + side * v for v in np.linspace(-90, 90, 5)], 28, 28, 42, iron)
        w.rod([A + up * (20 + 130 * abs(math.sin(a)) ** 2) + side * 150 * math.sin(a) for a in np.linspace(-1.2, 1.2, 13)], 34, 30, 32, iron)
        w.ring(A + up * 324, W.unit(np.cross(up, side)), 34, 20, 20, 11, iron)
    w.part = "wood"
    for q in range(20):
        a = math.tau * q / 20 + 0.14 * math.sin(3 * q)
        r = 930 + 50 * math.sin(2 * q)
        foot = P(r * math.sin(a), 0, r * math.cos(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 400) for v in (0, 200, 400)):
            fir(w, foot, 430 + 120 * math.sin(2 * q + 1), 125, leaf_, 7, 9, None)
    w.part = "ground"
    floor(w, leaf_, 460, 0.4, 560)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(180, 60, 1110).tolist(), "target": P(0, 0, 0).tolist(), "fov": 114},
    "gallery": {"pos": P(-880, -160, 560).tolist(), "target": P(0, 30, 0).tolist(), "fov": 110},
    "side": {"pos": P(1010, 330, -190).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "under": {"pos": P(-760, -560, -560).tolist(), "target": P(0, 0, 0).tolist(), "fov": 110},
}
PARTS = {"nucleus": "Lightship", "membrane": "Observatory", "cytoplasm": ("Seafront", "layers"), "sky": "Lanternroom"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Wisp", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Heron", "Mass"))]
HIVES = []
