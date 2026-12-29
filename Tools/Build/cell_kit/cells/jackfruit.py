"""One jackfruit, as long as a person, growing straight out of the side of the trunk, with a slice out of the front, yellow pods all round the inside, and the core in the middle of them.

There are several more, higher up, and it is best not to stand there.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "jackfruit"
SEED = 3533
NAME = "It Grows Out of the Side"
DESCRIPTION = "Most trees, if they are going to have a fruit, put it at the end of a twig, and you think, that is nice. This one is five stone. It is the biggest fruit there is that grows on a tree, and it is the size of a dog lying down. So there is no question of a twig. It comes straight out of the trunk, on a sort of rope, like a tap. And you open it up, and you have to oil the knife, and your hands, and the table, because it is full of glue. And inside there are about a hundred yellow pockets, and every pocket has got a stone in it. And it tastes of bananas and pineapple and a bit of onion. And you can have it in a bun and tell people it is pork. They have. I said thank you and I ate it, and then they told me. Fly in where the slice is, round the light, in among the yellow, and look up before you leave."
ORIGIN = {
    "maker": "a hot courtyard, a stout tree, and somebody oiling a knife",
    "today": "a flora hangs its fruit on a twig",
    "needs": "a flora with a fruit as heavy as a person, and so it keeps it by the wall",
}
U = W.unit(np.array([-0.05, 0.99, -0.02]))
G = W.unit(np.array([0.7, 0.05, 0.71]) - U * (np.array([0.7, 0.05, 0.71]) @ U))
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


def build(w):
    leaf_, second, subject = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    prof = lambda v: 650 * math.sin(math.pi * (0.07 + 0.86 * v)) ** 0.62
    f = lambda a, v, k=1.0: P(prof(v) * k * math.cos(a), (-800 + 1560 * v) * (0.5 + 0.5 * k), prof(v) * k * math.sin(a))
    gap = lambda a, v: abs((a - math.pi / 2 - 0.14 + math.pi) % math.tau - math.pi) < 0.80 and 0.13 < v < 0.87
    A, V = np.linspace(0, math.tau, 45), np.linspace(0.02, 0.98, 29)
    w.part = "great rind"
    T.sheet(w, f, A, V, leaf_, thick=11, skip=lambda i, j: gap(mid(A, i), mid(V, j)) or not ok(f(mid(A, i), mid(V, j))))
    w.part = "great knobs"                                      # it is like holding a hedge
    for j in range(20):
        v = (j + 0.6) / 20; n = max(5, int(math.tau * prof(v) / 96))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            if gap(a, v):
                continue
            p = f(a, v); o = W.unit(P(math.cos(a), 0.7 * (v - 0.5), math.sin(a)))
            if ok(p + o * 54):
                w.plate(p + o * 34, W.unit(np.cross(o, U)), o, (30, 30, 42), subject)
    w.part = "great edge"
    lo, hi, c0 = 0.13, 0.87, math.pi / 2 + 0.14
    ring = [(c0 - 0.80 + 1.60 * t, lo) for t in np.linspace(0, 1, 12)] + [(c0 + 0.80, lo + (hi - lo) * t) for t in np.linspace(0, 1, 22)] + [(c0 + 0.80 - 1.60 * t, hi) for t in np.linspace(0, 1, 12)] + [(c0 - 0.80, hi - (hi - lo) * t) for t in np.linspace(0, 1, 22)]
    run = [p for p in W.resample([f(a, v, 1.02) for a, v in ring], 40) if ok(p)]
    w.rod(run, 40, 40, 38, second)
    w.part = "great pods"                                       # and every one has got a stone in it
    for j in range(9):
        v = 0.15 + 0.70 * (j + 0.5) / 9; n = max(6, int(math.tau * prof(v) * 0.84 / 170))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n + 0.3
            if gap(a, v):
                continue
            c = f(a, v, 0.86); o = W.unit(-P(c[0], 0.6 * c[1], c[2])); sd = W.unit(np.cross(U, o)); up_ = np.cross(o, sd)
            for q in range(6):
                b = math.tau * q / 6; h = sd * math.cos(b) + up_ * math.sin(b)
                p = c + h * 46 + o * 26
                if ok(p) and np.linalg.norm(p) > 470:
                    w.plate(p, W.unit(h - 0.5 * o), o, (46, 13, 74), second)
            if np.linalg.norm(c + o * 20) > 470:
                w.plate(c + o * 6, o, up_, (34, 26, 46), subject)
    w.part = "trunk"
    base = P(850, -760, 60)
    run = [base + P(-60 * math.sin(1.6 * t), 1660 * t, -50 * t) for t in np.linspace(0, 1, 44)]
    run = [p for p in W.resample(run, 46) if ok(p)]
    T.stem(w, run, lambda t: 150 - 30 * t, 15, 46, leaf_, thick=14, furrow=0.10)
    w.part = "great rope"
    run = [P(790, 610, 40), P(600, 790, 20), P(350, 880, 0), P(120, 860, 0), P(0, 770, 0)]
    T.stem(w, [p for p in W.resample([x + (y - x) * t for x, y in zip(run, run[1:]) for t in np.linspace(0, 1, 6)], 38) if ok(p)], lambda t: 62, 9, 38, second, thick=13)
    def small(c, k):
        w.part = "others"
        T.turned(w, c - U * 760 * k, U, lambda v: (prof(v) * k, 1520 * k * v), 13, 9, lambda i, j: subject if (i + j) % 2 else leaf_, thick=12)
    for c, k in ((P(790, 330, 330), 0.19), (P(840, -420, -260), 0.19), (P(770, -250, 360), 0.14), (P(720, 420, -330), 0.15)):
        small(c, k)
    w.part = "leaves"
    for q in range(34):
        a = q * W.GOLDEN; r = 170 + 330 * ((q * 0.7549) % 1)
        c = P(620, 830, 0) + P(r * math.cos(a), 60 * math.sin(2.2 * q), r * math.sin(a))
        c = c * min(1, 1040 / np.linalg.norm(c)); h = W.unit(P(math.cos(a), -0.5, math.sin(a)))
        if ok(c) and ok(c + h * 180) and clear(c, 300):
            T.leaf(w, c, h, U, 190, 62, leaf_, fold=0.2, thick=11)
    w.part = "table"                                            # and the knife, oiled
    c = P(-560, land(-560, 620) + 210, 620)
    for i in range(5):
        for j in range(4):
            p = c + P(-150 + 75 * i, 0, -98 + 65 * j)
            if ok(p):
                w.plate(p, U, G, (70, 22, 61), leaf_)
    for sx in (-1, 1):
        for sz in (-1, 1):
            for m in range(3):
                p = c + P(135 * sx, -42 - 58 * m, 80 * sz)
                if ok(p):
                    w.plate(p, S, U, (24, 24, 54), leaf_)
    w.part = "slice"
    for i in range(9):                                          # there it is
        t = (i + 0.5) / 9 - 0.5
        p = c + P(210 * t, 62 + 60 * (1 - 4 * t * t), 14)
        w.plate(p, G, S, (44 + 60 * (1 - 4 * t * t), 60, 22), second if i % 2 else subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "slice", "great edge", "great pods", "table")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-60, 120, 1100).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-820, 260, 700).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-330, -360, 1000).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Agate", "membrane": "Slices", "cytoplasm": ("Spore", "even"), "sky": "Twilight"}
FLORA = [
    {"species": "NestFern", "element": "Space", "count": 2, "cap": 3, "sites": W.WATER, "scale": 0.4},
    {"species": "Monstera", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flittermouse", "Mass"), ("Bee", "Charge"), ("Butterfly", "Space"), ("Gecko", "Time"), ("Wisp", "Time"), ("Macaw", "Charge"))]
HIVES = []
