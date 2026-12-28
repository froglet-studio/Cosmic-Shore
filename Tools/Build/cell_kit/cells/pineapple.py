"""A pineapple as big as a house in a wood that is too cold for it, with a slice out of it and the core inside.

The other trees are being very polite.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "pineapple"
SEED = 2063
NAME = "Never Seen One Before"
DESCRIPTION = "It came up in the wood one spring between the oaks and nobody liked to say anything. The birds thought that it was an owl. Fly in where the slice has been cut, round the core, up inside to where the leaves begin, and out between two of the prickles. The rows go round it one way and they go round it the other way too, and wherever they meet it has put a prickle, in case anybody was thinking of hugging it."
ORIGIN = {
    "maker": "a stone that somebody spat out, though they do not have stones",
    "today": "the plants of a cell grow by one rule, and it is not this one",
    "needs": "a dead flora in diamonds, whose rows climb both ways round it at once, with a prickle where they cross",
}
U = W.unit(np.array([0.06, 0.99, 0.04]))
G = W.unit(np.array([0.7, -0.04, 0.71]) - U * (np.array([0.7, -0.04, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 890.0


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
    leaf_, flesh, rind = W.TEAMS
    ring_ = lambda a: S * math.cos(a) + G * math.sin(a)
    LO, HI = -830.0, 610.0
    rad = lambda u: 640 * (max(0.0, 1 - abs((u + 90) / 770) ** 2.7)) ** 0.5 + 40
    CUT = 1.20                                                  # the slice, towards you and a little to the left
    wrap = lambda a: (a - CUT + math.pi) % math.tau - math.pi
    gone = lambda a, u, grow=0.0: abs(wrap(a)) < 0.56 + grow and -470 - 300 * grow < u < 400 + 300 * grow
    def on(a, u):
        o = ring_(a)
        r = rad(u)
        k = (rad(u + 8) - rad(u - 8)) / 16
        return o * r + U * u, W.unit(o - U * k)
    w.part = "eyes"                                             # diamonds, every row half a step round from the last
    GA = math.pi * (3 - math.sqrt(5))
    NC = 26
    u, row = LO + 40, 0
    while u < HI - 6:
        wd = math.tau * rad(u) / NC
        for i in range(NC):
            a = math.tau * (i + 0.5 * (row % 2)) / NC
            if gone(a, u, 0.05):
                continue
            p, nn = on(a, u)
            if np.linalg.norm(p) < 445 or np.linalg.norm(p) > 1130:
                continue
            x = W.unit(np.cross(U, nn))
            y = np.cross(nn, x)
            y = y if y @ U > 0 else -y
            R_ = wd / math.sqrt(2) * 0.93
            w.plate(p, nn, x + y, (R_, 15, R_), rind)
            w.plate(p + nn * 24, nn, x + y, (R_ * 0.42, 24, R_ * 0.42), flesh)
            if (i + row) % 2 == 0 and wd > 90:                  # and a prickle, curling up
                w.rod([p + nn * (50 + 34 * v) + y * 62 * v * v for v in (0.05, 0.5, 0.95)], 24, 13, 34, leaf_, taper=lambda v: 1.15 - 0.75 * v)
        _, nn = on(0.0, u)                                      # half a diamond up the skin, whatever way it leans
        u += wd / 2 * max(0.25, math.sqrt(max(0.0, 1 - (nn @ U) ** 2)))
        row += 1
    w.part = "slice"                                            # the cut faces, wet and yellow, with fibres in them
    for z in (-1, 1):
        a = CUT + z * 0.575
        o = ring_(a)
        nn = np.cross(U, o) * -z
        for u in np.arange(-440, 400, 60):
            r1 = rad(u) - 26
            r0 = math.sqrt(max(0, 452 ** 2 - u * u)) if abs(u) < 452 else 60
            r0 = max(r0, 90)
            m = int((r1 - r0) / 50)
            for i in range(m):
                p = o * (r0 + (r1 - r0) * (i + 0.5) / m) + U * u
                w.plate(p, nn, o, (55, 14, (r1 - r0) / m * 0.94), flesh if (i + int(u / 60)) % 4 else rind)
    for u, z in ((-475, -1), (405, 1)):
        for k in range(7):
            a = CUT - 0.50 + 1.0 * k / 6
            for r in np.arange(math.sqrt(max(0, 455 ** 2 - u * u)) + 130 if abs(u) < 455 else 150, rad(u) - 20, 62):
                w.plate(ring_(a) * r + U * u, U, ring_(a), (r * 0.155, 14, 57), flesh)
    w.part = "crown"                                            # hard blue-green blades, five turns of them
    for k in range(46):
        a = GA * k
        t = k / 45
        L = 250 + 330 * math.sin(math.pi * (0.15 + 0.60 * t))
        out = 0.95 - 0.85 * t
        base = U * (596 + 70 * t) + ring_(a) * (118 - 88 * t)
        pts = []
        for v in np.linspace(0, 1, 9):
            p = base + U * L * (v * (1 - 0.35 * out * v)) + ring_(a) * L * out * (0.45 * v + 0.55 * v * v)
            if np.linalg.norm(p) < 1140:
                pts.append(p)
        if len(pts) > 3:
            w.rod(pts, 58, 14, L / 8 * 1.05, leaf_, taper=lambda v: 1.05 - 0.80 * v)
    w.part = "ring"                                             # the slice itself, lying where it was put down
    c = P(-60, land(-60, 640) + 60, 640)
    nn = W.unit(P(-0.25, 1, 0.12))
    x, y = W.tangent_pair(nn)
    for r, m in ((70, 10), (112, 16), (154, 22)):
        w.ring(c, nn, r, 39, 34, m, flesh)
    w.ring(c, nn, 186, 24, 44, 26, rind)
    w.part = "foot"                                             # it stands in a rosette of its own old leaves
    for k in range(26):
        a = GA * k + 0.4
        L = 330 + 120 * math.sin(3 * k)
        p0 = ring_(a) * 200 + U * (-840 + 18 * (k % 3))
        pts = []
        for v in np.linspace(0, 1, 9):
            r = 200 + L * v
            q = ring_(a) * r
            g = land(q @ S, q @ G)
            p = q + U * max(g + 20, -830 + 330 * v * (1 - v) * 1.7)
            if np.linalg.norm(p) < 1140 and clear(p, 200):
                pts.append(p)
        if len(pts) > 3:
            w.rod(pts, 66, 13, L / 8 * 1.03, leaf_, taper=lambda v: 1.1 - 0.85 * v)
    w.part = "birds"                                            # three that have come to look, on a stump
    foot = P(560, land(560, 600), 600)
    T.stem(w, [foot + U * v for v in np.linspace(0, 200, 5)], lambda t: 120 - 16 * t, 15, 48, flesh, thick=14, furrow=0.1)
    for k in range(3):
        c = foot + U * 214 + P(58 * (k - 1), 0, 30 * math.sin(2 * k))
        d = W.unit(-P(c @ S, 0, c @ G) + 200 * P(math.sin(k), 0, 0))
        T.turned(w, c, U, lambda t: (34 * math.sin(math.pi * (0.10 + 0.84 * t)) ** 0.7, 96 * t), 10, 6, rind if k != 1 else leaf_, thick=12)
        w.plate(c + U * 76 + d * 42, U, d, (12, 12, 26), flesh)
        w.rod([c + U * 26 - d * (28 + 26 * t) - U * 16 * t for t in (0, 1, 2)], 24, 11, 28, flesh)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S - 560, foot @ G - 600) < 330):
            tree(w, foot, 980, 48, flesh, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S - 560, p @ G - 600) < 330):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(-190, 190, 1080).tolist(), "target": P(0, 40, 0).tolist(), "fov": 118},
    "slice": {"pos": P(830, -60, 760).tolist(), "target": P(0, -10, 0).tolist(), "fov": 112},
    "prickles": {"pos": P(-1000, 160, 330).tolist(), "target": P(0, 40, 0).tolist(), "fov": 112},
    "above": {"pos": P(-360, 860, -620).tolist(), "target": P(0, 100, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Anddonotbreathein", "membrane": "Restaurant", "cytoplasm": ("Tropical", "layers"), "sky": "Smoke"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Hummingbird", "Mass"), ("Butterfly", "Space"), ("Ant", "Time"), ("Beetle", "Mass"))]
HIVES = []
