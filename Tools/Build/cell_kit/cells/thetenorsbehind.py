"""The ringing room of a church tower, on a Tuesday, at practice."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, box, eye, floor, limb, turned

KEY = "thetenorsbehind"
SEED = 2803
NAME = "Nobody Has Ever Got to the End"
DESCRIPTION = "There are eight bells. You may ring them in any order. The rule is that you must never ring the same order twice, and each time a bell may only change places with the one that is next to it. That is all there is to it. That is the whole rule. There are forty thousand, three hundred and twenty orders. It takes about eighteen hours, sitting down, with no going out. It has been done once, on the bells, by eight people, in Loughborough, in nineteen sixty-three. The core is the big one. He is the tenor. He only ever goes last. It is boom, at the end of every line, and he does not have to remember a thing, and he thinks that it is rather beautiful, what the little ones do. In and out, and in and out. They have drawn it on the wall for the new girl. She has got the blue line. She is supposed to keep her eyes on it. She has just met herself coming back."
ORIGIN = {
    "maker": "eight people who were told they could not go home",
    "today": "you only ever have to change places with whoever is next to you",
    "needs": "eight coloured lines winding in and out of one another down every wall, never the same twice, with eight bells over them, long striped ropes, and a fat happy bell in the middle",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
TEAM = {"J": JADE, "R": RUBY, "G": GOLD, "B": W.BLUE}
FLOOR = 440.0
UP = np.array([0.0, 1.0, 0.0])
X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
WALL = 1130.0


def at(la, lo):
    return UP * math.sin(la) + (X * math.cos(lo) + Z * math.sin(lo)) * math.cos(la)


def spot(front, x, y, r):
    """A place on the core's face: x to one side and y up, in radians, and the way out from there."""
    side = np.cross(UP, front)
    o = W.unit((front * math.cos(y) + UP * math.sin(y)) * math.cos(x) + side * math.sin(x))
    return o * r, o


def wall(w, team=lambda d: W.BLUE, hole=lambda d: False, rows=40, wide=118):
    w.part = "wall"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not hole(d):
                w.plate(d * (WALL + 12), d, W.unit(np.cross(UP, d)), (math.pi * WALL / rows * 0.92, 14, math.tau * math.cos(la) * WALL / n * 0.95), team(d))

FACE = W.unit(Z + UP * 0.06)

BELLS = 8


def course(rows):
    """Each time a bell may only change places with the one that is next to it."""
    order, out = list(range(BELLS - 1)), []
    for k in range(rows):
        out.append(order[:])
        order = order[:]
        lead = (k + 1) % (2 * (BELLS - 1)) == 0
        first = 1 if k % 2 else 0
        if lead:                                                # at the end of a lead the ones behind dodge
            first = 2
        for i in range(first, BELLS - 2, 2):
            order[i], order[i + 1] = order[i + 1], order[i]
    return out


def lines(w):
    """In and out, and in and out."""
    panels, rows = 5, 21
    changes = course(rows * panels)
    colour = (JADE, W.BLUE, RUBY, W.BLUE, GOLD, W.BLUE, W.BLUE)
    for q in range(panels):
        mid = math.pi / 2 + math.tau * (q + 0.5) / panels
        part = changes[q * rows:(q + 1) * rows]
        for bell in range(BELLS - 1):
            pts = []
            for k, order in enumerate(part):
                la = 0.86 - 1.72 * k / (rows - 1)
                pts.append((la, mid + (order.index(bell) - 3.4) * 0.148))
            for k, (a, b) in enumerate(zip(pts, pts[1:])):
                deep = 1092 - 26 * ((bell * 3) % BELLS) / 1.4 if a[1] != b[1] else 1080 - 18 * bell / 2
                for s in range(2):
                    u = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (s / 2, (s + 1) / 2)]
                    p0, p1 = at(*u[0]) * deep, at(*u[1]) * deep
                    if W.unit(p0) @ Z > 0.80:
                        continue
                    m = (p0 + p1) / 2
                    d = W.unit(p1 - p0)
                    w.part = "blue line" if bell == 0 else "line" if colour[bell] != W.BLUE else "thin"
                    w.plate(m, W.unit(m), d, ((34, 20, 20, 13, 20, 13, 13)[bell], 13, np.linalg.norm(p1 - p0) * 0.93), colour[bell])
        w.part = "tenor"                                        # it is boom, at the end of every line
        for k in range(rows):
            d = at(0.86 - 1.72 * k / (rows - 1), mid + 3.75 * 0.148)
            if d @ Z < 0.80:
                w.plate(d * 1084, d, UP, (46, 14, 46), RUBY if k % 2 else GOLD)


def bell(w, c, r, team, swing):
    t = W.unit(UP + X * swing)
    turned(w, c, t, [(-r, r * 1.05), (-r * 0.82, r * 0.86), (-r * 0.3, r * 0.62), (r * 0.35, r * 0.52), (r * 0.62, r * 0.30)], lambda h, a: team if not 0.10 < h < 0.24 else W.BLUE, 30, 30, 10)
    ball(w, c - t * r * 1.08, r * 0.17, t, W.BLUE, 14, 8)


def tower(w):
    """There are eight bells."""
    for k in range(BELLS - 1):                                  # and nobody stands in front of the tenor
        g = -2.30 + 4.60 * k / (BELLS - 2)
        r = 62 + 9 * k
        c = np.array([math.sin(g) * 420, 740.0, -math.cos(g) * 420])
        w.part = "bell"
        bell(w, c, r, (JADE, GOLD, RUBY)[k % 3], 0.5 * math.sin(k * 2.0))
        w.part = "beam"
        box(w, c + UP * (r * 0.62 + 34), W.unit(np.cross(UP, W.unit(c * np.array([1, 0, 1])))), UP, W.unit(c * np.array([1.0, 0, 1])), (300, 36, 44), W.BLUE)
        w.part = "rope"
        o = W.unit(c * np.array([1.0, 0, 1]))
        top = c + o * 190
        pts = [top - UP * y + o * 26 * math.sin(y * 0.006 + k) for y in np.linspace(0, 900, 8)]
        limb(w, pts, 8, W.BLUE, 52)
        w.part = "sally"                                        # the woolly part that you hold
        y0 = 460 + 70 * math.sin(k * 1.7)
        for i in range(7):
            q = top - UP * (y0 + 25 * i) + o * 26 * math.sin((y0 + 25 * i) * 0.006 + k)
            w.ring(q, UP, 24, 21, 13, 9, (RUBY, W.BLUE, JADE)[i % 3], fill=0.95)


def tenor(w):
    """He only ever goes last."""
    w.part = "lip"
    for r, y, team in ((474, -300, JADE), (500, -345, RUBY), (520, -392, JADE)):
        n = 56
        for i in range(n):
            g = math.tau * i / n
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(UP * y + o * r, W.unit(o + UP * 0.3), np.cross(UP, o), (52, 20, math.tau * r / n * 0.94), team)
    w.part = "face"
    for e in (-1, 1):
        arc(w, Z, UP, [(0.14 * e, 0.10), (0.24 * e, 0.20), (0.34 * e, 0.23), (0.44 * e, 0.20), (0.54 * e, 0.10)], 28, 20, RUBY)
        p, d = spot(Z, 0.60 * e, -0.10, 476)
        w.plate(p, d, UP, (66, 14, 46), RUBY)
    p, d = spot(Z, 0, -0.22, 486)
    w.ring(p, d, 54, 26, 18, 14, RUBY, fill=0.95)
    w.part = "crown"
    for k in range(3):
        g = math.pi * k / 3
        o = X * math.cos(g) + Z * math.sin(g)
        limb(w, [UP * 440 + o * 90, UP * 530 + o * 80, UP * 560, UP * 530 - o * 80, UP * 440 - o * 90], 19, JADE, 30)
    w.part = "boom"
    for k in range(3):
        for e in (-1, 1):
            for i in range(-4, 5):
                g = 0.16 * i
                d = np.array([e * math.cos(g), math.sin(g) - 0.12, 0.35])
                w.plate(W.unit(d) * (570 + 66 * k), W.unit(d), W.unit(np.cross(Z, d)), (20 - 4 * k, 11, 78), GOLD)


def build(w):
    tenor(w)
    tower(w)
    lines(w)
    wall(w, hole=lambda d: d @ Z > 0.78, rows=24, wide=190)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.3 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "lip", "crown", "boom", "bell", "sally", "rope", "blue line", "line", "tenor", "beam")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Carillon", "cytoplasm": ("Ringing", "streams"), "sky": "Galleries"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "RockTripe", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.05},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Haircap", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "BarnOwl", "element": "Time", "count": 4},
    {"species": "Swift", "element": "Charge", "count": 4},
    {"species": "Weaver", "element": "Space", "count": 4},
    {"species": "Mouse", "element": "Mass", "count": 3},
]
HIVES = []
