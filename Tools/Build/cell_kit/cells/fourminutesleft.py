"""Two dead stars about to collide: two heavy balls going round each other with the core in the middle for what they will be when they meet, each pulling a tail of itself off the other, and the ripples they make in space going out in a great two armed spiral of raised rings, tighter and higher towards the middle.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "fourminutesleft"
SEED = 2614
NAME = "Four Minutes Left"
DESCRIPTION = "They have been going round each other for a hundred million years, and there are about four minutes left. Each of them is as heavy as the sun and could be walked across in an afternoon, if there was anybody who could stand up on it. Every time round they are a little nearer and a little faster. They are stirring space itself, and you can see it go out from them, round and round, up and down, all the way to somebody's very long tape measure. That place in the middle is where they are going to be. It is where all the rings came from. Have you got one on? This is how it was made."
ORIGIN = {
    "maker": "two stars that were born together, and burnt out, and stayed",
    "today": "the last four minutes of a hundred million years",
    "needs": "two things too heavy to pass each other politely",
}
RIPPLE, TAIL, STAR = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
FAR = 672.0


def tilt(p):
    c, s = math.cos(0.36), math.sin(0.36)
    x, y, z = p
    y, z = y * c + z * s, -y * s + z * c
    c, s = math.cos(0.12), math.sin(0.12)
    return np.array([x * c - y * s, x * s + y * c, z])


def phase(r):
    """How far the spiral has turned by the time it is r out. Tight near the middle, wide outside."""
    return 9.4 * ((r - 430) / 700) ** 0.80


def ground(r, a):
    """The sheet of space, with the ripple on it."""
    high = 92 * math.exp(-(r - 430) / 620)
    return tilt(np.array([r * math.cos(a), high * math.cos(2 * (a - START + phase(r) - phase(FAR))) - 60 * math.exp(-((r - 430) / 170) ** 2), r * math.sin(a)]))


START = math.radians(206)


def sheet(w):
    rows = 17
    for j in range(rows):
        r = 466 + 676 * j / (rows - 1)
        n = int(math.tau * r / 62)
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            crest = math.cos(2 * (a - START + phase(r) - phase(FAR)))
            if crest < -0.30 and (i + j) % 2:                                # the hollows are open: every other piece
                continue
            p = ground(r, a)
            if not 436 < np.linalg.norm(p) < 1150:
                continue
            da, dr = ground(r, a + 0.02) - ground(r, a - 0.02), ground(r + 5, a) - ground(r - 5, a)
            w.part = "space"
            w.plate(p, np.cross(da, dr), da, (38 if crest > -0.3 else 13, 10, 55), W.BLUE if crest < 0.35 else RIPPLE)


def star(w, e):
    a0 = START + (math.pi if e else 0)
    c = tilt(np.array([FAR * math.cos(a0), 176, FAR * math.sin(a0)]))
    to = W.unit(-c)
    for i, d in enumerate(W.fibonacci(170)):
        stretch = 1 + 0.26 * abs(d @ to) ** 3                                # pulled out of round, towards the other and away
        w.part = "star"
        w.plate(c + d * 164 * stretch, d, W.tangent_pair(d)[0], (45, 17, 45), W.BLUE if abs(d @ tilt(UP)) < 0.13 else STAR)
    axis = W.unit(tilt(UP) + 0.35 * to)
    x, y = W.tangent_pair(axis)
    for k in range(6):                                                       # its own field, in hoops
        f = math.tau * k / 6
        o = x * math.cos(f) + y * math.sin(f)
        pts = [c + (o * math.sin(t) ** 2 * math.sin(t) + axis * math.sin(t) ** 2 * math.cos(t)) * 300 for t in np.linspace(0.76, math.pi - 0.76, 13)]
        pts = [p for p in pts if 440 < np.linalg.norm(p) < 1150]
        if len(pts) > 2:
            w.part = "field"
            w.rod(pts, 13, 10, 30, W.BLUE)
    for strand in range(5):                                                  # what is being pulled off it, wound back round the way it came
        pts = []
        for t in np.linspace(0.10, 1, 44):
            a = a0 - 0.18 - t * 2.35
            r = FAR + (150 + 26 * strand) * t ** 0.9 * (1 + 0.5 * t)
            f = strand * math.tau / 5 + t * 9
            wide = 92 * (1 - t) ** 1.1 + 15
            q = np.array([(r + wide * math.cos(f)) * math.cos(a), 165 + 80 * t + wide * math.sin(f), (r + wide * math.cos(f)) * math.sin(a)])
            pts.append(tilt(q))
        pts = [p for p in pts if 450 < np.linalg.norm(p) < 1140]
        w.part = "tail"
        w.rod(pts, 25, 13, 40, TAIL if strand else W.BLUE)
    for strand in range(3):                                                  # and what it is pulling over the middle from the other one
        pts = []
        for t in np.linspace(0, 1, 22):
            a = a0 + math.pi * t * 0.86 + 0.16
            r = FAR - 40 - 40 * math.sin(math.pi * t)
            q = np.array([r * math.cos(a), 150 + 240 * math.sin(math.pi * t) + strand * 30 * math.sin(math.pi * t), r * math.sin(a)])
            pts.append(tilt(q))
        w.part = "tail"
        w.rod([p for p in pts if 450 < np.linalg.norm(p) < 1140], 21, 12, 36, TAIL)


def build(w):
    sheet(w)
    star(w, 0)
    star(w, 1)
    for i in range(60):                                                      # the first of the gold, thrown clear
        a = START + i * W.GOLDEN
        r = 700 + 330 * ((i * 0.7549) % 1)
        p = tilt(np.array([r * math.cos(a), (330 + 260 * ((i * 0.5698) % 1)) * (1 if i % 2 else -1), r * math.sin(a)]))
        if 500 < np.linalg.norm(p) < 1140:
            w.part = "gold"
            d = W.fibonacci(60)[i]
            w.plate(p, d, W.tangent_pair(d)[0], (26, 15, 26), STAR)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1090), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "star", "tail", "field", "space", "gold")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([120, 560, -1000], [0, -30, 0], 102),
    "star": eye([-1000, 420, -640], [-420, 90, -260], 96),
    "along": eye([640, 210, -840], [-300, 60, 60], 96),
    "above": eye([0, 1130, -120], [0, 0, 0], 104, [0, 0, 1]),
}
PARTS = {"nucleus": "Thismaytakesometime", "membrane": "Hourglasses", "cytoplasm": ("Meteors", "disc"), "sky": "Listeners"}
FLORA = [
    {"species": "PricklyPear", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hibiscus", "element": "Space", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Firefly", "Charge", 5), ("Koi", "Space", 4), ("Moth", "Time", 4), ("Hippo", "Mass", 2))]
HIVES = []
