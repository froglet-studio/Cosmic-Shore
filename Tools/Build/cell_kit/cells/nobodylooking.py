"""A toy chest with the lid shut, where the toys have just stopped moving."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, choose, hull, line, turned

KEY = "nobodylooking"
SEED = 293
NAME = "Nobody Looking"
DESCRIPTION = "A toy chest, a moment after the lid came down. The bears have sat back where they were left, and the robots have stopped in mid step. Fly through the letters of the building blocks, circle the tops while they are still upright, and slip out by the heart cut in the wood."
ORIGIN = {
    "maker": "put away in a hurry, and not by the people who made them",
    "today": "creatures here stop for nothing; these stop whenever somebody looks",
    "needs": "a creature that moves only while no pilot is facing it",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.31, 0.88, 0.36]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def bear(w, d, face, team):
    """A teddy bear sitting down, arms out."""
    side = np.cross(d, face)
    p = lambda x, y, z=0.0: d * (FLOOR + y) + face * x + side * z
    w.part = "bear"
    hull(w, p(0, 0), d, -face, [(8, 40, 50, 0), (30, 92, 104, 0), (90, 104, 114, 0), (150, 84, 92, 0), (190, 50, 58, 0)], team, 46, 12)
    hull(w, p(14, 256), d, -face, [(-72, 30, 34, 0), (-46, 72, 84, 0), (0, 88, 104, 0), (46, 72, 84, 0), (76, 24, 30, 0)], team, 44, 12,
         lambda q: np.linalg.norm(q - p(96, 238)) < 40)
    hull(w, p(76, 236), face, d, [(0, 38, 46, 0), (34, 34, 42, 0), (52, 16, 20, 0)], W.BLUE, 34, 11)
    w.plate(p(134, 248), face, side, (22, 13, 34), RUBY if team != RUBY else GOLD)
    for e in (-1, 1):
        w.ring(p(10, 338, e * 80), face, 34, 28, 15, 10, team, fill=0.94)
        w.plate(p(8, 338, e * 80), face, d, (30, 9, 30), W.BLUE)
        w.plate(p(103, 278, e * 34), face + side * e * 0.3, d, (20, 13, 22), W.BLUE)
        leg = W.unit(face + side * e * 0.5)
        hull(w, p(60, 44, e * 66), leg, d, [(0, 34, 34, 0), (60, 40, 40, 0), (118, 44, 44, 0), (134, 40, 40, 6)], team, 40, 12)
        w.ring(p(60, 50, e * 66) + leg * 142, leg, 24, 9, 24, 8, W.BLUE, fill=0.94)
        arm = W.unit(face * 0.75 + side * e * 0.8 - d * 0.1)
        hull(w, p(20, 160, e * 72), arm, d, [(0, 28, 28, 0), (60, 33, 33, 0), (112, 30, 30, 0), (130, 14, 14, 0)], team, 38, 12)


def box(w, c, a, b, n, size, colour, cut=()):
    """A box of plates, `size` along a, b and n. `cut` names faces to leave open: (axis, sign)."""
    axes, half = (a, b, n), [s / 2 for s in size]
    for i in range(3):
        j, k = (i + 1) % 3, (i + 2) % 3
        for e in (-1, 1):
            if (i, e) in cut:
                continue
            m, o = (max(1, int(round(size[q] / 48))) for q in (j, k))
            for x in range(m):
                for y in range(o):
                    w.plate(c + axes[i] * e * (half[i] - 6) + axes[j] * ((x + 0.5) / m - 0.5) * (size[j] - 14) + axes[k] * ((y + 0.5) / o - 0.5) * (size[k] - 14),
                            axes[i] * e, axes[j], ((size[k] - 14) / o * 0.92, 10, (size[j] - 14) / m * 0.92), colour)


def robot(w, d, face, team):
    """A tin robot caught in the middle of a step, with the key still in its back."""
    side = np.cross(d, face)
    p = lambda x, y, z=0.0: d * (FLOOR + y) + face * x + side * z
    w.part = "robot"
    box(w, p(0, 200), d, side, face, (150, 168, 108), team, cut=((2, 1),))
    for z in (-1, 0, 1):                                       # an open chest with dials in it
        w.ring(p(50, 224, z * 48), face, 17, 12, 11, 8, GOLD if z else RUBY, fill=0.93)
        w.plate(p(50, 164, z * 48), face, d, (28, 9, 50), W.BLUE)
    box(w, p(0, 332), d, side, face, (92, 116, 92), team)
    w.rod([p(0, 280), p(0, 286)], 60, 60, 12, W.BLUE, normal=face)
    for e in (-1, 1):
        w.ring(p(56, 342, e * 30), face, 19, 13, 12, 8, GOLD, fill=0.93)
        w.rod([p(0, 332, e * 62), p(0, 332, e * 88)], 22, 22, 26, W.BLUE, normal=d)
        step = 40 * e
        w.rod([p(0, 118, e * 44), p(step * 0.5, 66, e * 44), p(step, 34, e * 44)], 38, 34, 32, W.BLUE, normal=face, fill=0.93)
        box(w, p(step + 14, 18, e * 44), d, side, face, (32, 62, 104), team)
        elbow = p(-step * 0.7, 184, e * 126)
        w.rod([p(0, 252, e * 92), p(-step * 0.2, 230, e * 116), elbow], 30, 30, 32, W.BLUE, normal=face, fill=0.93)
        w.rod([elbow, elbow + face * 74], 34, 34, 34, team, normal=d, fill=0.94)
        for g in (-1, 1):                                      # a claw
            q = elbow + face * 82
            w.rod([q + side * g * 10, q + side * g * 32 + face * 24, q + side * g * 22 + face * 56], 17, 13, 32, GOLD, normal=d, fill=0.94)
        w.ring(p(-104, 200 + e * 28), side, 25, 12, 12, 10, GOLD, fill=0.94)
    w.rod([p(-62, 200), p(-84, 200)], 14, 14, 22, W.BLUE, normal=d)
    w.rod([p(0, 382), p(0, 420)], 9, 9, 36, W.BLUE, normal=face)
    w.add(p(0, 434), W.frame(d), (24, 24, 24), RUBY)


LETTERS = {"A": [((-1, -1), (0, 1)), ((0, 1), (1, -1)), ((-0.5, -0.15), (0.5, -0.15))], "Z": [((-1, 1), (1, 1)), ((1, 1), (-1, -1)), ((-1, -1), (1, -1))],
           "H": [((-1, -1), (-1, 1)), ((1, -1), (1, 1)), ((-1, 0), (1, 0))], "N": [((-1, -1), (-1, 1)), ((-1, 1), (1, -1)), ((1, -1), (1, 1))]}


def block(w, c, up, face, team, letter, S=132):
    """A building block: a wooden frame with a letter standing in two of its sides and nothing in the others."""
    side = np.cross(up, face)
    ax = (up, face, side)
    h = S / 2 - 9
    for i in range(3):
        j, k = (i + 1) % 3, (i + 2) % 3
        for e in (-1, 1):
            for g in (-1, 1):
                q = c + ax[j] * e * h + ax[k] * g * h
                w.rod([q - ax[i] * (h - 11 if i else h + 9), q + ax[i] * (h - 11 if i else h + 9)], 18, 18, 48, team, normal=ax[j], fill=0.95)
    for e in (-1, 1):
        for (x0, y0), (x1, y1) in LETTERS[letter]:
            a, b = (c + face * e * h + side * x * 29 * e + up * y * 34 for x, y in ((x0, y0), (x1, y1)))
            w.rod([a, b], 14, 12, 34, W.BLUE, normal=face, fill=0.93)


def castle(w, d, face, i):
    """Blocks piled as somebody left them: a gate of five, with one on its corner on the top."""
    side = np.cross(d, face)
    w.part = "block"
    S, word = 132, "AZHN"
    for j, (x, y, tilt) in enumerate(((-1.05, 0, 0.0), (1.05, 0, 0.1), (-1.0, 1, 0.12), (1.02, 1, -0.1), (0.0, 2, 0.05), (0.05, 3, 0.7))):
        f = face * math.cos(tilt) + side * math.sin(tilt)
        block(w, d * (FLOOR + S / 2 + 6 + (S + 5) * y) + side * x * S * 0.98, d, f, (JADE, RUBY, GOLD)[(i + j) % 3], word[(i + j) % 4], S)
    w.rod([d * (FLOOR + 2 * S + 15) + side * x for x in (-66, 66)], 104, 11, 44, W.BLUE, normal=d, fill=0.94)


def top(w, d, f, team):
    """A humming top on its point, leaning as it slows."""
    a = W.unit(d + 0.22 * line(d, f))
    w.part = "top"
    turned(w, d * (FLOOR + 6), a, [(0, 7), (40, 26), (104, 128), (134, 138), (170, 118), (206, 34), (222, 20), (290, 17)],
           lambda t, q: W.BLUE if 0.36 < t < 0.50 else team, course=38, pane=44, thick=12)
    w.add(d * (FLOOR + 6) + a * 310, W.frame(a), (46, 46, 28), team)


def jack(w, d, face):
    """A jack in a box, all the way out."""
    side = np.cross(d, face)
    w.part = "jack"
    box(w, d * (FLOOR + 74), d, side, face, (130, 156, 156), RUBY, cut=((0, 1),))
    lid = d * (FLOOR + 202) - face * 98
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            w.plate(lid + side * x * 50 + d * y * 48, face + d * 0.2, side, (45, 11, 47), RUBY)
    pts = [d * (FLOOR + 40 + 268 * t) + (side * math.cos(t * 34) + face * math.sin(t * 34)) * 46 + side * 30 * math.sin(3 * t) for t in np.linspace(0, 1, 150)]
    w.rod(pts, 13, 13, 30, W.BLUE, normal=lambda q: d, fill=0.95)
    h = d * (FLOOR + 372) + side * 6
    hull(w, h, d, -face, [(-58, 18, 18, 0), (-36, 50, 52, 0), (0, 60, 62, 0), (36, 50, 52, 0)], GOLD, 38, 11)
    w.add(h + face * 72, W.frame(face, d), (28, 28, 26), RUBY)
    for e in (-1, 1):
        w.plate(h + face * 58 + side * e * 24 + d * 18, face, d, (13, 10, 20), W.BLUE)
        w.rod([h + d * 40 + side * e * 20, h + d * 92 + side * e * 52, h + d * 98 + side * e * 104, h + d * 58 + side * e * 126], 34, 24, 40, (JADE, RUBY)[e > 0], normal=face, fill=0.94)
        w.add(h + d * 42 + side * e * 134, W.frame(d), (22, 22, 22), W.BLUE)


def heart(d, m, f):
    """How far outside the heart cut at m a direction lies: below nothing is in the hole."""
    go = line(m, f)
    z = float(d @ m)
    if z < 0.5:
        return 9.0
    y, x = float(d @ go) / z / 0.20, abs(float(d @ np.cross(m, go))) / z / 0.20
    return (x * x + (1.18 * (y + 0.12) - 0.72 * math.sqrt(x)) ** 2) ** 0.5 - 1.0


HEARTS = [(d, 1.7 * i) for i, d in enumerate(choose(5, 1.05, lambda d: abs(d @ AXIS) < 0.85, 300))]


def cut(d, more=0.0):
    return any(heart(d, m, f) < more for m, f in HEARTS)


BEARS = choose(4, 1.2, lambda d: True, 300)
rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)
CASTLES = choose(5, 0.95, lambda d: rest(d, 0.72, BEARS), 1400)
ROBOTS = choose(4, 0.95, lambda d: rest(d, 0.64, BEARS, CASTLES), 2100)
JACKS = choose(4, 0.80, lambda d: rest(d, 0.60, BEARS, CASTLES) and rest(d, 0.56, ROBOTS), 2600)
TOPS = choose(6, 0.50, lambda d: rest(d, 0.55, BEARS, CASTLES) and rest(d, 0.50, ROBOTS, JACKS), 3200)
BALLS = choose(9, 0.60, lambda d: rest(d, 0.36, [m for m, _ in HEARTS], CASTLES), 1300)


def ball(w, c, up, R):
    """A beach ball in six gores of three colours, with its two ends open."""
    w.part = "ball"
    turned(w, c - up * R * 0.86, up, [(R * (0.86 + math.sin(t)), R * math.cos(t)) for t in np.linspace(-1.04, 1.04, 13)],
           lambda t, f: (GOLD, W.BLUE, JADE, RUBY, W.BLUE, RUBY)[int(f / math.tau * 6) % 6], course=39, pane=40, thick=11)


def build(w):
    for i, d in enumerate(BEARS):
        bear(w, d, line(d, (0.0, 1.9, 1.2, 1.8)[i]), GOLD)
    for i, d in enumerate(CASTLES):
        castle(w, d, line(d, i * 1.3), i)
    for i, d in enumerate(ROBOTS):
        robot(w, d, line(d, (0.0, 0.5, 4.4, 2.2)[i]), JADE)
    for i, d in enumerate(JACKS):
        jack(w, d, line(d, i * 1.6))
    for i, d in enumerate(TOPS):
        top(w, d, i * 2.4, (RUBY, JADE)[i % 2])
    for i, d in enumerate(BALLS):
        ball(w, d * (930 + 24 * (i % 3)), W.unit(d + 0.9 * line(d, i * 1.1)), 102)
    w.part = "heart"
    for m, f in HEARTS:
        go = line(m, f)
        side = np.cross(m, go)
        rim = []
        for t in np.linspace(0, math.tau, 121)[:-1]:           # walk out from the middle until the wood starts
            o = go * math.sin(t) + side * math.cos(t)
            s = np.linspace(0.02, 0.42, 160)
            rim.append(next(W.unit(m + o * x) for x in s if heart(W.unit(m + o * x), m, f) > 0) * (WALL - 26))
        w.rod(np.array(rim), 27, 30, 42, GOLD, normal=lambda p: p, closed=True, fill=0.94)
    w.part = "plank"                                           # long boards, with a batten across every so often
    rows = 26
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 210)))
        for b in range(n):
            for k in (-1, 1):
                d = at(la, math.tau * (b + 0.5 * (a % 2) + 0.25 * k) / n)
                if not cut(d, 0.20):
                    w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.95, 13, math.tau * math.cos(la) * WALL / n * 0.485), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.38, BEARS, CASTLES, ROBOTS, JACKS, TOPS)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.6) and rest(x, 0.18, BALLS)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": front(BEARS[2], 1.45, 740, 520, 640, 0),
    "bear": front(BEARS[3], 1.83, 690, 420, 640, 0),
    "robot": front(ROBOTS[1], 0.7, 710, 420, 670, 0),
    "blocks": front(CASTLES[2], 5.50, 720, 450, 700, 0),
    "jack": front(JACKS[3], 4.6, 740, 420, 690, 0),
    "heart": eye(HEARTS[0][0] * 700, HEARTS[0][0] * 1110, line(HEARTS[0][0], 0.0), 84),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Dust", "clumps"), "sky": "Abyss"}
FLORA = [
    {"species": "StarMoss", "element": "Mass", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.3},
    {"species": "LanternCap", "element": "Space", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.3},
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 1.2},
    {"species": "Morel", "element": "Charge", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.1},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Mass"), ("Firefly", "Time"), ("Beetle", "Space"), ("Weaver", "Mass"), ("Harvestman", "Time"))]
HIVES = []
