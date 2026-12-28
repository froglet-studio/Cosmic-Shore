"""A gel race: a comb of wells at the top of a slab of jelly, and pieces of somebody running down it in lanes, small ones quick and big ones slow, until they stand in bars like a ladder.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "letthemgoby"
SEED = 2643
NAME = "Only the Small Ones Get Lost"
DESCRIPTION = "It is a race, and it is through jelly. Everybody lines up in the holes at the top. Then the electricity comes on and they all want to be at the other end. The jelly is all threads. The small ones go through as if it were not there, and the big ones have to wriggle, and get caught round corners, and when the light goes on they are standing in rows. Every lane is somebody. That one was at the house. That one says that he was not."
ORIGIN = {
    "maker": "seaweed, boiled, and a comb",
    "today": "forty minutes at a hundred volts, and then somebody turns the light on",
    "needs": "jelly, a current, and very small pieces of several people",
}
JELLY, POLES, PEOPLE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
R = 690.0
LANES = 7


def spot(a, y, r=R):
    return np.array([r * math.sin(a), y, -r * math.cos(a)])


def slab(w):
    """The jelly, bent round the front of the core: a thin loose net of threads, with a comb of holes along the top."""
    for i in range(-15, 16):
        a = i * 0.115
        for j in range(-12, 11):
            y = 58.0 * j + 29 * (i % 2)
            wob = 26 * math.sin(i * 1.9 + j * 1.3)
            p, q = spot(a, y, R + wob - 60), spot(a + 0.115 * (1 if j % 2 else -1), y + 52, R + 26 * math.sin((i + (1 if j % 2 else -1)) * 1.9 + (j + 1) * 1.3) - 60)
            if max(np.linalg.norm(p), np.linalg.norm(q)) < 1120:
                w.part = "jelly"
                w.plate((p + q) / 2, (p + q) / 2 * [1, 0, 1], q - p, (9, 9, np.linalg.norm(q - p) * 0.93), JELLY if (i + j) % 5 else W.BLUE)
    for k in range(LANES + 1):                                               # the comb
        a = (k - LANES / 2) * 0.46
        for j in range(3):
            w.part = "comb"
            w.plate(spot(a, 600 + 52 * j, R + 30), spot(a, 0, 1), UP, (34, 74, 48), POLES)
    for i in range(33):
        a = (i - 16) * 0.105
        w.part = "comb"
        w.plate(spot(a, 768, R + 30), UP, spot(a + 0.01, 0) - spot(a, 0), (80, 26, 78), POLES if i % 4 else W.BLUE)


def lanes(w):
    """Everybody, standing where they had got to when the light came on."""
    marks = [k / 7 for k in range(1, 8)]
    house = (0.16, 0.31, 0.47, 0.60, 0.86)
    people = [marks, house, (0.10, 0.27, 0.52, 0.71, 0.86), (0.22, 0.38, 0.50, 0.68, 0.91), house, (0.13, 0.42, 0.60, 0.76, 0.88), marks]
    for k, bars in enumerate(people):
        a0 = (k - (LANES - 1) / 2) * 0.46
        for m, t in enumerate(bars):
            y = 540 - 1130 * math.log1p(3 * t) / math.log(4)
            fat = 74 - 36 * t
            for j in range(4):
                a = a0 + (j - 1.5) * 0.090
                smile = 11 * (abs(j - 1.5) - 1)
                p = spot(a, y + smile, R + 40)
                if np.linalg.norm(p) < 1125:
                    w.part = "ladder" if bars is marks else "bars"
                    w.plate(p, spot(a, 0, 1), spot(a + 0.01, 0) - spot(a, 0), (fat, 40, 68), W.BLUE if bars is marks else PEOPLE)


def runners(w):
    """Two that have not finished, seen close to, round the back: a short one straight through, and a long one caught round a corner."""
    def snake(pts, wide, dom, part):
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            d = q - p
            o = W.unit(np.cross(d, [0, 0, 1]))
            w.part = part
            for e in (-1, 1):
                f = i * 0.75
                w.plate((p + q) / 2 + (o * math.cos(f) + np.array([0, 0, 1]) * math.sin(f)) * e * wide, o, d + o * e * 0.5 * np.linalg.norm(d) * -math.sin(f), (17, 13, np.linalg.norm(d) * 1.02), dom)
            if i % 2 == 0:
                w.plate((p + q) / 2, d, o * math.cos(i * 0.75) + np.array([0, 0, 1]) * math.sin(i * 0.75), (12, 10, wide * 1.5), W.BLUE)
    snake([np.array([-640 + 30 * math.sin(t * 5), 420 - 420 * t, 420 + 40 * t]) for t in np.linspace(0, 1, 12)], 27, PEOPLE, "runners")
    snake([np.array([610 + 170 * math.sin(t * 7.5), 520 - 900 * t + 120 * math.sin(t * 12), 330 + 160 * math.sin(t * 5)]) for t in np.linspace(0, 1, 34)], 27, PEOPLE, "runners")
    for i in range(26):                                                      # and the threads that they have to get through
        c = np.array([600 + 260 * math.sin(i * 2.4) if i % 3 else -640 + 130 * math.sin(i * 1.7), 480 - 920 * ((i * 0.618) % 1), 360 - 210 * math.cos(i * 1.3)])
        d = W.fibonacci(26)[(i * 7) % 26]
        w.part = "threads"
        w.rod([c - d * 130, c + np.cross(d, UP) * 26, c + d * 130], 14, 13, 44, JELLY, normal=W.tangent_pair(d)[0])


def poles(w):
    """The two ends of the electricity: a plate above, a plate below, and the sparks of it in between."""
    for i in range(27):
        a = (i - 13) * 0.128
        w.part = "poles"
        w.plate(spot(a, -720, R), UP, spot(a + 0.01, 0) - spot(a, 0), (120, 28, 94), POLES if i % 5 else W.BLUE)
    for x, y, bars in ((-330, -860, ((1, 0),),), (330, -860, ((1, 0), (0, 1)))):
        for u, v in bars:
            w.part = "poles"
            w.plate([x, y, -420], [0, 0, 1], [u, v, 0], (36, 26, 132), POLES)


def build(w):
    lanes(w)
    runners(w)
    slab(w)
    poles(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "runners", "bars", "ladder", "comb", "poles", "threads", "jelly")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-190, 90, -1155], [20, 0, 0], 108),
    "lanes": eye([-880, 130, -620], [200, -20, 0], 104),
    "caught": eye([940, 260, 560], [300, 0, 200], 104),
    "comb": eye([330, 960, -520], [0, 300, -200], 104),
}
PARTS = {"nucleus": "Itisdeceptivelyspacious", "membrane": "Hurdles", "cytoplasm": ("Solution", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "Spirogyra", "element": "Space", "count": 2, "cap": 3, "sites": W.WATER, "scale": 0.7},
    {"species": "Hibiscus", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Koi", "Time", 4), ("Crab", "Mass", 3), ("Firefly", "Charge", 5), ("Gecko", "Space", 3))]
HIVES = []
