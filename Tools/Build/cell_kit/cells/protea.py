"""A king protea, a crown of pointed bracts edged with silk, with the core for the dome in the middle.

It keeps its seeds shut up for years. It is waiting for the worst thing that can happen.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "protea"
SEED = 2423
NAME = "Not Until the Fire"
DESCRIPTION = "Everybody else on the hill is hoping that there will not be a fire. This one has made plans. It has the buds down under the ground where the heat will not reach, and it has the seeds shut up tight in a hard head, some of them for years, and when everything has burned and it is quiet and the ash is still warm, it lets them go. Then there is all that room, and no shade, and nobody in the way. Fly in over the silk points, down inside the crown, right round the core, and out between two spears of it."
ORIGIN = {
    "maker": "a dry hill, a hot wind, and somebody's cigarette",
    "today": "a flora that burns in a cell is gone",
    "needs": "a flora that opens its seed heads only when a danger prism has gone off close by",
}
U = W.unit(np.array([0.03, 0.99, 0.05]))
G = W.unit(np.array([-0.7, 0.04, 0.72]) - U * (np.array([-0.7, 0.04, 0.72]) @ U))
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


AXIS = W.unit(U * 0.80 + G * 0.60)


def crown(w, c, k, ax, bract, silk, rings, nu=6, nt=14, thick=8, hairs=True, seed=0.0):
    """Whorls of spear-shaped bracts about c, the inside ones tall and the outside ones short and turned back."""
    x = W.unit(np.cross(ax, G + 0.02 * S))
    y = np.cross(ax, x)
    ok = lambda p: 424 < np.linalg.norm(p) < 1122
    part = w.part
    for m, (n, r0, r1, z0, z1, wide, back) in enumerate(rings):
        for q in range(n):
            a = math.tau * (q + 0.5 * (m % 2)) / n + seed
            o, s = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a)
            long_ = 1 + 0.05 * math.sin(5 * q + 2 * m)
            def f(u, t, o=o, s=s, lift=0.0):
                r = r0 + (r1 - r0) * math.sin(0.5 * math.pi * t) ** 0.8 + back * max(0, t - 0.6) ** 2 * 6
                z = z0 + (z1 - z0) * t ** 1.25 * long_
                wd = wide * np.interp(t, [0, 0.35, 0.65, 0.9, 1], [0.55, 0.92, 1.0, 0.50, 0.05])
                return c + (o * (r - 26 * u * u - lift) + s * u * wd + ax * z) * k
            w.part = part + " bracts"
            T.sheet(w, f, np.linspace(-1, 1, nu), np.linspace(0, 1, nt), bract, thick=thick,
                    skip=lambda i, j, f=f: not ok(f(-1 + 2 * (i + 0.5) / (nu - 1), (j + 0.5) / (nt - 1))) or not clear(f(0, (j + 0.5) / (nt - 1)), 170))
            if hairs:                                           # a fringe of silk down both sides, like an eyelid
                w.part = part + " silk"
                for h in range(7):
                    t = 0.54 + 0.44 * h / 6
                    for e in (-1, 1):
                        p = f(e * 1.0, t)
                        v = W.unit(f(0, min(1, t + 0.05)) - f(0, t - 0.05))
                        d = W.unit(s * e * 0.7 + v)
                        b = p + s * e * 16 * k
                        if ok(b + d * 70 * k) and clear(p, 190):
                            w.rod([b, b + d * 36 * k, b + d * 70 * k], 12, 11, 33, silk)
    w.part = part


def build(w):
    leaf_, silk, bract = W.TEAMS
    w.part = "crown"
    crown(w, U * 0, 1.0, AXIS, bract, silk, ((13, 330, 690, -470, 660, 128, 40), (13, 350, 830, -560, 480, 140, 90), (13, 330, 930, -640, 230, 140, 130), (11, 290, 930, -700, -40, 140, 150)))
    x = W.unit(np.cross(AXIS, G))
    y = np.cross(AXIS, x)
    w.part = "dome"                                             # the soft part, in a ring, leaning in on the core
    for q in range(120):
        a = W.GOLDEN * q
        o = x * math.cos(a) + y * math.sin(a)
        z = 0.46 * ((q * 0.7549) % 1)
        pts = [o * (455 + 20 * (q % 3)) - AXIS * 150, o * (500 + 14 * (q % 3)) + AXIS * (60 + 200 * z), o * (470 - 60 * z) + AXIS * (190 + 520 * z)]
        w.rod(list(W.resample(pts, 42)), 15, 14, 40, silk)
    w.part = "stalk"
    line = [p for p in W.resample([-AXIS * 720, -AXIS * 850, P(20, -790, -640), P(20, land(20, -640), -640)], 38) if 440 < np.linalg.norm(p) < 1112]
    T.stem(w, line, lambda t: 56, 9, 38, leaf_, thick=12)
    w.part = "leaves"                                           # hard round ones on long red handles
    for q in range(26):
        a = 2.39996 * q
        r = 480 + 420 * math.sqrt((q + 0.5) / 26)
        s, g = r * math.cos(a), r * math.sin(a)
        b = P(s, land(s, g) + 16, g)
        d = W.unit(P(math.cos(a), 0.75, math.sin(a)))
        e = b + d * 130 + U * 40
        if not 560 < np.linalg.norm(e) < 960 or not clear(e, 300):
            continue
        w.rod([b, b + U * 60 + d * 40, e], 18, 17, 34, bract)
        n = W.unit(U + 0.5 * P(-math.cos(a), 0, -math.sin(a)))
        T.leaf(w, e, W.unit(d + 0.1 * U), n, 210, 170, leaf_, fold=0.10, thick=12)
    w.part = "others"
    for q, (s, g, u, k) in enumerate(((-690, -420, 430, 0.21), (700, -440, 380, 0.22), (150, -800, 660, 0.18), (-330, -640, 760, 0.17), (880, 80, -60, 0.17), (-880, 120, 0, 0.17))):
        c = P(s, u, g)
        if np.linalg.norm(c) > 960:
            c = c * 960 / np.linalg.norm(c)
        b = P(s * 0.95, land(s * 0.95, g * 0.95), g * 0.95)
        ax = W.unit(U + 0.55 * G)
        crown(w, c, k, ax, bract, silk, ((9, 330, 620, -470, 660, 190, 40), (9, 350, 900, -560, 360, 210, 100)), nu=4, nt=7, thick=11, hairs=False, seed=q)
        T.turned(w, c - ax * 440 * k, ax, lambda t: (430 * k * math.sin(math.pi * (0.12 + 0.80 * t)), 940 * k * t), 10, 7, silk, thick=11)
        pts = [p for p in W.resample([c - ax * 600 * k, c - ax * 800 * k - U * 30, (c + b) / 2 - G * 20, b], 38) if 440 < np.linalg.norm(p) < 1112]
        w.rod(pts, 28, 26, 37, leaf_)
    w.part = "seeds"                                            # let go of
    for q in range(12):
        a = 2.39996 * q + 0.4
        c = P(300 * math.cos(a) + 60, 760 + 26 * (q % 5), 260 * math.sin(a))
        if np.linalg.norm(c) > 1060 or not clear(c, 260):
            continue
        d = T.round_about(U, a)
        T.leaf(w, c, W.unit(d + 0.3 * U), U, 62, 30, bract, fold=0.1, thick=11)
        for m in (-1, 0, 1):
            w.rod([c - d * 10, c - W.unit(d - 0.3 * U + 0.4 * m * np.cross(U, d)) * 58], 11, 11, 28, silk)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 940 or foot @ G > 250):
            tree(w, foot, 980, 48, silk, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(170, 720, 860).tolist(), "target": P(0, 0, 0).tolist(), "fov": 122},
    "low": {"pos": P(-200, 60, 1120).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "above": {"pos": P(330, 1040, 300).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "side": {"pos": P(1060, 330, 260).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Crowns", "membrane": "Hourglasses", "cytoplasm": ("Ash", "layers"), "sky": "Afterglow"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Wisp", "Charge"), ("Hummingbird", "Time"), ("Butterfly", "Space"), ("Hornet", "Charge"), ("Beetle", "Time"))]
HIVES = []
