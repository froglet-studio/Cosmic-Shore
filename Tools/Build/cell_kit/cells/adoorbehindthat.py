"""A little chapel in a cave, where people have been lighting candles for two thousand years and nobody has cleaned up."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "adoorbehindthat"
SEED = 4817
NAME = "There Is a Door Behind That Somewhere"
DESCRIPTION = "You light one, and you say whatever it is, and you go home to your dinner. It burns down, and the wax runs off the edge, and it stops. That is only a spoonful. But then there is the next one. There have been about eleven million. It has gone down the steps like a slow white river. It has gone over the saint as far as his chin, and he looks as if he is having a shave. It has gone over a bench, and a dog's bowl, and a bicycle that belonged to a man called Leon, who only popped in. Mrs Bassi comes on Fridays with a scraper. She does a bit by the door. She used to do it with her mother, and they once got down as far as a floor, and it was blue. Somewhere behind the big lump there is another door. Nobody remembers what is through there. The core is the big lump. It started as one candle on a stone. It has got forty burning on it tonight, and one of them is for Leon's bicycle."
ORIGIN = {
    "maker": "eleven million candles, one at a time",
    "today": "if you want something then light one",
    "needs": "a round cave chapel with all of its walls run over by wax in long folds and drips, ledges and niches crowded with burning candles, a stair with wax coming down it like a waterfall, a saint in wax up to his chin, a bicycle and a bench half sunk in it, hanging lamps on chains, little pictures on the wall, a woman on a ladder with a scraper and a square of blue floor she has cleaned, moths, and in the middle a huge heap of melted wax, dripping all round, with a crown of candles",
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


def candle(w, c, h, r, t, up=UP):
    """One flame, one stick, and a drip."""
    w.rod([c, c + up * h], 2 * r, 2 * r, max(24, h / 2), t, normal=X)
    w.rod([c + up * (h + 6), c + up * (h + 6 + 2.6 * r), c + up * (h + 6 + 4.6 * r)], 1.7 * r, 1.7 * r, 2.2 * r, GOLD, normal=X, taper=lambda q: 1.15 - 0.85 * q)


def lump(w):
    """It started as one candle on a stone."""
    w.part = "wax"
    for i in range(40):
        la = math.pi * ((i + 0.5) / 40 - 0.5)
        n = max(4, int(math.tau * math.cos(la) * 494 / 50))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            w.plate(d * 492, d, UP - d * d[1] + 1e-3 * X, (46, 13, 36), W.BLUE if la > -1.0 else RUBY)
    w.part = "run"                                                   # down all the sides
    N = 34
    for k in range(N):
        a = math.tau * k / N
        la0 = 0.98 - 0.16 * (k % 3)
        L = 0.75 + 0.85 * abs(math.sin(2.3 * k + 0.7))
        P = [at(la0 - L * t, a + 0.03 * math.sin(5 * t + k)) * (520 + 14 * t) for t in np.linspace(0, 1, 7)]
        t_ = (W.BLUE, GOLD, W.BLUE, RUBY, JADE)[k % 5]
        w.rod(P, 50, 30, 60, t_, normal=on_(a, 0, 1), taper=lambda q: 0.80 - 0.15 * q)
        ball(w, P[-1] + W.unit(P[-1]) * 6, 34, UP, t_, 24, 11, tall=1.3)
    w.part = "crown"
    n = 0
    for R, m, y in ((40, 3, 500), (150, 8, 478), (260, 13, 428), (350, 16, 358)):
        for k in range(m):
            a = math.tau * k / m + 0.3 * R
            n += 1
            candle(w, on_(a, y, R), 80 + 58 * abs(math.sin(1.9 * n)), 13, (W.BLUE, JADE, W.BLUE, RUBY)[n % 4])


def chapel(w):
    w.part = "fold"                                                  # long folds, and drips
    N = 84
    for k in range(N):
        a = math.tau * k / N
        if math.sin(a) > 0.78:
            continue
        deep = 40 * math.sin(3 * a + 1) + 34 * math.sin(math.pi * k) + (34 if k % 2 else 0)
        top = 0.95 + 0.12 * math.sin(4 * a)
        bot = -0.30 - 0.42 * abs(math.sin(2.6 * k))
        P = [at(top + (bot - top) * t, a + 0.02 * math.sin(6 * t + k)) * (1078 - deep * (0.4 + 0.6 * t)) for t in np.linspace(0, 1, 9)]
        t_ = W.BLUE if k % 5 else (RUBY, JADE, GOLD)[(k // 5) % 3]
        w.rod(P, 74, 26, 92, t_, normal=on_(a, 0, 1), taper=lambda q: 1.0 - 0.25 * q)
        c = P[-1]
        ball(w, c - UP * 20, 30, UP, t_ if t_ != W.BLUE else (GOLD if k % 3 == 0 else W.BLUE), 24, 11, tall=1.35)
    w.part = "roof"
    courses(w, lambda d, i, k: W.BLUE, lo=0.98, base=1140, tall=80, wide=80)
    w.part = "ledge"
    n = 0
    for j, (y, R) in enumerate(((250, 900), (0, 930), (-270, 900))):
        for i in range(48):
            a = math.tau * i / 48
            if math.sin(a) > 0.76 or 4.42 < a < 5.02 and j != 0:
                continue
            w.plate(on_(a, y, R), UP, on_(a + math.pi / 2, 0, 1), (116, 24, math.tau * R / 48 * 0.93), W.BLUE if i % 4 else JADE)
            if (i + j) % 2 == 0:
                n += 1
                candle(w, on_(a, y + 14, R - 14), 46 + 44 * abs(math.sin(2.1 * n)), 11, (RUBY, W.BLUE, JADE, W.BLUE)[n % 4])
            elif i % 3 == 0:
                w.rod([on_(a, y - 14, R - 62), on_(a, y - 90 - 50 * abs(math.sin(i)), R - 62)], 26, 18, 44, W.BLUE, normal=on_(a, 0, 1), taper=lambda q: 1.1 - 0.7 * q)


def stair(w):
    w.part = "stair"                                                 # like a slow white river
    a0 = 4.72
    for q in range(11):
        y = -560 + 66 * q
        R = 700 + 32 * q
        for i in range(-2, 3):
            a = a0 + i * 0.098
            w.plate(on_(a, y, R), UP, on_(a + math.pi / 2, 0, 1), (60, 30, R * 0.092), RUBY if abs(i) == 2 else W.BLUE)
    w.part = "saint"                                                 # as if he is having a shave
    p, f, u, s = loose(np.array([690.0, -390.0, 480.0]), UP, W.unit(np.array([-0.8, 0, 0.35])))
    for y, R in ((0, 150), (46, 132), (92, 116), (138, 104), (182, 96), (222, 84), (256, 66)):
        w.ring(p(0, y), u, R, 40, 18, int(math.tau * R / 52), W.BLUE if y % 4 else W.BLUE)
    ball(w, p(6, 318), 60, u, JADE, 27, 11, tall=1.15)
    for e in (-1, 1):
        w.plate(p(66, 330, 22 * e), f, s, (9, 11, 26), RUBY)
        w.rod([p(66, 346, 10 * e), p(62, 352, 36 * e)], 9, 9, 26, GOLD, normal=f)
    w.ring(p(-20, 352), W.unit(f), 98, 14, 13, 22, GOLD)
    for k in range(9):
        g = -1.2 + 2.4 * k / 8
        o = f * math.cos(g) + s * math.sin(g)
        w.rod([p(6, 280) + o * 58, p(6, 236) + o * 78, p(6, 190) + o * 96], 24, 17, 34, W.BLUE, normal=o, taper=lambda q: 0.8 + 0.4 * q)
    w.part = "bicycle"                                               # who only popped in
    p, f, u, s = loose(np.array([-430.0, -560.0, 660.0]), W.unit(np.array([0.16, 0.95, 0.1])), W.unit(np.array([0.9, 0, 0.42])))
    for e in (-1, 1):
        w.ring(p(118 * e, 0), s, 86, 13, 13, 22, JADE)
        for k in range(8):
            g = math.tau * k / 8
            o = f * math.cos(g) + u * math.sin(g)
            w.rod([p(118 * e, 0) + o * 10, p(118 * e, 0) + o * 76], 4, 4, 66, W.BLUE, normal=s)
    for a, b in (((-118, 0), (-44, 116)), ((-118, 0), (-10, 0)), ((-10, 0), (-44, 116)), ((-10, 0), (78, 112)), ((-40, 106), (78, 112)), ((118, 0), (74, 146))):
        w.rod([p(*a), p(*b)], 14, 14, 58, RUBY, normal=s)
    w.rod([p(74, 150, -46), p(82, 156, 0), p(74, 150, 46)], 13, 13, 34, GOLD, normal=u)
    w.plate(p(-50, 132), u, f, (30, 15, 64), GOLD)
    w.part = "scraper"                                               # she does a bit by the door
    c = np.array([330.0, -600.0, 700.0])
    person(w, c, UP, W.unit(np.array([0.7, 0, -0.5])), RUBY, legs=JADE, k=2.2, arms=((1.2, 0.6), (0.9, -0.2)))
    w.plate(c + UP * 190 + W.unit(np.array([0.7, 0, -0.5])) * 104, W.unit(np.array([0.7, 0, -0.5])), UP, (52, 9, 42), GOLD)
    for i in range(5):
        for j in range(4):
            q = c + np.array([-60.0 + 62 * i, -56.0, -90 + 62 * j])
            if np.linalg.norm(q) > 560:
                w.plate(q, UP, X, (57, 14, 57), JADE if (i + j) % 2 else GOLD)
    w.part = "lamp"
    for i in range(8):
        a = 0.40 + math.tau * i / 8
        c = on_(a, 480, 660)
        w.rod([c + UP * 60, c + UP * 200, c + UP * 330], 6, 6, 66, GOLD, normal=on_(a, 0, 1))
        for y, R in ((0, 26), (24, 40), (48, 44)):
            w.ring(c + UP * y, UP, R, 21, 10, 11, RUBY)
        w.rod([c + UP * 40, c + UP * 96], 24, 24, 26, GOLD, normal=on_(a, 0, 1), taper=lambda q: 1.2 - 0.9 * q)


def build(w):
    lump(w)
    stair(w)
    chapel(w)
    w.part = "floor"
    courses(w, lambda d, i, k: W.BLUE, lo=-1.40, hi=-0.42, base=1140, tall=92, wide=96)
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "wax", "run", "crown", "fold", "roof", "ledge", "stair", "saint", "bicycle", "scraper", "lamp")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Bicycles", "cytoplasm": ("Lamplight", "streams"), "sky": "Notbythehair"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Firefly", "element": "Space", "count": 4},
]
HIVES = []
