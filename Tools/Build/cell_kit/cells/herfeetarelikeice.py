"""The inside of a hot water bottle, at the bottom of a bed, at ten o'clock."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, stare, turned

KEY = "herfeetarelikeice"
SEED = 2663
NAME = "Her Feet Are Like Ice"
DESCRIPTION = "It is lovely in here. It is dark, and it is red, and it goes glop. The core is the warm. It was put in by the kettle, all in one go, and the stopper was done up, and it was hugged a bit on the stairs, and then it was let go down the end of the bed in the dark. It had just got comfortable. And then these came. There are ten toes. They came down out of nowhere, one lot and then the other lot, and they went on it flat. Nobody asked. It has never felt anything like it. It said oh. It does know that this is the job. It knows that by about eleven they will be only feet, and quite friendly, and one of them will give it a little push, and that in the morning it will be cold, and she will be warm, and it will not even remember which one of them it was to begin with. It would do it again. It will be Tuesday tomorrow. It will do it again."
ORIGIN = {
    "maker": "a kettle, and a person with very cold feet",
    "today": "if you give it all away then it has not gone, it has only moved",
    "needs": "a red rubber room with ridges on its walls in diamonds, two enormous blue feet pressing in with all ten of their toes, a stopper overhead, and the core for the warm with a very surprised face",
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


def rubber(w):
    """It is dark, and it is red, and it goes glop."""
    w.part = "rubber"
    rows = 34
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 104)))
        for b in range(n):
            g = math.tau * (b + 0.5 * (a % 2)) / n
            d = at(la, g)
            if d @ Z > 0.76 or d[1] > 0.955:
                continue
            i, j = la * 5.0 + g * 24 / math.tau, la * 5.0 - g * 24 / math.tau
            edge = min(abs(i - round(i)), abs(j - round(j)))
            w.plate(d * WALL, d, W.unit(np.cross(UP, d)), (math.pi * WALL / rows * 0.92, 12, math.tau * math.cos(la) * WALL / n * 0.94), W.BLUE)
    w.part = "ridge"
    for k in range(24):
        for e in (-1, 1):
            pts = [at(la, (k - e * la * 5.0) * math.tau / 24) * (1085 if e > 0 else 1062) for la in np.linspace(-1.15, 1.15, 40)]
            for a, b in zip(pts, pts[1:]):
                m = (a + b) / 2
                if W.unit(m) @ Z < 0.74:
                    w.plate(m, W.unit(m), W.unit(b - a), (15, 14, np.linalg.norm(b - a) * 0.95), RUBY)


def foot(w, c, sole, toes, side, big):
    """They went on it flat. sole is the way it presses, toes is the way they point."""
    n, t = W.unit(sole), None
    t = W.unit(toes - n * float(toes @ n))
    s = np.cross(n, t) * side                                   # to the side of the big toe
    w.part = "foot"
    for i in range(-7, 7):                                      # the flat of it
        x = i / 7
        half = 104 + 62 * max(0, x) - 8 * max(0, -x) - 34 * math.exp(-((x + 0.15) / 0.3) ** 2)
        for j in range(-5, 6):
            y = j / 5 * half
            bow = 34 * math.exp(-((x + 0.1) / 0.36) ** 2) * (1 if j > 0 else 0) * (j / 5)      # it does not touch in the middle
            edge = (abs(x + 0.03) / 1.03) ** 4 + (abs(j) / 5.4) ** 4
            if edge > 1.05:
                continue
            w.plate(c + t * 290 * x + s * y - n * (bow + 46 * edge), W.unit(n + s * y / half * 0.35 * edge + t * x * 0.3 * edge), t, (half / 5 * 0.93, 13, 39), W.BLUE if -0.45 < x < 0.18 and j > -4 else JADE)
    w.part = "toe"
    for k in range(5):
        r = (64, 43, 40, 37, 34)[k]
        q = c + t * (356 - (0, 6, 24, 54, 96)[k]) + s * (112, 6, -74, -146, -208)[k] - n * 12
        ball(w, q, r, t, JADE, 20, 10, tall=1.25)
    w.part = "chill"                                            # it has never felt anything like it
    for k in range(9):
        q = c + n * (46 + 20 * (k % 3)) + s * (k - 4) * 34 + t * (150 * math.sin(k * 2.2))
        w.plate(q, s, n, (7, 7, 36), W.BLUE)


def feet(w):
    foot(w, np.array([740.0, -30.0, -90.0]), np.array([-0.62, 0.02, 0.78]), np.array([0.05, 1.0, 0.10]), 1, 1)
    foot(w, np.array([-740.0, -80.0, -90.0]), np.array([0.62, 0.02, 0.78]), np.array([-0.12, 1.0, 0.10]), -1, 1)


def stopper(w):
    """The stopper was done up."""
    w.part = "stopper"
    turned(w, UP * 1150, -UP, [(0, 270), (90, 240), (180, 170), (250, 160), (262, 110)], lambda t, a: GOLD if t < 0.62 else JADE if int(a / math.tau * 14) % 2 else GOLD, 34, 40, 14)
    w.part = "glop"
    for k, (x, y, z, r) in enumerate(((-250, 560, 260, 44), (190, 640, 180, 32), (330, 520, 330, 25), (-420, 480, -200, 38), (110, 560, -360, 46), (-90, -640, 250, 40), (240, -590, 320, 28), (-330, -560, 330, 23), (60, -760, -120, 52))):
        ball(w, np.array([x, y, z], float), r, UP, W.BLUE if k % 3 else GOLD, 20, 7)


def warm(w):
    """It said oh."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, Z, UP, 0.34 * e, 0.16, ((16, RUBY, 28), (56, W.BLUE, 44), (86, JADE, 16)))
        arc(w, Z, UP, [(0.14 * e, 0.58), (0.34 * e, 0.62), (0.52 * e, 0.50)], 24, 18, RUBY)
    p, d = spot(Z, 0.0, -0.36, 484)
    w.ring(p, d, 46, 24, 18, 13, RUBY, fill=0.95)
    for k in range(9):                                          # it comes off it in waves
        g = math.tau * k / 9
        for r in (0.62, 0.95):
            base = W.unit(UP * math.cos(r) + (X * math.cos(g + r) + Z * math.sin(g + r)) * math.sin(r))
            if base @ Z < 0.55:
                t = W.unit(np.cross(base, UP))
                limb(w, [base * 470, base * 510 + t * 22, base * 552 - t * 18, base * 594 + t * 14], 12, GOLD, 26, lambda q: 1.2 - 0.8 * q)


def build(w):
    warm(w)
    feet(w)
    stopper(w)
    rubber(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.2 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "toe", "foot", "chill", "stopper", "glop", "ridge")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bud", "membrane": "Mobiles", "cytoplasm": ("Bathtime", "even"), "sky": "Bedroom"}
FLORA = [
    {"species": "Anemone", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "TubeWorm", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "GlowThreads", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Glasscud", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
    {"species": "Isopod", "element": "Mass", "count": 2},
]
HIVES = []
