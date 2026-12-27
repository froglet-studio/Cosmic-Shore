"""A cave where the umbrellas go, about an hour before it rains."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "neveropenone"
SEED = 5085
NAME = "Never Open One in Here"
DESCRIPTION = "You put it down for a minute. You did. You put it on the floor by your feet, or on the hook, and then it was your stop, and that was that. You have lost eleven of them. You have never thought about where they were. They hang up by the handle, in the day, with their wings folded and a strap round so that they do not blow about. There are thousands. They are nearly all black, and they are asleep, and now and then one shakes itself in a dream and a bit of old rain comes out. The little ones with ears on and a frill are up in the warm part at the top. There is a very tall thin one who came from a bank. There is a paper one, out of a drink, and they have been extremely kind to him about it. Nobody here is broken. They are resting. About an hour before it rains they feel it in their ribs, and the first one lets go and drops and goes whump. Then all of them go. The core is the oldest. She has been left on the number fourteen bus nineteen times. She thinks that she is very good at it now."
ORIGIN = {
    "maker": "everybody who put it down for a minute",
    "today": "if your ribs hurt then it is going to rain",
    "needs": "a tall dripping cave with ledges and rails of rock round the roof, and hundreds of folded umbrellas hanging from them by their crooked handles in rows like bats, some big and some small, stripy, spotted, one with ears, a few that have opened and are flying round in a ring, a paper one with a stick, a golf one like a tent, a hat stand with one bowler hat, lost gloves pinned on a line, a bus stop, rings in a pool where it drips, and in the middle an enormous open one with a scalloped edge, a face, and a long curved handle",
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


def oldest(w):
    """She is very good at it now."""
    w.part = "face"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.32 * e, y + 0.02) < 0.15 for e in (-1, 1)):
                return None
            if any(math.hypot(x - 0.56 * e, y + 0.24) < 0.11 for e in (-1, 1)):
                return RUBY
        return W.BLUE if int(12 * math.atan2(d[2], d[0]) / math.pi + 24) % 2 or d[1] > -0.1 or d @ FACE > 0.2 else JADE
    coat(w, skin_, 1250, 490)
    w.part = "canopy"                                                # with a scalloped edge
    N = 12
    for q in range(9):
        t = (q + 0.5) / 9
        th = 0.10 + 1.18 * t
        m = 4 if q > 2 else 2 if q else 1
        for k in range(N * m):
            g = math.tau * (k + 0.5) / (N * m)
            f = ((g % (math.tau / N)) / (math.tau / N) - 0.5) * 2
            R = 700
            sag = 1 - f * f
            p = UP * (90 + 560 * math.cos(th) - 34 * sag * t + (0 if q < 8 else 26 * abs(f))) + on_(g, 0, R * math.sin(th) * (1 - 0.035 * sag))
            if np.linalg.norm(p) < 512:
                p = p * 512 / np.linalg.norm(p)
            n = W.unit(on_(g, 0, math.sin(th)) + UP * (math.cos(th) + 0.08) + 0.22 * f * on_(g + math.pi / 2, 0, 1))
            i = int(g / (math.tau / N))
            w.plate(p, n, W.unit(on_(g, 0, math.cos(th)) - UP * math.sin(th)), (math.tau * R * math.sin(th) / (N * m) * 0.86, 15, 84), RUBY if i % 2 == 0 else W.BLUE if q < 8 else GOLD)
    for k in range(N):                                               # ribs
        g = math.tau * k / N
        P = [UP * (90 + 584 * math.cos(th)) + on_(g, 0, 722 * math.sin(th)) for th in np.linspace(0.12, 1.36, 9)]
        w.rod(P, 17, 20, 56, GOLD, normal=on_(g + math.pi / 2, 0, 1))
    w.rod([UP * 650, UP * 790], 32, 32, 44, GOLD, normal=X, taper=lambda t: 1.2 - 0.8 * t)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.32 * e, -0.02, [(74, 22, GOLD), (48, 24, W.BLUE), (24, 24, JADE)], 512)
        w.rod([spot(FACE, 0.32 * e + 0.18 * math.cos(g), 0.04 + 0.15 * math.sin(g), 522)[0] for g in np.linspace(0.3, math.pi - 0.3, 6)], 28, 26, 32, RUBY, normal=FACE)
    w.part = "smile"
    w.rod([spot(FACE, 0.62 * (t - 0.5), -0.40 - 0.12 * math.sin(math.pi * t), 516)[0] for t in np.linspace(0, 1, 12)], 32, 28, 32, RUBY, normal=FACE)
    w.part = "handle"
    P = [-UP * 505 + Z * 40, -UP * 640 + Z * 60, -UP * 800 + Z * 90, -UP * 910 + Z * 150, -UP * 930 + Z * 260, -UP * 850 + Z * 350, -UP * 750 + Z * 360]
    w.rod(P, 74, 70, 50, GOLD, normal=X)


def folded(w, c, L, t, i, o):
    """Asleep, with a strap round."""
    v = np.cross(UP, o)
    w.rod([c - UP * 20 + v * 34, c + UP * 24 + v * 30, c + UP * 34, c + UP * 14 - v * 6, c - UP * 40], 13, 12, 30, GOLD if i % 3 else JADE, normal=o)
    a = c - UP * 50
    for g in range(3):
        d = o * math.cos(math.tau * g / 3 + i) + v * math.sin(math.tau * g / 3 + i)
        w.rod([a + d * 7, a + d * 19 - UP * L * 0.32, a + d * 23 - UP * L * 0.62, a + d * 6 - UP * L], 34, 11, 50, t if g else W.BLUE if t != W.BLUE else JADE, normal=d, taper=lambda s: 0.55 + 0.75 * math.sin(math.pi * min(1, 0.12 + 0.8 * s)))
    w.ring(a - UP * L * 0.60, UP, 27, 20, 9, 7, GOLD if t != GOLD else RUBY)
    w.rod([a - UP * L, a - UP * (L + 34)], 9, 9, 30, W.BLUE, normal=o)


def opened(w, c, n, R, t, i, N=8):
    n = W.unit(n); u = W.unit(np.cross(n, X if abs(n[0]) < 0.8 else Z)); v = np.cross(n, u)
    for q in range(3):
        th = 0.25 + 0.42 * q
        for k in range(N):
            g = math.tau * (k + 0.5) / N
            d = u * math.cos(g) + v * math.sin(g)
            w.plate(c + (d * math.sin(th) + n * math.cos(th)) * R, W.unit(d * math.sin(th) + n * math.cos(th)), W.unit(d * math.cos(th) - n * math.sin(th)), (math.tau * R * math.sin(th) / N * 0.86, 11, R * 0.38), t if (k + (q if i % 3 == 0 else 0)) % 2 else W.BLUE)
    w.rod([c + n * R * 0.9, c - n * R * 0.55, c - n * R * 0.72 + u * R * 0.14, c - n * R * 0.6 + u * R * 0.26], 12, 12, 44, GOLD, normal=v)


def cave(w):
    A0, A1 = math.pi / 2 + 0.64, math.pi / 2 + math.tau - 0.64
    w.part = "folded umbrella"
    i = 0
    for r, y, n, L in ((940, 440, 28, 190), (850, 610, 26, 170), (735, 760, 20, 150), (990, 130, 20, 210), (560, 900, 13, 120)):
        for k in range(n):
            a = (A0 + (A1 - A0) * (k + 0.5) / n) if r > 800 else math.tau * (k + 0.5) / n
            if (k * 7 + int(r)) % 11 == 3:
                continue
            i += 1
            folded(w, on_(a, y, r), L * (1 + 0.25 * math.sin(2.7 * i)), (W.BLUE, RUBY, W.BLUE, JADE, W.BLUE, GOLD)[i % 6], i, -on_(a, 0, 1))
        w.part = "rail"
        m = int(math.tau * r / 96)
        for k in range(m):
            a = math.tau * (k + 0.5) / m
            if r > 900 and math.sin(a) > 0.80:
                continue
            w.plate(on_(a, y + 52, r), UP, on_(a + math.pi / 2, 0, 1), (38, 26, 84), W.BLUE)
        w.part = "folded umbrella"
    w.part = "open umbrella"                                         # whump
    for j in range(9):
        a = 2.55 + 0.60 * j
        c = on_(a, -60 + 130 * math.sin(1.9 * j), 720)
        if np.linalg.norm(c - np.array([560.0, 0.0, 480.0])) < 330:
            continue
        opened(w, c, UP + 0.6 * on_(a + 1.2, 0, 1) + 0.3 * Z * math.sin(j), 105 + 18 * (j % 3), (RUBY, GOLD, JADE)[j % 3], j)
    w.part = "paper one"
    opened(w, np.array([-480.0, -470.0, 620.0]), np.array([0.3, 0.8, 0.35]), 130, GOLD, 0, 10)
    w.part = "rock"
    n, rows = 52, 11
    for q in range(rows):
        y = -640 + 1000 * (q + 0.5) / rows
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5 * (q % 2)) / n
            h = math.sin(12.9898 * k + 78.233 * q) * 43758.5453; h -= math.floor(h)
            if h > 0.94:
                continue
            R = min(1030 + 50 * h + 20 * math.sin(6 * a), math.sqrt(1112 ** 2 - y * y))
            w.plate(on_(a, y, R), W.unit(on_(a, 0.4 * (h - 0.5), 1) + 0.6 * (h - 0.5) * on_(a + math.pi / 2, 0, 1)), UP, ((A1 - A0) * R / n * 0.86, 24, 84), JADE if h < 0.03 else W.BLUE)
    w.part = "pool"
    for c, m in ((np.array([330.0, -720.0, 520.0]), 4), (np.array([-300.0, -790.0, -330.0]), 4), (np.array([560.0, -700.0, -420.0]), 3)):
        for q in range(m):
            w.ring(c, UP, 50 + 52 * q, 19, 10, 12 + 7 * q, JADE if q % 2 else W.BLUE)
        for q in range(4):
            w.rod([c + UP * (90 + 120 * q), c + UP * (130 + 120 * q)], 13, 12, 34, JADE, normal=X, taper=lambda t: 1.3 - 0.9 * t)
    w.part = "bus stop"
    c = np.array([620.0, -690.0, 470.0])
    w.rod([c, c + UP * 400], 22, 22, 62, JADE, normal=Z)
    w.ring(c + UP * 450 + X * 0, W.unit(np.array([-0.5, 0, 0.8])), 58, 40, 14, 12, RUBY)
    o = W.unit(np.array([-0.5, 0, 0.8])); u = W.unit(np.cross(UP, o))
    w.plate(c + UP * 450 + o * 12, o, u, (30, 12, 150), GOLD)
    for x, H in ((-30, 60), (16, 60)):                               # fourteen
        w.plate(c + UP * 330 + u * x + o * 16, o, UP, (13, 12, H), GOLD)
    w.plate(c + UP * 330 + u * 0 + o * 16, o, u, (12, 12, 40), GOLD)
    w.part = "glove"
    P = [np.array([-880.0 + 44 * j, -160.0 - 90 * math.sin(math.pi * j / 9), 330.0 + 30 * j]) for j in range(10)]
    w.rod(P, 10, 10, 50, W.BLUE, normal=UP)
    for j in range(1, 9, 2):
        p = P[j] - UP * 54
        w.plate(p, Z, UP, (50, 16, 60), RUBY if j % 4 == 1 else GOLD)
        for e in range(4):
            w.plate(p - UP * 50 + X * (e - 1.5) * 14, Z, UP, (11, 14, 40), RUBY if j % 4 == 1 else GOLD)
        w.plate(p + X * 38 - UP * 10, Z, W.unit(X - UP), (12, 14, 36), RUBY if j % 4 == 1 else GOLD)


def build(w):
    oldest(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "canopy", "eye", "smile", "handle", "folded umbrella", "rail", "open umbrella", "paper one", "rock", "pool", "bus stop", "glove")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Stormcloud", "membrane": "Weatherworks", "cytoplasm": ("Commuters", "streams"), "sky": "Murk"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "CaveFish", "element": "Time", "count": 4},
    {"species": "Harvestman", "element": "Charge", "count": 4},
    {"species": "Isopod", "element": "Space", "count": 2},
]
HIVES = []
