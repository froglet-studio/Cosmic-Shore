"""A garden hose thrown round the core in long loops, kinked in one place and split in another: the bulge behind the kink, and a fan of fine water standing out of the split with a rainbow of drops.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "whoturneditoff"
SEED = 2239
NAME = "Have You Turned It Off"
DESCRIPTION = "No. You are standing on it. The core has a hundred feet of hose round it and not one of those feet will lie flat, it remembers the hook that it lived on all winter and it wants to be that shape again. There is a bend that has folded up like a drinking straw, there, and behind that it is fat and cross and it is getting fatter. It has found somewhere else to come out. It is a very small hole. Fly through what is coming out of it, it goes right across the lawn and it has got all of the colours in it, and the children have come running, and the dog is biting it. At the other end of all this a man is looking down the nozzle with one eye. Have you turned it off? No. Hold on. I will just move my foot."
ORIGIN = {
    "maker": "two brothers in Amsterdam who had seen quite enough of fires",
    "today": "August, no wind, and there is a paddling pool",
    "needs": "one long round thing that will not lie down, and something inside it that wants to get out",
}
HOSE, STRIPE, WATER = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
A = W.unit([0.30, 0.86, 0.41])
U, V = W.tangent_pair(A)
rot = np.array([U, A, V])


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def path(s):
    """The hose, s from 0 to 1: loops that wander over a ball, in and out, never twice in the same place."""
    f = math.tau * 5.0 * s + 0.4
    lat = 0.95 * math.sin(math.tau * 3.0 * s * 1.03 + 0.8) * (0.75 + 0.25 * math.sin(9 * s))
    r = 760 + 235 * math.sin(math.tau * 7.0 * s + 1.1) * 0.75
    v = np.array([math.cos(f) * math.cos(lat), math.sin(lat), math.sin(f) * math.cos(lat)]) * r
    return v @ rot


KINK, SPLIT = 0.545, 0.50


def hose(w):
    N = 5200
    S = np.linspace(0, 1, N)
    P = np.array([path(s) for s in S])
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    step = 74.0
    n = int(L[-1] / step)
    q = np.interp(np.arange(n) * step, L, S)
    a = None
    ends = []
    for i in range(n - 1):
        s = q[i]
        p, nx = path(s), path(q[i + 1])
        g = W.unit(nx - p)
        a = W.tangent_pair(g)[0] if a is None else W.unit(a - g * float(a @ g))
        b = np.cross(g, a)
        r = 50.0
        flat = 1.0
        if s < KINK:
            r += 40 * math.exp(-((s - KINK + 0.018) / 0.022) ** 2)
        if abs(s - KINK) < 0.004:
            flat, r = 0.25, 62
        m = 6
        for j in range(m):
            h = math.tau * j / m
            d = a * math.cos(h) + b * math.sin(h) * flat
            o = W.unit(a * math.cos(h) * flat + b * math.sin(h))
            c = p + d * r
            if ok(c):
                w.part = "hose"
                w.plate(c, o, nx - p, (r * 1.02 * (flat if j in (0, 3) else 1), 7, step * 0.92), STRIPE if j in (1, 4) else W.BLUE if i % 9 == 0 else HOSE)
        ends.append((p, g, a, b))
    p, g, a, b = ends[-1]
    for i in range(6):                                                       # the nozzle, at the end, dripping
        for j in range(6):
            h = math.tau * j / 6
            d = a * math.cos(h) + b * math.sin(h)
            r = (74, 74, 58, 46, 40, 52)[i]
            c = p + g * (70 + 52 * i) + d * r
            if ok(c):
                w.part = "nozzle"
                w.plate(c, d, g, (r * 0.95, 18, 48), W.BLUE if i in (1, 5) else STRIPE)


def spray(w):
    """The water: a flat fan of fine jets out of the split, breaking into drops that lean over and come down."""
    rng = np.random.default_rng(SEED)
    p = path(SPLIT)
    g = W.unit(path(SPLIT + 0.001) - p)
    out = W.unit(p - g * float(p @ g))
    up = W.unit(UP - g * float(UP @ g)) if abs(float(UP @ g)) < 0.95 else out
    lead = W.unit(out * 0.35 + up)
    if float(lead @ p) < 0:
        lead = W.unit(lead + out * 1.2)
    for k in range(27):
        t0 = (k - 13) / 13
        d = W.unit(lead * math.cos(t0 * 1.15) + g * math.sin(t0 * 1.15))
        reach = rng.uniform(760, 1050)
        n = int(reach / 58)
        for i in range(n):
            t = (i + 0.7) * 58
            c = p + d * (t + 60) - UP * 0.00034 * t * t
            nx = d - UP * 0.00068 * t
            if t > 430:
                c = c + rng.normal(size=3) * (t - 430) * 0.045
            if ok(c):
                w.part = "jet" if t < 430 else "drop"
                w.plate(c, np.cross(nx, g) if t < 430 else rng.normal(size=3), nx, (15, 15, 52) if t < 430 else (28, 26, 36), W.BLUE if k % 4 == 0 else WATER)
    for i in range(170):                                                     # the grass has had enough: a puddle with rings in it
        f = i * 2.39996
        r = 47 * math.sqrt(i)
        c = np.array([r * math.cos(f), -860 + 0.0001 * r * r, r * math.sin(f)])
        if ok(c, 600):
            w.part = "puddle"
            w.plate(c, UP, c * [1, 0, 1] + [1, 0, 0], (68, 12, 68), W.BLUE if int(r / 95) % 2 else WATER)


def build(w):
    hose(w)
    spray(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "nozzle", "hose", "jet", "drop", "puddle")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


_p = path(SPLIT)
_s = W.unit(np.cross(UP, _p))
SHOTS = {
    "whole": eye(W.unit(_p * [1, 0.2, 1] + _s * 500) * 1120, [0, 0, 0], 114),
    "split": eye(W.unit(_p + _s * 620 + UP * 200) * 1110, _p + UP * 200, 100),
    "other": eye(-W.unit(_p * [1, 0.1, 1]) * 1110, [0, 0, 0], 112),
    "above": eye(UP * 1060 + _s * 260, [0, 0, 0], 112),
}
PARTS = {"nucleus": "Snakecharmer", "membrane": "Onlyashower", "cytoplasm": ("Bolt", "layers"), "sky": "Nursery"}
FLORA = [
    {"species": "Hibiscus", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Banksia", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hippo", "Mass", 2), ("Koi", "Space", 4), ("Starling", "Time", 4), ("Beetle", "Charge", 4))]
HIVES = []
