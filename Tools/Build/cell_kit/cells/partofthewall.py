"""The skin of a squid from inside: bags of colour in three layers, each pulled flat by a ring of muscles or let go to a dot.

There is no paint in it that moves. A squid turns a colour by pulling, and stops being it by letting go, faster than you can blink.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import bend, limb

KEY = "partofthewall"
SEED = 1499
NAME = "I Was Never Here"
DESCRIPTION = "There is nobody here, only a wall. Look at it again. Every spot on it is a little bag of colour with twenty ropes tied to its edge. Pull the ropes and the bag opens as wide as a plate. Let go and it is a dot. Three colours of bag, one behind another, and someone who can pull any rope they like in a tenth of a second, and that is how you get to be a wall. It cannot see colour, by the way. Nobody knows how it does it. Go in through the gap and fly along the line where the wide ones turn into dots, which is where it is thinking."
ORIGIN = {
    "maker": "a squid that would rather not be noticed",
    "today": "one wave of colour has got half way across, and stopped",
    "needs": "a wall that copies what passes in front of it",
}
BLUE_BAG, RED_BAG, YELLOW_BAG = W.TEAMS
UP = W.unit([0.06, 1.0, 0.10])
Z = np.array([0.0, 0.0, 1.0])
Z = W.unit(Z - UP * float(Z @ UP))
X = np.cross(UP, Z)
FRONT = W.unit(Z + X * 0.2)


def wide(d, k):
    """How far open a bag is, from none to one: bands of a wave, a different one for each colour."""
    s = float(d @ W.unit(X + UP * 0.45)) * 3.1 + 0.5 * math.sin(3 * float(d @ UP)) + (0.0, 2.1, 4.2)[k]
    return max(0.0, min(1.0, 0.5 + 0.95 * math.sin(s)))


def bag(w, c, n, R, f, dom, spin):
    """One bag: a disc in two rows with a pale rim, and the ropes that hold it open."""
    u, v = W.tangent_pair(n)
    r = R * (0.20 + 0.50 * f)

    def out(a):
        return u * math.cos(a) + v * math.sin(a)

    if f > 0.35:
        for lo, hi, m in ((0.0, 0.40, 1), (0.42, 0.98, 9)):
            for j in range(m):
                a = spin + math.tau * j / m
                w.part = "bag"
                if m == 1:
                    w.plate(c, n, out(spin), (r * 0.62, 17, r * 0.62), W.BLUE)
                else:
                    o = out(a)
                    w.plate(c + o * r * (lo + hi) / 2, n, o, (math.tau * r * (lo + hi) / 2 / m * 0.92, 17, r * (hi - lo) * 0.96), dom)
    else:
        w.part = "dot"
        w.plate(c, n, out(spin), (r * 1.15, r * 0.9, r * 1.15), dom)
    m = 9
    for j in range(m):                                                       # the ropes
        o = out(spin + math.tau * (j + 0.5) / m)
        a, b = r * 1.12, R * 1.0
        if b - a > 14:
            w.part = "rope"
            w.plate(c + o * (a + b) / 2, n, o, (9 + 7 * f, 9, b - a), dom)


def build(w):
    for k, (rad, n, R, dom) in enumerate(((1050, 118, 168, BLUE_BAG), (850, 76, 164, RED_BAG), (650, 44, 158, YELLOW_BAG))):
        for i, d in enumerate(W.fibonacci(n)):
            if d @ FRONT > (0.74, 0.60, 0.40)[k]:
                continue
            f = wide(d, k)
            if k == 2 and f < 0.2:                                           # leave some of the inner layer out, to see past it
                continue
            bag(w, d * rad, -d, R, f, dom, i * 0.7)
    u, v = W.tangent_pair(FRONT)
    for k, (rad, b) in enumerate(((1070, 0.66), (870, 0.86), (680, 1.12))):  # the cut edge of the three layers, held in a hem
        P = []
        for t in np.linspace(0, math.tau, 80):
            q = b + 0.05 * math.sin(6 * t + k)
            P.append((FRONT * math.cos(q) + (u * math.cos(t) + v * math.sin(t)) * math.sin(q)) * rad)
        limb(w, P, (24, 24), 5, 44, 11, "hem", W.BLUE, band=0)
    for k in range(5):                                                       # the nerve that pulls the ropes, branching from behind the core
        a = math.tau * k / 5
        o = u * math.cos(a) + v * math.sin(a)
        P = bend([-FRONT * 470 + o * 90, -FRONT * 560 + o * 420, -FRONT * 330 + o * 690, FRONT * 60 + o * 740])
        limb(w, P, (30, 24, 17, 12), 5, 44, 11, "nerve", W.BLUE, band=0)
    rng = np.random.default_rng(SEED)
    e = setting.Empty(w, FRONT, 300)
    for j, p in enumerate(e.places(40, 36, 110, low=480)):                   # the small mirrors that lie under it all
        d = W.unit(p + rng.normal(size=3) * 160)
        w.part = "mirror"
        for q in (-1, 0, 1):
            w.plate(p + d * 22 * q, d, W.tangent_pair(d)[0], (50, 8, 34), W.BLUE)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 940), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "bag", "dot", "hem", "nerve", "rope")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(FRONT * 1130, UP * 0, 114),
    "between": eye(X * 940 + UP * 60 + Z * 160, -Z * 900 + UP * 60, 100),
    "wave": eye(FRONT * 640 - X * 420 - UP * 200, -X * 560 - Z * 700 + UP * 220, 100),
    "back": eye(-Z * 560 - UP * 620, UP * 760 + X * 300, 104),
}
PARTS = {"nucleus": "Lefthandsideup", "membrane": "Krakenattack", "cytoplasm": ("Inkcloud", "streams"), "sky": "Notbythehair"}
FLORA = [
    {"species": "SeaPen", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Elkhorn", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Squid", "Time", 3), ("Chameleon", "Charge", 2), ("Cuttlefish", "Mass", 3), ("Pike", "Space", 2))]
HIVES = []
