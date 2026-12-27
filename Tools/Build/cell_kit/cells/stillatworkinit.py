"""A telephone exchange in Indianapolis, in October 1930, on the way round."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "stillatworkinit"
SEED = 5158
NAME = "Nobody Spilt Any Coffee"
DESCRIPTION = "The telephone company wanted a bigger building, and the old one was in the way. It was eight floors high. They were going to knock it down, but six hundred people were working in it, and if they stopped then nobody in the whole state could ring anybody up. So somebody said, why don't we just move it over a bit. They put it up on rollers. They had eighteen men with jacks, and a man blew a whistle, and every time that he blew it they all did six pumps, and the whole thing went three eighths of an inch. It went fifty feet to the south. Then it went round the corner, to face the other way. It took a month. Nobody had to stop. The gas was still on, and the water was still on, on long bendy pipes, and the lift was going. The front door had a little bridge that slid along. You went in to work by one street and you came home by another one. The ladies on the switchboards said that they had not noticed. One of them had been wondering why the sun was on the other side. The core is a cup of coffee. It is right in the middle, it has been there since the second of October, and it is the only thing in the building that anybody was worried about. Look at it. It is dead flat."
ORIGIN = {
    "maker": "a man who said why don't we just move it over a bit",
    "today": "if everybody pushes at the same time then it is quite easy",
    "needs": "a round telephone room cut open so that you can see under its floor, a wall of switchboards with hundreds of little lamps and holes and crossing cords, ladies in headsets on tall stools with their backs to you, tall windows with the street going slowly past, a clock, a lift, filing drawers, then under the floor row after row of steel rollers on rails, stacks of timber, men with long jack handles all pumping together, a man with a whistle, bendy pipes, and in the middle an enormous white cup and saucer with a blue stripe, a spoon, a handle, and coffee that is perfectly flat, with a curl of steam",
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


def skin(w, team, bump=lambda d: 0.0, count=2600, size=(76, 15, 84), hole=lambda d: d @ Z > 0.80, rough=0.10, seed=1, base=1140):
    """The rock itself, in rough plates."""
    r = np.random.default_rng(seed)
    for d in W.fibonacci(count):
        if not hole(d):
            n = W.unit(d + r.normal(0, rough, 3))
            w.plate(d * (base - bump(d)), n, line(n, 5 * d[0] + 3 * d[1]), size, team(d))


def person(w, foot, up, fwd, coat, legs=W.BLUE, k=1.0, arms=((0.7, -0.5), (0.7, -0.5))):
    """Somebody about ninety tall. arms = (forward, up) of each hand from the shoulder."""
    p, f, u, s = loose(foot, up, fwd)
    for e in (-1, 1):
        limb(w, [p(0, 0, 9 * e * k), p(2 * k, 34 * k, 8 * e * k)], 7 * k, legs, 18 * k)
    limb(w, [p(0, 34 * k, 0), p(0, 68 * k, 0)], 14 * k, coat, 18 * k, lambda t: 1.1 - 0.2 * t)
    ball(w, p(2 * k, 84 * k, 0), 11 * k, up, GOLD if coat != GOLD else RUBY, 13 * k, 6 * k)
    for e, (a, b) in zip((-1, 1), arms):
        limb(w, [p(0, 62 * k, 14 * e * k), p(16 * a * k, (62 + 16 * b) * k, 18 * e * k), p(36 * a * k, (62 + 34 * b) * k, 13 * e * k)], 5 * k, coat, 15 * k)

def courses(w, team, lo=-math.pi / 2, hi=math.pi / 2, base=1126, tall=82, wide=86, thick=16, hole=lambda d: False, bump=lambda d: 0.0):
    """Rock in level courses."""
    rows = max(2, int((hi - lo) * base / tall))
    for i in range(rows):
        la = lo + (hi - lo) * (i + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * base / wide))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            if d @ Z < 0.80 and not hole(d):
                w.plate(d * (base - bump(d)), d, np.cross(UP, d), (tall * 0.93, thick, wide * 0.93), team(d, i, k))


def on_(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def round_eye(w, x, y, rings, lift=505):
    """Rings laid on the core's face, from the outside in: (radius, width, team)."""
    p, n = spot(FACE, x, y, lift)
    for R, b, t in rings:
        w.ring(p, n, R, 24, b, max(6, int(math.tau * R / 30)), t)


def coat(w, colour, count=1150, r=496, size=(37, 14, 50), along=lambda d: np.cross(UP, d) + 1e-3 * X):
    """The core's own skin: colour(x, y, d) gives a team or None, x and y in radians on its face."""
    side = np.cross(UP, FACE)
    for d in W.fibonacci(count):
        y = math.asin(max(-1.0, min(1.0, d @ UP)))
        x = math.atan2(d @ side, d @ FACE)
        t = colour(x, y, d)
        if t is not None:
            g = along(d)
            w.plate(d * r, d, W.unit(g - d * (g @ d)), size, t)

def man(w, c, fwd, coat_, k=1.0, face=W.BLUE, hands=((0.9, 0.2), (0.9, 0.2)), legs=W.BLUE, bare=False):
    """Three hundred tall, and stout."""
    p, f, u, s = loose(c, UP, fwd)
    for e in (-1, 1):
        w.rod([p(0, 6 * k, 30 * e * k), p(0, 116 * k, 26 * e * k)], 48 * k, 48 * k, 40 * k, legs, normal=f); w.plate(p(18 * k, 9 * k, 32 * e * k), u, f, (44 * k, 18 * k, 78 * k), RUBY if not bare else legs)
    for j in range(4):
        for e in (-1, 1):
            w.plate(p(24 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_); w.plate(p(-22 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_)
    ball(w, p(4 * k, 296 * k), 42 * k, u, face, 22 * k, 12 * k)
    for e in (-1, 1):
        w.plate(p(46 * k, 304 * k, 15 * e * k), f, u, (11 * k, 9 * k, 14 * k), GOLD if face == RUBY else RUBY)
    w.plate(p(50 * k, 290 * k), f, u, (13 * k, 14 * k, 14 * k), coat_)
    for e, (a, b) in zip((-1, 1), hands):
        w.rod([p(0, 240 * k, 66 * e * k), p(52 * a * k, (240 + 52 * b) * k, 74 * e * k), p(120 * a * k, (240 + 120 * b) * k, 46 * e * k)], 30 * k, 30 * k, 34 * k, coat_, normal=u + 0.3 * f)
    return p, f, u, s



def pan(w, c, n, a, la, lb, team, s=74, thick=16):
    """A flat side of something, in panels: la along a, lb across."""
    n = W.unit(n); a = W.unit(a); b = np.cross(n, a); i = max(1, round(la / s)); j = max(1, round(lb / s))
    for x in range(i):
        for y in range(j):
            w.plate(np.asarray(c, float) + a * la * ((x + 0.5) / i - 0.5) + b * lb * ((y + 0.5) / j - 0.5), n, a, (lb / j * 0.93, thick, la / i * 0.93), team(x, y) if callable(team) else team)



FL = -430.0
PIT = -760.0


def cup(w):
    """It is dead flat."""
    TOP = 250.0
    w.part = "cup"
    rows = 17
    for i in range(rows):
        t = (i + 0.5) / rows; y = -468 + (TOP + 468) * t; R = 238 + 306 * min(1, (t * 1.06) ** 0.52); R = max(R, math.sqrt(max(0, 492 ** 2 - y * y)) + 4); m = int(math.tau * R / 66); nn = 0.6 * (1 - t) ** 1.5
        tt = GOLD if i in (12, 14) else JADE if i == 13 else W.BLUE
        for k in range(m):
            a = math.tau * (k + 0.5 * (i % 2)) / m; o = on_(a, 0, 1); w.plate(on_(a, y, R), W.unit(o - UP * nn), np.cross(UP, o), (44, 22, math.tau * R / m * 0.93), tt)
    w.part = "rim"
    w.ring(UP * (TOP + 12), UP, 552, 44, 34, 58, GOLD)
    w.part = "coffee"
    for R in range(478, 545, 1000):
        pass
    for q, R in enumerate((524, 482, 446)):
        m = int(math.tau * R / 62)
        for k in range(m):
            a = math.tau * (k + 0.5 * (q % 2)) / m; y = 205 if R > 470 else 214; w.plate(on_(a, max(y, math.sqrt(max(0, 470 ** 2 - (R - 18) ** 2)) + 4), R), UP, on_(a + math.pi / 2, 0, 1), (38, 12, math.tau * R / m * 0.93), RUBY)
    w.part = "top of the coffee"
    for d in W.fibonacci(900):
        if d[1] > 0.47:
            t_ = np.cross(UP, d); w.plate(d * 484, d, t_, (44, 14, 47), RUBY)
    w.part = "handle"
    P = [np.array([(520 + 250 * math.sin(math.pi * t) ** 0.8), 160 - 420 * t, 120.0 + 60 * t]) for t in np.linspace(0.02, 0.98, 14)]
    w.rod(P, 84, 50, 60, W.BLUE, normal=Z); w.rod([p + Z * 32 for p in P], 24, 14, 60, GOLD, normal=Z)
    w.part = "steam"
    for e in (-1, 0, 1):
        w.rod([np.array([190.0 * e + 62 * math.sin(4.5 * t + e), 520 + 330 * t, 60.0 * e]) for t in np.linspace(0, 1, 12)], 40, 12, 32, JADE, normal=Z, taper=lambda t: 1.1 - 0.6 * t)
    w.part = "saucer"
    for q, (R, y) in enumerate(((330, -496), (410, -480), (490, -458), (566, -430), (636, -396))):
        m = int(math.tau * R / 84); w.part = "saucer"
        for k in range(m):
            a = math.tau * k / m; o = on_(a, 0, 1); w.plate(on_(a, y, R), W.unit(UP - o * 0.32), np.cross(UP, o), (76, 18, math.tau * R / m * 0.94), (W.BLUE, W.BLUE, JADE, W.BLUE, GOLD)[q])
    w.part = "spoon"
    c = np.array([-330.0, -352.0, 520.0]); d = W.unit(X * 0.95 + Z * 0.15 + UP * 0.10); w.rod([c - d * 150, c + d * 170], 28, 17, 54, GOLD, normal=UP); ball(w, c - d * 206, 50, UP, GOLD, 26, 12, tall=0.5)


def exchange(w):
    n = 44; TT = (GOLD, JADE, RUBY)
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1); t = on_(a + math.pi / 2, 0, 1)
        if math.sin(a) > 0.74:
            continue
        R = 960; wd = math.tau * R / n
        for j in range(4):
            y = -330 + 110 * j; w.part = "switchboard"; w.plate(on_(a, y, R), o, UP, (wd * 0.96, 22, 104), W.BLUE)
            w.part = "lamp and hole"
            for e in range(4):
                for v in range(3):
                    if (k * 5 + e * 3 + v * 7 + j) % 3:
                        w.plate(on_(a, y - 34 + 34 * v, R - 20) + t * wd * (-0.33 + 0.22 * e), o, UP, (13, 12, 13), TT[(k + e * 2 + v + j * 3) % 3])
        w.part = "cord"
        if k % 2:
            j2 = (k * 7) % 5 - 2; P = [on_(a, -330 + 230 * t2, R - 50 - 50 * math.sin(math.pi * t2)) + t * wd * j2 * t2 * 0.7 for t2 in np.linspace(0, 1, 7)]; w.rod(P, 10, 10, 50, TT[k % 3], normal=o)
        w.part = "shelf"; w.plate(on_(a, -396, R - 50), UP, t, (110, 15, wd * 0.88), GOLD)
        w.part = "window"
        for j in range(5):
            y = 142 + 118 * j; R2 = min(975, math.sqrt(1105 ** 2 - (y + 60) ** 2) - 14)
            if k % 4 in (0, 1) and j < 4:
                w.plate(on_(a, y, R2), o, UP, (math.tau * R2 / n * 0.90, 9, 112), JADE if (k // 4 + j) % 3 == 0 else W.BLUE); w.plate(on_(a, y - 58, R2 - 12), o, t, (13, 15, math.tau * R2 / n * 0.92), GOLD)
            else:
                w.plate(on_(a, y, R2), o, t, (110, 18, math.tau * R2 / n * 0.95), W.BLUE)
    w.part = "floor"
    for R in range(690, 1000, 84):
        m = int(math.tau * R / 96)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 84) % 2)) / m
            if math.sin(a) < 0.30:
                w.plate(on_(a, FL - 14, R), UP, on_(a, 0, 1), (90, 18, 79), W.BLUE)
    w.part = "edge of the floor"
    for k in range(60):
        a = math.tau * k / 60
        if True:
            w.plate(on_(a, FL - 42, 672), on_(a, 0, 1), UP, (66, 20, 38), RUBY if k % 2 else GOLD)
    H = (0.62, 0.28, -0.05, -0.38, math.pi - 0.62, math.pi - 0.28, math.pi + 0.05, math.pi + 0.38, -1.1, -1.57, -2.05)
    for q, a in enumerate(H):
        c = on_(a, FL, 845); o = on_(a, 0, 1); s = np.cross(UP, o); w.part = "tall stool"
        for e in range(3):
            g = math.tau * e / 3; w.rod([c + on_(g, 4, 30), c + on_(g, 86, 16)], 12, 12, 40, GOLD, normal=on_(g, 0, 1))
        w.part = "lady who has not noticed"
        tt = (RUBY, JADE)[q % 2]
        for j in range(3):
            w.ring(c + UP * (104 + 36 * j), UP, (42, 32, 38)[j], 34, 26, 9, tt)
        ball(w, c + UP * 236, 30, UP, GOLD, 19, 12); w.plate(c + UP * 262 - o * 20, UP, s, (44, 22, 48), RUBY if tt == JADE else JADE)
        for e in (-1, 1):
            w.ring(c + UP * 234 + s * 36 * e, s, 13, 13, 12, 7, W.BLUE); w.rod([c + UP * 200 + s * 40 * e, c + UP * 176 + s * 58 * e + o * 26, c + UP * (190 + 40 * (q % 3)) + s * 34 * e + o * 78], 18, 18, 34, tt, normal=UP)


def under(w):
    w.part = "roller"
    for i in range(-4, 5):
        for z in (330, 520, 700, 120, -110, -330, -540):
            x = 136.0 * i
            if x * x + z * z < 800 ** 2 and math.sqrt(x * x + z * z + 600 ** 2) < 1080:
                for e in (-1, 1):
                    w.rod([np.array([x - 52, -575.0, z + 46.0 * e]), np.array([x + 52, -575.0, z + 46.0 * e])], 42, 42, 50, GOLD if e > 0 else JADE, normal=UP)
    w.part = "rail"
    for x in (-544, -408, -272, -136, 0, 136, 272, 408, 544):
        for y in (-534, -616):
            L = min(740, math.sqrt(max(0, 1070 ** 2 - y * y - (abs(x) + 60) ** 2)) - 10); m = int(2 * L / 130)
            for q in range(m):
                w.plate(np.array([float(x), float(y), -L + 2 * L * (q + 0.5) / m]), UP, Z, (30 if y > -600 else 104, 17, 2 * L / m * 0.94), W.BLUE)
    w.part = "timber"
    for i in range(-3, 4):
        for j, z in enumerate((620, 380, 140, -100, -340)):
            x = 170.0 * i; 
            for h in range(2):
                y = -652 - 40 * h
                if math.sqrt(x * x + z * z + y * y) < 960:
                    for e in (-1, 1):
                        ax = X if h % 2 else Z; w.plate(np.array([x, y, float(z)]) + (Z if h % 2 else X) * 44 * e, UP, ax, (36, 34, 138), RUBY if (i + j) % 2 else W.BLUE)
    w.part = "man with a jack"
    for q, (x, z) in enumerate(((-330, 800), (330, 800), (-560, 640), (560, 640), (-120, 850), (120, 850))):
        c = np.array([float(x), PIT + 70, float(z)]); f = W.unit(-c * np.array([1, 0, 1])); s = np.cross(UP, f); k = 0.78
        man(w, c, W.unit(f + s * 0.8), (JADE, RUBY)[q % 2], k, GOLD, ((0.9, 0.5), (0.9, 0.5)), W.BLUE)
        w.part = "man with a jack"
    w.part = "bendy pipe"
    for e in (-1, 1):
        w.rod([np.array([e * (690 + 60 * math.sin(9 * t)), -470 - 190 * t, 300.0 + 220 * t]) for t in np.linspace(0, 1, 13)], 36, 36, 34, JADE, normal=Z)


def build(w):
    cup(w)
    exchange(w)
    under(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cup", "rim", "coffee", "top of the coffee", "handle", "steam", "saucer", "spoon", "switchboard", "lamp and hole", "cord", "shelf", "window", "floor", "edge of the floor", "tall stool", "lady who has not noticed", "roller", "rail", "timber", "man with a jack", "bendy pipe")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Turbine", "membrane": "Circuit", "cytoplasm": ("Petal", "streams"), "sky": "Callboxes"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Bee", "element": "Mass", "count": 4},
    {"species": "Hornet", "element": "Time", "count": 4},
    {"species": "Butterfly", "element": "Charge", "count": 4},
    {"species": "Ladybird", "element": "Space", "count": 2},
]
HIVES = []
