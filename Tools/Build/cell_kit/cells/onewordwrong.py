"""A gene being mended: a ring of DNA going right round the core like a twisted ladder, and on the near side a pair of molecular scissors shut over it like a clam, holding the ladder open; a short guide thread lies along one side and every letter of it matches, so the two blades have come down and cut through both rails; the right piece is waiting just outside to be put in.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "onewordwrong"
SEED = 2615
NAME = "One Word Wrong"
DESCRIPTION = "There is one letter wrong. It is somewhere in a book of three thousand million letters, and there is a copy of the book in every room of the house. You cannot read it all. So you write out the line that you are looking for on a bit of thread, and you give the thread to somebody small with scissors, and in they go. They open the ladder a little way and hold up the thread. No. They shut it and go along a bit. They open it and hold up the thread. No. It is dark, and they do not get bored. Yes. Every letter. Snip, and snip. Now, quickly, before it is mended wrong again, has somebody got the right word? It is just outside. It has been waiting all this time."
ORIGIN = {
    "maker": "a germ that got tired of catching the same cold, and two people who read its notes",
    "today": "the half second after it matched",
    "needs": "a very long book, one mistake, and a bit of thread with the right line on it",
}
RAIL, SHEARS, GUIDE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
R = 742.0
FRONT = -math.pi / 2
WIDE = 0.60


def tilt(p):
    c, s = math.cos(0.24), math.sin(0.24)
    return np.array([p[0], p[1] * c + p[2] * s, -p[1] * s + p[2] * c])


def opened(a):
    """0 where the ladder is shut, 1 in the middle of the place where it is held open."""
    d = abs((a - FRONT + math.pi) % math.tau - math.pi)
    return 0.5 + 0.5 * math.cos(math.pi * min(1.0, max(0.0, (d - 0.24) / (WIDE - 0.24))))


def rail(a, e, r=88.0):
    """A point of one rail (e is 1 or -1), and the middle of the ladder there."""
    k = opened(a)
    o = np.array([math.cos(a), 0, math.sin(a)])
    d = ((a - FRONT + math.pi) % math.tau - math.pi)
    f = math.pi / 2 + 15 * (abs(d) - 0.24) * math.copysign(1, d) * (abs(d) > 0.24)
    twist = (o * math.cos(f) + UP * math.sin(f)) * e
    m = o * R
    return m + twist * (r + 92 * k), m


def ladder(w):
    n = 300
    for e in (-1, 1):
        for i in range(n):
            a = FRONT + math.tau * (i + 0.5) / n
            d = (a - FRONT + math.pi) % math.tau - math.pi
            if abs(d - 0.055 * e) < 0.040:                                   # cut
                continue
            p, m = rail(a, e)
            q, _ = rail(a + 0.012, e)
            w.part = "rails"
            along = q - p
            w.plate(tilt(p), tilt(p - m), tilt(along), (30, 11, np.linalg.norm(along) / 0.012 * math.tau / n * 0.90), RAIL)
    m = 104
    for i in range(m):
        a = FRONT + math.tau * (i + 0.5) / m
        p, c = rail(a, 1)
        q, _ = rail(a, -1)
        k = opened(a)
        side = tilt(np.array([-math.sin(a), 0, math.cos(a)]))
        if k < 0.10:
            w.part = "rungs"
            w.rod([tilt(p + (c - p) * 0.20), tilt(c + (p - c) * 0.05)], 21, 11, 80, W.BLUE, normal=side)
            w.rod([tilt(q + (c - q) * 0.20), tilt(c + (q - c) * 0.05)], 21, 11, 80, RAIL if i % 4 == 0 else W.BLUE, normal=side)
        else:                                                                # half rungs, let go of each other
            for x in (p, q):
                w.part = "rungs"
                w.rod([tilt(x + (c - x) / np.linalg.norm(c - x) * 20), tilt(x + (c - x) / np.linalg.norm(c - x) * 72)], 19, 11, 60, W.BLUE, normal=side)


def thread(w):
    """The guide: lying along the lower rail, a letter to a letter, and its tail folded up in loops behind."""
    pts = []
    for a in np.linspace(FRONT - 0.40, FRONT + 0.40, 24):
        q, c = rail(a, -1)
        pts.append(q + (c - q) / np.linalg.norm(c - q) * 112)
    w.part = "guide"
    w.rod([tilt(p) for p in pts], 36, 27, 28, GUIDE, normal=tilt(np.array([0, 0, -1.0])))
    e = pts[-1]
    o = np.array([math.cos(FRONT + 0.4), 0, math.sin(FRONT + 0.4)])
    s = np.array([-o[2], 0, o[0]])
    tail = [e + s * (30 + 150 * t) + UP * (165 * t + 58 * math.sin(t * 11)) + o * (170 * t + 48 * math.cos(t * 11) - 48) for t in np.linspace(0.02, 1, 30)]
    tail = [p for p in tail if 440 < np.linalg.norm(p) < 1120]
    w.rod([tilt(p) for p in tail], 34, 25, 32, GUIDE)
    for i in range(3, len(tail) - 4, 5):
        w.part = "guide"
        w.rod([tilt(tail[i]), tilt(tail[i + 4])], 15, 11, 26, W.BLUE)


def shears(w):
    """Two lobes, one over and one under, ribbed like a clam and open at the front, with a blade in each."""
    c = np.array([0, 0, -R])
    for e in (-1, 1):
        for j in range(11):
            u = -1 + 2 * (j + 0.5) / 11
            pts = []
            for t in np.linspace(0.12, 0.97, 13):
                f = math.pi * t
                r = math.sqrt(max(0.0, 1 - u * u * 0.80))
                pts.append(c + np.array([u * 350, e * (138 + 215 * math.sin(f) * r), -math.cos(f) * 205 * r - 20]))
            pts = [p for p in pts if 452 < np.linalg.norm(p) < 1130]
            w.part = "shears"
            w.rod([tilt(p) for p in pts], 47, 12, 48, SHEARS if j % 5 != 2 else W.BLUE, normal=None)
        rim = [c + np.array([math.cos(t) * 372, e * 122, math.sin(t) * 215 - 20]) for t in np.linspace(0.05, math.tau - 0.05, 56)]
        rim = [p for p in rim if np.linalg.norm(p) > 455]
        w.part = "rim"
        for i in range(len(rim) - 1):
            if np.linalg.norm(rim[i + 1] - rim[i]) < 90:
                w.rod([tilt(rim[i]), tilt(rim[i + 1])], 24, 17, 60, SHEARS, normal=tilt(UP))
        x = 0.055 * e * R                                                    # the blade
        for k in range(6):
            y = e * (300 - 36 * k)
            w.part = "blade"
            w.plate(tilt(c + np.array([x, y, 0])), [1, 0, 0], UP, (92 - 13 * k, 15, 33), GUIDE if k > 3 else SHEARS)


def spare(w):
    """The right piece: a short length of the same ladder, with every rung in place, coming in from outside."""
    m, along = np.array([400.0, 560.0, -610.0]), W.unit(np.array([-0.82, -0.50, -0.12]))
    a, b = W.tangent_pair(along)
    for e in (-1, 1):
        pts = [m + along * z + (a * math.cos(z / 52) + b * math.sin(z / 52)) * 62 * e for z in np.linspace(-210, 210, 34)]
        w.part = "spare"
        w.rod([p for p in pts if np.linalg.norm(p) < 1135], 31, 24, 26, GUIDE)
    for i in range(12):
        z = -192 + 35 * i
        o = a * math.cos(z / 52) + b * math.sin(z / 52)
        if np.linalg.norm(m + along * z) < 1110:
            w.rod([m + along * z - o * 46, m + along * z + o * 46], 15, 10, 50, W.BLUE if i != 6 else GUIDE, normal=along)


def build(w):
    ladder(w)
    thread(w)
    shears(w)
    spare(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1090), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "rails", "guide", "blade", "rungs", "spare", "rim", "shears")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(tilt(np.array([-190.0, 95, -1150])), tilt(np.array([20.0, 0, -560])), 100),
    "above": eye([-330, 470, -1010], [30, -30, 0], 100),
    "along": eye(tilt(np.array([-860.0, 90, -560])), tilt(np.array([100.0, 0, -800])), 92),
    "back": eye([700, 420, 860], [0, 0, 0], 100),
}
PARTS = {"nucleus": "Molecule", "membrane": "Chromosomes", "cytoplasm": ("Helix", "streams"), "sky": "Smoke"}
FLORA = [
    {"species": "Hibiscus", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Crab", "Mass", 4), ("Gecko", "Space", 3), ("Firefly", "Charge", 4), ("Starling", "Time", 3))]
HIVES = []
