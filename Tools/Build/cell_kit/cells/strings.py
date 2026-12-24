"""Towers with no walls, only strings. Each string is straight, but so many cross at a slant that together they draw a
waisted hall, wide at both ends and narrow in the middle.
"""
import math

import numpy as np

import world as W

KEY = "strings"
SEED = 223
NAME = "String Halls"
DESCRIPTION = "Twelve waisted halls whose walls are nothing but stretched strings. Dive in at a wide mouth, slip through the narrow waist, and open out again over the core. Every curve you see is made of straight lines."
ORIGIN = {
    "maker": "strung by spiders that walked round two hoops and always tied off a third of a turn further on",
    "today": "Weavers and the orb webs spin flat webs; nothing in the game spins between two hoops",
    "needs": "a spider that carries one thread from hoop to hoop as it walks",
}
D = np.array([W.unit(np.array(v, float)) for a in (1, -1) for b in (1, -1) for v in
              ((0, a, b * 1.618034), (a, b * 1.618034, 0), (b * 1.618034, 0, a))]) @ W.frame([0.24, 0.6, 0.76]).T
LOW, HIGH, MANY, TWIST = 524.0, 1066.0, 22, 2.05


def build(w):
    for i, d in enumerate(D):
        near = D[np.argsort(-(D @ d))[1]]
        u = W.unit(near - d * (near @ d))
        v = np.cross(d, u)
        one, two = W.TEAMS[i % 3], W.TEAMS[(i + 1) % 3]
        r0, r1 = 226.0, 352.0
        ring = lambda f: u * math.cos(f) + v * math.sin(f)
        w.part = "string"
        for s, colour, lift in ((1, one, 12.0), (-1, two, -12.0)):
            for q in range(MANY):
                f = math.tau * (q + (0.25 if s > 0 else 0.75)) / MANY
                a = d * LOW + ring(f) * (r0 + lift)
                b = d * HIGH + ring(f + s * TWIST) * (r1 + lift)
                n = W.unit(ring(f + s * TWIST / 2))
                w.rod([a, b], 12, 8, 52, W.BLUE if q % 11 == 0 else colour, normal=n, fill=0.92)
        w.part = "hoop"
        for h, r, n, c in ((LOW - 9, r0, 28, W.BLUE), (HIGH + 9, r1, 42, W.BLUE), (HIGH - 9, r1 + 24, 42, one)):
            w.ring(d * h, d, r, 22, 14, n, c)
        waist = min(range(100), key=lambda k: np.linalg.norm(ring(0) * r0 * (1 - k / 99) + ring(TWIST) * r1 * k / 99))
        t = waist / 99
        rad = np.linalg.norm(ring(0) * r0 * (1 - t) + ring(TWIST) * r1 * t)
        h = LOW + (HIGH - LOW) * t
        w.ring(d * h, d, rad + 24, 16, 26, round(math.tau * (rad + 24) / 44), W.BLUE)
        w.part = "bead"                                        # a string of beads down the middle, and bells on the big hoop
        for k in range(6):
            f = math.tau * k / 6
            c = d * (HIGH - 46) + ring(f) * (r1 - 8)
            for m in range(4):
                w.plate(c - d * m * 27 - ring(f) * m * 9, ring(f), d, (20 - 3 * m, 20 - 3 * m, 20), (two, W.BLUE)[m % 2])
            if k % 2 == 0:
                w.sow(d * (HIGH + 22) + ring(f) * r1, d, (W.CLIMB, W.BASKET)[k // 2 % 2])
        w.sow(d * (LOW - 24) + ring(0.5) * r0, -d, W.WATER)
    w.part = "drum"                                            # the ground is drum skins laced to one another
    for x in W.fibonacci(900):
        dots = D @ x
        i = int(np.argmax(dots))
        a = math.acos(np.clip(dots[i], -1, 1)) * 474
        o = W.unit(D[i] - x * (x @ D[i])) if a > 8 else W.tangent_pair(x)[0]
        band = int(a // 47)
        w.plate(x * (470 + (8 if band == 3 else 0)), x, o, (44, 9, 44), W.BLUE if band == 3 else W.TEAMS[(i + band) % 3])
        if band == 1 and int(a * 5) % 3 == 0:
            w.sow(x * 478, x, (W.BED, W.LEDGE)[int(a) % 2])


def eye(at, to, fov=84):
    return {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


_a = D[2]
_b = D[int(np.argsort(-(D @ _a))[1])]
_s = np.cross(_a, W.unit(_b - _a * (_a @ _b)))
SHOTS = {
    "whole": {"azimuth": -85, "elevation": 17, "radius": 1010, "distance": 1.0, "centreOrigin": True, "fov": 48},
    "mouth": eye(_a * 1120 + _s * 110, _a * 560 - _s * 20, 92),
    "waist": eye(_a * 610 - _s * 70, _a * 1000 + _s * 60, 98),
    "between": eye(W.unit(_a + _b + 0.6 * _s) * 800, W.unit(_a - 0.2 * _b) * 760, 96),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Pappus", "layers"), "sky": "Nursery"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 9, "cap": 12, "sites": W.WATER, "scale": 1.0},
    {"species": "CaveFlower", "element": "Space", "count": 9, "cap": 12, "sites": W.CLIMB, "scale": 0.8},
    {"species": "TubeWorm", "element": "Time", "count": 9, "cap": 12, "sites": W.BED, "scale": 0.9},
    {"species": "StarMoss", "element": "Mass", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 1.1},
    {"species": "GhostBells", "element": "Space", "count": 7, "cap": 9, "sites": W.BASKET, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Harvestman", "Space"), ("Harvestman", "Charge"), ("Flittermouse", "Time"), ("Wisp", "Mass"), ("Beetle", "Space"))]
HIVES = []
