"""A sea cave with three sirens in it, and a ship going past without any trouble."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "speakingvoice"
SEED = 1361
NAME = "She Has a Lovely Speaking Voice"
DESCRIPTION = "A cave in the rocks, on the way to nearly everywhere. Three sirens live in it. They sit, and they sing, and sailors who hear them forget their wives and steer straight on to the stones. That is how it has always gone. The core is the youngest. She started on Monday. There has not been a wreck since. The ships still come in close, and then they put the oars out and go round at a very good speed, and wave. Her sisters have been kind. They have asked if she has ever thought of the harp. She has shut her eyes, and she is going for the high one. Down in the boat a man has taken the wax out of his ears, to be polite, and is putting it back."
ORIGIN = {
    "maker": "the sea, two proud sisters and one with no idea",
    "today": "cells call to one another all day, and mostly it is a help",
    "needs": "a cave with the tide in, a boat hurrying by, and notes that do not hang straight",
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

MOUTH = W.unit(-X * 0.72 + Z * 0.60 + UP * 0.05)


def boat(w, c, go, team):
    """With the lamp turned down."""
    p, f, u, s = loose(c, UP, go)
    w.part = "boat"
    for a in range(4):
        for e in (-1, 1):
            pts = [p(x, -70 + 40 * a + 60 * (abs(x) / 270) ** 3, e * (46 + 24 * a) * math.sqrt(max(0.0, 1 - (x / (262 + 10 * a)) ** 2))) for x in np.linspace(-258, 258, 15)]
            w.rod(pts, 36, 12, 48, GOLD if a == 3 else team, normal=lambda q, e=e: W.unit(s * e - u * 0.35), fill=0.94)
    for x in (-110, 40):
        w.plate(p(x, 10), u, s, (46, 12, 170), W.BLUE)
    for e in (-1, 1):
        w.rod([p(0, 60, 70 * e), p(-60, -40, 250 * e)], 14, 14, 50, GOLD, normal=u, fill=0.95)
        w.plate(p(-72, -62, 280 * e), f, s * e - u * 0.35, (44, 10, 74), GOLD)


def siren(w):
    """She is going for the high one."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):                                           # shut
        arc(w, FACE, UP, [(e * (0.30 + 0.17 * math.cos(g)), 0.12 + 0.12 * math.sin(g)) for g in np.linspace(math.pi, 0, 7)], 30, 28, RUBY, lift=500)
        for k in range(4):
            g = math.pi * (0.22 + 0.19 * k)
            q, m = spot(FACE, e * (0.30 + 0.23 * math.cos(g)), 0.12 + 0.18 * math.sin(g), 500)
            q0, _ = spot(FACE, e * 0.30, 0.10, 500)
            w.plate(q, m, W.unit(q - q0), (13, 20, 40), RUBY)
        arc(w, FACE, UP, [(e * 0.14, 0.52), (e * 0.32, 0.58), (e * 0.50, 0.46)], 22, 26, RUBY, lift=502)
    w.part = "mouth"
    stare(w, FACE, UP, 0, -0.34, [(22, W.BLUE, 36), (60, W.BLUE, 34), (100, RUBY, 36)])
    w.part = "cheek"
    for e in (-1, 1):
        q, m = spot(FACE, 0.62 * e, -0.16, 484)
        for r in (18, 48):
            many = max(5, int(math.tau * r / 30))
            for k in range(many):
                g = math.tau * k / many
                w.plate(q + (W.unit(np.cross(UP, m)) * math.cos(g) + UP * math.sin(g)) * r, m, UP, (24, 16, 26), RUBY)
    w.part = "hair"
    for k in range(17):
        x = 0.185 * (k - 8)
        o = W.unit(UP * math.cos(x) + side * math.sin(x) - FACE * 0.12)
        e = 1 if k > 8 else -1
        a = o * 490
        out = side * e * (150 + 24 * abs(k - 8))
        pts = [W.unit(UP + FACE * 0.30) * 484, W.unit(W.unit(UP + FACE * 0.30) + o * 1.2) * 505, a * 1.05, a * 1.02 + out * 0.6 - UP * 150, a * 0.98 + out * 1.3 - UP * 330 + X * 26 * math.sin(k * 1.3), a * 0.96 + out * 1.1 - UP * 520]
        limb(w, pts, 33, JADE if k % 4 else GOLD, 46, lambda t: 1.1 - 0.45 * t)
    w.part = "arm"
    for e in (-1, 1):
        s = W.unit(X * e * 0.86 - UP * 0.50 + Z * 0.1) * 490
        h = X * 640 + UP * 250 + Z * 470 if e > 0 else -X * 130 - UP * 500 + Z * 520
        limb(w, [s, X * 690 - UP * 130 + Z * 200 if e > 0 else -X * 470 - UP * 560 + Z * 230, h], 42, GOLD, 40, lambda t: 1.15 - 0.35 * t)
        for j in range(4):
            v = W.unit(Z * 0.4 + UP * (0.5 + 0.2 * j) + X * e * (0.6 - 0.3 * j))
            limb(w, [h + v * 26, h + v * 100], 12, GOLD, 25)


def note(w, c, look, team, bend, size):
    """They do not hang straight."""
    s = np.cross(UP, look)
    u = W.unit(UP + s * bend)
    ball(w, c, 50 * size, u, team, 26 * size, 13)
    top = c + s * 44 * size + u * 200 * size
    limb(w, [c + s * 44 * size, c + s * 44 * size + u * 110 * size + s * 40 * bend, top], 11 * size, team, 30)
    limb(w, [top, top + s * 60 * size - UP * 50 * size, top + s * 66 * size - UP * 130 * size], 17 * size, team, 28, lambda t: 1.2 - 0.6 * t)


def sister(w, c, look, robe, hair, size):
    """Very kind about it."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    w.part = "sister"
    limb(b, [p(40, -70), p(24, -48), p(-6, -36), p(0, 0), p(2, 46)], 30, robe, 15, lambda t: 1.15 - 0.4 * t)
    ball(b, p(4, 76), 24, u, GOLD, 13, 10)
    for k in range(9):
        g = math.pi * (k / 8)
        d = u * math.sin(g) + s * math.cos(g)
        limb(b, [p(0, 78) + d * 22, p(-10, 60) + d * 40, p(-14, 10) + d * 42 - u * 10], 9, hair, 14)
    for e in (-1, 1):                                           # with a finger in each ear
        limb(b, [p(4, 38, 28 * e), p(16, 48, 62 * e), p(6, 78, 34 * e)], 9, GOLD, 13)
        b.plate(p(27, 82, 9 * e), f, s, (4, 7, 11), RUBY)
        for j in range(4):                                      # there are wings. There always were
            b.plate(p(-34 - 8 * j, 40 - 13 * j, e * (30 + 19 * j)), W.unit(-f + s * 0.3 * e), W.unit(u * 0.8 + s * e * 0.7), (17, 7, 62 - 7 * j), W.BLUE if j % 2 else robe)
    for k in range(-1, 2):
        b.plate(p(27, 66 + 2 * abs(k), 7 * k), f, s, (5, 7, 7), RUBY)


def sailor(w, c, look, coat, waxed):
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, 1.5)
    limb(b, [p(0, -30), p(2, 16), p(2, 46)], 28, lambda k, n: coat if k % 2 else W.BLUE, 13, lambda t: 1.1 - 0.25 * t)
    ball(b, p(4, 76), 24, u, GOLD, 13, 10)
    turned(b, p(2, 92), u, [(0, 27), (8, 28), (12, 16), (16, 6)], lambda t, q: coat, course=9, pane=13, thick=7)
    for e in (-1, 1):
        b.plate(p(28, 80, 9 * e), f, u, (8, 7, 10), RUBY)
        ball(b, p(4, 78, 30 * e), 9, u, JADE, 7, 6)
        limb(b, [p(4, 38, 26 * e), p(24, 40, 50 * e), p(10, 74, 46 * e) if waxed else p(60, 30, 40 * e)], 9, coat, 13)


def cave(w):
    w.part = "note"
    for k, (la, lo, bend) in enumerate(((0.62, 1.35, 0.5), (0.52, 0.42, -0.7), (0.30, -0.22, 0.9), (0.46, -0.95, -0.4), (0.32, -1.75, 0.8), (0.50, 3.95, -0.8), (0.36, 3.30, 0.6))):
        d = at(la, lo)
        note(w, d * 870, W.unit(-d * np.array([1, 0, 1])), (GOLD, RUBY, JADE)[k % 3], bend, 1.15)
    w.part = "drip"
    for k in range(18):
        d = at(1.25 - 0.40 * ((k * 0.7549) % 1), math.tau * k * 0.5698)
        a = d * 1130
        limb(w, [a, a - UP * (130 + 120 * ((k * 0.377) % 1))], 46, W.BLUE, 40, lambda t: 1.0 - 0.86 * t)
    w.part = "sea"
    for a in range(12):
        x = -960 + 165 * a
        for b in range(18):
            z = -1000 + 118 * b
            y = -690 + 30 * math.sin(b * 0.9 + a * 0.7) + 14 * math.sin(a * 2.1)
            q = X * (x + 26 * math.sin(b * 0.7)) + Z * z + UP * y
            if np.linalg.norm(q) < 1050:
                w.plate(q, W.unit(UP + Z * 0.25 * math.cos(b * 0.9 + a * 0.7)), Z, (44, 14, 108), JADE if (a + b // 3) % 3 == 0 else W.BLUE)


def build(w):
    siren(w)
    c = MOUTH * 820 - UP * 540
    go = W.unit(np.cross(UP, MOUTH) * 0.8 + MOUTH * 0.5)
    boat(w, c, go, RUBY)
    w.part = "sailor"
    sailor(w, c + UP * 80 + go * 90, -MOUTH + UP * 0.1, RUBY, True)
    sailor(w, c + UP * 80 - go * 110, go, JADE, False)
    for lo, robe, hair in ((0.42, RUBY, JADE), (-0.62, JADE, RUBY)):
        o = at(0, lo)
        c = o * 860 - UP * 150
        sister(w, c, -o + Z * 0.45, robe, hair, 1.9)
        ledge(w, c, o, 156)
    cave(w)
    rock(w, lambda d: d @ MOUTH > math.cos(0.50 + 0.06 * math.sin(7 * math.atan2(d[1], d[2]))))
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > 0.0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.10, -0.42)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "cheek", "arm", "sailor", "boat", "sister", "hair", "note", "ledge", "drip", "sea", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + X * 40 + UP * 60, -UP * 20, UP, 120),
    "siren": eye(FACE * 1000, UP * 10, UP, 94),
    "boat": eye(X * 200 + Z * 960 - UP * 160, MOUTH * 820 - UP * 440, UP, 84),
    "sister": eye(-X * 160 + Z * 970 + UP * 30, at(-0.12, 0.42) * 860, UP, 84),
    "notes": eye(X * 560 - Z * 330 - UP * 200, -X * 100 - Z * 900 + UP * 330, UP, 110),
    "back": eye(-Z * 860 - X * 60 + UP * 60, UP * 0, UP, 118),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Cavehunt", "cytoplasm": ("Onlyatlowtide", "streams"), "sky": "Lookout"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Olm", "Space"), ("Isopod", "Mass"), ("Firefly", "Charge"), ("Harvestman", "Time"))]
HIVES = []
