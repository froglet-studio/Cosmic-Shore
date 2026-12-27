"""A boat folded out of a newspaper, run aground in the last puddle in a wood, with the core for a passenger.

It set out down a stream that was there in the spring.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "paperboat"
SEED = 2027
NAME = "The Evening Edition"
DESCRIPTION = "It was the front page this morning, and by the afternoon it was a hat, and then it was a boat. Fly in over the bows, round the core, under the fold with the headline on it, and out along the crossword. The stream went away in June and left it here. The news on it is that nothing much has happened, and that it may do so again tomorrow. Two across is seven letters, and somebody has put the wrong thing."
ORIGIN = {
    "maker": "somebody's uncle, who only knew the one thing to fold",
    "today": "a cell is made once and never folded into anything else",
    "needs": "a dead flora of one sheet with creases in it, that is a hat for a while, and then a boat",
}
U = W.unit(np.array([0.04, 0.99, -0.08]))
G = W.unit(np.array([0.7, 0.03, 0.71]) - U * (np.array([0.7, 0.03, 0.71]) @ U))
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
    leaf_, ink, paper = W.TEAMS
    lerp = lambda a, b, t: a + (b - a) * t
    tip = {z: P(z * 960, 80, 0) for z in (-1, 1)}               # the corners the boat is pulled open by
    def page(name, A_, B_, C_, D_, n, m, words, side):
        """A flat fold A-B along the bottom, D-C along the top; `words(i, j)` says where there is print, on `side`."""
        w.part = name
        f = lambda u, v: lerp(lerp(A_, B_, u), lerp(D_, C_, u), v)
        T.sheet(w, f, np.linspace(0, 1, n + 1), np.linspace(0, 1, m + 1), paper, skip=lambda i, j: np.linalg.norm(f((i + 0.5) / n, (j + 0.5) / m)) < 432, thick=12)
        nn = W.unit(np.cross(B_ - A_, D_ - A_))
        nn = nn if nn @ side > 0 else -nn
        for i in range(n):
            for j in range(m):
                p, along = f((i + 0.5) / n, (j + 0.5) / m), f((i + 0.6) / n, (j + 0.5) / m) - f((i + 0.4) / n, (j + 0.5) / m)
                kind = words(i, j)
                wd = np.linalg.norm(along) * 5
                if kind and wd > 16 and np.linalg.norm(p) > 445:
                    if kind == 1:                               # small print
                        up = W.unit(np.cross(nn, along))
                        for q in (-1, 1):
                            w.plate(p + nn * 15 + up * 12 * q, nn, along, (9, 11, wd * (0.92 if (i * 7 + j * 3 + q) % 5 else 0.55)), ink)
                    else:
                        w.plate(p + nn * 16, nn, along, (34, 13, wd * 0.80), ink)
    text = lambda i, j: 0 if i % 5 == 0 else (2 if j == 6 else 1 if j % 3 else 0)
    for z in (-1, 1):                                           # the hull, two long sides, each in two halves
        for q in (-1, 1):
            keel0, keel1 = P(0, -745, z * 60), P(q * 560, -720, z * 26)
            gun0, gun1 = P(0, -330, z * 505), tip[q]
            page("hull", keel0, keel1, gun1, gun0, 13, 8, text, G * z - U * 0.4)
    for q in (-1, 1):                                           # and the two ends, where the points are
        for z in (-1, 1):
            a, b = P(q * 560, -720, z * 26), tip[q]
            pts = [lerp(a, b, t) for t in np.linspace(0, 1, 22)]
            w.rod(pts, 30, 20, 42, paper)
    # the peak in the middle, opened out: the one side of it stands up behind, the other is folded down in front
    apex = P(0, 800, -500)
    for q in (-1, 1):
        def head(i, j, q=q):
            if j in (4, 5) and i > 0:
                return 2                                        # the headline
            return 0 if i % 4 == 0 else 1 if j % 3 else 0
        page("peak", P(0, -330, -500), P(q * 640, -110, -330), P(q * 60, 770, -500), P(0, 790, -500), 9, 20, head, G)
        page("back", P(0, -330, -528), P(q * 640, -110, -356), P(q * 60, 770, -528), P(0, 790, -528), 9, 20, lambda i, j: 0 if 8 < j < 13 or i % 4 == 0 else 1 if j % 3 else 0, -G)
    w.part = "crossword"                                        # on the back of the peak
    for i in range(8):
        for j in range(5):
            p = P(-126 + 36 * i, 130 + 36 * j - 40, -556)
            w.plate(p, G, U, (31, 13, 31), ink if (i * 3 + j * 5 + i * j) % 4 == 0 else leaf_)
    w.part = "gunwale"                                          # the folded edge
    for z in (-1, 1):
        for q in (-1, 1):
            w.rod([lerp(P(0, -318, z * 505), tip[q], t) for t in np.linspace(0.01, 0.985, 25)], 26, 26, 43, paper)
    w.part = "photograph"                                       # a man shaking hands with a different man
    for q in (-1, 1):
        o = lerp(P(0, -480, 350), P(q * 200, -470, 340), 0.8) + W.unit(P(0, -0.63, 0.78)) * 26
        nn = W.unit(P(q * 0.1, -0.70, 0.71))
        up = W.unit(P(0, 0.71, 0.70))
        T.turned(w, o + up * 34 + nn * 8, nn, lambda t: (28 * math.cos(1.4 * t), 18 * math.sin(1.4 * t)), 8, 2, leaf_, thick=11)
        for i in range(3):
            w.plate(o - up * (14 + 24 * i) + nn * 10, nn, S, (21, 14, 46 + 14 * i), leaf_)
        w.plate(o - up * 28 - S * q * 60 + nn * 16, nn, S, (15, 14, 66), leaf_)
    w.part = "puddle"                                           # rings, where it came to rest
    for k, r in enumerate((420, 520, 640, 780)):
        m_ = int(math.tau * r / 62)
        for i in range(m_):
            a = math.tau * (i + 0.5) / m_
            s, g = 1.35 * r * math.cos(a), 0.86 * r * math.sin(a)
            p = P(s, -760 + 5 * k, g)
            if np.linalg.norm(p) < 1145 and (i * 5 + k * 3) % 11 > 1:
                w.plate(p, U, P(-1.35 * math.sin(a), 0, 0.86 * math.cos(a)), (26 - 4 * k, 12, 56), leaf_)
    w.part = "crew"                                             # a snail, who was given the wheel
    c = P(700, 10, 0)
    d = S
    w.rod([c + S * (-70 + 34 * k) + U * (4 + 2 * k * k * (k > 3)) for k in range(6)], 44, 26, 32, ink)
    pts = [c + U * 62 - S * 10 + (S * math.cos(v) + U * math.sin(v)) * (58 - 3.6 * v) + G * 3 * v for v in np.linspace(0, 12, 34)]
    w.rod(pts, 34, 34, 18, leaf_, taper=lambda t: 1.15 - 0.6 * t)
    for z in (-1, 1):
        w.rod([c + S * (102 + 16 * t) + U * (50 + 60 * t) + G * z * (8 + 18 * t) for t in np.linspace(0, 1, 4)], 11, 11, 20, ink)
    w.part = "reeds"                                            # the edge of the puddle
    for k in range(34):
        a = 2.4 * k + 0.4
        s, g = 1050 * math.cos(a), 690 * math.sin(a) * (1 + 0.1 * math.sin(3 * k))
        foot = P(s, land(s, g), g)
        h = 330 + 130 * math.sin(2 * k)
        if np.linalg.norm(foot) > 1130 or not all(clear(foot + U * v, 330) for v in (0, h)):
            continue
        b = T.round_about(U, k)
        pts = [foot + U * h * t + b * 130 * t * t for t in np.linspace(0, 1, 9)]
        pts = [p for p in pts if np.linalg.norm(p) < 1140]
        w.rod(pts, 26, 11, h / 8 * 0.95, leaf_, taper=lambda t: 1.2 - 0.9 * t)
        if k % 3 == 0 and len(pts) > 6:
            T.stem(w, [pts[-1] + U * v for v in (-10, 40, 90)], lambda t: 21, 7, 46, ink, thick=12)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G * 1.4) < 900):
            tree(w, foot, 980, 48, ink, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G * 1.4) < 900):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(330, 270, 1060).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "bows": {"pos": P(-1020, 330, 330).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "crossword": {"pos": P(260, 260, -1070).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "above": {"pos": P(500, 900, 420).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Flotilla", "membrane": "Shipyard", "cytoplasm": ("Puddle", "layers"), "sky": "Moonroad"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Dragonfly", "Mass"), ("TreeFrog", "Time"), ("Heron", "Charge"))]
HIVES = []
