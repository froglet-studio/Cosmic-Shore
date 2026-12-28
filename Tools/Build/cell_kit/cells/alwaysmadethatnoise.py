"""The engine room of a very big ship, four floors down, on the ninth night out."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, hull, line

KEY = "alwaysmadethatnoise"
SEED = 5108
NAME = "It Has Always Made That Noise"
DESCRIPTION = "Upstairs they are dancing. They have got a palm tree up there. Down here it is as hot as soup, and there are eight pistons as tall as houses, and they go up and down, up and down, seventy-six times a minute, and there is a man whose job is to put his hand in between them with an oil can. You learn when. It is all brass, and everything is wet. There is a dial from the bridge with a bell on it, and it says full ahead, and it has said full ahead since Southampton. There is a kettle on the hot pipe. The chief engineer has been with this engine since she was a drawing. He does not look at the dials. He puts one end of a screwdriver on the metal, and he puts the other end in his ear, and he shuts his eyes. She says tunk, hiss, tunk, hiss. Seven of them say that. The core is the chief. He has just been to number six. He has gone back to number six. It says tunk, hiss, tick. Everybody has stopped with their mug half way up. It has always made that noise, he says. He did not say it straight away."
ORIGIN = {
    "maker": "a man who would rather listen than look",
    "today": "if it says tick then put down your mug",
    "needs": "a deep iron hall with eight tall engines standing round it, each one a fat shining cylinder on four legs with a thick rod coming down out of it to a great crank, every one at a different height, a shaft as thick as a tree going round underneath, iron walkways with railings and ladders, pipes bending everywhere, a round brass dial with a handle and a bell, small dials, oil cans with long thin spouts, men in vests with mugs, a kettle on a pipe, valves with wheels, steam, a spanner as long as a man, and in the middle a face with a big beard and a cap, his eyes shut, and a screwdriver standing in his ear",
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


def chief(w):
    """He did not say it straight away."""
    w.part = "chief"
    def skin_(x, y, d):
        if d @ FACE > 0 and any(math.hypot(x - 0.58 * e, y - 0.0) < 0.12 for e in (-1, 1)):
            return RUBY
        if d[1] < -0.16 + 0.3 * abs(d[0]) and d @ FACE > -0.5 and not (abs(x) < 0.28 and y > -0.30):
            return GOLD if (int((x + 2) * 13)) % 4 else W.BLUE
        return W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "eye"                                                   # he would rather listen
    for e in (-1, 1):
        w.rod([spot(FACE, 0.34 * e + 0.19 * math.cos(g), 0.20 - 0.10 * math.sin(g), 522)[0] for g in np.linspace(0, math.pi, 9)], 36, 30, 34, RUBY, normal=FACE)
        w.rod([spot(FACE, 0.34 * e + (t - 0.5) * 0.44, 0.40 + 0.06 * math.sin(math.pi * t) - 0.12 * e * (0.5 - t), 526)[0] for t in np.linspace(0, 1, 6)], 50, 36, 38, GOLD, normal=FACE)
    w.rod([spot(FACE, 0.03, 0.50, 520)[0], spot(FACE, 0.05, 0.34, 524)[0]], 20, 22, 40, RUBY, normal=FACE)
    w.part = "nose"
    ball(w, spot(FACE, 0, 0.0, 540)[0], 66, UP, RUBY, 28, 19, tall=1.15)
    w.part = "mouth"
    w.rod([spot(FACE, 0.30 * (t - 0.5), -0.36 + 0.02 * math.sin(math.pi * t), 520)[0] for t in np.linspace(0, 1, 6)], 34, 30, 30, RUBY, normal=FACE)
    w.part = "beard"
    for i in range(15):
        g = math.pi * (0.10 + 0.80 * i / 14)
        d = W.unit(X * math.cos(g) * 0.95 - UP * math.sin(g) + FACE * 0.62)
        w.rod([d * 505, d * 580 - UP * 14, d * 640 - UP * 40], 64, 26, 46, GOLD if i % 3 else W.BLUE, normal=FACE, taper=lambda t: 1.15 - 0.7 * t)
    w.part = "cap"
    for q in range(5):
        th = 0.12 + 0.145 * q
        R = 548
        n = max(5, int(math.tau * R * math.sin(th) / 78))
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n
            d = np.array([math.sin(th) * math.cos(a), math.cos(th), math.sin(th) * math.sin(a)])
            w.plate(d * R, d, np.cross(d, UP), (76, 24, math.tau * R * math.sin(th) / n * 0.92), JADE if q < 4 else GOLD)
    for k in range(-5, 6):
        a = math.pi / 2 + 0.105 * k
        w.plate(on_(a, 372, 480), W.unit(UP + on_(a, 0, 0.5)), on_(a, 0, 1), (48, 18, 110), JADE)
    w.part = "screwdriver"                                           # he puts the other end in his ear
    e = X * 505 + UP * 40
    w.ring(X * 500 + UP * 40 + Z * 20, X, 78, 40, 30, 13, W.BLUE); w.ring(X * -500 + UP * 40 + Z * 20, X, 78, 40, 30, 13, W.BLUE)
    d = W.unit(np.array([-0.80, 0.30, 0.30])); e = -X * 510 + UP * 50 + Z * 20
    w.rod([e, e + d * 130], 58, 54, 60, RUBY, normal=UP); w.rod([e + d * 134, e + d * 330], 20, 20, 60, W.BLUE, normal=UP)


def engine(w, a, up, i):
    c, o, v = on_(a, 0, 790), -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
    w.part = "cylinder"
    for q in range(5):
        w.ring(c + UP * (330 + 58 * q), UP, 104 if q not in (0, 4) else 118, 54, 24, 17, (JADE, RUBY, GOLD, JADE)[i % 4] if q in (0, 4) else W.BLUE)
    for k in range(6):
        g = math.tau * k / 6
        w.plate(c + UP * 594 + (v * math.cos(g) + o * math.sin(g)) * 60, UP, v * math.cos(g) + o * math.sin(g), (58, 20, 72), W.BLUE); w.ring(c + UP * 612 + (v * math.cos(g) + o * math.sin(g)) * 92, UP, 9, 16, 9, 6, GOLD)
    w.part = "leg"
    for e in (-1, 1):
        for f in (-1, 1):
            w.rod([c + v * 88 * e + o * 60 * f + UP * 296, c + v * 100 * e + o * 74 * f - UP * 60, c + v * 128 * e + o * 92 * f - UP * 420], 34, 34, 66, W.BLUE if f > 0 else JADE, normal=o)
    w.part = "piston rod"
    y = 40 + 130 * up
    w.rod([c + UP * 300, c + UP * y], 42, 42, 46, GOLD, normal=o)
    w.plate(c + UP * (y - 20), UP, v, (104, 52, 150), RUBY)
    g = math.acos(max(-1, min(1, up)))
    k = c - UP * 400 + (UP * math.cos(g) + v * math.sin(g)) * 104
    w.part = "connecting rod"
    w.rod([c + UP * (y - 40), (c + UP * (y - 40) + k) / 2, k], 56, 40, 58, GOLD, normal=o)
    w.ring(k, o, 46, 60, 22, 12, RUBY)
    w.part = "crank"
    m = c - UP * 400
    for e in (-1, 1):
        w.rod([m - (k - m) * 0.55 + o * 58 * e, k + o * 58 * e], 110, 26, 54, W.BLUE, normal=o)


def room_of_engines(w):
    A0, A1 = math.pi / 2 + 0.70, math.pi / 2 + math.tau - 0.70
    for i in range(8):
        a = A0 + (A1 - A0) * i / 7
        engine(w, a, math.cos(1.9 * i + 0.4), i)
    w.part = "shaft"
    n = 74
    for k in range(n):
        a = A0 - 0.1 + (A1 - A0 + 0.2) * (k + 0.5) / n
        w.ring(on_(a, -400, 790), on_(a + math.pi / 2, 0, 1), 44, (A1 - A0) * 790 / n * 0.90, 18, 10, JADE if k % 6 == 0 else W.BLUE)
    w.part = "walkway"
    for y, r in ((-120, 648), (210, 640)):
        n = int((A1 - A0 + 0.3) * r / 78)
        for k in range(n):
            a = A0 - 0.15 + (A1 - A0 + 0.3) * (k + 0.5) / n
            if y > 0 and abs(a - 0.71 - math.tau) < 0.3:
                continue
            v = on_(a + math.pi / 2, 0, 1)
            for j in range(3):
                w.plate(on_(a + (j - 1) * 26 / r, y, r), UP, on_(a, 0, 1), (15, 13, 84), W.BLUE)
            w.plate(on_(a, y + 84, r - 42), on_(a, 0, 1), v, (13, 13, (A1 - A0) * r / n * 0.95), RUBY); w.plate(on_(a, y + 42, r - 42), on_(a, 0, 1), UP, (11, 11, 76), RUBY)
    w.part = "hull"
    for q in range(11):
        y = -560 + 112 * q
        R = math.sqrt(1112 ** 2 - (abs(y) + 56) ** 2)
        R = min(R, 1030)
        n = 26
        for k in range(n):
            a = A0 - 0.06 + (A1 - A0 + 0.12) * (k + 0.5) / n
            w.plate(on_(a, y, R), on_(a, 0, 1), UP, ((A1 - A0) * R / n * 0.93, 14, 104), W.BLUE)
            if q % 2 == 0:
                w.plate(on_(a + 0.5 * (A1 - A0) / n, y, R - 16), on_(a, 0, 1), UP, (15, 12, 15), GOLD)


def brass(w):
    w.part = "dial from the bridge"                                  # full ahead since Southampton
    c = np.array([-520.0, -430.0, 620.0]); o = W.unit(np.array([0.45, 0.1, 0.8])); u = W.unit(UP - o * (o @ UP)); v = np.cross(u, o)
    w.rod([c - UP * 330, c - UP * 130], 50, 50, 60, GOLD, normal=o)
    w.ring(c, o, 122, 60, 26, 22, GOLD); w.ring(c + o * 4, o, 78, 34, 40, 15, W.BLUE); w.plate(c, o, UP, (100, 20, 100), W.BLUE)
    for k in range(8):
        g = math.tau * k / 8; w.plate(c + o * 26 + (v * math.cos(g) + u * math.sin(g)) * 80, o, v * math.cos(g) + u * math.sin(g), (10, 9, 34), JADE)
    d = W.unit(u + v * 0.5); w.rod([c + o * 40, c + o * 40 + d * 170], 19, 18, 46, RUBY, normal=o); ball(w, c + o * 40 + d * 186, 24, UP, RUBY, 14, 11)
    w.part = "pipe"
    for i in range(7):
        a = 2.35 + 0.72 * i
        y = 700 - 40 * (i % 3)
        P = [on_(a, 330, 960), on_(a, y - 40, 800), on_(a + 0.06, y, 740), on_(a + 0.36, y, 700), on_(a + 0.44, y + 50, 640), on_(a + 0.46, y + 170, 560)]
        w.rod([p for p in P if np.linalg.norm(p) < 1080], 46, 46, 54, (RUBY, JADE, GOLD)[i % 3], normal=UP)
        w.part = "valve"
        p = on_(a + 0.2, y - 10, 690); f = -on_(a + 0.2, 0, 1)
        w.ring(p + f * 40, f, 42, 17, 15, 12, RUBY if i % 3 else GOLD); w.rod([p + f * 8, p + f * 40], 14, 14, 30, W.BLUE, normal=UP)
        w.part = "pipe"
    w.part = "oiler"
    for i, (x, y, z, t) in enumerate(((430.0, -700.0, 580.0, JADE), (-250.0, -790.0, 560.0, RUBY), (120.0, -790.0, 620.0, GOLD))):
        c = np.array([x, y, z]); f = W.unit(np.array([-x * 0.5, 0, 400.0]))
        person(w, c, UP, f, t, legs=W.BLUE, k=1.5, arms=((1.9, 0.9), (0.6, 0.4)))
        s = np.cross(UP, f)
        w.part = "mug"
        w.ring(c + UP * 190 + f * 90 + s * 40, UP, 17, 32, 10, 7, W.BLUE)
        w.part = "oiler"
    w.part = "oil can"
    c = np.array([300.0, -830.0, 560.0])
    for q in range(3):
        w.ring(c + UP * 34 * q, UP, 54 - 15 * q, 33, 15, 11 - 2 * q, GOLD)
    w.rod([c + UP * 100, c + UP * 170 + X * 40, c + UP * 230 + X * 130], 14, 14, 44, GOLD, normal=Z, taper=lambda t: 1.3 - 0.7 * t)
    w.part = "steam"
    for i in range(9):
        a = 2.45 + 0.55 * i
        w.rod([on_(a + 0.05 * math.sin(1.5 * s), 640 + 44 * s, 640 - 40 * s) for s in np.linspace(0, 6, 9)], 40, 12, 40, W.BLUE, normal=on_(a, 0, 1), taper=lambda t: 0.6 + 0.8 * t)


def build(w):
    chief(w)
    brass(w)
    room_of_engines(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "chief", "eye", "nose", "mouth", "beard", "cap", "screwdriver", "cylinder", "leg", "piston rod", "connecting rod", "crank", "shaft", "walkway", "hull", "dial from the bridge", "pipe", "valve", "oiler", "mug", "oil can", "steam")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Turbine", "membrane": "Contraption", "cytoplasm": ("Repairs", "rays"), "sky": "Hassomebodyseenit"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Isopod", "element": "Charge", "count": 2},
    {"species": "Longhorn", "element": "Space", "count": 4},
]
HIVES = []
