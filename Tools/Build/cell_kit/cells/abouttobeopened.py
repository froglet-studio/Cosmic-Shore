"""The inside of a fortune cookie, and the one who has to think of what to put."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, box, eye, floor, limb, loose, stare, turned

KEY = "abouttobeopened"
SEED = 1621
NAME = "You Are About to Be Opened"
DESCRIPTION = "The inside of a fortune cookie, on a saucer, with the bill. It is dark, and it is folded over, and it smells of vanilla. The core writes the fortunes. He has done this for thirty years, on a long piece of paper, with a very small pen. You will go on a journey. You will hear from an old friend. He has never met anybody that he has told, so he has no idea how it went. Tonight he cannot think of one. He has put You Have a Kind Face, and crossed it out, and he has done the lucky numbers, which are the easy bit. It has just got lighter in here. There are two thumbs on the roof. He would like it to be a good one. He has written, very quickly, Somebody Was Thinking of You, and it is true."
ORIGIN = {
    "maker": "paper, a pen, and somebody at the next table",
    "today": "a cell keeps a long message folded up small, and it means nothing until somebody opens it",
    "needs": "a folded shell with a crack along the top, a long curl of paper, and two very large thumbs",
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


CUT = ("thumb",)                                                # they come in from outside


def writer(w):
    """He cannot think of one."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.32 * e, 0.12, [(22, RUBY, 36), (58, W.BLUE, 34), (100, JADE, 30)])
        arc(w, FACE, UP, [(e * 0.12, 0.56), (e * 0.30, 0.50 + 0.08 * e), (e * 0.52, 0.42 + 0.10 * e)], 34, 34, RUBY, lift=506)
    arc(w, FACE, UP, [(-0.07, 0.14), (0, 0.17), (0.07, 0.14)], 26, 26, JADE, lift=512)
    w.part = "nose"
    ball(w, FACE * 520 - UP * 74, 44, UP, GOLD, 26, 14)
    w.part = "mouth"
    arc(w, FACE, UP, [(-0.18, -0.40), (-0.02, -0.36), (0.16, -0.42)], 30, 32, RUBY, lift=506)
    w.part = "visor"                                            # a green one
    for i in range(-8, 9):
        for j in range(3):
            x = 0.115 * i
            m = W.unit(FACE * math.cos(x) + side * math.sin(x))
            w.plate(m * (430 + 62 * j) + UP * (330 - 14 * j), W.unit(UP + m * 0.22), m, (54 + 5 * j, 20, 56), JADE)
    w.part = "arm"
    a = side * 440 - UP * 250 + FACE * 120
    b = side * 610 - UP * 380 + FACE * 420
    limb(w, [a, side * 690 - UP * 420 + FACE * 170, b], 40, GOLD, 34)
    ball(w, b, 58, UP, GOLD, 28, 13)
    w.part = "pen"
    limb(w, [b - side * 70 - UP * 110 + FACE * 90, b + side * 120 + UP * 210 - FACE * 60], 22, RUBY, 34)
    limb(w, [b - side * 105 - UP * 165 + FACE * 118, b - side * 72 - UP * 113 + FACE * 91], 13, W.BLUE, 24)


def paper(w):
    """Thirty years of it, once round the room."""
    w.part = "paper"
    P = []
    for k in range(61):
        t = k / 60
        lo = 0.95 - 4.9 * t
        la = -0.42 + 0.62 * t + 0.10 * math.sin(t * 19)
        P.append(at(la, lo) * (850 + 60 * math.sin(t * 11)))
    P = W.resample(P, 62)
    for k, (a, b) in enumerate(zip(P, P[1:])):
        q = (a + b) / 2
        go = W.unit(b - a)
        n = -W.unit(q)
        n = W.unit(n - go * float(n @ go))
        s = np.cross(go, n)
        w.part = "paper"
        w.plate(q, n, go, (150, 12, 58), W.BLUE)
        w.part = "ink"
        if k % 9 < 7:
            for r in (-1, 0, 1):
                if (k * 5 + r * 3) % 7 != 0:
                    w.plate(q + n * 17 + s * 42 * r, n, go, (16, 13, 40), RUBY if (k // 9) % 3 != 1 else JADE)
        elif k % 9 == 7:                                        # the lucky numbers, which are the easy bit
            for r in (-1, 0, 1):
                w.plate(q + n * 17 + s * 42 * r, n, go, (30, 14, 34), GOLD)


def thumbs(w):
    """It has just got lighter in here."""
    for e in (-1, 1):
        w.part = "thumb"
        base = UP * 1120 + X * 560 * e + Z * 330
        tip = UP * 660 + X * 250 * e + Z * 500
        limb(w, [base, UP * 930 + X * 470 * e + Z * 400, tip], 108, GOLD if e > 0 else JADE, 50)
        go = W.unit(tip - (UP * 930 + X * 470 * e + Z * 400))
        ball(w, tip, 106, go, GOLD if e > 0 else JADE, 44, 15, skip=lambda o, go=go: float(o @ go) < -0.05)
        m = W.unit(Z - go * float(Z @ go))
        for i in (-1, 0, 1):
            for j in (0, 1, 2):
                w.plate(tip + m * 126 + go * (30 - 52 * j) + np.cross(go, m) * 48 * i, m, go, (45, 18, 48), RUBY)


def drafts(w):
    """Crossed out."""
    w.part = "draft"
    for k in range(16):
        g = math.tau * k / 16 + 0.2
        c = W.unit(X * math.cos(g) + Z * math.sin(g) - UP * (0.75 + 0.35 * (k % 3))) * (800 + 50 * (k % 4))
        ball(w, c, 40 + 8 * (k % 3), W.unit(UP + X * math.sin(k)), (W.BLUE, W.BLUE, RUBY, W.BLUE, JADE)[k % 5], 26, 11)
    w.part = "fold"                                             # where it was folded over
    for r, team in ((1100, GOLD), (1040, GOLD)):
        for k in range(44):
            g = math.pi * (k + 0.5) / 44
            d = X * math.cos(g) + UP * math.sin(g)
            for e in (-1, 1):
                o = W.unit(d + Z * e * (0.10 if r == 1100 else 0.16) - Z * 0.25)
                if float(o @ UP) > 0.86:
                    continue
                w.plate(o * r, W.unit(o + Z * 0.6 * e), np.cross(Z, d), (62, 22, 74), team)


def build(w):
    writer(w)
    paper(w)
    thumbs(w)
    drafts(w)
    rock(w, lambda d: abs(float(d @ W.unit(Z + UP * 0.02)) + 0.05) < 0.13 and d[1] > 0.72, rows=30, wide=150)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > -0.25 else JADE if d[1] > 0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.55, -0.90)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "mouth", "visor", "arm", "pen", "thumb", "ink", "paper", "fold", "draft", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + UP * 0, UP * 60, UP, 122),
    "writer": eye(FACE * 1010 + UP * 10, UP * 10, UP, 104),
    "thumbs": eye(Z * 960 - UP * 160, UP * 720 + Z * 300, UP, 112),
    "paper": eye(-X * 640 + Z * 40 + UP * 260, -X * 500 - Z * 860 - UP * 60, UP, 112),
    "back": eye(X * 560 - Z * 560 + UP * 120, -X * 300 - Z * 900, UP, 112),
}
PARTS = {"nucleus": "Bud", "membrane": "Scales", "cytoplasm": ("Grain", "even"), "sky": "Nursery"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Weevil", "element": "Mass", "count": 4},
    {"species": "Ant", "element": "Time", "count": 4},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Koala", "element": "Space", "count": 4},
    {"species": "Clawfish", "element": "Mass", "count": 3},
]
HIVES = []
