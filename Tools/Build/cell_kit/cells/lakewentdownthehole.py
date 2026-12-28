"""A lake in Louisiana with a salt mine under it, on the twentieth of November 1980, at about seven in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "lakewentdownthehole"
SEED = 5266
NAME = "The Whole Lake Went Down a Hole the Size of a Dinner Plate"
DESCRIPTION = "It was a quiet sort of lake and it was ten feet deep. People fished in it. There was an oil company on the top of it, looking for oil, and there was a salt company underneath it, getting out the salt, and they each had a map. The drill got stuck. So they pulled, and there was a pop, and the tower began to lean, and the men on it thought that they would go and stand on the bank. The hole was as big as a dinner plate. Then it was as big as a house. The lake went round and round and down it. The tower went, and the tower was a hundred and fifty feet tall and the lake was ten feet deep, and they could not see it any more. Eleven barges went, and a wood, and a lorry park, and most of somebody's garden. Down in the mine a man who looked after the lights saw some water that should not be there and he rang a bell, and all fifty-five of them got out, in one lift, eight at a time. And the canal turned round and ran backwards, so that there was a waterfall, where there are none. Two days later nine of the barges came up again, one after another, like corks. The core is the end of the drill. There is nothing the matter with it. It is still sharp."
ORIGIN = {
    "maker": "an oil company, a salt company and two maps",
    "today": "if there is somebody underneath then ask them where they are",
    "needs": "a lake going round in a huge spiral and down a hole in the middle, with barges in it standing on end, and a drill tower leaning over with its lights on, trees with their roots in the air, a lorry, a small shed, a fishing boat with two men who are going the other way as fast as they can, and under the lake a salt mine with tall square pillars in rows and a white floor, and water coming down through the roof in one great twisting rope, little trucks with lamps, a lift full of people, a man ringing a bell, and in the middle the end of a drill with three wheels of teeth",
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



LK = 330.0
FL = -590.0


def drill(w):
    """three fat cones with teeth on, that lean together at the bottom"""
    w.part = "end of the drill"; coat(w, lambda x, y, d: W.BLUE, 640, 484, size=(60, 14, 74)); w.part = "wheel of teeth"
    for i, a in enumerate((1.5708, 1.5708 + 2.0944, 1.5708 - 2.0944)):
        T = (GOLD, JADE, RUBY)[i]; k = W.unit(on_(a, -0.34, 1)); s = W.unit(np.cross(UP, k)); u = np.cross(k, s)
        for q, (r, m, h) in enumerate(((0.09, 5, 74), (0.27, 12, 66), (0.47, 20, 56), (0.67, 27, 44))):
            for g in range(m):
                b = math.tau * g / m + 0.2 * q; d = W.unit(k * math.cos(r * 1.35) + (s * math.cos(b) + u * math.sin(b)) * math.sin(r * 1.35)); t = W.unit(np.cross(k, d))
                w.plate(d * 506, d, t, (52, 18, math.tau * math.sin(r * 1.35) * 500 / m * 0.96), T); w.plate(d * (520 + h * 0.5), t, d, (30, 22, h), T); w.plate(d * (522 + h), t, d, (16, 15, 20), GOLD if T != GOLD else RUBY)
    w.part = "drill pipe"
    for j in range(9):
        y = 505 + 60 * j
        if y < 1120:
            w.ring(np.array([0.0, y, 0.0]), UP, 58, 57, 17, 10, W.BLUE if j % 3 else GOLD)


def lake(w):
    w.part = "lake going round"
    for q in range(5):
        for i in range(60):
            t = i / 59; a = math.tau * q / 5 + 4.3 * (1 - t) ** 1.0; R = 610 + 420 * t; y = LK + 20 - 250 * (1 - t) ** 2.4 + 12 * math.sin(i * 0.8 + q)
            if math.hypot(R, y) > 1120 or (math.sin(a) > 0.55 and R > 900):
                continue
            d = W.unit(on_(a - 1.5708, 0, 1) - on_(a, 0, 0.42)); n = W.unit(UP - on_(a, 0, 1.15 * (1 - t) ** 1.4))
            for k in range(3):
                b = on_(a + 0.17 * k + 0.02 * k * q, 0, 1) * R + UP * (y + 5 * k); w.plate(b, n, W.unit(d - n * float(d @ n)), (98, 14, 43 + 28 * t), JADE if (k + i // 5) % 4 == 0 else W.BLUE)
    w.part = "rope of water"; r = np.random.default_rng(1980)
    for q in range(7):
        P = []
        for i in range(26):
            t = i / 25; a = 5.0 + 0.9 * q + 5.4 * t; y = 90 - 660 * t; R = 560 + 26 * math.sin(3 * t + q) + 90 * t * t; P.append(on_(a, y, R))
        for i in range(25):
            m = (P[i] + P[i + 1]) / 2
            if m[2] > 470 and abs(m[0]) < 330:
                continue
            w.plate(m, W.unit(m), W.unit(P[i + 1] - P[i]), (46, 15, float(np.linalg.norm(P[i + 1] - P[i])) * 0.98), JADE if q % 3 == 0 else W.BLUE)


def going(w):
    w.part = "barge standing on end"
    for i, (a, R, y, lean) in enumerate(((0.55, 720, 330, 0.9), (2.30, 760, 360, 0.5), (-0.35, 820, 390, 0.2), (3.55, 690, 280, 1.2), (-1.30, 740, 330, 0.8), (4.35, 850, 410, 0.1))):
        c = on_(a, y, R); t = on_(a - 1.5708, 0, 1); f = W.unit(t * math.cos(lean) + UP * math.sin(lean)); s = on_(a, 0, 1); u = W.unit(np.cross(f, s)); u = u if u[1] > 0 or lean > 1 else -u; T = (RUBY, GOLD)[i % 2]
        for k in range(4):
            b = c + f * (-84 + 56 * k); w.plate(b - u * 22, u, f, (76, 12, 53), T)
            for e in (-1, 1):
                w.plate(b + s * 38 * e, s, f, (46, 11, 53), T)
            if k in (1, 2):
                w.plate(b + u * 4, u, f, (58, 32, 46), W.BLUE)
        for e in (-1, 1):
            w.plate(c + f * 116 * e, W.unit(f * e - u * 0.5), s, (48, 12, 76), T)
    w.part = "drill tower leaning over"; c = np.array([-430.0, LK + 10, 560.0]); u = W.unit(np.array([0.52, 1.0, -0.22])); f = W.unit(np.cross(X, u)); s = np.cross(u, f); H = 400
    for a in (-1, 1):
        for b in (-1, 1):
            w.rod([c + s * 66 * a + f * 66 * b, c + s * 14 * a + f * 14 * b + u * H], 14, 14, 56, GOLD, normal=f)
    for j in range(5):
        t = (j + 0.4) / 5; r = 66 - 52 * t
        for q in range(4):
            o = [s, f, -s, -f][q]; v = [f, -s, -f, s][q]; w.plate(c + u * H * t + o * r, o, v, (11, 9, 2 * r), RUBY); w.plate(c + u * H * (t + 0.10) + o * (r - 5), o, W.unit(v * 2 * r + u * H * 0.2 * (-1) ** (j + q)), (9, 8, math.hypot(2 * r, H * 0.2) * 0.86), GOLD)
    w.plate(c + u * (H + 12), u, s, (44, 18, 44), RUBY); w.plate(c - u * 10, u, s, (176, 18, 176), JADE)
    w.part = "tree with its roots in the air"
    for i, (a, R, y) in enumerate(((1.02, 850, 420), (2.75, 880, 440), (0.1, 900, 430), (-0.85, 880, 430), (3.95, 900, 420), (-1.75, 890, 430))):
        c = on_(a, y, R); u = W.unit(on_(a + 1.2, 0.7 - 1.1 * (i % 2), 1)); f = W.unit(np.cross(u, UP)); s = np.cross(u, f); w.rod([c - u * 70, c + u * 50], 19, 19, 36, RUBY, normal=f)
        for q in range(6):
            g = q * 1.0472; o = f * math.cos(g) + s * math.sin(g); w.plate(c - u * 82 + o * 26, W.unit(np.cross(o, u)), W.unit(o - u * 0.7), (11, 9, 56), GOLD); w.plate(c + u * 74 + o * 34, W.unit(o + u * 0.8), W.unit(u - o * 0.8), (44, 13, 60), JADE)
    w.part = "two men going the other way"; c = np.array([330.0, LK + 48, 800.0]); f = W.unit(np.array([0.9, 0.0, 0.3])); s = np.cross(UP, f)
    for k in range(-3, 4):
        b = 34 * math.sqrt(max(0.06, 1 - (k / 3.7) ** 2)); w.plate(c + f * 32 * k, UP, f, (2 * b, 10, 30), GOLD)
        for e in (-1, 1):
            w.plate(c + f * 32 * k + s * b * e + UP * 17, W.unit(s * e - UP * 0.3), f, (32, 9, 31), RUBY)
    for x, T in ((-46, JADE), (30, RUBY)):
        man(w, c + f * x + UP * 6, f, T, 0.46, GOLD, ((0.8, 0.0), (0.8, 0.1)), W.BLUE)
    for q in range(6):
        w.plate(c - f * (128 + 22 * q) + UP * (4 + 12 * abs(math.sin(q * 1.6))) + s * 13 * (-1) ** q, UP, f, (20, 9, 18), JADE)


def mine(w):
    w.part = "salt pillar"
    for i in range(-5, 6):
        for j in range(-5, 6):
            x, z = 190.0 * i, 190.0 * j - 60
            R = math.hypot(x, z)
            if R < 560 or R > 950 or (z > 0 and abs(x) < 250):
                continue
            for q in range(4):
                y = FL + 52 + 100 * q
                if R * R + (abs(y) + 60) ** 2 < 1150 ** 2:
                    for e in (-1, 1):
                        w.plate(np.array([x + 38 * e, y, z]), X, UP, (78, 14, 96), W.BLUE if (i + j) % 3 else GOLD); w.plate(np.array([x, y, z + 38 * e]), Z, UP, (64, 14, 96), W.BLUE if q != 2 else JADE)
    w.part = "salt floor"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 106.0 * i, 106.0 * j
            if x * x + z * z < 930 ** 2:
                w.plate(np.array([x, FL - 12, z]), UP, Z, (102, 18, 102), JADE if (i * 3 + j * 5) % 7 == 0 and x * x + z * z < 640 ** 2 else W.BLUE)
    w.part = "truck with lamps"
    for x, z, a in ((-240.0, 760.0, 0.3), (60.0, 600.0, 2.6)):
        c = np.array([x, FL + 6, z]); f = on_(a, 0, 1); s = np.cross(UP, f); w.plate(c + UP * 44, UP, f, (70, 40, 150), GOLD); w.plate(c + UP * 92 + f * 40, f, s, (52, 52, 66), RUBY); w.plate(c + UP * 82 - f * 36, W.unit(UP - f * 0.2), f, (74, 28, 78), W.BLUE)
        for e in (-1, 1):
            for q in (-1, 1):
                w.ring(c + f * 48 * q + s * 40 * e + UP * 24, s, 21, 15, 13, 9, W.BLUE)
            w.plate(c + f * 82 + s * 22 * e + UP * 48, f, UP, (17, 12, 17), JADE)
    w.part = "lift full of people"; c = np.array([235.0, FL + 60, 740.0])
    for a in (-1, 1):
        for b in (-1, 1):
            w.rod([c + X * 66 * a + Z * 42 * b, c + X * 66 * a + Z * 42 * b + UP * 150], 10, 10, 50, GOLD, normal=Z)
    w.plate(c - UP * 6, UP, X, (92, 12, 146), RUBY); w.plate(c + UP * 156, UP, X, (92, 12, 146), RUBY); w.rod([c + UP * 162, c + UP * 330], 9, 9, 50, W.BLUE, normal=Z)
    for i in range(4):
        man(w, c + X * (-48 + 32 * i) + Z * (12 if i % 2 else -10), Z, (JADE, GOLD, RUBY, JADE)[i], 0.50, GOLD if i % 4 != 1 else JADE, ((0.2, -0.5), (0.1, 0.9)), W.BLUE)
    w.part = "man ringing a bell"; c = np.array([-90.0, FL + 6, 850.0]); man(w, c, W.unit(np.array([0.3, 0, 1.0])), JADE, 0.66, GOLD, ((0.2, 1.1), (0.4, 0.0)), RUBY); b = c + np.array([-58.0, 168, 20.0])
    for q in range(3):
        w.ring(b - UP * 16 * q, UP, 14 + 9 * q, 15, 9, 9, GOLD)
    w.plate(b - UP * 48, UP, X, (13, 13, 13), RUBY)


def build(w):
    drill(w)
    going(w)
    lake(w)
    mine(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "end of the drill", "wheel of teeth", "drill pipe", "lake going round", "rope of water", "barge standing on end", "drill tower leaning over", "tree with its roots in the air", "two men going the other way", "salt pillar", "salt floor", "truck with lamps", "lift full of people", "man ringing a bell")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Goldmine", "cytoplasm": ("Procession", "whorl"), "sky": "Well"}
FLORA = [
    {"species": "Salvinia", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "GiantPad", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.55},
    {"species": "Cattail", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Mangrove", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.57},
]
FAUNA = [
    {"species": "Catfish", "element": "Mass", "count": 4},
    {"species": "Heron", "element": "Time", "count": 4},
    {"species": "Koi", "element": "Charge", "count": 2},
    {"species": "Turtle", "element": "Space", "count": 4},
]
HIVES = []
