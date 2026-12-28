"""One skeleton flower in the rain, six petals gone to glass so that only the veins are left, round the core, under one umbrella of a leaf.

When it is dry it is white and you would walk straight past it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "skeletonflower"
SEED = 2887
NAME = "Only When It Rains"
DESCRIPTION = "On a dry day it is a small white flower and nobody has ever written home about it. Then it rains. The first drop goes on, and the white goes out, like a light in a kitchen, one petal at a time, until there is nothing there but the lines. You can see right through it. You can see the core, you can see the wood, you can see somebody on the other side trying to find their hood. It is still all there. It has only stopped insisting. And when the sun comes out it will be white again by lunch, and it will not say a thing. Fly in through any petal you like, there is nothing in the way, round the core, and out through another."
ORIGIN = {
    "maker": "a cold wet mountain, and a very thin petal",
    "today": "a prism is solid or it is gone",
    "needs": "a flora whose skin thins to its veins near water and thickens again away from it, with nothing eaten",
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


def petal(w, c, k, o, up, veins, rim, big=True):
    """Only the lines of a petal: a rim, a midrib, side veins that fork, and small ones across between them."""
    s = np.cross(up, o)
    ok = (lambda p: 446 < np.linalg.norm(p) < 1106 and clear(p, 190)) if big else (lambda p: np.linalg.norm(p) < 1106)
    def f(v, t):                                                # from under the core, round the outside, and out at the tip
        b = math.pi - 0.42 - 1.62 * t
        r = 600 + 330 * max(0, t - 0.30) ** 1.4
        wd = 330 * math.sin(math.pi * (0.10 + 0.80 * t)) ** 0.75
        return c + (up * math.cos(b) * r + o * math.sin(b) * r + s * wd * v - (up * math.cos(b) + o * math.sin(b)) * 80 * v * v) * k
    def line(vt, wide, dom, step=35):
        pts, run = [f(v, t) for v, t in vt], []
        for p in list(W.resample(pts, step)) + [None]:
            if p is not None and ok(p):
                run.append(p)
            else:
                if len(run) > 1:
                    w.rod(run, wide, wide * 0.8, step - 1, dom)
                run = []
    part = w.part
    n = 26 if big else 9
    tt = np.linspace(0.0, 1.0, n)
    w.part = part + " rims"
    line([(-1, t) for t in tt] + [(v, 1.0) for v in np.linspace(-0.8, 1, 8 if big else 3)] + [(1, t) for t in tt[::-1]], 30 if big else 11, rim, 35 if big else 34)
    w.part = part + " veins"
    line([(0, t) for t in tt], 26 if big else 11, veins, 35 if big else 34)
    if not big:
        for z in (-0.5, 0.5):
            line([(z * min(1, 3 * t), t) for t in tt], 10, veins, 34)
        w.part = part
        return
    for z in (-1, 1):
        for m in range(3):                                      # long ones, that leave the middle and run beside it
            v1 = 0.28 + 0.24 * m
            line([(z * (0.05 + (v1 - 0.05) * min(1, (t - 0.03) / 0.45) ** 0.7), t) for t in np.linspace(0.05 + 0.03 * m, 0.98, n)], 17 - 2 * m, veins)
        for j in range(9):                                      # and rungs
            t = 0.16 + 0.095 * j
            line([(z * v, t + 0.05 * v * (1 if j % 2 else -0.4)) for v in np.linspace(0.06, 0.95, 9)], 12, veins)
    w.part = part


def build(w):
    leaf_, water, bone = W.TEAMS
    up = W.unit(U * 0.94 + G * 0.30 + S * 0.10)
    x = W.unit(G - up * (G @ up)); y = np.cross(x, up)
    w.part = "great"
    for q in range(6):
        a = math.tau * (q + 0.5) / 6
        petal(w, U * 0, 1.0, x * math.cos(a) + y * math.sin(a), up, bone, bone)
    w.part = "stamens"                                          # the only solid thing about it
    for q in range(6):
        a = math.tau * q / 6
        o = x * math.cos(a) + y * math.sin(a)
        b = W.unit(up * 0.72 + o * 0.70)
        pts = [b * 478, b * 560 + o * 20, b * 640 + o * 50]
        if clear(pts[1], 210):
            w.rod(pts, 20, 18, 40, leaf_)
            T.turned(w, pts[-1], b, lambda v: (28 * math.sin(math.pi * (0.14 + 0.78 * v)), 84 * v), 7, 4, water, thick=11)
    w.part = "umbrella"                                         # its own leaf, in two halves, pleated, held over it from behind
    top = P(0, 720, -520)
    for z in (-1, 1):
        def lf(v, t, z=z):
            a = -1.25 + 2.5 * v
            o = W.unit(S * z * math.cos(a) + (G * 0.96 + U * 0.10) * math.sin(a))
            r = 560 * t * (1 + 0.10 * math.cos(9 * math.pi * v))
            return top + o * (24 + r) - U * (190 * t * t + 16 * math.cos(9 * math.pi * v) * t)
        us, vs = np.linspace(0, 1, 28), np.linspace(0.04, 1, 14)
        T.sheet(w, lf, us, vs, leaf_, thick=12, skip=lambda i, j, lf=lf: not 540 < np.linalg.norm(lf((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2)) < 1106 or not clear(lf(us[i], vs[j]), 260))
    w.part = "handle"
    line = [top - U * 20, P(10, 300, -640), P(0, -200, -700), P(0, land(0, -720), -720)]
    T.stem(w, [p for p in W.resample(line, 34) if 480 < np.linalg.norm(p) < 1100], lambda t: 30 + 10 * t, 7, 33, leaf_, thick=12)
    w.part = "drips"                                            # off every point of the umbrella
    for q in range(16):
        a = math.tau * q / 16
        c = top + S * 600 * math.cos(a) + G * 580 * math.sin(a) - U * 260
        for m in range(4):
            p = c - U * (150 * m + 60 * ((0.618 * q) % 1))
            if 560 < np.linalg.norm(p) < 1080 and clear(p, 230):
                T.turned(w, p, -U, lambda v: (20 * (v ** 0.8) * (1 if v < 0.8 else 0.6), 54 * v), 6, 3, water, thick=10)
    w.part = "rain"
    for q in range(150):
        d = W.unit(np.array([math.sin(q * 2.39996) * math.sqrt(max(0, 1 - ((2 * (q + 0.5) / 150 - 1) ** 2))), math.cos(q * 2.39996) * math.sqrt(max(0, 1 - ((2 * (q + 0.5) / 150 - 1) ** 2))), 2 * (q + 0.5) / 150 - 1]))
        p = d * (760 + 260 * ((0.7548 * q) % 1))
        if clear(p, 200) and p @ U > land(p @ S, p @ G) + 80 and np.linalg.norm(p + U * 90) < 1100:
            w.rod([p, p + U * 84 + S * 9], 11, 10, 82, water)
    w.part = "puddles"
    for q, (s_, g, r) in enumerate(((-420, 640, 110), (380, 700, 130), (-760, 260, 100), (740, 300, 90), (60, 540, 70), (-90, 800, 80))):
        c = P(s_, land(s_, g) + 24, g)
        for m, k in enumerate((1.0, 0.62, 0.28)):
            if clear(c, 240):
                ring = [c + (S * math.cos(b) + G * math.sin(b) * 0.8) * r * k for b in np.linspace(0, math.tau, max(7, int(22 * k)) + 1)]
                w.rod(ring, 14, 11, math.tau * r * k / max(7, int(22 * k)) - 3, water)
    w.part = "others"                                           # a bank of them, gone as well
    for q, (s_, g, h) in enumerate(((-560, 430, 200), (590, 420, 210), (-800, -20, 290), (820, -40, 280), (-580, -560, 380), (600, -570, 380), (-300, -800, 400), (330, -800, 390), (-260, 700, 150))):
        b = P(s_, land(s_, g), g)
        c = b + U * h
        if not clear(c, 300) or np.linalg.norm(c) < 600:
            continue
        w.rod([b, b + U * h * 0.5, c - U * 66], 14, 13, h * 0.4, leaf_)
        u2 = W.unit(U + 0.3 * G + 0.2 * S * math.sin(q))
        x2 = T.round_about(u2, q)
        w.part = "small"
        for m in range(6):
            a = math.tau * m / 6
            petal(w, c, 0.125, x2 * math.cos(a) + np.cross(x2, u2) * math.sin(a), u2, bone, bone, big=False)
        w.part = "others"
        T.turned(w, c - u2 * 20, u2, lambda v: (22 * math.cos(math.pi / 2 * v) + 3, 44 * v), 6, 3, water, thick=10)
        for z in (-1, 1):
            T.leaf(w, b + U * h * 0.45, W.unit(S * z + 0.3 * U + 0.4 * G * math.sin(q)), U, 170, 110, leaf_, fold=0.1, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, water, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(70, 260, 1100).tolist(), "target": P(0, 60, 0).tolist(), "fov": 122},
    "side": {"pos": P(1040, 200, 480).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "above": {"pos": P(-330, 860, 700).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-430, -330, 990).tolist(), "target": P(0, 110, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Itsuitsyou", "membrane": "Onlyashower", "cytoplasm": ("Seafront", "layers"), "sky": "Notyetthought"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Time"), ("Ant", "Space"), ("Butterfly", "Mass"), ("Beetle", "Charge"), ("Wisp", "Space"), ("Ant", "Charge"))]
HIVES = []
