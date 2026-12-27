"""A circus tent, at six in the morning, in a field that was only a field last night."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "putuproundtheelephant"
SEED = 5073
NAME = "It Goes Up Round the Elephant"
DESCRIPTION = "There is an order to it. First you put the elephant where you want the middle. Then you put the tent up round her. People have tried it the other way. She holds the big rope, and somebody says hup, and she walks backwards four steps, and there it is, there is a roof. It weighs as much as a house and it is as thin as a shirt. Outside there are sixty men with hammers, and they all hit the same peg one after another, round and round, and they never miss, and nobody knows who started it. Inside it is stripy. The light comes in red, and then yellow, and then red. There is a man up on the king pole with a mouthful of string. The clown has not got his face on yet, and he is quite cross, and he is looking for a kettle. There was a very small boy asleep in this field with a kite. He is still asleep. The core is Mabel. She has put up four thousand tents. She has never once been told that it was good. She does look up, though, when it goes tight, every time, and so do they all."
ORIGIN = {
    "maker": "sixty men who hit it one after another",
    "today": "if you hear hup then walk backwards",
    "needs": "a huge round roof of striped cloth going up to a point with the light coming through the stripes, four tall king poles with flags, long ropes from the edge down to a ring of pegs, men in a row hauling, steps of benches half built all round, a ring with sawdust in it, trapezes tied up out of the way, a string of lamps, a clown in braces with a kettle, a seal in a bath, a boy asleep with a kite, and in the middle an old elephant with great flat ears and a rope in the end of her trunk, looking up",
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


def mabel(w):
    """She does look up, though."""
    w.part = "elephant"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.44 * e, y - 0.10) < 0.12 for e in (-1, 1)):
                return None
            if math.hypot(x, y - 0.50) < 0.22:
                return GOLD if math.hypot(x, y - 0.50) > 0.11 else RUBY     # what she wears
        return JADE if math.sin(8 * d[1] + 1.4 * math.sin(5 * d[0])) > 0.80 else W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "elephant ear"
    for e in (-1, 1):
        for q in range(7):
            for k in range(7):
                g = -1.15 + 2.3 * k / 6
                r = 90 + 62 * q
                edge = 1.0 - 0.10 * abs(k - 3) + (0.12 if k > 3 else -0.10)
                if r > 490 * edge:
                    continue
                p = X * e * (390 + r * math.cos(g) * 0.92) + UP * (90 + r * math.sin(g) * 1.02) + Z * (60 - 0.10 * r + 16 * math.sin(2 * k + q))
                w.plate(p, W.unit(Z + X * 0.25 * e + UP * 0.12 * math.sin(2 * k)), W.unit(X * e * math.cos(g) + UP * math.sin(g)), (2.3 * r / 6 * 0.88, 17, 54), JADE if q < 5 else GOLD)
    w.part = "trunk"
    P = [FACE * 480 + UP * 0, FACE * 600 - UP * 110, FACE * 650 - UP * 300, FACE * 640 - UP * 460 + X * 40, FACE * 660 - UP * 560 + X * 150, FACE * 690 - UP * 500 + X * 270, FACE * 680 - UP * 380 + X * 300]
    w.rod(P, 150, 128, 46, W.BLUE, normal=X, taper=lambda t: 1.1 - 0.62 * t)
    for q in range(7):
        t = 0.10 + 0.12 * q
        i = int(t * 6); f = t * 6 - i
        c = P[i] + (P[i + 1] - P[i]) * f
        w.ring(c, W.unit(P[i + 1] - P[i]), 96 * (1.1 - 0.62 * t), 30, 14, 13, JADE)
    w.part = "tusk"
    for e in (-1, 1):
        w.rod([spot(FACE, 0.32 * e, -0.34, 500)[0], spot(FACE, 0.36 * e, -0.46, 640)[0], spot(FACE, 0.34 * e, -0.40, 760)[0]], 46, 42, 46, GOLD, normal=UP, taper=lambda t: 1.15 - 0.7 * t)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.44 * e, 0.10, [(56, 20, GOLD), (32, 22, RUBY)], 512)
        P = [spot(FACE, 0.44 * e + 0.15 * math.cos(g), 0.13 + 0.09 * math.sin(g), 518)[0] for g in np.linspace(0.2, math.pi - 0.2, 6)]
        w.rod(P, 24, 22, 32, JADE, normal=FACE)
    w.part = "big rope"
    c = FACE * 680 - UP * 370 + X * 300
    P = [c, c + UP * 330 + X * 100 - Z * 60, np.array([330.0, 780.0, 300.0]), np.array([120.0, 990.0, 60.0])]
    w.rod(P, 24, 24, 44, GOLD, normal=Z)


def tent(w):
    w.part = "cloth"
    n = 48
    A = [np.array([0.0, 1040.0, 0.0])]
    prof = [(120, 1010), (230, 900), (350, 800), (480, 712), (610, 636), (740, 566), (860, 500), (960, 430)]
    for j in range(len(prof) - 1):
        (r0, y0), (r1, y1) = prof[j], prof[j + 1]
        for k in range(n):
            a = math.tau * (k + 0.5) / n
            stripe = (k // 3) % 4
            t = (RUBY, W.BLUE, GOLD, W.BLUE)[stripe]
            m = max(1, 1)
            r, y = (r0 + r1) / 2, (y0 + y1) / 2 - 12 * math.sin(math.pi * ((k % 3) + 0.5) / 3)
            if j == 0 and k % 2:
                continue
            f = W.unit(on_(a, 0, r1 - r0) + UP * (y1 - y0))
            o = W.unit(np.cross(on_(a + math.pi / 2, 0, 1), f))
            w.plate(on_(a, y, r), o, f, (math.tau * r / n * (1.7 if j == 0 else 0.88), 13, math.hypot(r1 - r0, y1 - y0) * 0.90), t)
    w.part = "side"                                                  # and a wavy edge, and the walls
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        t = (RUBY, W.BLUE, GOLD, W.BLUE)[(k // 3) % 4]
        w.plate(on_(a, 380 - 14 * ((k % 3) == 1), 978), on_(a, 0, 1), UP, (108, 13, 62), GOLD if t == RUBY else RUBY if t == GOLD else JADE)
        if math.sin(a) > 0.70 or k % 12 in (10, 11):
            continue                                                 # not all of it is up yet
        for q in range(5):
            w.plate(on_(a, 270 - 118 * q, 1000 + 10 * math.sin(2.1 * k)), W.unit(on_(a, 0, 1) + 0.22 * math.sin(2.1 * k) * on_(a + math.pi / 2, 0, 1)), UP, (112, 12, 104), t)
    w.part = "king pole"
    for i in range(4):
        a = math.pi / 4 + math.pi / 2 * i
        P = [on_(a, -640, 590), on_(a, 0, 590), on_(a, 640, 590)]
        w.rod(P, 38, 38, 84, JADE if i % 2 else GOLD, normal=X)
        for q in range(5):
            w.ring(on_(a, -480 + 240 * q, 590), UP, 32, 30, 14, 7, RUBY)
    w.part = "lamps"
    for i in range(4):
        a0 = math.pi / 4 + math.pi / 2 * i
        p, q_ = on_(a0, 520, 590), on_(a0 + math.pi / 2, 520, 590)
        for q in range(11):
            t = (q + 0.5) / 11
            c = p + (q_ - p) * t
            c = c * (640 / max(1e-3, math.hypot(c[0], c[2]))) * np.array([1, 0, 1]) + UP * (520 - 90 * math.sin(math.pi * t))
            ball(w, c, 16, UP, GOLD if q % 2 else W.BLUE, 15, 9)


def morning(w):
    w.part = "bench"
    for q in range(4):
        r = 800 + 64 * q
        y = -590 + 66 * q
        n = int(math.tau * r / 124)
        for k in range(n):
            a = math.tau * (k + 0.5) / n
            if math.sin(a) > 0.72 or (q > 1 and 3.5 < (a % math.tau) < 4.2):
                continue
            w.plate(on_(a, y, r), UP, on_(a, 0, 1), (112, 14, 44), JADE if (k // 4 + q) % 2 else W.BLUE)
            if k % 4 == 0:
                w.plate(on_(a, y - 38, r), on_(a + math.pi / 2, 0, 1), UP, (30, 13, 56), GOLD)
    w.part = "ring"
    for q in range(2):
        for k in range(44):
            a = math.tau * (k + 0.5 * q) / 44
            w.plate(on_(a, -650 + 36 * q, 640), on_(a, 0, 1), UP, (78, 30, 31), RUBY if (k // 2) % 2 else GOLD)
    w.part = "hauler"
    for i in range(6):
        c = np.array([-690.0 + 60 * i, -610.0 - 16 * i, 420.0 + 64 * i])
        g = W.unit(np.array([0.55, 0.1, -0.4]))
        if np.linalg.norm(c) > 1060:
            continue
        person(w, c, W.unit(UP - g * 0.35), g, (RUBY, GOLD, JADE)[i % 3], legs=W.BLUE, k=1.6, arms=((1.2, 0.3), (1.2, 0.1)))
    P = [np.array([-560.0, -450.0, 380.0]), np.array([-590.0, -100.0, 420.0]), np.array([-640.0, 330.0, 420.0])]
    w.rod(P, 15, 15, 58, GOLD, normal=Z)
    w.part = "clown"                                                 # he has not got his face on yet
    c = np.array([500.0, -690.0, 560.0])
    person(w, c, UP, W.unit(np.array([-0.4, 0, 0.8])), JADE, legs=RUBY, k=2.3, arms=((1.0, 0.1), (0.2, -0.7)))
    for q, R in enumerate((26, 40, 26)):
        w.ring(c + np.array([-60.0, 150.0 + 24 * q, 90.0]), UP, R, 23, 14, max(6, int(math.tau * R / 26)), GOLD)
    for e in (-1, 1):
        ball(w, c + UP * 226 + X * 42 * e, 22, UP, RUBY, 17, 11)
    w.part = "bath"
    c = np.array([700.0, -560.0, 200.0])
    for q in range(3):
        for k in range(16):
            g = math.tau * k / 16
            w.plate(c + UP * 30 * q + np.array([64 * math.cos(g), 0, 104 * math.sin(g)]) * (0.9 + 0.08 * q), W.unit(np.array([math.cos(g), 0, 0.6 * math.sin(g)])), UP, (32, 11, 26), W.BLUE if q < 2 else GOLD)
    w.rod([c + UP * 40 + Z * 50, c + UP * 90, c + UP * 170 - Z * 20, c + UP * 200 - Z * 70], 62, 54, 42, JADE, normal=X, taper=lambda t: 1.15 - 0.6 * t)
    ball(w, c + UP * 262 - Z * 76, 34, UP, RUBY, 22, 11)
    w.part = "trapeze"
    for i, a in enumerate((2.9, 0.25, 4.3, 5.1)):
        c = on_(a, 330, 700); v = on_(a + math.pi / 2, 0, 1)
        w.rod([c - v * 60, c + v * 60], 15, 15, 40, RUBY, normal=UP)
        for e in (-1, 1):
            w.rod([c + v * 56 * e, c + v * 50 * e + UP * 190], 8, 8, 46, GOLD, normal=on_(a, 0, 1))


def build(w):
    mabel(w)
    morning(w)
    tent(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "elephant", "elephant ear", "trunk", "tusk", "eye", "big rope", "cloth", "side", "king pole", "lamps", "bench", "ring", "hauler", "clown", "bath", "trapeze")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bigparade", "membrane": "Elephantwalk", "cytoplasm": ("Matinee", "rings"), "sky": "Everybodysball"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Ladybird", "element": "Charge", "count": 2},
    {"species": "Lacewing", "element": "Space", "count": 4},
]
HIVES = []
