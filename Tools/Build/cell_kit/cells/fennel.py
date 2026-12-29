"""One bulb of fennel, fat ribbed coats folded left over right round the core, hollow stalks above them and a cloud of green hair.

It smells of aniseed. It has been told.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "fennel"
SEED = 2857
NAME = "It Is Not Celery"
DESCRIPTION = "People buy it by accident. They get it home and put it on the table and walk round it. It is white and it is fat and it is folded over itself left and right like somebody holding their coat shut in a wind, and out of the top come five drainpipes, and out of the drainpipes comes a great deal of green hair. Somebody bites a bit. Then there is a silence, and then somebody says, liquorice. It sits in the bottom of the fridge with its coat done up, next to the celery, and it does not say a word to it. Fly in where the coat has come open, round the core, up any one of the drainpipes, and out through the hair."
ORIGIN = {
    "maker": "a warm bank by the sea, and a market stall with no labels",
    "today": "a flora grows its leaves off a stem",
    "needs": "a flora with no stem at all, whose leaves wrap one another so tightly at the foot that they make a room",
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


def frond(w, p, d, up, L, dom, k, wide=11):
    """A plume like green hair: a stalk, side stalks, and hairs on those."""
    side = W.unit(np.cross(d, up))
    tip = p + d * L + up * L * 0.10
    if not (440 < np.linalg.norm(tip) < 1112 and clear(p + d * L * 0.5, 330)):
        return
    w.rod([p, p + d * L * 0.5 + up * L * 0.07, tip], wide, wide * 0.8, L * 0.34, dom)
    for i in range(5):
        t = 0.22 + 0.17 * i
        for m in (-1, 1):
            a = p + d * L * t + up * L * 0.07 * t
            e = W.unit(d * 0.9 + side * m + up * 0.12 * math.sin(k + i))
            l2 = L * 0.42 * (1.12 - t)
            if np.linalg.norm(a + e * l2 * 1.2) > 1112 or np.linalg.norm(a + e * l2) < 440:
                continue
            w.rod([a + e * 9, a + e * l2], wide * 0.9, wide * 0.7, l2 * 0.48, dom)
            for z in (-1, 1):
                h = W.unit(e + z * 0.8 * np.cross(e, up))
                b = a + e * l2 * 0.62
                w.rod([b + h * 8, b + h * l2 * 0.5], wide * 0.8, wide * 0.7, l2 * 0.5, dom)


def bulb(w, c, k, up, x, y, white, green, big=True, coats=6):
    """The coats, each a third of the way round and ribbed, left over right; returns the head of each."""
    ok = (lambda p: 442 < np.linalg.norm(p) < 1108 and clear(p, 180)) if big else (lambda p: np.linalg.norm(p) < 1108)
    heads = []
    part = w.part
    for q in range(coats):
        z = 1 if q % 2 else -1
        a0 = z * (1.18 + 0.36 * (q // 2) + (0.10 if z > 0 else 0))  # the front ones part, the back ones close
        R = 700 - 32 * q
        half = 1.02 - 0.06 * q
        def f(v, t, a0=a0, R=R, half=half):
            b = math.pi - 0.36 - 2.16 * t
            wrap = half * (1 - 0.78 * (max(0, t - 0.45) / 0.55) ** 0.8)
            o = x * math.cos(a0 + wrap * v) + y * math.sin(a0 + wrap * v)
            r = R * (1 + 0.012 * math.cos(9 * math.pi * v)) * (1 - 0.10 * v * v)
            return c + (up * math.cos(b) * r * 0.98 + up * 300 * max(0, t - 0.62) + o * math.sin(b) * r) * k
        nv, nt = (19, 19) if big else (7, 6)
        vs, ts = np.linspace(-1, 1, nv), np.linspace(0, 1, nt)
        w.part = part + " coats"
        T.sheet(w, f, vs, ts, (lambda i, j: green if i % 4 == 1 and j > 5 else white) if big else white, thick=11,
                skip=lambda i, j, f=f: not ok(f((vs[i] + vs[i + 1]) / 2, (ts[j] + ts[j + 1]) / 2)))
        heads.append((f(0, 1.0), a0))
    w.part = part
    return heads


def build(w):
    leaf_, green, white = W.TEAMS
    up = W.unit(U * 0.985 - S * 0.10 - G * 0.12)
    x = W.unit(G - up * (G @ up)); y = np.cross(x, up)
    w.part = "great"
    heads = bulb(w, U * 0, 1.0, up, x, y, white, green)
    for q, (h, a0) in enumerate(heads):                         # a drainpipe out of every coat
        o = x * math.cos(a0) + y * math.sin(a0)
        d = W.unit(up + o * (0.10 + 0.10 * (q % 3)))
        L = 210 + 60 * (q % 3)
        path = [h + d * L * t + o * 60 * t * t for t in np.linspace(0.02, 1, 10)]
        path = [p for p in path if 460 < np.linalg.norm(p) < 1080 and clear(p, 330)]
        w.part = "great pipes"
        if len(path) > 3:
            T.stem(w, path, lambda t: 84 - 20 * t, 10, 33, green, thick=12)
            e = path[-1]
            w.part = "great hair"
            for m in range(6):
                z = W.unit(T.round_about(d, m + 0.4 * q) + 0.55 * d - 0.35 * U)
                frond(w, e + z * 30, z, d, 330, leaf_, m + q)
    w.part = "root"                                             # where it was cut
    T.turned(w, -up * 720, up, lambda v: (120 + 110 * v, 60 * v), 14, 3, green, thick=12)
    w.part = "side hair"                                        # one stalk has slipped down beside it
    for z in (-1, 1):
        a = 1.7 * z
        o = x * math.cos(a) + y * math.sin(a)
        for m in range(4):
            p = o * 790 + up * (-240 + 150 * m)
            if clear(p, 260):
                frond(w, p, W.unit(o * 0.6 + up * (0.5 - 0.3 * m) + G * 0.5), up, 250, leaf_, m)
    w.part = "bed"                                              # a row of them, growing, all with their coats shut
    for q, (s, g) in enumerate(((-560, 520), (-250, 640), (270, 640), (580, 520), (-800, 160), (820, 160), (-760, -330), (780, -340), (-330, -760), (340, -760))):
        b = P(s, land(s, g), g)
        c = b + U * 74
        if not clear(c + U * 60, 260) or np.linalg.norm(c) < 540:
            continue
        x2 = T.round_about(U, q)
        hs = bulb(w, c, 0.115, U, x2, np.cross(x2, U), white, green, big=False, coats=4)
        for m, (h, a0) in enumerate(hs):
            o = x2 * math.cos(a0) + np.cross(x2, U) * math.sin(a0)
            t2 = h + U * 120 + o * 40
            w.rod([h + U * 6, t2], 17, 16, 60, green)
            for r in range(3):
                frond(w, t2, W.unit(U * 0.8 + T.round_about(U, 2.1 * r + m)), U, 130, leaf_, r + q, wide=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, green, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(60, 220, 1110).tolist(), "target": P(0, 70, 0).tolist(), "fov": 122},
    "side": {"pos": P(-1050, 260, 420).tolist(), "target": P(0, 70, 0).tolist(), "fov": 120},
    "above": {"pos": P(400, 950, 480).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "low": {"pos": P(-420, -330, 990).tolist(), "target": P(0, 110, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Pomegranate", "membrane": "Slices", "cytoplasm": ("Feather", "layers"), "sky": "Pigsmight"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Space"), ("Beetle", "Mass"), ("Ant", "Charge"), ("Wisp", "Time"), ("Butterfly", "Charge"), ("Ant", "Mass"))]
HIVES = []
