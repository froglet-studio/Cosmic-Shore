"""The middle of a termite mound, with a very long tongue feeling round it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "nobodyshake"
SEED = 1489
NAME = "Nobody Shake Hands With It"
DESCRIPTION = "The middle of a termite mound. The core is the queen. She was in the middle of a speech. It was a good one, and it was about how safe they all are now that the walls are finished. Then something came in at the door. It is long and it is red and it is going round the room, quite slowly, patting things. Nobody move, says the queen. It cannot see. Everybody has gone flat against the wall with a mushroom held in front. It has patted the table. It has patted the clock. It has just patted the new boy on the head, and the new boy was brought up to be polite. He has put out his hand and said how do you do."
ORIGIN = {
    "maker": "baked earth, mushrooms, and a long red tongue",
    "today": "a cell knows its visitors by touch, and a good many of them come in feeling their way",
    "needs": "a tall mud hall with a long red ribbon looping round it, and small people flat against the wall",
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


def ledge(w, c, o, down, team=None, wide=2, deep=(-1, 2)):
    """Somewhere to stand, `down` below c."""
    t = np.cross(UP, o)
    w.part = "ledge"
    for i in range(-wide, wide + 1):
        for j in range(deep[0], deep[1] + 1):
            w.plate(c - UP * down + t * 88 * i + o * 76 * j, UP, o, (82, 28, 70), team if team and (i + j) % 3 == 0 else W.BLUE)


def face(w, c, look, r, skin, ring, shut=False, open_=0):
    """A face on a ball: `open_` is how wide the mouth is."""
    p, f, u, s = loose(c, UP, look)
    ball(w, c, r, UP, skin, max(18, r * 0.36), 14)
    for e in (-1, 1):
        m = W.unit(f + s * 0.40 * e + u * 0.24)
        x = W.unit(np.cross(u, m))
        y = np.cross(m, x)
        q = c + m * (r + 9)
        if shut:
            for j in (-2, -1, 0, 1, 2):
                w.plate(q + x * r * 0.085 * j - y * r * 0.02 * j * j, m, x, (r * 0.07, 10, r * 0.085), ring)
            continue
        for a, team in ((0.06, ring), (0.17, W.BLUE), (0.27, ring)):
            many = max(5, int(round(math.tau * a * r / max(13, r * 0.10))))
            for k in range(many):
                g = math.tau * k / many
                o = x * math.cos(g) + y * math.sin(g)
                w.plate(q + o * a * r, m, o, (math.tau * a * r / many * 0.9, 11, r * 0.095), team)
    m = W.unit(f - u * 0.34)
    q = c + m * (r + 9)
    y = np.cross(m, s)
    if open_:
        many = max(6, int(math.tau * open_ / 18))
        for k in range(many):
            g = math.tau * k / many
            o = s * math.cos(g) + y * math.sin(g)
            w.plate(q + o * open_, m, o, (math.tau * open_ / many * 0.9, 16, r * 0.12), ring)
    else:
        for j in (-2, -1, 0, 1, 2):
            w.plate(q + s * r * 0.12 * j - y * r * -0.02 * j * j, m, s, (r * 0.09, 11, r * 0.115), ring)

DOOR = at(0.22, 0.34)
BOY = at(-0.16, 2.12) * 850


def queen(w):
    """Nobody move."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, W.unit(FACE + side * 0.0), UP, 0.36 * e, 0.16, [(28, RUBY, 40), (72, W.BLUE, 36), (112, JADE, 32)])
        arc(w, FACE, UP, [(e * 0.10, 0.44), (e * 0.32, 0.56), (e * 0.54, 0.50)], 30, 32, JADE, lift=506)
    w.part = "mouth"
    arc(w, FACE, UP, [(-0.26, -0.36), (-0.13, -0.30), (0, -0.36), (0.13, -0.30), (0.26, -0.36)], 34, 34, RUBY, lift=506)
    w.part = "crown"
    turned(w, UP * 400, UP, [(0, 236), (90, 250)], lambda t, q: JADE, course=44, pane=52, thick=22)
    for k in range(9):
        g = math.tau * (k + 0.25) / 9
        o = X * math.cos(g) + Z * math.sin(g)
        limb(w, [o * 250 + UP * 496, o * 272 + UP * 610], 30, JADE, 34, lambda t: 1.2 - 0.8 * t)
        ball(w, o * 278 + UP * 640, 24, UP, RUBY, 18, 10)
    w.part = "feeler"
    for e in (-1, 1):
        a = W.unit(UP * 0.62 + side * 0.62 * e + FACE * 0.55) * 484
        limb(w, [a, a * 1.32 + side * 40 * e, a * 1.42 + side * 190 * e + FACE * 60, a * 1.24 + side * 260 * e + FACE * 120], 20, GOLD, 32, lambda t: 1.2 - 0.5 * t)
    w.part = "arm"                                              # a finger to her lips
    s = W.unit(-side * 0.8 - UP * 0.55 + FACE * 0.2) * 486
    h = FACE * 580 - UP * 300 - side * 60
    limb(w, [s, -side * 500 - UP * 470 + FACE * 330, h], 38, GOLD, 36)
    ball(w, h, 42, UP, GOLD, 24, 12)
    limb(w, [h + UP * 30, h + UP * 170 + FACE * 10], 17, GOLD, 26)
    s = W.unit(side * 0.86 - UP * 0.45 + FACE * 0.2) * 486      # and the speech
    h = side * 600 - UP * 330 + FACE * 380
    limb(w, [s, side * 660 - UP * 430 + FACE * 180, h], 38, GOLD, 36)
    w.part = "speech"
    for i in range(-2, 3):
        for j in range(-3, 4):
            w.plate(h + side * 40 * i + UP * (60 + 40 * j) + FACE * 40, W.unit(FACE + UP * 0.3), UP, (38, 12, 38), JADE if j % 2 == 0 and abs(i) < 2 else W.BLUE)


def curve(pts, step):
    pts = [np.array(p, float) for p in pts]
    path = []
    for i in range(len(pts) - 1):
        a, b, c, d = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for j in range(30):
            t = j / 30
            path.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    path.append(pts[-1])
    out = [path[0]]
    for q in path[1:]:
        if np.linalg.norm(q - out[-1]) >= step:
            out.append(q)
    return out


def tongue(w):
    """Patting things."""
    w.part = "tongue"
    pts = [DOOR * 1090, DOOR * 900, at(0.08, -0.25) * 850, at(-0.22, -0.95) * 860, at(0.02, -1.65) * 850, at(0.30, -2.45) * 850, at(0.34, 2.95) * 860, at(0.24, 2.45) * 850, BOY + UP * 230 + Z * 10, BOY + UP * 128]
    line = curve(pts, 34)
    n = len(line)
    for k in range(n - 1):
        a, b = line[k], line[k + 1]
        t = W.unit(b - a)
        o = W.unit((a + b) / 2)
        r = 50 - 20 * k / n
        x = W.unit(np.cross(t, o))
        y = np.cross(x, t)
        many = 7 if r > 38 else 6
        for i in range(many):
            g = math.tau * (i + 0.5 * (k % 2)) / many
            m = x * math.cos(g) + y * math.sin(g)
            w.plate((a + b) / 2 + m * r, m, t, (math.tau * r / many * 0.93, 13, 32), RUBY)
    w.part = "snout"                                            # it is a long way back to the rest of it
    limb(w, [DOOR * 1120, DOOR * 980], 118, GOLD, 40, lambda t: 1.15 - 0.3 * t)


def termite(w, c, look, coat, k, hide=True):
    p, f, u, s = loose(c, UP, look)
    w.part = "termite"
    face(w, p(0, 66), look, 58, coat, RUBY if coat != RUBY else GOLD, shut=k % 3 == 1 and hide, open_=0 if k % 4 else 12)
    limb(w, [p(-6, 8), p(-10, -60), p(0, -128)], 44, lambda i, n: coat if i % 2 else W.BLUE, 30, lambda t: 0.9 + 0.35 * math.sin(math.pi * t))
    for e in (-1, 1):
        limb(w, [p(8, 118, 22 * e), p(14, 168, 40 * e), p(40, 190, 62 * e)], 7, coat, 24)
        if hide:
            limb(w, [p(4, -10, 44 * e), p(-4, -30, 116 * e), p(-10, 20, 168 * e)], 11, coat, 26)
        limb(w, [p(0, -120, 20 * e), p(10, -180, 26 * e)], 12, coat, 26)


def court(w):
    for k, (la, lo) in enumerate(((-0.10, -0.05), (0.26, -0.62), (0.22, -1.25), (-0.26, -1.55), (-0.12, -2.15), (0.02, 3.50), (-0.18, 2.88), (0.10, 1.90 + 0.62))):
        d = at(la, lo)
        o = at(0, lo)
        termite(w, d * 1000, W.unit(-o + Z * 0.2), (JADE, GOLD)[k % 2], k)
    p, f, u, s = loose(BOY, UP, W.unit(Z * 0.8 + X * 0.6))
    termite(w, BOY, f, JADE, 2, hide=False)                     # brought up to be polite
    w.part = "termite"
    limb(w, [p(10, -10, -44), p(70, 0, -90), p(110, 60, -80)], 12, JADE, 26)
    limb(w, [p(10, -10, 44), p(30, -60, 80), p(40, -110, 70)], 12, JADE, 26)
    ledge(w, BOY, at(0, 2.12), 196, None, 2, (-1, 2))


def hall(w):
    w.part = "mushroom"
    for k in range(16):
        lo = math.tau * (k + 0.5) / 16
        la = (-0.52, 0.62)[k % 2] + 0.05 * math.sin(k * 2.7)
        d = at(la, lo)
        if d @ DOOR > 0.92 or d @ Z > 0.9:
            continue
        a = d * 1070
        q = d * (930 - 30 * math.sin(k))
        limb(w, [a, q], 18, W.BLUE, 40)
        turned(w, q, W.unit(-d + UP * 0.6), [(0, 74), (24, 66), (48, 40), (60, 8)], lambda t, g, k=k: (GOLD, JADE)[k // 2 % 2], course=26, pane=34, thick=12)
    w.part = "rib"
    for k in range(12):                                         # finished walls
        lo = math.tau * k / 12
        for j in range(21):
            la = -1.15 + 2.3 * j / 20
            d = at(la, lo + 0.12 * math.sin(3 * la + k))
            if d @ DOOR > 0.94:
                continue
            w.plate(d * 1064, d, W.unit(UP - d * d[1]), (46, 44, 116), W.BLUE)


def build(w):
    queen(w)
    tongue(w)
    court(w)
    hall(w)
    wall(w, hole=lambda d: d @ DOOR > math.cos(0.17) or any(d @ at((-0.40, 0.42)[k % 2], math.tau * (k + 0.5) / 12 + 0.03) > math.cos(0.075) for k in range(12)), rows=36, wide=130)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > -0.1 else JADE if d[1] > -0.45 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.92, -0.84)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "crown", "arm", "speech", "feeler", "tongue", "termite", "snout", "mushroom", "ledge", "rib", "wall")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + UP * 50, UP * 20, UP, 122),
    "queen": eye(FACE * 1020 + UP * 40, UP * 40, UP, 100),
    "boy": eye(X * 180 + Z * 960 + UP * 40, BOY + UP * 60, UP, 92),
    "door": eye(-X * 160 + Z * 960 + UP * 20, DOOR * 940, UP, 92),
    "court": eye(X * 560 + Z * 380 + UP * 60, X * 440 - Z * 900, UP, 112),
    "round": eye(-X * 560 - Z * 300 + UP * 60, X * 200 - Z * 960 + UP * 40, UP, 112),
}
PARTS = {"nucleus": "Anthill", "membrane": "Mudflat", "cytoplasm": ("Foragers", "layers"), "sky": "Tissue"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "AntLion", "element": "Mass", "count": 4},
    {"species": "Ant", "element": "Time", "count": 4},
    {"species": "Gecko", "element": "Charge", "count": 4},
    {"species": "DesertLocust", "element": "Space", "count": 4},
    {"species": "Anteater", "element": "Mass", "count": 3},
]
HIVES = []
