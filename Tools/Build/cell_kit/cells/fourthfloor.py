"""One inch of a gutter after rain, with everything that lives in it: chains of small vases, stars cut out of green glass, nets like string bags, a trumpet on a foot, a wheel animal sweeping its dinner in, all hanging in the water round the core, which is a drip that has just come in, with its rings going out over their heads.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "fourthfloor"
SEED = 2628
NAME = "There Is Something Living in the Gutter"
DESCRIPTION = "Nobody put them there. It was dry on Friday. There was a bit of dust in the bottom, and some of the dust was only waiting. Now it is Tuesday and there is a town. There are vases standing in vases and stars that were cut out with very small scissors, and somebody has opened a string bag shop. Nobody knows that it is a gutter. Nobody has ever been to the end. Every so often the whole sky comes in at once, in one drop, and there are rings, and everything goes up and then down, and then they get on. It will be dry again by Sunday."
ORIGIN = {
    "maker": "a gutter that somebody has been meaning to clear out since the spring",
    "today": "Tuesday, and it rained at the weekend",
    "needs": "an inch of water, a bit of dust, and nobody with a ladder",
}
WATER, LEAD, LEAF = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
TOP = 520.0                                                                  # where the water ends and the sky begins


def rings(w):
    """The top of the water: the drip has just gone in, so there is a pit over it, a crown round the pit and rings going out."""
    for j, r in enumerate(np.arange(150, 1010, 54)):
        n = int(math.tau * r / 66)
        ring = math.cos(r / 54.0 * math.pi * 0.62) * math.exp(-r / 900)
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            y = TOP + 62 * ring
            p = np.array([r * math.cos(a), y, r * math.sin(a)])
            if abs(p[2]) > 800 or not 455 < np.linalg.norm(p) < 1130:
                continue
            slope = -62 * math.sin(r / 54.0 * math.pi * 0.62) * math.pi * 0.62 / 54.0 * math.exp(-r / 900)
            if ring < -0.12 and (i + j) % 2:
                continue
            w.part = "water top"
            w.plate(p, [-slope * math.cos(a), 1, -slope * math.sin(a)], [math.cos(a), slope, math.sin(a)], (math.tau * r / n * (0.94 if ring > -0.12 else 0.5), 8, 50), WATER if ring > 0 else W.BLUE)
    for i in range(16):                                                      # the crown
        a = math.tau * i / 16
        o = np.array([math.cos(a), 0, math.sin(a)])
        tall = 150 + 40 * math.sin(i * 2.3)
        w.part = "crown"
        w.rod([o * (150 + 60 * t ** 1.4) + UP * (TOP + 20 + tall * t) for t in np.linspace(0, 1, 5)], 34, 14, 40, WATER, normal=o)
        b = o * 226 + UP * (TOP + tall + 58)
        for q in W.fibonacci(8):
            w.part = "crown"
            w.plate(b + q * 17, q, W.tangent_pair(q)[0], (19, 9, 19), WATER if i % 2 else W.BLUE)
    for i, q in enumerate(W.fibonacci(50)):                                  # and the next one, on its way down
        w.part = "next drop"
        c = np.array([30.0, 1015, 20])
        w.plate(c + np.array([q[0] * 62, q[1] * 78 + 40 * max(0, q[1]) ** 3, q[2] * 62]), q, W.tangent_pair(q)[0], (31, 12, 31), WATER if i % 6 else W.BLUE)


def gutter(w):
    """The gutter itself, running from left to right: a half pipe of old lead, with a seam, a bracket and a lip."""
    for i in range(27):
        x = -910 + 70 * i
        for k in range(23):
            a = math.pi * (1.0 + (k + 0.5) / 23)
            p = np.array([x, 330 + 1010 * math.sin(a), 800 * math.cos(a)])
            n = W.unit(np.array([0, -math.sin(a) / 1010, -math.cos(a) / 800]))
            if not 470 < np.linalg.norm(p) < 1135 or (k < 9 and p[2] < -250 and abs(x) < 640):
                continue                                                     # the near side has rusted through, and that is how you look in
            w.part = "gutter"
            seam = i % 9 == 4
            w.plate(p + n * (20 if seam else 0), n, [1, 0, 0], (118, 6, 64), W.BLUE if seam or k % 3 == 2 else LEAD if (i * 5 + k * 3) % 19 else LEAF)


def leaf(w, c, along, up, long, wide, bare):
    """An old leaf: a rib, its veins, and what is left of the rest of it."""
    along, up = W.unit(along), W.unit(up)
    side = np.cross(along, up)
    def at(u, v):
        half = wide * max(0.0, math.sin(math.pi * min(1, 0.06 + 0.94 * u))) ** 0.8
        return c + along * long * (u - 0.5) + side * v * half + up * (46 * v * v + 30 * math.sin(u * 5))
    w.part = "leaves"
    w.rod([at(u, 0) - up * 14 for u in np.linspace(-0.16, 0.98, 14)], 23, 18, 40, W.BLUE, normal=up)
    for i in range(10):
        u = 0.07 + 0.09 * i
        for e in (-1, 1):
            w.part = "leaves"
            w.rod([at(min(1, u + 0.10 * t), e * t * 0.96) - up * 10 for t in (0.08, 0.4, 0.7, 1.0)], 12, 11, 60, W.BLUE, normal=up)
            for j in range(4):
                if ((i * 7 + j * 5 + (e > 0) * 3 + bare) % 11) < bare:
                    continue
                v = e * (j + 0.6) / 4.2
                p = at(u + 0.045 + 0.08 * abs(v), v)
                w.part = "leaves"
                w.plate(p, up - side * 0.3 * v, along, (wide / 4.6, 24, long * 0.078), LEAF)


def floor(w):
    leaf(w, np.array([-430.0, -500, 130]), [0.9, 0.12, 0.35], [0.1, 1, -0.45], 760, 250, 3)
    leaf(w, np.array([420.0, -560, -60]), [0.75, 0.10, -0.65], [-0.15, 1, -0.30], 700, 220, 5)
    leaf(w, np.array([70.0, -620, 420]), [-0.8, 0.0, 0.6], [0.0, 1, -0.5], 560, 200, 6)
    for i in range(64):                                                      # grit
        x, z = -800 + 1600 * ((i * 0.618) % 1), -330 + 760 * ((i * 0.7549) % 1)
        y = 330 - 1010 * math.sqrt(max(0, 1 - (z / 800) ** 2)) + 40
        c = np.array([x, y, z])
        d = W.fibonacci(64)[(i * 11) % 64]
        if 460 < np.linalg.norm(c) < 1120:
            w.part = "grit"
            s = 24 + 26 * ((i * 0.5698) % 1)
            w.plate(c, d, W.tangent_pair(d)[0], (s, s * 0.8, s * 1.2), (LEAD, W.BLUE, LEAF)[i % 3])
    for i in range(22):                                                      # a tuft of moss on the lip, looking over
        a = i * W.GOLDEN
        b = np.array([560 + 60 * math.cos(a), 330, 740 + 40 * math.sin(a)])
        if np.linalg.norm(b) < 1050:
            w.part = "moss"
            w.rod([b + UP * h + np.array([math.cos(a), 0, math.sin(a)]) * h * h / 420 for h in (0, 60, 115, 160 + 20 * math.sin(i))], 14, 12, 40, WATER)


def build(w):
    rings(w)
    gutter(w)
    floor(w)
    for i, d in enumerate(W.fibonacci(46)):                                  # places in the open water, for everybody who lives here
        p = d * np.array([800, 400, 560]) + np.array([0, -40, -60])
        p = p if np.linalg.norm(p) > 540 else W.unit(p) * 560
        w.sow(p, UP, W.WATER)
    for i, d in enumerate(W.fibonacci(18)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB)[i % 3])
    land.first(w, "crown", "next drop", "leaves", "water top", "moss", "grit", "gutter")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-80, 230, -1150], [0, -40, 0], 106),
    "under the rings": eye([-640, 60, -640], [60, 330, 100], 100),
    "leaves": eye([720, -160, -640], [-60, -470, 60], 100),
    "above": eye([-260, 1090, -260], [0, 420, 0], 104),
}
PARTS = {"nucleus": "Moonlander", "membrane": "Swimmingbaths", "cytoplasm": ("Plankton", "layers"), "sky": "Culvert"}
FLORA = [
    {"species": "Dinobryon", "element": "Space", "count": 3, "cap": 4, "sites": W.WATER, "scale": 1.0},
    {"species": "Micrasterias", "element": "Charge", "count": 5, "cap": 7, "sites": W.WATER, "scale": 1.2},
    {"species": "WaterNet", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Mass", 3), ("Koi", "Space", 3), ("Firefly", "Charge", 4), ("Moth", "Time", 3))]
HIVES = []
