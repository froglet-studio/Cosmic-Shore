"""A flame lily, six crimped petals swept straight up like a fire, and the long stamens stuck out underneath like spokes, with the core in the hearth.

It is upside down. It says that you are.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "flamelily"
SEED = 2833
NAME = "No Need to Call Anyone"
DESCRIPTION = "Somebody has rung the fire brigade again. They were very nice about it. They stood round with the hose and looked, and one of them took his helmet off, and then they went home. It is red, and it is yellow at the edges, and it goes straight up and it ripples, and there is no heat in it whatever. It is a lily that has turned itself inside out from sheer enthusiasm. The ends of its leaves have grown into little hooks, and it is climbing the hedge to see if anybody else is coming. Fly in under the petals, between the long spokes, round the core, and up through the middle of the flames."
ORIGIN = {
    "maker": "a climbing lily, a hedge, and a good deal of enthusiasm",
    "today": "a flora that looks dangerous is dangerous",
    "needs": "a flora that is all flame and no fire, that every creature in the cell keeps away from except the pilots who know",
}
U = W.unit(np.array([0.03, 0.99, -0.03]))
G = W.unit(np.array([-0.67, 0.02, 0.74]) - U * (np.array([-0.67, 0.02, 0.74]) @ U))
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


def flame(w, c, k, up, x, y, red, gold, green, big=True):
    ok = (lambda p: 442 < np.linalg.norm(p) < 1112) if big else (lambda p: 560 < np.linalg.norm(p) < 1112)
    part = w.part
    for q in range(6):
        a = math.tau * q / 6 + math.pi / 6
        o = x * math.cos(a) + y * math.sin(a)
        s = np.cross(up, o)
        def mid(t):                                             # out of the bottom, round the outside, and up
            if t < 0.36:
                b = math.pi - 0.45 - (math.pi / 2 - 0.45 + 0.05) * t / 0.36
                return up * math.cos(b) * 560 + o * math.sin(b) * 600
            u = (t - 0.36) / 0.64
            return up * (28 + 720 * u) + o * (598 + 260 * math.sin(math.pi * 0.8 * u)) + s * 95 * math.sin(6.5 * u + 2 * q) * u
        def f(v, t):
            wd = 150 * math.sin(math.pi * (0.10 + 0.88 * t)) ** 0.8 * (1 + 0.24 * math.sin(26 * t + (2.2 if v > 0 else 0)) * abs(v))
            cr = 58 * abs(v) ** 2 * math.sin(34 * t + (1.2 if v > 0 else 0)) * min(1, 3 * t)
            m = mid(t)
            n = W.unit(m - up * (m @ up)) if abs(t) > 0.0 else o
            return c + (m + s * wd * v + n * (cr - 34 * v * v)) * k
        nv, nt = (9, 37) if big else (4, 8)
        w.part = part + " flames"
        edge = lambda i, j: gold if (i in (0, nv - 2) or j < (7 if big else 1)) else red
        T.sheet(w, f, np.linspace(-1, 1, nv), np.linspace(0, 1, nt), edge if big else red, thick=12 if big else 11,
                skip=lambda i, j, f=f: not ok(f(-1 + 2 * (i + 0.5) / (nv - 1), (j + 0.5) / (nt - 1))) or not clear(f(0, (j + 0.5) / (nt - 1)), 240))
        # a spoke to every petal, and a rocker on the end of it
        a2 = a + math.pi / 6
        o2 = x * math.cos(a2) + y * math.sin(a2)
        s2 = np.cross(up, o2)
        if big:
            w.part = part + " spokes"
            pts = [-up * 480 + o2 * 120, -up * 500 + o2 * 380, -up * 420 + o2 * 700, -up * 270 + o2 * 960]
            pts = [c + p * k for p in pts]
            pts = [p for p in W.resample(pts, 38) if ok(p) and clear(p, 330)]
            if len(pts) > 3:
                w.rod(pts, 18, 16, 37, green)
                e = pts[-1] + up * 26
                w.rod([e - s2 * 84 - up * 14, e - s2 * 40, e, e + s2 * 40, e + s2 * 84 - up * 14], 34, 24, 40, gold)
        else:
            p = c + (-up * 480 + o2 * 700) * k
            w.rod([c + (-up * 520 + o2 * 150) * k, p], 11, 11, 550 * k, green)
    w.part = part


def build(w):
    leaf_, gold, red = W.TEAMS
    up = W.unit(U * 0.985 + S * 0.10 - G * 0.14)
    x = W.unit(G - up * (G @ up)); y = np.cross(x, up)
    w.part = "great"
    flame(w, U * 0, 1.0, up, x, y, red, gold, leaf_)
    w.part = "sideways"                                         # one long arm, that turns a corner for no reason
    pts = [-up * 540, -up * 560 + x * 200 - y * 160, -up * 470 + x * 330 - y * 640, -up * 440 + x * 340 - y * 880]
    pts = [p for p in W.resample(pts, 34) if 450 < np.linalg.norm(p) < 1105 and clear(p, 170)]
    if len(pts) > 2:
        w.rod(pts, 26, 24, 33, leaf_)
        for m in (-1, 0, 1):
            o = W.unit(-y + m * 0.7 * up)
            w.rod([pts[-1] + o * 14, pts[-1] + o * 64], 12, 12, 48, gold)
    w.part = "stalk"
    pts = [up * 470, up * 640, up * 820 - G * 60, up * 960 - G * 200, P(-40, 860, -600), P(-220, 420, -900)]
    w.rod([p for p in W.resample(pts, 34) if 452 < np.linalg.norm(p) < 1104], 40, 36, 33, leaf_)
    w.part = "hedge"                                            # to see if anybody else is coming
    for q in range(5):
        a = -2.6 + 0.52 * q
        s, g = 880 * math.sin(a), 880 * math.cos(a) * 0.9
        line = []
        for i in range(40):
            t = i / 39
            y0 = land(s, g)
            r = 1 - 0.34 * t ** 2
            line.append(P(s * r + 40 * math.sin(9 * t + q), y0 + (1150 + 60 * math.sin(q)) * t, g * r + 40 * math.cos(9 * t + q)))
        line = [p for p in W.resample(line, 34) if 640 < np.linalg.norm(p) < 1100 and clear(p, 200)]
        if len(line) < 8:
            continue
        w.rod(line, 22, 20, 33, leaf_)
        for i in range(9):
            c = line[int((0.06 + 0.10 * i) * (len(line) - 1))]
            o = W.unit(S * math.cos(2.4 * i + q) + G * math.sin(2.4 * i + q) + 0.55 * U)
            z = np.cross(o, U)
            if not clear(c + o * 150, 240) or np.linalg.norm(c + o * 200) > 1104:
                continue
            T.leaf(w, c + o * 20, o, U, 130, 46, leaf_, fold=0.1, thick=11)
            e = c + o * 158                                     # and the hook at the end of it
            hk = [e + o * (24 * math.sin(b)) + U * 24 * (1 - math.cos(b)) * (1 - 0.1 * b) for b in np.linspace(0, 5.0, 9)]
            w.rod(hk, 9, 9, 15, gold)
    w.part = "small fires"
    for q, (s, u, g) in enumerate(((-760, 330, -330), (760, 360, -340), (-880, -100, -60), (890, -80, -40), (-400, 700, -520), (420, 720, -520))):
        c = P(s, u, g)
        if not clear(c, 300) or not 720 < np.linalg.norm(c) < 940:
            continue
        u2 = W.unit(U + 0.25 * S * math.sin(3 * q))
        x2 = T.round_about(u2, q)
        flame(w, c, 0.15, u2, x2, np.cross(x2, u2), red, gold, leaf_, big=False)
    w.part = "helmet"                                           # he took it off
    c = P(330, land(330, 640) + 30, 640)
    if clear(c + U * 60, 250):
        T.turned(w, c + U * 96, U, lambda t: (92 * math.sin(math.pi / 2 * min(1, 0.08 + t)) ** 0.8, -88 * t), 13, 6, gold, thick=12)
        for i in range(16):
            a = math.tau * i / 16
            o = S * math.cos(a) + G * math.sin(a)
            w.plate(c + o * (112 + 14 * max(0, math.cos(a))), W.unit(U + 0.25 * o), o, (38, 11, 40), gold)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, gold, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(-140, -180, 1110).tolist(), "target": P(0, 130, 0).tolist(), "fov": 122},
    "side": {"pos": P(1100, 120, 260).tolist(), "target": P(0, 130, 0).tolist(), "fov": 120},
    "above": {"pos": P(-520, 860, 520).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "low": {"pos": P(420, -480, 930).tolist(), "target": P(0, 110, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Catherinewheel", "membrane": "Butterflies", "cytoplasm": ("Cinders", "layers"), "sky": "Candlelight"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Hummingbird", "Time"), ("LeafInsect", "Mass"), ("Butterfly", "Space"), ("Beetle", "Mass"))]
HIVES = []
