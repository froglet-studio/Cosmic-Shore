"""A snapdragon with its mouth held open and the core on its tongue.

It is waiting for somebody to say that it can close it again.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "snapdragon"
SEED = 2287
NAME = "Say Ah"
DESCRIPTION = "If you squeeze it just behind the ears it opens its mouth. Everybody knows this. What nobody asked is how long it is supposed to keep it open. It has been very good about it. Fly in over the soft yellow part, which is a doorstep for bees and only the heavy ones can work the door, then round the core, back down the throat as far as you dare, and out quickly. It will not snap. It is nearly sure that it will not snap."
ORIGIN = {
    "maker": "an old wall, and a bee of exactly the right weight",
    "today": "a flower in a cell is open to anybody",
    "needs": "a flora that is shut until a pilot is heavy enough to push it open",
}
U = W.unit(np.array([-0.03, 0.99, -0.05]))
G = W.unit(np.array([-0.7, -0.05, 0.71]) - U * (np.array([-0.7, -0.05, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 940.0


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



def dragon(w, c, k, x, y, z, skin_, soft, nu=36, nt=17, thick=10, shut=0.0):
    """One snapdragon at c, k its size, facing z with y up. `shut` closes its mouth."""
    part = w.part
    o_ = lambda a: x * math.cos(a) + y * math.sin(a)
    ok = lambda p: np.linalg.norm(p) < 1125
    n = nu * 2
    w.part = part + " throat"
    tz = [-880, -800, -560, -300, -60, 120]
    tr = [120, 215, 370, 560, 625, 610]
    T.sheet(w, lambda a, t: c + (o_(a) * np.interp(-880 + 1000 * t, tz, tr) * (1 + 0.03 * math.cos(5 * a)) + z * (-880 + 1000 * t)) * k,
            [math.tau * i / n for i in range(n + 1)], np.linspace(0, 1, nt), skin_, thick=thick)
    w.part = part + " top lip"                                  # two ears, thrown back
    def top(u, t):
        a = math.pi / 2 + u * (1.02 + 0.10 * t)
        L = (1 - 0.62 * math.exp(-(u / 0.17) ** 2)) * (1 - 0.42 * abs(u) ** 3)
        s = t * L
        r = np.interp(s, [0, 0.25, 0.6, 1], [612, 650, 800, 1010]) * (1 - 0.35 * shut * s)
        f = np.interp(s, [0, 0.25, 0.6, 1], [130, 290, 390, 260]) + 200 * shut * s
        return c + (o_(a) * r + z * f) * k
    T.sheet(w, top, np.linspace(-1, 1, nu + 1), np.linspace(0, 1, max(5, nt - 4)), skin_, thick=thick, skip=lambda i, j: not ok(top(-1 + 2 * (i + 0.5) / nu, (j + 1) / max(4, nt - 5))))
    w.part = part + " bottom lip"                               # and three below, with a cushion
    def low(u, t):
        a = -math.pi / 2 + u * 1.30
        L = 0.50 + 0.50 * abs(math.cos(1.5 * math.pi * u)) ** 0.8 * (1 - 0.18 * abs(u))
        s = t * L
        hump = math.exp(-(u / 0.52) ** 2)
        r = np.interp(s, [0, 0.22, 0.45, 0.7, 1], [612, 590, 640, 790, 965]) - 60 * hump * math.sin(math.pi * min(1, s / 0.5)) * (1 if s < 0.5 else 0)
        f = np.interp(s, [0, 0.22, 0.45, 0.7, 1], [130, 330, 470, 500, 380]) + 110 * hump * math.sin(math.pi * min(1, s / 0.8))
        return c + (o_(a) * r + z * f) * k
    m2 = max(6, nt - 2)
    pad = lambda i, j: soft if abs(-1 + 2 * (i + 0.5) / nu) < 0.55 and j < 0.52 * m2 else skin_
    T.sheet(w, low, np.linspace(-1, 1, nu + 1), np.linspace(0, 1, m2), pad, thick=thick, skip=lambda i, j: not ok(low(-1 + 2 * (i + 0.5) / nu, (j + 1) / (m2 - 1))))
    w.part = part


def build(w):
    leaf_, soft, skin_ = W.TEAMS
    w.part = "dragon"
    dragon(w, U * 0, 1.0, S, U, G, skin_, soft)
    w.part = "tongues"                                          # four of them, along the roof
    for m in (-2, -1, 1, 2):
        a = math.pi / 2 + 0.17 * m
        pts = [(S * math.cos(a) + U * math.sin(a)) * r + G * g for r, g in ((330, -560), (440, -330), (505, -100), (520, 120), (500, 250))]
        pts = [p for p in W.resample(pts, 36) if np.linalg.norm(p) > 440]
        w.rod(pts, 22, 18, 35, leaf_)
        w.plate(pts[-1] + G * 22, U, S, (40, 26, 58), soft)
    w.part = "collar"
    for q in range(5):
        a = math.tau * q / 5 + 0.3
        d = S * math.cos(a) + U * math.sin(a)
        f = lambda u, t: -G * (905 - 330 * t) + d * np.interp(t, [0, 0.3, 1], [120, 270, 440]) + np.cross(G, d) * u * 105 * math.sin(math.pi * (0.25 + 0.72 * t))
        T.sheet(w, f, [-1, 0, 1], np.linspace(0, 1, 9), leaf_, thick=12)
    w.part = "spire"
    line = [p for p in W.resample([P(0, land(0, -900), -905), P(0, -300, -960), P(0, 100, -985), P(0, 400, -930), P(20, 640, -830), P(30, 830, -690), P(30, 960, -520)], 40) if np.linalg.norm(p) < 1112]
    T.stem(w, line, lambda t: 62 - 40 * t, 10, 40, leaf_, thick=13)
    w.part = "bud"                                              # the rest of the family, still making up its mind
    for q in range(9):
        t = 0.52 + 0.46 * q / 8
        p = line[int(t * (len(line) - 1))]
        k = 0.215 - 0.017 * q
        a = 2.39996 * q + 0.7
        z = W.unit(S * math.cos(a) + G * (0.45 + 0.5 * abs(math.sin(a))) + U * 0.25)
        x = W.unit(np.cross(U, z))
        c = p + z * (940 * k + 30)
        if np.linalg.norm(c) < 720 or np.linalg.norm(c) > 1090:
            continue
        dragon(w, c, k, x, np.cross(z, x), z, skin_, soft, nu=8, nt=7, thick=11, shut=1.0)
    w.part = "leaves"
    for q in range(14):
        p = line[int((0.04 + 0.45 * q / 13) * (len(line) - 1))]
        a = 2.39996 * q
        d = W.unit(S * math.cos(a) + G * 0.5 * math.sin(a) + U * 0.45)
        if np.linalg.norm(p + d * 300) < 1110:
            T.leaf(w, p + d * 60, d, W.unit(U - d * (U @ d)), 290, 72, leaf_, fold=0.2, thick=11)
    w.part = "bees"                                             # of the right weight
    for q, (s, u, g) in enumerate(((680, -330, 600), (560, 60, 760), (90, 640, 700))):
        c = P(s, u, g)
        d = W.unit(-c)
        x = W.unit(np.cross(U, d))
        T.turned(w, c - d * 62, d, lambda t: (44 * math.sin(math.pi * (0.10 + 0.80 * t)) ** 0.7, 124 * t), 10, 7, lambda i, j: soft if j % 2 else leaf_, thick=10)
        for m in (-1, 1):
            w.plate(c + x * m * 70 + U * 62, W.unit(U + x * m * 0.3), W.unit(x * m - 0.4 * d), (46, 8, 104), soft)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 860 or foot @ G > 330):
            tree(w, foot, 980, 48, soft, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 860 or p @ G > 330):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(190, 130, 1110).tolist(), "target": P(0, 0, 0).tolist(), "fov": 122},
    "side": {"pos": P(1040, 160, 400).tolist(), "target": P(0, 0, -60).tolist(), "fov": 120},
    "doorstep": {"pos": P(-330, -90, 1080).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "behind": {"pos": P(700, 420, -800).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
}
PARTS = {"nucleus": "Dragons", "membrane": "Paperdragon", "cytoplasm": ("Bee", "layers"), "sky": "Well"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hornet", "Mass"), ("Butterfly", "Time"), ("Wisp", "Charge"), ("Hummingbird", "Time"), ("Beetle", "Mass"), ("Butterfly", "Space"))]
HIVES = []
