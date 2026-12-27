"""A spindle berry open on its twig in November, four lobes thrown up over the core and four seeds hung out.

The wood made spindles, once. The berries have only ever been for show.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "spindle"
SEED = 2341
NAME = "Nobody Said They Went Together"
DESCRIPTION = "All year it is a hedge and you would walk straight past. Then in November, when everything else has gone brown and is trying to be sensible, it puts on the brightest thing it can find, and opens it, and hangs four more out from underneath in the one colour that you must never wear with it. Fly in under a lobe, past a seed on its thread, round the core, up into the roof where the four doors meet, and out the other side. The robins think that it is marvellous."
ORIGIN = {
    "maker": "a hedge, in the last week before the snow",
    "today": "a flora in a cell wears one colour to a part",
    "needs": "a flora whose fruit opens late and hangs its seeds out on threads, where they swing",
}
U = W.unit(np.array([0.04, 0.99, 0.05]))
G = W.unit(np.array([0.7, 0.04, -0.71]) - U * (np.array([0.7, 0.04, -0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 940.0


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



def capsule(w, c, k, up, x, shell, lining, seed, leaf_, na=72, nt=17, thick=12, seeds=4, skins=True):
    """An open four-lobed capsule hung from above c; k its size, x the way one lobe points."""
    y = np.cross(up, x)
    part = w.part
    ok = lambda p: 424 < np.linalg.norm(p) < 1122
    lobe = lambda a: abs(math.cos(2 * a)) ** 0.75
    def skin(a, t, in_=1.0):
        L = lobe(a)
        R = np.interp(t, [0, 0.15, 0.4, 0.65, 0.85, 1], [60, 300, 560, 690, 790, 900]) * (0.62 + 0.38 * L) * in_
        H = np.interp(t, [0, 0.15, 0.4, 0.65, 0.85, 1], [640, 700, 610, 330, 130, 80]) * (0.90 + 0.10 * L) * (0.88 + 0.12 * in_) + (1 - L) * 60 * t - (1 - in_) * 330
        return c + ((x * math.cos(a) + y * math.sin(a)) * R + up * H) * k
    A = [math.tau * i / na for i in range(na + 1)]
    split = lambda i, j: lobe(math.tau * (i + 0.5) / na) < 0.30 and j > 0.52 * nt
    w.part = part + " shell"
    T.sheet(w, skin, A, np.linspace(0, 1, nt), shell, thick=thick, skip=lambda i, j: split(i, j) or not ok(skin(A[i], (j + 0.5) / (nt - 1))))
    if skins:
        w.part = part + " lining"
        T.sheet(w, lambda a, t: skin(a, 0.24 + 0.72 * t, 0.93), A, np.linspace(0, 1, nt - 5), lining, thick=thick,
                skip=lambda i, j: lobe(math.tau * (i + 0.5) / na) < 0.34 and j > 0.40 * nt or not ok(skin(A[i], 0.24 + 0.72 * (j + 0.5) / (nt - 6), 0.93)))
    for q in range(seeds):                                      # one to each room, let down on a thread
        a = math.tau * q / 4
        o = x * math.cos(a) + y * math.sin(a)
        top = c + (o * 640 + up * 270) * k
        drop = (330 + 130 * math.sin(2.3 * q + 1)) * k
        s0 = c + (o * 690 + up * 270) * k - U * drop
        w.part = part + " threads"
        w.rod([top - U * 18 * k, (top + s0) / 2 + o * 20 * k, s0 + U * 150 * k], max(13, 20 * k), max(12, 18 * k), max(24, 36 * k), lining)
        w.part = part + " seeds"
        T.turned(w, s0 + U * 150 * k, -U, lambda t: (172 * k * math.sin(math.pi * (0.06 + 0.88 * t)) ** 0.8, 330 * k * t), max(8, int(20 * k ** 0.5)), max(5, int(11 * k ** 0.5)), seed, thick=thick)
    w.part = part


def build(w):
    leaf_, seed, shell = W.TEAMS
    a = 0.785 + 0.12                                            # a gap to the front, a seed either side of it
    x = S * math.cos(a) + G * math.sin(a)
    w.part = "berry"
    capsule(w, U * 0, 1.0, U, x, shell, shell, seed, leaf_, skins=False)
    w.part = "twig"
    main = [P(-1010, 250, -330), P(-760, 640, -330), P(-400, 900, -220), P(0, 960, -60), P(420, 900, -240), P(760, 640, -330), P(960, 330, -330)]
    line = [p for p in W.resample(main, 40) if np.linalg.norm(p) < 1110]
    T.stem(w, line, lambda t: 44 - 16 * t, 8, 40, leaf_, thick=13)   # square, as its twigs are, and corky at the corners
    w.rod([U * v for v in np.arange(700, 945, 36)], 34, 32, 35, leaf_)
    w.part = "others"
    for q, (t, k, opened) in enumerate(((0.10, 0.17, 1), (0.23, 0.15, 0), (0.33, 0.16, 1), (0.67, 0.17, 1), (0.78, 0.14, 0), (0.90, 0.17, 1))):
        p = line[int(t * (len(line) - 1))]
        c = p - U * (150 + 640 * k) - G * (120 if q in (2, 3) else 30)
        if np.linalg.norm(c) < 660:
            c = c * 680 / np.linalg.norm(c)
        b = 1.1 * q
        x2 = S * math.cos(b) + G * math.sin(b)
        w.rod([p - U * 20, (p + c) / 2 + U * 40, c + U * 690 * k], 17, 16, 30, leaf_)
        if opened:
            capsule(w, c, k, U, x2, shell, shell, seed, leaf_, na=20, nt=7, thick=10, skins=False)
        else:                                                   # a square little cushion, still shut
            y2 = np.cross(U, x2)
            f = lambda a, t: c + ((x2 * math.cos(a) + y2 * math.sin(a)) * 690 * math.sin(math.pi * (0.04 + 0.92 * t)) * (0.66 + 0.34 * abs(math.cos(2 * a)) ** 0.75) + U * 440 * math.cos(math.pi * (0.04 + 0.92 * t))) * k
            T.sheet(w, f, [math.tau * i / 20 for i in range(21)], np.linspace(0, 1, 8), shell, thick=10)
    w.part = "leaves"                                           # the last few
    for q in range(20):
        p = line[int((q + 0.5) / 20 * (len(line) - 1))]
        d = W.unit(S * 0.7 * math.cos(2.4 * q) + G * math.sin(2.4 * q) - 0.35 * U * (1 if q % 2 else -1))
        if np.linalg.norm(p + d * 270) < 1110 and np.linalg.norm(p + d * 270) > 560 and clear(p + d * 150, 330):
            T.leaf(w, p + d * 62, d, W.unit(U + 0.2 * S), 205, 84, leaf_, fold=0.2, thick=11)
    w.part = "dropped"
    for q in range(12):
        a = 2.39996 * q
        r = 230 + 420 * ((q * 0.618) % 1)
        s, g = r * math.cos(a), 100 + r * math.sin(a)
        c = P(s, land(s, g) + 40, g)
        if 660 < np.linalg.norm(c) < 1090:
            d = W.unit(P(math.cos(q), 0.1, math.sin(q)))
            T.turned(w, c - d * 48, d, lambda t: (36 * math.sin(math.pi * (0.08 + 0.84 * t)), 96 * t), 9, 5, seed, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 900 or foot @ G > 320):
            tree(w, foot, 980, 48, seed, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 900 or p @ G > 320):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(130, 60, 1120).tolist(), "target": P(0, 60, 0).tolist(), "fov": 122},
    "below": {"pos": P(-330, -560, 880).tolist(), "target": P(0, 60, 0).tolist(), "fov": 118},
    "side": {"pos": P(1060, -60, 240).tolist(), "target": P(0, 60, 0).tolist(), "fov": 118},
    "above": {"pos": P(-430, 720, 780).tolist(), "target": P(0, 60, 0).tolist(), "fov": 118},
}
PARTS = {"nucleus": "Winepress", "membrane": "Airship", "cytoplasm": ("Cordial", "layers"), "sky": "Bonfires"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Time"), ("Hornet", "Charge"))]
HIVES = []
