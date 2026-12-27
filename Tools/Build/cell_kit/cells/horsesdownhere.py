"""A stable under a castle, cut into the rock, with a ramp that goes round and round."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, angle, line

KEY = "horsesdownhere"
SEED = 4903
NAME = "Eight Hundred Horses and One Bucket"
DESCRIPTION = "The king wanted room for a thousand horses, and he wanted them under the castle, where nobody could get at them. So they cut it out of the rock. It took nineteen years. There is a ramp all the way down, wide enough for three knights and somebody arguing with them. There are eight hundred horses in it, so far. And there is Tom. Tom is eleven. He has got a bucket. He starts at the top with the first horse at five in the morning, and he gets to the last one on Thursday week, and by then the first one is looking at him again. Every one of them puts its head out when he goes by. He knows all of their names. He has asked about a second bucket. The king said that he would think about it, and that was in the spring. The core is Duchess. She is thirty one, and she was here before the ramp. She does not say anything about the water. She has moved over a bit, so that there is room to sit down."
ORIGIN = {
    "maker": "a king who counted horses but not buckets",
    "today": "if you carry one bucket then learn the names",
    "needs": "one long ramp winding round and up the walls with an arched stall every few steps cut into the rock and a horse looking out of every stall, each with its own mane, stone mangers, lamps, saddles on pegs, horseshoes nailed over the arches, hay coming down through a hole in the roof, a well with a long rope, pigeons, a boy half way round with one bucket with water slopping out, two knights stuck behind a cart, and in the middle the long kind face of the oldest horse",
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


def nag(w, c, out, k, t, m, turn=0.0, ears=1):
    """A horse looking out: neck, long face, ears, and a mane."""
    s = W.unit(np.cross(UP, out))
    f = W.unit(out * math.cos(turn) + s * math.sin(turn))
    s = W.unit(np.cross(UP, f))
    a, b = c + UP * 0, c + f * 74 * k + UP * 96 * k
    w.rod([a, c + f * 34 * k + UP * 56 * k, b], 62 * k, 44 * k, 48 * k, t, normal=s, taper=lambda x: 1.2 - 0.4 * x)
    h = W.unit(f * 0.62 - UP * 0.78)
    w.rod([b + h * 26 * k, b + h * 82 * k, b + h * 142 * k], 46 * k, 40 * k, 46 * k, t, normal=s, taper=lambda x: 1.15 - 0.4 * x)
    for e in (-1, 1):
        if ears:
            w.rod([b + UP * 30 * k + s * 17 * e * k, b + UP * 74 * k + s * 24 * e * k], 17 * k, 12 * k, 30 * k, m, normal=f, taper=lambda x: 1.2 - 0.7 * x)
        w.plate(b + h * 50 * k + s * 32 * e * k, s * e, h, (15 * k, 9, 19 * k), m)
    for q in range(5):
        g = c + (b - c) * (q / 4.6) - f * 40 * k + UP * 24 * k
        w.plate(g, W.unit(UP - f), s, (30 * k, 17 * k, 16 * k), m)

def duchess(w):
    """She has moved over a bit."""
    w.part = "face"
    def skin_(x, y, d):
        if d @ FACE < -0.25:
            return W.BLUE
        if d @ FACE > 0:
            for e in (-1, 1):
                if math.hypot(x - 0.60 * e, y - 0.26) < 0.17:
                    return None
            if abs(x) < 0.17 + 0.10 * max(0, y) and y > -0.42:
                return W.BLUE                                        # a long white blaze
            if y < -0.42 and abs(x) < 0.62:
                return None
        return RUBY
    coat(w, skin_, 1250, 490)
    w.part = "muzzle"
    p, n = spot(FACE, 0, -0.66, 452)
    ball(w, p, 210, UP, W.BLUE, 48, 18, tall=0.82, skip=lambda d: d @ FACE < -0.35)
    for e in (-1, 1):
        q = p + X * 92 * e + FACE * 190 + UP * 26
        w.ring(q, W.unit(FACE + X * 0.5 * e), 46, 26, 20, 11, GOLD)
    for i in range(9):
        x = -1 + 2 * i / 8
        w.plate(p + X * 150 * x + FACE * (206 - 70 * x * x) - UP * (74 - 26 * x * x), FACE, UP, (30, 15, 16), RUBY)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.60 * e, 0.26, [(100, 26, GOLD), (68, 24, JADE), (38, 20, W.BLUE)], 512)
        for q in range(6):
            a, n = spot(FACE, (0.40 + 0.08 * q) * e, 0.47 + 0.05 * math.sin(math.pi * q / 5), 512)
            w.rod([a, a + n * 40 - UP * 4, a + n * 74 - UP * 26], 24, 12, 38, GOLD, normal=X, taper=lambda t: 1.2 - 0.7 * t)
    w.part = "ear"
    for e in (-1, 1):
        c = (UP * 0.86 + X * 0.42 * e + FACE * 0.14) * 505
        g = W.unit(UP + X * 0.16 * e)
        for q in range(6):
            r = 74 * math.sin(math.pi * (0.22 + 0.76 * q / 5))
            for k in range(7):
                h = -1.9 + 3.8 * k / 6
                o = FACE * -math.cos(h) + X * math.sin(h)
                w.plate(c + g * (20 + 40 * q) + o * r, o, g, (max(14, r * 0.58), 13, 37), GOLD if k in (0, 6) else RUBY)
    w.part = "forelock"
    for i in range(13):
        x0 = -0.30 + 0.05 * i
        P = []
        for t in np.linspace(0, 1, 7):
            p, n = spot(FACE, x0 * (1 + 0.5 * t) + 0.12 * t * t, 1.05 - (0.62 + 0.10 * math.sin(2.4 * i)) * t, 520 + 30 * math.sin(math.pi * t))
            P.append(p)
        w.rod(P, 40, 17, 50, GOLD if i % 2 else JADE, normal=FACE, taper=lambda t: 1.1 - 0.7 * t)


TURN = 2.62


def way(t):
    """The ramp, from the bottom to the top. a angle, y height."""
    return 2.2 + math.tau * TURN * t, -640 + 1180 * t


def stalls(w):
    n = 46
    shut = 0
    for i in range(n):
        a, y = way((i + 0.5) / n)
        R = math.sqrt(992 ** 2 - (y + 90) ** 2) if abs(y + 90) > 260 else 962
        d = W.unit(on_(a, y + 150, R))
        if math.sin(a) > 0.74 and abs(y + 100) < 560:
            continue
        o, s = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        c = on_(a, y, R)
        w.part = "arch"
        for k in range(11):
            g = math.pi * k / 10
            w.plate(c + UP * (180 + 92 * math.sin(g)) + s * 108 * math.cos(g), o, UP * math.sin(g) + s * math.cos(g), (34, 46, 28), GOLD)
        for e in (-1, 1):
            for q in range(3):
                w.plate(c + s * 108 * e + UP * (30 + 54 * q), o, UP, (29, 46, 51), GOLD)
        w.part = "horse"
        t = (RUBY, JADE, W.BLUE, RUBY, JADE)[i * 3 % 5]
        nag(w, c + UP * 70 + o * 20, -o, 1.12, t, (W.BLUE, RUBY, RUBY, JADE, W.BLUE)[i * 3 % 5], turn=0.5 * math.sin(2.1 * i))
        w.part = "manger"
        w.plate(c - o * 34 + UP * 44, o, UP, (150, 20, 40), RUBY)
        if i % 4 == 1:
            w.part = "lamp"
            b = c + s * 172 + UP * 190 - o * 50
            ball(w, b, 24, UP, GOLD, 15, 9)
            w.rod([b + UP * 30, b + UP * 62 + o * 40], 9, 9, 30, RUBY, normal=s)
    w.part = "ramp"
    N = 250
    for i in range(N):
        a, y = way(i / N)
        R = (math.sqrt(992 ** 2 - (y + 90) ** 2) if abs(y + 90) > 260 else 962) - 84
        if math.sin(a) > 0.76 and abs(y + 100) < 560:
            continue
        w.plate(on_(a, y - 14, R), UP, on_(a + math.pi / 2, 0, 1), (134, 18, math.tau * R * TURN / N * 0.9), JADE if i % 8 == 0 else W.BLUE)


def people(w):
    a, y = way(0.17)
    c = on_(a, y, 900)
    w.part = "tom"
    a, y = way(0.115)
    for t0, kk in ((0.11, 1.9),):
        c = on_(a, y + 2, 700)
        g = on_(a + math.pi / 2, 0, 1)
        person(w, c, UP, g, GOLD, legs=RUBY, k=kk, arms=((0.2, 0.3), (1.0, 0.4)))
        b = c + g * 78 + UP * 40
        for q in range(3):
            w.ring(b + UP * 26 * q, UP, 34 + 5 * q, 23, 10, 12, JADE if q == 1 else W.BLUE)
        w.rod([b + UP * 60 + on_(a, 0, 44 * math.cos(h)) + UP * 44 * math.sin(h) for h in np.linspace(0, math.pi, 7)], 9, 9, 24, GOLD, normal=g)
        for q in range(8):
            w.plate(b + UP * (80 + 26 * math.sin(2 * q)) + on_(2.4 * q, 0, 30 + 9 * q), UP, X, (13, 10, 13), JADE)
    w.part = "cart"
    p, f, u, s = loose(np.array([-430.0, -690.0, 560.0]), UP, W.unit(np.array([0.95, 0, 0.3])))
    for e in (-1, 1):
        w.ring(p(-20, 40, 74 * e), s, 56, 17, 14, 16, GOLD)
        for q in range(4):
            g = math.pi * q / 4
            w.rod([p(-20 - 46 * math.cos(g), 40 - 46 * math.sin(g), 74 * e), p(-20 + 46 * math.cos(g), 40 + 46 * math.sin(g), 74 * e)], 10, 10, 40, RUBY, normal=s)
    for q in range(4):
        w.plate(p(-20, 66 + 22 * q, 0), u, f, (100 - 16 * q, 19, 170 - 30 * q), RUBY if q == 0 else GOLD)
    w.part = "well"
    c = np.array([430.0, -770.0, 560.0])
    for q in range(4):
        w.ring(c + UP * 34 * q, UP, 92, 31, 26, 15, W.BLUE if q % 2 else JADE)
    for e in (-1, 1):
        w.rod([c + X * 104 * e + UP * 100, c + X * 104 * e + UP * 290], 18, 18, 48, RUBY, normal=Z)
    w.rod([c - X * 120 + UP * 284, c + X * 120 + UP * 284], 26, 26, 48, GOLD, normal=Z)
    w.rod([c + UP * 268, c + UP * 60], 9, 9, 40, GOLD, normal=Z)


def roof(w):
    w.part = "hay"
    for i in range(80):
        t = (i + 0.5) / 80
        a = 2.399 * i
        c = UP * (1080 - 520 * t) + on_(a, 0, 40 + 210 * t * (0.6 + 0.4 * math.sin(3 * i)))
        g = W.unit(on_(1.7 * i, math.sin(2.2 * i), 1))
        w.rod([c - g * 40, c + g * 40], 13, 9, 38, GOLD if i % 3 else RUBY, normal=UP)
    w.part = "pigeon"
    for i in range(9):
        a = 3.5 + 0.55 * i
        c = on_(a, 560 + 50 * math.sin(2 * i), 560)
        f = on_(a + math.pi / 2, 0.2, 1)
        s = W.unit(np.cross(UP, f))
        w.rod([c - f * 34, c, c + f * 30], 25, 23, 30, W.BLUE, normal=UP, taper=lambda t: 0.8 + 0.4 * t)
        for e in (-1, 1):
            w.rod([c + s * 10 * e, c + s * 52 * e + UP * 34, c + s * 92 * e + UP * 20], 34, 7, 46, JADE if i % 2 else W.BLUE, normal=UP, taper=lambda t: 1.1 - 0.5 * t)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, lo=-1.45, hi=1.34, base=1148, tall=96, wide=98, bump=lambda d: 14 * math.sin(11 * d[0] + 5 * d[1]) * math.sin(9 * d[2]))


def build(w):
    duchess(w)
    people(w)
    stalls(w)
    roof(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "muzzle", "eye", "ear", "forelock", "arch", "horse", "manger", "lamp", "ramp", "tom", "cart", "well", "hay", "pigeon", "rock")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Horses", "membrane": "Horseshoes", "cytoplasm": ("Farriery", "whorl"), "sky": "Thunderhead"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Harvestman", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
