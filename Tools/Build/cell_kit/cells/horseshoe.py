"""A horseshoe on a stable door in a wood, the right way up, with the core in it for the luck.

The door is all that is left of the stable. The top half has been left open, for the head.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "horseshoe"
SEED = 1951
NAME = "The Right Way Up"
DESCRIPTION = "You have to hang it with the ends at the top, or else the luck runs out. Somebody told them that, and they hung it so, and the luck filled it to the brim and has stayed there ever since, although the stable fell down. Fly in between the ends of the shoe, round the core, and out over the bottom half of the door, where the head used to be. It is all still in there. Nobody has liked to use any."
ORIGIN = {
    "maker": "a blacksmith, for a horse called Duchess",
    "today": "the core pulls, and nothing in the cell holds it in",
    "needs": "a dead flora in the shape of a cup, that gives the core up only to whoever turns it over",
}
U = W.unit(np.array([-0.06, 0.99, 0.08]))
G = W.unit(np.array([0.72, 0.1, 0.68]) - U * (np.array([0.72, 0.1, 0.68]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 860.0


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



def build(w):
    leaf_, door, iron = W.TEAMS
    w.part = "shoe"                                             # a flat bar bent into a cup, wide at the toe
    key = [(-452, 760), (-560, 560), (-640, 300), (-650, 20), (-590, -270), (-440, -500), (-230, -640), (0, -684)]
    key = key + [(-s, u) for s, u in key[-2::-1]]
    path = W.resample([P(s, u, 40) for s, u in key], 46)
    path = [p for p in path]
    N_ = len(path)
    for i in range(1, N_ - 1):
        d = W.unit(path[i + 1] - path[i - 1])
        o = W.unit(np.cross(d, G))
        o = o if o @ path[i] > 0 else -o
        t = i / (N_ - 1)
        wide = 128 + 74 * math.sin(math.pi * t)
        for z in (-1, 1):                                       # the two faces, with the groove for the nails
            for k, v in enumerate((-0.40, -0.18, 0.05, 0.24, 0.42)):
                sink = 15 if k == 3 and 0.12 < t < 0.88 else 0
                c = path[i] + o * wide * v + G * z * (44 - sink)
                w.plate(c, G, d, (wide * (0.21 if k != 3 else 0.15), 14, 43), iron)
            w.plate(path[i] + o * z * wide / 2, o, d, (78, 14, 43), iron)
    for z in (-1, 1):                                           # the heels, turned up
        e = path[1] if z < 0 else path[-2]
        for k in range(4):
            w.plate(e + S * (-48 + 32 * k) + U * 34, U, G, (29, 26, 92), iron)
    w.part = "nails"                                            # seven, four one side and three the other
    for t in (0.17, 0.25, 0.33, 0.41, 0.60, 0.70, 0.80):
        i = int(t * (N_ - 1))
        d = W.unit(path[i + 1] - path[i - 1])
        o = W.unit(np.cross(d, G))
        o = o if o @ path[i] > 0 else -o
        c = path[i] + o * (128 + 74 * math.sin(math.pi * t)) * 0.24
        T.turned(w, c + G * 44, G, lambda v: (27 * math.cos(1.45 * v), 25 * math.sin(1.45 * v)), 8, 3, door, thick=12)
        if c @ U < -330:                                        # the ones that go into the door
            w.rod([c - G * (56 + 34 * k) for k in range(7)], 15, 15, 32, iron)
    # the stable door, its bottom half shut, and its frame, and nothing on either side of it
    Z = -285.0
    w.part = "door"
    for i in range(12):
        s = 104 * (i - 5.5)
        for j in range(8):
            u = -836 + 66 * (j + 0.5)
            p = P(s, u, Z)
            if np.linalg.norm(p) < 1140 and np.linalg.norm(p) > 440:
                w.plate(p, G, U, (98, 15, 63), door)
    for u in (-380, -760):
        for i in range(23):
            w.plate(P(56 * (i - 11), u, Z - 26), G, S, (70, 22, 53), door)
    for i in range(23):                                         # the brace
        t = (i + 0.5) / 23
        w.plate(P(-600 + 1200 * t, -720 + 300 * t, Z - 26), G, P(1200, 300, 0), (60, 22, 50), door)
    w.rod([P(s, -298, Z) for s in np.linspace(-618, 618, 26)], 30, 44, 47, iron)
    w.part = "frame"
    for z in (-1, 1):
        for k in range(26):
            u = -800 + 60 * k
            p = P(z * 690, u, Z)
            if np.linalg.norm(p) < 1130:
                for o, a_, b_ in ((G, 42, 82), (-G, 42, 82), (S, 41, 80), (-S, 41, 80)):
                    w.plate(p + o * a_, o, U, (b_, 14, 56), door)
    for i in range(27):
        p = P(58 * (i - 13), 800, Z)
        if np.linalg.norm(p) < 1135:
            for o, b_ in ((G, 84), (-G, 84), (U, 80), (-U, 80)):
                w.plate(p + o * 42, o, S, (b_, 14, 55), door)
    w.part = "top"                                              # the top half, thrown back on its hinges
    e, h = W.unit(P(0.42, 0, -0.91)), P(735, 0, Z - 50)
    for i in range(5):
        for j in range(15):
            p = h + e * (52 + 104 * i) + U * (-250 + 64 * j)
            if np.linalg.norm(p) < 1145:
                w.plate(p, np.cross(e, U), U, (98, 15, 61), door)
    for u in (-180, 560):
        for k in range(9):
            p = h + e * (30 + 54 * k) + U * u + np.cross(e, U) * 24
            if np.linalg.norm(p) < 1150:
                w.plate(p, np.cross(e, U), e, (52 - 3 * k, 18, 50), iron)
    for u in (-420, -720):                                      # strap hinges on the bottom half
        for k in range(8):
            w.plate(P(610 - 54 * k, u, Z + 24), G, S, (50 - 3.5 * k, 18, 50), iron)
    w.part = "bucket"
    c = P(560, land(560, 420) + 8, 420)
    T.turned(w, c, U, lambda t: (74 + 34 * t, 170 * t), 18, 4, iron, thick=14)
    w.ring(c + U * 172, U, 110, 20, 20, 24, iron)
    w.rod([c + U * 172 + S * 112 * math.cos(v) + U * 100 * math.sin(v) + G * 30 * math.sin(v) for v in np.linspace(0, math.pi, 12)], 13, 13, 30, iron)
    w.part = "apples"                                           # still left out for her, on the wrong side
    for k in range(9):
        a, r = 2.4 * k, 40 * math.sqrt(k)
        s, g = -470 + r * math.cos(a), 470 + r * math.sin(a)
        p = P(s, land(s, g) + 4 + (54 if k < 3 else 0), g)
        T.turned(w, p, W.unit(U + 0.3 * T.round_about(U, k)), lambda t: (39 * math.sin(math.pi * (0.10 + 0.82 * t)) ** 0.7, 66 * t), 10, 5, door, thick=12)
        T.leaf(w, p + U * 70, W.unit(U + S), U, 46, 26, leaf_, thick=11)
    w.part = "ivy"                                              # up the one post and along the lintel
    for z, L in ((-1, 34), (1, 19)):
        pts = [P(z * (690 + 62 * math.cos(0.7 * k)), -790 + 46 * k, Z + 62 * math.sin(0.7 * k)) for k in range(L)]
        pts = [p for p in pts if np.linalg.norm(p) < 1120]
        w.rod(pts, 17, 17, 46, leaf_)
        for k in range(1, len(pts)):
            o = W.unit(pts[k] - P(z * 690, pts[k] @ U, Z))
            for q in (-1, 1):
                T.leaf(w, pts[k] + o * 12, W.unit(o * 0.7 + W.unit(np.cross(U, o)) * q - U * 0.3), o, 88, 70, leaf_, fold=0.2, thick=11)
    w.part = "straw"
    for k in range(60):
        a, r = 2.4 * k, 330 * math.sqrt((k + 0.5) / 60)
        s, g = r * 1.5 * math.cos(a), Z - 230 + r * 0.8 * math.sin(a)
        p = P(s, land(s, g) + 16, g)
        w.plate(p, U, P(math.cos(3 * k), 0.12 * math.sin(k), math.sin(3 * k)), (11, 11, 92), iron)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not abs(foot @ S) < 860 and -700 < foot @ G < 620:
            tree(w, foot, 980, 48, iron, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not abs(p @ S) < 860 and -700 < p @ G < 620:
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(-180, 130, 1120).tolist(), "target": P(0, 10, 0).tolist(), "fov": 116},
    "side": {"pos": P(900, 240, 640).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "stable": {"pos": P(-260, 330, -1010).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "ends": {"pos": P(-420, 930, 420).tolist(), "target": P(0, -40, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Anyprizefromthetop", "membrane": "Somebodythere", "cytoplasm": ("Farriery", "layers"), "sky": "Errantry"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Gecko", "Time"), ("Hummingbird", "Mass"))]
HIVES = []
