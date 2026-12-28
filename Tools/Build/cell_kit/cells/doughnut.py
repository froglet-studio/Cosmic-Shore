"""A ring doughnut propped against a stump in a wood, with pink icing, and the core in the hole.

It is well known that the hole is the part that they do not charge for.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "doughnut"
SEED = 2069
NAME = "The Bit They Leave Out"
DESCRIPTION = "People have wondered for a long time what happens to the middles. They are brought here. Fly in through the hole, round the core, which only just fits, and out where a bite has gone, over the crumbs. Then go right round the outside, along the line where the icing stopped. There used to be twelve of them, and there was a box. The rest of the wood had nothing to do with it, and would like you to look at its teeth."
ORIGIN = {
    "maker": "a baker, by leaving something out",
    "today": "the middle of a cell is the one place where nothing can grow",
    "needs": "a dead flora in a ring, that is closed when it is whole, and that a hungry fauna can open",
}
U = W.unit(np.array([0.05, 0.99, 0.06]))
G = W.unit(np.array([0.7, -0.04, 0.71]) - U * (np.array([0.7, -0.04, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 890.0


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
    leaf_, icing, dough = W.TEAMS
    N_ = W.unit(P(0.10, 0.56, 0.82))                            # which way it faces
    X_ = W.unit(S - N_ * (S @ N_))
    Y_ = np.cross(N_, X_)
    Y_ = Y_ if Y_ @ U > 0 else -Y_
    R_, r_ = 700.0, 238.0
    out = lambda a: X_ * math.cos(a) + Y_ * math.sin(a)
    def at(a, b, h=0.0):                                        # b goes round the dough, from the icing side
        fat = r_ * (1 + 0.03 * math.sin(3 * a)) + h
        return out(a) * (R_ + fat * math.sin(b)) + N_ * fat * 0.92 * math.cos(b)
    BA = 0.62                                                   # the bite
    wrap = lambda a: (a - BA + math.pi) % math.tau - math.pi
    def bitten(p, grow=0.0):
        a, r = wrap(math.atan2(p @ Y_, p @ X_)), math.hypot(p @ X_, p @ Y_)
        if abs(a) > 0.6:
            return False
        return any(math.hypot(r * math.cos(a) - 900 + 0.0006 * y * y, r * math.sin(a) - y) < 158 + grow for y in (-200, -66, 66, 200)) or r > 760 and abs(r * math.sin(a)) < 270
    n, m = 84, 24
    A = [math.tau * i / n for i in range(n + 1)]
    B = [math.tau * j / m for j in range(m + 1)]
    edge = lambda a: 1.22 + 0.24 * math.sin(7 * a) + 0.16 * math.sin(12 * a + 1)
    iced = lambda i, j: abs((B[j] + B[j + 1]) / 2 if j < m / 2 else (B[j] + B[j + 1]) / 2 - math.tau) < edge((A[i] + A[i + 1]) / 2)
    mid = lambda i, j: at((A[i] + A[i + 1]) / 2, (B[j] + B[j + 1]) / 2)
    w.part = "dough"
    T.sheet(w, at, A, B, dough, skip=lambda i, j: iced(i, j) or bitten(mid(i, j)) or np.linalg.norm(mid(i, j)) < 440, thick=15)
    w.part = "icing"                                            # poured on, and stood a little proud of the dough
    T.sheet(w, lambda a, b: at(a, b, 22), A, B, icing, skip=lambda i, j: not iced(i, j) or bitten(mid(i, j)) or np.linalg.norm(at((A[i] + A[i + 1]) / 2, (B[j] + B[j + 1]) / 2, 22)) < 440, thick=15)
    w.part = "crumb"                                            # the inside, where the bite is
    for z in (-1, 1):
        for r in np.arange(-190, 200, 47):
            for h in np.arange(-190, 200, 47):
                if math.hypot(r, h) > 205:
                    continue
                q = None
                for k in range(60):                             # walk in from the hole to the first of the dough
                    a = BA + z * (0.02 + 0.012 * k)
                    p = out(a) * (R_ + r) + N_ * h
                    if not bitten(p):
                        q = p
                        break
                if q is not None and k > 0 and np.linalg.norm(q) > 445:
                    w.plate(q, np.cross(N_, out(a)) * -z, out(a), (44, 15, 44), dough if (int(r) + int(h)) % 3 else leaf_)
    w.part = "sprinkles"
    k = 0
    for i in range(150):
        a, b = 2.39996 * i, 1.35 * math.sin(1.9 * i + 0.3)
        p = at(a, b, 50)
        if bitten(p, 30) or np.linalg.norm(p) < 460:
            continue
        nn = W.unit(p - out(a) * R_)
        x, y = W.tangent_pair(nn)
        w.plate(p, nn, x * math.cos(2.7 * i) + y * math.sin(2.7 * i), (20, 20, 66), leaf_ if i % 5 else dough)
    w.part = "crumbs"
    c = at(BA, math.pi / 2) * 0.98
    for k in range(26):
        r = 70 + 46 * (k % 6)
        s, g = c @ S + r * math.cos(2.4 * k), c @ G + 60 + r * math.sin(2.4 * k)
        p = P(s, land(s, g) + 26, g)
        if np.linalg.norm(p) < 1130:
            h = 14 + 13 * abs(math.sin(5 * k))
            T.turned(w, p - U * h, W.unit(U + 0.5 * T.round_about(U, k)), lambda t: (h * math.sin(math.pi * (0.12 + 0.76 * t)), 2 * h * t), 6, 2, dough if k % 3 else icing, thick=11)
    w.part = "stump"                                            # what it leans on
    foot = P(-60, land(-60, -640), -640)
    T.stem(w, [foot + U * v for v in np.linspace(-10, 560, 13)], lambda t: 190 - 34 * t + 50 * (1 - t) ** 4, 18, 46, leaf_, thick=15, furrow=0.10)
    for r in (50, 96, 140):
        w.ring(foot + U * 566, U, r, 26, 14, int(r / 7), dough)
    w.part = "napkin"                                           # with a scalloped edge
    c = P(40, 0, 520)
    for i in range(-7, 8):
        for j in range(-4, 5):
            s, g = c @ S + 66 * i, c @ G + 66 * j
            p = P(s, land(s, g) + 34 + 8 * math.sin(i + 2 * j), g)
            if np.linalg.norm(p) < 1140 and np.linalg.norm(p) > 440:
                w.plate(p, U, S, (62, 12, 62), icing if (i + j) % 2 else dough)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 800 or foot @ G > 500):
            tree(w, foot, 980, 48, leaf_, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 800 or p @ G > 500):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(-150, 330, 1080).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "bite": {"pos": P(940, 420, 420).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "hole": {"pos": P(120, 860, 560).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "behind": {"pos": P(-760, 120, -780).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Thereisonepieceover", "membrane": "Giantskitchen", "cytoplasm": ("Bakery", "layers"), "sky": "Well"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Ant", "Mass"), ("Ant", "Charge"), ("Butterfly", "Space"), ("Beetle", "Time"))]
HIVES = []
