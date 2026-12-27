"""A red mine with a pool in it, and it is not water."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "silverwater"
SEED = 4943
NAME = "You Can Sit on It but Do Not Drink It"
DESCRIPTION = "The rock is red, and if you warm it, it cries. That is the best way to put it. Little silver drops come out and run down, and when one of them meets another one there is only one. They do not get anything wet. They all go downhill to the same place, and there is a pool there now as heavy as a church. You cannot sink in it. The king used to have it in his garden. He had an air bed made and lay on it at night with a silk rope at each corner, because he could not sleep. Senor Vidal has sat down on it. He weighs ninety kilos and he has gone in as far as his pockets. He has got his newspaper. There is an iron ball next to him, and that is floating too. He has been told not to stay for long. It is not good for you. All of the hat makers went strange, and the emperor who drank it to live for ever did not. The core is the biggest drop. You can see the whole mine in it, bent, and somebody very small in the middle with their mouth open. That is you."
ORIGIN = {
    "maker": "some red rock that was feeling the heat",
    "today": "if it is silver and runs then only look",
    "needs": "red rock walls with drops coming out of it everywhere and running down in beaded lines that join, a still pool in the floor with rings spreading in it, a man sitting in it as if in an armchair with a newspaper, an iron ball floating beside him with a chain, a king on an air bed held by four silk ropes, iron flasks in rows, a furnace with a pipe and a drip, a lamp, a hatter with a very tall hat and wide eyes, a statue of an emperor, and in the middle one great round drop with the bent mine in it",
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


def drop(w):
    """You can see the whole mine in it, bent."""
    w.part = "drop"
    a, b = W.tangent_pair(FACE)
    m = 30
    for i in range(m):                                               # level rings round the pilot, like something looked at in a spoon
        r = math.pi * (i + 0.5) / m
        n = max(5, int(math.tau * math.sin(r) * 492 / 58))
        for k in range(n):
            g = math.tau * (k + 0.5 * (i % 2)) / n
            o = a * math.cos(g) + b * math.sin(g)
            d = W.unit(FACE * math.cos(r) + o * math.sin(r))
            t = W.BLUE
            if d @ FACE > 0:
                y = d[1]
                if 0.80 < r < 0.80 + 0.36 * (0.6 + 0.4 * math.sin(3 * g)) and y > -0.1:
                    t = RUBY                                         # the red roof, bent
                elif r > 0.95 and y < -0.35:
                    t = JADE
                elif 1.28 < r < 1.40:
                    t = GOLD
            w.plate(d * 492, d, np.cross(FACE, o), (47, 15, 53), t)
    w.part = "you"                                                   # that is you
    for q, (y, R, t) in enumerate(((0.17, 66, GOLD), (-0.08, 0, 0), (-0.02, 0, 0))):
        if R:
            p, n = spot(FACE, 0, y, 512)
            w.ring(p, n, R, 26, 21, 15, t)
            for e in (-1, 1):
                p, n = spot(FACE, 0.05 * e, y + 0.045, 512)
                w.plate(p, n, UP, (17, 20, 26), JADE)
            p, n = spot(FACE, 0, y - 0.055, 512)
            w.ring(p, n, 16, 18, 10, 8, RUBY)
    for e in (-1, 1):
        w.rod([spot(FACE, x, y, 514)[0] for x, y in ((0.05 * e, -0.02), (0.17 * e, -0.10), (0.27 * e, 0.06), (0.30 * e, 0.22))], 30, 20, 38, GOLD, normal=FACE)
        w.rod([spot(FACE, x, y, 514)[0] for x, y in ((0.05 * e, -0.22), (0.08 * e, -0.44))], 30, 20, 38, JADE, normal=FACE)
    w.rod([spot(FACE, 0, y, 514)[0] for y in (0.0, -0.10, -0.22)], 62, 22, 40, RUBY, normal=FACE)
    w.part = "shine"
    P = [spot(FACE, -0.62 + 0.30 * t, 0.42 + 0.34 * math.sin(1.5 * t), 520)[0] for t in np.linspace(0, 1, 8)]
    w.rod(P, 44, 14, 44, W.BLUE, normal=FACE, taper=lambda t: 0.3 + 1.0 * math.sin(math.pi * t))


def run(w):
    """When one of them meets another one there is only one."""
    w.part = "bead"
    for i in range(34):
        a = math.tau * i / 34 + 0.06 * math.sin(5 * i)
        if math.sin(a) > 0.83:
            continue
        la = 0.98 - 0.25 * abs(math.sin(2.7 * i))
        k = 0
        while la > -0.52:
            d = at(la, a + 0.07 * math.sin(6 * la + i))
            R = 15 + 8.5 * (1 - la) * (1 + 0.5 * math.sin(4.1 * k + i))
            R *= 1.25
            t = JADE if i % 3 == 0 else W.BLUE
            for h, v in ((0, 1.0), (0.62, 0.72)):                    # half a drop, on the rock
                q = max(16, R * v)
                w.ring(d * (1066 - R * h), d, q, max(13, R * 0.55), max(10, q * 0.40), max(6, int(math.tau * q / 24)), t)
            w.plate(d * (1062 - R), d, UP - d * d[1], (max(14, R), 11, max(14, R)), t)
            la -= (2.2 * R + 24) / 1050 + (0.15 if (k + i) % 4 == 0 else 0)
            k += 1
    w.part = "rock"
    courses(w, lambda d, i, k: RUBY if (math.sin(5 * d[0] + 3 * d[1]) + math.sin(6 * d[2] - 4 * d[1])) > 0.80 else W.BLUE, lo=-1.42, hi=1.30, base=1146, tall=90, wide=94, bump=lambda d: 20 * math.sin(9 * d[0]) * math.sin(8 * d[2] + 3 * d[1]))


def pool(w):
    w.part = "pool"
    for cx, cz, m in ((-430, 560, 5), (420, 600, 4), (0, -700, 6), (690, -160, 5), (-700, -200, 5)):
        for q in range(m):
            R = 46 + 48 * q
            w.ring(np.array([cx, -700.0 + 5 * math.sin(2 * q), cz]), UP, R, 14, 30, max(8, int(math.tau * R / 50)), W.BLUE if q % 2 else JADE)
    w.part = "vidal"
    p, f, u, s = loose(np.array([-430.0, -690.0, 560.0]), UP, W.unit(np.array([0.45, 0, 0.9])))
    for q in range(3):
        w.ring(p(-14 - 6 * q, 40 + 44 * q), W.unit(u - f * 0.18), 62 - 6 * q, 40, 22, 11, GOLD)
    ball(w, p(-26, 206), 48, u, W.BLUE, 23, 14)
    w.ring(p(-28, 242), u, 60, 13, 34, 12, RUBY)
    w.ring(p(-28, 262), u, 34, 30, 16, 9, RUBY)
    for e in (-1, 1):
        w.rod([p(10, 34, 34 * e), p(76, 54, 36 * e), p(132, 26, 38 * e)], 34, 32, 42, JADE, normal=s)
        w.plate(p(152, 40, 38 * e), f, u, (30, 20, 50), RUBY)
        w.rod([p(-10, 146, 66 * e), p(40, 116, 84 * e), p(84, 132, 58 * e)], 24, 24, 36, GOLD, normal=u)
        for q in range(4):
            w.plate(p(92, 106 + 24 * q, 40 * e), W.unit(f + s * 0.35 * e), u, (74, 9, 21), W.BLUE if q % 2 else JADE)
    w.part = "iron ball"
    c = np.array([-150.0, -668.0, 740.0])
    ball(w, c, 54, UP, RUBY, 24, 18)
    w.part = "king"
    p, f, u, s = loose(np.array([440.0, -676.0, 590.0]), UP, W.unit(np.array([-0.95, 0, 0.25])))
    for q in range(7):
        w.plate(p(-150 + 50 * q, 6), u, f, (170, 30, 45), GOLD if q % 2 else JADE)
    for q in range(4):
        w.plate(p(-110 + 54 * q, 42), u, f, (82 - 8 * q, 34, 50), RUBY)
    ball(w, p(126, 54), 40, u, W.BLUE, 20, 12)
    for q in range(5):
        g = -1.2 + 0.6 * q
        w.plate(p(166 + 4 * (q % 2), 54 + 32 * math.sin(g), 40 * math.sin(g)), f, s, (18, 15, 26), GOLD)
    for e in (-1, 1):
        for x in (-1, 1):
            a0 = p(150 * x, 24, 82 * e)
            w.rod([a0, a0 + UP * 190 + s * 60 * e + f * 40 * x], 12, 12, 40, RUBY, normal=f)
            w.plate(a0 + UP * 214 + s * 64 * e + f * 44 * x, UP, f, (26, 26, 26), GOLD)


def works(w):
    w.part = "flask"
    for i in range(26):
        a = 2.45 + 0.158 * i
        c = on_(a, -470 + 6 * math.sin(3 * i), 860)
        for q, R in enumerate((36, 40, 40, 30)):
            w.ring(c + UP * (24 + 38 * q), UP, R, 34, 13, 9, GOLD if (i + q) % 4 == 0 else W.BLUE)
        w.ring(c + UP * 176, UP, 15, 34, 10, 7, RUBY)
        w.plate(on_(a, -486, 860), UP, on_(a, 0, 1), (120, 16, 100), JADE)
    w.part = "furnace"
    for a in (0.05, 3.15):
        o, s = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        c = on_(a, -420, 830)
        for q in range(8):
            R = 128 * math.sqrt(1 - (q / 9.0) ** 2)
            for k in range(14):
                g = math.tau * (k + 0.5 * (q % 2)) / 14
                n = o * math.cos(g) + s * math.sin(g)
                if q < 3 and n @ -o > 0.80:
                    continue
                w.plate(c + UP * (30 + 42 * q) + n * R, n, UP, (max(20, math.tau * R / 14 * 0.88), 22, 38), RUBY if (k + q) % 2 else GOLD)
        for q in range(5):
            w.rod([c - o * 60 + s * (q - 2) * 26 + UP * 20, c - o * 74 + s * (q - 2) * 20 + UP * (110 - 14 * abs(q - 2))], 24, 14, 40, GOLD, normal=o, taper=lambda t: 1.2 - 0.9 * t)
        P = [c + UP * 372, c + UP * 440 + s * 40, c + UP * 440 + s * 150, c + UP * 340 + s * 240, c + UP * 190 + s * 270]
        w.rod(P, 32, 32, 46, JADE, normal=o)
        for q in range(4):
            ball(w, c + UP * (140 - 44 * q) + s * 272, 17, UP, W.BLUE, 13, 8)
    w.part = "hatter"
    c = on_(0.52, -560, 760)
    g = W.unit(np.array([-0.6, 0, 0.8]))
    person(w, c, UP, g, JADE, legs=RUBY, k=2.2, arms=((2.4, 0.2), (2.2, 0.4)))
    for q in range(5):
        w.ring(c + UP * (218 + 34 * q), UP, 34 + 3 * q, 30, 14, 10, RUBY if q == 1 else GOLD)
    w.ring(c + UP * 200, UP, 56, 12, 30, 12, GOLD)


def build(w):
    drop(w)
    pool(w)
    works(w)
    run(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "drop", "you", "shine", "bead", "rock", "pool", "vidal", "iron ball", "king", "flask", "furnace", "hatter")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Suds", "membrane": "Strata", "cytoplasm": ("Procession", "rays"), "sky": "Murk"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Isopod", "element": "Mass", "count": 2},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
