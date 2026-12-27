"""A burger put down on its paper in a wood, with the core for what is in it.

One bite has gone. Whoever took it is thinking it over.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "burger"
SEED = 2039
NAME = "Extra Everything"
DESCRIPTION = "They asked what would be on it, and the answer was yes. Fly in between the two halves, round the core, which was the special, under the corner of the cheese, and out where the bite has been taken. Go up over the seeds, if you have room. The wood does not have a menu, and it does not have a kitchen, and there is a flag on a stick to say whose it is, and nobody has come up to the counter."
ORIGIN = {
    "maker": "a man in a van, in a lay-by, in the rain",
    "today": "a cell has a core and a wall and very little in between",
    "needs": "a dead flora in layers, that a hungry fauna eats from the one side",
}
U = W.unit(np.array([0.05, 0.99, -0.05]))
G = W.unit(np.array([0.7, 0.01, 0.71]) - U * (np.array([0.7, 0.01, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 850.0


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
    leaf_, sauce, bun = W.TEAMS
    ring_ = lambda a: S * math.cos(a) + G * math.sin(a)
    BITE = 0.75                                                 # where the bite is, and how deep it goes at each height
    wrap = lambda a: (a - BITE + math.pi) % math.tau - math.pi
    def bitten(p, grow=0.0):
        """Four round marks, side by side, the way that teeth leave them."""
        a = math.atan2(p @ G, p @ S)
        r = math.hypot(p @ S, p @ G)
        if abs(wrap(a)) > 0.62:
            return False
        return any(math.hypot(r * math.cos(wrap(a)) - 700, r * math.sin(wrap(a)) - y) < 176 + grow for y in (-270, -90, 90, 270))
    n = 60
    A = [math.tau * i / n for i in range(n + 1)]
    def layer(name, prof, dom, thick=14, flute=None):
        w.part = name
        f = lambda a, j: ring_(a) * prof[int(j)][0] * (flute(a) if flute else 1) + U * prof[int(j)][1]
        T.sheet(w, f, A, list(range(len(prof))), dom, skip=lambda i, j: bitten(f((A[i] + A[i + 1]) / 2, j) * 0.5 + f((A[i] + A[i + 1]) / 2, j + 1) * 0.5), thick=thick)
    layer("heel", [(360, -286), (440, -268), (530, -266), (612, -284), (650, -340), (656, -420), (640, -500), (592, -566), (500, -602), (390, -616), (270, -622), (150, -624)], bun)
    layer("crown", [(352, 300), (440, 276), (540, 272), (628, 288), (668, 350), (664, 440), (636, 540), (578, 640), (490, 726), (376, 792), (250, 834), (120, 856), (40, 860)], bun)
    w.part = "seeds"
    for k in range(150):                                        # each one stood on the crust, pointing up the hill
        a, t = 2.39996 * k, math.sqrt((k + 4) / 156)
        r = 610 * t
        u = np.interp(r, [40, 120, 250, 376, 490, 578, 636], [860, 856, 834, 792, 726, 640, 540])
        u2 = np.interp(r + 12, [40, 120, 250, 376, 490, 578, 636], [860, 856, 834, 792, 726, 640, 540])
        nn = W.unit(ring_(a) * (u - u2) / 12 + U)
        p = ring_(a) * r + U * u + nn * 24
        if not bitten(p, 24) and np.linalg.norm(p) < 1130:
            x = W.unit(np.cross(nn, ring_(a + 0.5 * math.sin(k))))
            w.plate(p, nn, np.cross(nn, x), (22, 18, 44), leaf_ if k % 5 else sauce)
    w.part = "lettuce"                                          # frilled at the edge, and too big for the bun
    for lvl, k0 in ((-222, 0.0), (238, 1.3)):
        m = 96
        A2 = [math.tau * i / m for i in range(m + 1)]
        fr = lambda a, v: ring_(a) * (472 + 270 * v) + U * (lvl + (54 * v ** 1.5) * math.sin(13 * a + k0) + 20 * v * math.sin(29 * a) - 46 * v * v)
        T.sheet(w, fr, A2, [0.0, 0.25, 0.5, 0.75, 1.0], leaf_, skip=lambda i, j: bitten(fr(A2[i], 0.25 * j + 0.12)), thick=12)
    w.part = "tomato"                                           # rings of it, sliding out
    for k in range(6):
        a = math.tau * k / 6 + 0.1
        c = ring_(a) * 540 - U * 168
        if bitten(c, 60):
            continue
        nn = W.unit(U + ring_(a) * 0.16)
        w.ring(c, nn, 128, 30, 26, 22, sauce)
        for q in range(3):
            v = T.round_about(nn, math.tau * q / 3 + k)
            w.rod([c + v * x for x in (22, 58, 94)], 20, 20, 34, sauce)
    w.part = "cheese"                                           # one square slice, and its four corners
    for q in range(4):
        a = math.pi / 2 * q + 0.32
        o, x = ring_(a), np.cross(U, ring_(a))
        for i in range(8):
            for j in range(-8 + i, 9 - i):
                r = 480 + 34 * i
                p = o * (r - 0.10 * max(0, i - 3) ** 2 * 34) + x * 40 * j + U * (196 - 0.62 * max(0, (r - 560)) - 2.6 * max(0, i - 3) ** 2)
                if abs(j) <= 7 - i and not bitten(p) and np.linalg.norm(p) > 440:
                    w.plate(p, W.unit(U + o * 0.13 * i), o, (38, 14, 33), bun)
    w.part = "gherkin"
    for a in (2.6, 3.5, 5.2):
        c = ring_(a) * 590 - U * 118
        w.ring(c, W.unit(U + ring_(a) * 0.5), 62, 38, 22, 14, leaf_)
        for q in range(5):
            w.plate(c + T.round_about(W.unit(U + ring_(a) * 0.5), 1.26 * q) * 26, W.unit(U + ring_(a) * 0.5), T.round_about(W.unit(U + ring_(a) * 0.5), 1.26 * q), (14, 20, 26), bun)
    w.part = "sauces"                                           # and what has run down the outside
    for k in range(9):
        a = math.tau * k / 9 + 0.5 + 0.2 * math.sin(3 * k)
        L = 90 + 110 * abs(math.sin(2.1 * k))
        pts = [ring_(a) * (686 + 4 * math.sin(v / 30)) + U * (-300 - v) for v in np.linspace(0, L, 5)]
        if any(bitten(p, 30) for p in pts):
            continue
        w.rod(pts, 40, 22, L / 4.4, sauce, taper=lambda t: 0.7 + 0.5 * t)
        T.turned(w, pts[-1], -U, lambda t: (27 * math.cos(1.4 * t), 32 * math.sin(1.4 * t)), 8, 3, sauce, thick=12)
    w.part = "flag"                                             # to say whose it is
    w.rod([U * v for v in np.linspace(890, 1120, 8)], 18, 18, 31, sauce)
    for i in range(6):
        for j in range(3):
            p = S * (34 + 40 * i) + U * (1096 - 40 * j + 14 * math.sin(1.1 * i)) + G * 22 * math.sin(0.9 * i)
            if np.linalg.norm(p) < 1150:
                w.plate(p, W.unit(G - S * 0.5 * math.cos(0.9 * i)), S, (37, 12, 38), sauce if (i + j) % 2 else leaf_)
    w.part = "paper"                                            # a checked sheet of it, with the corners up
    for i in range(-9, 10):
        for j in range(-9, 10):
            s, g = 78 * i, 78 * j
            r = max(abs(s), abs(g))
            u = -662 + 0.0011 * max(0, math.hypot(s, g) - 420) ** 2
            p = P(s, u, g)
            if np.linalg.norm(p) < 1140 and clear(p, 200):
                w.plate(p, W.unit(U - P(s, 0, g) * 0.0010), S, (74, 11, 74), sauce if (i + j) % 2 else bun)
    w.part = "chips"
    for k in range(34):
        a, r = 2.4 * k, 90 * math.sqrt(k / 34) * 1.9
        c = P(-560 + r * math.cos(a), -560 + 22 * (k % 4), 420 + r * math.sin(a))
        d = W.unit(P(math.cos(1.7 * k), 0.5 * math.sin(3 * k), math.sin(1.7 * k)))
        w.rod([c + d * v for v in (-46, 0, 46)], 28, 28, 44, bun)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 800):
            tree(w, foot, 980, 48, sauce, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 800):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(-120, 210, 1110).tolist(), "target": P(0, 60, 0).tolist(), "fov": 118},
    "bite": {"pos": P(860, 90, 700).tolist(), "target": P(0, 30, 0).tolist(), "fov": 112},
    "seeds": {"pos": P(-640, 860, 330).tolist(), "target": P(0, 120, 0).tolist(), "fov": 112},
    "behind": {"pos": P(-420, -60, -1030).tolist(), "target": P(0, 30, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Nestingdolls", "membrane": "Giantskitchen", "cytoplasm": ("Kitchen", "layers"), "sky": "Coal"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Ant", "Mass"), ("Ant", "Time"), ("Hornet", "Charge"), ("Beetle", "Space"))]
HIVES = []
