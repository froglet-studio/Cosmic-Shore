"""A padlock lying open in a wood, with the core behind the keyhole, and the key on the ground beside it.

It was put there to keep something in. Whatever that was has let itself out, and been quite tidy about it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "padlock"
SEED = 2161
NAME = "Let Itself Out"
DESCRIPTION = "There was a gate, and round the gate a chain, and on the chain this. The gate has gone and so has whatever was behind it. It must have had the key the whole time. Fly in at the keyhole, round the core, up inside where the works are, and out through the top, where the bar has sprung. It wiped its feet. There are prints going off between the trees, very large and quite unhurried, and they stop now and then to look at the flowers."
ORIGIN = {
    "maker": "a locksmith, in a hurry, for somebody who would not say what for",
    "today": "a cell has no inside that a pilot may not go into",
    "needs": "a dead flora that is shut, and has one way in, and opens for good the first time somebody finds it",
}
U = W.unit(np.array([0.04, 0.99, 0.04]))
G = W.unit(np.array([-0.7, 0.06, 0.71]) - U * (np.array([-0.7, 0.06, 0.71]) @ U))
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
    leaf_, steel, brass = W.TEAMS
    # the body is a fat rounded shield, standing on its point, open at the front where the key goes
    def half(u):
        return np.interp(u, [-690, -560, -300, 100, 380, 460], [250, 440, 590, 640, 620, 560])
    us = np.linspace(-690, 460, 24)
    deep = 440.0
    def shell(a, u):                                            # squarish going round
        c, s = math.cos(a), math.sin(a)
        f = lambda v: abs(v) ** 0.62 * (1 if v > 0 else -1)
        return P(half(u) * f(c), u, (deep + 26) * np.interp(u, [-690, -520, 300, 460], [0.62, 1, 1, 0.86]) * f(s))
    n = 76
    A = [math.tau * i / n for i in range(n + 1)]
    def keyhole(p):
        s, u, g = p @ S, p @ U, p @ G
        return g > 0 and (math.hypot(s, u - 60) < 262 or (-440 < u < 60 and abs(s) < 96 + 0.18 * (60 - u)))
    w.part = "body"
    T.sheet(w, shell, A, us, brass, skip=lambda i, j: keyhole(shell((A[i] + A[i + 1]) / 2, (us[j] + us[j + 1]) / 2)), thick=12)
    w.part = "keyhole"                                          # with a plate round it, worn bright
    out = [P(278 * math.cos(a), 60 + 278 * math.sin(a), 0) for a in np.linspace(-1.12, math.pi + 1.12, 38)]
    edge = [P(196, -462, 0), P(-196, -462, 0)]
    line = [p + G * (deep + 44) for p in W.resample([edge[0]] + out + [edge[1], edge[0]], 34)]
    w.rod(line, 40, 22, 32, steel)
    line = [p * 1.0 + W.unit(P(p @ S, (p @ U) - 60 * (1 if p @ U > -200 else -5), 0)) * 46 + G * -2 for p in line]
    w.part = "top"
    for i in range(-8, 9):
        for j in range(-5, 6):
            s, g = 64 * i, 66 * j
            if (abs(s) / 550) ** 3 + (abs(g) / 370) ** 3 < 1 and math.hypot(abs(s) - 360, g) > 124:
                w.plate(P(s, 474, g), U, S, (61, 13, 59), brass)
    for z in (-1, 1):
        w.ring(P(360 * z, 492, 0), U, 134, 36, 24, 22, steel)
    w.part = "rivets"
    for k in range(18):
        a = math.tau * (k + 0.5) / 18
        for u in (-250, 390):
            p = shell(a, u)
            if keyhole(p) or np.linalg.norm(p) > 1100:
                continue
            o = W.unit(P(p @ S, 0, (p @ G) * 1.3))
            T.turned(w, p + o * 10, o, lambda t: (30 * math.cos(1.4 * t), 28 * t), 9, 3, leaf_, thick=11)
    w.part = "shackle"                                          # sprung, and swung a little round
    up = 150.0
    arc = [P(-360, 380, 0)] + [P(-360, 470 + v, 0) for v in (60, up)]
    turn = 0.42
    fwd = S * math.cos(turn) + G * math.sin(turn)
    foot = P(-360, 470 + up, 0)
    arc += [foot + fwd * (350 - 350 * math.cos(a)) + U * 262 * math.sin(a) for a in np.linspace(0.12, math.pi, 17)]
    arc += [foot + fwd * 700 - U * v for v in (60, 118)]
    arc = [p for p in W.resample(arc, 42) if np.linalg.norm(p) < 1085]
    T.stem(w, arc, lambda t: 78, 15, 42, steel, thick=12)
    w.part = "key"                                              # put down carefully, where it would be found
    c = P(-120, land(-120, 640) + 40, 650)
    d = W.unit(P(1, 0.03, 0.18))
    q = np.cross(U, d)
    w.rod([c + d * v for v in np.arange(-180, 300, 39)], 36, 30, 37, steel)
    for k in range(3):
        for r, wd in ((52, 28), (86, 28)):
            w.ring(c - d * (232 + 64 * (k == 0)) + q * 88 * (k - 1) * (k != 0) * 1.0 - q * 88 * (k == 1) * 0, U, r * 0.62, 24, 24, int(r / 5.5), leaf_ if r < 60 else steel)
    for x, L in ((190, 96), (236, 62), (282, 96)):
        for v in range(int(L // 32)):
            w.plate(c + d * x + q * (34 + 32 * v), U, q, (32, 24, 30), steel)
    w.part = "chain"                                            # and the chain let down in a heap, off to one side
    pts = [P(-360, -60, 700), P(-560, land(-560, 560) + 60, 560), P(-700, land(-700, 300) + 60, 300), P(-560, land(-560, 120) + 60, 700), P(-300, land(-300, 760) + 60, 760)][1:]
    path = [p for p in W.resample(pts, 104) if 480 < np.linalg.norm(p) < 1090]
    for i in range(len(path) - 1):
        t = W.unit(path[i + 1] - path[i])
        side = W.unit(np.cross(t, U)) if i % 2 else W.unit(np.cross(np.cross(t, U), t))
        w.rod([path[i] + t * 45 * math.cos(a) + side * 36 * math.sin(a) + U * 14 for a in np.linspace(0, math.tau, 9)], 22, 20, 28, steel)
    w.part = "prints"                                           # large, and with a good many toes
    for k in range(8):
        a = 0.55 + 0.17 * k
        s, g = 640 * math.cos(a) + 40, 700 * math.sin(a) * (1 if k % 2 else 0.86)
        s, g = 420 + 34 * k + (60 if k % 2 else -60), 560 - 120 * k
        c = P(s, land(s, g) + 30, g)
        f = W.unit(P(0.28, 0, -0.96))
        x = np.cross(U, f)
        if np.linalg.norm(c) > 1110:
            continue
        for i in range(3):
            w.plate(c + f * 34 * (i - 1), U, x, (31, 13, 92 - 14 * i), leaf_)
        for h in range(4):
            w.plate(c + f * (84 - 8 * abs(h - 1.5)) + x * 33 * (h - 1.5), U, f, (24, 13, 36), leaf_)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 780 or foot @ G > 330):
            tree(w, foot, 980, 48, steel, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 780 or p @ G > 330):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(240, 100, 1110).tolist(), "target": P(0, 60, 0).tolist(), "fov": 122},
    "side": {"pos": P(-880, 330, 640).tolist(), "target": P(0, 60, 0).tolist(), "fov": 116},
    "prints": {"pos": P(1000, 200, 330).tolist(), "target": P(0, 0, 0).tolist(), "fov": 116},
    "above": {"pos": P(330, 1000, -260).tolist(), "target": P(0, 80, 0).tolist(), "fov": 114},
}
PARTS = {"nucleus": "PuzzleBall", "membrane": "Lostproperty", "cytoplasm": ("Lockandkey", "layers"), "sky": "Frost"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Gecko", "Time"), ("Hummingbird", "Mass"))]
HIVES = []
