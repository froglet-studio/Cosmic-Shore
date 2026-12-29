"""One show dahlia, some hundreds of petals each rolled up like a paper horn, with the core for its eye.

It was entered in Class Fourteen, Large Decorative. There was some feeling about the result.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "dahlia"
SEED = 2531
NAME = "Second Prize"
DESCRIPTION = "It had an umbrella of its own from July. It had its earwigs taken off by hand, at night, with a torch. It was driven to the hall at eleven miles an hour with somebody sitting beside it holding its head, and the judge measured it twice, and went away and came back, and put down a blue card. The one that won was from the next street, and it had a petal missing at the back. Nobody has said anything. Fly in over the pointed tips, spiral down row by row as the petals go, round the core, and look for the card on the moss."
ORIGIN = {
    "maker": "one man, one shed, and forty years of not quite",
    "today": "a flora in a cell stops growing when it is big enough",
    "needs": "a flora that goes on adding a row of petals for as long as somebody keeps looking after it",
}
U = W.unit(np.array([0.03, 0.99, 0.05]))
G = W.unit(np.array([-0.69, -0.03, 0.72]) - U * (np.array([-0.69, -0.03, 0.72]) @ U))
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


FACE = W.unit(G * 0.78 + U * 0.62)


def dahlia(w, c, k, face, body, tip, n=6, cols=6, rows=8, thick=10, inner=480):
    """Rolled petals about c in the order that a sunflower counts, small round the eye and long at the back."""
    x = W.unit(np.cross(face, U + 0.013 * S))
    y = np.cross(face, x)
    ok = lambda p: 424 < np.linalg.norm(p) < 1122
    rings = ((0.98, 620, 9, 92), (1.12, 780, 11, 112), (1.34, 900, 12, 134), (1.60, 1010, 13, 150), (1.86, 1090, 13, 160), (2.25, 1070, 11, 130))
    todo = [(th, tipr, m, wide, q, j) for j, (th, tipr, m, wide) in enumerate(rings[:n]) for q in range(m)]
    for th, tipr, m, wide, q, j in todo:
        s = j / 5
        a = math.tau * (q + 0.5 * (j % 2)) / m + 0.05 * math.sin(3 * q + j)
        o = x * math.cos(a) + y * math.sin(a)
        d = o * math.sin(th) + face * math.cos(th)
        out = d
        L = (tipr - inner) * (1 + 0.05 * math.sin(2.3 * q + j))
        side = W.unit(np.cross(out, face) + 1e-6 * x)
        top = W.unit(np.cross(side, out))
        top = top if top @ face > 0 else -top
        def f(v, t, d=d, out=out, side=side, top=top, L=L, wide=wide, s=s):
            wd = wide * np.interp(t, [0, 0.25, 0.6, 0.85, 1], [0.45, 0.72, 1.0, 0.72, 0.06])
            roll = 1.35 - 0.60 * t                              # shut like a horn at the bottom, opening
            g = v * roll
            return c + (d * inner + out * L * t + side * wd * math.sin(g) / math.sin(roll) + top * wd * (0.85 - math.cos(g)) * -0.9 + top * 44 * t * t * (1 - 1.7 * s)) * k
        T.sheet(w, f, np.linspace(-1, 1, cols), np.linspace(0, 1, rows), body if j % 2 == 0 else tip, thick=thick,
                skip=lambda p, q, f=f: not ok(f(-1 + 2 * (p + 0.5) / (cols - 1), (q + 0.5) / (rows - 1))) or not clear(f(0, (q + 0.5) / (rows - 1)), 170))


def build(w):
    leaf_, tip, petal = W.TEAMS
    w.part = "bloom"
    dahlia(w, U * 0, 1.0, FACE, petal, tip)
    w.part = "stalk"
    line = [p for p in W.resample([-FACE * 450, -FACE * 700, P(20, -720, -560), P(30, land(30, -600), -600)], 38) if 440 < np.linalg.norm(p) < 1112]
    T.stem(w, line, lambda t: 46, 8, 38, leaf_, thick=12)
    w.part = "props"                                            # canes, tied in three places
    for q, (s, g, u) in enumerate(((-860, -260, 560), (860, -260, 560), (-600, -760, 420), (600, -760, 420))):
        b = P(s, land(s, g), g)
        t0 = P(s * 0.96, u, g * 0.96)
        t0 = t0 * min(1, 1070 / np.linalg.norm(t0))
        w.rod([p for p in W.resample([b, t0], 46) if clear(p, 200)], 26, 24, 45, leaf_)
        if clear(t0, 260):
            T.turned(w, t0 - U * 16, U, lambda t: (np.interp(t, [0, 0.1, 0.6, 0.65, 1], [26, 48, 52, 40, 34]), 80 * t), 10, 5, tip, thick=11)      # a flowerpot on top, for the earwigs
    ring = [P(-820, 200, -250), P(-570, 200, -720), P(570, 200, -720), P(820, 200, -250)]
    for h in (-330, 60, 380):
        w.rod([p + U * h for p in W.resample(ring, 44) if 720 < np.linalg.norm(p + U * h) < 1100], 12, 12, 43, tip)
    w.part = "others"                                           # they also ran
    for q, (s, g, u, k, st) in enumerate(((-700, -330, 420, 0.24, 0), (700, -360, 400, 0.24, 1), (60, -820, 600, 0.23, 0), (-860, 80, -80, 0.20, 1), (-360, -680, 700, 0.0, 2), (400, -640, 720, 0.0, 2))):
        c = P(s, u, g)
        if np.linalg.norm(c) > 960:
            c = c * 960 / np.linalg.norm(c)
        d = W.unit(G + 0.55 * U - 0.3 * S * np.sign(s))
        if st < 2:
            dahlia(w, c, k, d, tip if st else petal, petal if st else tip, n=4, cols=3, rows=5, thick=11, inner=330)
            T.turned(w, c - d * 260 * k, d, lambda t: (330 * k * math.sin(math.pi * (0.08 + 0.80 * t)), 560 * k * t), 9, 6, leaf_, thick=11)
        else:
            T.turned(w, c - d * 50, d, lambda t: (56 * math.sin(math.pi * (0.08 + 0.86 * t)), 100 * t), 10, 6, lambda i, j: petal if j > 3 else leaf_, thick=11)
        b = P(s * 0.94, land(s * 0.94, g * 0.94), g * 0.94)
        w.rod([p for p in W.resample([c - d * 70, (c + b) / 2 - G * 24, b], 38) if 440 < np.linalg.norm(p) < 1112], 24, 22, 37, leaf_)
        for i in range(3):
            p = b + (c - b) * (0.3 + 0.2 * i)
            o = W.unit(P(math.cos(2 * i + q), 0.2, math.sin(2 * i + q)))
            if np.linalg.norm(p + o * 190) < 1112 and clear(p, 320):
                T.leaf(w, p + o * 16, o, U, 170, 96, leaf_, fold=0.16, thick=11)
    w.part = "card"                                             # it says Second, and somebody has dropped it
    s, g = 330, 620
    c = P(s, land(s, g) + 90, g)
    n = W.unit(U * 0.8 + G * 0.6 - S * 0.2)
    x = W.unit(np.cross(U, n))
    y = np.cross(n, x)
    for i in range(5):
        for j in range(3):
            w.plate(c + x * (i - 2) * 50 + y * (j - 1) * 50, n, x, (47, 12, 47), tip)
    for j, m in enumerate((3, 5, 4)):
        w.rod([c + n * 22 + x * (-24 * m / 2) + y * (1 - j) * 44, c + n * 22 + x * (24 * m / 2) + y * (1 - j) * 44], 12, 10, 30, leaf_)
    w.rod([c - x * 125 + y * 74, c - x * 150 + y * 130, c - x * 120 + y * 175], 12, 11, 34, petal)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 940 or foot @ G > 250):
            tree(w, foot, 980, 48, tip, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 940 or p @ G > 250):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(170, 640, 920).tolist(), "target": P(0, 0, 0).tolist(), "fov": 122},
    "low": {"pos": P(-330, 60, 1080).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "above": {"pos": P(-400, 1010, 280).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "side": {"pos": P(1100, 200, 200).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Castanets", "membrane": "Theatre", "cytoplasm": ("Petal", "layers"), "sky": "Tulips"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Hornet", "Charge"), ("Beetle", "Time"))]
HIVES = []
