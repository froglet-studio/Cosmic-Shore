"""An ice cream stood up in the moss in the middle of a wood, with the core for the scoop.

Somebody said, hold this a minute, and there was nobody there to hold it.
"""
import math

import numpy as np

import land as order
import world as W
import wood as T
from cells.cuckoo import bird

KEY = "icecream"
SEED = 1949
NAME = "Hold This a Minute"
DESCRIPTION = "There was a shoelace to be tied, or a squirrel, and the moss was soft, and it stood up by itself as good as gold. Fly in where a bite has gone out of the cone, up round the core, which is the only scoop there is, and out under the sauce between two of the runs. It has been a good deal longer than a minute. It is still not melting, and the ants have started to talk."
ORIGIN = {
    "maker": "a van that plays a tune, and only comes this way by mistake",
    "today": "the core of a cell never gets any smaller",
    "needs": "a dead flora that runs, slowly, down whatever it is standing on, and has to be put back on top",
}
U = W.unit(np.array([0.05, 0.99, -0.07]))
G = W.unit(np.array([0.7, 0.07, 0.71]) - U * (np.array([0.7, 0.07, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 870.0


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
    leaf_, sauce, wafer = W.TEAMS
    TOP, TIP = -70.0, -1135.0
    rad = lambda u: 34 + 476 * ((u - TIP) / (TOP - TIP)) ** 0.94
    w.part = "cone"                                             # rolled waffle, with the squares pressed in it
    n, m = 34, 21
    us = np.linspace(TIP, TOP, m + 1)
    f = lambda a, u: S * math.cos(a) * rad(u) + G * math.sin(a) * rad(u) + U * u
    bite = lambda a, u: math.hypot((((a - 0.98 + math.pi) % math.tau) - math.pi) * 430, u - TOP + 30) < 190 + 16 * math.sin(9 * a)
    A = [math.tau * i / n for i in range(n + 1)]
    T.sheet(w, f, A, us, wafer, skip=lambda i, j: bite((A[i] + A[i + 1]) / 2, (us[j] + us[j + 1]) / 2), thick=14)
    w.part = "waffle"                                           # the ridges, winding both ways
    for z in (-1, 1):
        for q in range(11):
            a0 = math.tau * q / 11
            pts = []
            for t in np.linspace(0.10, 0.985, 34):
                u = TIP + (TOP - TIP) * t
                a = a0 + z * 1.5 * t
                if not bite(a, u):
                    pts.append(f(a, u) * 1.0 + (S * math.cos(a) + G * math.sin(a)) * 19)
                elif len(pts) > 3:
                    break
            for p, q_ in zip(pts, pts[1:]):
                d = q_ - p
                if 8 < np.linalg.norm(d) < 90:
                    c = (p + q_) / 2
                    w.plate(c, W.unit(c - U * (c @ U)), d, (17, 15, np.linalg.norm(d) * 0.9), wafer)
    w.part = "rim"
    for k in range(52):
        a = math.tau * (k + 0.5) / 52
        if not bite(a, TOP):
            o = S * math.cos(a) + G * math.sin(a)
            w.plate(o * (rad(TOP) + 5) + U * (TOP + 16), o, np.cross(U, o), (38, 26, math.tau * rad(TOP) / 52 * 0.95), wafer)
    w.part = "skirt"                                            # what the scoop left round the edge, and where it ran
    run = [0.55 + 0.45 * math.sin(2.4 * i) * math.sin(1.1 * i + 1) for i in range(60)]
    for i in range(60):
        a = math.tau * (i + 0.5) / 60
        o = S * math.cos(a) + G * math.sin(a)
        x = np.cross(U, o)
        for j in range(3):
            b = 0.4 + 0.75 * j
            w.plate(o * (468 + 44 * math.sin(b)) + U * (6 + 38 * math.cos(b)), W.unit(o * math.sin(b) + U * math.cos(b)), x, (36, 13, math.tau * 500 / 60 * 0.95), leaf_)
    for q in range(9):
        a = math.tau * q / 9 + 0.25 + 0.2 * math.sin(3 * q)
        L = 190 + 170 * abs(math.sin(2.3 * q + 1))
        if bite(a, TOP - 40):
            continue
        T.stem(w, [f(a + 0.04 * math.sin(v / 60), TOP - v) + (S * math.cos(a) + G * math.sin(a)) * 40 for v in np.linspace(-20, L, max(4, int(L / 40)))], lambda t: 21 + 13 * t ** 3, 8, 40, leaf_, thick=12)
        p = f(a, TOP - L) + (S * math.cos(a) + G * math.sin(a)) * 40
        T.turned(w, p, -U, lambda t: (34 * math.cos(1.45 * t), 34 * math.sin(1.45 * t)), 8, 3, leaf_, thick=12)
    w.part = "sauce"                                            # raspberry, over the top, in runs of different lengths
    A2 = [math.tau * i / 54 for i in range(55)]
    B2 = [0.10 + 0.076 * j for j in range(20)]
    end = [0.92 + 0.36 * math.sin(6 * A2[i] + 0.4) + 0.16 * math.sin(11 * A2[i]) for i in range(54)]
    ball = lambda a, b: ((S * math.cos(a) + G * math.sin(a)) * math.sin(b) + U * math.cos(b)) * (452 + 9 * math.sin(6 * a))
    T.sheet(w, ball, A2, B2, sauce, skip=lambda i, j: B2[j] > end[i], thick=14)
    for i in range(54):                                         # a fat bead at the foot of each run
        if end[i] >= end[i - 1] and end[i] > end[(i + 1) % 54]:
            a = (A2[i] + A2[i + 1]) / 2
            p = ball(a, end[i] + 0.07)
            T.turned(w, p + W.unit(p) * 10 + U * 22, W.unit(W.unit(p) * 0.4 - U), lambda t: (39 * math.sin(math.pi * (0.1 + 0.85 * t)), 72 * t), 9, 4, sauce, thick=13)
    w.part = "sprinkles"
    for k, d in enumerate(T.spread(420, 5, jitter=0.5)):
        b = math.acos(max(-1, min(1, d @ U)))
        a = math.atan2(d @ G, d @ S) % math.tau
        if 0.2 < b < end[int(a / math.tau * 54) % 54] - 0.12:
            x, y = W.tangent_pair(d)
            w.plate(d * 486, d, x * math.cos(k) + y * math.sin(k), (15, 14, 52), (leaf_, wafer)[k % 2])
    w.part = "flake"                                            # a stick of chocolate, folded like a curtain
    d = W.unit(P(-0.50, 0.86, -0.12))
    x, y = W.tangent_pair(d)
    q = lambda a, v: d * v + (x * math.cos(a) + y * math.sin(a)) * (78 + 17 * math.cos(7 * a))
    T.sheet(w, q, [math.tau * i / 28 for i in range(29)], np.linspace(446, 1120, 15), sauce, thick=14)
    for i in range(4):
        w.ring(d * 1116, d, 16 + 19 * i, 17, 16, 5 + 5 * i, sauce)
    w.part = "fan"                                              # and a wafer, in the shape of a fan
    e = W.unit(P(0.62, 0.78, 0.0))
    nn = W.unit(P(-0.10, 0.08, 1) - e * (P(-0.10, 0.08, 1) @ e))
    side = np.cross(nn, e)
    fan = lambda v, r: e * (400 + r * math.cos(v)) + side * r * math.sin(v)
    vs, rs = np.linspace(-0.55, 0.55, 14), np.linspace(70, 640, 13)
    T.sheet(w, fan, vs, rs, wafer, thick=14)
    for i in range(1, 13, 2):
        for z in (-1, 1):
            w.rod([fan(vs[i], r) + nn * 18 * z for r in np.linspace(90, 625, 12)], 13, 13, 44, sauce)
    w.part = "ants"                                             # the first of them, up one side in a line
    for k in range(15):
        u = -800 + 47 * k
        a = 2.35 + 0.22 * math.sin(0.8 * k)
        o = S * math.cos(a) + G * math.sin(a)
        c = f(a, u) + o * 46
        up = W.unit(f(a + 0.03, u + 30) - f(a, u))
        for z, r in ((-22, 13), (0, 9), (18, 11)):
            T.turned(w, c + up * (z - r), up, lambda t: (r * math.sin(math.pi * (0.12 + 0.76 * t)), 2 * r * t), 6, 2, sauce, thick=11)
        sd = np.cross(o, up)
        for z in (-1, 1):
            for l in (-1, 0, 1):
                w.plate(c + sd * z * 24 + up * 14 * l - o * 6, o, W.unit(sd * z + up * 0.5 * l), (6, 11, 28), sauce)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not math.hypot(foot @ S, foot @ G) < 330:
            tree(w, foot, 980, 48, sauce, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not math.hypot(p @ S, p @ G) < 330:
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)
    order.first(w, "ants")


SHOTS = {
    "whole": {"pos": P(330, 130, 1080).tolist(), "target": P(0, -20, 0).tolist(), "fov": 116},
    "bite": {"pos": P(700, -300, 820).tolist(), "target": P(0, -70, 0).tolist(), "fov": 112},
    "ants": {"pos": P(-880, -180, 620).tolist(), "target": P(0, -40, 0).tolist(), "fov": 112},
    "above": {"pos": P(330, 850, -640).tolist(), "target": P(0, 40, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Feast", "membrane": "Withastraw", "cytoplasm": ("Kitchen", "layers"), "sky": "Witheverything"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Ant", "Mass"), ("Ant", "Time"), ("Hornet", "Charge"), ("Butterfly", "Space"))]
HIVES = []
