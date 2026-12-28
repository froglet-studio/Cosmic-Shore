"""One black bat flower, two great veined wings held up behind the core, a face of small dark flowers under it, and whiskers to the ground.

It has nothing to do with bats. It has asked about it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "batflower"
SEED = 2879
NAME = "Not Until Dark"
DESCRIPTION = "It has two wings, wide open, and they have never been anywhere. It has whiskers, and they come right down to the ground, thirty of them, and it has never once had to find its way out of a cave. It is black. Not dark purple, it would like that understood, black. People come round a corner in the wood and see it, and they say a word, and then they look again and say, oh, it is a flower, and it lets them think that that is better. Nobody knows what it is waiting for. Go round behind if you like. There is nobody holding it up. Fly in under the wings, through the whiskers, round the core, and up between the two of them before it changes its mind."
ORIGIN = {
    "maker": "the floor of a wood where it is always about seven in the evening",
    "today": "a flora holds its leaves to the light",
    "needs": "a flora that opens only in the dark part of a cell, and shuts when a trail lights it",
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


def build(w):
    leaf_, vein, black = W.TEAMS
    up = W.unit(U * 0.98 - G * 0.16)
    x = W.unit(G - up * (G @ up)); y = np.cross(up, x)
    ok = lambda p: 446 < np.linalg.norm(p) < 1108 and clear(p, 200)
    for z in (-1, 1):                                           # a wing each side: a spine, fingers off it, and skin between
        def f(v, t, z=z):                                       # v along the wing from the body, t from the top edge down
            a = 0.42 + 1.36 * v
            top = 700 + 230 * math.sin(math.pi * v) + 130 * v - 560 * v ** 5
            low = -240 + 300 * v + 170 * abs(math.sin(math.pi * 4 * v)) * (0.4 + 0.6 * v)
            h = top + (low - top) * t
            r = 570 + 330 * v + 50 * math.sin(math.pi * t)
            q_ = -x * math.cos(a) * r + y * z * math.sin(a) * r * 1.12
            p = q_ + up * h
            n = np.linalg.norm(p)
            return p * min(1.0, 1085 / n)
        w.part = "great wings"
        us, vs = np.linspace(0, 1, 25), np.linspace(0, 1, 19)
        T.sheet(w, f, us, vs, lambda i, j: vein if i % 6 == 0 or j == 0 else black, thick=13,
                skip=lambda i, j, f=f: not ok(f((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2)))
        w.part = "small wings"                                  # and a smaller pair in front, lower, held out like a plate
        def g_(v, t, z=z):
            o = W.unit(y * z * 0.92 + x * 0.45)
            sd = np.cross(o, up)
            wd = 150 * math.sin(math.pi * (0.10 + 0.84 * t)) ** 0.7
            return o * (480 + 560 * t) + up * (-250 - 120 * t + 150 * t * t) + sd * wd * v + up * 30 * v * v
        us2, vs2 = np.linspace(-1, 1, 8), np.linspace(0, 1, 15)
        T.sheet(w, g_, us2, vs2, lambda i, j: vein if i == 3 else black, thick=12,
                skip=lambda i, j, g_=g_: not ok(g_((us2[i] + us2[i + 1]) / 2, (vs2[j] + vs2[j + 1]) / 2)))
    w.part = "faces"                                            # a bunch of small dark flowers, each a five-lobed cup, looking down
    for q in range(11):
        a = -1.35 + 2.7 * (q % 6) / 5 if q < 6 else -1.05 + 2.1 * (q - 6) / 4
        h = -420 if q < 6 else -560
        r = 520 if q < 6 else 400
        c = x * math.cos(a) * r + y * math.sin(a) * r + up * h
        if not 520 < np.linalg.norm(c) < 1000 or not clear(c, 230):
            continue
        d = W.unit(c * 0.6 / np.linalg.norm(c) - up * 0.6)
        T.turned(w, c, d, lambda v: (24 + 46 * v ** 0.7, 74 * v), 10, 3, black, thick=11, flute=lambda b: 1 + 0.16 * math.cos(5 * b))
        for m in range(5):
            o = T.round_about(d, math.tau * m / 5)
            T.leaf(w, c + d * 80 + o * 66, W.unit(o + 0.35 * d), d, 74, 30, black, fold=0.2, thick=11)
        T.turned(w, c + d * 26, d, lambda v: (15 * math.cos(math.pi / 2 * v) + 2, 40 * v), 5, 2, vein, thick=10)
    w.part = "whiskers"
    for q in range(30):
        a = -1.9 + 3.8 * (q + 0.5) / 30
        o = x * math.cos(a) + y * math.sin(a)
        r0, sw = 500, 1 + 0.35 * math.sin(2.4 * q)
        pts = [o * r0 - up * 330, o * (r0 + 190 * sw) - up * 330, o * (r0 + 300 * sw) - up * 440, o * (r0 + 330 * sw) - up * 580]
        e = pts[-1]
        fl = land(e @ S, e @ G)
        pts.append(P(e @ S * 1.05, fl + 10, e @ G * 1.05))
        pts = [p for p in W.resample(pts, 32) if 470 < np.linalg.norm(p) < 1100 and clear(p, 250)]
        if len(pts) > 4:
            w.rod(pts, 15, 13, 31, vein)
    w.part = "stalk"
    line = [-x * 560 - up * 120, -x * 600 - up * 360, P(0, land(0, -640), -640)]
    T.stem(w, [p for p in W.resample(line, 32) if 480 < np.linalg.norm(p) < 1000], lambda t: 44 + 8 * t, 8, 31, leaf_, thick=13)
    w.part = "leaves"                                           # big ribbed ones, low, like a stage
    for q in range(9):
        a = 0.55 + 2.03 * math.pi * q / 9 + 0.35
        o = S * math.cos(a) + G * math.sin(a)
        b = P(560 * math.cos(a), land(560 * math.cos(a), 560 * math.sin(a)) + 20, 560 * math.sin(a))
        sd = np.cross(o, U)
        def lf(v, t, b=b, o=o, sd=sd):
            wd = 140 * math.sin(math.pi * (0.10 + 0.86 * t)) ** 0.7
            return b + o * 430 * t + U * (230 * math.sin(math.pi * 0.72 * t) + 24 * abs(v) + 8 * math.sin(26 * t) * v) + sd * wd * v
        us3, vs3 = np.linspace(-1, 1, 7), np.linspace(0, 1, 14)
        T.sheet(w, lf, us3, vs3, leaf_, thick=11, skip=lambda i, j, lf=lf: not 470 < np.linalg.norm(lf((us3[i] + us3[i + 1]) / 2, (vs3[j] + vs3[j + 1]) / 2)) < 1106 or not clear(lf(0, vs3[j]), 290))
    w.part = "small ones"                                       # some more of them, further in, with their wings up
    for q, (s_, g) in enumerate(((-760, -260), (780, -280), (-520, -660), (540, -660), (-860, 260), (880, 240))):
        b = P(s_, land(s_, g), g)
        c = b + U * (330 + 30 * (q % 3))
        if not clear(c, 340):
            continue
        w.rod([b, b + U * 160, c], 16, 15, 80, leaf_)
        f3 = W.unit(-b + U * (b @ U)); sd = np.cross(U, f3)
        for z in (-1, 1):
            T.leaf(w, c + sd * z * 18, W.unit(sd * z * 0.8 + U * 0.75), f3, 190, 92, black, fold=0.12, thick=11)
            for m in range(5):
                e = c + sd * z * (30 + 26 * m) + f3 * 40
                w.rod([c + f3 * 20 - U * 10, e - U * 60, e - U * 230], 11, 10, 60, vein)
        T.turned(w, c - U * 30, f3, lambda v: (28 * math.cos(math.pi / 2 * v) + 4, 46 * v), 7, 3, black, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, vein, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(0, 90, 1110).tolist(), "target": P(0, 110, 0).tolist(), "fov": 122},
    "side": {"pos": P(960, 280, 620).tolist(), "target": P(0, 80, 0).tolist(), "fov": 120},
    "above": {"pos": P(-330, 930, 560).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-330, -340, 1020).tolist(), "target": P(0, 150, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Broomsticks", "membrane": "Therightwayup", "cytoplasm": ("Roost", "layers"), "sky": "Itranatme"}
FLORA = [
    {"species": "Haircap", "element": "Charge", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Time"), ("Ant", "Mass"), ("Wisp", "Mass"), ("Butterfly", "Time"))]
HIVES = []
