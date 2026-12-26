"""A shuttlecock stuck in the fork of a tree, with the core for its cork, and everything that was thrown up to get it down.

First the racket, then a shoe, then the other racket.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "shuttlecock"
SEED = 1877
NAME = "Out"
DESCRIPTION = "It was in. Everybody saw that it was in. Then it went up here, and a racket went up to fetch it, and a shoe went up to fetch the racket, and the other racket went up because by then it was a matter of principle. Fly down between two feathers, round the core, and out through the torn side of the cork. It was in by a long way."
ORIGIN = {
    "maker": "sixteen geese, all from the left wing",
    "today": "whatever goes into a cell stays where it was put",
    "needs": "a dead flora that catches things, and hands one back each time that it is shaken",
}
U = W.unit(np.array([0.3, 0.93, 0.21]))
G = W.unit(np.array([0.66, -0.37, 0.65]) - U * (np.array([0.66, -0.37, 0.65]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 1010.0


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


UP = W.unit(P(-0.30, 0.94, -0.16))                              # which way is up in the wood; the shuttlecock leans in it


def racket(w, c, face_, along, R, frame, gut, grip):
    """A racket: a strung oval, a shaft and a wound handle. `along` runs from the head to the hand."""
    along = W.unit(along - face_ * (along @ face_))
    x = np.cross(face_, along)
    at = lambda a, r=1.0: c + (x * math.cos(a) * 0.80 + along * math.sin(a)) * R * r
    T.stem(w, [at(a) for a in np.linspace(0, math.tau, 37)], lambda t: 17, 6, R * 0.16, frame, thick=12)
    for k in range(-4, 5):
        s = k / 5
        h = math.sqrt(1 - s * s) * 0.86
        w.rod([c + x * R * 0.80 * s + along * R * v for v in np.linspace(-h, h, 7)], 9, 9, R * 0.26, gut)
        w.rod([c + along * R * s + x * R * 0.80 * v + face_ * 13 for v in np.linspace(-h, h, 6)], 9, 9, R * 0.26, gut)
    w.rod([c + along * v for v in np.linspace(R * 1.10, R * 2.1, 7)], 21, 21, R * 0.18, frame)
    T.stem(w, [c + along * v for v in np.linspace(R * 2.12, R * 2.95, 6)], lambda t: 25, 8, 30, grip, thick=13)


def build(w):
    leaf_, bark, white = W.TEAMS
    X, Z = W.tangent_pair(UP)
    o_ = lambda a: X * math.cos(a) + Z * math.sin(a)
    w.part = "cork"
    n = 44
    f = lambda v, a: (UP * -math.cos(math.pi / 2 * v) + o_(a) * math.sin(math.pi / 2 * v)) * 482
    front = math.atan2(G @ Z, G @ X)
    T.sheet(w, f, np.linspace(0.06, 1, 9), np.linspace(0, math.tau, n + 1), white, thick=13,
            skip=lambda i, j: i > 1 and abs((math.tau * (j + 0.5) / n - front - 0.1 + math.pi) % math.tau - math.pi) < 0.30 + 0.055 * i + 0.09 * (i % 2))
    for u, wd in ((16, 34), (62, 24)):                          # the ribbon round it
        for k in range(48):
            o = o_(math.tau * (k + 0.5) / 48)
            w.plate(o * 486 + UP * u, o, np.cross(UP, o), (wd, 15, math.tau * 486 / 48 * 0.95), bark if u < 40 else leaf_)
    w.part = "quills"
    N, H = 16, 885
    r_ = lambda h: 486 + 0.20 * h
    for k in range(N):
        o = o_(math.tau * k / N)
        t_ = np.cross(UP, o)
        d = W.unit(UP + o * 0.20)
        w.rod([o * r_(h) + UP * h for h in np.linspace(90, H, 20)], 15, 15, 42, white, taper=lambda t: 1.15 - 0.6 * t)
        w.part = "feathers"
        for j in range(12):                                     # each one laps the next
            h = 400 + (H - 400) * (j + 0.5) / 12
            wide = 86 * math.sin(math.pi * min(1, 0.22 + 0.62 * (j + 0.5) / 12)) ** 0.7
            if k in (3, 4) and j > 6 or k == 11 and 3 < j < 8:  # one or two have had enough
                continue
            for z in (-1, 1):
                s = W.unit(t_ * z + o * 0.24 * z)
                w.plate(o * r_(h) + UP * h + s * (wide * 0.5 + 10), W.unit(np.cross(s, d)), W.unit(s + d * 0.55), (38, 11, wide), white)
        w.part = "quills"
    w.part = "threads"
    for h in (215, 330):
        for k in range(60):
            o = o_(math.tau * (k + 0.5) / 60)
            w.plate(o * (r_(h) + 17) + UP * (h + 4 * (-1) ** k), o, np.cross(UP, o), (14, 14, math.tau * r_(h) / 60 * 0.95), bark)
    # the tree that has it, and is not giving it back
    w.part = "tree"
    fork = U * -640
    T.stem(w, W.resample([U * -1100 + S * 40, U * -900 + S * 14, fork], 62), lambda t: 150 - 34 * t + 60 * (1 - t) ** 4, 15, 62, bark, thick=15, furrow=0.10)
    for q in range(5):
        a = math.tau * q / 5 + 1.571 + math.pi / 5
        o = P(math.cos(a), 0, math.sin(a))
        L = 1.0 + 0.10 * math.sin(3 * q)
        pts = [fork + o * 60, o * 420 - U * 560, o * 680 * L - U * 330, o * 800 * L - U * 20, o * 830 * L + U * 260, o * 800 * L + U * 480]
        path = [p for p in W.resample(pts, 52) if np.linalg.norm(p) < 1110]
        T.stem(w, path, lambda t: 70 - 50 * t, 9, 52, bark, thick=13, furrow=0.10)
        for i, p in enumerate(path[5:]):
            if i % 3:
                continue
            for z in (-1, 1):
                e = W.unit(np.cross(U, o) * z + o * 0.5 + U * 0.35 * math.sin(i + q))
                b = [p + e * v - U * v * v / 900 for v in np.linspace(20, 190, 5)]
                if any(not 560 < np.linalg.norm(y) < 1130 or not clear(y, 430) for y in b):
                    continue
                w.rod(b, 13, 12, 42, bark)
                for y in b[1:]:
                    for s in (-1, 1):
                        h = W.unit(np.cross(U, e) * s + e * 0.7)
                        T.leaf(w, y + h * 10, h, W.unit(U + o * 0.3), 80, 54, leaf_, fold=0.3, thick=10)
    # the rescue party
    w.part = "rackets"
    racket(w, P(-760, 330, 330), W.unit(P(-0.5, 0.3, 0.8)), P(-0.2, -1, -0.1), 190, bark, white, leaf_)
    racket(w, P(640, 400, -560), W.unit(P(0.6, 0.5, -0.5)), P(0.5, -0.9, 0.3), 180, bark, white, leaf_)
    w.part = "shoe"
    c, go = P(700, -60, 560), W.unit(P(-0.5, -0.35, 0.8))
    up = W.unit(U + S * 0.5 - go * (W.unit(U + S * 0.5) @ go))
    x = np.cross(up, go)
    T.sheet(w, lambda v, a: c + go * (260 * v - 130) + x * math.cos(a) * (50 + 16 * math.sin(math.pi * v)) + up * (max(-0.35, math.sin(a)) * (86 - 48 * v)), np.linspace(0, 1, 8), np.linspace(0, math.tau, 15), white, thick=13, skip=lambda i, j: i < 3 and 2 <= j <= 4)
    for k in range(9):
        t = k / 8
        w.plate(c + go * (270 * t - 135) - up * 48, up, x, (30, 20, 104 + 32 * math.sin(math.pi * t)), bark)
    w.rod([c + go * (20 + 34 * math.cos(v)) + up * (88 + 22 * v) + x * 40 * math.sin(3 * v) for v in np.linspace(0, 6, 15)], 11, 11, 28, leaf_)
    w.part = "ground"
    floor(w, leaf_, 260, 0.4)
    w.part = "fallen"                                           # and what has come down so far, which is leaves
    for d in T.spread(110, 71, jitter=0.4):
        d = W.unit(d)
        if -0.80 < d @ U < 0.55:
            p = d * 1125
            if clear(p, 240):
                h = T.round_about(d, 7 * (d @ S))
                T.leaf(w, p, h, d, 84, 58, leaf_, fold=0.3, thick=11)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(-250, 60, 1110).tolist(), "target": P(0, 80, 0).tolist(), "fov": 116},
    "above": {"pos": (UP * 1010 + G * 420).tolist(), "target": P(0, 0, 0).tolist(), "fov": 108},
    "shoe": {"pos": P(960, 130, 560).tolist(), "target": P(0, 60, 0).tolist(), "fov": 112},
    "behind": {"pos": P(-430, 230, -1000).tolist(), "target": P(0, 60, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "SeedHead", "membrane": "Veins", "cytoplasm": ("Feather", "layers"), "sky": "Nursery"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Hummingbird", "Charge"), ("LeafInsect", "Time"))]
HIVES = []
