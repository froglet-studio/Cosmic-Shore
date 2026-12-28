"""One bat-faced cuphea, a flower with two big round ears, two teeth and whiskers, and the core in its open mouth.

Somebody said cheese.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "batcuphea"
SEED = 3299
NAME = "Somebody Said Cheese"
DESCRIPTION = "There is a border by a hot path, and it is full of mice. They have all got their ears up. They are red, the ears, they are enormous, and they have little dark faces and their mouths are open. And they are all looking at you, about four hundred of them, as if you had come to take the school photograph. They have been told to say cheese. Well, that was a mistake. You do not say that to a mouse. You can see the thought going along the rows. Cheese. What, is there some. And not one of them has moved since, in case it was meant. It says on the label that it is a bat. It is a perfectly good label, but whoever wrote it was in a hurry. Fly in at the big one, between the teeth, round the light, down the long tube, and out behind the ears. And do tell them, if there is any."
ORIGIN = {
    "maker": "a hummingbird who wanted something to aim at",
    "today": "a flora has no face, and so nobody can tell what it wants",
    "needs": "a flora that puts up two petals when anything flies by, and puts them down again after",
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
    leaf_, face_, ears = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    na, nv = 48, 24
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(0, 1, nv + 1)
    def tube(a, v):                                             # from the mouth back to the stalk, a little arched
        g = 560 - 1480 * v
        r = 330 + 260 * math.sin(math.pi * min(1, 0.22 + 0.70 * v) ** 1.0) ** 0.8 - 170 * max(0, v - 0.62) / 0.38
        if g > 300:
            r = min(r, 330 + 1.0 * (560 - g))
        return P(r * math.cos(a), r * math.sin(a) * 0.95 + 90 * math.sin(2.3 * v) - 30 - 220 * v * v, g)
    win = lambda a, v: 0.26 < v < 0.74 and int(a / math.tau * na) % 8 in (0, 1, 2) and math.sin(a) < 0.75
    w.part = "great tube"
    T.sheet(w, tube, A, V, lambda i, j: face_ if j < 7 else leaf_, thick=8, skip=lambda i, j: win(mid(A, i), mid(V, j)) or not ok(tube(mid(A, i), mid(V, j))))
    w.part = "great ears"                                       # red, enormous, and up
    for m in (-1, 1):
        c = P(m * 520, 640, 250)
        n_ = W.unit(G + S * m * 0.30 + U * 0.10)
        x = W.unit(S * m - n_ * (S @ n_) * m); y = np.cross(n_, x); y = y if y @ U > 0 else -y
        def ear(a, v, c=c, n_=n_, x=x, y=y):
            r = 365 * v * (1 + 0.05 * math.cos(3 * a))
            return c + (x * math.cos(a) + y * math.sin(a)) * r + n_ * (95 * v ** 2.2 - 60 + 14 * math.sin(7 * a) * v)
        aa, vv = np.linspace(0, math.tau, 33), np.linspace(0.10, 1, 10)
        T.sheet(w, ear, aa, vv, lambda i, j: ears, thick=13, skip=lambda i, j, ear=ear: not ok(ear(mid(aa, i), mid(vv, j))))
        w.part = "great ear insides"
        for q in range(9):
            a = math.tau * q / 9 + 0.2
            run = [ear(a, v) + n_ * 40 for v in np.linspace(0.12, 0.66, 6)]
            run = [p for p in W.resample(run, 36) if ok(p)]
            if len(run) > 1:
                w.rod(run, 26, 15, 34, face_, normal=n_)
        w.part = "great ears"
    w.part = "great eyes"
    for m in (-1, 1):
        c = P(m * 236, 462, 500)
        n_ = W.unit(G + U * 0.35 + S * m * 0.25)
        T.turned(w, c - n_ * 20, n_, lambda v: (88 * math.cos(math.pi / 2 * v * 0.92), 84 * v), 11, 4, leaf_, thick=13)
        if ok(c + n_ * 90):
            w.plate(c + n_ * 90, n_, U, (50, 24, 58), ears)
    w.part = "great nose"
    c = tube(math.pi / 2, 0.06) + G * 40 + U * 40
    T.turned(w, c - G * 20, G, lambda v: (74 * math.sin(math.pi * (0.22 + 0.70 * v)), 100 * v), 11, 5, ears, thick=13)
    w.part = "great teeth"                                      # two
    for m in (-1, 1):
        for q in range(3):
            w.plate(P(m * 44, 236 - 52 * q, 640 - 6 * q), G, U, (74 - 4 * q, 22, 48), ears)
    w.part = "great lip"                                        # soft, and rather surprised
    for i in range(34):
        a = math.tau * i / 34
        o = S * math.cos(a) + U * math.sin(a)
        p = tube(a, 0.0) + o * 44 + G * 18
        if ok(p) and abs(a - math.pi / 2) > 0.34:
            w.plate(p, W.unit(G + 0.6 * o), np.cross(G, o), (62, 24, 66), face_)
    w.part = "great whiskers"
    for m in (-1, 1):
        for q in range(4):
            a = 0.34 - 0.27 * q
            b = tube(a if m > 0 else math.pi - a, 0.05) + S * m * 70 + G * 50
            d = W.unit(S * m + U * (0.30 - 0.26 * q) + G * 0.12)
            run = [b + d * t - U * 0.00022 * t * t for t in np.linspace(0, 560 - 40 * abs(q - 1), 12)]
            run = [p for p in W.resample(run, 46) if ok(p)]
            if len(run) > 2:
                w.rod(run, 15, 14, 44, leaf_)
    w.part = "stalk"
    run = [tube(0, 1) * 0.5 + tube(math.pi, 1) * 0.5, P(0, -300, -1000), P(0, -560, -880), P(40, -800, -640)]
    T.stem(w, [p for p in W.resample(run, 33) if ok(p)], lambda t: 66 - 10 * t, 9, 32, leaf_, thick=13)
    # the rest of the school, in rows
    for q in range(26):
        row, i = divmod(q, 9)
        a = math.radians(-200 + 27.5 * i + 13 * (row % 2))
        r = (820, 900, 700)[row]
        s, g = r * math.cos(a), r * math.sin(a)
        c = P(s, (-420, -80, -640)[row] + 40 * math.sin(2 * q), g)
        k = 0.21 + 0.03 * math.sin(q)
        if not clear(c, 300) or not 740 < np.linalg.norm(c) < 1010:
            continue
        fw = W.unit(P(-s, 0, -g) * 0.7 + G * 700 + U * 60) if g < 300 else W.unit(P(s, 0, g))
        sd = W.unit(np.cross(U, fw)); up = np.cross(fw, sd)
        w.part = "school"
        T.turned(w, c - fw * 620 * k, fw, lambda v, k=k: ((150 + 330 * math.sin(math.pi * min(1, 0.05 + 0.75 * v))) * k, 1000 * k * v), 9, 5, leaf_, thick=7)
        w.part = "school faces"
        T.turned(w, c + fw * 390 * k, fw, lambda v, k=k: ((420 - 130 * v) * k, 230 * k * v), 9, 2, face_, thick=11)
        w.part = "school ears"
        for m in (-1, 1):
            e = c + (sd * m * 470 + up * 640 + fw * 330) * k
            for j in range(7):
                o = sd * math.cos(math.tau * j / 7) + up * math.sin(math.tau * j / 7)
                if np.linalg.norm(e + o * 230 * k) < 1100:
                    w.plate(e + o * 215 * k, fw, o, (122 * k, 14, 230 * k), ears)
        w.part = "school stems"
        foot = P(s * 0.94, land(s * 0.94, g * 0.94), g * 0.94)
        run = [p for p in W.resample([c - fw * 640 * k, c - fw * 800 * k - U * 90, foot], 54) if 560 < np.linalg.norm(p) < 1104 and clear(p, 230)]
        if len(run) > 2:
            w.rod(run, 16, 15, 52, leaf_)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great eyes", "great nose", "great teeth", "great lip", "great whiskers")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(50, 60, 1114).tolist(), "target": P(0, 60, 0).tolist(), "fov": 122},
    "side": {"pos": P(860, 130, 700).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "above": {"pos": P(-520, 780, 610).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "low": {"pos": P(-330, -470, 960).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Moths", "membrane": "Butterflies", "cytoplasm": ("Lamplight", "even"), "sky": "Hehashadthecake"}
FLORA = [
    {"species": "Foxglove", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("MoonMoth", "Charge"), ("Tarsier", "Mass"), ("Wisp", "Space"), ("Beetle", "Space"), ("Colugo", "Time"), ("Wisp", "Mass"))]
HIVES = []
