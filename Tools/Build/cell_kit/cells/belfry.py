"""Twelve great bells hung in one frame with their mouths to the core. Each is a cave with a gold clapper in it, and the
floor below is drawn up in rings, as if every one of them had just been struck.
"""
import math

import numpy as np

import world as W

KEY = "belfry"
SEED = 199
NAME = "Belfry"
DESCRIPTION = "Twelve bells, each as big as a cave, hung in one timber frame. Dive in at the crown, circle the clapper, and come out under the lip, where the floor still ripples with the last stroke."
ORIGIN = {
    "maker": "cast by the world itself: twelve drops of it that cooled as they hung",
    "today": "the world lays bells that hang still; nothing in the game swings a structure",
    "needs": "a structure that swings when a vessel strikes it, and rings the ground beneath",
}
D = np.array([W.unit(np.array(v, float)) for a in (1, -1) for b in (1, -1) for v in
              ((0, a, b * 1.618034), (a, b * 1.618034, 0), (b * 1.618034, 0, a))]) @ W.frame([0.5, 0.3, 0.81]).T
# the outline of a bell: (height, half width), from the eye of the crown to the lip
LINE = np.array([(1064, 84), (1066, 130), (1050, 172), (1012, 192), (950, 200), (880, 206), (810, 214), (745, 228), (690, 250), (642, 278), (606, 304)], float)


def build(w):
    for i, d in enumerate(D):
        u, v = W.tangent_pair(d)
        colour, trim = W.TEAMS[i % 3], W.TEAMS[(i + 1) % 3]
        L = W.resample(np.column_stack([LINE, np.zeros(len(LINE))]), 53)[:, :2]
        ring = lambda f: (u * math.cos(f) + v * math.sin(f), -u * math.sin(f) + v * math.cos(f))
        for k in range(len(L) - 1):
            (h0, r0), (h1, r1) = L[k], L[k + 1]
            r, h = (r0 + r1) / 2, (h0 + h1) / 2
            long = math.hypot(h1 - h0, r1 - r0)
            many = max(10, round(math.tau * r / 56))
            w.part = "bell"
            script = k == 4                                    # one course of the wall is an inscription: raised letters
            for q in range(many):
                f = math.tau * (q + 0.5 * (k % 2)) / many
                o, t = ring(f)
                run = W.unit(d * (h1 - h0) + o * (r1 - r0))
                n = W.unit(np.cross(t, run))
                n = n if n @ (o + d * 0.4) > 0 else -n
                w.plate(d * h + o * r, n, run, (math.tau * r / many * 0.9, 13, long * 0.9), colour)
                if script:
                    tall = 0.35 + 0.6 * ((q * 0.618 + i * 0.31) % 1)
                    w.plate(d * h + o * (r + 15), n, run, (math.tau * r / many * (0.3 + 0.3 * (q % 2)), 9, long * tall), trim)
            w.part = "moulding"
            if k in (3, 5, len(L) - 4):
                w.ring(d * h0, d, r0 + 13, 13, 13, round(math.tau * (r0 + 13) / 44), W.BLUE)
        w.ring(d * (L[-1][0] - 10), d, L[-1][1] + 6, 17, 21, 36, W.BLUE)
        w.ring(d * 1070, d, 74, 14, 26, 11, W.BLUE)
        w.part = "clapper"
        o, t = ring(0.0)
        w.rod([d * 1010 - o * 180, d * 1010 + o * 180], 19, 19, 45, trim, normal=d)
        lean = o * 0.22 * (1 if i % 2 else -1) + t * 0.10
        s = np.linspace(0, 1, 40)[:, None]
        w.rod(d * (1000 - 330 * s) + lean * 330 * s, 15, 15, 40, trim, normal=o, taper=lambda x: 0.8 + 0.6 * x)
        c = d * 650 + lean * 350
        for h, r, n in ((34, 18, 5), (17, 34, 9), (0, 40, 10), (-17, 34, 9), (-34, 18, 5)):
            w.ring(c + d * h, d, r, 17, 13, n, trim)
        w.sow(d * 990 + t * 150, -d, W.WATER)
        w.sow(d * 990 - t * 150, -d, W.WATER)
        for f in (0.8, 2.9, 5.0):
            o, t = ring(f)
            w.sow(d * 1062 + o * 150, W.unit(d + 0.3 * o), W.BASKET)
            w.sow(d * 860 - o * 196, o, W.CLIMB)
    w.part = "frame"                                           # timbers from crown to crown, laced
    for a in range(12):
        for b in range(a):
            if D[a] @ D[b] < 0.4:
                continue
            m, across = W.unit(D[a] + D[b]), W.unit(D[a] - D[b])
            side = np.cross(across, m)
            x = np.linspace(-0.36, 0.36, 60)[:, None]
            for s in (-1, 1):
                w.rod((m * np.cos(x) + across * np.sin(x)) * 1098 + side * s * 31, 16, 16, 58, W.TEAMS[(a + b) % 3], normal=W.unit)
            for k in range(8):
                p = lambda e: (m * math.cos(e) + across * math.sin(e)) * 1098
                e0, e1 = -0.34 + 0.085 * k, -0.34 + 0.085 * (k + 1)
                s = 1 if k % 2 else -1
                p0, p1 = p(e0) + side * s * 22, p(e1) - side * s * 22
                w.rod([p0, p1], 9, 9, 48, W.BLUE, normal=W.unit)
    w.part = "floor"                                           # sound in stone: rings that rise and fall away from under each bell
    for x in W.fibonacci(1150):
        i = int(np.argmax(D @ x))
        a = math.acos(np.clip(D[i] @ x, -1, 1)) * 474
        o = W.unit(D[i] - x * (x @ D[i])) if a > 8 else W.tangent_pair(x)[0]
        wave = math.sin(a / 44 * math.pi)
        w.plate(x * (474 + 10 * math.cos(a / 44 * math.pi)), W.unit(x + o * 0.42 * wave), o, (42, 9, 42), W.BLUE if int(a / 44 + 0.5) % 2 == 0 else W.TEAMS[i % 3])
        if 120 < a < 150 and int(a * 7) % 5 == 0:
            w.sow(x * 482, x, (W.BED, W.LEDGE)[int(a) % 2])


def eye(at, to, fov=84):
    return {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


_a = D[2]
_b = D[int(np.argsort(-(D @ _a))[1])]
_s = np.cross(_a, W.unit(_b - _a * (_a @ _b)))
SHOTS = {
    "whole": {"azimuth": 24, "elevation": 22, "radius": 1010, "distance": 1.0, "centreOrigin": True, "fov": 48},
    "crown": eye(_a * 1168 + _s * 40, _a * 600 - _s * 20, 92),
    "under": eye(_a * 545 + _s * 60, _a * 1000 - _s * 60, 98),
    "between": eye(W.unit(_a + _b + 0.5 * _s) * 720, W.unit(_a - 0.3 * _b) * 800, 96),
}
PARTS = {"nucleus": "Batroost", "cytoplasm": ("Birdsong", "layers"), "sky": "Cavemouth"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 9, "cap": 12, "sites": W.WATER, "scale": 1.2},
    {"species": "CaveFlower", "element": "Space", "count": 9, "cap": 12, "sites": W.CLIMB, "scale": 0.8},
    {"species": "TubeWorm", "element": "Time", "count": 9, "cap": 12, "sites": W.BED, "scale": 0.9},
    {"species": "StarMoss", "element": "Mass", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 1.1},
    {"species": "GhostBells", "element": "Space", "count": 9, "cap": 12, "sites": W.BASKET, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flittermouse", "Charge"), ("Flittermouse", "Space"), ("Harvestman", "Time"), ("Wisp", "Mass"), ("Beetle", "Charge"))]
HIVES = []
