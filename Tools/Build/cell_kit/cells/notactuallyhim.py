"""A round stone tomb shaped like a beehive, inside a hill, a long time after."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "notactuallyhim"
SEED = 5139
NAME = "It Is Not Him, but It Is Very Like"
DESCRIPTION = "They did it without any mortar. You put down a ring of stones, and then you put a ring on it that is a little bit smaller, and you keep on for thirty-three rings, and you hope, and at the top there is a gap as big as a hat, and you put the last one in, and you go outside and you put a hill on it. It has been here for three thousand years, and it has not moved. If you stand in the middle and you stamp then it stamps back. There was a gold flower on every stone. There were four hundred. They have all been picked except for the high ones. There is a chariot. There is a helmet made out of the teeth of forty boars. There are jars with an octopus on that goes the whole of the way round and shakes hands with itself. Shepherds kept sheep in here for a bit. The sheep did not like the echo. The core is his face. They took a sheet of gold, and they laid it on him, and they tapped it with a small hammer until it was him, and they shut his eyes. A man came and dug it up and sent a telegram to a king. He said that he had looked at the face of the one from the poem. It is not that one. It is somebody three hundred years earlier, with the same ears. He has never said so. He read the poem, and he thought that he came out of it rather well."
ORIGIN = {
    "maker": "thirty-three rings of stone and one small hammer",
    "today": "if you put a hill on it then it will hold itself up",
    "needs": "a tall pointed round chamber of huge stone blocks laid in rings that get smaller and smaller to the top, with gold flowers still shining on the high ones, a great doorway with a three-cornered gap over it, a chariot with its poles up, big shields shaped like a figure of eight in spotted hide, a helmet of tusks, swords and daggers with lions running along them, gold cups with bulls on, tall jars with an octopus wrapped round, a sheep that has come back for a look, a spade and a hat and a telegram, a snake, and in the middle a huge hammered gold mask with shut almond eyes, a straight nose, a thin mouth, a beard in lines and round ears",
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


def mask(w):
    """They tapped it until it was him, and they shut his eyes."""
    w.part = "sheet of gold"
    def skin_(x, y, d):
        if d @ FACE > 0.12:
            return GOLD
        return RUBY if int((d[1] + 1) * 8) % 2 else W.BLUE            # what he is wrapped in
    coat(w, skin_, 1500, 490)
    w.part = "shut eye"
    for e in (-1, 1):
        for s in (-1, 1):
            w.rod([spot(FACE, e * (0.30 + 0.21 * t), 0.13 + s * 0.095 * (1 - t * t), 520)[0] for t in np.linspace(-1, 1, 9)], 20, 32, 30, RUBY, normal=FACE)
        w.rod([spot(FACE, e * (0.30 + 0.15 * t), 0.128, 524)[0] for t in np.linspace(-1, 1, 6)], 13, 34, 32, JADE, normal=FACE)
    w.part = "eyebrow"
    for e in (-1, 1):
        for q in range(2):
            w.rod([spot(FACE, e * (0.05 + 0.50 * t), 0.31 + 0.05 * q + 0.09 * math.sin(math.pi * t), 520)[0] for t in np.linspace(0, 1, 11)], 20, 28, 28, RUBY if q else GOLD, normal=FACE)
    w.part = "straight nose"
    w.rod([spot(FACE, 0, 0.32, 520)[0], spot(FACE, 0, 0.10, 540)[0], spot(FACE, 0, -0.12, 560)[0]], 58, 74, 48, GOLD, normal=FACE, taper=lambda t: 0.72 + 0.5 * t)
    for e in (-1, 1):
        w.plate(spot(FACE, 0.075 * e, -0.13, 540)[0], FACE, UP, (30, 40, 38), GOLD)
    w.part = "moustache"
    for e in (-1, 1):
        w.rod([spot(FACE, e * (0.03 + 0.34 * t), -0.245 + 0.11 * t * t + 0.02 * t, 522)[0] for t in np.linspace(0, 1, 9)], 34, 30, 28, RUBY, normal=FACE, taper=lambda t: 1.2 - 0.8 * t)
    w.part = "thin mouth"
    w.rod([spot(FACE, 0.36 * (t - 0.5), -0.37, 522)[0] for t in np.linspace(0, 1, 8)], 18, 30, 30, JADE, normal=FACE)
    w.part = "beard in lines"
    for i in range(-8, 9):
        x = 0.064 * i; w.rod([spot(FACE, x * (1 + 0.10 * t), -0.47 - 0.30 * t * (1 - 0.35 * abs(i) / 8) + 0.05 * abs(i) / 8, 520)[0] for t in np.linspace(0, 1, 5)], 14, 26, 32, RUBY if i % 2 else GOLD, normal=FACE)
    w.part = "round ear"
    for e in (-1, 1):
        c = np.array([505.0 * e, 30.0, 190.0]); n = W.unit(Z + X * 0.25 * e); w.ring(c + X * 40 * e, n, 66, 24, 26, 14, GOLD); w.ring(c + X * 36 * e, n, 28, 20, 14, 8, RUBY)
    w.part = "edge of the sheet"
    for k in range(44):
        g = math.tau * k / 44; d = X * math.cos(g) + UP * math.sin(g)
        if abs(d[0]) > 0.965 and abs(d[1] - 0.05) < 0.22:
            continue
        w.plate(d * 522 + Z * 60, d, np.cross(Z, d), (66, 18, 66), JADE if k % 11 == 0 else GOLD)


def beehive(w):
    N = 20; m = 0
    for q in range(N):
        y = -700 + 88 * q; t = q / (N - 1); R = min(930 * math.sqrt(max(0.0, 1 - max(0, (y + 200) / 1330) ** 1.7)), math.sqrt(max(1, 1105 ** 2 - y * y)) - 40)
        if R < 120:
            break
        n = max(8, int(math.tau * R / 158))
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n; h = math.sin(12.9898 * k + 78.233 * q) * 43758.5453; h -= math.floor(h); m += 1
            if math.sin(a) > 0.74 and y < 560:
                continue
            o = -on_(a, 0, 1); w.part = "ring of stones"; w.plate(on_(a, y, R + 10 * h), o, UP, (math.tau * R / n * 0.94, 58, 82), W.BLUE)
            if (q > 9 and (k + q) % 2 == 0) or m % 37 == 5:
                w.part = "gold flower"
                p = on_(a, y, R - 38); s = on_(a + math.pi / 2, 0, 1)
                for j in range(6):
                    g = math.tau * j / 6; d = s * math.cos(g) + UP * math.sin(g); w.plate(p + d * 24, o, d, (18, 9, 27), GOLD)
                w.plate(p + o * 9, o, UP, (17, 9, 17), RUBY)
    w.part = "stone over the door"
    for i in range(-3, 4):
        w.plate(np.array([170.0 * i, 440.0, 780.0 - 6 * i * i]), Z, X, (112, 120, 162), W.BLUE)
    w.part = "three-cornered gap"
    for e in (-1, 1):
        w.rod([np.array([330.0 * e, 520.0, 770.0]), np.array([20.0 * e, 820.0, 640.0])], 46, 60, 74, RUBY, normal=Z)
    w.part = "stamped floor"
    for q in range(7):
        r = 250 + 78 * q; n = int(math.tau * r / 96)
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n; w.plate(on_(a, -758, r), UP, on_(a, 0, 1), (math.tau * r / n * 0.92, 15, 72), W.BLUE if q != 3 else JADE)


def treasure(w):
    w.part = "chariot"
    c = np.array([-560.0, -600.0, 250.0]); f = W.unit(np.array([0.2, 0, 1.0])); s = np.cross(UP, f)
    for e in (-1, 1):
        p = c + s * 120 * e; w.ring(p, s, 118, 22, 20, 24, GOLD)
        for j in range(4):
            g = math.tau * j / 8; d = f * math.cos(g) + UP * math.sin(g); w.rod([p - d * 100, p - d * 14], 14, 14, 44, GOLD, normal=s); w.rod([p + d * 14, p + d * 100], 14, 14, 44, GOLD, normal=s)
    w.rod([c - s * 100, c + s * 100], 24, 24, 50, W.BLUE, normal=UP); w.plate(c + UP * 34, UP, f, (170, 16, 150), RUBY)
    for k in range(9):
        g = math.pi * (k / 8); d = f * math.sin(g) + s * math.cos(g); w.plate(c + UP * 100 + d * 86, d, UP, (36, 13, 110), JADE if k % 2 else RUBY)
    w.rod([c + f * 90 + UP * 30, c + f * 220 + UP * 90, c + f * 330 + UP * 230], 20, 20, 60, GOLD, normal=s)
    w.part = "shield in spotted hide"
    for i in range(4):
        a = math.pi / 2 + (1.52, 2.4, 3.9, 4.75)[i]; c = on_(a, -250, 850); o = W.unit(-on_(a, 0, 1) + UP * 0.12); s = on_(a + math.pi / 2, 0, 1); u = np.cross(o, s) * -1; u = u if u[1] > 0 else -u
        for e in (-1, 1):
            b = c + u * 92 * e; w.ring(b, o, 106, 24, 20, 22, GOLD)
            for (x, y) in ((-1, -1), (0, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1), (1, 1)):
                w.plate(b + s * 56 * x + u * 56 * y, o, u, (52, 14, 52), RUBY if (x * 2 + y + i) % 3 == 0 else W.BLUE)
    w.part = "octopus jar"
    for i, (x, z) in enumerate(((470, 440), (600, 180), (-330, 590), (620, -240), (-640, -200))):
        c = np.array([float(x), -742.0, float(z)])
        for j in range(8):
            r = 30 + 78 * math.sin(math.pi * (j + 0.8) / 8.6); w.ring(c + UP * (20 + 36 * j), UP, r, 34, 13, max(9, int(r / 5.2)), W.BLUE if j not in (2, 5) else JADE)
        o = W.unit(np.array([-x * 0.35, 0, 700.0 - z * 0.3])); s = np.cross(UP, o); w.part = "octopus that shakes hands with itself"
        ball(w, c + UP * 196 + o * 116, 34, UP, RUBY, 20, 11)
        for e in (-1, 1):
            w.ring(c + UP * 200 + o * 148 + s * 15 * e, o, 10, 7, 7, 7, GOLD)
            for j in range(3):
                P = []
                for t in np.linspace(0.05, 1, 9):
                    g = e * (0.25 + 1.5 * t); y = 170 - 48 * j + 26 * math.sin(5 * t + j); r = 30 + 78 * math.sin(math.pi * (y / 36 + 0.3) / 8.6) + 20; P.append(c + UP * y + (o * math.cos(g) + s * math.sin(g)) * r)
                w.rod(P, 14, 10, 28, RUBY, normal=UP, taper=lambda t: 1.3 - 0.8 * t)
        w.part = "octopus jar"
    w.part = "helmet of tusks"
    c = np.array([110.0, -650.0, 660.0]); w.ring(c - UP * 60, UP, 44, 34, 40, 11, JADE)
    for q in range(4):
        r = (74, 70, 54, 30)[q]; n = int(math.tau * r / 21)
        for k in range(n):
            g = math.tau * k / n; w.plate(c + UP * (34 * q - 20) + on_(g, 0, r), W.unit(on_(g, 0.25 * q, 1)), W.unit(UP + on_(g + 1.57, 0, 0.35 * (-1) ** q)), (15, 11, 36), W.BLUE if k % 6 else GOLD)
    w.rod([c + UP * 112, c + UP * 170, c + UP * 180 - Z * 60], 20, 16, 34, RUBY, normal=X)
    w.part = "dagger with lions on"
    for i in range(5):
        a = math.pi / 2 + 1.05 + 1.02 * i; b = on_(a, 170, 850); o = -on_(a, 0, 1); s = on_(a + math.pi / 2, 0, 1); d = W.unit(-UP + s * 0.3 * (-1) ** i); w.rod([b, b + d * 230], 48, 15, 44, JADE, normal=o, taper=lambda t: 1.15 - 0.95 * t); w.rod([b - d * 14 - np.cross(o, d) * 44, b - d * 14 + np.cross(o, d) * 44], 20, 24, 40, GOLD, normal=o); w.rod([b - d * 24, b - d * 92], 26, 22, 32, RUBY, normal=o)
        for j in range(3):
            w.plate(b + d * (34 + 48 * j) + o * 13, o, d, (13, 8, 34), GOLD)
    w.part = "gold cup"
    for (x, z) in ((-150, 690), (300, 620), (-60, 740)):
        c = np.array([float(x), -742.0, float(z)])
        if np.linalg.norm(c) < 1110:
            w.ring(c + UP * 22, UP, 27, 40, 11, 9, GOLD); w.ring(c + UP * 56, UP, 36, 26, 11, 11, GOLD); w.ring(c + UP * 44 + X * 48, Z, 17, 11, 8, 8, RUBY)
    w.part = "sheep that has come back for a look"
    c = np.array([380.0, -640.0, 640.0]); f = W.unit(np.array([-0.8, 0, 0.3])); s = np.cross(UP, f); ball(w, c, 66, UP, W.BLUE, 31, 24); ball(w, c - f * 52, 58, UP, W.BLUE, 30, 22); w.rod([c + f * 70 + UP * 40, c + f * 124 + UP * 26], 46, 40, 32, RUBY, normal=UP)
    for e in (-1, 1):
        w.plate(c + f * 80 + UP * 62 + s * 36 * e, UP, s, (17, 9, 36), RUBY)
        for x in (-70, 34):
            w.rod([c + f * x + s * 30 * e - UP * 62, c + f * x + s * 30 * e - UP * 104], 18, 18, 26, RUBY, normal=f)
    w.part = "spade and a hat"
    c = np.array([-420.0, -720.0, 640.0]); w.rod([c + UP * 60, c + UP * 280 + X * 30], 15, 15, 52, GOLD, normal=Z); w.plate(c + UP * 20 - X * 4, Z, UP, (74, 14, 88), JADE); h = c + UP * 296 + X * 32; w.ring(h, UP, 62, 11, 44, 15, W.BLUE); ball(w, h + UP * 6, 40, UP, W.BLUE, 25, 14, skip=lambda d: d[1] < 0); w.ring(h + UP * 10, UP, 45, 13, 8, 13, RUBY)
    w.part = "snake"
    w.rod([np.array([-260 + 420 * t, -738.0, 560 + 50 * math.sin(11 * t)]) for t in np.linspace(0, 1, 18)], 20, 17, 30, lambda k, n: JADE if k % 2 else GOLD, normal=UP)


def build(w):
    mask(w)
    treasure(w)
    beehive(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "sheet of gold", "shut eye", "eyebrow", "straight nose", "moustache", "thin mouth", "beard in lines", "round ear", "edge of the sheet", "ring of stones", "gold flower", "stone over the door", "three-cornered gap", "stamped floor", "chariot", "shield in spotted hide", "octopus jar", "octopus that shakes hands with itself", "helmet of tusks", "dagger with lions on", "gold cup", "sheep that has come back for a look", "spade and a hat", "snake")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Sphinx", "membrane": "Skulls", "cytoplasm": ("Catacomb", "clumps"), "sky": "Pyramids"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Centipede", "element": "Charge", "count": 2},
    {"species": "Longhorn", "element": "Space", "count": 4},
]
HIVES = []
