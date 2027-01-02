"""Bombay, at about half past eleven in the morning, on any day that is not a Sunday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "everybodyslunch"
SEED = 5281
NAME = "Five Thousand People Bring Everybody's Lunch"
DESCRIPTION = "Somebody goes to work on a train at seven, and the lunch is not cooked yet, and nobody could get on that train with a lunch in any case. So it is cooked at home, properly, by a person who likes them, and it goes in a tin with four storeys, rice and dal and a vegetable and bread, and at ten a man in a white cap comes to the door. He has forty of them. He has a bicycle. He takes them to the station and they are all put on the ground and sorted, and they go in a crate as long as a bed, and the crate goes on somebody's head, and the train stops for forty seconds. Then they are sorted again, and again. There are two hundred thousand of them. There is no computer. A good many of the men cannot read. There is just some paint on the lid, a colour, and a number, and a sort of a squiggle, and that is the station, and the street, and the floor. They do not get it wrong. Some people from a university came to find out how often, and it was so few that they did not believe it. Then in the afternoon they take all the empty ones home. The core is lunch. It is still hot. Yours is the one with the green squiggle."
ORIGIN = {
    "maker": "somebody's mother, mostly",
    "today": "if you know who it is for then you do not need to write it down",
    "needs": "a great ball of round lunch tins, standing side by side with a painted mark on every lid, two long ramps that go round it, one going up and one going down and crossing over each other, with men in white caps on both, some with very long crates of tins on their heads and some pushing bicycles hung all over with tins, a train with people hanging out of the doors, a platform at the bottom with tins sorted in rows and colours, one tin taken apart to show four storeys with rice and dal and bread in, a clock at half past eleven, a cow that is in the way, and a woman at a window letting a tin down on a string",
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



FL = -560.0


def tin(w, c, up, T, M, k=1.0, storeys=3, mark=0, lid="lunch tin"):
    s = W.unit(np.cross(up, Z + 0.013 * X + 0.007 * UP)); f = np.cross(up, s); w.part = lid
    for q in range(storeys):
        w.ring(c + up * (15 + 27 * q) * k, up, 24 * k, 24 * k, 9 * k, 9, T if q % 2 == 0 else W.BLUE)
    top = c + up * (27 * storeys + 5) * k; w.plate(top, up, s, (45 * k, 8 * k, 45 * k), T); w.part = "painted mark"
    if mark % 3 == 0:
        w.ring(top + up * 7 * k, up, 11 * k, 5 * k, 6 * k, 7, M)
    elif mark % 3 == 1:
        for e in (-1, 1):
            w.plate(top + up * 7 * k + s * 7 * k * e, up, W.unit(f + s * 0.5), (6 * k, 5 * k, 30 * k), M)
    else:
        w.rod([top + up * 7 * k + f * 16 * k - s * 10 * k, top + up * 7 * k + s * 10 * k + f * 4 * k, top + up * 7 * k - s * 8 * k - f * 6 * k, top + up * 7 * k + s * 10 * k - f * 17 * k], 6 * k, 5 * k, 20 * k, M, normal=up)


def lunch(w):
    r = np.random.default_rng(1130); w.part = "steel under the tins"; coat(w, lambda x, y, d: W.BLUE, 420, 440, size=(60, 9, 74))
    for i, d in enumerate(W.fibonacci(118)):
        T = (GOLD, JADE, RUBY)[int((math.atan2(d[0], d[2]) * 1.4 + 2.2 * d[1] + 9) % 3)]; tin(w, d * 452, d, T, W.BLUE, 1.62, 1 + (i * 7 % 3 != 0), i * 5 % 3)


def carrier(w, c, f, T, kind, r):
    """a man in a white cap; kind 0 carries a crate, 1 pushes a bicycle, 2 carries two tins"""
    s = np.cross(UP, f); s = W.unit(s); w.part = "man in a white cap"; man(w, c, f, T, 0.62, GOLD, ((0.35, 1.0), (0.35, 1.0)) if kind == 0 else ((0.8, 0.1), (0.7, 0.1)) if kind == 1 else ((0.1, -0.7), (0.1, -0.7)), W.BLUE); w.plate(c + UP * 141, W.unit(UP), f, (25, 12, 36), W.BLUE)
    if kind == 0:
        w.part = "long crate of tins"; b = c + UP * 157
        w.plate(b, UP, f, (62, 8, 214), GOLD)
        for e in (-1, 1):
            w.plate(b + s * 31 * e + UP * 16, s, f, (20, 7, 214), GOLD)
        for i in range(6):
            for e in (-1, 1):
                X1 = (JADE, RUBY, W.BLUE)[int(r.integers(3))]; w.ring(b + f * (-88 + 35 * i) + s * 14 * e + UP * 30, UP, 11, 42, 6, 6, X1)
    elif kind == 1:
        w.part = "bicycle hung with tins"; b = c + f * 80 + s * 18
        for x in (-46, 46):
            w.ring(b + f * x + UP * 31, s, 27, 8, 7, 12, JADE)
        w.rod([b - f * 46 + UP * 31, b - f * 14 + UP * 66, b + f * 34 + UP * 68, b + f * 46 + UP * 31], 8, 8, 30, RUBY, normal=s); w.plate(b + f * 34 + UP * 84, UP, s, (9, 9, 46), RUBY); w.plate(b - f * 16 + UP * 80, UP, f, (14, 9, 28), RUBY)
        for x, y in ((-60, 76), (-34, 98), (54, 78)):
            for e in (-1, 1):
                w.ring(b + f * x + s * 27 * e + UP * y, UP, 10, 36, 6, 6, (GOLD, JADE)[(x + e) % 2])
    else:
        w.part = "tin in each hand"
        for e in (-1, 1):
            w.ring(c + s * 40 * e + UP * 30, UP, 11, 38, 6, 6, JADE if e > 0 else RUBY)


def ramps(w):
    r = np.random.default_rng(5000); R = 770.0; n = 120
    for k, (dr, T) in enumerate(((1, W.BLUE), (-1, W.BLUE))):
        P = lambda t: on_(dr * (math.tau * 1.55 * t) + (2.45 if dr > 0 else math.pi - 2.45), FL + 40 + 720 * t, R + (76 if k else -10))
        for i in range(n):
            t = i / n; A, B = P(t), P(t + 1 / n); c = (A + B) / 2; o = W.unit(c * np.array([1, 0, 1]))
            if c[2] > 640 and abs(c[0]) < 560 and c[1] > -330:
                continue
            d = W.unit(B - A); s = W.unit(np.cross(UP, d)); w.part = "ramp going up" if dr > 0 else "ramp going down"; w.plate(c, np.cross(d, s), d, (78, 13, float(np.linalg.norm(B - A)) * 0.97), W.BLUE)
            for e in (-1, 1):
                w.plate(c + s * 39 * e + UP * 13, s, d, (15, 8, float(np.linalg.norm(B - A)) * 0.97), JADE if dr > 0 else RUBY)
            if i % 6 == 3:
                g = d if dr > 0 else -d; g = W.unit(g * np.array([1, 0, 1])); carrier(w, c + UP * 8, g, (JADE, RUBY, GOLD)[(i // 6) % 3], (0, 1, 0, 2)[(i // 6) % 4], r)


def station(w):
    r = np.random.default_rng(40); w.part = "platform"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 98.0 * i, 98.0 * j
            if x * x + z * z < 850 ** 2 and not (-560 < z < -380):
                w.plate(np.array([x, FL - 14, z]), UP, Z, (93, 18, 93), W.BLUE)
    w.part = "tins sorted in rows"
    for i in range(9):
        for j in range(3):
            tin(w, np.array([-250.0 + 62 * i, FL - 2, 590.0 + 62 * j]), UP, (GOLD, JADE, RUBY)[i // 3], W.BLUE, 0.72, 2, j, "tins sorted in rows")
    w.part = "tin taken apart"; c = np.array([-330.0, FL - 4, 720.0])
    for q, (F, name) in enumerate(((W.BLUE, "rice"), (GOLD, "dal"), (JADE, "vegetable"), (GOLD, "bread"))):
        p = c + np.array([-20.0 - 56 * (q % 2), 34 + 74 * q, 20.0]); w.part = "tin taken apart"; w.ring(p, UP, 44, 33, 9, 14, RUBY if q % 2 else W.BLUE); w.plate(p - UP * 15, UP, X, (62, 6, 62), W.BLUE); w.part = name
        if name == "bread":
            for z in range(3):
                w.ring(p + UP * (4 + 9 * z), UP, 18, 8, 22, 8, F)
        else:
            for z in range(12):
                a = 2.4 * z; w.plate(p + on_(a, 14 + 5 * (z % 2), 9 * math.sqrt(z)), W.unit(r.normal(size=3) + UP), W.unit(r.normal(size=3)), (11, 8, 17), F if name != "rice" else (W.BLUE if z % 4 else JADE))
    w.part = "train with people hanging out"
    for i in range(6):
        x = -620 + 240 * i; z = -480.0; rr = math.hypot(x, z)
        if rr > 860:
            continue
        for q in range(4):
            y = FL + 40 + 56 * q
            for e in (1, -1):
                for v in range(3):
                    if v == 1 and q in (0, 1, 2) and e > 0:
                        continue
                    if q == 2:
                        continue
                    w.plate(np.array([x + 78 * (v - 1), y, z + e * 66]), Z, X, (53, 12, 74), RUBY if q in (0, 3) else GOLD)
        w.plate(np.array([x, FL + 244, z]), UP, X, (146, 14, 232), W.BLUE)
    for i in range(6):
        x = -620 + 240 * i
        if math.hypot(x, 480) < 860:
            w.part = "somebody hanging out of a door"; man(w, np.array([x, FL + 16, -402.0]), W.unit(np.array([0.5, 0, 1.0])), (JADE, GOLD)[i % 2], 0.8, W.BLUE, ((0.2, 1.0), (0.7, 0.4)), RUBY)
    w.part = "clock at half past eleven"; c = np.array([-600.0, 190.0, -330.0]); f = W.unit(-c * np.array([1, 0, 1])); f = W.unit(np.array([0.35, 0, 1.0])); s = np.cross(UP, f); w.ring(c, f, 92, 26, 16, 22, GOLD); w.plate(c - f * 8, f, UP, (120, 8, 120), W.BLUE)
    for q in range(12):
        a = math.tau * q / 12; v = UP * math.cos(a) + s * math.sin(a); w.plate(c + f * 4 + v * 70, f, v, (8, 8, 18), RUBY)
    for a, L in ((math.pi, 58), (-math.tau / 24, 38)):
        v = UP * math.cos(a) - s * math.sin(-a); w.plate(c + f * 12 + v * L * 0.5, f, v, (9, 8, L), JADE)
    w.rod([c - UP * 100, np.array([c[0], FL, c[2]])], 18, 18, 62, GOLD, normal=f)
    w.part = "cow that is in the way"; c = np.array([330.0, FL - 4, 690.0]); f = W.unit(np.array([-0.95, 0, 0.35])); s = np.cross(UP, f)
    for q in range(4):
        w.plate(c + f * (-60 + 38 * q) + UP * (92 + 4 * (q == 2)), f, UP, (64, 36, 62), W.BLUE if q % 2 else GOLD)
    w.plate(c + f * 92 + UP * 122, f, UP, (32, 40, 40), W.BLUE); w.plate(c + f * 120 + UP * 112, f, UP, (23, 14, 21), RUBY)
    for e in (-1, 1):
        w.rod([c + f * 88 + s * 15 * e + UP * 142, c + f * 92 + s * 28 * e + UP * 160, c + f * 98 + s * 22 * e + UP * 182], 9, 9, 20, JADE, normal=f); w.plate(c + f * 80 + s * 32 * e + UP * 128, f, s, (13, 7, 25), W.BLUE); w.plate(c + f * 102 + s * 19 * e + UP * 128, s, UP, (8, 6, 9), RUBY)
        for x in (-58, 48):
            w.plate(c + f * x + s * 21 * e + UP * 31, f, UP, (16, 16, 60), W.BLUE)
    w.rod([c - f * 78 + UP * 112, c - f * 94 + UP * 84, c - f * 90 + UP * 44], 7, 7, 26, W.BLUE, normal=s)
    w.part = "woman at a window"; c = np.array([640.0, 60.0, 440.0]); f = W.unit(np.array([-0.6, 0, 0.8])); s = np.cross(UP, f)
    for q in range(6):
        for v in range(3):
            if q == 3 and v == 1:
                continue
            w.plate(c + UP * (-228 + 76 * q) + s * 74 * (v - 1), f, s, (72, 14, 71), RUBY if (q + v) % 2 else W.BLUE)
    w.plate(c - f * 14 + UP * 4, f, UP, (38, 24, 44), JADE); w.plate(c - f * 8 + UP * 34, f, UP, (24, 24, 25), GOLD); w.rod([c + UP * 8 + f * 4, c + f * 54 + UP * 2], 10, 10, 28, GOLD, normal=UP); w.plate(c + UP * -36 + f * 12, UP, s, (24, 8, 80), GOLD); w.part = "tin on a string"; w.rod([c + f * 56, c + f * 56 - UP * 210], 5, 5, 50, W.BLUE, normal=f); tin(w, c + f * 56 - UP * 272, UP, GOLD, JADE, 0.8, 2, 2, "tin on a string")


def build(w):
    lunch(w)
    station(w)
    ramps(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "steel under the tins", "lunch tin", "painted mark", "man in a white cap", "long crate of tins", "bicycle hung with tins", "tin in each hand", "ramp going up", "ramp going down", "platform", "tins sorted in rows", "tin taken apart", "rice", "dal", "vegetable", "bread", "train with people hanging out", "somebody hanging out of a door", "clock at half past eleven", "cow that is in the way", "woman at a window", "tin on a string")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Suds", "membrane": "Shutthedoorplease", "cytoplasm": ("Petal", "rings"), "sky": "Nighttrain"}
FLORA = [
    {"species": "Chilli", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.51},
    {"species": "Banksia", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Bamboo", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Elephant", "element": "Mass", "count": 4},
    {"species": "Peafowl", "element": "Time", "count": 2},
    {"species": "Mantid", "element": "Charge", "count": 2},
    {"species": "Swallow", "element": "Space", "count": 4},
]
HIVES = []
