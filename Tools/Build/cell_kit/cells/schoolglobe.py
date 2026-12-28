"""A schoolroom globe on its stand, left out in a wood, with the sea worn off it.

Children have had their fingers on it for a hundred years. The places they all wanted to go have gone first.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "schoolglobe"
SEED = 1699
NAME = "Here Be Dragons"
DESCRIPTION = "The school shut and the globe was put out with the desks. The sea came off it in the first winter, and there turned out to be a core inside. The land has held on, a little foxed at the edges. Fly in through any ocean, round the core, and out by another. Somebody has drawn a dragon where the map stops. It was not there last week."
ORIGIN = {
    "maker": "a map seller, in twelve paper gores and a good deal of varnish",
    "today": "every cell is a whole world, and has an edge that nobody has drawn",
    "needs": "a dead flora that is a likeness of a cell, with living things on it that believe the likeness",
}
U = W.unit(np.array([0.36, 0.91, 0.2]))
G = W.unit(np.array([0.72, -0.4, 0.57]) - U * (np.array([0.72, -0.4, 0.57]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 840.0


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
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 14, 66), turf)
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
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=12)


R = 590.0
UP = W.unit(np.array([0.02, 0.99, 0.06]))                       # upright, while the globe itself leans


def land_at(d):
    """How far above the sea a place is (over 0 is land): no world in particular."""
    la, lo = math.asin(max(-1, min(1, d @ U))), math.atan2(d @ G, d @ S)
    v = 0.0
    for a, b, r, h in ((0.55, 0.5, 0.55, 1.0), (0.15, 0.9, 0.42, 0.9), (-0.45, 0.75, 0.34, 0.9), (0.62, 2.7, 0.62, 1.0), (0.30, 3.5, 0.44, 0.9), (0.10, 2.3, 0.36, 0.8), (-0.35, 2.2, 0.40, 0.9), (-0.42, 4.6, 0.36, 0.9), (0.70, 4.9, 0.40, 0.9), (0.2, 5.4, 0.22, 0.7)):
        c = math.sin(la) * math.sin(a) + math.cos(la) * math.cos(a) * math.cos(lo - b)
        q = math.acos(max(-1, min(1, c)))
        v = max(v, h * (1 - q / r))
    v += 0.10 * math.sin(7 * lo + 3 * la) * math.cos(6 * la) + 0.07 * math.sin(13 * lo) * math.sin(11 * la)
    return max(v - 0.16, 1.0 if la < -1.12 else -1)


def build(w):
    moss, ink, brass = W.TEAMS
    at = lambda la, lo, r=R: (U * math.sin(la) + (S * math.cos(lo) + G * math.sin(lo)) * math.cos(la)) * r
    w.part = "land"
    m = 34
    for i in range(m):
        la = -math.pi / 2 + math.pi * (i + 0.5) / m
        k_ = max(5, round(72 * math.cos(la)))
        for k in range(k_):
            lo = math.tau * (k + 0.5 * (i % 2)) / k_
            d = at(la, lo, 1.0)
            v = land_at(d)
            if v <= 0:
                continue
            h = 60 * min(1, v * 1.6) ** 1.5
            w.plate(d * (R + h * 0.5), d, np.cross(U, d), (R * math.pi / m * 0.94, 16 + h, R * math.cos(la) * math.tau / k_ * 0.94), brass)
            if v > 0.5 and (i * 3 + k) % 4 == 0:                # the mountains have trees
                T.leaf(w, d * (R + h + 8), W.unit(d + T.round_about(d, k) * 0.2), T.round_about(d, k), 80, 40, moss, fold=0.4, thick=12)
    w.part = "graticule"                                        # the lines that were printed on it
    for la in (-0.8, -0.41, 0.0, 0.41, 0.8):
        k_ = round(96 * math.cos(la))
        for k in range(k_):
            d = at(la, math.tau * (k + 0.5) / k_, 1.0)
            if land_at(d) <= 0:
                w.plate(d * R, d, np.cross(U, d), (15 if la else 30, 14, R * math.cos(la) * math.tau / k_ * 0.9), moss)
    for q in range(12):
        for k in range(38):
            la = -1.25 + 2.5 * (k + 0.5) / 38
            d = at(la, math.tau * q / 12, 1.0)
            if land_at(d) <= 0 and min(abs(la - z) for z in (-0.8, -0.41, 0.0, 0.41, 0.8)) > 0.045:
                w.plate(d * R, d, W.unit(U - d * (d @ U)), (15, 14, R * 2.5 / 38 * 0.88), moss)
    # the brass meridian, the pins, the stand
    w.part = "meridian"
    side = W.unit(np.cross(U, UP))
    fwd = np.cross(side, U)
    for k in range(64):
        a = math.tau * k / 64
        o = U * math.cos(a) + fwd * math.sin(a)
        w.plate(o * (R + 118), side, np.cross(side, o), (46, 60, (R + 118) * math.tau / 64 * 0.93), ink)
        if k % 2:
            w.plate(o * (R + 118) + side * 36, side, o, (8, 12, 30), brass)
    for z in (-1, 1):
        T.turned(w, U * z * (R + 60), U * z, lambda t: (30, 120 * t), 8, 3, ink, thick=13)
    w.part = "stand"
    f0 = -UP * (R + 150)
    T.turned(w, f0, -UP, lambda t: (56 + 40 * math.sin(9 * t) ** 2 * (1 - t) + 210 * max(0, t - 0.62) ** 1.4 * 3, 190 * t), 18, 8, ink, thick=13)
    x, y = W.tangent_pair(UP)
    for k in range(3):
        o = x * math.cos(math.tau * k / 3) + y * math.sin(math.tau * k / 3)
        T.stem(w, [f0 - UP * (170 + 60 * t) + o * (200 + 260 * t) for t in np.linspace(0, 1, 6)], lambda t: 40 - 10 * t, 7, 52, ink, thick=13)
    # the dragon, out past the edge of what they knew, going round the south
    w.part = "dragon"
    n = 70
    body = []
    for k in range(n):
        t = k / (n - 1)
        lo = 0.75 + 3.6 * t
        la = -0.18 + 0.30 * math.sin(4.2 * math.pi * t) - 0.15 * t
        body.append(at(la, lo, R + 88 + 58 * math.sin(8.4 * math.pi * t + 0.6)))
    body = W.resample(body, 34)
    N = len(body)
    girth = lambda t: 50 * min(1, 0.55 + 3 * t) * (1 - t) ** 0.6 + 8
    for i in range(1, N - 1):
        t = i / N
        d = W.unit(body[i + 1] - body[i - 1])
        o = W.unit(body[i] - d * (body[i] @ d))
        s_ = np.cross(d, o)
        g = girth(t)
        for a in (-1.5, -0.75, 0.0, 0.75, 1.5):
            q = o * math.cos(a) + s_ * math.sin(a)
            w.plate(body[i] + q * g, q, d, (g * 0.72, 13, 32), moss)
        if i % 2 == 0:
            T.leaf(w, body[i] + o * (g + 12), W.unit(o - d * -0.7), s_, 34 + g, 26, brass, thick=11)
    d = W.unit(body[0] - body[3])
    o = W.unit(body[0])
    s_ = np.cross(d, o)
    c = body[0] + d * 20
    for z, L in ((1, 200), (-1, 160)):                          # jaws
        T.sheet(w, lambda t, v: c + d * L * t + o * (z * (26 + 40 * t) + 20 * (1 - v * v) * z) + s_ * v * 56 * (1 - 0.62 * t), np.linspace(0, 1, 6), np.linspace(-1, 1, 5), moss, thick=13)
        for q in range(4):
            for y_ in (-1, 1):
                w.plate(c + d * L * (0.35 + 0.18 * q) + o * z * (22 + 16 * q * 0.5) + s_ * y_ * (46 - 9 * q), s_, o, (12, 12, 26), brass)
    for z in (-1, 1):
        w.plate(c + d * 30 + o * 62 + s_ * z * 34, W.unit(o + s_ * z), d, (28, 22, 28), brass)
        w.rod([c - d * 90 * t + o * (60 + 90 * t) + s_ * z * (30 + 60 * t) for t in np.linspace(0, 1, 5)], 18, 16, 34, brass)
        f = lambda t, v: body[int(N * 0.22)] + W.unit(body[int(N * 0.22)]) * (40 + 170 * math.sin(1.7 * t)) + s_ * z * (30 + 230 * t) - d * v * 130 * (1 - 0.55 * t) - W.unit(body[int(N * 0.22)]) * 40 * math.cos(3 * math.pi * v) * t
        T.sheet(w, f, np.linspace(0, 1, 6), np.linspace(-0.6, 1, 7), moss, thick=12)
    # the wood it has been put out in, and two of the desks
    w.part = "ground"
    floor(w, moss, 520, 0.8)
    w.part = "desks"
    for s, g, a in ((-560, 640, 0.4), (640, 600, -0.5)):
        c = P(s, land(s, g) + 150, g)
        x, y = T.round_about(UP, a), np.cross(UP, T.round_about(UP, a))
        for i in range(5):
            w.plate(c + x * (-120 + 60 * i), W.unit(UP + y * 0.22), y, (56, 14, 170), brass)
        for i in (-1, 1):
            for j in (-1, 1):
                w.rod([c + x * 120 * i + y * 66 * j - UP * (14 + 130 * t) for t in (0, 0.5, 1)], 20, 20, 60, ink)
    w.part = "ferns"
    for k in range(30):
        a_ = 2.4 * k + 0.6
        r = 740 + 60 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1115 and clear(p, 280):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, moss)
    w.part = "trees"
    for k in range(9):
        a_ = math.tau * k / 9
        s, z = 985 * math.cos(a_), 985 * math.sin(a_)
        if clear(P(s, -300, z), 620):
            tree(w, P(s, land(s, z), z), 1050 + 60 * (k % 3), 44, ink, moss, k, low=0.4, n=18, L=190)
    for d_ in T.spread(14, 317, jitter=0.4):
        w.sow(d_ * (T.FLOOR + 2), d_, W.WATER)


_SIDE = W.unit(np.cross(U, UP))
_SIDE = _SIDE if _SIDE @ P(-0.80, 0, 0.60) > 0 else -_SIDE
_FWD = np.cross(_SIDE, U)
SHOTS = {
    "whole": {"pos": (_SIDE * 760 - _FWD * 800 + U * 40).tolist(), "target": P(0, -20, 0).tolist(), "fov": 112},
    "dragon": {"pos": (_SIDE * 1010 + _FWD * 260 - U * 260).tolist(), "target": P(0, -20, 0).tolist(), "fov": 108},
    "north": {"pos": P(330, 980, 420).tolist(), "target": P(0, 0, 0).tolist(), "fov": 108},
    "far": {"pos": P(660, 60, -900).tolist(), "target": P(0, 0, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Hecandoverbs", "membrane": "Compasses", "cytoplasm": ("Schoolroom", "disc"), "sky": "Library"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Hummingbird", "Mass"), ("Gecko", "Time"))]
HIVES = []
