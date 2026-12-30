"""A match being struck: the core is the head of it just as it catches, dragged along a strip of ground glass, with the fire peeling off behind.

The red on the box and the head on the stick do nothing apart. A scrape of one on the other gives one hot grain, and that is enough.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "lastoneinthebox"
SEED = 1693
NAME = "Last One in the Box"
DESCRIPTION = "Do not breathe. There is one match. It is raining and it is getting dark and everybody has stopped talking to watch your thumb. It has gone along the strip, there was a scratch and a spit, and now it is deciding. The core is the head of the match. Round it the fire is only one flake thick, and behind it there are sparks going everywhere that were part of the box a moment ago. Come down the stick, go round the head inside the flame, and get out along the strip before it makes up its mind."
ORIGIN = {
    "maker": "a hand that is a bit cold",
    "today": "it has caught, or it is about to",
    "needs": "two dull things that are only bright where they rub",
}
WOOD, FIRE, STRIP = W.TEAMS
RUN = W.unit([1.0, -0.06, 0.10])                                             # the way the match is going
UP = W.unit(np.array([0.0, 1.0, 0.0]) - RUN * float(RUN[1]))
Z = np.cross(RUN, UP)
STICK = W.unit(UP * 0.80 + RUN * 0.52 - Z * 0.30)


def strip(w):
    """The side of the box: rows of grit, each a small steep block on a flat ground, with a bright worn track down the middle."""
    rng = np.random.default_rng(SEED)
    for i in range(-14, 15):
        for j in range(-6, 7):
            x, z = i * 78.0 + 39 * (j % 2), j * 84.0
            p = RUN * x + Z * z - UP * (560 + 10 * math.cos(z / 90))
            if not 470 < np.linalg.norm(p) < 1115:
                continue
            worn = abs(j) < 2 and x < 120
            w.part = "ground"
            w.plate(p, UP, RUN, (78, 10, 72), W.BLUE if worn or (i + j) % 4 == 0 else STRIP)
            if not worn and (i * 5 + j * 3) % 3:
                n = W.unit(UP + (RUN * rng.normal() + Z * rng.normal()) * 0.45)
                h = rng.uniform(34, 92)
                w.part = "grit"
                w.plate(p + UP * (h / 2 + 12), W.tangent_pair(n)[0], n, (rng.uniform(26, 46), 26, h), STRIP)


def stick(w):
    """A square stick of poplar, long grain down each side, going up out of the head and getting darker near it."""
    u = W.unit(np.cross(STICK, Z))
    v = np.cross(STICK, u)
    for i in range(11):
        c = STICK * (470 + 60 * i)
        for s, (a, b) in enumerate(((u, v), (v, u), (-u, v), (-v, u))):
            for q in (-1, 0, 1):
                p = c + a * 116 + b * q * 76
                if np.linalg.norm(p) < 1130:
                    w.part = "wood"
                    w.plate(p, a, STICK, (70, 15, 56), W.BLUE if i < 2 or (q == 0 and (i + s) % 4 == 0) else WOOD)


def flame(w):
    """Tongues that start at the scrape, hug the head, and are left behind and up by the way that it is moving."""
    back = W.unit(-RUN * 0.92 + UP * 0.40)
    for k in range(34):
        f = math.tau * k * 0.381966
        u, v = W.tangent_pair(back)
        o = u * math.cos(f) + v * math.sin(f)
        if float(o @ STICK) > 0.80:
            continue
        ln = 1.12 + 0.34 * math.sin(k * 2.4)
        P = []
        for t in np.linspace(0, 1, 40):
            r = 505 + 46 * (k % 3) + 70 * math.sin(math.pi * min(1, 2.0 * t)) - (430 if k % 3 == 0 else 250) * max(0.0, t - 0.42) ** 1.1
            a = 2.05 - 2.05 * min(1.0, t / 0.55)                             # from the front round to the back
            run = 720 * ln * max(0.0, t - 0.42)
            P.append((-back * -math.cos(a) + o * math.sin(max(a, 0.62))) * r + back * run + UP * 90 * t * t + np.cross(back, o) * 60 * math.sin(6 * t + k))
        L = W.resample(np.array(P), 60)
        for i in range(len(L) - 1):
            p = (L[i] + L[i + 1]) / 2
            if not 462 < np.linalg.norm(p) < 1125:
                continue
            g = W.unit(L[i + 1] - L[i])
            q = W.unit(o - g * float(o @ g))
            t = i / len(L)
            w.part = "flame"
            w.plate(p, q, g, (84 * (1 - 0.66 * t), 13, 56), W.BLUE if k % 5 == 0 else FIRE)


def sparks(w):
    """Bits of the strip, thrown back and up in arcs, each with a tail."""
    rng = np.random.default_rng(SEED + 1)
    for k in range(64):
        a = rng.uniform(0.15, 1.25)
        side = rng.normal() * 0.5
        d = W.unit(-RUN * math.cos(a) + UP * math.sin(a) + Z * side)
        s = rng.uniform(420, 1060)
        p = -UP * 470 - RUN * 60 + d * s - UP * 190 * (s / 900) ** 2
        g = W.unit(d - UP * 0.42 * s / 900)
        if not 520 < np.linalg.norm(p) < 1110:
            continue
        w.part = "spark"
        w.plate(p, W.tangent_pair(g)[0], g, (28, 24, 66), STRIP if k % 3 else FIRE)
        for q in (1, 2):
            w.plate(p - g * 60 * q, W.tangent_pair(g)[0], g, (17 - 5 * q, 10, 46), W.BLUE)


def build(w):
    stick(w)
    flame(w)
    strip(w)
    sparks(w)
    e = setting.Empty(w, Z, 300)
    for k, p in enumerate(e.places(26, 30, 100, low=520)):                   # rain
        w.part = "rain"
        w.plate(p, Z, W.unit(UP + RUN * 0.15), (12, 12, 96), W.BLUE)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "wood", "flame", "ground", "grit", "spark", "rain")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(Z * 1140 + UP * 160 + RUN * 60, UP * 10, 114),
    "front": eye(RUN * 1060 + Z * 380 - UP * 60, UP * 0, 108),
    "behind": eye(-RUN * 1080 + UP * 220 + Z * 240, UP * 0, 108),
    "strip": eye(RUN * 820 - UP * 400 + Z * 520, -UP * 360 - RUN * 300, 104),
}
PARTS = {"nucleus": "Catherinewheel", "membrane": "Firemountain", "cytoplasm": ("Cinders", "streams"), "sky": "Hewastoldawallaby"}
FLORA = [
    {"species": "TorchLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Banksia", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moloch", "Mass", 2), ("Firefly", "Charge", 6), ("Swallow", "Space", 4), ("Lacewing", "Time", 3))]
HIVES = []
