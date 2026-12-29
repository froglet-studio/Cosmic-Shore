"""An orchestra pit, seen by the man with the triangle."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "fourhundredeleven"
SEED = 1301
NAME = "Four Hundred and Eleven"
DESCRIPTION = "The pit of an opera house, in the second act. The core is the triangle. That is to say, he plays it. He has one note to play this evening. It comes after four hundred and eleven bars of nothing at all, and it is the best note in the whole thing. If it is right nobody will notice, and if it is wrong they will never talk about anything else. He is on two hundred and eight. The tubas are asleep. There is a great deal going on up on the stage, by the sound of the feet. He has not taken his eyes off the conductor since a quarter to eight. The trombone has just leaned over, and asked him in a whisper what day it is."
ORIGIN = {
    "maker": "a composer who liked a quiet man",
    "today": "most of a cell spends most of its time waiting for its turn, and has to be ready",
    "needs": "a deep round pit, brass bells to fly in at, and a pair of very large feet overhead",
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


def player(w):
    """Two hundred and nine."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.29 * e, 0.14, [(22, RUBY, 36), (62, W.BLUE, 36), (96, JADE, 24)])
        arc(w, FACE, UP, [(e * 0.12, 0.52), (e * 0.30, 0.58), (e * 0.48, 0.50)], 26, 28, RUBY, lift=502)
    w.part = "nose"
    ball(w, spot(FACE, 0, -0.06, 505)[0], 46, UP, RUBY, 26, 14)
    w.part = "mouth"                                            # he is counting
    c, m = spot(FACE, 0, -0.38, 486)
    w.ring(c, m, 34, 24, 24, 11, RUBY, fill=0.93)
    w.part = "hair"
    for e in (-1, 1):
        for a in range(6):
            pts = [W.unit(UP * math.cos(x) + side * e * math.sin(x) + FACE * (0.52 - 0.22 * a)) * 474 for x in np.linspace(0.05, 1.12 + 0.05 * a, 9)]
            w.rod(pts, 66, 26, 52, RUBY, normal=lambda q: W.unit(q), fill=0.95)
    w.part = "tie"
    c = FACE * 440 - UP * 420
    for e in (-1, 1):
        for i in range(4):
            for j in range(-1 - i // 2, 2 + i // 2):
                w.plate(c + side * e * (52 + 42 * i) + UP * 40 * j, W.unit(FACE + side * e * 0.15), UP, (39, 24, 37), JADE)
    ball(w, c + FACE * 10, 36, UP, RUBY, 24, 14)
    w.part = "arm"
    for e in (-1, 1):
        s = W.unit(X * e * 0.92 - UP * 0.36) * 500
        p1, h = X * e * 690 - UP * 260 + Z * 170, X * e * (520 if e < 0 else 610) + UP * (330 if e < 0 else -330) + Z * (560 if e < 0 else 500)
        limb(w, [s, p1, h], 50, lambda k, n: GOLD if k == n - 1 else W.BLUE, 42, lambda t: 1.15 - 0.3 * t)
        ball(w, h + W.unit(h - p1) * 34, 48, UP, GOLD, 27, 14)
    w.part = "triangle"                                         # it hangs on a bit of string
    c = -X * 540 + UP * 130 + Z * 610
    p = [c + UP * 150, c - UP * 90 - X * 150, c - UP * 90 + X * 150]
    w.rod([c + UP * 220, p[0]], 7, 7, 30, RUBY, normal=Z, fill=0.95)
    for a, b in ((p[0], p[1]), (p[1], p[2]), (p[2], p[0] + (p[2] - p[0]) * 0.16)):
        w.rod([a + (b - a) * t for t in np.linspace(0.06, 0.94, 6)], 26, 26, 50, JADE, normal=Z, fill=0.96)
    a = X * 600 - UP * 270 + Z * 540
    w.rod([a - UP * 40 - X * 10, a + UP * 190 - X * 90], 16, 16, 46, JADE, normal=Z, fill=0.95)


def horn(w, c, look, r, team, long):
    """Asleep."""
    w.part = "horn"
    turned(w, c - look * long, look, [(0, r * 0.18), (long * 0.45, r * 0.24), (long * 0.75, r * 0.46), (long * 0.93, r * 0.80), (long, r), (long + 8, r * 1.04)], lambda t, f: team, course=38, pane=44, thick=14)


def somebody(w, c, look, coat, hair, size, reach, asleep=False):
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    limb(b, [p(0, -60), p(0, -10), p(2, 30), p(2, 50)], 30, coat, 16, lambda t: 1.2 - 0.35 * t)
    ball(b, p(6, 78), 24, u, GOLD, 13, 10)
    for k in range(9):                                          # it was tidy at a quarter to eight
        g = math.pi * k / 8
        o = u * math.sin(g) + s * math.cos(g)
        limb(b, [p(-2, 80) + o * 22, p(-8, 82) + o * 44], 8, hair, 12, lambda t: 1.1 - 0.6 * t)
    for e in (-1, 1):
        b.plate(p(29, 82, 9 * e), f, s, (3 if asleep else 9, 7, 10), RUBY if coat != RUBY else JADE)
        limb(b, [p(2, 42, 28 * e), p(30, 34 + 20 * reach, 44 * e), p(62, 50 + 50 * reach, 40 * e)], 10, coat, 14)
        ball(b, p(68, 54 + 52 * reach, 40 * e), 10, u, GOLD, 8, 6)
    b.plate(p(29, 66), f, s, (4, 7, 10), RUBY if coat != RUBY else JADE)
    return p, f, u, s


def pit(w):
    w.part = "conductor"
    o = at(0, 0.42)
    c = o * 850 + UP * 60
    p, f, u, s = somebody(w, c, W.unit(-o + Z * 0.4), RUBY, W.BLUE, 2.0, 0.9)
    b = Big(w, c, 2.0)
    b.rod([p(70, 104, 40), p(112, 150, 26)], 5, 5, 20, JADE, normal=f, fill=0.95)
    for e in (-1, 1):                                           # tails
        limb(b, [p(-24, -40, 14 * e), p(-44, -84, 18 * e), p(-46, -124, 20 * e)], 13, RUBY, 15, lambda t: 1.1 - 0.5 * t)
    w.part = "box"
    t = np.cross(UP, o)
    for i in range(-1, 2):
        for j in range(-1, 2):
            w.plate(c - UP * 200 + t * 92 * i + o * 84 * j, UP, o, (78, 40, 86), GOLD if (i + j) % 2 else JADE)
    for k, (lo, la, r, team) in enumerate(((-0.45, 0.10, 190, GOLD), (-1.05, -0.12, 160, GOLD), (-1.60, 0.12, 200, GOLD), (3.75, 0.05, 170, GOLD))):
        d = at(la, lo)
        look = W.unit(-d + UP * 0.45)
        horn(w, d * 800, look, r, team, 250)
        w.part = "horn"
        a = d * 800 - look * 240
        v = W.tangent_pair(look)[0]
        limb(w, [a, a - look * 60 + v * 40, a - look * 70 + v * 130, a + look * 60 + v * 176, a + look * 120 + v * 150], 34, team, 40)
    w.part = "kettle"
    for k, lo in enumerate((2.62, 3.06)):
        o = at(0, lo)
        c = o * 840 - UP * 330
        turned(w, c - UP * 150, UP, [(0, 40), (40, 130), (110, 182), (170, 190), (186, 196)], lambda t, f: RUBY if t < 0.86 else GOLD, course=40, pane=46, thick=16)
        for r in range(3):
            many = max(5, int(math.tau * (34 + 60 * r) / 58))
            for j in range(many):
                g = math.tau * (j + 0.5 * (r % 2)) / many
                q = X * math.cos(g) + Z * math.sin(g)
                w.plate(c + UP * 36 + q * (34 + 60 * r), UP, q, (math.tau * (34 + 60 * r) / many * 0.93, 10, 55), W.BLUE)
    w.part = "drummer"
    o = at(0, 2.84)
    somebody(w, o * 960 + UP * 60, -o, JADE, RUBY, 1.7, -0.5, True)
    w.part = "harp"
    o = at(0, 5.15 - math.pi / 2 + 0.75)
    t = np.cross(UP, o)
    c = o * 870 - UP * 60
    pts = [c - t * 170 - UP * 330, c - t * 200 + UP * 330]
    limb(w, pts, 30, JADE, 44)
    neck = [c - t * 200 + UP * 330, c - t * 90 + UP * 250, c + t * 40 + UP * 270, c + t * 170 + UP * 190]
    limb(w, neck, 30, JADE, 40)
    limb(w, [c + t * 170 + UP * 190, c + t * 40 - UP * 60, c - t * 170 - UP * 330], 40, JADE, 42)
    for k in range(9):
        x = -170 + 34 * k
        lo_y = -330 + (x + 170) * 1.42
        hi = np.interp(x, [-200, -90, 40, 170], [330, 250, 270, 190])
        if hi - lo_y > 90:
            w.rod([c + t * x + UP * (lo_y + 46), c + t * x + UP * (hi - 36)], 7, 7, 60, GOLD if k % 3 else RUBY, normal=o, fill=0.96)
    w.part = "stand"
    for k in range(8):
        d = at(-0.52 + 0.06 * (k % 2), math.pi / 2 + 0.62 + (math.tau - 1.24) * k / 7)
        o = W.unit(d * np.array([1, 0, 1]))
        t = np.cross(UP, o)
        c = d * 800
        n = W.unit(o * 0.8 + UP * 0.6)
        v = W.unit(UP - n * float(UP @ n))
        for i in (-1, 1):
            for j in (-1, 0, 1):
                w.plate(c + t * 39 * i + v * 44 * j, n, v, (74, 12, 41), W.BLUE)
            for j in range(3):
                w.plate(c + t * 39 * i + v * (38 - 36 * j) + n * 14, n, t, (7, 8, 56), RUBY)
        w.rod([c - UP * 70, c - UP * 210], 14, 14, 44, GOLD, normal=o, fill=0.95)


def stage(w):
    w.part = "stage"
    y = 800
    for r in range(3):
        rad = 520 + 98 * r
        many = int(math.tau * rad / 120)
        for k in range(many):
            g = math.tau * (k + 0.5 * (r % 2)) / many
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(o * rad + UP * y, UP, o, (math.tau * rad / many * 0.95, 22, 92), W.BLUE if r else GOLD)
    for k in range(22):                                         # footlights
        g = math.tau * k / 22
        o = X * math.cos(g) + Z * math.sin(g)
        ball(w, o * 470 + UP * (y + 6), 25, UP, JADE if k % 2 else GOLD, 19, 11)
    w.part = "feet"                                             # a great deal going on
    for e, (px, pz, lift, turn) in enumerate(((-190, -40, 0, 0.5), (190, -120, 60, -0.6))):
        f = W.unit(Z * math.cos(turn) + X * math.sin(turn))
        a = X * px + Z * pz + UP * (y + 34 + lift)
        limb(w, [a, a + UP * 70 - f * 8, a + UP * 130 - f * 40, a + UP * 215 - f * 60], 112, lambda k, n: RUBY if k < 4 else GOLD, 34, lambda t: 0.45 + 1.1 * t if t < 0.5 else 1.0 - 0.3 * (t - 0.5))
        for z in (-1, 1):
            w.rod([a + UP * 110 - f * 20 + np.cross(UP, f) * 100 * z, a + UP * 200 - f * 60 + np.cross(UP, f) * -80 * z], 22, 11, 34, RUBY, normal=f, fill=0.95)


def build(w):
    player(w)
    pit(w)
    stage(w)
    wall(w, team=lambda d: W.BLUE, hole=lambda d: d[1] > 0.70, rows=34, wide=150)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > -0.1 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.38, -0.16)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1100, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "mouth", "triangle", "tie", "arm", "hair", "conductor", "drummer", "feet", "horn", "kettle", "harp", "box", "stand", "stage", "wall")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1010 - X * 60 + UP * 40, UP * 30, UP, 120),
    "player": eye(FACE * 980, UP * 20, UP, 92),
    "conductor": eye(-X * 160 + Z * 960 + UP * 120, at(0.12, 0.42) * 850, UP, 84),
    "feet": eye(Z * 800 - UP * 60, UP * 860 - Z * 80, UP, 88),
    "brass": eye(X * 300 - Z * 700 + UP * 500, X * 200 - Z * 760 - UP * 100 + X * 300, UP, 110),
    "back": eye(-Z * 640 - X * 460 + UP * 200, UP * 0, UP, 116),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Fiddles", "cytoplasm": ("Concerto", "layers"), "sky": "Curtainup"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "TreeFrog", "element": "Time", "count": 4},
    {"species": "Scutiger", "element": "Charge", "count": 2},
    {"species": "Olm", "element": "Space", "count": 3},
    {"species": "Chameleon", "element": "Mass", "count": 3},
]
HIVES = []
