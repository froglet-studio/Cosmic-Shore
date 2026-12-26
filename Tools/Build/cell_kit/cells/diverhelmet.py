"""A diver's copper helmet in the middle of a wood, with the core inside looking out.

The sea was here when it was put down. It has only gone out.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "diverhelmet"
SEED = 2131
NAME = "It Has Only Gone Out"
DESCRIPTION = "There was sea here, all the way up to where the owls are, and somebody walked about on the bottom of it in a hat with windows. Then the tide went out, and it has been out for a good long while. Fly in at the front where the glass is open, round the core, up to the little window in the top, and out along the air pipe. Nobody has moved any of it. You would feel very silly if the sea came back."
ORIGIN = {
    "maker": "a coppersmith, for somebody who wanted to see",
    "today": "a cell has never been under anything",
    "needs": "a dead flora with windows in it, that keeps a room of air when the cell round it fills up",
}
U = W.unit(np.array([-0.04, 0.99, 0.04]))
G = W.unit(np.array([0.7, 0.04, 0.71]) - U * (np.array([0.7, 0.04, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 900.0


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
    leaf_, brass, copper = W.TEAMS
    R = 610.0
    windows = ((W.unit(P(0, 0.02, 1)), 372.0), (W.unit(P(1, 0.03, 0.12)), 270.0), (W.unit(P(-1, 0.03, 0.12)), 270.0), (W.unit(P(0, 0.80, 0.62)), 170.0))
    dirn = lambda a, b: S * math.sin(a) * math.cos(b) + G * math.cos(a) * math.cos(b) + U * math.sin(b)
    def hole(d, more=0.0):
        return any(d @ o > 0 and np.linalg.norm(d * R - o * (d @ o) * R) < r + more for o, r in windows)
    A = [math.tau * i / 66 for i in range(67)]
    B = np.linspace(-0.86, 1.50, 27)
    w.part = "helmet"
    mid = lambda i, j: dirn((A[i] + A[i + 1]) / 2, (B[j] + B[j + 1]) / 2)
    T.sheet(w, lambda a, b: dirn(a, b) * R, A, B, copper, skip=lambda i, j: hole(mid(i, j), 8), thick=12)
    w.part = "windows"                                          # a brass rim, twelve nuts, and bars across the side ones
    for q, (o, r) in enumerate(windows):
        e1 = W.unit(np.cross(U if abs(o @ U) < 0.9 else S, o))
        e2 = np.cross(o, e1)
        h = math.sqrt(R * R - r * r)
        for h2, r2, wd in ((h + 26, r + 6, 40), (h + 60, r + 2, 40)):
            w.ring(o * h2, o, r2, 30, wd, int(r2 / 7), brass)
        for k in range(12):
            a = math.tau * k / 12
            d = e1 * math.cos(a) + e2 * math.sin(a)
            T.turned(w, o * (h + 6) + d * (r + 52), o, lambda t: (19, 44 * t), 6, 2, leaf_, thick=11)
        if q:                                                   # so that a fish cannot get at you
            for k in (-1, 0, 1):
                for d, f in ((e1, e2), (e2, e1)):
                    L = math.sqrt(r * r - (k * r * 0.5) ** 2)
                    w.rod([o * (h + 96 + 8 * (d is e1)) + d * k * r * 0.5 + f * v for v in np.linspace(-L, L, 9)], 20, 18, L / 4.6, brass)
    w.part = "door"                                             # the front one, swung open on its hinge
    o = W.unit(P(-0.66, 0.0, 0.75))
    e1 = W.unit(np.cross(U, o))
    c = P(-690, 10, 520)
    for r2 in (300, 262):
        w.ring(c, o, r2, 34, 34, int(r2 / 7), brass)
    for k in range(-3, 4):
        L = math.sqrt(250 ** 2 - (k * 72) ** 2)
        w.rod([c + e1 * k * 72 + U * v for v in np.linspace(-L, L, 9)], 18, 16, L / 4.6, brass)
    w.part = "collar"                                           # the ring it screws down on, and the plate that sits on the shoulders
    for u, r in ((-478, 476), (-520, 506)):
        w.ring(U * u, U, r, 34, 34, 66, brass)
    prof = lambda t: (np.interp(t, [0, 0.35, 0.75, 1], [500, 640, 770, 800]), np.interp(t, [0, 0.35, 0.75, 1], [-548, -590, -680, -790]))
    dip = lambda a: 1.0 + 0.0 * a
    T.sheet(w, lambda a, t: (S * math.sin(a) + G * 0.86 * math.cos(a)) * prof(t)[0] + U * prof(t)[1], A, np.linspace(0, 1, 9), copper, thick=12)
    for k in range(16):
        a = math.tau * (k + 0.5) / 16
        d = S * math.sin(a) + G * 0.86 * math.cos(a)
        T.turned(w, d * 716 + U * -628, W.unit(U + 0.6 * d), lambda t: (24, 40 * t), 6, 2, leaf_, thick=11)
    w.part = "valve"
    b = W.unit(P(-0.62, 0.50, -0.55))
    T.turned(w, b * 612, b, lambda t: (np.interp(t, [0, 0.4, 0.5, 1], [66, 58, 92, 80]), 120 * t), 14, 4, brass, thick=12)
    w.part = "pipe"                                             # it goes back to a boat. There was a boat
    b = W.unit(P(0.45, 0.42, -0.79))
    pts = [b * 600, b * 760, P(520, 330, -760), P(700, -60, -740), P(610, -520, -660), P(300, -780, -640), P(-120, -800, -640), P(-520, -720, -560), P(-800, -590, -300)]
    path = [p for p in W.resample(pts, 34) if 500 < np.linalg.norm(p) < 1090]
    T.stem(w, path, lambda t: 52, 11, 34, leaf_, thick=11)
    for i in range(2, len(path) - 1, 4):
        w.ring(path[i], W.unit(path[i + 1] - path[i - 1]), 68, 26, 18, 12, brass)
    w.part = "bubbles"                                          # the last of them have not got anywhere yet
    for k in range(9):
        c = b * 0 + P(-420 + 60 * math.sin(2.1 * k), 560 + 52 * k, -330 + 46 * math.cos(1.7 * k))
        r = 22 + 7 * (k % 4)
        if np.linalg.norm(c) < 1080:
            T.turned(w, c - U * r, U, lambda t: (r * math.sin(math.pi * (0.08 + 0.84 * t)), r * (1 - math.cos(math.pi * (0.08 + 0.84 * t)))), 10, 5, leaf_, thick=11)
    w.part = "boots"                                            # lead, and very well made, and side by side
    for z in (0, 1):
        c = P(560 + 150 * z, land(560 + 150 * z, 640) + 30, 620 - 30 * z)
        d = W.unit(P(0.15, 0, 1))
        q = np.cross(U, d)
        T.turned(w, c + U * 10, U, lambda t: (np.interp(t, [0, 0.4, 1], [64, 56, 66]), 200 * t), 14, 6, copper, thick=11)
        T.turned(w, c + d * 30 + U * 44, d, lambda t: (60 * math.cos(1.4 * t ** 2), 130 * t), 12, 4, brass, thick=11)
        for i in range(5):
            for j in range(3):
                w.plate(c + d * (44 * i - 52) + q * 42 * (j - 1) - U * 22, U, d, (39, 20, 41), brass)
    w.part = "starfish"                                         # it was here before the trees
    c = P(-560, land(-560, 640) + 24, 610)
    for k in range(5):
        a = math.tau * k / 5
        o = S * math.cos(a) + G * math.sin(a)
        for r, wd in ((22, 46), (62, 38), (100, 26), (134, 14)):
            w.plate(c + o * r + U * 10 * math.sin(r / 40), U, o, (wd, 16, 36), copper)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 860 or foot @ G > 400):
            tree(w, foot, 980, 48, brass, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 860 or p @ G > 400):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(330, 60, 1080).tolist(), "target": P(0, -40, 0).tolist(), "fov": 118},
    "side": {"pos": P(1040, 200, 330).tolist(), "target": P(0, 0, 0).tolist(), "fov": 114},
    "above": {"pos": P(-330, 870, 620).tolist(), "target": P(0, 0, 0).tolist(), "fov": 114},
    "pipe": {"pos": P(-330, 420, -960).tolist(), "target": P(40, -60, 0).tolist(), "fov": 116},
}
PARTS = {"nucleus": "Anchors", "membrane": "Contours", "cytoplasm": ("Minnow", "layers"), "sky": "Trench"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("TreeFrog", "Time"), ("Dragonfly", "Mass"))]
HIVES = []
