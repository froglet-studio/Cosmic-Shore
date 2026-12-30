"""One daffodil looking straight at you, with the core down its trumpet, and the rest of them behind it.

A poet counted ten thousand once, at a glance. He did not stop to check.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "daffodil"
SEED = 2371
NAME = "All Facing the Same Way"
DESCRIPTION = "A man went for a walk by a lake and saw some of these, and said that there were ten thousand, and got a poem out of it. His sister was there too, and she said that they looked tired and had been laying their heads on the stones. She was the one who had been looking. Fly in past the frill, down the trumpet, round the core, and out again between the six white petals behind, where it is only a flower and nobody is reciting anything. The rest of them are not looking at you. They are looking at the light."
ORIGIN = {
    "maker": "a wood by a lake, and the brother and sister who walked through it",
    "today": "every flora in a cell faces wherever it was planted",
    "needs": "a flora that turns to face the light in its cell, so that a whole crowd of it looks one way",
}
U = W.unit(np.array([0.04, 0.99, 0.05]))
G = W.unit(np.array([0.7, -0.04, 0.71]) - U * (np.array([0.7, -0.04, 0.71]) @ U))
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


def sword(w, b, H, lean, nor, half, dom, far=230):
    """One strap leaf standing at b."""
    sd = W.unit(np.cross(U, nor))
    f = lambda u, t: b + U * H * t * (1 - 0.10 * t) + lean * H * t * t + sd * u * half * math.sin(math.pi * (0.30 + 0.67 * t)) + nor * 10 * abs(u)
    T.sheet(w, f, [-1, 0, 1], np.linspace(0, 1, max(6, int(H / 46))), dom, thick=12,
            skip=lambda i, j: not 640 < np.linalg.norm(f(0, j / max(5, int(H / 46) - 1))) < 1112 or not clear(f(0, j / max(5, int(H / 46) - 1)), far))


AXIS = W.unit(G * 0.95 + U * 0.26 + S * 0.10)


def trumpet(w, c, k, ax, gold, pale, leaf_, na=72, nt=19, nu=13, thick=11):
    """A daffodil about c, k its size, looking along ax."""
    x = W.unit(np.cross(U + 0.01 * S, ax))
    y = np.cross(ax, x)
    o_ = lambda a: x * math.cos(a) + y * math.sin(a)
    ok = lambda p: 424 < np.linalg.norm(p) < 1122
    part = w.part
    zz, rr = [-520, -470, -330, 0, 180, 290, 350, 380], [120, 260, 440, 520, 530, 550, 590, 640]
    def tube(a, t):
        z = -520 + 900 * t
        frill = 1 + 0.06 * math.cos(12 * a) * max(0, (t - 0.55) / 0.45) ** 1.6
        return c + (o_(a) * np.interp(z, zz, rr) * frill + ax * (z + 26 * math.sin(12 * a) * max(0, (t - 0.8) / 0.2))) * k
    A = [math.tau * i / na for i in range(na + 1)]
    w.part = part + " trumpet"
    T.sheet(w, tube, A, np.linspace(0, 1, nt), gold, thick=thick, skip=lambda i, j: not ok(tube(A[i], (j + 0.5) / (nt - 1))))
    w.part = part + " petals"
    for q in range(6):
        a = math.tau * q / 6 + 0.26
        o, s = o_(a), -x * math.sin(a) + y * math.cos(a)
        back = -470 - 60 * (q % 2)
        def f(u, t):
            wd = 300 * math.sin(math.pi * (0.13 + 0.80 * t)) ** 0.75
            return c + (o * (300 + 770 * t) + ax * (back + 90 + 620 * t ** 1.25 - 0.12 * wd * u * u + 60 * u * t) + s * u * wd) * k
        T.sheet(w, f, np.linspace(-1, 1, nu), np.linspace(0, 1, max(6, nt - 5)), pale, thick=thick, skip=lambda i, j: not ok(f(-1 + 2 * (i + 0.5) / (nu - 1), (j + 0.5) / max(5, nt - 6))))
    w.part = part


def build(w):
    leaf_, pale, gold = W.TEAMS
    w.part = "flower"
    trumpet(w, U * 0, 1.0, AXIS, gold, pale, leaf_)
    x = W.unit(np.cross(U, AXIS))
    y = np.cross(AXIS, x)
    w.part = "stamens"
    for q in range(6):
        a = math.tau * q / 6 + 0.5
        o = x * math.cos(a) + y * math.sin(a)
        pts = [o * r + AXIS * z for r, z in ((408, -270), (462, -120), (470, 40), (470, 180))]
        w.rod(pts, 20, 18, 38, pale)
        w.plate(pts[-1] + AXIS * 44, o, AXIS, (34, 26, 84), leaf_)
    w.part = "stem"
    T.turned(w, -AXIS * 545, -AXIS, lambda t: (np.interp(t, [0, 0.35, 0.7, 1], [110, 60, 92, 50]), 260 * t), 14, 7, leaf_, thick=12)
    line = [p for p in W.resample([-AXIS * 800, -AXIS * 920 - U * 10, P(-40, -520, -930), P(0, land(0, -780), -780)], 40) if np.linalg.norm(p) < 1112]
    T.stem(w, line, lambda t: 48, 9, 40, leaf_, thick=13)
    d = W.unit(line[1] - line[0])
    T.leaf(w, line[1] + G * 40, W.unit(-0.2 * G + U), W.unit(G + 0.2 * U), 260, 96, pale, fold=0.3, thick=11)
    w.part = "crowd"                                            # all facing the same way
    for q in range(13):
        a = 2.39996 * q + 2.2
        r = 620 + 300 * ((q * 0.618) % 1)
        s, g = r * math.cos(a), r * math.sin(a) - 170
        b = P(s, land(s, g), g)
        H = 520 + 520 * ((q * 0.7549) % 1)
        c = b + U * H
        k = 0.17 - 0.004 * q
        if not 700 < np.linalg.norm(c) < 960 or not clear(c, 420) or math.hypot(c @ (S), c @ U) < 420 and c @ G > -900:
            continue
        trumpet(w, c, k, AXIS, gold, pale, leaf_, na=16, nt=9, nu=4, thick=11)
        n = c - AXIS * 660 * k
        w.rod([p for p in W.resample([n, n - AXIS * 50 - U * 14, n - AXIS * 70 - U * 90, b - AXIS * 30], 37) if 440 < np.linalg.norm(p) < 1112], 28, 26, 36, leaf_)
    w.part = "straps"
    for q in range(34):
        a = 2.39996 * q
        r = 330 + 480 * math.sqrt((q + 0.5) / 34)
        s, g = r * math.cos(a), r * math.sin(a) - 90
        b = P(s, land(s, g), g)
        sword(w, b, 280 + 260 * ((q * 0.618) % 1), P(0.3 * math.cos(a), 0, 0.3 * math.sin(a)), W.unit(P(math.sin(q), 0, math.cos(q))), 34, leaf_, far=300)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 920 or foot @ G > 300):
            tree(w, foot, 980, 48, pale, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 920 or p @ G > 300):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(230, 290, 1060).tolist(), "target": P(0, 0, 0).tolist(), "fov": 122},
    "side": {"pos": P(960, -120, 620).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "above": {"pos": P(-520, 700, 760).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "behind": {"pos": P(660, 420, -800).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Stargazers", "membrane": "Allotments", "cytoplasm": ("Petal", "layers"), "sky": "Tulips"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Hummingbird", "Time"), ("Hornet", "Charge"))]
HIVES = []
