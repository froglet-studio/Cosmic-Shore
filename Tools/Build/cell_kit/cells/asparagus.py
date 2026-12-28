"""A great spear of asparagus coming up through the bed, its scales just parting, with the core shut in the tip.

It grows a hand's breadth in a day. Nobody has ever caught it at it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "asparagus"
SEED = 2719
NAME = "It Was Not There Yesterday"
DESCRIPTION = "Turn round and look at it. There. It has stopped. It was up to your knee when you went in for tea and now it is up to your hat, and it is standing quite still with the look of somebody who has been there all along. The gardener has sat up all night with a lamp and a ruler and it did nothing whatever until he sneezed. Pick it today. By the end of the week it will be a cloud as tall as a door, with red berries in it, and it will not discuss the matter. Fly in where the big scales have parted, round the core, and up out of the very tip."
ORIGIN = {
    "maker": "a bed of sand and old seaweed, and ten years of leaving it alone",
    "today": "a flora in a cell grows at the same pace whether or not anyone is there",
    "needs": "a flora that grows only while no pilot is looking at it, and stands still the moment one turns round",
}
U = W.unit(np.array([0.02, 0.99, 0.05]))
G = W.unit(np.array([0.7, -0.05, 0.71]) - U * (np.array([0.7, -0.05, 0.71]) @ U))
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


def wide(y):                                                    # how stout the spear is at a height
    if y < -300:
        return 430 + 60 * (y + 300) / 640 * -0.4
    if y < 80:
        return 430 + 120 * math.sin(math.pi / 2 * (y + 300) / 380)
    return 550 * max(0.0, 1 - ((y - 80) / 1010) ** 1.7) + 8


def build(w):
    leaf_, tip, flesh = W.TEAMS
    ok = lambda p: 440 < np.linalg.norm(p) < 1112
    way = math.pi / 2                                           # the side that has begun to open, which is G
    off = lambda a: abs((a - way + math.pi) % math.tau - math.pi)
    at = lambda a, y, r=0.0: S * math.cos(a) * (wide(y) + r) + G * math.sin(a) * (wide(y) + r) + U * y
    w.part = "spear"
    AA = np.linspace(0, math.tau, 29)
    YY = np.linspace(-900, 1010, 30)
    gone = lambda a, y: -330 < y < 700 and off(a) < 0.98 * math.cos(math.pi * (y - 185) / 1100)
    T.sheet(w, lambda a, y: at(a, y), AA, YY, flesh, thick=13,
            skip=lambda i, j: not ok(at(AA[i], (YY[j] + YY[j + 1]) / 2)) or gone((AA[i] + AA[i + 1]) / 2, (YY[j] + YY[j + 1]) / 2))
    w.part = "lining"
    BB = np.linspace(0, math.tau, 25)
    ZZ = np.linspace(-300, 780, 15)
    inn = lambda a, y: at(a, y, -52)
    T.sheet(w, inn, BB, ZZ, leaf_, thick=11, skip=lambda i, j: not ok(inn(BB[i], (ZZ[j] + ZZ[j + 1]) / 2)) or gone((BB[i] + BB[i + 1]) / 2, (ZZ[j] + ZZ[j + 1]) / 2))
    w.part = "scales"                                           # close as slates at the top, and further and further apart below
    n = 0
    for q in range(46):
        t = (q + 0.5) / 46
        y = -760 + 1640 * t ** 0.74
        a = 2.39996 * q + 0.3
        L = 400 - 190 * t
        o = S * math.cos(a) + G * math.sin(a)
        lift = 0.16 + (0.75 if off(a) < 1.15 and -420 < y < 560 else 0.0)
        s = np.cross(U, o)
        b = at(a, y, 26)
        def scale(v, u, b=b, o=o, s=s, L=L, lift=lift, y=y):    # a three-cornered boat, pressed on the spear and turned back at the point
            wd = L * 0.46 * (1 - u) ** 0.62
            yy = y + L * u
            lean = wide(yy) - wide(y) if yy < 1060 else 0
            return b + U * L * u * (1 - 0.35 * lift) + o * (lean * (1 - lift) + 14 + 230 * lift * u ** 1.6 - 0.16 * wd * v * v) + s * wd * v
        if not clear(b, 170):
            continue
        T.sheet(w, scale, np.linspace(-1, 1, 6), np.linspace(0, 0.96, 7), tip, thick=13, skip=lambda i, j, f=scale: not ok(f(0, (j + 0.5) / 6.3)) or not clear(f(0, (j + 0.5) / 6.3), 160))
        n += 1
    w.part = "buds"                                             # behind every scale, a whole branch waiting
    for q in range(46):
        t = (q + 0.5) / 46
        y = -760 + 1640 * t ** 0.74
        a = 2.39996 * q + 0.3
        if off(a) < 1.15 and -420 < y < 560:
            o = S * math.cos(a) + G * math.sin(a)
            c = at(a, y + 70, 70)
            if ok(c + o * 90) and clear(c, 200):
                for m in range(5):
                    d = W.unit(U + o * 0.5 + np.cross(U, o) * (m - 2) * 0.28)
                    w.rod([c, c + d * 60, c + d * 118], 26, 20, 57, leaf_, taper=lambda t: 1 - 0.7 * t)
    w.part = "others"                                           # they were not there either
    for q, (s, g, h) in enumerate(((-640, 420, 400), (650, 380, 520), (-820, -60, 620), (830, -120, 360), (-480, -640, 560), (500, -640, 640), (0, -800, 420), (-300, 760, 190), (380, 740, 250))):
        b = P(s, land(s, g), g)
        r = 50 + 0.04 * h
        if not clear(b + U * h * 0.7, 300) or np.linalg.norm(b + U * (h + 20)) > 1100:
            continue
        T.turned(w, b, U, lambda t, r=r, h=h: (r * (1 - max(0, (t - 0.55) / 0.45) ** 1.7) + 4, h * t), 7, max(5, int(h / 62)), flesh, thick=12)
        for m in range(9):
            t = 0.12 + 0.80 * (m / 9.0) ** 0.8
            a = 2.4 * m + q
            o = S * math.cos(a) + G * math.sin(a)
            rr = r * (1 - max(0, (t - 0.55) / 0.45) ** 1.7) + 16
            T.leaf(w, b + U * h * t + o * rr, W.unit(U + 0.12 * o), o, 84, 42, tip, fold=0.1, thick=11)
    w.part = "gone to feather"                                  # the one that was not picked
    s, g = -720, -420
    b = P(s, land(s, g), g)
    pts = [b, b + U * 330, b + U * 640 + S * 40, b + U * 900 + S * 110]
    line = [p for p in W.resample(pts, 34) if np.linalg.norm(p) < 1100]
    w.rod(line, 26, 25, 33, leaf_, taper=lambda t: 1 - 0.6 * t)
    for q in range(26):
        c = line[int((0.22 + 0.029 * q) * (len(line) - 1))]
        a = 2.39996 * q
        d = W.unit(S * math.cos(a) + G * math.sin(a) + 0.35 * U)
        L = 210 - 5 * q
        if not clear(c + d * L, 230):
            continue
        ends = [p for p in W.resample([c + d * 20, c + d * L * 0.6, c + d * L - U * 16], 30) if ok(p)]
        if len(ends) > 1:
            w.rod(ends, 10, 9, 29, leaf_)
            for m, p in enumerate(ends[1:]):
                e = np.cross(d, U)
                for z in (-1, 1):
                    w.rod([p + e * z * 8, p + e * z * 46 + d * 20 + U * 14], 9, 9, 48, leaf_)
            if q % 3 == 0:
                w.plate(ends[-1] - U * 18, U, d, (22, 20, 22), flesh)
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
    "whole": {"pos": P(150, 240, 1110).tolist(), "target": P(0, 90, 0).tolist(), "fov": 122},
    "side": {"pos": P(1060, 220, 420).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "above": {"pos": P(-520, 900, 520).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "low": {"pos": P(-430, -380, 980).tolist(), "target": P(0, 90, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Seesaw", "membrane": "Courthouse", "cytoplasm": ("Harvest", "layers"), "sky": "Gauze"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Charge"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Gecko", "Mass"))]
HIVES = []
