"""The boat shed on a park lake, in the second week of January."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "onlyswansinthedaytime"
SEED = 5127
NAME = "They Are Only Swans in the Daytime"
DESCRIPTION = "In the summer they are swans. There are nine of them, and they have got pedals, and a number on the side, and they go round the island for twenty minutes with somebody's aunt in. Then it is October, and a man comes with a rope. He takes them in one at a time, backwards, and he puts a sheet on each one, and he turns off the light. Nobody comes until Easter. Number seven leaks. Number four was in a film. They stand there nose to tail in the dark, all looking the same way, and there is ice on the slipway, and now and then one of the oars slides down the wall by itself and makes everybody jump. The core is a real one. It got in through the hole on Tuesday, when the lake went hard, and it has sat down in the middle, because that is where there was room. It has said good evening to all of them. It has asked about the fishing. None of them has said a word. It thinks that they are very well brought up, but it does wish that somebody would blink."
ORIGIN = {
    "maker": "a man with a rope and a big pot of white paint",
    "today": "if it has got a number on the side then you can ride on it",
    "needs": "a round timber shed with ice for a floor, nine big white pedal boats in the shape of swans standing nose to tail in a ring with long curved necks and orange beaks, numbers on their sides, half of them under dust sheets with only the heads out, oars leaning, lifebelts on hooks, a rowing boat upside down on trestles, rafters with a lantern, a ticket hut with the blind down, pots of paint, a coil of rope, icicles along the beams, and in the middle a colossal real swan sitting down with its feathers fluffed up and its neck in an S, looking politely at the nearest one",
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


def swan(w):
    """It has asked about the fishing."""
    w.part = "real swan"
    def skin_(x, y, d):
        return JADE if (int((d[1] + 1) * 11) % 3 or d[1] < -0.8) else W.BLUE
    coat(w, skin_, 1100, 490)
    w.part = "folded wing"
    for e in (-1, 1):
        for q in range(4):
            for k in range(9 - q):
                a = math.pi / 2 - e * (0.46 + 0.20 * k + 0.10 * q); th = 0.40 - 0.24 * q + 0.03 * k
                d = np.array([math.cos(th) * math.cos(a), math.sin(th), math.cos(th) * math.sin(a)])
                t_ = W.unit(-on_(a - math.pi / 2, 0, 1) * -e * 1.0 + UP * -0.30); t_ = W.unit(t_ - d * (t_ @ d))
                w.plate(d * (530 + 9 * (3 - q)), W.unit(d - t_ * 0.10), t_, (92, 16, 152), (JADE, W.BLUE, JADE, W.BLUE)[q])
    w.part = "tail"
    for k in range(5):
        g = 0.30 * (k - 2); w.rod([-Z * 500 + UP * 60 + X * 40 * (k - 2), -Z * 610 + UP * 150 + X * 90 * (k - 2)], 78, 16, 58, JADE, normal=UP)
    w.part = "long neck"
    N = [np.array(p, float) for p in ((330, -270, 400), (500, -240, 390), (640, -110, 300), (700, 60, 200), (650, 220, 220), (550, 370, 290), (410, 425, 400))]
    P = [N[i] * (1 - t) + N[i + 1] * t for i in range(6) for t in (0, 0.34, 0.67)] + [N[-1]]
    w.rod(P, 122, 104, 46, JADE, normal=Z, taper=lambda t: 1.25 - 0.55 * t)
    w.part = "polite head"
    c = np.array([345.0, 410.0, 450.0]); ball(w, c, 82, UP, JADE, 38, 18); f = W.unit(np.array([-0.80, -0.22, 0.42]))
    w.part = "beak"
    w.rod([c + f * 74, c + f * 130 - UP * 10, c + f * 190 - UP * 26], 78, 40, 38, GOLD, normal=UP, taper=lambda t: 1.1 - 0.5 * t); ball(w, c + f * 84 + UP * 34, 24, UP, RUBY, 15, 9)
    w.part = "eye that would like somebody to blink"
    for e in (-1, 1):
        p = W.unit(np.cross(UP, f)) * e; w.plate(c + p * 74 + f * 30 + UP * 26, p, UP, (36, 16, 36), RUBY)


def boat(w, a, i):
    """f is the way it is looking, s is out to the wall"""
    f, s = on_(a + math.pi / 2, 0, 1), on_(a, 0, 1); c = on_(a, -500, 800); covered = i % 2
    w.part = "swan boat"
    for q in range(3):
        for k in range(16):
            g = math.tau * k / 16; rr = (0.74, 0.96, 1.0)[q]; p = c + f * 176 * rr * math.cos(g) + s * 88 * rr * math.sin(g) + UP * (-58 + 40 * q)
            n = W.unit(f * math.cos(g) / 176 + s * math.sin(g) / 88 - UP * (0.004 if q == 0 else 0)); w.plate(p, n, W.unit(np.cross(UP, n)), (38, 16, 48), RUBY if q == 2 else W.BLUE)
    w.part = "tail of a boat"
    for k in range(3):
        w.rod([c - f * 160 + UP * 40, c - f * 210 + UP * (90 + 34 * k)], 56 - 8 * k, 14, 58, W.BLUE, normal=s)
    w.part = "neck of a boat"
    Q = [c + f * x + UP * y for x, y in ((150, 30), (196, 90), (206, 170), (180, 250), (176, 330), (212, 384))]
    w.rod(Q, 48, 42, 38, W.BLUE, normal=s, taper=lambda t: 1.25 - 0.45 * t)
    h = c + f * 226 + UP * 392; w.part = "head of a boat"; ball(w, h, 34, UP, W.BLUE, 25, 14)
    w.rod([h + f * 30 - UP * 4, h + f * 84 - UP * 26], 30, 20, 30, GOLD, normal=UP, taper=lambda t: 1.2 - 0.5 * t)
    for e in (-1, 1):
        w.plate(h + s * 30 * e + f * 14 + UP * 8, W.unit(s * e + f * 0.3), UP, (15, 10, 15), JADE)
    if covered:                                                      # only the head out
        w.part = "dust sheet"
        for x in range(-3, 3):
            for y in range(-2, 3):
                fall = 0.0 if abs(y) < 2 else 1.0; X_ = x * 56 + 26
                p = c + f * X_ + s * (50 * y) + UP * (150 - 9 * abs(x + 0.5) + 8 * math.sin(2 * x + y) - 78 * fall)
                w.plate(p, W.unit(UP + s * 1.7 * fall * (1 if y > 0 else -1)), f, (47 if not fall else 118, 12, 52), RUBY if (x + y) % 5 == 0 else GOLD)
    else:
        w.part = "seat"
        for e in (-1, 1):
            w.plate(c + s * 36 * e - f * 20 + UP * 50, UP, f, (58, 18, 62), JADE); w.plate(c + s * 36 * e - f * 58 + UP * 92, f, UP, (58, 16, 74), JADE)
        w.part = "pedals"
        for e in (-1, 1):
            w.ring(c + f * 60 + s * 34 * e + UP * 50, s, 25, 12, 9, 9, GOLD)
    w.part = "number on the side"
    b = c - s * 106 - UP * 4; w.plate(b, -s, UP, (66, 10, 66), GOLD if covered else RUBY)
    o = b - s * 14
    if i == 7:
        w.plate(o + UP * 20, -s, f, (12, 10, 38), W.BLUE); w.rod([o + UP * 14 + f * 14, o - UP * 24 - f * 8], 12, 10, 38, W.BLUE, normal=s)
    elif i == 4:
        w.rod([o + UP * 24 + f * 4, o - UP * 2 - f * 18], 11, 10, 34, W.BLUE, normal=s); w.plate(o - UP * 6, -s, f, (11, 10, 42), W.BLUE); w.plate(o - UP * 8 + f * 10 - s * 8, -s, UP, (11, 10, 44), W.BLUE)
    else:
        w.ring(o + UP * 9, s, 13, 10, 9, 8, W.BLUE); w.rod([o + f * 12 + UP * 4, o + f * 4 - UP * 26], 10, 10, 32, W.BLUE, normal=s)


def shed(w):
    w.part = "ice"
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, z = 96.0 * i + 48 * (j % 2), 84.0 * j; r = math.hypot(x, z)
            if 300 < r < 850:
                h = math.sin(12.9898 * i + 78.233 * j) * 43758.5453; h -= math.floor(h)
                w.plate(np.array([x, -640.0 - 14 * h, z]), W.unit(UP + X * 0.05 * (h - 0.5)), X, (90 - 10 * h, 13, 78), JADE if h > 0.72 else W.BLUE)
    w.part = "timber wall"
    A0, A1 = math.pi / 2 + 0.72, math.pi / 2 + math.tau - 0.72; n = 46
    for k in range(n):
        a = A0 + (A1 - A0) * (k + 0.5) / n; R = 1010
        if k % 11 == 5:
            continue                                                 # a gap, for the wind
        P = [on_(a, y, math.sqrt(max(0, 1060 ** 2 - y * y)) if abs(y) > 380 else 985) for y in (-420, -300, -180, -60, 60, 180, 300)]
        w.rod(P, (A1 - A0) * R / n * 0.86, 18, 112, (W.BLUE, RUBY, W.BLUE, RUBY, GOLD)[k % 5] if k % 2 else W.BLUE, normal=on_(a, 0, 1))
    w.part = "rafter"
    for i in range(10):
        a = math.pi / 2 + math.tau * (i + 0.5) / 10
        w.rod([on_(a, 420, 940), on_(a, 640, 760), on_(a, 850, 470), on_(a, 960, 200)], 42, 58, 92, RUBY, normal=on_(a + math.pi / 2, 0, 1))
        w.part = "icicle"
        for j in range(5):
            t = (j + 0.5) / 5; p = on_(a, 440 + 400 * t, 880 - 370 * t); L = 60 + 50 * math.sin(3 * i + 2.3 * j); 
            if np.linalg.norm(p - UP * L) > 600:
                w.rod([p - UP * 24, p - UP * (30 + L)], 17, 17, 30, W.BLUE, normal=Z, taper=lambda t: 1.2 - 0.9 * t)
        w.part = "rafter"
    for r_, y in ((620, 748), (330, 905)):
        w.ring(UP * y, UP, r_, 34, 40, int(math.tau * r_ / 88), RUBY)
    w.part = "lifebelt"
    for i in range(7):
        a = math.pi / 2 + 0.98 + (math.tau - 1.96) * i / 6; c = on_(a, 215, 950); u = on_(a, 0, 1)
        w.ring(c, u, 58, 34, 36, 16, GOLD); 
        for j in range(4):
            g = math.pi / 4 + math.pi / 2 * j; w.plate(c - u * 22 + (on_(a + math.pi / 2, 0, 1) * math.cos(g) + UP * math.sin(g)) * 58, u, on_(a + math.pi / 2, 0, 1) * math.cos(g) + UP * math.sin(g), (24, 9, 50), W.BLUE)
    w.part = "oar"
    for i in range(6):
        a = math.pi / 2 + 1.22 + 0.78 * i; b, tp = on_(a, -330, 930), on_(a + 0.17, 270, 900); w.rod([b, tp], 16, 16, 80, GOLD, normal=on_(a, 0, 1)); d = W.unit(tp - b); w.rod([tp, tp + d * 120], 56, 13, 56, GOLD, normal=on_(a, 0, 1))
    w.part = "lantern"
    c = np.array([380.0, 560.0, 560.0]); w.rod([c + UP * 220, c + UP * 74], 8, 8, 50, W.BLUE, normal=Z); w.ring(c + UP * 56, UP, 34, 16, 16, 8, GOLD); w.ring(c, UP, 44, 70, 10, 8, GOLD); w.ring(c - UP * 52, UP, 44, 14, 16, 8, RUBY); ball(w, c, 22, UP, RUBY, 14, 10)
    w.part = "pot of white paint"
    for (x, z, t) in ((-330, 560, RUBY), (-230, 620, GOLD), (330, 610, RUBY)):
        c = np.array([x, -600.0, float(z)]); w.ring(c, UP, 42, 62, 11, 10, t); w.ring(c + UP * 34, UP, 26, 10, 34, 8, W.BLUE)
    w.rod([np.array([-330.0, -560.0, 560.0]), np.array([-290.0, -480.0, 570.0])], 14, 12, 42, GOLD, normal=Z)
    w.part = "coil of rope"
    for q in range(4):
        w.ring(np.array([150.0, -618.0 + 21 * q, 640.0]), UP, 76 - 5 * q, 19, 20, 17, GOLD)


def build(w):
    swan(w)
    for i in range(9):
        a = math.pi / 2 + math.tau * (i + 0.5) / 9 + 0.0
        boat(w, a, i + 1)
    shed(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "real swan", "folded wing", "tail", "long neck", "polite head", "beak", "eye that would like somebody to blink", "swan boat", "tail of a boat", "neck of a boat", "head of a boat", "dust sheet", "seat", "pedals", "number on the side", "ice", "timber wall", "rafter", "icicle", "lifebelt", "oar", "lantern", "pot of white paint", "coil of rope")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Flock", "membrane": "Girders", "cytoplasm": ("Snowflake", "layers"), "sky": "Hush"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Swallow", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
