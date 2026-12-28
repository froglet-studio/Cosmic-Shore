"""Baobabs: trunks as wide as they are tall, each a cistern, with a crown that looks like roots.

Old ones go hollow and stay alive, so there is a room in every trunk with a door on two sides and a round window over
it. The crowns are leafless and flat. Between them the ground has dried into plates with the edges lifted.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "baobab"
SEED = 211
NAME = "Baobabs"
DESCRIPTION = "Twelve enormous bottle trees, every one of them hollow. Fly in at the door, circle the room, leave by the window and race out along a bough."
ORIGIN = {
    "maker": "living trees that swell with what they store and are eaten from inside without dying",
    "today": "a plant has no inside; Mass plants are armoured, and what grazers eat is always the outermost prism",
    "needs": "a plant that stores mass in its stem, swells with it, and can be entered and grazed from within",
}
TREES = T.spread(12, 81, jitter=0.25)


def tree(w, d, k, dom, rng):
    H = (330, 420, 280)[(k // 3) % 3] + 20 * math.sin(k)
    R = (112, 100, 120)[(k // 3) % 3]
    x, y = W.tangent_pair(d)
    face = k * 1.1
    lean = T.round_about(d, k * 2.0)
    p = lambda t: d * (T.FLOOR + 8 + H * t) + lean * 18 * math.sin(2 * t)
    girth = lambda t: R * (0.93 + 0.20 * math.sin(math.pi * min(1, 0.15 + 1.05 * t)) - 0.58 * max(0, (t - 0.72) / 0.28) ** 1.6 + 0.28 * math.exp(-t / 0.07))
    n = 20
    rows = int(H / 33)
    a = np.array([math.atan2(float(T.round_about(d, face + i * math.pi) @ y), float(T.round_about(d, face + i * math.pi) @ x)) for i in (0, 1)])

    def hole(t, q):
        z = H * t
        for i, c in enumerate(a):                                     # two doors with round heads, a window above the side
            off = abs((q - c + math.pi) % math.tau - math.pi) * girth(t)
            if off < 44 and z < 118 + math.sqrt(max(0, 44 ** 2 - off ** 2)):
                return 1
            off = abs((q - c - 1.45 + math.pi) % math.tau - math.pi) * girth(t)
            if math.hypot(off, z - H * 0.60) < 37:
                return 2
        return 0
    w.part = "trunk"
    for j in range(rows):
        t = (j + 0.5) / rows
        for i in range(n):
            q = (i + 0.5 * (j % 2)) * math.tau / n
            fold = 1 + 0.045 * math.sin(5 * q + k + 1.5 * t) + 0.02 * math.sin(11 * q)
            pt = lambda t, q: p(t) + (x * math.cos(q) + y * math.sin(q)) * girth(t) * fold
            if hole(t, q):
                continue
            c = pt(t, q)
            up = pt(t + 0.02, q) - pt(t - 0.02, q)
            near = any(hole(t + dt, q + dq) for dt, dq in ((0.5 / rows, 0), (-1.0 / rows, 0), (0, 0.32), (0, -0.32)))
            w.plate(c, W.unit(c - p(t)), up, (math.tau * girth(t) / n * 0.89, 8, H / rows * 0.92), W.BLUE if near else dom)
    w.part = "crown"                                                  # boughs that go out like roots
    top = p(1.0)
    m = 7
    for i in range(m):
        o = T.round_about(d, i * math.tau / m + k)
        s = np.cross(d, o)
        reach_ = 232 + 30 * math.sin(i * 2.1 + k)
        start = [top - d * 14 + o * (24 + 23 * z) + d * (17 * z - 1.1 * z * z) for z in range(4)]
        goals = [top + o * reach_ * r * math.cos(e) + s * reach_ * r * math.sin(e) + d * (58 + 66 * r + rng.uniform(-16, 16))
                 for r, e in zip(np.sqrt(rng.uniform(0.2, 1, 17)), rng.uniform(-0.45, 0.45, 17))]
        q = T.reach(rng, start, goals, 26, kill=0.95, hold=0.5, shy=0.8)
        w.part = "crown"
        T.limbs(w, q, lambda v: 5.0 + 5.2 * v ** 0.55, dom, flat=0.85, fill=0.92)
        w.part = "leaf"
        for c, (tip, v) in enumerate(T.ends(q)):
            for e in range(5):                                        # a hand of five
                f = W.unit(T.round_about(d, (e - 2) * 0.62 + math.atan2(float(v @ T.round_about(d, math.pi / 2)), float(v @ T.round_about(d, 0)))) + d * 0.22)
                w.plate(tip + f * 17, W.unit(d - f * 0.2), f, (9, 2.2, 25), W.BLUE if (c + e) % 7 == 0 else dom)
            if c % 5 == 0:                                            # fruit on a long string
                w.part = "fruit"
                w.plate(tip - d * 25, o, d, (2.6, 2.6, 40), dom)
                w.plate(tip - d * 59, o, d, (13, 13, 23), W.BLUE)
                w.part = "leaf"
        w.sow(top + o * reach_ * 0.62 + d * 150, d, W.LEDGE)
    w.part = "lamp"                                                   # what lives in the room
    for j in range(8):
        o = T.round_about(d, j * math.tau / 8)
        w.plate(p(0.80) + o * 34, W.unit(o - d * 0.6), W.unit(d + o * 0.6), (15, 4, 24), W.BLUE if j % 2 else dom)
    w.sow(d * (T.FLOOR + 6), d, W.CLIMB)
    for j in range(3):
        o = T.round_about(d, face + math.pi / 2 + j * 2.1)
        b = T.ground(d, o, R * 1.5 + 34, 2)
        w.sow(b, b, W.BED)
    w.part = "root"
    for j in range(10):
        o = T.round_about(d, j * math.tau / 10 + face + 0.31)
        if abs(math.sin(j * math.tau / 10 + 0.31)) < 0.36:
            continue
        w.rod([T.ground(d, W.unit(o + np.cross(d, o) * 0.2 * math.sin(4 * t + j)), R * 1.26 + 82 * t, 8 + 30 * (1 - t) ** 2) for t in np.linspace(0, 1, 5)], 19, 13, 22, dom, normal=W.unit, taper=lambda t: 1.2 - 0.8 * t)


def pan(w):
    """Ground that dried: five and six sided plates, edges curled up, a gap between each two."""
    w.part = "pan"
    cells = T.spread(230, 82, rounds=30, jitter=0.8)
    for k, d in enumerate(cells):
        if math.acos(min(1, float((TREES @ d).max()))) * T.FLOOR < 176:
            continue
        near = cells[np.argsort(-(cells @ d))[1:8]]
        for e in near:
            mid = W.unit(d + e)
            o = W.unit(mid - d * (mid @ d))
            half = math.acos(min(1, float(d @ e))) / 2 * T.FLOOR
            if half > 58:
                continue
            c = T.ground(d, o, half - 8, 26)
            w.plate(c, W.unit(d - o * 0.42), np.cross(d, o), (13, 4, half * 0.98), W.TEAMS[k % 3] if k % 4 else W.BLUE)
        if k % 6 == 0:
            w.sow(d * (T.FLOOR + 3), d, W.BASKET)


def build(w):
    for k, d in enumerate(TREES):
        tree(w, d, k, W.TEAMS[k % 3], w.rng)
    pan(w)


A = TREES[4]
FA = T.round_about(A, 4 * 1.1)
SA = T.round_about(A, 4 * 1.1 + 1.45)
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1130, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "door": {"pos": (A * 520 + FA * 330).tolist(), "target": (A * 540).tolist(), "fov": 84, "up": A.tolist()},
    "room": {"pos": (A * 500 - FA * 50 - SA * 30).tolist(), "target": (A * 640 + SA * 60 + FA * 30).tolist(), "fov": 100, "up": A.tolist()},
    "crown": {"pos": (A * 1040 + SA * 330).tolist(), "target": (A * 800).tolist(), "fov": 78, "up": A.tolist()},
}
PARTS = {"nucleus": "Behindtheears", "membrane": "Baobab", "cytoplasm": ("Upsidedownday", "pillars"), "sky": "Redwoods"}
FLORA = [
    {"species": "Lantern", "element": "Time", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 0.9},
    {"species": "RockJasmine", "element": "Time", "count": 16, "cap": 24, "sites": W.BED, "scale": 1.5},
    {"species": "Lotus", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Rosette", "element": "Space", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 1.3},
    {"species": "Spire", "element": "Time", "count": 8, "cap": 12, "sites": W.BASKET, "scale": 1.0},
    {"species": "Saxifrage", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("SugarGlider", "Time"), ("Swift", "Mass"), ("Silkmoth", "Time"), ("Gecko", "Charge"), ("Hornet", "Space"), ("Weaver", "Time"))]
HIVES = [("Bee Hive", "Time")]
