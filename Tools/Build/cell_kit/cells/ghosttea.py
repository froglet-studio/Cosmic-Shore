"""The dark underneath a stage, in the middle of the third act."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, box, eye, floor, limb, loose, seen, line

KEY = "ghosttea"
SEED = 3943
NAME = "The Ghost Is Having His Tea"
DESCRIPTION = "Up there it is a castle. Down here it is four men and a rope. They have their shoes off, so that nobody will hear them. There is a wooden box on the end of the rope, and the ghost stands on it, and when the light goes green they let go of the weights, and he goes up through the floor in a second and a half with his arms out, and a thousand people scream. It is every night, and twice on Thursdays. The thunder is Kenneth. He has a wooden slide, and nine cannonballs, and he lets them go one at a time. The ghost has got six minutes. He has got his chains over one arm, and a cup and saucer, and somebody is telling him about their knee. The core is the moon, for Act Four. It is on a hook. It has heard every word of this play, and it has never seen any of it."
ORIGIN = {
    "maker": "a wooden theatre, and the people who are underneath it",
    "today": "if you want it to be magic then somebody has to take his shoes off",
    "needs": "the machinery under a stage, a forest of wooden posts and beams, a square of light in the ceiling, a ghost on a wooden platform with a cup of tea, ropes over wheels with weights on them, a great drum, men in their socks, cannonballs rolling down a wooden slide that goes all round the walls, footlights, and a painted moon on a hook",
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


GROUND = -540.0
STAGE = 640.0


def posts(w):
    """A forest of them."""
    for x in (-780.0, -470.0, 470.0, 780.0):
        for z in (-620.0, -260.0, 130.0, 440.0):
            top = min(STAGE - 40, math.sqrt(max(0, 1090.0 ** 2 - x * x - z * z)))
            if top < 200 or math.hypot(x, z) < 560 or (z > 300 and abs(x) < 500):
                continue
            w.part = "post"
            n = int((top - GROUND) // 88)
            for q in range(n):
                c = np.array([x, GROUND + 44 + 88 * q, z])
                if 545 < np.linalg.norm(c) < 1095:
                    w.plate(c, X, UP, (50, 50, 82), GOLD if q in (0, n - 1) else JADE)
            w.part = "brace"
            for e in (-1, 1):
                a, b = np.array([x + 32 * e, top - 230, z]), np.array([x + 150 * e, top - 62, z])
                if np.linalg.norm(b) < 1080 and np.linalg.norm(a) > 560:
                    w.rod([a, b], 34, 30, 66, RUBY, normal=Z)
    w.part = "beam"
    for z in (-620.0, -260.0, 130.0, 440.0):
        for q in range(-9, 10):
            c = np.array([q * 104.0, STAGE - 26, z])
            if np.linalg.norm(c) < 1085:
                w.plate(c, UP, X, (52, 46, 98), RUBY)


def stage(w):
    """Up there it is a castle."""
    w.part = "board"
    for ix in range(-13, 14):
        for iz in range(-6, 7):
            c = np.array([ix * 76.0, STAGE + 22, iz * 150.0 + (ix % 2) * 60])
            if np.linalg.norm(c) < 1105 and not (abs(c[0] + 330) < 125 and abs(c[2] - 260) < 150):
                w.plate(c, UP, Z, (70, 18, 143), W.BLUE if (ix * 3 + iz) % 7 else GOLD)
    w.part = "castle"                                                # through the hole, and over the top of the boards
    for ix in range(-4, 5):
        for j in range(4):
            c = np.array([ix * 74.0, STAGE + 80 + 62 * j, -430.0 + 30 * j])
            if np.linalg.norm(c) < 1100 and (j < 3 or ix % 2 == 0) and not (abs(ix) < 2 and j < 2):
                w.plate(c, Z, UP, (69, 18, 57), RUBY)
    w.part = "light"
    for e in (-1, 1):
        for q in range(3):
            w.rod([np.array([-330 + 118 * e, STAGE + 10, 160 + 95 * q]), np.array([-330 + 136 * e, STAGE + 90, 160 + 95 * q])], 60, 14, 62, GOLD, normal=X)
    for e in (-1, 1):
        for q in range(2):
            w.plate(np.array([-385 + 110 * q, STAGE + 10, 260 + 146 * e]), Z, X, (30, 60, 100), GOLD)


def ghost(w):
    """He has got six minutes."""
    c = np.array([-560.0, -190.0, 330.0])
    k = 2.5
    w.part = "platform"
    for q in range(5):
        w.plate(c + X * (q - 2) * 44 - UP * 12, UP, Z, (41, 20, 210), GOLD)
    w.rod([c + Z * 90 - UP * 40 - X * 105, c + Z * 90 - UP * 40 + X * 105], 34, 30, 70, RUBY, normal=UP)
    p0, f, u, s = loose(c, UP, W.unit(np.array([0.5, 0, 0.8])))
    p = lambda a, b, d=0.0: p0(a * k, b * k, d * k)
    w.part = "ghost"
    for j in range(5):
        r = 31 - 3.4 * j
        for q in range(10):
            a = math.tau * (q + 0.5 * (j % 2)) / 10
            o = f * math.cos(a) + s * math.sin(a)
            y = 11 + 16 * j - (6 if j == 0 and q % 2 else 0)
            w.plate(p(0, y) + o * r * k, W.unit(o + u * 0.15), u, (0.60 * r * k, 11, 15.5 * k), W.BLUE if (q + j) % 5 else JADE)
    ball(w, p(2, 96), 16 * k, u, W.BLUE, 11 * k, 10)
    w.part = "ghostface"
    for e in (-1, 1):
        w.plate(p(20, 100, 6.5 * e), f, u, (6 * k, 10, 9 * k), RUBY)
    w.plate(p(20, 88), f, u, (6 * k, 10, 7 * k), RUBY)
    w.part = "ghost"
    for e in (-1, 1):
        limb(w, [p(8, 72, 17 * e), p(28, 62, 20 * e), p(42, 70, 9 * e)], 7 * k, W.BLUE, 15 * k)
    w.part = "cup"
    w.ring(p(49, 69), u, 9 * k, 4 * k, 9 * k, 9, GOLD, face="axis")
    w.ring(p(49, 77), u, 8 * k, 11 * k, 5 * k, 8, RUBY)
    w.part = "chain"
    for q in range(9):
        w.ring(p(30, 52 - 11 * q, 24), W.unit(f if q % 2 else s), 5.5 * k, 5 * k, 6, 6, GOLD)
    w.part = "rope"
    for ex in (-1, 1):
        for ez in (-1, 1):
            a = c + np.array([100.0 * ex, 0, 92.0 * ez])
            b = np.array([a[0] * 0.9, STAGE - 60, a[2]])
            w.rod([a, b], 12, 12, 70, JADE, normal=Z)
    b = np.array([-300.0, -330.0, 690.0])
    person(w, np.array([-385.0, GROUND, 470.0]), UP, W.unit(np.array([-0.8, 0, -0.2])), JADE, k=2.0, arms=((0.7, 0.5), (0.4, -0.8)))


def machine(w):
    """Down here it is four men and a rope."""
    w.part = "drum"
    c = np.array([690.0, -210.0, 130.0])
    for j in range(7):
        w.ring(c + Z * (j - 3) * 46, Z, 118, 60, 20, 12, JADE if j % 2 else W.BLUE)
    for e in (-1, 1):
        w.ring(c + Z * 178 * e, Z, 196, 40, 22, 22, GOLD)
        for q in range(8):
            a = math.tau * q / 8
            o = X * math.cos(a) + UP * math.sin(a)
            w.rod([c + Z * 178 * e + o * 26, c + Z * 178 * e + o * 172], 24, 16, 70, RUBY, normal=Z)
    w.part = "stand"
    for e in (-1, 1):
        for g in (-1, 1):
            w.rod([c + Z * 215 * e, np.array([c[0] + 130 * g, GROUND, c[2] + 215 * e])], 36, 24, 80, GOLD, normal=Z)
    w.part = "weight"
    for i, (x, z, y) in enumerate(((420.0, -420.0, 60.0), (560.0, -430.0, -150.0), (-640.0, -420.0, 180.0), (-500.0, -430.0, -60.0))):
        h = np.array([x, STAGE - 110, z])
        w.ring(h, Z, 46, 27, 26, 11, GOLD)
        w.rod([h - X * 46, np.array([x - 46, y + 90, z])], 12, 12, 64, JADE, normal=Z)
        w.rod([h + X * 46, np.array([x + 46, GROUND + 160, z])], 12, 12, 64, JADE, normal=Z)
        for q in range(4):
            w.plate(np.array([x - 46, y + 60 - 38 * q, z]), UP, X, (76, 34, 84), RUBY if q % 2 else GOLD)
        if i < 3:
            person(w, np.array([x + 95, GROUND, z + 50]), UP, W.unit(np.array([-0.8, 0, -0.5])), (JADE, RUBY, GOLD)[i], k=1.9, arms=((0.7, 1.0), (0.8, 0.5)))


def thunder(w):
    """The thunder is Kenneth."""
    pts = []
    for t in np.linspace(0, 1, 60):
        a = 2.40 + 3.95 * t
        y = 470 - 860 * t
        r = math.sqrt(1015.0 ** 2 - y * y)
        pts.append(np.array([r * math.cos(a), y, r * math.sin(a)]))
    w.part = "slide"
    out = lambda q: W.unit(q * np.array([1, 0.01, 1]))
    w.rod([q for q in pts], 92, 17, 76, GOLD, normal=lambda q: UP)
    for e in (-1, 1):
        w.rod([q + out(q) * 52 * e + UP * 24 for q in pts], 40, 13, 80, RUBY, normal=out)
    w.part = "cannonball"
    for q in range(9):
        c = pts[5 + 6 * q] + UP * 52
        ball(w, c, 41, UP, W.BLUE if q % 2 else JADE, 24, 12)
    w.part = "kenneth"
    c = pts[2]
    person(w, c - out(c) * 135 - UP * 110, UP, W.unit(np.cross(UP, out(c)) + out(c)), JADE, k=1.6, arms=((0.8, 0.6), (0.8, 0.3)))


def moon(w):
    """It is on a hook."""
    w.part = "moon"
    for q in (1.0, 0.66, 0.33, 0.0):
        arc(w, FACE, UP, [(-0.12 + 0.22 * q + (0.42 + 0.18 * q) * math.sin(b), 0.66 * math.cos(b)) for b in np.linspace(0.25, math.pi - 0.25, 17)], 60, 22, GOLD, lift=484)
    for x, y, r in ((0.52, 0.18, 0.05), (0.44, -0.30, 0.06), (0.53, -0.08, 0.035)):
        p, o = spot(FACE, x, y, 494)
        w.ring(p, o, r * 480, 20, 16, 7, RUBY)
    w.part = "star"
    for x, y in ((-0.42, 0.36), (-0.55, -0.16), (-0.24, -0.52), (-0.16, 0.10)):
        p, o = spot(FACE, x, y, 484)
        s = W.unit(np.cross(UP, o))
        v = np.cross(o, s)
        for q in range(5):
            a = math.tau * q / 5
            g = s * math.sin(a) + v * math.cos(a)
            w.rod([p + g * 8, p + g * 50], 21, 15, 42, JADE, normal=o, taper=lambda t: 1.2 - 0.9 * t)
    w.part = "hook"
    w.rod([UP * y for y in range(500, 640, 34)], 16, 16, 30, GOLD, normal=Z)
    w.ring(UP * 520, Z, 34, 20, 18, 9, GOLD)


def build(w):
    moon(w)
    ghost(w)
    machine(w)
    thunder(w)
    stage(w)
    posts(w)
    w.part = "ground"
    for ix in range(-7, 8):
        for iz in range(-12, 13):
            c = np.array([ix * 150.0 + (iz % 2) * 50, GROUND - 14, iz * 86.0])
            if 575 < np.linalg.norm(c) < 1112:
                w.plate(c, UP, X, (143, 18, 80), W.BLUE)
    w.part = "wall"
    courses(w, lambda d, i, k: W.BLUE, lo=-1.35, hi=0.64, base=1140, tall=84, wide=126)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "moon", "star", "ghostface", "cup", "chain", "ghost", "platform", "drum", "cannonball", "kenneth", "slide", "weight", "castle", "light", "brace", "beam")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Puppetshow", "membrane": "Columns", "cytoplasm": ("Haunting", "streams"), "sky": "Moonring"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "BarnOwl", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
