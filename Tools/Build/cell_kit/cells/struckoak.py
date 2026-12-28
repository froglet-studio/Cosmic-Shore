"""An oak that lightning has gone down, a hundredth of a second after.

The sap turns to steam all at once and the trunk bursts along the way the bolt took, which is round and round, because that is
how the grain runs. One half of the crown does not know yet. The splinters are still in the air.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "struckoak"
SEED = 983
NAME = "The Struck Oak"
DESCRIPTION = "Lightning has just gone down a great oak, and nothing has landed yet. The trunk has burst open along a spiral from crown to root, and there is a road inside it. Fly up the wound with the splinters hanging in the air round you, and come out where half the crown is still in leaf."
ORIGIN = {
    "maker": "one bolt, and a living tree that was in the way",
    "today": "a plant loses prisms one at a time",
    "needs": "a bolt that opens a trunk from end to end and throws what it was made of",
}
AX = W.unit(np.array([0.30, 0.86, 0.42]))
X, Y = W.tangent_pair(AX)
TURNS = 1.15


def wound(t):
    """The way round the trunk the bolt has taken, t from the root (0) to the fork (1)."""
    return 0.5 + math.tau * TURNS * t


def build(w):
    bark, pith, bolt = W.TEAMS
    # two trunks back to back, one tree each side of the core: what stands above is matched by its roots' own wood below
    for side, up in ((0, AX), (1, -AX)):
        x, y = (X, Y) if side == 0 else (X, -Y)
        live = bark if side == 0 else bolt
        core = pith
        glow = bolt if side == 0 else bark
        H = 520
        rad = lambda t: 165 - 34 * t + 60 * math.exp(-7 * t)
        at = lambda t: up * (T.FLOOR + 6 + H * t)
        n, m = 32, 15
        gap = lambda t: 0.98 + 0.22 * math.sin(5 * t + 1)

        def f(a, t, k=1.0):
            q = (a - wound(t) + math.pi) % math.tau - math.pi
            peel = 1 + 0.62 * math.exp(-((abs(q) - gap(t)) / 0.22) ** 2) if abs(q) > gap(t) * 0.8 else 1
            fl = 1 + 0.16 * math.exp(-6 * t) * math.cos(6 * a)
            return at(t) + (x * math.cos(a) + y * math.sin(a)) * rad(t) * fl * peel * k
        us = [math.tau * i / n for i in range(n + 1)]
        ts = np.linspace(0, 1, m + 1)
        open_ = lambda i, j: abs((us[i] + math.pi / n - wound((j + 0.5) / m) + math.pi) % math.tau - math.pi) < gap((j + 0.5) / m)
        w.part = "bark"
        T.sheet(w, f, us, ts, live, skip=open_, thick=13)
        w.part = "inner"                                        # pale wood behind the bark
        T.sheet(w, lambda a, t: f(a, t, 0.80), us[::2], ts, core, skip=lambda i, j: open_(2 * i, j) or open_(2 * i + 1, j), thick=16)
        w.part = "scar"                                         # the way it went, still burning
        e = lambda t: at(t) + (x * math.cos(wound(t)) + y * math.sin(wound(t))) * (rad(t) * 0.62 + 10 * math.sin(31 * t)) + up * 0
        pts = [e(t) + up * 9 * math.sin(47 * t) + np.cross(up, x) * 13 * math.sin(83 * t) for t in np.linspace(0.02, 1, 40)]
        w.rod(pts, 30, 16, 27, glow)
        w.part = "splinter"                                     # thrown out along the wound, farther the longer they have flown
        for j in range(96):
            t = 0.05 + 0.92 * ((j * 0.618) % 1)
            q = wound(t) + 0.85 * math.sin(j * 2.3)
            o = W.unit(x * math.cos(q) + y * math.sin(q) + up * 0.35 * math.sin(j * 1.7))
            r = rad(t) + 110 + 330 * ((j * 0.414) % 1)
            L = 58 + 52 * ((j * 0.732) % 1)
            g = W.unit(up * math.cos(j * 1.1) + o * math.sin(j * 1.1) + np.cross(up, o) * 0.6 * math.sin(j * 3.1))
            p = at(t) + o * r
            for z in range(2):                                  # each a long wedge
                w.plate(p + g * L * (0.52 * z), np.cross(g, o) + o * 0.3, g, (26 - 13 * z, 14 - 5 * z, L * 0.5), core if j % 4 else live)
        # five great limbs: those on the struck side bare and burning, the others in leaf
        for b in range(5):
            a = wound(1.0) + b * math.tau / 5
            struck = b in (0, 1)
            o = x * math.cos(a) + y * math.sin(a)
            L = 420 if not struck else 340
            p0 = at(0.97) + o * rad(1.0) * 0.72
            tip = W.unit(up * 0.80 + o * (0.95 if not struck else 1.15)) * 1085
            if struck and b == 0:                               # one torn right off and falling
                p0 = p0 + o * 150 - up * 60
                tip = p0 + W.unit(o * 0.9 - up * 0.45) * 300
            path = [p0 + (tip - p0) * t + up * 60 * math.sin(math.pi * t) for t in np.linspace(0, 1, 12)]
            w.part = "limb"
            T.stem(w, path, lambda t: 36 - 22 * t, 6, 36, live, thick=7, stagger=0.5)
            goals = []
            for j in range(26):
                q = T.round_about(W.unit(tip - p0), j * W.GOLDEN + b)
                g = path[4 + j % 8] + q * (150 + 60 * math.sin(j * 1.3)) + up * 30
                if 470 < np.linalg.norm(g) < 1120:
                    goals.append(g)
            wood = T.reach(w.rng, path[3:], goals, 40, kill=1.0, hold=0.4)
            w.part = "twig"
            T.limbs(w, wood, lambda load: 7 + 3 * math.sqrt(load), live if not struck else glow, first=len(path[3:]))
            if struck:
                continue
            w.part = "leaf"
            for j, (p, g) in enumerate(T.ends(wood)):
                for z in range(4):
                    h = W.unit(g * 0.8 + T.round_about(g, z * math.tau / 4 + j) * 0.8)
                    T.leaf(w, p + h * 7, h, up + g * 0.2, 66, 44, core, fold=0.3, thick=9)
        for j in range(6):                                      # roots, let into the ground
            a = j * math.tau / 6 + 0.3
            o = x * math.cos(a) + y * math.sin(a)
            w.part = "root"
            q = [T.ground(up, o, 215 + 330 * t, 20 * (1 - t) + 5) + np.cross(up, o) * 40 * math.sin(3 * t + j) for t in np.linspace(0, 1, 9)]
            w.rod(q, 40, 14, 38, live, normal=W.unit, taper=lambda t: 1.1 - 0.7 * t)
            b = T.ground(up, x * math.cos(a + 0.5) + y * math.sin(a + 0.5), 330, 2)
            w.sow(b, b, W.BED)
    for i, d in enumerate(T.spread(30, 31, jitter=0.4)):        # round the middle, the young wood that will have the light now
        if abs(d @ AX) > 0.52:
            continue
        T.sapling(w, d * (T.FLOOR + 8), 250 + 90 * math.sin(i * 2.1), W.TEAMS[i % 3], whorls=5, spread_=92)
        b = T.ground(d, T.round_about(d, i), 80, 2)
        w.sow(b, b, W.BED)


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "burst": {"pos": (AX * 760 + (X * math.cos(wound(0.45)) + Y * math.sin(wound(0.45))) * 640).tolist(), "target": (AX * 700).tolist(), "fov": 92},
    "inside": {"pos": (AX * 470 + X * 20).tolist(), "target": (AX * 900 + Y * 10).tolist(), "fov": 100},
    "crown": {"pos": (AX * 960 - X * 560 - Y * 120).tolist(), "target": (AX * 850).tolist(), "fov": 92},
}
PARTS = {"nucleus": "Halfhorse", "membrane": "Crazing", "cytoplasm": ("Oakfall", "clumps"), "sky": "Woodland"}
FLORA = [
    {"species": "FallFern", "element": "Mass", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.9},
    {"species": "Foxglove", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "ShelfStair", "element": "Time", "count": 5, "cap": 7, "sites": W.BED, "scale": 0.8},
    {"species": "Haircap", "element": "Space", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Stag", "Charge"), ("StagBeetle", "Mass"), ("Owl", "Space"), ("BarnOwl", "Time"), ("Swift", "Charge"), ("Rootvole", "Mass"))]
HIVES = [("Bee Hive", "Space")]
