"""A cave a long way back in the hills, where everybody that is extinct has been keeping rather quiet."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, box, eye, floor, limb, loose, stare, turned

KEY = "asfarasanybodyknows"
SEED = 1321
NAME = "As Far As Anybody Knows"
DESCRIPTION = "A cave, a long way back in the hills. There is nobody in it, as far as anybody knows. The core is the dodo. She calls the register. The trilobite is here. The ammonite is here, and the one with the three horns, and the pterodactyl, who is the right way up if you ask him. The sabre-toothed tiger is here and has a cold. It has all gone very well. The rule is that nobody goes out in the day, and nobody writes to the newspapers. There was a knock at the door just now. It was two rhinoceroses, with one suitcase, and they wondered if there was any room. For a little while nobody could think what to say. Then everybody moved up."
ORIGIN = {
    "maker": "everybody that we have lost",
    "today": "a cell keeps old parts that nothing has needed for a hundred million years, and is sometimes glad of them",
    "needs": "a deep rough cave, with a guest in every corner of it, and two more at the way in",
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


def ledge(w, c, o, down, team=None, wide=2, deep=(-1, 2)):
    """Somewhere to stand, `down` below c."""
    t = np.cross(UP, o)
    w.part = "ledge"
    for i in range(-wide, wide + 1):
        for j in range(deep[0], deep[1] + 1):
            w.plate(c - UP * down + t * 88 * i + o * 76 * j, UP, o, (82, 28, 70), team if team and (i + j) % 3 == 0 else W.BLUE)

DOOR = W.unit(-X * 0.80 + Z * 0.52 - UP * 0.04)


def dodo(w):
    """She calls the register."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.44 * e, 0.24, [(20, RUBY, 34), (56, GOLD, 32), (88, W.BLUE, 26)])
        arc(w, FACE, UP, [(e * 0.24, 0.52), (e * 0.44, 0.54), (e * 0.62, 0.42)], 24, 26, RUBY, lift=500)
    w.part = "beak"
    ball(w, FACE * 622 - UP * 112, 84, UP, GOLD, 34, 18)
    limb(w, [FACE * 440 - UP * 40, FACE * 540 - UP * 50, FACE * 630 - UP * 100, FACE * 665 - UP * 190, FACE * 640 - UP * 270], 108, lambda k, n: GOLD if k < n - 3 else RUBY, 34, lambda t: 1.0 - 0.30 * t if t < 0.6 else 0.82 - 1.75 * (t - 0.6))
    limb(w, [FACE * 440 - UP * 200, FACE * 520 - UP * 240, FACE * 560 - UP * 310], 60, RUBY, 34, lambda t: 1.0 - 0.45 * t)
    w.part = "tuft"
    for k in range(9):
        x = 0.16 * (k - 4)
        a = W.unit(UP * math.cos(x) + side * math.sin(x) - FACE * 0.15 * (k % 2)) * 474
        limb(w, [a, a + UP * 120 + side * 60 * x, a + UP * 200 + side * 330 * x, a + UP * 170 + side * 560 * x], 26, RUBY, 36, lambda t: 1.15 - 0.7 * t)
    w.part = "bib"
    for a in range(5):
        for k in range(-6 + a // 2, 7 - a // 2):
            x = 0.15 * k
            t = W.unit(FACE + side * x)
            q = t * (478 - 12 * a) + UP * 500 * (-0.62 - 0.10 * a)
            q = q * max(1.0, 492 / np.linalg.norm(q))
            w.plate(q, W.unit(t - UP * 0.2), W.unit(UP + side * 0.1 * k), (62, 20, 56), W.BLUE if a % 2 else JADE)
    w.part = "book"
    c = X * 500 - UP * 330 + Z * 560
    n = W.unit(Z * 0.6 + UP * 0.6 + X * 0.1)
    v = W.unit(UP - n * float(UP @ n))
    h = np.cross(v, n)
    for i in range(-2, 3):
        for j in range(-2, 3):
            w.plate(c + h * 50 * i + v * 50 * j, n, v, (47, 16, 47), W.BLUE)
    for j in range(5):                                          # all here
        w.plate(c + v * (88 - 44 * j) + n * 14 + h * 20, n, h, (13, 9, 120), RUBY)
        w.plate(c + v * (88 - 44 * j) + n * 14 - h * 80, n, h, (24, 9, 24), GOLD)
    limb(w, [W.unit(X * 0.9 - UP * 0.4) * 490, X * 650 - UP * 330 + Z * 240, c - n * 30 + h * -60], 46, JADE, 40, lambda t: 1.15 - 0.4 * t)


def tiger(w, c, look):
    """Has a cold."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, 2.0)
    w.part = "tiger"
    limb(b, [p(-34, -56), p(-20, -20), p(4, 20), p(10, 46)], 36, lambda k, n: RUBY if k % 3 == 2 else GOLD, 15, lambda t: 1.15 - 0.45 * t)
    ball(b, p(22, 76), 32, u, GOLD, 15, 11)
    ball(b, p(48, 66), 17, u, W.BLUE, 10, 8)
    ball(b, p(65, 74), 8, u, RUBY, 6, 6)
    for e in (-1, 1):
        ball(b, p(12, 106, 20 * e), 9, u, RUBY, 8, 6)
        b.plate(p(51, 88, 13 * e), W.unit(f + s * 0.3 * e), u, (9, 7, 11), RUBY)
        limb(b, [p(58, 56, 10 * e), p(62, 34, 11 * e), p(58, 14, 11 * e)], 5, W.BLUE, 11, lambda t: 1.3 - 0.9 * t)
        limb(b, [p(6, 6, 24 * e), p(22, -28, 24 * e), p(26, -66, 24 * e)], 13, GOLD, 15)
    turned(b, p(12, 34), u, [(0, 38), (12, 40), (20, 34)], lambda t, q: JADE, course=10, pane=14, thick=8)      # it is a good scarf
    limb(b, [p(46, 30, 16), p(56, 4, 22), p(54, -26, 24)], 11, JADE, 14)


def flyer(w, c, look):
    """The right way up, if you ask him."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, 2.2)
    w.part = "flyer"
    limb(b, [p(0, 70), p(0, 20), p(6, -24)], 22, RUBY, 14, lambda t: 0.75 + 0.5 * t)
    ball(b, p(12, -48), 17, u, RUBY, 11, 9)
    limb(b, [p(22, -52), p(54, -60), p(92, -70)], 10, GOLD, 13, lambda t: 1.3 - 0.95 * t)
    limb(b, [p(2, -46), p(-28, -40), p(-54, -32)], 8, GOLD, 12, lambda t: 1.2 - 0.7 * t)
    for e in (-1, 1):
        b.plate(p(24, -44, 13 * e), W.unit(f + s * e), u, (8, 6, 8), W.BLUE)
        limb(b, [p(0, 66, 9 * e), p(0, 104, 9 * e)], 6, GOLD, 13)
        for i in range(4):
            for j in range(4 - i // 2):
                b.plate(p(10 - 5 * i, 44 - 27 * j - 5 * i, e * (30 + 21 * i)), W.unit(f + s * 0.35 * e), W.unit(u + s * 0.15 * e), (19, 7, 25), JADE if (i + j) % 3 == 0 else RUBY)


def horns(w, c, look):
    """The one with the three."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, 2.2)
    w.part = "horns"
    limb(b, [p(-20, 0), p(20, -4), p(56, -18), p(78, -30)], 40, JADE, 16, lambda t: 1.1 - 0.55 * t)
    for r in range(3):
        many = 13 + 3 * r
        for k in range(many):
            g = math.pi * (-0.12 + 1.24 * k / (many - 1))
            o = u * math.sin(g) + s * math.cos(g)
            b.plate(p(-14 - 7 * r, 8) + o * (52 + 21 * r), W.unit(f + o * -0.2), o, (15 + r, 9, 19), GOLD if r == 2 and k % 2 else JADE)
    for e in (-1, 1):
        limb(b, [p(26, 34, 18 * e), p(56, 62, 24 * e), p(92, 76, 26 * e)], 9, W.BLUE, 14, lambda t: 1.3 - 1.0 * t)
        b.plate(p(36, 16, 34 * e), W.unit(s * e + f * 0.4), u, (11, 8, 11), RUBY)
    limb(b, [p(78, -6), p(96, 12)], 8, W.BLUE, 11, lambda t: 1.2 - 0.7 * t)


def small(w):
    w.part = "trilobite"
    d = at(-0.10, 3.75)
    n = -d
    v = W.unit(UP + W.tangent_pair(d)[0] * 0.3)
    v = W.unit(v - n * float(v @ n))
    h = np.cross(v, n)
    for a in range(12):
        y = 190 - 36 * a
        wide = 150 * math.sqrt(max(0.05, 1 - ((a - 4.2) / 8.2) ** 2))
        for x in range(-3, 4):
            w.plate(d * 1010 + v * y + h * wide * x / 3 + n * 44 * math.cos(x * 0.42), W.unit(n + h * 0.35 * x), v, (wide / 3 * 0.92, 18, 33), GOLD if x == 0 or a < 2 else JADE if a % 2 else RUBY)
    for e in (-1, 1):
        ball(w, d * 1010 + v * 150 + h * 74 * e + n * 70, 30, v, W.BLUE, 20, 12)
        limb(w, [d * 1010 + v * 200 + h * 40 * e + n * 30, d * 1000 + v * 290 + h * 110 * e + n * 60], 9, GOLD, 26)
    w.part = "ammonite"
    d = at(-0.12, 5.35)
    n = -d
    h = np.cross(UP, n)
    pts = []
    for t in np.linspace(0, 1, 46):
        g = -4.5 * math.pi * t + 0.4
        r = 200 * math.exp(-1.75 * t)
        pts.append(d * 980 + (h * math.cos(g) + UP * math.sin(g)) * r)
    limb(w, pts, 62, lambda k, n_: RUBY if k % 2 else GOLD, 34, lambda t: math.exp(-1.7 * t))
    a = pts[0]
    for k in range(6):
        limb(w, [a, a + UP * 80 + h * (30 * (k - 2.5)), a + UP * 150 + h * (54 * (k - 2.5)) + n * 40], 13, JADE, 26, lambda t: 1.2 - 0.6 * t)
    ball(w, a + UP * 30 + n * 62, 24, UP, W.BLUE, 17, 11)


def rhino(w, c, look, size):
    """They wondered if there was any room."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    limb(b, [p(-70, 6), p(-36, 12), p(4, 10), p(34, 4)], 42, RUBY, 17, lambda t: 0.85 + 0.6 * t * (1 - t) * 1.6)
    limb(b, [p(40, 16), p(66, 8), p(92, -8)], 27, RUBY, 15, lambda t: 1.1 - 0.35 * t)
    limb(b, [p(92, 12), p(102, 34), p(100, 58)], 10, GOLD, 12, lambda t: 1.3 - 1.0 * t)
    limb(b, [p(74, 28), p(78, 44)], 7, GOLD, 10, lambda t: 1.2 - 0.7 * t)
    for e in (-1, 1):
        b.plate(p(74, 16, 24 * e), W.unit(s * e + f * 0.4), u, (9, 7, 9), W.BLUE)
        limb(b, [p(44, 40, 14 * e), p(42, 60, 18 * e)], 8, RUBY, 11)
        for x in (-46, 16):
            limb(b, [p(x, -22, 22 * e), p(x, -64, 22 * e)], 14, RUBY, 16)


def build(w):
    dodo(w)
    o = at(0, 0.55)
    tiger(w, o * 860 - UP * 30, -o + Z * 0.35)
    ledge(w, o * 860 - UP * 30, o, 178, RUBY)
    flyer(w, at(0.50, 1.02) * 900, -at(0, 1.02))
    o = at(0, 4.55)
    horns(w, o * 900 + UP * 60, -o)
    small(w)
    w.part = "rhino"
    side = np.cross(UP, DOOR)
    for e in (-1, 1):
        rhino(w, DOOR * 900 + side * 130 * e - UP * (40 if e > 0 else 70), -DOOR + side * 0.1 * e, 1.5 if e > 0 else 1.2)
    w.part = "suitcase"
    box(w, DOOR * 830 - UP * 110 + side * 10, side, UP, DOOR, (130, 90, 50), JADE)
    w.ring(DOOR * 830 - UP * 58 + side * 10, DOOR, 24, 9, 9, 8, GOLD, fill=0.93)
    ledge(w, DOOR * 910 - UP * 20, W.unit(DOOR * np.array([1, 0, 1])), 150, None, 3)
    w.part = "drip"
    for k in range(20):
        d = at(1.25 - 0.55 * ((k * 0.7549) % 1), math.tau * k * 0.5698)
        if d @ at(0.50, 1.02) > 0.88:
            continue
        a = d * 1130
        limb(w, [a, a - UP * (140 + 170 * ((k * 0.377) % 1))], 48, W.BLUE if k % 4 else JADE, 40, lambda t: 1.0 - 0.86 * t)
    rock(w, lambda d: d @ DOOR > math.cos(0.36 + 0.05 * math.sin(6 * math.atan2(d[1], d @ side))))
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ FACE > -0.25 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.30, -0.55)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "beak", "tuft", "book", "bib", "rhino", "suitcase", "tiger", "flyer", "horns", "trilobite", "ammonite", "ledge", "drip", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + X * 60 + UP * 60, UP * 0, UP, 120),
    "dodo": eye(FACE * 1010 + X * 160, -UP * 10, UP, 90),
    "rhinos": eye(X * 200 + Z * 960 + UP * 40, DOOR * 900, UP, 76),
    "tiger": eye(-X * 160 + Z * 960 + UP * 60, at(0, 0.62) * 860, UP, 84),
    "round": eye(-X * 620 - Z * 300 + UP * 160, X * 260 - Z * 940, UP, 112),
    "back": eye(-Z * 660 + X * 260 + UP * 330, UP * 0, UP, 118),
}
PARTS = {"nucleus": "Batroost", "membrane": "Fangs", "cytoplasm": ("Seafront", "layers"), "sky": "Lattice"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Harvestman", "Time"), ("Olm", "Space"), ("Isopod", "Mass"), ("Firefly", "Charge"))]
HIVES = []
