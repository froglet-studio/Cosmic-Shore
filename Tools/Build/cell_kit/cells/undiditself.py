"""A knot tied in moving water: one long thin whirl of spinning water tied in a trefoil round the core, drawn as the threads that wind round it; at one crossing it has touched itself and is letting go, and beside it, smaller and fading, are the two plain rings it is going to be.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "undiditself"
SEED = 2617
NAME = "It Undid Itself"
DESCRIPTION = "You can blow a ring of smoke. Anybody can. Two people in Chicago wanted to know if you could blow a knot, and it took them years, and a lot of little plastic wings, and a very big tank. This is the knot. It is only water, going round and round a line that is not there, and the line goes over and under itself three times and joins up with its own tail. You cannot undo a knot like that in a piece of string without scissors. Fly round it. Go right round, out of one colour and into the next, until you are back. Now look where two bits of it have come close, over there, where it is bright. They have touched. The ends are changing partners. In a moment there will be two plain rings, wobbling, going off in different directions, and nobody will have pulled anything. Earphones only know how to do it the other way."
ORIGIN = {
    "maker": "a wing the shape of a knot, pulled out from under some water very fast",
    "today": "the third second, and it does not have a fourth",
    "needs": "a big tank, a lot of small bubbles, and no string",
}
FIRST, SECOND, THIRD = (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2])
UP = np.array([0.0, 1.0, 0.0])


def knot(t):
    """The line in the middle of the whirl: a trefoil, laid round the core and bulging where it crosses."""
    a = math.tau * t
    r = 720 + 185 * math.cos(3 * a)
    return np.array([r * math.cos(2 * a), r * math.sin(2 * a), 265 * math.sin(3 * a)])


def frames(P, closed=True):
    n = len(P)
    G = [W.unit(P[(i + 1) % n if closed else min(n - 1, i + 1)] - P[(i - 1) % n if closed else max(0, i - 1)]) for i in range(n)]
    x = W.tangent_pair(G[0])[0]
    X = []
    for g in G:
        x = W.unit(x - g * (x @ g))
        X.append(x)
    if closed:                                                               # take up the twist that is left over, a little at each step
        y = np.cross(G[0], X[0])
        off = math.atan2(X[-1] @ y, X[-1] @ X[0])
        X = [X[i] * math.cos(-off * i / n) + np.cross(G[i], X[i]) * math.sin(-off * i / n) for i in range(n)]
    return G, X


def whirl(w, P, r, threads, turns, wide, cols, part, thin=lambda i: 1.0):
    """Threads of water that wind round a closed line, with a pale string of bubbles where the line would be."""
    n = len(P)
    G, X = frames(P)
    for k in range(threads):
        pts = []
        for i in range(n):
            f = math.tau * (k / threads + turns * i / n)
            y = np.cross(G[i], X[i])
            pts.append(P[i] + (X[i] * math.cos(f) + y * math.sin(f)) * r * thin(i))
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            c = (a + b) / 2
            if not 440 < np.linalg.norm(c) < 1135:
                continue
            w.part = part
            col = cols[(i * 3 // n) % len(cols)]
            w.plate(c, c - (P[i] + P[(i + 1) % n]) / 2, b - a, (wide * thin(i), 11, np.linalg.norm(b - a) * 0.95), W.BLUE if (i + k * 9) % 23 == 0 else col)
    for i in range(0, n, 2):
        w.part = "bubbles"
        s = 12 + 7 * (i % 4 == 0)
        w.plate(P[i], X[i], G[i], (s, s, s), W.BLUE)


def touching(w):
    """Where it has touched: a sheet stretched thin between two strands, and sparks of water thrown out sideways."""
    c = (knot(1 / 12) + knot(1 / 12 + 0.5)) / 2
    best = min(((np.linalg.norm(knot(s) - knot(t)), s, t) for s in np.linspace(0, 1, 90) for t in np.linspace(0, 1, 90) if 0.2 < abs(s - t) < 0.8), key=lambda b: b[0])
    p, q = knot(best[1]), knot(best[2])
    c, d = (p + q) / 2, W.unit(q - p)
    o = W.unit(c)
    o = W.unit(o - d * (o @ d))
    s = np.cross(d, o)
    for i in range(-3, 4):
        for j in range(-2, 3):
            m = c + d * i * 36 + s * j * (15 + 5 * i * i) + o * 5 * j * j
            if np.linalg.norm(m) > 450:
                w.part = "bridge"
                w.plate(m, o, d, (12 + 4 * abs(i), 10, 33), W.BLUE)
    for k, v in enumerate(W.fibonacci(44)):
        if abs(v @ d) < 0.45:
            for t in range(3):
                m = c + v * (96 + 46 * t + 26 * math.sin(k * 2.1))
                if 440 < np.linalg.norm(m) < 1130:
                    w.part = "splash"
                    w.plate(m, W.tangent_pair(v)[0], v, (14 - 3 * t, 14 - 3 * t, 37), THIRD if t < 2 else W.BLUE)


def after(w):
    """The two rings it is going to be, wobbling, on their way out."""
    for c, n, r, col, ph in ((np.array([-700.0, -640.0, -260.0]), W.unit([-0.5, -0.4, -0.8]), 150, SECOND, 0.0), (np.array([720.0, 610.0, -290.0]), W.unit([0.6, 0.35, -0.75]), 165, FIRST, 1.0)):
        x, y = W.tangent_pair(n)
        P = np.array([c + (x * math.cos(a) + y * math.sin(a)) * r * (1 + 0.10 * math.cos(3 * a + ph)) + n * 26 * math.sin(3 * a + ph) for a in np.linspace(0, math.tau, 26, endpoint=False)])
        whirl(w, P, 36, 5, 5, 19, (col,), "ring")
        for k in range(3):                                                   # the way they are going
            for j in range(12):
                a = math.tau * j / 12
                p = c - n * (90 + 48 * k) + (x * math.cos(a) + y * math.sin(a)) * (r * 0.62 + 24 * k)
                if 450 < np.linalg.norm(p) < 1130 and (j + k) % 3:
                    w.part = "wake"
                    w.plate(p, x, n, (8, 8, 30), W.BLUE)


def build(w):
    P = np.array([knot(t) for t in np.linspace(0, 1, 168, endpoint=False)])
    touching(w)
    whirl(w, P, 62, 5, 26, 22, (FIRST, SECOND, THIRD), "whirl")
    outer = np.array([knot(t) for t in np.linspace(0, 1, 210, endpoint=False)])
    whirl(w, outer, 122, 4, 16, 13, (FIRST, SECOND, THIRD), "outer water", lambda i: 1 + 0.16 * math.sin(i * 0.21))
    after(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1000), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "whirl", "ring", "outer water", "bridge", "bubbles", "splash", "wake")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 90, -1150], [0, 0, 0], 104),
    "touch": eye([-260, 380, -900], [120, 380, -60], 92),
    "side": eye([-1040, 300, -260], [0, 0, 0], 96),
    "ring": eye([-420, -420, -920], [-700, -640, -260], 84),
}
PARTS = {"nucleus": "Hydrant", "membrane": "Galleon", "cytoplasm": ("Studio", "funnel"), "sky": "Yarnballs"}
FLORA = [
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Time", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Koi", "Space", 5), ("Tern", "Time", 3), ("Crab", "Mass", 3), ("Firefly", "Charge", 5))]
HIVES = []
