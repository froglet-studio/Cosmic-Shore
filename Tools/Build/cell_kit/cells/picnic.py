"""A basket, a cloth, and nobody. They have gone down to the water and will be some time.

Everything small in the wood has known about it since the lid was lifted.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "picnic"
SEED = 1427
NAME = "The Picnic"
DESCRIPTION = "A basket with its lid up on a checked cloth, and the core in it wrapped warm as a loaf. Whoever packed it has gone to look at the river. The ants have found the cake and made a road of it, so follow them up over the rim and in, or go under the handle and dive. You have until the kettle is missed."
ORIGIN = {
    "maker": "somebody's aunt, who always packed for twice as many",
    "today": "food in the HyperSea is always somebody",
    "needs": "a dead flora full of good things, that calls every small fauna from a long way off and lets them share",
}
U = W.unit(np.array([0.14, 0.97, 0.18]))
G = W.unit(np.array([-0.3, 0.0, 0.95]) - U * (np.array([-0.3, 0.0, 0.95]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



FOOT, RIM = -500.0, 300.0
FLOOR_ = -590.0


def wall(a, t, r=0.0):
    """`a` from S; t 0 at the foot to 1 at the rim: a rounded oblong that leans out as it rises."""
    c, s = math.cos(a), math.sin(a)
    k = 1 + 0.13 * t
    return P((620 * k + r) * math.copysign(abs(c) ** 0.72, c), FOOT + (RIM - FOOT) * t, (470 * k + r) * math.copysign(abs(s) ** 0.72, s))


def loft(w, c, ax, up, L, prof, n, m, dom, thick=12):
    """A loaf: rounded on top, flat below, `prof(v)` the half width along it."""
    x = np.cross(up, ax)
    T.sheet(w, lambda a, v: c + ax * L * (v - 0.5) + (x * math.cos(a) * 1.15 + up * max(-0.45, math.sin(a))) * prof(v), [i * math.tau / n for i in range(n + 1)], np.linspace(0, 1, m + 1), dom, thick=thick)


def build(w):
    leafy, red, cane = W.TEAMS
    # the basket: withies over and under, so each plate stands in or out by turns
    w.part = "weave"
    an, ts = np.linspace(0, math.tau, 65), np.linspace(0, 1, 17)
    for i in range(64):
        for j in range(16):
            z = 11 if (i + j) % 2 else -9
            a, b = wall(an[i], ts[j], z), wall(an[i + 1], ts[j], z)
            c, d = wall(an[i], ts[j + 1], z), wall(an[i + 1], ts[j + 1], z)
            m, x, y = (a + b + c + d) / 4, (b + d - a - c) / 2, (c + d - a - b) / 2
            w.plate(m, W.unit(np.cross(x, y)), x, (np.linalg.norm(y) * 0.84, 17, np.linalg.norm(x) * 0.97), red if j in (5, 10) and (i // 2) % 2 else cane)
    w.part = "rim"
    for q in (0, math.pi):
        pts = [wall(a, 1.0, 12 + 20 * math.cos(20 * a + q)) + U * (18 + 20 * math.sin(20 * a + q)) for a in np.linspace(0, math.tau, 300)]
        w.rod(W.resample(pts, 38), 28, 24, 38, cane)
    w.part = "base"
    for g in np.linspace(-400, 400, 9):
        w.rod([P(s, FOOT - 12, g) for s in np.linspace(-560 + 0.35 * abs(g), 560 - 0.35 * abs(g), 20)], 74, 16, 57, cane, normal=lambda p: U)
    w.part = "handle"
    f = lambda t: P(0, RIM + 640 * math.sin(math.pi * t) ** 0.75, -530 * math.cos(math.pi * t))
    for q in range(3):
        pts = [f(t) + S * 30 * math.cos(26 * t + q * 2.094) + W.unit(f(t) - U * 200) * 24 * math.sin(26 * t + q * 2.094) for t in np.linspace(0.0, 1, 160)]
        w.rod(W.resample(pts, 42), 40, 30, 42, red if q == 0 else cane)
    # two lids hinged under the handle, one thrown open, one ajar
    w.part = "lid"
    for z, tilt in ((1, 1.95), (-1, -0.10)):
        o = S * z * math.cos(tilt) + U * math.sin(tilt)
        n = W.unit(np.cross(G, o))
        hinge = P(z * 40, 452, 0)
        T.sheet(w, lambda g, r: hinge + o * r * 600 + G * g * 520 * (1 - 0.30 * r ** 3) + n * 0, np.linspace(-1, 1, 17), np.linspace(0, 1, 12), lambda i, j: red if j in (0, 10) or i in (0, 15) else cane, thick=18, fill=0.93)
    # the cloth out of the basket, over the front
    w.part = "napkin"
    us, vs = np.linspace(-430, 330, 17), np.linspace(0, 1, 17)

    def drape(s, t):
        a = math.acos(max(-1, min(1, math.copysign((abs(s) / 700) ** (1 / 0.72), s))))
        out = wall(a, 1.0, 46 + 16 * math.sin(s / 55 + 2 * t))
        if t < 0.22:
            q = t / 0.22
            return out - G * 130 * (1 - q) + U * (24 + 30 * math.sin(math.pi / 2 * q))
        q = (t - 0.22) / 0.78
        return wall(a, 1.0 - 0.62 * q, 46 + 18 * math.sin(s / 55 + 2 * t)) + U * (54 * (1 - q)) - U * 50 * q * math.cos(s / 210)
    T.sheet(w, drape, us, vs, lambda i, j: red if (i // 2 + j // 2) % 2 == 0 else leafy if i % 4 < 2 else cane, thick=9, fill=0.95)
    # the blanket: checks, laid over the bumps of the ground, one corner folded back
    w.part = "blanket"
    bump = lambda s, g: FLOOR_ + 20 * math.sin(s / 170) + 16 * math.cos(g / 130)
    gs = np.linspace(-720, 720, 25)
    T.sheet(w, lambda s, g: P(s, bump(s, g), g), gs, gs, lambda i, j: red if (i // 2) % 2 == 0 and (j // 2) % 2 == 0 else cane if (i // 2) % 2 == (j // 2) % 2 else leafy, thick=11, fill=0.95,
            skip=lambda i, j: math.hypot(gs[i] + 30, gs[j] + 30) > 935)
    # what has been taken out already
    w.part = "loaf"
    loft(w, P(-480, FLOOR_ + 92, 640), W.unit(S + G * 0.25), U, 330, lambda v: 92 * math.sin(math.pi * (0.10 + 0.80 * v)) ** 0.5, 12, 9, cane)
    for k in range(5):
        c = P(-560 + 58 * k, FLOOR_ + 184, 625 + 15 * k)
        w.plate(c, U, W.unit(G + S * 0.5), (20, 12, 96), red)
    w.part = "cake"
    c = P(390, FLOOR_ + 40, 690)
    cut = lambda i: i in (0, 1, 2)
    for v, r, t, dom in ((0, 170, 46, cane), (48, 170, 14, red), (66, 170, 46, cane), (112, 176, 18, red)):
        T.sheet(w, lambda a, q: c + (S * math.cos(a) + G * math.sin(a)) * r + U * (v + t * q), np.linspace(0.4, 0.4 + math.tau, 19), (0, 1), dom, thick=14, skip=lambda i, j: cut(i))
    T.sheet(w, lambda a, q: c + (S * math.cos(a) + G * math.sin(a)) * q + U * 136, np.linspace(0.4, 0.4 + math.tau, 19), (20, 72, 124, 170), red, thick=13, skip=lambda i, j: cut(i))
    for k in range(9):
        a = 1.75 + k * 0.58
        p = c + (S * math.cos(a) + G * math.sin(a)) * 130 + U * 158
        T.turned(w, p, U, lambda v: (22 * math.sin(math.pi * (0.10 + 0.86 * v)), 40 * v), 7, 3, cane, thick=8)
    w.part = "bottle"
    T.turned(w, P(700, FLOOR_ + 20, 210), U, lambda v: (float(np.interp(v, [0, .04, .55, .72, .95, 1], [50, 66, 66, 26, 24, 30])), 330 * v), 11, 10, lambda i, j: cane if 2 <= j <= 4 else leafy, thick=10)
    w.part = "cup"
    for k, (s, g, tip) in enumerate(((60, 790, 0.0), (-820, 330, 0.0), (180, 880, 1.25))):
        ax = W.unit(U * math.cos(tip) + S * math.sin(tip))
        c = P(s, FLOOR_ + 24 + 40 * (tip > 0), g)
        T.turned(w, c, ax, lambda v: (float(np.interp(v, [0, .2, 1], [28, 48, 58])), 84 * v), 10, 4, lambda i, j: red if j == 2 else cane, thick=9)
    # the ants' road: over the cloth, up the front of the basket, each with a crumb
    w.part = "ant"
    way = [P(390, FLOOR_ + 30, 510)] + [P(360 - 300 * t, bump(360 - 300 * t, 640 - 40 * t) + 28, 660 - 60 * t) for t in np.linspace(0.3, 0.8, 5)] + [wall(1.42, t, 84) for t in np.linspace(0.02, 1.0, 9)] + [P(90, RIM + 90, 560)]
    pts = W.resample(way, 104)
    for k in range(1, len(pts) - 1):
        d = W.unit(pts[k + 1] - pts[k - 1])
        o = W.unit(pts[k] - U * (pts[k] @ U)) if k > 5 else U
        o = W.unit(o - d * (o @ d))
        x = np.cross(o, d)
        for q, r in ((-30, 20), (0, 12), (24, 16)):
            w.plate(pts[k] + d * q + o * 8, o, d, (r * 1.3, r * 1.2, 25), red)
        for q in (-1, 0, 1):
            for z in (-1, 1):
                w.plate(pts[k] + d * q * 15 + x * z * 24, o, W.unit(x * z + d * q * 0.6), (5, 5, 32), red)
        if k % 2:
            w.plate(pts[k] + d * 24 + o * 34, o, T.round_about(o, k), (26, 20, 30), cane)
    # the meadow, daisies and long grass, and the wood's edge
    w.part = "turf"
    k = 0
    for k in range(300):
        a = k * W.GOLDEN
        r = 930 * math.sqrt((k + 0.5) / 300)
        p = P(r * math.cos(a), FLOOR_ - 70 + 18 * math.sin(k * 1.3), r * math.sin(a))
        if np.linalg.norm(p) > 1130:
            continue
        w.plate(p, W.unit(U + T.round_about(U, a) * 0.3 * math.sin(k * 1.7)), T.round_about(U, a * 2), (66, 18, 78), leafy)
    w.part = "grass"
    for k in range(90):
        a = k * W.GOLDEN + 0.4
        r = 880 + 90 * ((k * 0.7549) % 1)
        foot = P(r * math.cos(a), FLOOR_ - 40, r * math.sin(a))
        if any(np.linalg.norm(foot + U * 150 - np.array(s["pos"])) < 330 for s in SHOTS.values()) or foot @ G > 760 and abs(foot @ S) < 640:
            continue
        for q in range(5):
            o = T.round_about(U, k + q * 1.257)
            H = 230 + 130 * math.sin(k * 1.9 + q)
            pts = [foot + o * 20 + U * H * t + o * 90 * t * t for t in np.linspace(0, 1, 5)]
            w.rod(inside(pts, 1130) if len(inside(pts, 1130)) > 2 else pts[:3], 15, 9, H / 4, leafy, taper=lambda t: 1.2 - 0.7 * t)
        if k % 3 == 0:
            H = 330 + 60 * math.sin(k)
            w.rod([foot + U * H * t for t in np.linspace(0, 1, 7)], 11, 11, H / 6, leafy)
            c = foot + U * H
            up = W.unit(U + W.unit(foot - U * (foot @ U)) * -0.5)
            for q in range(9):
                h = T.round_about(up, q * math.tau / 9)
                w.plate(c + h * 44, up, h, (22, 8, 56), cane if k % 2 else red)
            w.plate(c + up * 8, up, U, (30, 22, 30), red if k % 2 else cane)
        if k % 9 == 0:
            w.sow(foot * 0.95, U, W.BED)
    for d in T.spread(14, 119, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(420, 360, 1000).tolist(), "target": P(0, 0, 60).tolist(), "fov": 114},
    "cake": {"pos": P(610, -290, 930).tolist(), "target": P(180, -430, 400).tolist(), "fov": 100},
    "handle": {"pos": P(-900, 560, 420).tolist(), "target": P(0, 230, 0).tolist(), "fov": 104},
    "inside": {"pos": P(520, 760, -420).tolist(), "target": P(-40, 60, 40).tolist(), "fov": 104},
}
PARTS = {"nucleus": "Baskets", "membrane": "Ranuptheclock", "cytoplasm": ("Teatime", "layers"), "sky": "Knowsthistune"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Mass"), ("Ant", "Time"), ("Hornet", "Charge"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Butterfly", "Charge"))]
HIVES = []
