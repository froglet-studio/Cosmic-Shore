"""Soap at work: a ball of grease with the core in it, and several hundred small swimmers with their tails in the grease and their heads in the water.

One end of each loves water and the other cannot bear it. The only way to please both ends is to stand round something greasy, facing out.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import limb

KEY = "bothears"
SEED = 1459
NAME = "And Behind Your Ears"
DESCRIPTION = "Why you have been told to use soap. Water will not touch grease, and grease does not mind. Soap is a crowd of tadpoles who cannot agree with themselves. The head loves water. The tail hates it, and will hide in anything. So they all dive tail first into the dirt and stand there with their heads out, and now the whole thing is made of heads as far as the water can tell, and it lifts off and goes down the plughole. The core was dinner. Go in between the tails, round the grease, and out through the skin of the water."
ORIGIN = {
    "maker": "a bar of soap and somebody who has been told twice",
    "today": "the swimmers stand where they were put and let nothing go",
    "needs": "small bodies that turn one end to a thing and the other end away, and carry it off when there are enough of them",
}
HEAD, TAIL, GREASE = W.TEAMS
UP = W.unit([-0.16, 1.0, 0.08])
Z = np.array([0.18, 0.0, 1.0])
Z = W.unit(Z - UP * float(Z @ UP))
X = np.cross(UP, Z)


def soap(w, foot, g, long, size, seed, part="soap"):
    """One of them: a round head on the end of a tail that never hangs quite straight."""
    x, y = W.tangent_pair(g)
    a = seed * 2.4
    o = x * math.cos(a) + y * math.sin(a)
    h = foot + g * long
    w.part = part + "_head"
    w.plate(h, g, o, (size, size * 0.62, size), HEAD)
    P = [foot + g * long * t + o * 17 * math.sin(math.tau * (1.15 * t + 0.1 * (seed % 5))) * (1 - 0.6 * t) for t in np.linspace(0, 0.86, 9)]
    w.part = part + "_tail"
    w.rod(P, 15, 13, long / 5, TAIL, normal=np.cross(g, o))


def rosette(w, c, R, n, long, size, seed):
    """A few of them with nothing to wash, tails together."""
    for i, d in enumerate(W.fibonacci(n)):
        soap(w, c + d * R, d, long, size, seed + i, "spare")


def grease(w):
    """The dirt: a lumpy coat round the core, with a bite out of it where some has already gone."""
    for i, d in enumerate(W.fibonacci(420)):
        lump = 520 + 34 * math.sin(4 * d[0] + 1) * math.cos(5 * d[1]) + 20 * math.sin(9 * d[2])
        if float(d @ Z) > 0.66 + 0.07 * math.sin(5 * math.atan2(float(d @ UP), float(d @ X))):
            continue
        w.part = "grease"
        w.plate(d * lump, d + W.tangent_pair(d)[0] * 0.18 * math.sin(i), W.tangent_pair(d)[0], (76, 20, 70), GREASE)


def skin(w):
    """The top of the water, with a crowd standing on their heads in it, tails in the air."""
    for i, d in enumerate(W.fibonacci(900)):
        t = float(d @ UP)
        if t < 0.62 or float(d @ Z) > 0.62:
            continue
        r = 985 + 16 * math.sin(7 * d[0] + 2) * math.sin(6 * d[2])
        w.part = "water"
        if i % 2:
            w.plate(d * r, d, W.tangent_pair(d)[0], (74, 8, 74), W.BLUE)
        elif i % 4 == 0:
            soap(w, d * (r + 158), -d, 150, 44, i, "top")


def rinse(w):
    """A lump that has let go already, dressed all over in heads, on its way down the plughole; and the plughole."""
    for k in range(3):
        f = 2.0 + 1.15 * k
        c = (X * math.cos(f) + Z * math.sin(f)) * (850 - 60 * k) - UP * (300 + 190 * k)
        R = 74 - 12 * k
        for i, d in enumerate(W.fibonacci(16)):
            w.part = "grease"
            w.plate(c + d * R, d, W.tangent_pair(d)[0], (R * 0.72, 14, R * 0.72), GREASE)
        for i, d in enumerate(W.fibonacci(26 - 4 * k)):
            soap(w, c + d * (R + 10), d, 104, 38, i, "spare")
    for m in range(5):                                                       # water going round
        L = [(X * math.cos(math.tau * m / 5 + 3.6 * t) + Z * math.sin(math.tau * m / 5 + 3.6 * t)) * (620 * (1 - t) ** 0.8 + 130) - UP * (690 + 400 * t) for t in np.linspace(0, 1, 40)]
        L = [p for p in L if np.linalg.norm(p) < 1140]
        w.part = "swirl"
        w.rod(L, 40, 10, 52, W.BLUE, normal=UP)


def build(w):
    grease(w)
    for i, d in enumerate(W.fibonacci(380)):
        a = math.atan2(float(d @ UP), float(d @ X))
        if float(d @ Z) > 0.72 + 0.07 * math.sin(5 * a):
            continue
        soap(w, d * 566, d, 224 + 16 * math.sin(i * 1.3), 62, i)
    skin(w)
    rinse(w)
    for i, (x, y, z) in enumerate(((880, 120, 380), (-900, -60, 300), (-560, 480, 640), (640, -520, 560), (-300, -760, 560))):
        rosette(w, X * x + UP * y + Z * z, 22, 20, 88, 34, 40 * i)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 900), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "soap_head", "soap_tail", "top_head", "spare_head", "spare_tail", "grease", "swirl")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(Z * 1150, UP * 10, 110),
    "tails": eye(Z * 820 + X * 420 + UP * 240, X * 80 - Z * 100, 100),
    "drain": eye(X * 420 - UP * 420 + Z * 930, -UP * 700 - X * 60, 100),
    "back": eye(-Z * 1130 + UP * 200 + X * 200, UP * 60, 106),
}
PARTS = {"nucleus": "Bathtime", "membrane": "Steam", "cytoplasm": ("Washday", "even"), "sky": "Allatsea"}
FLORA = [
    {"species": "WaterHyacinth", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.3},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Raccoon", "Mass", 3), ("Polliwog", "Time", 6), ("Elephant", "Charge", 2), ("WaterStrider", "Space", 4))]
HIVES = []
