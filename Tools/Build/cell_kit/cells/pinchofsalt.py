"""One grain of salt, a second after it fell in the water.

Inside, nothing could be tidier: large, small, large, small, in rows, in all three directions, for ever. Outside is water, which has no manners at all.
It pulls at the corners, where an ion has the fewest neighbours to hold on to, gets one loose, and closes round it. The small ones are taken hydrogens
out, the large ones hydrogens in, because a drop of water has two ends and salt has two kinds. Nobody can say when it stops being a grain.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "pinchofsalt"
SEED = 971
NAME = "A Pinch of Salt"
DESCRIPTION = "One grain of salt in a glass of water. Inside, great balls stand in perfect rows with straight lanes between them in every direction. Outside, the water is pulling the corners off and carrying them away one by one. Fly the lanes, then follow what is leaving."
ORIGIN = {
    "maker": "brine left in the sun, one layer on another, until it was a cube",
    "today": "prisms can be taken from a cell, but they always go to whoever took them",
    "needs": "water that takes a prism off the edge of a thing and sets it down again somewhere else",
}
WATER, CHLORINE, SODIUM = W.TEAMS
STEP = 168.0


def grain():
    """Every place in the grain: (where, is it the large kind, how many of its six neighbours are left), corners eaten away in steps."""
    rng = np.random.default_rng(SEED)
    k = np.arange(-4, 5)
    keep = {}
    for a in k:
        for b in k:
            for c in k:
                p = np.array([a, b, c]) * STEP
                eaten = np.sort(np.abs([a, b, c]))
                if np.linalg.norm(p) < 486 or np.linalg.norm(p) > 1096:
                    continue
                if eaten.sum() + 1.5 * math.sin(a * 1.3 + b * 2.1 - c * 0.7) > 8.4:
                    continue
                if eaten[2] == 4 and rng.random() < 0.10 + 0.13 * eaten[1]:       # the outer floor comes up in patches
                    continue
                keep[(a, b, c)] = p
    out = []
    for (a, b, c), p in keep.items():
        n = sum(q in keep for q in ((a + 1, b, c), (a - 1, b, c), (a, b + 1, c), (a, b - 1, c), (a, b, c + 1), (a, b, c - 1)))
        out.append((p, (a + b + c) % 2 == 0, n))
    return out


GRAIN = grain()


def adrift():
    """The ones that have been got loose, out past the corners."""
    rng = np.random.default_rng(SEED + 1)
    held = np.array([p for p, _big, _n in GRAIN])
    out = []
    for d in W.fibonacci(900)[rng.permutation(900)]:
        p = d * (700 + 330 * rng.random())
        if np.linalg.norm(held - p, axis=1).min() < 235 or any(np.linalg.norm(p - q) < 300 for q, _b in out):
            continue
        out.append((p, len(out) % 2 == 0))
    return out


LOOSE = adrift()


def ball(w, p, r, n, dom):
    """Every ball of a kind is the same ball, turned the same way: that is what makes it a crystal."""
    for i, o in enumerate(W.fibonacci(n)):
        x, _y = W.tangent_pair(o)
        s = r * 3.15 / math.sqrt(n)
        w.plate(p + o * r * 0.93, o, x, (s, r * 0.12, s), W.BLUE if i % 10 == 4 else dom)


def water(w, p, g, k, out):
    """A bent molecule at p: a fat middle and two ears, the ears toward g or away from it."""
    x, y = W.tangent_pair(g)
    a = 2.39996 * k
    side = x * math.cos(a) + y * math.sin(a)
    face = np.cross(g, side)
    w.part = "water"
    for i in range(4):
        q = math.tau * i / 4 + 0.78
        o = side * math.cos(q) + g * math.sin(q)
        w.plate(p + o * 15, o, face, (21, 6, 34), WATER)
    for s in (-1, 1):
        ear = W.unit(g * (1 if out else -1) * 0.61 + side * s * 0.79)
        w.part = "ear"
        w.plate(p + ear * 38, face, ear, (17, 15, 24), W.BLUE if s > 0 and k % 3 == 0 else WATER)


def build(w):
    rng = w.rng
    for k, (p, big, n) in enumerate(GRAIN):
        w.part = "chlorine" if big else "sodium"
        ball(w, p, 52 if big else 33, 18 if big else 11, CHLORINE if big else SODIUM)
    w.part = "hold"                                                       # what holds the rows straight: one bar from each ball to the next
    at = {tuple(p.round(0)): big for p, big, _n in GRAIN}
    for p, big, _n in GRAIN:
        for g in np.eye(3):
            if tuple((p + g * STEP).round(0)) in at:
                a, b = (56, 37) if big else (37, 56)
                w.plate(p + g * (STEP + a - b) / 2, W.tangent_pair(g)[0], g, (11, 11, STEP - a - b), W.BLUE)
    for k, (p, big) in enumerate(LOOSE):
        w.part = "loose chlorine" if big else "loose sodium"
        ball(w, p, 52 if big else 33, 18 if big else 11, CHLORINE if big else SODIUM)
        for i, o in enumerate(W.fibonacci(8 if big else 6)):
            at = p + o * (122 if big else 98)
            if 470 < np.linalg.norm(at) < 1110:
                water(w, at, o, i + k, not big)
    held = np.array([p for p, _b, _n in GRAIN] + [p for p, _b in LOOSE])
    free = []
    for _ in range(9000):                                                 # the rest of the water, which has not found anything yet
        d = W.unit(rng.normal(size=3))
        p = d * (560 + 540 * rng.random() ** 0.7)
        if np.linalg.norm(held - p, axis=1).min() < 190 or any(np.linalg.norm(p - q) < 128 for q in free):
            continue
        free.append(p)
        if len(free) == 120:
            break
    for k, p in enumerate(free):
        water(w, p, W.unit(rng.normal(size=3)), k, True)
    edge = [(p, big) for p, big, n in GRAIN if n <= 4]
    for k in range(24):
        p, big = edge[(k * 7 + 3) % len(edge)]
        u = W.unit(p)
        w.sow(p + u * (62 if big else 44), u, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[k // 2 % 4])
    land.first(w, "ear", "water")
    room.open_starts(w)


def eye(p, q, fov=92, up=None):
    s = {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov}
    if up is not None:
        s["up"] = np.asarray(up, float).round(3).tolist()
    return s


_l = max(LOOSE, key=lambda q: np.linalg.norm(q[0]))[0]
SHOTS = {
    "whole": eye(np.array([-0.5, 0.5, 6.3]) * STEP, np.array([0.3, 0.1, 0.0]) * STEP, 98),
    "lane": eye(np.array([4.6, 2.5, 2.5]) * STEP, np.array([-3.0, 2.5, 2.5]) * STEP, 92),
    "corner": eye(np.array([4.6, 3.4, 4.2]) * STEP, np.array([1.5, 1.4, 1.5]) * STEP, 92),
    "leaving": eye(_l * 0.80 + W.tangent_pair(W.unit(_l))[0] * 230, _l, 90),
}
PARTS = {"nucleus": "Druse", "membrane": "Ripples", "cytoplasm": ("Drop", "even"), "sky": "Abyss"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GlowThreads", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Space", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spore", "Charge"), ("Wisp", "Space"), ("Glasscud", "Time"), ("Isopod", "Mass"), ("Plume", "Time"))]
HIVES = []
