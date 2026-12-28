"""A long pipe under a ballroom, the night before a wedding."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "ferretinthepalace"
SEED = 5063
NAME = "There Is a Ferret in the Palace"
DESCRIPTION = "There has to be a cable. It has to go from the van to the balcony, or nobody at home will see them kiss. They tried rods. They tried a man called Ken. It is a very old pipe and it goes round four corners under the ballroom floor, and nobody has a plan of it, and there are kings buried in the wall. So they rang a lady in the country and she came on the train with a box. You tie a bit of string to a very small harness. You put her in at this end. You put a bit of bacon at the other end. And then everybody has to be quiet and believe in it. The string goes out, and stops, and goes out again. That is all that anybody can tell you. The core is Freckles. She is under the middle of the dance floor. They are practising the waltz up there. She can smell the bacon, but there is also a mouse hole, and a ring that somebody lost in 1840, and it is all extremely interesting. Six hundred million people are waiting for her. She has sat down to have a scratch."
ORIGIN = {
    "maker": "a lady in the country who knew just the ferret",
    "today": "if the string stops then wait",
    "needs": "a long round pipe of brick rings running away in front and behind with a bend in it, old cables looped along both sides on hooks, dust in drifts, gratings in the roof with light coming down and dancing feet going round on them, a mouse at a small arched door with a lamp over it, a gold ring stuck in a crack, a skeleton hand holding a crown, a thin string running the whole way, two men on their stomachs at one end with a torch, a piece of bacon on a fork at the other, and in the middle the face of a ferret with a mask and long whiskers and a harness with a bow",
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


def freckles(w):
    """It is all extremely interesting."""
    w.part = "fur"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.32 * e, y - 0.14) < 0.13 for e in (-1, 1)):
                return None
            if ((abs(x) - 0.33) / 0.27) ** 2 + ((y - 0.13 + 0.25 * (abs(x) - 0.33)) / 0.20) ** 2 < 1:
                return RUBY                                          # a mask
            if (x / 0.36) ** 2 + ((y + 0.34) / 0.32) ** 2 < 1:
                return W.BLUE
        elif d[2] < -0.45:
            return RUBY
        return GOLD
    coat(w, skin_, 1300, 490)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.32 * e, 0.14, [(60, 24, JADE), (32, 24, W.BLUE)], 512)
    w.part = "snout"
    p = FACE * 486 - UP * 120
    for q, R in enumerate((116, 96, 76)):
        w.ring(p + FACE * 40 * q, FACE, R, 39, 21, int(math.tau * R / 42), W.BLUE)
    ball(w, p + FACE * 138 + UP * 40, 42, UP, RUBY, 24, 14)
    for e in (-1, 1):
        for q in range(4):
            s0 = p + FACE * 84 + X * 84 * e + UP * (20 - 24 * q)
            w.rod([s0, s0 + X * 170 * e + UP * (40 - 30 * q), s0 + X * 330 * e + UP * (20 - 62 * q) - Z * 60], 10, 10, 60, W.BLUE, normal=FACE)
    w.part = "fur ear"
    for e in (-1, 1):
        c = X * 330 * e + UP * 390 + Z * 60
        for R, t in ((92, GOLD), (56, RUBY)):
            w.ring(c + UP * 20, W.unit(FACE + X * 0.5 * e), R, 40, 28, int(math.tau * R / 44), t)
    w.part = "harness"
    for a in (-0.62,):
        n = 44
        for k in range(n):
            d = at(a + 0.10 * math.sin(math.tau * k / n), math.tau * k / n)
            w.plate(d * 512, d, np.cross(UP, d), (54, 18, 40), JADE)
    b = spot(FACE, 0, -0.62, 540)[0]
    for e in (-1, 1):
        P = [b, b + X * 80 * e + UP * 44, b + X * 140 * e, b + X * 80 * e - UP * 40, b + X * 14 * e]
        w.rod(P, 38, 16, 40, RUBY, normal=FACE)
        w.rod([b + X * 16 * e - UP * 24, b + X * 60 * e - UP * 130], 30, 14, 44, RUBY, normal=FACE)
    ball(w, b + FACE * 12, 28, UP, GOLD, 18, 12)


def pipe(z):
    """Where the middle of the pipe is, and how wide: it has a bend in it."""
    return np.array([60 * math.sin(z / 330.0), 40 * math.cos(z / 260.0) - 40, z])


def bricks(w):
    w.part = "brick"
    rows = 26
    for q in range(rows):
        z = -900 + 1800 * (q + 0.5) / rows
        R0 = 830
        lim = math.sqrt(max(1, 1110 ** 2 - z * z))
        R = min(R0, lim - 70)
        rib = q % 5 == 0
        if R < 560:
            continue
        n = int(math.tau * R / 112)
        for k in range(n):
            g = math.tau * (k + 0.5 * (q % 2)) / n
            d = X * math.cos(g) + UP * math.sin(g)
            if d[1] > 0.93 and q % 5 in (2, 3):
                continue                                             # a grating goes here
            if d[1] < -0.985 and q % 7 == 3:
                continue
            c = pipe(z) + d * (R - (34 if rib else 0) + 9 * math.sin(3.7 * k + 2.1 * q))
            w.plate(c, d, np.cross(d, Z), (1800 / rows * 0.86, 28 if rib else 20, math.tau * R / n * 0.88), (JADE if k % 2 else GOLD) if rib else RUBY if (k * 7 + q * 3) % 19 == 0 else W.BLUE)


def in_the_pipe(w):
    w.part = "cable"
    for j, (g, t) in enumerate(((0.10, RUBY), (0.32, JADE), (math.pi - 0.10, GOLD), (math.pi - 0.32, RUBY), (-0.22, GOLD), (math.pi + 0.22, JADE))):
        P = []
        for q in range(37):
            z = -800 + 1560 * q / 36
            sag = 46 * abs(math.sin(math.pi * q / 6))
            R = min(770, math.sqrt(1090 ** 2 - z * z) - 130)
            P.append(pipe(z) + X * R * math.cos(g) + UP * (R * math.sin(g) - sag))
        w.rod(P, 24, 24, 50, t, normal=UP)
        for q in range(0, 37, 6):
            w.ring(P[q], Z, 27, 21, 15, 9, W.BLUE)
    w.part = "string"
    P = [pipe(z) + np.array([330 * math.sin(z / 210.0), -640 + 20 * math.sin(z / 60.0), 0]) for z in np.linspace(-760, 760, 46)]
    w.rod(P, 10, 10, 40, GOLD, normal=UP)
    w.part = "grating"                                               # they are practising the waltz
    for i, z in enumerate((-565, -220, 125, 470)):
        c = pipe(z) + UP * (min(830, math.sqrt(1110 ** 2 - z * z) - 70) + 6)
        for q in range(7):
            w.plate(c + X * (q - 3) * 82, UP, Z, (16, 22, 142), GOLD)
        for e in (-1, 1):
            w.plate(c + Z * 80 * e, UP, X, (22, 26, 560), RUBY)
        for q in range(4):                                           # four feet, two of them in heels
            g = 0.8 * i + q * 1.4
            f = np.array([math.cos(g), 0, math.sin(g)])
            p = c + UP * 34 + X * (q - 1.5) * 96 + Z * 20 * math.sin(3 * q)
            w.plate(p, UP, f, (36, 24, 92), JADE if q % 2 else RUBY)
            w.rod([p - f * 26 + UP * 14, p - f * 26 + UP * 92], 27, 27, 38, W.BLUE, normal=f)
        for q in range(6):                                           # the light comes down
            x = X * (q - 2.5) * 82
            w.rod([c + x * 1.0 - UP * 40, c + x * 1.25 - UP * 190], 9, 9, 70, W.BLUE, normal=Z)
    w.part = "mouse"
    o = X; c = pipe(200) + X * 748 - UP * 330
    for g in np.linspace(0, math.pi, 9):
        w.plate(c + Z * 74 * math.cos(g) + UP * (40 + 84 * math.sin(g)), W.unit(Z * math.cos(g) + UP * math.sin(g)), X, (30, 22, 40), GOLD)
    m = c - X * 60
    ball(w, m + UP * 30, 36, UP, W.BLUE, 23, 12)
    for e in (-1, 1):
        w.ring(m + UP * 66 + Z * 30 * e, X, 18, 15, 9, 7, RUBY)
    ball(w, c + UP * 176 - X * 40, 24, UP, JADE, 16, 10)
    w.part = "lost ring"                                             # in 1840
    c = pipe(420) + np.array([-420.0, -585.0, 0.0])
    w.ring(c, W.unit(X * 0.6 + Z), 66, 29, 20, 15, GOLD)
    ball(w, c + UP * 86, 32, UP, JADE, 22, 14)
    w.part = "king"
    c = pipe(-120) - X * 730 - UP * 300
    w.rod([c - X * 40, c + X * 60 + UP * 10], 30, 26, 40, W.BLUE, normal=UP)
    for q in range(5):
        b = c + X * 74 + UP * 10 + Z * (q - 2) * 22
        w.rod([b, b + X * 40 + UP * 26, b + X * 66 + UP * 60], 13, 13, 24, W.BLUE, normal=Z)
    w.ring(c + X * 120 + UP * 96, UP, 66, 30, 13, 14, GOLD)
    for q in range(7):
        g = math.tau * q / 7
        w.plate(c + X * 120 + UP * 132 + on_(g, 0, 66), on_(g, 0, 1), UP, (22, 12, 44), RUBY if q % 2 else GOLD)
    w.part = "men"
    for e in (-1, 1):
        c = np.array([190.0 * e - 30, -650.0, 640.0])
        person(w, c, W.unit(Z * -0.9 + UP * 0.45), W.unit(UP * 0.8 + Z * -0.3), JADE if e > 0 else RUBY, legs=GOLD, k=1.8, arms=((0.3, 1.0), (0.3, 1.0)))
    w.part = "bacon"
    c = np.array([0.0, -330.0, -860.0])
    for j in (-1, 1):
        for q in range(8):
            w.plate(c + X * (q - 3.5) * 40 + UP * (24 * j + 20 * math.sin(1.5 * q)), Z, W.unit(X + UP * 0.5 * math.cos(1.5 * q)), (42, 15, 40), RUBY if j > 0 else GOLD)


def build(w):
    freckles(w)
    in_the_pipe(w)
    bricks(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "fur", "eye", "snout", "fur ear", "harness", "brick", "cable", "string", "grating", "mouse", "lost ring", "king", "men", "bacon")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Waltz", "membrane": "Chandeliers", "cytoplasm": ("Mouse", "whorl"), "sky": "Seehowyoulikeit"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Silverfish", "element": "Mass", "count": 4},
    {"species": "Isopod", "element": "Time", "count": 2},
    {"species": "Harvestman", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
