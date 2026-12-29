"""The inside of a biscuit tin, with the lid off and one biscuit in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, box, eye, floor, limb, on_wall, stare, turned

KEY = "lastone"
SEED = 1307
NAME = "Nobody Likes to Take the Last One"
DESCRIPTION = "The inside of a biscuit tin, with the lid off, on a Sunday. There were forty in here at three o'clock. The core is the last one. Two hands came in for it at the same moment, one from each side, and they both stopped, and that was twenty minutes ago. No, no, somebody is saying, you have it. I could not possibly. The core is a custard cream, and it had made its peace with this sort of thing by about half past three. It does not mind which. There is a jammy one round the back with a bite out, who was put back, and who does not wish to discuss it. It is only the waiting. The tea is going cold."
ORIGIN = {
    "maker": "an aunt, and good manners",
    "today": "when there is one of something left, everybody that wants it stands and looks at it",
    "needs": "a round tin with paper frills, and two enormous hands that have stopped in the air",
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


def biscuit(w):
    """It does not mind which."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.30 * e, 0.12, [(22, RUBY, 36), (60, W.BLUE, 34), (92, RUBY, 24)], lid=0.25, colour=GOLD)
    w.part = "mouth"
    arc(w, FACE, UP, [(x, -0.33 - 0.1 * abs(x)) for x in np.linspace(-0.22, 0.22, 6)], 26, 28, RUBY, lift=496)
    w.part = "edge"                                             # two of them, with the cream in between
    for z, team in ((-1, GOLD), (1, GOLD)):
        for k in range(30):
            g = math.tau * k / 30
            o = side * math.cos(g) + UP * math.sin(g)
            ball(w, o * 505 + FACE * 92 * z, 50, UP, team, 27, 15)
    many = 42
    for a in (-1, 1):
        for k in range(many):
            g = math.tau * (k + 0.5 * (a > 0)) / many
            o = side * math.cos(g) + UP * math.sin(g)
            w.plate(o * 500 + FACE * 22 * a, o, FACE, (math.tau * 500 / many * 0.94, 30, 40), W.BLUE)
    w.part = "swirl"                                            # it says so on the front, in a pattern
    for e in (-1, 1):
        for up in (-1, 1):
            pts = [W.unit(FACE + side * e * (0.80 + 0.17 * math.cos(t)) + UP * up * (0.46 + 0.17 * math.sin(t))) * 494 for t in np.linspace(0, 4.6, 9)]
            w.rod(pts, 20, 22, 32, RUBY, normal=lambda q: W.unit(q), fill=0.94)
    for k in range(13):
        g = math.pi * (0.14 + 0.72 * k / 12)
        o = W.unit(FACE * 0.66 + UP * 0.75 * math.sin(g) + side * 0.75 * math.cos(g))
        ball(w, o * 490, 22, UP, RUBY, 17, 12)


def hand(w, e, team, cuff):
    """No, no. You have it."""
    w.part = "hand"
    side = X * e
    a = side * 660 + UP * 960 - Z * 40
    h = side * 640 + UP * 330 + Z * 190
    limb(w, [a, side * 760 + UP * 680 + Z * 60, h], 100, lambda k, n: cuff if k < 5 else GOLD, 48, lambda t: 1.25 if t < 0.52 else 0.85)
    ball(w, h - UP * 30 + Z * 20, 128, UP, GOLD, 40, 17)
    for j in range(4):                                          # stopped
        z = 150 - 92 * j
        b = h + Z * (20 + z * 0.8) - UP * 80 - side * 40
        limb(w, [b, b - side * 90 - UP * 40 + Z * 0.2 * z, b - side * 130 - UP * (110 + 10 * (j % 2)) + Z * 0.3 * z], 34, GOLD, 34, lambda t: 1.1 - 0.35 * t)
    if e > 0:                                                   # she has been married since the spring
        q = h + Z * (20 - 34 * 0.8) - UP * 100 - side * 80
        w.ring(q, W.unit(-side - UP * 0.4), 44, 18, 18, 12, JADE, fill=0.94)


def tin(w):
    w.part = "tin"
    prof = np.array([(700, 850), (-560, 850), (-640, 800), (-690, 690)], float)
    walk = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))])
    rows = 15
    for a in range(rows):
        s0 = walk[-1] * (a + 0.5) / rows
        h, r = (float(np.interp(s0, walk, prof[:, j])) for j in (0, 1))
        for k in range(44):
            g = math.tau * k / 44
            o = X * math.cos(g) + Z * math.sin(g)
            m = abs(k % 11 - 5) + abs(a - 6)                    # flowers, as there always are
            team = GOLD if m == 0 else RUBY if m < 3 else JADE if m == 3 or a in (1, 11) else W.BLUE
            w.plate(o * r + UP * h, o, UP, (math.tau * r / 44 * 0.95, 14, walk[-1] / rows * 0.94), team)
    for r in range(7):
        rad = 50 + 100 * r
        many = max(5, int(math.tau * rad / 110))
        for k in range(many):
            g = math.tau * (k + 0.5 * (r % 2)) / many
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(o * rad - UP * 700, UP, o, (math.tau * rad / many * 0.95, 14, 94), W.BLUE)
    w.ring(UP * 726, UP, 866, 46, 40, 60, GOLD, fill=0.96)
    w.part = "frill"                                            # paper
    for k in range(9):
        g = math.tau * (k + 0.5) / 9
        o = X * math.cos(g) + Z * math.sin(g)
        c = o * 610 - UP * 640
        team = (JADE, RUBY, GOLD)[k % 3]
        for j in range(18):
            f = math.tau * j / 18
            q = X * math.cos(f) + Z * math.sin(f)
            m = W.unit(q - UP * 0.5 + np.cross(UP, q) * (0.45 if j % 2 else -0.45))
            v = W.unit(UP + q * 0.5)
            w.plate(c + q * 150 + UP * 40, W.unit(m - v * float(m @ v)), v, (52, 9, 128), team)
        if k % 3 == 1:                                          # crumbs
            for j in range(7):
                q = c + (X * math.cos(j * 2.4) + Z * math.sin(j * 2.4)) * (26 + 11 * j)
                w.plate(q, W.unit(UP + 0.4 * X * math.sin(j)), W.unit(Z + X * j), (20 + 4 * (j % 3), 16, 26), GOLD)
    w.part = "lid"                                              # against the side
    c = -X * 330 - Z * 900 + UP * 560
    n = W.unit(X * 0.22 + Z * 0.8 - UP * 0.35)
    u, v = W.tangent_pair(n)
    for r in range(4):
        rad = 34 + 66 * r
        many = max(5, int(math.tau * rad / 66))
        for k in range(many):
            g = math.tau * (k + 0.5 * (r % 2)) / many
            o = u * math.cos(g) + v * math.sin(g)
            w.plate(c + o * rad, n, o, (math.tau * rad / many * 0.94, 14, 62), (GOLD, JADE, JADE, RUBY)[r])


def jammy(w):
    """He does not wish to discuss it."""
    w.part = "jammy"
    o = at(0, -1.35)
    c = o * 640 - UP * 330
    n = W.unit(-o * 0.4 + UP * 0.25 - X * 0.75)
    u = W.unit(UP - n * float(UP @ n))
    v = np.cross(u, n)
    for z, team in ((-26, RUBY), (26, RUBY)):
        for r in range(5):
            rad = 20 + 44 * r
            many = max(5, int(math.tau * rad / 44))
            for k in range(many):
                g = math.tau * (k + 0.5 * (r % 2)) / many
                q = u * math.sin(g) * rad + v * math.cos(g) * rad
                if np.linalg.norm(q - (u * 150 + v * 150)) < 112:      # a bite out
                    continue
                w.plate(c + q + n * z, n, W.unit(q), (math.tau * rad / many * 0.93, 24, 41), JADE if r < 2 and z > 0 else team)
    for e in (-1, 1):
        ball(w, c + n * 48 + v * 58 * e + u * 52 * (0.6 if e > 0 else 1), 21, u, W.BLUE, 16, 11)
    for k in range(-2, 3):
        w.plate(c + n * 46 - u * (96 - 7 * k * k * -1) + v * 22 * k, n, v, (13, 12, 20), W.BLUE)


def build(w):
    biscuit(w)
    hand(w, 1, GOLD, JADE)
    hand(w, -1, GOLD, RUBY)
    jammy(w)
    tin(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: None if abs(d @ FACE) < 0.16 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        o = at(0, math.tau * (k + 0.25) / 18)
        w.sow(o * 830 + UP * (-300 if k % 2 else 160), -o, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "swirl", "edge", "hand", "jammy", "lid", "frill", "tin")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 810 + UP * 100, UP * 60, UP, 126),
    "biscuit": eye(FACE * 800, UP * 10, UP, 108),
    "hands": eye(Z * 780 - UP * 330, UP * 330 + Z * 60, UP, 112),
    "jammy": eye(-X * 560 - Z * 560 - UP * 160, at(0, -1.35) * 640 - UP * 330, UP, 100),
    "above": eye(UP * 1080 + Z * 330, UP * 60 + Z * 60, Z * -1, 96),
    "back": eye(-Z * 780 - X * 60 - UP * 60, UP * 60, UP, 120),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Puzzle", "cytoplasm": ("Bakery", "even"), "sky": "Nursery"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Ant", "element": "Time", "count": 4},
    {"species": "Weevil", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
    {"species": "Hornet", "element": "Mass", "count": 3},
]
HIVES = []
