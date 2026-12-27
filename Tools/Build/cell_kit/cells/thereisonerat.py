"""The inside of a tall tin silo with four hundred tons of barley in it, and an owl."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "thereisonerat"
SEED = 5074
NAME = "She Has Been Told That There Is One Rat"
DESCRIPTION = "It is round, and it is tin, and it goes up for eighty feet. When the rain comes on you can not hear yourself think. They let the barley out at the bottom, and then it all begins to move. It goes down in the middle, very slowly, round and round, like a bath, and anything that was lying on top goes with it. There is a spanner going round, and a boot. The farmer opened the little door in the roof on Sunday and put an owl in. He had been told that there was a rat. She thought that was reasonable. She had a look. She can hear a heart beat under a foot of snow, and so she sat on the ladder and shut her eyes and listened, to find out where it was. She opened them again. That was four days ago. She has not told him yet. The core is the owl. There is not one rat. She has counted as far as three hundred and twelve, and there is a choir. She is keeping her face very, very still."
ORIGIN = {
    "maker": "a farmer, who only saw the one",
    "today": "if you hear one heart then listen again",
    "needs": "tall round walls of ribbed tin with rows of bolts, a ladder in a cage going all the way up, a slow whirlpool of gold barley at the bottom running down into a hole with a boot and a spanner going round on it, a stream of grain pouring from a pipe at the top, dust in the light from one small open door, and rats, on the ladder and along the ribs and up on the pipe and in a row like a choir with one of them conducting, and in the middle the white heart of an owl's face with two round black eyes, not moving at all",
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


def owl(w):
    """She is keeping her face very, very still."""
    w.part = "feather"
    def heart(x, y):
        ax = abs(x)
        return ((ax - 0.30) / 0.46) ** 2 + ((y - 0.14) / 0.44) ** 2 < 1 if y > 0.10 else ax < 0.74 * (1 - ((0.10 - y) / 0.78) ** 1.4) if y > -0.68 else False
    def skin_(x, y, d):
        if d @ FACE > 0 and heart(x, y):
            if any(math.hypot(x - 0.32 * e, y - 0.10) < 0.15 for e in (-1, 1)):
                return None
            return W.BLUE
        if math.sin(23 * d[0] + 9 * d[2]) * math.sin(21 * d[1]) > 0.62:
            return RUBY                                              # speckles
        return GOLD
    coat(w, skin_, 1350, 490)
    w.part = "rim"                                                   # of the heart
    L = []
    for e in (1, -1):
        H = []
        for g in np.linspace(0, 1, 26):
            if g < 0.55:
                h = math.pi * (1.02 - g / 0.55 * 1.05)
                H.append((0.30 + 0.47 * math.cos(h), 0.14 + 0.45 * math.sin(h)))
            else:
                y = 0.12 - 0.80 * (g - 0.55) / 0.45
                H.append((0.76 * max(0, 1 - ((0.12 - y) / 0.80) ** 1.4) + 0.01, y))
        H = [spot(FACE, x * e, y, 520)[0] for x, y in H if x > 0.0]
        w.rod(H, 34, 32, 42, RUBY, normal=lambda v: W.unit(v))
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.32 * e, 0.10, [(80, 24, RUBY), (52, 26, JADE), (22, 22, JADE)], 510)
    w.part = "beak"
    P = [spot(FACE, 0, 0.06, 506)[0], spot(FACE, 0, -0.10, 548)[0], spot(FACE, 0, -0.26, 556)[0], spot(FACE, 0, -0.38, 530)[0]]
    w.rod(P, 58, 44, 36, GOLD, normal=FACE, taper=lambda t: 1.1 - 0.75 * t)
    w.part = "claw"
    for e in (-1, 1):
        for q in range(4):
            c = X * (150 * e + (q - 1.5) * 36) - UP * 500
            w.rod([c + Z * 120, c + Z * 180 - UP * 30, c + Z * 200 - UP * 90], 24, 24, 36, JADE, normal=X, taper=lambda t: 1.1 - 0.6 * t)
    w.rod([X * -330 - UP * 560 + Z * 150, X * 330 - UP * 560 + Z * 150], 36, 36, 66, W.BLUE, normal=UP)


def rat(w, c, u, f, k, t, i=0):
    """Not the one. One of them."""
    s = np.cross(u, f)
    w.rod([c - f * 40 * k + u * 22 * k, c + u * 30 * k, c + f * 40 * k + u * 26 * k], 44 * k, 38 * k, 27 * k, t, normal=u, taper=lambda x: 1.15 - 0.35 * x)
    w.rod([c + f * 46 * k + u * 28 * k, c + f * 86 * k + u * 20 * k], 28 * k, 26 * k, 20 * k, t, normal=u, taper=lambda x: 1.1 - 0.6 * x)
    for e in (-1, 1):
        w.ring(c + f * 44 * k + u * 54 * k + s * 18 * e * k, f, 11 * k, 13 * k, 8, 5, RUBY if t != RUBY else GOLD)
    w.rod([c - f * 56 * k + u * 16 * k, c - f * 100 * k + u * 12 * k + s * 24 * k, c - f * 150 * k + u * (18 + 16 * math.sin(i)) * k - s * 14 * k], 9 * k, 8 * k, 28 * k, W.BLUE, normal=u)


def silo(w):
    w.part = "tin"
    rows, n, R0 = 25, 54, 860
    for q in range(rows):
        y = -640 + 1360 * (q + 0.5) / rows
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n
            if math.sin(a) > 0.80 and abs(y) < 520:
                continue
            r = R0 + (15 if q % 2 else -15)
            w.plate(on_(a, y, r), W.unit(on_(a, 0.42 if q % 2 else -0.42, 1)), on_(a + math.pi / 2, 0, 1), (1360 / rows * 0.88, 14, math.tau * r / n * 0.87), RUBY if k % 9 == 4 and q % 4 == 1 else JADE if q in (6, 15, 23) else W.BLUE)
    w.part = "bolt"
    for q in (6, 15, 23):
        y = -640 + 1360 * (q + 0.5) / rows
        for k in range(27):
            a = math.tau * k / 27
            if math.sin(a) > 0.78 and abs(y) < 520:
                continue
            w.plate(on_(a, y, R0 - 28), on_(a, 0, 1), UP, (22, 20, 22), GOLD)
    w.part = "tin roof"
    for q in range(4):
        r0, r1 = 830 - 190 * q, 830 - 190 * (q + 1)
        r = (r0 + r1) / 2
        y = 750 + 0.42 * (830 - r)
        m = max(8, int(math.tau * r / 116))
        for k in range(m):
            a = math.tau * (k + 0.5) / m
            if q == 1 and -0.3 < math.sin(a - 0.6) < 0.0 and math.cos(a - 0.6) > 0:
                continue                                             # the little door is open
            f = W.unit(on_(a, 0, -1) + UP * 0.42)
            w.plate(on_(a, y, r), W.unit(on_(a, 0, 0.42) + UP), f, (math.tau * r / m * 0.87, 14, 178), JADE if k % 6 == 0 else W.BLUE)


def barley(w):
    w.part = "barley"                                                # round and round, like a bath
    for j in range(9):
        for q in range(36):
            t = q / 35
            r = 830 * (1 - t) ** 0.9 + 60
            g = math.tau * j / 9 + 3.4 * t ** 0.8
            y = -560 - 330 * (1 - (r / 890) ** 0.55) * 1.25
            c = on_(g, y, r)
            if np.linalg.norm(c) < 520:
                continue
            f = W.unit(on_(g + math.pi / 2, 0, 1) + on_(g, 0, -0.45))
            w.plate(c, W.unit(UP + on_(g, 0, -0.35)), f, (math.tau * r / 9 * 0.40 if r > 200 else 34, 16, 62), GOLD if (j + q // 6) % 3 else W.BLUE)
    w.part = "stream"
    c = np.array([-560.0, 700.0, 330.0])
    w.rod([c + np.array([-200.0, 60.0, 90.0]), c + UP * 20, c - UP * 40], 86, 86, 60, JADE, normal=Z)
    for q in range(44):
        t = q / 43
        g = 2.399 * q
        p = c + UP * (-80 - 1130 * t) + on_(g, 0, 14 + 50 * t)
        if np.linalg.norm(p) > 1120:
            continue
        w.plate(p, on_(g, 0, 1), UP, (15, 14, 40), GOLD)
    w.part = "boot"
    c = np.array([330.0, -640.0, 560.0])
    w.rod([c + UP * 130, c + UP * 60, c], 64, 60, 40, RUBY, normal=X)
    w.rod([c - UP * 16 - Z * 10, c - UP * 24 + X * 96], 56, 42, 40, RUBY, normal=UP)
    w.part = "spanner"
    c = np.array([-190.0, -620.0, 660.0])
    f = W.unit(np.array([1.0, 0.25, 0.2]))
    w.rod([c - f * 110, c + f * 110], 24, 16, 48, JADE, normal=UP)
    for e in (-1, 1):
        for g in (-0.9, 0.0, 0.9):
            w.plate(c + f * (134 + 26 * math.cos(g)) * e + Z * 34 * math.sin(g) * 1.2, UP, W.unit(f * e * math.cos(g) + Z * math.sin(g)), (22, 17, 34) if g else (30, 17, 14), JADE)


def rats(w):
    w.part = "ladder"
    a = 0.44
    o, v = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
    for e in (-1, 1):
        w.rod([on_(a, -560, 770) + v * 40 * e, on_(a, 640, 770) + v * 40 * e], 15, 15, 74, GOLD, normal=o)
    for q in range(20):
        w.plate(on_(a, -530 + 60 * q, 770), o, v, (14, 14, 70), GOLD)
    for q in range(6):
        for g in np.linspace(-1.3, 1.3, 7):
            c = on_(a, -330 + 176 * q, 740) - o * 74 * math.cos(g) + v * 84 * math.sin(g)
            w.plate(c, W.unit(-o * math.cos(g) + v * math.sin(g)), W.unit(v * math.cos(g) + o * math.sin(g)), (13, 11, 34), W.BLUE)
    w.part = "rat"
    i = 0
    for q, y in ((6, -640 + 1360 * 6.5 / 25), (15, -640 + 1360 * 15.5 / 25), (23, -640 + 1360 * 23.5 / 25)):
        for k in range(13):
            a = math.pi / 2 + 0.86 + (math.tau - 1.72) * (k + 0.3 * math.sin(3 * k + q)) / 12.4
            rat(w, on_(a, y + 26, 795), UP, on_(a + math.pi / 2, 0, 1 if (k + q) % 3 else -1), 0.86 + 0.25 * math.sin(2 * k), (RUBY, W.BLUE, JADE, RUBY, GOLD)[i % 5], i)
            i += 1
    for q in range(7):                                               # there is a choir
        c = np.array([-330.0 + 0 * q, 0, 0]) * 0 + on_(2.72, -420, 700) + on_(2.72 + math.pi / 2, 0, 1) * (q - 3) * 66
        rat(w, c - on_(2.72, 0, 1) * 0, -on_(2.72, -0.3, 1) * 0.2 + UP, W.unit(-on_(2.72, 0, 1) + UP * 0.5), 0.8, (RUBY, GOLD, JADE)[q % 3], q)


def build(w):
    owl(w)
    rats(w)
    barley(w)
    silo(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "feather", "rim", "eye", "beak", "claw", "tin", "bolt", "tin roof", "barley", "stream", "boot", "spanner", "ladder", "rat")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Mousetrap", "membrane": "Windmill", "cytoplasm": ("Threshing", "streams"), "sky": "Wellshaft"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Swallow", "element": "Space", "count": 4},
]
HIVES = []
