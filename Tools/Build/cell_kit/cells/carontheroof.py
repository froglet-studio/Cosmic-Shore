"""The roof of the Senate House in Cambridge, on a Sunday morning in June 1958."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "carontheroof"
SEED = 5205
NAME = "It Was Not There on Saturday"
DESCRIPTION = "It was there when they opened the curtains. It is a very grand building, with pillars, and nobody is let on the grass, and there was a car on the roof. It was not on the edge. It was right on the top, on the pointed bit, looking down at everybody, eighty feet up. A small old black one. It looked as if it had parked. People came out of church and they stood there with their hats on the backs of their heads. The university said that it was very serious, and that it wanted to know who, and it also wanted to know how. The fire brigade came, and the police, and the army had a think about it. They had a crane. The crane was not tall enough. In the end they had to cut it up and bring it down in bits, and that took them most of a week. It had gone up in one night. It took twelve people, and some rope, and some poles, and a plank, and they had to get across the gap at the top where people jump. Two policemen had walked past, and there were some girls whose job it was to talk to them. Nobody told. They waited fifty years, and then they had a dinner, and they told everybody how they did it. One of them built bridges by then. The core is the car. It has never been anywhere so nice. It is not sure about the handbrake."
ORIGIN = {
    "maker": "twelve students with a rope and a plank",
    "today": "if you know how a crane works then you do not need one",
    "needs": "the top of a great pale roof in the sun with stone railings and vases all round the edge, tall pillars going down, the towers and pinnacles of a town standing up all round it at the same height, some rope left behind, a plank, one shoe, pigeons who have moved over, a ladder with a fireman on it which is too short, a policeman with a notebook, a crowd a long way down with all of their faces up, a professor in a dressing gown at a window, some students who are looking at something else, and in the middle, sitting on the very top with its wheels each side, a small round old car with two big lamps like eyes",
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



FL = -700.0


def car(w):
    """It is not sure about the handbrake."""
    w.part = "radiator"
    for e in (-1, 1):
        w.rod([np.array([178.0 * e, y, 560.0]) for y in np.linspace(-300, 130, 7)], 40, 44, 66, GOLD, normal=Z)
    w.rod([np.array([178 * math.cos(g), 130 + 78 * math.sin(g), 560.0]) for g in np.linspace(0, math.pi, 9)], 40, 44, 58, GOLD, normal=Z)
    for i in range(-4, 5):
        w.rod([np.array([34.0 * i, y, 548.0]) for y in np.linspace(-296, 146 + 40 * math.cos(i * 0.36), 7)], 20, 20, 66, W.BLUE, normal=Z)
    ball(w, np.array([0.0, 250.0, 560.0]), 26, UP, GOLD, 17, 10)
    w.part = "body"
    for j in range(8):
        for i in (-1, 1):
            for q in range(3):
                x = (228 + 70 * q) * i; y = -290 + 68 * j
                if math.hypot(abs(x) - 335, y - 40) > 90:
                    w.plate(np.array([x, y, 500.0 - 24 * q]), W.unit(Z + X * 0.32 * i), UP, (68, 18, 65), RUBY)
    for e in (-1, 1):
        for j in range(8):
            for q in range(14):
                z = 420 - 72 * q; y = -290 + 68 * j
                w.plate(np.array([(462 + 20 * math.sin(math.pi * (q + 1) / 15)) * e, y, z]), X, UP, (69, 17, 65), W.BLUE if q in (5, 9) and j > 0 else RUBY)
    for j in range(8):
        for i in range(12):
            w.plate(np.array([76.0 * (i - 5.5), -290 + 68 * j, -585.0]), Z, UP, (73, 17, 65), W.BLUE)
    w.part = "bonnet"
    for q in range(4):
        for i in range(-5, 6):
            w.plate(np.array([72.0 * i, 268 - 0.55 * 1.5 * i * i, 500.0 - 58 * q]), W.unit(UP + X * 0.10 * i), Z, (69, 17, 55), RUBY if abs(i) != 1 else JADE)
    w.part = "windscreen"
    for e in (-1, 1):
        w.rod([np.array([400.0 * e, y, 300.0 - 0.10 * (y - 270)]) for y in np.linspace(280, 560, 5)], 34, 34, 64, RUBY, normal=Z)
    for y in (290, 560):
        w.rod([np.array([x, y, 300.0 - 0.10 * (y - 270)]) for x in np.linspace(-384, 384, 11)], 30, 32, 72, RUBY, normal=Z)
    w.rod([np.array([110.0, 306.0, 322.0]), np.array([210.0, 480.0, 302.0])], 10, 10, 62, GOLD, normal=Z)
    w.part = "side window"
    for e in (-1, 1):
        for z in (280, 60, -200, -500):
            w.rod([np.array([462.0 * e, y, float(z)]) for y in np.linspace(262, 560, 5)], 32, 24, 68, RUBY, normal=X)
    w.part = "roof of the car"
    for i in range(-6, 7):
        for q in range(12):
            w.plate(np.array([73.0 * i, 600 - 1.35 * i * i, 264.0 - 72 * q]), W.unit(UP + X * 0.045 * i), Z, (70, 17, 69), JADE)
    w.part = "back of the car"
    for i in range(-5, 6):
        for j in range(5):
            if j in (1, 2, 3) and abs(i) < 4:
                continue
            w.plate(np.array([76.0 * i, 290.0 + 64 * j, -580.0]), Z, UP, (73, 17, 61), RUBY)
    w.part = "bottom of the car"
    for i in range(-5, 6):
        for q in range(14):
            w.plate(np.array([76.0 * i, -336.0 if math.hypot(76 * i, 460 - 72 * q) > 300 else -452.0, 460.0 - 72 * q]), UP, Z, (73, 15, 69), W.BLUE)
    w.part = "big lamp"
    for e in (-1, 1):
        c = np.array([335.0 * e, 40.0, 600.0])
        for R, z, t, m, h in ((104, 30, GOLD, 20, 60), (78, 10, W.BLUE, 15, 26), (46, 14, JADE, 11, 26)):
            w.ring(c + Z * z, Z, R, h, 26, m, t)
        w.plate(c + Z * 16, Z, UP, (42, 24, 42), JADE)
    w.part = "mudguard"
    for e in (-1, 1):
        for zc in (330.0, -430.0):
            w.rod([np.array([560.0 * e, -400 + 245 * math.sin(g), zc + 245 * math.cos(g)]) for g in np.linspace(0.12, math.pi - 0.12, 12)], 150, 17, 62, JADE, normal=X) if False else [w.plate(np.array([560.0 * e, -400 + 245 * math.sin(g), zc + 245 * math.cos(g)]), np.array([0, math.sin(g), math.cos(g)]), X, (60, 17, 150), JADE) for g in np.linspace(0.15, math.pi - 0.15, 12)]
        w.plate(np.array([560.0 * e, -372.0, -50.0]), UP, Z, (146, 16, 250), JADE)
    w.part = "wheel"
    for e in (-1, 1):
        for zc in (330.0, -430.0):
            c = np.array([560.0 * e, -400.0, zc]); w.ring(c, X, 186, 84, 40, 24, W.BLUE); w.ring(c, X, 146, 50, 18, 18, GOLD); w.ring(c, X, 34, 60, 22, 9, GOLD)
            for k in range(12):
                g = math.tau * k / 12; v = np.array([0, math.sin(g), math.cos(g)]); w.plate(c + v * 92, X, v, (9, 11, 82), GOLD)
    w.part = "bumper and number plate"
    w.rod([np.array([x, -350.0, 640.0 - 0.00022 * x * x]) for x in np.linspace(-440, 440, 12)], 40, 20, 76, GOLD, normal=Z)
    for i in range(5):
        w.plate(np.array([48.0 * (i - 2), -262.0, 616.0]), Z, X, (62, 14, 46), W.BLUE)
        for j in range(2 + i % 2):
            w.plate(np.array([48.0 * (i - 2) + 6 * (-1) ** j, -262.0 + 18 * (j - 0.5), 628.0]), Z, X if (i + j) % 2 else UP, (8, 7, 26), RUBY)


def roof(w):
    w.part = "great pale roof"
    for e in (-1, 1):
        for i in range(9):
            for q in range(-9, 10):
                x = 50 + 92 * i; y = -606 - 0.24 * x; z = 90.0 * q
                if math.sqrt((x + 46) ** 2 + (y - 14) ** 2 + (abs(z) + 45) ** 2) < 1130:
                    w.plate(np.array([e * x, y, z + 45 * (i % 2) * 0]), W.unit(UP + X * 0.24 * e), Z, (89, 16, 87), W.BLUE)
    w.part = "stone railing"
    for k in range(46):
        a = math.tau * k / 46
        if math.sin(a) > 0.82:
            continue
        R = 900; w.plate(on_(a, -560, R), UP, on_(a + math.pi / 2, 0, 1), (54, 18, math.tau * R / 46 * 0.96), W.BLUE); w.rod([on_(a, -664, R - 6), on_(a, -610, R - 6), on_(a, -574, R - 6)], 26, 26, 40, W.BLUE, normal=on_(a, 0, 1), taper=lambda t: 0.8 + 0.7 * math.sin(math.pi * t))
        if k % 6 == 0:
            w.part = "stone vase"
            for j, r_ in enumerate((18, 30, 38, 26)):
                w.ring(on_(a, -536 + 30 * j, R), UP, r_, 28, 12, 9, JADE)
            w.part = "stone railing"
    w.part = "town with pinnacles"
    for q in range(16):
        a = 0.62 - q * (math.pi + 1.24) / 15; H = (5, 8, 6, 10, 4)[q % 5]
        for j in range(H):
            y = -470 + 86 * j; R = min(1010, math.sqrt(1115 ** 2 - (abs(y) + 45) ** 2) - 40); o = on_(a, 0, 1); s = np.cross(UP, o); wd = 96 if q % 2 else 74
            for e in (-1, 1):
                w.plate(on_(a, y, R) + s * wd * 0.5 * e, W.unit(o - s * 0.45 * e), UP, (wd, 14, 82), W.BLUE)
            if j == H - 2:
                w.plate(on_(a, y, R - 34), o, UP, (24, 12, 52), GOLD)
        y = -470 + 86 * H - 40; R = min(1010, math.sqrt(1115 ** 2 - (abs(y) + 160) ** 2) - 40) if abs(y) + 160 < 1080 else 300
        for i in range(4):
            w.plate(on_(a, y + 20 + 46 * i, R), W.unit(on_(a, 0, 1)), UP, (78 - 20 * i, 26, 44), RUBY if q % 2 else JADE)
    w.part = "somebody who came up to see"
    for x, z, t, a, h in ((-560, 520, JADE, 1.0, ((0.3, 0.4), (0.7, 1.3))), (590, 500, RUBY, 2.0, ((0.9, 2.3), (0.4, 0.6))), (-760, 260, JADE, 0.6, ((0.4, 0.8), (0.9, 2.2))), (780, 230, JADE, 2.6, ((0.4, 0.8), (0.4, 0.8)))):
        c = np.array([float(x), -600 - 0.24 * abs(x), float(z)]); p, f, u, s = man(w, c, on_(a, 0.1, 1), t, 0.80, GOLD, h, W.BLUE)
        if t == JADE:
            for j in range(3):
                w.ring(p(0, 370 + 22 * j, 0), u, (44, 38, 26)[j], 20, 13, 9, JADE)
        else:
            w.plate(p(0, 386, 0), u, W.unit(f + s), (92, 9, 92), RUBY)
    w.part = "rope left behind"
    w.rod([np.array([-330.0 + 90 * math.cos(g) * (1 - 0.03 * g), -664.0 + 4 * g, 690.0 + 60 * math.sin(g) * (1 - 0.03 * g)]) for g in np.linspace(0, 11, 34)], 15, 15, 48, GOLD, normal=UP)
    w.part = "plank"
    w.plate(np.array([330.0, -664.0, 700.0]), W.unit(UP + X * 0.24), W.unit(Z + X * 0.4), (52, 14, 250), RUBY)
    w.part = "pigeon that has moved over"
    for q in range(11):
        a = 0.5 - q * 0.41; c = on_(a, -536, 900); f = -on_(a, 0, 1); w.rod([c - f * 26 + UP * 14, c + UP * 20, c + f * 18 + UP * 30], 24, 22, 24, W.BLUE if q % 3 else RUBY, normal=UP); w.plate(c + f * 26 + UP * 52, f, UP, (15, 17, 17), JADE)


def build(w):
    car(w)
    roof(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "radiator", "body", "bonnet", "windscreen", "side window", "roof of the car", "back of the car", "bottom of the car", "big lamp", "mudguard", "wheel", "bumper and number plate", "great pale roof", "stone railing", "stone vase", "town with pinnacles", "somebody who came up to see", "rope left behind", "plank", "pigeon that has moved over")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gears", "membrane": "Scrapyard", "cytoplasm": ("Commuters", "streams"), "sky": "Hehasntgotalicence"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Swift", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Lacewing", "element": "Space", "count": 4},
]
HIVES = []
