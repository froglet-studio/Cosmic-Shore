"""A witch hazel in flower in the snow, all crumpled ribbons, with the core in the knot they are tied in.

You can find water with a stick of it. It does not say how it knows.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "witchhazel"
SEED = 2521
NAME = "It Knows Where the Water Is"
DESCRIPTION = "You cut a stick of it with a fork in, and you hold the two ends, and you walk up and down a field looking foolish, and when you walk over water the other end goes down. It does. Nobody can say why. Some people say that it is the person who does it and not the stick. The stick has never said anything. It flowers in January, in the snow, in yellow ribbons, when there is nobody about at all, and if you ask it why, it goes down at one end. Fly in down the twist of any ribbon, round the core in the knot, and back out along another."
ORIGIN = {
    "maker": "the wrong month, and a man in a field with a stick",
    "today": "a petal in a cell is one smooth sheet",
    "needs": "a flora with long crumpled ribbons that roll up when it is cold and let themselves out again in the sun",
}
U = W.unit(np.array([0.05, 0.99, 0.02]))
G = W.unit(np.array([-0.7, 0.03, 0.71]) - U * (np.array([-0.7, 0.03, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 930.0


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


FACE = W.unit(G * 0.84 + U * 0.50)


def ribbon(w, c, k, d, side, silk, i, wide=58, cols=3, steps=24, r0=455, r1=1000):
    """A crumpled strap from a middle, going out along d and rolling up at the far end."""
    n = np.cross(d, side)
    curl = 1 if math.sin(5.1 * i) > 0 else -1
    path = []
    for t in np.linspace(0, 1, 60):
        if t < 0.72:
            u = t / 0.72
            p = d * (r0 + (r1 - r0) * u) + side * 100 * math.sin(2.6 * u + i) * u + n * 86 * math.sin(3.4 * u + 2 * i) * u
        else:
            u = (t - 0.72) / 0.28
            a = 1.35 * math.pi * u
            R = 74 * (1 - 0.35 * u)
            e = d * r1 + side * 100 * math.sin(2.6 + i) + n * 86 * math.sin(3.4 + 2 * i)
            p = e + d * R * math.sin(a) + n * curl * R * (1 - math.cos(a))
        path.append(p)
    path = np.array(W.resample(path, 940 / steps * 0.98))
    M = len(path)
    def f(v, j):
        j = int(j)
        v_ = W.unit(path[min(M - 1, j + 1)] - path[max(0, j - 1)])
        tw = 0.55 * math.sin(0.33 * j + i)
        s = W.unit(side - v_ * (side @ v_))
        s = s * math.cos(tw) + np.cross(v_, s) * math.sin(tw)
        z = np.cross(v_, s)
        wd = wide * min(1, 0.45 + 0.12 * j) * (1 if j < M - 3 else 0.7)
        return c + (path[j] + s * v * wd + z * 15 * (1 if j % 2 else -1) * (1 - 0.3 * abs(v))) * k
    T.sheet(w, f, np.linspace(-1, 1, cols), range(M), silk, thick=11,
            skip=lambda a, b: not 424 < np.linalg.norm(f(-1 + (2 * a + 1) / (cols - 1), b)) < 1118 or not clear(f(0, b), 190))


def build(w):
    leaf_, wine, silk = W.TEAMS
    w.part = "ribbons"
    n = 40
    x = W.unit(np.cross(FACE, U))
    y = np.cross(FACE, x)
    for i in range(n):
        z = 0.80 - 1.62 * (i + 0.5) / n
        a = W.GOLDEN * i
        d = (x * math.cos(a) + y * math.sin(a)) * math.sqrt(1 - z * z) + FACE * z
        ribbon(w, U * 0, 1.0, d, T.round_about(d, 1.7 * i), silk, i, r1=900 + 60 * math.sin(2.9 * i))
    w.part = "cups"                                             # four dark lips to each knot
    for q, (z, m, L) in enumerate(((-0.86, 6, 260), (-0.45, 10, 250), (0.05, 12, 230), (0.50, 10, 190))):
        for i in range(m):
            a = math.tau * (i + 0.5 * (q % 2)) / m
            d = (x * math.cos(a) + y * math.sin(a)) * math.sqrt(1 - z * z) + FACE * z
            o = W.unit(FACE - d * (FACE @ d))
            T.leaf(w, d * 462, W.unit(d + 0.55 * o), W.unit(o - 0.55 * d), L * 0.62, 108, wine, fold=0.16, thick=12)
    w.part = "bough"                                            # zigzag, as it is; there is snow along the top of it
    pts = [P(-1000, 230, -330), P(-760, 120, -470), P(-520, 180, -620), P(-200, 40, -700), P(120, 110, -720), P(430, 10, -660), P(720, 90, -520), P(960, 0, -330)]
    line = [p for p in W.resample(pts, 40) if 440 < np.linalg.norm(p) < 1112]
    T.stem(w, line, lambda t: 52 - 14 * t, 8, 40, leaf_, thick=12)
    w.rod([p + U * 66 for i, p in enumerate(line) if i % 9 != 7], 62, 24, 39, wine)
    mid = line[len(line) // 2]
    w.rod([mid, mid * 0.80, mid * 0.66], 60, 54, 40, leaf_)
    w.part = "twigs"
    for q, i in enumerate(range(3, len(line) - 2, 6)):
        p = line[i]
        d = W.unit(U * (1 if q % 2 else -0.8) + 0.3 * S * math.sin(2 * q) - 0.25 * G)
        L = 330 + 60 * math.sin(3 * q)
        tip = p + d * L
        if np.linalg.norm(tip) > 1010:
            tip = tip * 1010 / np.linalg.norm(tip)
        if not clear(tip, 320):
            continue
        w.rod([a for a in W.resample([p, (p + tip) / 2 + S * 30, tip], 38) if np.linalg.norm(a) > 700], 24, 22, 37, leaf_)
        for m, t in enumerate((0.55, 1.0)):
            c = p + (tip - p) * t
            if np.linalg.norm(c) < 740:
                continue
            T.turned(w, c - d * 22, d, lambda t: (28 * math.sin(math.pi * (0.10 + 0.80 * t)) + 3, 44 * t), 8, 4, wine, thick=11)
            for j in range(9):
                a = W.GOLDEN * j + q
                e = W.unit(T.round_about(d, a) + d * (0.8 - 0.2 * j))
                s = np.cross(e, d)
                b = c + e * 34
                z = [b + e * 30 * h + W.unit(s + 0.01 * U) * 9 * (1 if h % 2 else -1) for h in range(5)]
                w.rod([v for v in z if np.linalg.norm(v) < 1112], 24, 11, 29, silk)
    w.part = "stick"                                            # with a fork in; it has found some
    A0 = P(330, land(330, 560) + 120, 560)
    tip = P(150, land(150, 440) + 40, 440)
    for e in ((560, 660), (420, 760)):
        b = P(e[0], land(*e) + 190, e[1])
        w.rod([p for p in W.resample([tip, A0, (A0 + b) / 2 + U * 16, b], 36) if 440 < np.linalg.norm(p) < 1112 and clear(p, 150)], 30, 28, 35, leaf_)
    for r in (70, 130, 200):
        c = P(120, land(120, 420) + 26, 420)
        w.ring(c, W.unit(P(120, land(120, 420), 420)) * -1, r, 24, 12, int(r / 7), wine)
    w.part = "shots"                                            # it throws its seeds; you can hear it go off
    for q, (s, u, g, d) in enumerate(((-620, 520, -430, (-0.4, 0.9, 0.3)), (560, 480, -520, (0.5, 0.8, 0.2)), (-820, -120, -200, (-0.6, 0.3, 0.7)), (840, -60, -120, (0.5, 0.4, 0.8)))):
        c, d = P(s, u, g), W.unit(P(*d))
        T.turned(w, c, d, lambda t: (np.interp(t, [0, 0.4, 0.8, 1], [20, 56, 60, 44]), 110 * t), 10, 6, leaf_, thick=11)
        for m in range(6):
            p = c + d * (170 + 52 * m) - U * 3.0 * m * m
            if np.linalg.norm(p) < 1100 and clear(p, 200):
                w.rod([p, p + d * (24 if m < 5 else 40)], 11 if m < 5 else 26, 11 if m < 5 else 22, 40, wine if m < 5 else leaf_)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 940 or foot @ G > 200):
            tree(w, foot, 980, 48, wine, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 940 or p @ G > 200):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(150, 560, 980).tolist(), "target": P(0, 0, 0).tolist(), "fov": 122},
    "low": {"pos": P(-430, -150, 1040).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "above": {"pos": P(-330, 1040, 300).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "side": {"pos": P(1090, 230, 300).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Broomsticks", "membrane": "Icefishing", "cytoplasm": ("Broomcupboard", "layers"), "sky": "Wizards"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Hornet", "Charge"), ("Gecko", "Time"))]
HIVES = []
