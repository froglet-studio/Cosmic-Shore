"""A scrap yard at ten o'clock at night, with the gate locked."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, turned, line

KEY = "startedplayingagain"
SEED = 5121
NAME = "It Has Started Playing the Tune Again"
DESCRIPTION = "They are stacked up five high, like sandwiches. There was a wedding in that one. That one went to the sea every August, and it has still got some of the beach in it. The crane has got a magnet as big as a shed, and at the end of the day it picked up a bath, and somebody turned off the wrong switch, and now it cannot let go. There is a dog. There is a sign on the fence with his picture on it, and in the picture you can see all of his teeth. He is asleep on his back in half a caravan. The ice cream van came in on Monday. It has got no wheels, and there is a duck living in the engine. At ten o'clock every night it starts to play the tune. They have looked, and they have taken the wires out, and nobody has ever found out where it keeps it. The core is a car. It is a small round green one, and it has been at the bottom of the heap since the spring. When the tune starts it puts one light on. Then the ones on top of it do. It goes all the way round the yard. Nobody says a word. They all just sit there, with their windows down, and listen to it."
ORIGIN = {
    "maker": "everybody who said that it would be fine for one more winter",
    "today": "if the tune starts then turn your engine off",
    "needs": "walls made of flattened cars stacked five high all the way round, each with its windows and its bonnet and round lamps, some of the lamps lit, a crane with a long lattice arm and a round magnet holding up a bath with taps, an ice cream van with a giant cone on its roof and musical notes coming out of it, heaps of tyres, a fence of hub caps, half a caravan with a fat dog upside down in it, a mountain of bicycles, a duck, a fridge with its door open, and in the middle a small round old car with a face, one headlamp on and one off, and a smiling bumper",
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


def car(w):
    """When the tune starts it puts one light on."""
    w.part = "small round car"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.46 * e, y + 0.06) < 0.17 for e in (-1, 1)):
                return None
            if 0.34 < y < 0.70 and abs(x) < 0.62:
                return W.BLUE                                        # the windscreen
        if d[1] < -0.55:
            return W.BLUE
        if abs(d[0]) > 0.86 and d[1] > -0.1:
            return W.BLUE
        return JADE
    coat(w, skin_, 1300, 490)
    w.part = "headlamp"
    for e in (-1, 1):
        round_eye(w, 0.46 * e, -0.06, [(104, 30, W.BLUE), (74, 28, GOLD if e < 0 else W.BLUE), (42, 26, GOLD if e < 0 else W.BLUE)], 520)
    p, m = spot(FACE, -0.46, -0.06, 548); ball(w, p, 26, UP, GOLD, 15, 11)
    for j in range(12):                                              # and it is on
        g = math.tau * j / 12; d = X * math.cos(g) + UP * math.sin(g); w.rod([p + d * 64 + FACE * 20, p + d * 120 + FACE * 90, p + d * 170 + FACE * 160], 13, 11, 60, GOLD, normal=d, taper=lambda t: 1.2 - 0.7 * t)
    w.part = "bonnet"
    for x in (-0.09, 0.0, 0.09):
        w.rod([spot(FACE, x * (1 - 0.3 * t), 0.24 - 0.40 * t, 524)[0] for t in np.linspace(0, 1, 7)], 22, 24, 38, W.BLUE if x else RUBY, normal=FACE)
    w.part = "bumper"
    P = [spot(FACE, x, -0.42 - 0.12 * math.cos(1.7 * x), 556)[0] for x in np.linspace(-0.74, 0.74, 19)]; w.rod(P, 52, 36, 48, GOLD, normal=FACE)
    for e in (-1, 1):
        w.rod([spot(FACE, 0.26 * e, -0.40, 580)[0], spot(FACE, 0.26 * e, -0.62, 574)[0]], 28, 26, 50, GOLD, normal=FACE)
    p, m = spot(FACE, 0, -0.66, 530); w.plate(p, m, X, (56, 18, 190), RUBY)
    w.part = "wheel"
    for ex in (-1, 1):
        for ez in (-1, 1):
            c = np.array([420.0 * ex, -390.0, 330.0 * ez])
            c = c * (610 / np.linalg.norm(c)); w.ring(c, X, 92, 60, 36, 18, W.BLUE); w.ring(c + X * 24 * ex, X, 44, 34, 20, 10, RUBY)
    w.part = "roof rack"
    for z in (-140, 0, 140):
        w.rod([np.array([x, 545 - 0.0008 * x * x, z]) for x in np.linspace(-200, 200, 7)], 18, 18, 62, GOLD, normal=UP)
    w.rod([np.array([210.0, 480.0, -120.0]), np.array([250.0, 640.0, -170.0]), np.array([270.0, 760.0, -200.0])], 9, 9, 56, W.BLUE, normal=Z)


def wreck(w, c, o, s, t, k, lit, squash):
    """There was a wedding in that one."""
    L, H = 118 * k, 44 * k * squash
    w.part = "stacked car"
    for j in range(3):
        w.plate(c + s * (j - 1) * L * 0.68 - UP * H * 0.35, o, s, (H * 0.95, 100 * k, L * 0.62), t if j != 1 else (t if squash > 0.8 else W.BLUE))
    w.plate(c + UP * H * 0.55, o, s, (H * 0.72, 78 * k, L * 1.05), W.BLUE); w.plate(c + UP * H * 1.0, UP, s, (74 * k, 11, L * 1.0), t)
    for e in (-1, 1):
        w.part = "lamp"
        w.plate(c + s * e * L * 0.80 + o * 56 * k - UP * H * 0.2, o, UP, (22 * k, 13, 22 * k), GOLD if lit else W.BLUE)
        w.part = "stacked car"
        w.ring(c + s * e * L * 0.55 + o * 52 * k - UP * H * 0.85, o, 20 * k, 12, 13 * k, 7, W.BLUE)


def yard(w):
    A0, A1 = math.pi / 2 + 0.62, math.pi / 2 + math.tau - 0.62
    m = 0
    for q in range(8):
        y = -560 + 146 * q
        R = min(890, math.sqrt(1050 ** 2 - (abs(y) + 60) ** 2))
        n = int((A1 - A0) * R / 262)
        for k in range(n):
            h = math.sin(12.9898 * m + 7) * 43758.5453; h -= math.floor(h); m += 1
            if q > 5 and h < 0.45 or (q == 4 and h < 0.1):
                continue
            a = A0 + (A1 - A0) * (k + 0.5 + 0.3 * (q % 2) - 0.15) / n + 0.03 * (h - 0.5)
            o, s = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1); s = W.unit(s + UP * 0.10 * (h - 0.5)); u = np.cross(s, o)
            wreck(w, on_(a, y, R + 40 * h), o, s, (RUBY, JADE, GOLD, W.BLUE, RUBY, JADE)[int(h * 61) % 6], 1.0 + 0.06 * h, (1.15, 0.9, 1.05)[m % 3], (m * 5) % 3 == 0)
    w.part = "tyre"
    for (x, z, n) in ((-520.0, 560.0, 5), (-660.0, 420.0, 3), (640.0, 420.0, 3)):
        for j in range(n):
            c = np.array([x + 10 * (-1) ** j, -780.0 + 46 * j + (30 if abs(x) > 600 else 0), z]); w.ring(c, UP, 66, 42, 34, 15, W.BLUE if j % 2 else RUBY)


def crane(w):
    w.part = "crane"
    a, b = np.array([830.0, 260.0, 330.0]), np.array([150.0, 880.0, 440.0]); d = W.unit(b - a); s = Z; u = np.cross(s, d)
    n = 9
    for e in (-1, 1):
        for f in (-1, 1):
            w.rod([a + s * 34 * e + u * 34 * f, b + s * 20 * e + u * 20 * f], 14, 14, 92, GOLD, normal=u)
    for j in range(n):
        c = a + (b - a) * (j + 0.5) / n; w.plate(c + s * 32, s, W.unit(d + u * (-1) ** j), (11, 11, 88), GOLD); w.plate(c + u * 32, u, W.unit(d + s * (-1) ** j), (11, 11, 88), GOLD)
    w.part = "magnet"
    m = np.array([150.0, 690.0, 440.0]); w.rod([b, m + UP * 30], 12, 12, 50, W.BLUE, normal=Z)
    w.ring(m, UP, 96, 44, 32, 18, RUBY); w.ring(m, UP, 46, 40, 44, 11, RUBY)
    w.part = "bath"                                                  # it cannot let go
    c = m - UP * 90
    for j in range(16):
        g = math.tau * j / 16; q = np.array([150 * math.cos(g), 0, 74 * math.sin(g)]); nn = W.unit(np.array([math.cos(g) / 150, 0, math.sin(g) / 74])); w.plate(c + q, W.unit(nn - UP * 0.15), UP, (46, 13, 78), W.BLUE)
    w.rod([c + X * 160 + UP * 40, c + X * 164 + UP * 80, c + X * 120 + UP * 84], 12, 12, 34, GOLD, normal=Z)
    w.part = "ice cream van"                                         # nobody has ever found out where it keeps it
    c = np.array([-560.0, 300.0, 560.0]); c = np.array([-590.0, -60.0, 560.0]); f = W.unit(np.array([0.72, 0, 0.62])); s = np.cross(UP, f)
    for x in range(-2, 3):
        for y in range(3):
            if x == 0 and y == 1:
                continue                                             # the window
            w.plate(c + f * 62 * x + UP * (58 * y - 58), s, f, (54, 120, 58), W.BLUE if y else RUBY)
    w.plate(c + f * 176 - UP * 40, f, UP, (112, 44, 84), RUBY); w.plate(c + UP * 96, UP, f, (134, 13, 320), RUBY)
    for j in range(8):
        w.plate(c + f * (-46 + 13 * j) + UP * 34 + s * 76, W.unit(s + UP * 0.6), UP, (12, 9, 50), GOLD if j % 2 else W.BLUE)
    w.part = "giant cone"
    b = c + UP * 116
    for q in range(4):
        w.ring(b + UP * 32 * q, UP, 13 + 12 * q, 31, 13, 6 + 2 * q, GOLD)
    ball(w, b + UP * 164, 62, UP, W.BLUE, 26, 16); ball(w, b + UP * 236, 38, UP, W.BLUE, 20, 14); w.rod([b + UP * 190 + s * 40, b + UP * 290 + s * 80], 22, 20, 50, RUBY, normal=f)
    w.part = "tune"
    for j in range(7):
        t = j / 6; p = c + s * (120 + 260 * t) + UP * (120 + 330 * t + 40 * math.sin(4 * t)) + f * (60 + 190 * t)
        if not 580 < np.linalg.norm(p) < 1040:
            continue
        w.plate(p, Z, W.unit(X + UP * 0.3), (24, 18, 34), (JADE, GOLD, RUBY)[j % 3]); w.rod([p + X * 15, p + X * 15 + UP * 78], 8, 9, 39, (JADE, GOLD, RUBY)[j % 3], normal=Z); w.plate(p + X * 30 + UP * 68, Z, W.unit(X - UP * 0.6), (12, 9, 38), (JADE, GOLD, RUBY)[j % 3])


def dog(w):
    w.part = "half a caravan"
    c = np.array([440.0, -650.0, 560.0]); f = W.unit(np.array([-0.3, 0, 1.0])); s = np.cross(UP, f)
    for q in range(3):
        for k in range(11):
            g = math.pi * (k + 0.5) / 11; d = s * math.cos(g) + UP * math.sin(g) * 0.9
            w.plate(c + d * 150 - f * (40 + 80 * q), d, f, (44, 14, 74), W.BLUE if q != 1 else JADE)
    w.rod([c - s * 160 + f * 30 - UP * 14, c + s * 160 + f * 30 - UP * 14], 90, 22, 80, W.BLUE, normal=UP)
    w.part = "dog"
    b = c + UP * 46 + f * 40
    w.rod([b - s * 70, b, b + s * 56], 74, 62, 42, GOLD, normal=UP); ball(w, b + s * 102 - UP * 6, 42, UP, GOLD, 22, 14); w.rod([b + s * 136, b + s * 172 + UP * 10], 32, 28, 24, GOLD, normal=UP); w.plate(b + s * 186 + UP * 24, s, UP, (18, 13, 18), JADE)
    for x in (-60, 40):
        for e in (-1, 1):
            w.rod([b + s * x + f * 24 * e + UP * 34, b + s * (x + 10 * e) + f * 30 * e + UP * 84, b + s * (x + 34) + f * 32 * e + UP * 104], 20, 19, 30, GOLD, normal=f)
    w.part = "mountain of bicycles"
    for i in range(9):
        h = math.sin(12.9898 * i + 1) * 43758.5453; h -= math.floor(h)
        c = np.array([-190.0 + 150 * (i % 3) + 60 * (i // 3), -830.0 + 62 * (i // 3), 470.0 + 46 * h]); ax = W.unit(np.array([h - 0.5, 0.5, 0.7 - h])); u = W.unit(np.cross(ax, UP)); 
        for e in (-1, 1):
            q = c + u * 66 * e
            if np.linalg.norm(q) < 1040 and np.linalg.norm(q) > 640:
                w.ring(q, ax, 48, 11, 9, 14, (JADE, RUBY, GOLD)[i % 3])
        w.rod([c - u * 66, c + np.cross(ax, u) * 50, c + u * 66], 11, 11, 44, (JADE, RUBY, GOLD)[i % 3], normal=ax)
    w.part = "duck"
    c = np.array([-420.0, -190.0, 760.0]); w.rod([c - X * 40, c + X * 30], 48, 40, 34, GOLD, normal=UP); ball(w, c + X * 40 + UP * 44, 26, UP, JADE, 15, 11); w.plate(c + X * 72 + UP * 42, UP, X, (20, 11, 28), RUBY)


def build(w):
    car(w)
    crane(w)
    dog(w)
    yard(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "small round car", "headlamp", "bonnet", "bumper", "wheel", "roof rack", "stacked car", "lamp", "tyre", "crane", "magnet", "bath", "ice cream van", "giant cone", "tune", "half a caravan", "dog", "mountain of bicycles", "duck")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gramophones", "membrane": "Contraption", "cytoplasm": ("Repairs", "clumps"), "sky": "Circuitboard"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
]
HIVES = []
