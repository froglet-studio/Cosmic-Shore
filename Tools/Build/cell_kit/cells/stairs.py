"""Twelve round towers, hollow all the way down, each with two stairs winding up its wall that never meet. Bridges cross
from tower to tower half way up.
"""
import math

import numpy as np

import world as W

KEY = "stairs"
SEED = 229
NAME = "Winding Stairs"
DESCRIPTION = "Twelve hollow towers, each with two stairs winding up the wall that never meet. Drop down the well between the rails, slip out at an arch, and cross a bridge to the next."
ORIGIN = {
    "maker": "cut by borers that climb as they eat, two to a tower, each keeping to its own side",
    "today": "Beetles and Rootvoles bore straight; nothing in the game winds as it climbs",
    "needs": "a borer that keeps one wing to the wall",
}
D = np.array([W.unit(np.array(v, float)) for a in (1, -1) for b in (1, -1) for v in
              ((0, a, b * 1.618034), (a, b * 1.618034, 0), (b * 1.618034, 0, a))]) @ W.frame([0.62, 0.2, 0.76]).T
LOW, HIGH, TURNS, STEPS = 520.0, 1084.0, 1.5, 46


def wide(h):
    return 196 + 60 * (h - LOW) / (HIGH - LOW)


def build(w):
    rows = 13
    tall = (HIGH - LOW) / rows
    for i, d in enumerate(D):
        near = D[np.argsort(-(D @ d))[1]]
        u = W.unit(near - d * (near @ d))
        v = np.cross(d, u)
        wall, one, two = W.TEAMS[i % 3], W.TEAMS[(i + 1) % 3], W.TEAMS[(i + 2) % 3]
        o = lambda f: u * math.cos(f) + v * math.sin(f)
        t = lambda f: -u * math.sin(f) + v * math.cos(f)
        w.part = "wall"
        for k in range(rows):
            h = LOW + (k + 0.5) * tall
            r = wide(h)
            many = 24
            for q in range(many):
                f = math.tau * (q + 0.5 * (k % 2)) / many
                door = k in (6, 7) and abs((f / (math.tau / 5) + 0.5) % 1 - 0.5) < 0.17      # doors to the five bridges
                turn = (f - math.tau * TURNS * (k + 0.5) / rows) % math.pi
                window = k % 3 == 1 and 1.2 < turn < 1.75
                if door or window:
                    continue
                w.plate(d * h + o(f) * r, W.unit(o(f) - d * 0.1), d, (math.tau * r / many * 0.92, 11, tall * 0.9), wall)
        for s in range(2):
            w.part = "step"
            for k in range(STEPS):
                z = (k + 0.5) / STEPS
                f = math.tau * TURNS * z + math.pi * s
                h = LOW + 8 + (HIGH - LOW - 24) * z
                r = wide(h) - 42
                w.plate(d * h + o(f) * r, d, o(f), (math.tau * TURNS * r / STEPS * 0.9, 9, 64), (one, two)[s])
                w.part = "rail"
                if k % 2 == 0:
                    w.plate(d * (h + 26) + o(f) * (r - 28), o(f), d, (7, 7, 38), W.BLUE)
                w.part = "step"
            w.part = "rail"
            z = np.linspace(0.01, 0.99, 240)
            f = math.tau * TURNS * z + math.pi * s
            h = LOW + 8 + (HIGH - LOW - 24) * z
            r = wide(h) - 70
            w.rod(d * (h + 50)[:, None] + (u * np.cos(f)[:, None] + v * np.sin(f)[:, None]) * r[:, None], 9, 12, 46, W.BLUE, normal=d)
        w.part = "crown"
        for q in range(20):                                    # a notched crown round the mouth
            f = math.tau * q / 20
            w.plate(d * (HIGH + (18 if q % 2 else 4)) + o(f) * wide(HIGH), o(f), d, (math.tau * wide(HIGH) / 20 * 0.86, 20, 44 if q % 2 else 18), W.BLUE if q % 2 else one)
        w.ring(d * (LOW - 6), d, wide(LOW) + 6, 20, 16, 28, W.BLUE)
        for q in range(4):
            f = math.tau * q / 4 + 0.4
            w.sow(d * (LOW + 90 + 110 * q) + o(f) * (wide(LOW + 90 + 110 * q) - 8), -o(f), (W.CLIMB, W.BASKET)[q % 2])
    w.part = "bridge"
    deck = LOW + 7 * tall - 26
    for a in range(12):
        for b in range(a):
            if D[a] @ D[b] < 0.4:
                continue
            m, across = W.unit(D[a] + D[b]), W.unit(D[a] - D[b])
            side = np.cross(across, m)
            reach = math.acos(np.clip(D[a] @ D[b], -1, 1)) / 2 - math.atan2(wide(deck) + 4, deck)
            n = 7
            for q in range(n):
                e = (2 * (q + 0.5) / n - 1) * reach
                p = m * math.cos(e) + across * math.sin(e)
                go = across * math.cos(e) - m * math.sin(e)
                rise = 26 * math.cos(e / reach * math.pi / 2)
                long = 2 * reach * deck / n
                w.plate(p * (deck + rise), p, go, (58, 11, long * 0.9), W.TEAMS[(a + b) % 3])
                for s in (-1, 1):
                    w.plate(p * (deck + rise + 24) + side * s * 34, side, go, (7, 9, long * 0.86), W.BLUE)
                w.plate(p * (deck - 26 + 34 * math.cos(e / reach * math.pi / 2) - 12), p, go, (30, 12, long * 0.86), W.TEAMS[(a + b + 1) % 3])
    w.part = "floor"                                           # courtyards: flagstones in fans, ringed under every tower
    for x in W.fibonacci(950):
        dots = D @ x
        i = int(np.argmax(dots))
        a = math.acos(np.clip(dots[i], -1, 1)) * 470
        o_ = W.unit(D[i] - x * (x @ D[i])) if a > 8 else W.tangent_pair(x)[0]
        band = int(a // 44)
        w.plate(x * 468, x, o_, (43, 10, 43), W.BLUE if band == 4 else W.TEAMS[(i + (band % 2) + 1) % 3])
        if band == 5 and int(a * 9) % 3 == 0:
            w.sow(x * 476, x, (W.BED, W.LEDGE)[int(a) % 2])


def eye(at, to, fov=84):
    return {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


_a = D[2]
_b = D[int(np.argsort(-(D @ _a))[1])]
_m = W.unit(_a + _b)
_s = np.cross(_a, W.unit(_b - _a * (_a @ _b)))
SHOTS = {
    "whole": {"azimuth": 24, "elevation": 22, "radius": 1010, "distance": 1.0, "centreOrigin": True, "fov": 48},
    "well": eye(_a * 1130 + _s * 40, _a * 500 - _s * 20, 92),
    "climb": eye(_a * 560 - _s * 40, _a * 1050 + _s * 60, 98),
    "bridge": eye(_m * 900 + _s * 170, _m * 770 - _s * 120, 96),
}
PARTS = {"nucleus": "Helterskelter", "cytoplasm": ("Topofthestairs", "streams"), "sky": "Nave"}
FLORA = [
    {"species": "CaveFlower", "element": "Space", "count": 9, "cap": 12, "sites": W.CLIMB, "scale": 0.6},
    {"species": "GhostBells", "element": "Space", "count": 9, "cap": 12, "sites": W.BASKET, "scale": 0.6},
    {"species": "TubeWorm", "element": "Time", "count": 9, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "StarMoss", "element": "Mass", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flittermouse", "Mass"), ("Flittermouse", "Space"), ("WhipSpider", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"))]
HIVES = []
