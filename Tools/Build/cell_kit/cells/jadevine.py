"""A jade vine's flower, a hanging chandelier of great hooked claws the colour of a swimming pool, with the core up in the middle of it.

It is hung for bats. They come to it upside down and it is polite enough to be upside down too.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "jadevine"
SEED = 2741
NAME = "Please Hang Up Your Hat"
DESCRIPTION = "Nobody believes the colour. People have stood under it and accused each other of paint. It is the green that you get at the deep end, and it is made entirely of claws, hundreds of them, hung in a long bunch from a rope in the dark of the wood. The claws are not for scratching. They are pegs. In the evening a bat comes in, turns over, takes hold with its feet, hangs there like a small wet umbrella, and has its supper out of the nearest one. Fly up from underneath, in between the tiers of hooks, round the core, and out along the rope."
ORIGIN = {
    "maker": "a rope of a vine, a dark wood, and a great many bats",
    "today": "a creature in a cell feeds on the wing and goes",
    "needs": "a flora flower that a creature can hang from by its feet, which opens only while its weight is on it",
}
U = W.unit(np.array([0.03, 0.99, -0.04]))
G = W.unit(np.array([0.72, 0.02, 0.69]) - U * (np.array([0.72, 0.02, 0.69]) @ U))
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


def claw(w, c, o, k, jade, keel, cap, big=True):
    """One flower: out along o, then hooked up like a peg. A deep keel, two short wings at its root, and a dark cap."""
    ok = (lambda p: 440 < np.linalg.norm(p) < 1112) if big else (lambda p: 560 < np.linalg.norm(p) < 1112)
    s = W.unit(np.cross(U, o))
    part = w.part
    def mid(t):                                                 # down and out, and round, and up to a point
        a = -0.55 + 2.55 * t
        return c + (o * (40 + 330 * math.sin(1.95 * t)) + U * (-150 * math.sin(math.pi * 0.95 * t) + 430 * t ** 2.6)) * k
    def dirn(t):
        return W.unit(mid(min(1, t + 0.03)) - mid(max(0, t - 0.03)))
    def hull(v, t):
        d = dirn(t)
        n = np.cross(s, d)                                      # to the inside of the hook
        r = 66 * (math.sin(math.pi * (0.14 + 0.82 * t)) ** 0.75) * (1 - 0.45 * t) + 5
        a = 2.45 * v
        return mid(t) + (s * math.sin(a) * 0.62 + n * -math.cos(a) * (1 if n @ U < 0 else -1) * -1.0) * r * k
    nv, nt = (9, 13) if big else (4, 7)
    w.part = part + " claw"
    T.sheet(w, hull, np.linspace(-1, 1, nv), np.linspace(0, 1, nt), jade, thick=12 if big else 11,
            skip=lambda i, j: not ok(hull(-1 + 2 * (i + 0.5) / (nv - 1), (j + 0.5) / (nt - 1))) or not clear(mid((j + 0.5) / (nt - 1)), 170))
    if big:
        w.part = part + " keel"
        pts = [mid(t) - W.unit(np.cross(s, dirn(t))) * (66 * math.sin(math.pi * (0.14 + 0.82 * t)) ** 0.75 * (1 - 0.45 * t) + 30) * k * (1 if np.cross(s, dirn(t)) @ U > 0 else -1) for t in np.linspace(0.08, 0.92, 16)]
        pts = [p for p in W.resample(pts, 34) if ok(p) and clear(p, 180)]
        if len(pts) > 2:
            w.rod(pts, 13, 20, 33, keel)
        w.part = part + " wings"
        for z in (-1, 1):
            p = mid(0.12) + s * z * 66 * k
            if clear(p, 190) and ok(p):
                T.leaf(w, p, W.unit(o * 0.7 + U * 0.55 + s * z * 0.45), W.unit(s * z), 150 * k, 70 * k, jade, fold=0.1, thick=11)
        w.part = part + " cap"
        b = mid(0.0)
        if ok(b):
            T.turned(w, b - o * 34 * k, o, lambda t: ((30 + 46 * t) * k, 74 * t * k), 8, 4, cap, thick=12)
    w.part = part


def bat(w, c, dark, k=1.0):
    """Hung by its feet, wrapped in its own coat."""
    T.turned(w, c, -U, lambda t: (44 * k * math.sin(math.pi * (0.08 + 0.86 * t)) ** 0.8, 150 * k * t), 7, 6, dark, thick=11)
    w.plate(c - U * 176 * k, U, G, (40 * k, 36 * k, 40 * k), dark)
    for z in (-1, 1):
        w.plate(c - U * 214 * k + S * z * 22 * k, G, U, (18 * k, 11, 38 * k), dark)
        w.rod([c + S * z * 14 * k + U * 8, c + S * z * 14 * k + U * 34], 9, 9, 25, dark)


def build(w):
    leaf_, dark, jade = W.TEAMS
    w.part = "great"
    for r, (y, rr, n, k) in enumerate(((560, 330, 7, 0.90), (330, 470, 8, 1.0), (60, 540, 9, 1.06), (-210, 500, 8, 1.0), (-450, 330, 6, 0.90))):
        for q in range(n):
            a = math.tau * (q + 0.5 * (r % 2)) / n + 0.12 * r
            o = S * math.cos(a) + G * math.sin(a)
            claw(w, U * y + o * rr, o, k, jade, leaf_, dark)
    w.part = "stalks"
    for r, (y, rr, n) in enumerate(((560, 330, 7), (330, 470, 8), (60, 540, 9), (-210, 500, 8), (-450, 330, 6))):
        for q in range(n):
            a = math.tau * (q + 0.5 * (r % 2)) / n + 0.12 * r
            o = S * math.cos(a) + G * math.sin(a)
            p, e = U * (y + 120) + o * max(60, rr - 160), U * y + o * (rr - 40)
            pts = [x for x in W.resample([p, e], 30) if np.linalg.norm(x) > 446]
            if len(pts) > 1:
                w.rod(pts, 14, 14, 29, dark)
    w.part = "rope"
    T.stem(w, list(W.resample([U * 470, U * 760, U * 1090 - S * 60], 34)), lambda t: 40 + 14 * t, 7, 33, dark, thick=13)
    w.part = "vine"
    pts = [P(-900, 420, -330), P(-520, 850, -300), P(-60, 1020, -200), P(480, 880, -300), P(900, 420, -330)]
    line = [p for p in W.resample(pts, 38) if 640 < np.linalg.norm(p) < 1098]
    T.stem(w, line, lambda t: 34 + 10 * math.sin(9 * t), 6, 37, dark, thick=12)
    for q in range(14):
        c = line[int((0.03 + 0.07 * q) * (len(line) - 1))]
        for m in (-1, 0, 1):
            o = W.unit(-U * 0.5 + S * 0.7 * m + G * (0.5 if q % 2 else -0.6))
            if clear(c + o * 170, 240):
                T.leaf(w, c + o * 46, o, W.unit(U * 0.5 + G * 0.6), 170, 74, leaf_, fold=0.12, thick=11)
    w.part = "young ones"                                       # still in bud, along the vine
    for q, (s, u, g, L) in enumerate(((-700, 560, -350, 330), (690, 560, -360, 300), (-840, 330, -250, 260), (850, 330, -240, 280))):
        c = P(s, u, g)
        w.rod([c + U * 40, c - U * L * 0.5, c - U * L], 13, 13, L * 0.48, dark)
        for m in range(11):
            a = 2.39996 * m
            o = S * math.cos(a) + G * math.sin(a)
            b = c - U * (L * (m + 0.5) / 11)
            if clear(b + o * 80, 250) and np.linalg.norm(b + o * 90) < 1108:
                claw(w, b + o * 16, o, 0.30 - 0.012 * m, jade, leaf_, dark, big=False)
    w.part = "guests"
    for q, (a, y, r) in enumerate(((0.5, -330, 800), (2.4, -330, 800), (3.9, -60, 890), (5.4, -80, 890), (1.45, -560, 640), (4.7, -560, 640))):
        c = (S * math.cos(a) + G * math.sin(a)) * r + U * y
        if clear(c - U * 100, 260) and np.linalg.norm(c - U * 230) < 1105:
            bat(w, c, dark)
    w.part = "dropped"                                          # it lets the old ones fall, and the floor goes blue
    for q in range(34):
        a = 2.39996 * q
        r = 120 + 520 * math.sqrt((q + 0.5) / 34)
        s, g = r * math.cos(a), r * math.sin(a)
        c = P(s, land(s, g) + 36, g)
        if clear(c, 230):
            claw(w, c, W.unit(S * math.cos(3 * q) + G * math.sin(3 * q)), 0.26, jade, leaf_, dark, big=False)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, leaf_, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 960 or p @ G > 200):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(-420, -430, 950).tolist(), "target": P(0, 60, 0).tolist(), "fov": 122},
    "side": {"pos": P(1100, 160, 260).tolist(), "target": P(0, 30, 0).tolist(), "fov": 120},
    "front": {"pos": P(140, -150, 1110).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "above": {"pos": P(-520, 760, 740).tolist(), "target": P(0, 30, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Probablysour", "membrane": "Monkeyvines", "cytoplasm": ("Swingby", "layers"), "sky": "Untildark"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("TreeFrog", "Mass"), ("Butterfly", "Space"), ("Beetle", "Mass"))]
HIVES = []
