"""The inside of a little wooden weather house, with him at one end of the stick and her at the other."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, stare, turned

KEY = "whenitisfine"
SEED = 1847
NAME = "She Comes Out When It Is Fine"
DESCRIPTION = "When it is going to rain he goes out, with the umbrella. When it is going to be fine she goes out, with the basket. They are on the two ends of one piece of wood, so whenever he is out she is in, and whenever she is in he is out, and it has been like that since 1911. They have passed each other in the middle about nine thousand times. He has said good morning. She has said that it looks like clearing up. The core is the twist of gut that the stick hangs from. It is what knows. It goes tight when it is dry, and it goes slack when it is damp, and that is all there is to it. But it has been thinking. There is a kind of day, in April, with the sun out, and raining. If it was very careful, it could stop them just about there."
ORIGIN = {
    "maker": "a wet valley, a clever carver, and a piece of string",
    "today": "two that never meet can be held in step by one thing between them that feels the air",
    "needs": "a great beam across the middle with a figure on each end, two round doors, rain at one and sun at the other",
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


def dirn(x, y):
    """A place on the core's face: x to the side and y up, in radians from the front."""
    s = np.cross(UP, FACE)
    return W.unit((FACE * math.cos(y) + UP * math.sin(y)) * math.cos(x) + s * math.sin(x))


CUT = ("plank",)
STICK = W.unit(X * 0.97 + Z * 0.24)


def gut(w):
    """It is what knows."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.33 * e, 0.12, ((24, RUBY, 44), (64, W.BLUE, 32), (92, JADE, 22)))
        limb(w, [dirn(0.18 * e, 0.44) * 500, dirn(0.36 * e, 0.50) * 506, dirn(0.54 * e, 0.40) * 498], 17, RUBY, 38)
    arc(w, FACE, UP, [(-0.30, -0.26), (-0.12, -0.36), (0.10, -0.36), (0.26, -0.22)], 32, 22, RUBY)
    w.part = "twist"                                            # all the way up to the roof
    for e in (0, 1, 2):
        P = [UP * (470 + 640 * t) + 52 * (X * math.cos(g) + Z * math.sin(g)) for t in np.linspace(0, 1, 40) for g in (math.tau * (e / 3 + 2.6 * t),)]
        limb(w, P, 24, (GOLD, JADE, RUBY)[e], 32)
    w.part = "wound"
    for a in range(5):                                          # and some of it is wound round
        n = 40
        for i in range(n):
            g = math.tau * i / n
            d = W.unit(at(0, g) + UP * (0.80 + 0.17 * a + 0.05 * math.sin(g)))
            if d @ FACE > 0.80:
                continue
            w.plate(d * 486, d, W.unit(np.cross(UP, d) + UP * 0.12), (44, 32, math.tau * 486 * math.sqrt(1 - d[1] ** 2) / n * 0.94), GOLD)


def him(w, c, look):
    """With the umbrella."""
    w.part = "him"
    w = Big(w, c, 1.32)
    p, f, u, s = loose(c, UP, look)
    for e in (-1, 1):
        limb(w, [p(0, -90, 32 * e), p(4, -196, 34 * e)], 25, GOLD, 34)
        box(w, p(20, -214, 34 * e), f, u, s, (84, 30, 44), RUBY)
        limb(w, [p(4, 78, 58 * e), p(44, 26, 88 * e), p(86, 66 if e > 0 else 6, 70 * e)], 19, JADE, 28)
    turned(w, p(0, -96), u, [(0, 72), (70, 78), (150, 64), (196, 32)], lambda t, q: JADE, course=31, pane=34, thick=12)
    ball(w, p(6, 148), 56, u, GOLD, 26, 13)
    for e in (-1, 1):
        w.plate(p(60, 160, 21 * e), W.unit(f + s * 0.3 * e), u, (14, 11, 20), RUBY)
        limb(w, [p(62, 132, 6 * e), p(62, 126, 34 * e), p(50, 138, 54 * e)], 9, W.BLUE, 17)
    ball(w, p(64, 146), 14, u, RUBY, 12, 8)
    turned(w, p(-2, 182), W.unit(u - f * 0.12), [(0, 82), (10, 80), (12, 48), (56, 36), (70, 12)], lambda t, q: RUBY, course=21, pane=28, thick=10)
    a = p(86, 66, 70)
    limb(w, [a - u * 60, a + u * 210], 7, W.BLUE, 40)
    for j in range(4):                                          # it has been open since 1911
        r = 38 + 48 * j
        n = max(8, 8 * (j + 1))
        for i in range(n):
            g = math.tau * (i + 0.5) / n
            o = f * math.cos(g) + s * math.sin(g)
            w.plate(a + u * (212 - 5 * j * j - 4 * j) + o * r, W.unit(u + o * 0.16 * (j + 1)), o, (math.tau * r / n * 0.92, 10, 48), RUBY if int(i * 8 / n) % 2 else JADE)


def her(w, c, look):
    """With the basket."""
    w.part = "her"
    w = Big(w, c, 1.32)
    p, f, u, s = loose(c, UP, look)
    turned(w, p(0, -214), u, [(0, 128), (60, 112), (130, 70), (166, 48)], lambda t, q: RUBY if t > 0.24 else W.BLUE, course=30, pane=38, thick=12)
    turned(w, p(0, -40), u, [(0, 48), (54, 62), (108, 32)], lambda t, q: JADE, course=28, pane=32, thick=12)
    ball(w, p(6, 116), 55, u, GOLD, 26, 13)
    for e in (-1, 1):
        w.plate(p(60, 128, 21 * e), W.unit(f + s * 0.3 * e), u, (14, 11, 20), JADE)
        limb(w, [p(4, 48, 56 * e), p(40, 4, 84 * e), p(84, 0 if e > 0 else 62, 66 * e)], 17, JADE, 27)
        limb(w, [p(-8, 126, 54 * e), p(-4, 70, 74 * e), p(4, 18, 72 * e)], 15, RUBY, 21, lambda t: 1.15 - 0.4 * t)       # plaits
    for i in range(3):
        w.plate(p(60, 98 + 3 * (i - 1) ** 2, 13 * (i - 1)), f, s, (9, 9, 13), RUBY)
    turned(w, p(-4, 146), W.unit(u - f * 0.2), [(0, 86), (12, 80), (18, 52), (46, 30)], lambda t, q: GOLD if t > 0.4 else JADE, course=20, pane=28, thick=10)
    b = p(92, -64, 66)
    turned(w, b, u, [(0, 32), (44, 48)], lambda t, q: GOLD, course=17, pane=24, thick=9)
    limb(w, [b + u * 44 + f * 44 * math.cos(g) + u * 60 * math.sin(g) for g in np.linspace(0, math.pi, 9)], 6, GOLD, 22)
    for i in range(5):
        q = b + u * 58 + 23 * (f * math.cos(1.26 * i) + s * math.sin(1.26 * i))
        ball(w, q, 13, u, RUBY if i % 2 else JADE, 12, 8)


def stick(w):
    """One piece of wood."""
    w.part = "stick"
    for e in (-1, 1):
        for j in range(8):
            q = STICK * e * (470 + 54 * j) - UP * 270
            for n, a, wide in ((UP, 1, 96), (-UP, 1, 96)):
                w.plate(q + n * 21, n, STICK, (wide, 14, 50), GOLD)
            for g in (-1, 1):
                m = W.unit(np.cross(UP, STICK)) * g
                w.plate(q + m * 48, m, STICK, (30, 14, 50), GOLD)
        c = STICK * e * 850 - UP * 262
        for i in range(-2, 3):
            for j in range(-2, 3):
                if abs(i) + abs(j) < 4:
                    w.plate(c + X * 62 * i + Z * 62 * j + UP * 0, UP, X, (58, 24, 58), GOLD)


def house(w):
    """It is about as big as a loaf."""
    w.part = "plank"
    for k in range(44):                                         # upright boards, with a gap where the doors are
        g = math.tau * (k + 0.5) / 44
        for j in range(9):
            la = -0.66 + 1.32 * j / 8
            d = at(la, g)
            door = min(math.hypot(((g - q + math.pi) % math.tau - math.pi), la + 0.02) for q in (0.80, 2.34))
            if door < 0.40 or abs((g - 1.571 + math.pi) % math.tau - math.pi) < 0.30 and abs(la) < 0.30:
                continue
            heart = min(math.hypot((g - q) * 0.9, la - 0.12) for q in (3.6, 4.71, 5.8))
            if heart < 0.10:
                continue
            w.plate(d * (WALL - 8 * (k % 2)), d, UP, (math.tau * 1110 * math.cos(la) / 44 * 0.90, 22, 172), JADE if j == 8 and k % 2 else W.BLUE)
    w.part = "heart"                                            # cut out with a fretsaw
    for q in (3.6, 4.71, 5.8):
        d = at(0.14, q)
        s = W.unit(np.cross(UP, d))
        v = np.cross(d, s)
        P = [d * 1050 + s * 6.6 * 16 * math.sin(t) ** 3 + v * 6.6 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) for t in np.linspace(0, math.tau, 30)]
        limb(w, P, 16, RUBY, 30)
    w.part = "roof"
    for a in range(7):                                          # shingles
        la = 0.74 + 0.115 * a
        n = max(8, int(math.tau * math.cos(la) * 1090 / 96))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            w.plate(d * (1100 - 12 * (b % 2)), W.unit(d + UP * 0.15), W.unit(UP - d * d[1]), (math.tau * math.cos(la) * 1090 / n * 0.90, 24, 132), RUBY if a == 0 else W.BLUE)
    w.part = "under"
    for a in range(6):
        la = -0.80 - 0.13 * a
        n = max(6, int(math.tau * math.cos(la) * 1090 / 150))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            w.plate(d * 1105, d, W.unit(np.cross(UP, d)), (134, 24, math.tau * math.cos(la) * 1090 / n * 0.92), W.BLUE)


def outside(w):
    """Rain at one, and sun at the other."""
    for q, team in ((0.80, JADE), (2.34, GOLD)):
        d = at(-0.02, q)
        s = W.unit(np.cross(UP, d))
        v = np.cross(d, s)
        w.part = "door"
        P = [d * 1030 + (s * math.cos(g) + v * math.sin(g)) * 400 for g in np.linspace(0, math.tau, 48)]
        limb(w, [W.unit(x) * 1080 for x in P], 26, team, 52)
        if q < 1.5:
            w.part = "rain"
            for i in range(34):
                x, y = 340 * math.sin(i * 2.39996) * math.sqrt((i + 0.5) / 34), 340 * math.cos(i * 2.39996) * math.sqrt((i + 0.5) / 34)
                c = W.unit(d * 1100 + s * x + v * y) * 1110
                w.plate(c, d, W.unit(UP + s * 0.22), (9, 9, 62), JADE)
        else:
            w.part = "sun"
            c = d * 1110 + v * 60
            for r, many in ((30, 6), (74, 13)):
                for i in range(many):
                    g = math.tau * i / many
                    o = s * math.cos(g) + v * math.sin(g)
                    w.plate(c + o * r, d, o, (math.tau * r / many * 0.9, 20, 40), GOLD)
            for i in range(12):
                g = math.tau * i / 12
                o = s * math.cos(g) + v * math.sin(g)
                w.plate(c + o * (158 + 22 * (i % 2)), d, o, (22, 18, 92 + 44 * (i % 2)), GOLD)


def build(w):
    gut(w)
    him(w, STICK * 850 + UP * 46, W.unit(Z * 0.95 + X * 0.1))
    her(w, -STICK * 850 + UP * 46, W.unit(Z * 0.95 + X * 0.1))
    stick(w)
    outside(w)
    house(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d[1] > -0.5 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.52, -0.74)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "him", "her", "twist", "wound", "stick", "sun", "rain", "door", "heart", "roof", "plank")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 60, UP * 0, UP, 118),
    "him": eye(at(0.05, 1.25) * 900, STICK * 850 - UP * 10, UP, 84),
    "her": eye(at(0.05, 1.90) * 900, -STICK * 850 - UP * 10, UP, 84),
    "back": eye(X * 620 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
}
PARTS = {"nucleus": "Armillary", "membrane": "Cloudrepairs", "cytoplasm": ("Northbyabit", "streams"), "sky": "Umbrellas"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Siskin", "element": "Time", "count": 4},
    {"species": "Manis", "element": "Charge", "count": 2},
    {"species": "TreeFrog", "element": "Space", "count": 4},
    {"species": "Butterfly", "element": "Mass", "count": 3},
]
HIVES = []
