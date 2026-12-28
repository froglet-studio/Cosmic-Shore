"""A dish that was left by a window for the whole of August.

A speck of mould came in and grew. It is all brushes: stalks that fork into fingers, and every finger lets go of a string of spores. Round it is a ring where
nothing else will live, and beyond the ring are the germs the dish was meant for. The man who came home to it looked twice before he washed it up.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "holiday"
SEED = 953
NAME = "Back from Holiday"
DESCRIPTION = "A dish left out all summer. Mould has grown over the core in brushes, each letting go of strings of spores, and germs are massed along the wall. Between them is a ring where nothing dares to grow. Race round it, or dive in among the brushes."
ORIGIN = {
    "maker": "a speck of dust through an open window, and nobody there to clean up",
    "today": "plants and creatures share a cell, and only teeth keep them apart",
    "needs": "a plant that clears the ground round itself, so its rivals wither at a line nobody drew",
}
SPORE, STALK, GERM = W.TEAMS


def brushes():
    rng = np.random.default_rng(SEED)
    out = []
    for k, d in enumerate(W.fibonacci(42)):
        x, y = W.tangent_pair(d)
        a = 2.39996 * k
        out.append((d, x * math.cos(a) + y * math.sin(a), 0.80 + 0.32 * rng.random()))
    return out


BRUSHES = brushes()


def tube(w, a, b, r0, r1, sides, dom, course=46, spin=0.0):
    g = b - a
    n = max(1, round(np.linalg.norm(g) / course))
    x, y = W.tangent_pair(W.unit(g))
    for j in range(n):
        s, t = j / n, (j + 1) / n
        for i in range(sides):
            q = math.tau * i / sides + spin
            o = x * math.cos(q) + y * math.sin(q)
            lo, hi = a + g * s + o * (r0 + (r1 - r0) * s), a + g * t + o * (r0 + (r1 - r0) * t)
            wide = math.tau * (r0 + (r1 - r0) * (s + t) / 2) / sides * 0.94
            w.plate((lo + hi) / 2, o, hi - lo, (wide, 5, np.linalg.norm(hi - lo) * 0.94), W.BLUE if j == n - 1 and i % 2 == 0 and n > 2 else dom)


def spore(w, p, g, r, k):
    """A spore: three bowed plates round nothing."""
    x, y = W.tangent_pair(g)
    for i in range(3):
        q = math.tau * i / 3 + k
        o = x * math.cos(q) + y * math.sin(q)
        w.plate(p + o * r * 0.56, o, g, (r * 1.50, r * 0.42, r * 1.36), SPORE)


def brush(w, d, t, size, k):
    """A stalk, three arms, a cluster of flasks on each, and a string of spores from every flask, the oldest and largest at the far end."""
    n = np.cross(d, t)
    foot, fork = d * 426, d * (426 + 128 * size) + t * 16
    w.part = "stalk"
    tube(w, foot, fork, 25, 17, 6, STALK, spin=k)
    for i in range(3):
        a = math.tau * i / 3 + 0.7 * k
        o = t * math.cos(a) + n * math.sin(a)
        elbow = fork + d * 58 * size + o * 40
        w.part = "arm"
        tube(w, fork + d * 8 + o * 9, elbow, 11, 14, 4, STALK)
        for j in range(2):
            b = a + (j - 0.5) * 1.05
            q = t * math.cos(b) + n * math.sin(b)
            g = W.unit(d + q * 0.36)
            tip = elbow + g * 50 + q * 15
            w.part = "flask"
            tube(w, elbow + g * 9 + q * 13, tip, 13, 6, 4, STALK, course=60)
            w.part = "spore"
            p, r = tip + g * 16, 12.0
            for m in range(5):
                spore(w, p, g, r, m + k)
                g = W.unit(g + q * 0.10 * math.sin(m + k) + d * 0.05)
                p = p + g * r * 2.28
                r *= 1.10


def germ(w, p, r, k, whole=1.0):
    """A round germ: a ball of plates, or what is left of one."""
    for i, o in enumerate(W.fibonacci(12)):
        if (i * 7 + k) % 12 >= 12 * whole:
            continue
        x, _y = W.tangent_pair(o)
        w.plate(p + o * r * 0.90, o, x, (r * 0.86, r * 0.20, r * 0.86), W.BLUE if (i + k) % 11 == 0 else GERM)


def build(w):
    rng = w.rng
    for k, (d, t, size) in enumerate(BRUSHES):
        brush(w, d, t, size, k)
    w.part = "felt"                                                       # the threads the brushes stand on
    for k in range(46):
        d = W.unit(rng.normal(size=3))
        g = W.tangent_pair(d)[0] * math.cos(k) + W.tangent_pair(d)[1] * math.sin(k)
        pts = []
        for _ in range(12):
            pts.append(d * (429 + 5 * math.sin(k)))
            d = W.unit(d + g * 0.075)
            g = W.unit(g - d * (g @ d) + np.cross(d, g) * rng.normal() * 0.35)
        w.rod(pts, 13, 9, 34, STALK, normal=W.unit)
    for k, d in enumerate(W.fibonacci(38)):                               # the germs, in bunches like grapes, because they never part all the way
        d = W.unit(d + 0.10 * rng.normal(size=3))
        x, y = W.tangent_pair(d)
        n = (9, 6, 11, 7, 5)[k % 5]
        for i in range(n):
            a, q = 2.39996 * i + k, 56 * math.sqrt(i + 0.3)
            r = 34 + 5 * math.sin(i * 1.7 + k)
            w.part = "germ"
            germ(w, d * (1118 - 17 * ((i * 5 + k) % 3) + 6 * math.sin(i)) + (x * math.cos(a) + y * math.sin(a)) * q, r, i + k)
        w.part = "ghost"                                                  # and the ones that came too near
        if k % 2 == 0:
            germ(w, d * (985 + 25 * math.sin(k)) + x * 60 * math.cos(k), 38, k, 0.45)
    for k in range(24):
        d, t, _s = BRUSHES[(k * 5 + 2) % len(BRUSHES)]
        g = W.unit(d + t * 0.22)
        w.sow(g * 440, g, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[k // 2 % 4])
    land.first(w, "spore", "flask", "arm", "germ")
    room.open_starts(w)


def eye(p, q, fov=92, up=None):
    s = {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov}
    if up is not None:
        s["up"] = np.asarray(up, float).round(3).tolist()
    return s


_D, _T, _S = BRUSHES[20]
_N = np.cross(_D, _T)
SHOTS = {
    "whole": eye(W.unit(_D + _T * 0.4) * 1040, np.zeros(3), 100, _N),
    "ring": eye(_D * 915, W.unit(_D + _N * 0.9) * 850, 100, _D),
    "brush": eye(_D * 760 + _T * 250, _D * 660, 84, _D),
    "among": eye(W.unit(_D + _T * 0.24) * 560, W.unit(_D - _N * 0.7) * 620, 104, _D),
    "germs": eye(W.unit(W.fibonacci(38)[22] + _T * 0.42) * 880, W.fibonacci(38)[22] * 1080, 96, _N),
}
PARTS = {"nucleus": "Allofthem", "membrane": "Cleanover", "cytoplasm": ("Teatime", "even"), "sky": "Straightthrough"}
FLORA = [
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "RockTripe", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "GlowThreads", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Space", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Phage", "Mass"), ("Silverfish", "Space"), ("Earwig", "Time"), ("Mote", "Charge"))]
HIVES = []
