"""The inside of a beach hut, in August, in the rain."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "ifnobodybreathesin"
SEED = 5128
NAME = "It Fits Four if Nobody Breathes In"
DESCRIPTION = "It will blow over. Dad says that it will blow over, and he has said it since eleven. There are six of them in here and a dog, and the dog has been in the sea. It is a very nice hut. It has got a stripe. Grandma has got the chair, and she has got her hat on, and she is having a lovely time. There is sand in the sandwiches, and there is sand in the butter, and there is some in the tea, but not much. Somebody has got their elbow in somebody. All of the costumes are on the string, and they are dripping down the back of Uncle Peter. You cannot open the door because of the wind, and you cannot shut the window because of the gull. The core is the beach ball. He blew it up indoors. They did tell him. He said that he would only do a bit, and then he went very red, and he would not stop, and now it is the biggest one on the whole of the front, and it is in the hut. It is not going out by the door. Nobody can find the little plug. They have all been told not to touch anything with a pin."
ORIGIN = {
    "maker": "a father with very good lungs",
    "today": "if you can see the pier then it is going to rain, and if you cannot then it is raining",
    "needs": "a round hut of upright painted boards in stripes, a pointed roof with bunting, a small window full of rain with a gull leaning in, six people in bathing costumes squashed flat against the walls with towels round them, a grandmother in a deck chair with a hat on, a wet dog shaking itself with the drops flying off, a string of dripping costumes, a kettle on a small stove with steam, cups on hooks, a tower of sandwiches, buckets and spades, a crab in a bucket, a shrimping net, a windbreak rolled up, an umbrella inside out, sand castles with flags on the floor, and in the middle a colossal shiny beach ball in stripes",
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


AX = W.unit(np.array([0.42, 0.80, 0.42]))


def beachball(w):
    """He said that he would only do a bit."""
    w.part = "beach ball"
    u = W.unit(np.cross(AX, X)); v = np.cross(AX, u); T_ = (RUBY, W.BLUE, GOLD, W.BLUE, JADE, W.BLUE)
    def skin_(x, y, d):
        if d @ AX > 0.955 or d @ AX < -0.955:
            return W.BLUE
        return T_[int((math.atan2(d @ v, d @ u) / math.tau + 1) * 6) % 6]
    coat(w, skin_, 1700, 490)
    w.part = "seam"
    for k in range(6):
        g = math.tau * k / 6
        w.rod([(AX * math.cos(t) + (u * math.cos(g) + v * math.sin(g)) * math.sin(t)) * 516 for t in np.linspace(0.30, math.pi - 0.30, 26)], 13, 20, 56, W.BLUE, normal=lambda p: W.unit(p))
    w.part = "where you blow"
    w.ring(AX * 518, AX, 122, 22, 34, 22, RUBY); w.ring(AX * 538, AX, 40, 44, 20, 10, JADE); w.ring(AX * 580, AX, 30, 26, 14, 9, JADE)
    w.part = "shine"
    for q in range(3):
        w.rod([W.unit(np.array([-0.52 + 0.07 * q + 0.10 * math.sin(3 * t), 0.44 + 0.26 * t - 0.05 * q, 0.70])) * 524 for t in np.linspace(-0.6 + 0.2 * q, 0.6 - 0.2 * q, 6)], 20, 12, 42, W.BLUE, normal=lambda p: W.unit(p))


def folk(w):
    kinds = ((0.74, JADE, 1.10, (1.0, 0.9)), (1.36, RUBY, 0.92, (0.2, 1.0)), (2.10, GOLD, 1.0, (1.0, 0.3)), (-0.76, RUBY, 1.12, (0.9, 0.9)), (-1.42, GOLD, 0.80, (1.0, 1.0)), (-2.14, JADE, 1.05, (0.3, 0.3)))
    for i, (da, t, k, up_) in enumerate(kinds):
        a = math.pi / 2 + da; o, s = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1); f = on_(a, -640, 790)
        w.part = "legs"
        for e in (-1, 1):
            w.rod([f + s * 40 * e * k, f + s * 34 * e * k + UP * 150 * k], 40 * k, 38 * k, 44, W.BLUE, normal=o); w.plate(f + s * 44 * e * k + o * 22 * k - UP * 14, UP, o, (44 * k, 16, 74 * k), W.BLUE)
        w.part = "striped costume"
        for q in range(6):
            w.ring(f + UP * (168 + 32 * q) * k, UP, (62, 74, 78, 74, 66, 58)[q] * k, 28 * k, 18, 13, t if q % 2 == 0 else W.BLUE)
        w.part = "arms"
        for e, v in zip((-1, 1), up_):
            b = f + UP * 330 * k + s * 66 * e * k; w.rod([b, b + s * 60 * e * k - UP * (30 - 60 * v) * k, b + s * 74 * e * k + UP * (150 * v - 90 * (1 - v)) * k + o * 30], 28 * k, 26 * k, 40, W.BLUE, normal=o)
        w.part = "somebody squashed"
        c = f + UP * 410 * k; ball(w, c, 58 * k, UP, W.BLUE, 32, 17)
        for e in (-1, 1):
            w.plate(c + o * 62 * k + s * 22 * e * k + UP * 8, o, UP, (16, 10, 20), t)
        w.plate(c + o * 62 * k - UP * 26 * k, o, s, (10, 10, 34), t)
        w.part = "bathing cap"
        if i % 2 == 0:
            ball(w, c + UP * 6, 72 * k, UP, t, 34, 14, skip=lambda d: d[1] < 0.25)
        else:
            w.part = "towel"; w.ring(f + UP * 356 * k, UP, 70 * k, 34 * k, 16, 13, (JADE, GOLD, RUBY)[i % 3])
    w.part = "deck chair"                                            # Grandma has got the chair
    c = np.array([-470.0, -640.0, 600.0]); o = W.unit(np.array([0.5, 0, 0.9])); s = np.cross(UP, o)
    for e in (-1, 1):
        w.rod([c + s * 84 * e + o * 90, c + s * 84 * e - o * 70 + UP * 210], 17, 17, 70, GOLD, normal=s); w.rod([c + s * 84 * e - o * 90, c + s * 84 * e + o * 60 + UP * 90], 17, 17, 66, GOLD, normal=s)
    for q in range(6):
        p = c + o * (62 - 24 * q) + UP * (74 + (6 if q < 3 else 40 * (q - 2.2)) ); w.plate(p, W.unit(UP + o * (0.2 if q < 3 else 1.3)), s, (30, 9, 150), RUBY if q % 2 else W.BLUE)
    w.part = "Grandma"
    b = c + UP * 110 - o * 6
    w.rod([b, b + UP * 60 - o * 20, b + UP * 110 - o * 34], 92, 66, 46, JADE, normal=o); ball(w, b + UP * 156 - o * 30, 38, UP, W.BLUE, 25, 14); w.ring(b + UP * 184 - o * 30, UP, 58, 11, 42, 14, GOLD); ball(w, b + UP * 190 - o * 30, 30, UP, RUBY, 20, 12, skip=lambda d: d[1] < 0)
    for e in (-1, 1):
        w.rod([b + s * 26 * e + o * 20, b + s * 28 * e + o * 96 - UP * 6, b + s * 28 * e + o * 104 - UP * 84], 26, 24, 44, JADE if e > 0 else JADE, normal=s)
    w.part = "cup of tea"
    w.ring(b + UP * 66 + o * 60 + s * 40, UP, 20, 28, 9, 8, RUBY); w.ring(b + UP * 50 + o * 60 + s * 40, UP, 30, 6, 16, 9, W.BLUE)


def dog(w):
    c = np.array([400.0, -600.0, 650.0]); f = W.unit(np.array([-0.75, 0.05, 0.6])); s = np.cross(UP, f)
    w.part = "wet dog"
    w.rod([c - f * 84, c - f * 20, c + f * 64], 82, 76, 44, GOLD, normal=UP); ball(w, c + f * 108 + UP * 62, 48, UP, GOLD, 28, 15); w.rod([c + f * 146 + UP * 52, c + f * 186 + UP * 44], 38, 32, 30, GOLD, normal=UP); w.plate(c + f * 206 + UP * 50, f, UP, (22, 14, 20), RUBY)
    for e in (-1, 1):
        w.rod([c + f * 100 + UP * 100 + s * 34 * e, c + f * 96 + UP * 118 + s * 92 * e], 38, 13, 34, RUBY, normal=UP); w.plate(c + f * 146 + UP * 82 + s * 22 * e, f, UP, (15, 11, 15), JADE)
        for x in (-64, 50):
            w.rod([c + f * x + s * 30 * e - UP * 34, c + f * x + s * 40 * e - UP * 92], 23, 23, 34, GOLD, normal=f)
    w.rod([c - f * 92 + UP * 20, c - f * 130 + UP * 80], 20, 20, 38, GOLD, normal=s)
    w.part = "drop off the dog"
    for j in range(34):
        g = 2.39996 * j; d = W.unit(s * math.cos(g) + UP * (0.25 + math.sin(g)) + f * 0.6 * math.sin(3 * j)); p = c + UP * 30 + d * (150 + 26 * (j % 5))
        if p[1] > -650 and 600 < np.linalg.norm(p) < 1060:
            w.plate(p, W.unit(np.cross(d, Z + X * 0.1)), d, (9, 8, 25), W.BLUE)


def hut(w):
    w.part = "painted board"
    A0, A1 = math.pi / 2 + 0.60, math.pi / 2 + math.tau - 0.60; n = 48
    def window(a):
        return abs(a - (math.pi / 2 + math.pi * 0.62)) < 0.26
    for k in range(n):
        a = A0 + (A1 - A0) * (k + 0.5) / n; t = (W.BLUE, JADE, W.BLUE, RUBY)[(k // 2) % 4]
        ys = [-540 + 112 * j for j in range(10)]
        for j in range(9):
            y = (ys[j] + ys[j + 1]) / 2
            if window(a) and 20 < y < 300:
                continue
            R = min(960, math.sqrt(1080 ** 2 - y * y) - 20); w.plate(on_(a, y, R), on_(a, 0, 1), UP, ((A1 - A0) * R / n * 0.92, 18, 105), t)
    w.part = "pointed roof"
    for q in range(6):
        y0 = 500 + 86 * q; r = 850 - 150 * q; m = max(5, int(math.tau * r / 118))
        for k in range(m):
            a = math.tau * (k + 0.5 * (q % 2)) / m
            if math.sin(a) > 0.80 and q < 2:
                continue
            w.plate(on_(a, y0, r), W.unit(on_(a, 1.7, 1)), on_(a, -0.5, 0.87), (math.tau * r / m * 0.93, 16, 158), GOLD if (k + q) % 3 == 0 else W.BLUE)
    w.part = "window"
    a = math.pi / 2 + math.pi * 0.62; c = on_(a, 160, 950); o, s = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
    for e in (-1, 1):
        w.rod([c + s * 236 * e - UP * 160, c + s * 236 * e + UP * 160], 28, 30, 80, GOLD, normal=o); w.rod([c - s * 230 + UP * 160 * e, c + s * 230 + UP * 160 * e], 28, 30, 80, GOLD, normal=o)
    w.rod([c - UP * 150, c + UP * 150], 17, 17, 74, GOLD, normal=o)
    w.part = "rain"
    for j in range(26):
        x = -210 + 17 * j; y = 130 - (j * 97) % 250; w.rod([c + s * x + UP * y - o * 60, c + s * (x - 14) + UP * (y - 50) - o * 60], 8, 8, 52, W.BLUE, normal=o)
    w.part = "gull"
    g = c + s * 120 - UP * 96 + o * 60; w.rod([g - o * 60, g + o * 10], 66, 60, 40, W.BLUE, normal=UP); ball(w, g + o * 50 + UP * 52, 34, UP, W.BLUE, 22, 13); w.rod([g + o * 80 + UP * 50, g + o * 130 + UP * 34], 22, 18, 26, GOLD, normal=UP); w.plate(g + o * 70 + UP * 66 - s * 24, W.unit(o - s), UP, (12, 10, 12), RUBY)
    w.part = "string"
    P = [on_(a, 330 - 50 * math.sin(math.pi * t), 800) for t, a in ((t, math.pi / 2 + 0.75 + (math.tau - 1.5) * t) for t in np.linspace(0, 1, 40))]
    w.rod(P, 9, 9, 110, W.BLUE, normal=UP)
    for i in range(13):
        t = (i + 0.5) / 13; a = math.pi / 2 + 0.75 + (math.tau - 1.5) * t; c = on_(a, 322 - 50 * math.sin(math.pi * t), 800); o, s = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1); T_ = (RUBY, JADE, GOLD)[i % 3]
        w.part = "wet costume"
        if i % 2:
            for q in range(4):
                for e in (-1, 1):
                    w.plate(c - UP * (26 + 34 * q) + s * 25 * e, o, UP, (47, 12, 31), T_ if (q % 2 == 0) else W.BLUE)
            for e in (-1, 1):
                w.plate(c - UP * 172 + s * 27 * e, o, UP, (36, 12, 42), T_)
        else:
            for e in (-1, 1):
                w.plate(c - UP * 20 + s * 27 * e, o, UP, (50, 12, 32), T_); w.rod([c - UP * 40 + s * 28 * e, c - UP * 120 + s * 36 * e], 42, 12, 42, T_, normal=o)
        w.part = "drip"
        for j in range(3):
            w.plate(c - UP * (232 + 58 * j + 11 * (i % 4)) + s * (20 * (j - 1)), o, UP, (8, 8, 20), W.BLUE)
    w.part = "bunting"
    m = 34
    for k in range(m):
        a = math.tau * k / m
        if math.sin(a) > 0.85:
            continue
        c = on_(a, 452 + 14 * math.cos(math.pi * k), 850); o = -on_(a, 0, 1); T_ = (RUBY, JADE, GOLD)[k % 3]
        for q in range(3):
            w.plate(c - UP * 23 * q, o, UP, (62 - 21 * q, 10, 20), T_)


def beach(w):
    w.part = "sand"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 100.0 * i + 50 * (j % 2), 88.0 * j; r = math.hypot(x, z)
            if 260 < r < 820:
                h = math.sin(12.9898 * i + 78.233 * j) * 43758.5453; h -= math.floor(h); w.plate(np.array([x, -700 + 18 * h, z]), W.unit(UP + X * 0.3 * (h - 0.5) + Z * 0.2 * math.sin(9 * h)), X, (94, 15, 82), GOLD if h > 0.5 else W.BLUE)
    w.part = "sand castle"
    for (x, z, k) in ((-120, 660, 1.0), (170, 690, 0.8)):
        c = np.array([float(x), -668.0, float(z)])
        for q in range(3):
            w.ring(c + UP * (24 + 40 * q) * k, UP, (62 - 9 * q) * k, 38 * k, 18 * k, 13, GOLD)
        for j in range(6):
            g = math.tau * j / 6; w.plate(c + UP * 138 * k + on_(g, 0, 40 * k), on_(g, 0, 1), UP, (22 * k, 14 * k, 26 * k), GOLD)
        w.rod([c + UP * 120 * k, c + UP * 220 * k], 8, 8, 50 * k, W.BLUE, normal=Z); w.plate(c + UP * 204 * k + X * 26, Z, X, (30, 8, 46), RUBY)
    w.part = "bucket"
    c = np.array([300.0, -650.0, 480.0]); w.ring(c, UP, 50, 84, 12, 12, RUBY); w.ring(c + UP * 48, UP, 55, 12, 14, 13, JADE); w.rod([c + X * 54 + UP * 50, c + UP * 116, c - X * 54 + UP * 50], 9, 9, 40, W.BLUE, normal=Z)
    w.part = "spade"
    w.rod([c + X * 90 - UP * 30, c + X * 130 + UP * 130], 14, 14, 54, GOLD, normal=Z); w.plate(c + X * 80 - UP * 60, Z, UP, (56, 12, 66), RUBY)
    w.part = "small stove"
    a = math.pi / 2 - 1.18; c = on_(a, -590, 740); w.ring(c, UP, 62, 62, 14, 13, RUBY); w.ring(c + UP * 34, UP, 40, 12, 40, 10, W.BLUE)
    w.part = "kettle"
    for q in range(3):
        w.ring(c + UP * (62 + 32 * q), UP, (56, 60, 40)[q], 31, 14, 13, JADE)
    w.rod([c + X * 56 + UP * 80, c + X * 100 + UP * 124], 20, 20, 34, JADE, normal=Z); w.rod([c - X * 40 + UP * 140, c + UP * 190, c + X * 40 + UP * 140], 12, 12, 36, GOLD, normal=Z)
    w.part = "steam"
    w.rod([c + X * (112 + 26 * math.sin(4 * t)) + UP * (134 + 260 * t) + Z * 20 * math.cos(5 * t) for t in np.linspace(0, 1, 9)], 26, 9, 32, W.BLUE, normal=Z, taper=lambda t: 0.6 + t)


def build(w):
    beachball(w)
    folk(w)
    dog(w)
    beach(w)
    hut(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "beach ball", "seam", "where you blow", "shine", "legs", "striped costume", "arms", "somebody squashed", "towel", "bathing cap", "deck chair", "Grandma", "cup of tea", "wet dog", "drop off the dog", "painted board", "pointed roof", "window", "rain", "gull", "string", "wet costume", "drip", "bunting", "sand", "sand castle", "bucket", "spade", "small stove", "kettle", "steam")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Showers", "membrane": "Shoal", "cytoplasm": ("Promenade", "rays"), "sky": "Highwatermark"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Isopod", "element": "Charge", "count": 2},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
