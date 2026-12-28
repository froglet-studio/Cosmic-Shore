"""The cave where the tooth fairy keeps them, and she keeps every single one."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, stare, turned

KEY = "goingrate"
SEED = 1801
NAME = "She Pays the Going Rate"
DESCRIPTION = "Everybody asks what she does with them. Well, here they are. The core is the tooth fairy. She does the rounds from ten until four, and then she comes home, and gets her glasses on, and does the books. It is all in order. Molars are at the back. Every one has a name on it, and what was paid. She remembers them all. This one was swallowed, and there was a letter. This one is a dog's, and they thought that she would not notice. The big one was from a giant, and he was very brave, and she had to go to the bank. There is a whole set at the end that came out of a glass by a bed. She is not proud of that. It was dark. She has been trying to give them back for a week."
ORIGIN = {
    "maker": "a coin, a pillow, and very good eyesight",
    "today": "something small is let go so that something bigger can come through",
    "needs": "teeth on shelves right round the wall, small ones in rows and one enormous one, with coins in piles between",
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


def somebody(w, c, look, coat, size, up=(0, 0), hair=None):
    """A small person. `up` lifts the hands on each side, from 0 (down) to 1 (over the head)."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    limb(b, [p(0, -34), p(2, 10), p(2, 42)], 26, coat, 14, lambda t: 1.15 - 0.3 * t)
    ball(b, p(4, 72), 23, u, GOLD if coat != GOLD else JADE, 13, 10)
    for e, h in zip((-1, 1), up):
        limb(b, [p(4, 36, 24 * e), p(16, 20 + 40 * h, 50 * e), p(34, -6 + 110 * h, 52 * e)], 8, coat, 13)
        b.plate(p(27, 78, 9 * e), f, u, (5, 7, 8), RUBY)
        limb(b, [p(0, -40, 13 * e), p(4, -84, 14 * e)], 10, coat, 14)
    if hair:
        turned(b, p(0, 80), u, [(0, 27), (14, 22), (22, 5)], lambda t, q: hair, course=11, pane=13, thick=7)


def rock(w, open_, rows=28, wide=164):
    """The cave itself: big plates, none of them quite straight."""
    w.part = "rock"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if open_(d):
                continue
            j = math.sin(a * 3.1 + b * 1.7)
            t = W.unit(np.cross(UP, d) + UP * 0.10 * j)
            w.plate(d * (WALL + 6 + 16 * j), W.unit(d + t * 0.20 * j + UP * 0.12 * math.cos(b * 2.3 + a)), t, (math.pi * WALL / rows * 0.88, 24, math.tau * math.cos(la) * WALL / n * 0.90), W.BLUE)


def tooth(w, c, up, look, size, team, molar, k=0):
    """Molars are at the back."""
    p, f, u, s = loose(c, up, look)
    b = Big(w, c, size)
    if molar:
        turned(b, p(0, -6), u, [(0, 33), (22, 44), (50, 46), (66, 40)], lambda t, q: team, course=24, pane=30, thick=9)
        for a, e in ((-1, -1), (-1, 1), (1, -1), (1, 1)):       # four bumps, and four feet
            b.plate(p(17 * a, 66, 17 * e), W.unit(u + f * 0.35 * a + s * 0.35 * e), f, (31, 18, 31), team)
            b.plate(p(22 * a, -30, 22 * e), W.unit(f * a + s * e), W.unit(u - (f * a + s * e) * 0.18), (24, 20, 46), team)
            b.plate(p(24 * a, -66, 24 * e), W.unit(f * a + s * e), W.unit(u + (f * a + s * e) * 0.25), (15, 14, 26), team)
    else:                                                       # one edge, and one long foot
        for x, y, wide, deep, tall in ((0, 8, 50, 34, 34), (0, 40, 58, 28, 32), (0, 68, 56, 15, 24), (0, -22, 34, 28, 28), (0, -48, 25, 21, 26), (0, -72, 15, 14, 22)):
            b.plate(p(0, y), f, u, (wide, deep, tall * 0.96), team)


def fairy(w):
    """From ten until four."""
    f = FACE
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.34 * e, 0.10, ((22, RUBY, 42), (60, W.BLUE, 30)))
        c = dirn(0.34 * e, 0.10) * 500 + f * 32
        w.ring(c, W.unit(f + dirn(0.34 * e, 0.10)), 98, 20, 20, 17, GOLD, fill=0.93)
        d = dirn(0.52 * e, -0.22)
        w.ring(d * 474, d, 30, 40, 16, 8, RUBY, fill=0.93)
    limb(w, [dirn(-0.13, 0.12) * 542, dirn(0.13, 0.12) * 542], 10, GOLD, 26)
    arc(w, FACE, UP, [(-0.30, -0.26), (-0.16, -0.36), (0, -0.39), (0.16, -0.36), (0.30, -0.26)], 30, 22, RUBY)
    w.plate(dirn(0.07, -0.42) * 486, dirn(0.07, -0.42), UP, (32, 20, 36), W.BLUE)        # she has one out herself
    w.part = "crown"
    turned(w, UP * 462, UP, [(0, 176), (56, 190)], lambda t, q: GOLD, course=30, pane=48, thick=20)
    for i in range(10):
        g = math.tau * i / 10
        o = X * math.cos(g) + Z * math.sin(g)
        tooth(w, UP * 556 + o * 190, UP, o, 0.72, GOLD, False)
    w.part = "wing"                                             # they do fold up
    for e in (-1, 1):
        for lift, long, wide in ((0.62, 560, 150), (-0.18, 430, 120)):
            a = W.unit(X * e + UP * lift - Z * 0.55) * 470
            go = W.unit(X * e + UP * lift - Z * 0.20)
            v = W.unit(np.cross(go, Z)) * e
            n = np.cross(go, v)
            many = 26
            for i in range(many):
                g = math.tau * i / many
                q = a + go * long * (0.5 - 0.5 * math.cos(g)) + v * wide * math.sin(g) * (0.6 + 0.4 * (0.5 - 0.5 * math.cos(g)))
                t = go * long * 0.5 * math.sin(g) + v * wide * math.cos(g)
                w.plate(q, n, W.unit(t), (20, 14, math.tau / many * float(np.linalg.norm(t)) * 0.95 + 4), JADE)
            for j in (-0.5, 0, 0.5):
                P = [a + go * long * t + v * wide * j * math.sin(math.pi * min(1, t)) for t in np.linspace(0.08, 0.90, 7)]
                for x, y in zip(P, P[1:]):
                    w.plate((x + y) / 2, n, W.unit(y - x), (11, 11, float(np.linalg.norm(y - x)) * 0.94), JADE)


def shelves(w):
    """It is all in order."""
    k = 0
    for la, r, size in ((-0.90, 930, 1.60), (-0.46, 880, 1.75), (0.0, 900, 1.70), (0.46, 890, 1.65)):
        flat = r * math.cos(la)
        n = int(math.tau * flat / 196)
        for i in range(n):
            lo = math.tau * (i + 0.5) / n
            d = at(0, lo)
            if d[2] > 0.80 and -0.8 < la or la < 0 and abs(lo - 4.71) < 0.52 or la == 0.0 and abs(lo - 0.62) < 0.24:
                continue
            c = d * flat + UP * r * math.sin(la)
            w.part = "tooth"
            team = (JADE, GOLD, RUBY)[int((lo / math.tau * 9 + la * 4 + 3) % 3)]
            if i % 7 != 3:
                tooth(w, c, UP + 0.12 * np.cross(UP, d) * math.sin(k * 2.3), Z * 0.95 - d if d[2] > -0.3 else -d, size * (0.94 + 0.10 * math.sin(k * 1.7)), team, d[2] < 0.35, k)
            else:
                w.part = "coin"                                 # and what was paid
                for j in range(3 + k % 4):
                    w.plate(c - UP * (112 - 24 * j) + d * 5 * math.sin(j * 2.2), UP, W.unit(np.cross(UP, d) + d * (j % 3 - 1)), (66, 18, 66), GOLD)
            w.part = "shelf"
            s = np.cross(UP, d)
            for z in (-1, 0, 1):
                w.plate(c - UP * 142 + d * 62 * z, UP, s, (58, 22, 186 * (1 + 0.06 * z)), W.BLUE)
            w.plate(c - UP * 160 - d * 96, -d, s, (30, 14, 80), RUBY if team != RUBY else GOLD)      # a name on it
            k += 1


def giant(w, c):
    """She had to go to the bank."""
    turned(w, c - UP * 20, UP, [(0, 175), (90, 226), (220, 236), (300, 200)], lambda t, q: JADE, course=52, pane=58, thick=22)
    for a, e in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        ball(w, c + UP * 296 + (X * a + Z * e) * 92, 88, UP, JADE, 44, 18)
        limb(w, [c - UP * 10 + (X * a + Z * e) * 96, c - UP * 170 + (X * a + Z * e) * 122, c - UP * 300 + (X * a + Z * e) * 96], 58, JADE, 50, lambda t: 1.15 - 0.65 * t)


def giants(w):
    """He was very brave."""
    w.part = "giant"
    c = -Z * 850 - UP * 210
    giant(w, c)
    w.part = "helper"
    for x, y, look, coat in ((-330, -330, 1, RUBY), (330, -330, -1, GOLD)):
        somebody(w, -Z * 760 + X * x + UP * y, X * look + Z * 0.7, coat, 1.4, (0.9, 0.7), GOLD if coat != GOLD else RUBY)


def chatter(w):
    """It was dark."""
    w.part = "chatter"
    c = at(-0.02, 0.62) * 900
    o = W.unit(-c * 0.7 + Z * 260)
    s = np.cross(UP, o)
    for e, tilt in ((1, 0.24), (-1, -0.10)):
        for i in range(12):
            g = math.pi * (i + 0.5) / 12
            v = s * math.cos(g) + o * math.sin(g)
            q = c + v * 118 + UP * (52 * e + 118 * tilt * math.sin(g) * 0.9)
            w.plate(q + UP * 34 * e, v, np.cross(UP, v), (44, 34, 34), RUBY)
            w.plate(q - UP * 6 * e, v, UP, (27, 20, 42), GOLD if i == 3 and e == 1 else W.BLUE)
        for i in range(-1, 2):
            w.plate(c + s * 62 * i + UP * 92 * e + o * 30, UP, o, (56, 14, 110), RUBY)
    turned(w, c - UP * 210, UP, [(0, 70), (20, 78), (70, 84)], lambda t, q: JADE, course=30, pane=38, thick=10)


def rounds(w):
    """Some of the girls help, on a busy night."""
    w.part = "helper"
    for k, (lo, la, coat) in enumerate(((0.95, 0.12, JADE), (2.30, 0.10, RUBY), (2.78, -0.26, JADE), (3.70, 0.14, RUBY), (5.70, 0.12, JADE), (0.80, -0.50, RUBY), (4.72, 0.52, GOLD))):
        d = at(la, lo)
        c = d * 720
        look = W.unit(np.cross(UP, d) * (-1) ** k + Z * 0.3)
        somebody(w, c, look, coat, 1.25, (1.0, 0.8), GOLD if coat != GOLD else JADE)
        s = np.cross(UP, look)
        for e in (-1, 1):
            for up, long in ((0.7, 86), (-0.1, 62)):
                go = W.unit(s * e + UP * up - look * 0.4)
                w.plate(c + UP * 26 - look * 40 + go * (20 + long / 2), W.unit(look + s * 0.3 * e), go, (38, 8, long), W.BLUE)
        tooth(w, c + UP * 160 + look * 40, UP + look * 0.3, look, 0.85, GOLD if coat != GOLD else JADE, k % 2 == 0, k)


def build(w):
    fairy(w)
    giants(w)
    chatter(w)
    rounds(w)
    shelves(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: None if d[1] > -0.42 else RUBY if d[1] > -0.75 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.90, -0.78)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "crown", "giant", "chatter", "wing", "helper", "tooth", "coin", "shelf", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 60, UP, 118),
    "shelf": eye(at(0.10, 1.15) * 700, at(0.0, 0.50) * 960, UP, 98),
    "back": eye(X * 620 - Z * 160 + UP * 120, -Z * 900 - UP * 140, UP, 112),
    "chatter": eye(at(0.10, 1.0) * 640, at(0.0, 0.62) * 900, UP, 80),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Scales", "cytoplasm": ("Cavern", "clumps"), "sky": "Stormfront"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Hobby", "element": "Time", "count": 4},
    {"species": "Dragonfly", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
    {"species": "Hummingbird", "element": "Mass", "count": 3},
]
HIVES = []
