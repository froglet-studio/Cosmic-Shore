"""One hibiscus flower with the core down its throat and the long brush of it standing out over the wood.

Worn behind one ear it means one thing and behind the other it means another, and nobody can tell you which.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "hibiscus"
SEED = 2417
NAME = "Behind the Left Ear"
DESCRIPTION = "If you wear it behind the left ear it means that you are looking for somebody. If you wear it behind the right ear it means that you have found them. Or it is the other way about. People have been married by mistake. The flower does not know anything about it, it only has today, and it has put out a brush as long as itself in case a hummingbird comes. One has. Fly in along the brush, between the yellow beads, down the dark throat, round the core, and out over one great ruffled petal."
ORIGIN = {
    "maker": "a hedge beside a road to the sea",
    "today": "the core of a flora sits at the end of a branch",
    "needs": "a flora with one long arm out of its middle, which dusts whoever flies along it",
}
U = W.unit(np.array([-0.05, 0.99, 0.04]))
G = W.unit(np.array([0.72, -0.03, 0.69]) - U * (np.array([0.72, -0.03, 0.69]) @ U))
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


AXIS = W.unit(S * 0.56 + U * 0.52 + G * 0.64)


def flower(w, c, k, ax, silk, dark, gold, nu=19, nt=19, thick=9, brush=True, turn=0.0):
    """A hibiscus about c, k its size, looking along ax."""
    x = W.unit(np.cross(ax, U + 0.01 * S))
    y = np.cross(ax, x)
    x, y = x * math.cos(turn) + y * math.sin(turn), y * math.cos(turn) - x * math.sin(turn)
    ok = lambda p: 424 < np.linalg.norm(p) < 1122
    part = w.part
    w.part = part + " petals"
    for q in range(5):
        a = math.tau * q / 5
        o, s = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a)
        def f(u, t):
            h = np.interp(t, [0, 0.25, 0.55, 0.85, 1], [0.60, 0.62, 0.72, 0.68, 0.50])
            r = np.interp(t, [0, 0.2, 0.45, 0.75, 1], [250, 480, 690, 910, 1010]) - 60 * abs(u) ** 2.4 * t
            z = np.interp(t, [0, 0.2, 0.45, 0.75, 1], [-440, -330, -90, 40, -40]) + 78 * u * (0.3 + 0.7 * t)      # one edge over, one edge under
            frill = 46 * t * t * math.sin(9 * u + 2 * q) + 20 * t * math.sin(17 * u + 7 * t)
            return c + ((o * math.cos(u * h) + s * math.sin(u * h)) * r + ax * (z + frill)) * k
        T.sheet(w, f, np.linspace(-1, 1, nu), np.linspace(0, 1, nt), lambda i, j: dark if j < 0.30 * nt - 2.2 * abs(math.sin(math.pi * 2.5 * (i + 0.5) / (nu - 1))) else silk, thick=thick,
                skip=lambda i, j: not ok(f(-1 + 2 * (i + 0.5) / (nu - 1), (j + 0.5) / (nt - 1))) or not clear(f(-1 + 2 * (i + 0.5) / (nu - 1), (j + 0.5) / (nt - 1)), 150))
        if brush:                                               # and the veins that run up each of them
            w.part = part + " veins"
            for m in (-0.55, 0, 0.55):
                pts = [f(m * t, t) + ax * 24 for t in np.linspace(0.32, 0.88, 14)]
                w.rod([p for p in W.resample(pts, 40) if ok(p) and clear(p, 200)], 14, 11, 38, dark)
            w.part = part + " petals"
    w.part = part


def build(w):
    leaf_, dark, silk = W.TEAMS
    w.part = "flower"
    flower(w, U * 0, 1.0, AXIS, silk, dark, leaf_)
    x = W.unit(np.cross(AXIS, G))
    y = np.cross(AXIS, x)
    w.part = "brush"
    mid = lambda t: AXIS * (440 + 610 * t) + U * 46 * math.sin(math.pi * t) + G * 30 * t * t
    T.stem(w, [mid(t) for t in np.linspace(0, 1, 18)], lambda t: 46 - 22 * t, 8, 36, dark, thick=12)
    for q in range(74):
        t = 0.24 + 0.68 * q / 74
        a = W.GOLDEN * q
        o = x * math.cos(a) + y * math.sin(a)
        p = mid(t)
        L = 78 + 40 * math.sin(math.pi * t)
        e = p + o * (52 + L) + AXIS * 30
        if np.linalg.norm(e) > 1105:
            continue
        w.rod([p + o * 50, p + o * (50 + L * 0.5) + AXIS * 10, e - o * 14], 11, 11, 32, dark)
        w.plate(e + o * 8, AXIS, o, (34, 30, 34), leaf_)
    for q in range(5):                                          # the five round pads at the very end
        a = math.tau * q / 5
        o = x * math.cos(a) + y * math.sin(a)
        p = mid(1.0)
        e = p + o * 82 + AXIS * 20
        w.rod([p + AXIS * 6 + o * 14, p + o * 48 + AXIS * 18], 14, 14, 30, dark)
        if np.linalg.norm(e) < 1130:
            w.plate(e, W.unit(o + AXIS), np.cross(AXIS, o), (44, 26, 44), silk)
    w.part = "cup"                                              # green, behind it, and a little crown of straps behind that
    for q in range(5):
        a = math.tau * (q + 0.5) / 5
        o = x * math.cos(a) + y * math.sin(a)
        T.leaf(w, -AXIS * 510 + o * 170, W.unit(o - 0.25 * AXIS + 0.5 * AXIS * 0), W.unit(-AXIS + 0.3 * o), 420, 190, leaf_, fold=0.1, thick=12)
    for q in range(8):
        a = math.tau * q / 8
        o = x * math.cos(a) + y * math.sin(a)
        w.rod([-AXIS * 610 + o * 60, -AXIS * 640 + o * 180, -AXIS * 610 + o * 290], 34, 14, 40, leaf_, normal=-AXIS)
    line = [p for p in W.resample([-AXIS * 560, -AXIS * 760, P(-560, -720, -480), P(-600, land(-600, -500), -500)], 38) if 440 < np.linalg.norm(p) < 1112]
    T.stem(w, line, lambda t: 40, 8, 38, leaf_, thick=12)
    w.part = "hedge"
    for q, (s, g, u, k, st) in enumerate(((-720, 60, 340, 0.20, 0), (-430, -640, 560, 0.21, 0), (330, -800, 420, 0.19, 0), (-860, -260, -60, 0.18, 0), (-760, -420, 640, 0.0, 1), (60, -760, 760, 0.0, 1), (780, -560, 120, 0.0, 1))):
        c = P(s, u, g)
        if np.linalg.norm(c) > 1000:
            c = c * 1000 / np.linalg.norm(c)
        b = P(s * 0.94, land(s * 0.94, g * 0.94), g * 0.94)
        if not st:
            ax = W.unit(-c / 1000 * 0.4 + G * 0.8 + U * 0.35)
            flower(w, c, k, ax, silk, dark, leaf_, nu=7, nt=8, thick=10, brush=False, turn=q)
            w.rod([c - ax * 40 * k, c + ax * 420 * k, c + ax * 900 * k + U * 20], 20, 18, 34, dark)
            pts = [c - ax * 470 * k, c - ax * 700 * k - U * 40, (c + b) / 2 - G * 30, b]
        else:                                                   # tomorrow, rolled up like an umbrella
            d = W.unit(U + 0.4 * G)
            T.turned(w, c, d, lambda t: (np.interp(t, [0, 0.2, 0.5, 0.9, 1], [34, 66, 60, 30, 8]), 230 * t), 10, 10, lambda i, j: leaf_ if j < 3 else (dark if (i + j) % 5 == 0 else silk), thick=11)
            pts = [c - d * 14, c - d * 80, (c + b) / 2 + S * 30, b]
        pts = [p for p in W.resample(pts, 38) if 440 < np.linalg.norm(p) < 1112]
        w.rod(pts, 24, 22, 37, leaf_)
        for i, p in enumerate(pts):
            if i % 4 == 2:
                o = T.round_about(U, 2.4 * i + q)
                if np.linalg.norm(p + o * 190) < 1112 and clear(p, 330):
                    T.leaf(w, p + o * 16, W.unit(o + 0.2 * U), U, 170, 92, leaf_, fold=0.2, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 940 or foot @ G > 250):
            tree(w, foot, 980, 48, dark, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 940 or p @ G > 250):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(-150, 480, 1030).tolist(), "target": P(20, 20, 0).tolist(), "fov": 122},
    "above": {"pos": P(-60, 1060, 390).tolist(), "target": P(40, 0, 0).tolist(), "fov": 120},
    "side": {"pos": P(1040, -120, 430).tolist(), "target": P(60, 60, 0).tolist(), "fov": 120},
    "below": {"pos": P(560, -540, 800).tolist(), "target": P(60, 60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Dotheycomeinones", "membrane": "Swirl", "cytoplasm": ("Butterfly", "layers"), "sky": "Countingonit"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Wisp", "Charge"), ("Butterfly", "Mass"), ("Butterfly", "Space"), ("Hornet", "Charge"), ("Gecko", "Time"))]
HIVES = []
