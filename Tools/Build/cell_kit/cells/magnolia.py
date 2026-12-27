"""One magnolia flower on a bare tree, with the core in the cup of it.

It is a very old idea. There were no bees yet when it was thought of, so it was built for beetles.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "magnolia"
SEED = 2333
NAME = "Far Too Early"
DESCRIPTION = "There is not a leaf on the tree. There was a frost last night and there will be one tomorrow. Everybody has told it, every single year, and it has come out anyway, as big as soup plates, in the good white dress and with no coat. The coats are on the ground, all furry, two to a flower. Fly in over the petals that have fallen open, round the core, up between the three that are still holding hands, and away over the branch. By Thursday it will all be on the lawn, and it will have been worth it."
ORIGIN = {
    "maker": "a hundred million years, and then a mild week",
    "today": "a flora in a cell flowers when it is grown",
    "needs": "a flora that flowers before anything else has woken, all at once, and drops it all together",
}
U = W.unit(np.array([0.04, 0.99, -0.04]))
G = W.unit(np.array([0.7, 0.0, 0.71]) - U * (np.array([0.7, 0.0, 0.71]) @ U))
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


AXIS = W.unit(U * 0.86 + G * 0.50)


def bloom(w, c, k, ax, pet, blush, gold, nu=15, nt=20, thick=10, whorls=3, close=0.0):
    """A magnolia about c, k its size, opening along ax."""
    x = W.unit(np.cross(ax, G + 0.02 * S))
    y = np.cross(ax, x)                                         # y runs to the front, near enough
    if y @ G < 0:
        x, y = -x, -y
    tt = [0, 0.18, 0.40, 0.65, 0.85, 1]
    shape = (([300, 510, 625, 655, 610, 500], [-500, -330, -60, 300, 620, 830], [110, 250, 350, 370, 280, 90]),
             ([320, 560, 760, 900, 985, 1010], [-520, -400, -230, 0, 250, 420], [110, 250, 350, 380, 290, 90]),
             ([330, 590, 830, 1010, 1085, 1070], [-540, -480, -430, -380, -250, -60], [100, 230, 320, 350, 260, 80]))
    turn = (math.pi / 6, math.pi / 2, math.pi / 6)
    part = w.part
    for h in range(whorls):
        rr, zz, ww = shape[h]
        for q in range(3):
            a = turn[h] + math.tau * q / 3 + 0.05 * math.sin(5 * q + h)
            o, s = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
            def f(u, t):
                R = np.interp(t, tt, rr) * (1 - 0.32 * close * t)
                Z = np.interp(t, tt, zz) + 90 * close * t
                wd = np.interp(t, tt, ww)
                cup = 0.40 * wd * u * u
                return c + (o * (R - cup * (1 if h == 0 else 0.35)) + ax * (Z + (0.40 * wd * u * u if h else 0) + 14 * math.sin(5 * u + 7 * t + q)) + s * u * wd) * k
            w.part = part + " petals"
            ok = lambda i, j: not 425 < np.linalg.norm(f(-1 + 2 * (i + 0.5) / (nu - 1), (j + 0.5) / (nt - 1))) < 1122
            T.sheet(w, f, np.linspace(-1, 1, nu), np.linspace(0, 1, nt),
                    lambda i, j: blush if j < nt * (0.20 + 0.42 * math.exp(-((i - (nu - 2) / 2) / (0.16 * nu)) ** 2)) else pet, thick=thick, skip=ok)
    w.part = part


def build(w):
    leaf_, blush, pet = W.TEAMS
    w.part = "flower"
    bloom(w, U * 0, 1.0, AXIS, pet, blush, leaf_)
    x = W.unit(np.cross(AXIS, G))
    y = np.cross(AXIS, x)
    w.part = "stamens"                                          # laid out for beetles, like firewood
    for q in range(34):
        a = W.GOLDEN * q
        o = x * math.cos(a) + y * math.sin(a)
        r = 200 + 190 * ((q * 0.7549) % 1)
        b = o * r - AXIS * math.sqrt(478 ** 2 - r * r)
        w.rod([b, b + o * 45 + AXIS * 8, b + o * 92 + AXIS * 26], 24, 20, 38, leaf_)
    w.part = "branch"                                           # bare, and it goes a long way
    twig = [-AXIS * 560, -AXIS * 700, P(-60, -720, -470), P(-330, -560, -800), P(-520, -180, -930), P(-560, 300, -880), P(-420, 700, -720)]
    line = [p for p in W.resample(twig, 40) if 440 < np.linalg.norm(p) < 1112]
    T.stem(w, line, lambda t: 74 - 44 * t, 10, 40, blush, thick=13)
    arms = (([P(-520, -180, -930), P(-820, 60, -700), P(-1000, 240, -330)], 0), ([P(-560, 300, -880), P(-300, 560, -900), P(60, 700, -830), P(420, 720, -690)], 1),
            ([P(-60, -720, -470), P(330, -560, -760), P(660, -200, -790), P(840, 180, -640)], 2))
    ends = [line[-1]]
    for pts, q in arms:
        ps = [p for p in W.resample(pts, 38) if 440 < np.linalg.norm(p) < 1112]
        T.stem(w, ps, lambda t: 40 - 20 * t, 8, 38, blush, thick=12)
        ends.append(ps[-1])
    w.part = "others"
    for q, (e, k, cl) in enumerate(zip(ends, (0.20, 0.17, 0.19, 0.18), (0.2, 0.9, 0.0, 0.7))):
        ax = W.unit(U + 0.35 * G + 0.25 * math.sin(3 * q) * S)
        c = e + ax * 560 * k
        if np.linalg.norm(c) > 960:
            c = c * 960 / np.linalg.norm(c)
        bloom(w, c, k, ax, pet, blush, leaf_, nu=6, nt=8, thick=10, whorls=3 if cl < 0.5 else 2, close=cl)
    w.part = "buds"                                             # still in their coats
    for q in range(9):
        p = line[int((0.35 + 0.6 * q / 8) * (len(line) - 1))]
        d = W.unit(S * math.cos(2.4 * q) + U * 0.8 + G * math.sin(2.4 * q))
        b = p + d * 46
        if np.linalg.norm(b + d * 150) < 1110:
            T.turned(w, b, d, lambda t: (np.interp(t, [0, 0.35, 0.8, 1], [16, 38, 25, 6]), 140 * t), 9, 6, leaf_, thick=11)
    w.part = "coats"                                            # and the coats, on the ground
    for q in range(8):
        a = 2.39996 * q + 0.3
        r = 330 + 330 * ((q * 0.7549) % 1)
        s, g = r * math.cos(a), 130 + r * math.sin(a)
        c = P(s, land(s, g) + 34, g)
        if not 660 < np.linalg.norm(c) < 1080:
            continue
        d = W.unit(P(math.cos(3 * q), 0.1, math.sin(3 * q)))
        sd = W.unit(np.cross(U, d))
        f = lambda b, t: c + d * (150 * t - 75) + (sd * math.sin(b) - U * (math.cos(b) - 0.6)) * 62 * math.sin(math.pi * (0.10 + 0.82 * t)) ** 0.7
        T.sheet(w, f, np.linspace(-1.4, 1.4, 7), np.linspace(0, 1, 7), leaf_ if q % 3 else pet, thick=12)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 900 or foot @ G > 300):
            tree(w, foot, 980, 48, blush, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 900 or p @ G > 300):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(200, 620, 930).tolist(), "target": P(0, 30, 0).tolist(), "fov": 122},
    "side": {"pos": P(1000, 400, 260).tolist(), "target": P(0, 30, 0).tolist(), "fov": 118},
    "above": {"pos": P(-330, 1050, 200).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "under": {"pos": P(820, -160, 740).tolist(), "target": P(0, 30, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Flowerpot", "membrane": "Blossom", "cytoplasm": ("Petal", "layers"), "sky": "Moonrise"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Time"), ("Butterfly", "Space"), ("Hornet", "Charge"))]
HIVES = []
