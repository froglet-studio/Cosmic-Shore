"""A hut by itself in the middle of a field, a long way from anything, where they make fireworks."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "lidontheblue"
SEED = 5096
NAME = "Please Put the Lid Back on the Blue"
DESCRIPTION = "There is a reason that it is by itself. You leave your boots at the door because of the nails in them, and you put on the felt slippers. You do not run. You do not wear wool. You do not say the word. Everybody is very polite in here and moves like people in a church. Red is easy. Gold is only bits of iron, going rusty very fast. Green is not bad at all if you do not breathe it. It is the blue. There has never been a proper blue. It wants copper, and it wants to be hot but not too hot, and just when it is about to be the most beautiful thing that you ever saw, it goes white and sulks. She has been after it for thirty years. She got it once, on a wet Thursday, and nobody was looking. The core is the one who makes them. She has not got any eyebrows. She keeps meaning to grow them again. She has just noticed a piece of string that goes along the shelf, and round the jars, and down the leg of the table and out of the door. She did not put it there. It is getting shorter."
ORIGIN = {
    "maker": "somebody who once saw a proper blue",
    "today": "if you can hear a fizz then walk, do not run",
    "needs": "a round wooden hut with racks of rockets up every wall with pointed noses and long sticks, three great catherine wheels, shelves of jars with powder in every colour, round shells like cannon balls with paper tails, a paper dragon hanging in loops from the roof, buckets of sand, a row of felt slippers, a long fuse that winds round everything with a spark at the end of it, a drawing of a blue star with a question mark, a mouse in goggles, and in the middle a face with big round goggles, soot, hair standing on end and no eyebrows at all",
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


def maker(w):
    """She keeps meaning to grow them again."""
    w.part = "maker"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.35 * e, y - 0.12) < 0.20 for e in (-1, 1)):
                return None
            if (x / 0.13) ** 2 + ((y + 0.46) / 0.09) ** 2 < 1:
                return None
            if math.hypot(x - 0.02, y - 0.02) > 0.62 and int((x + y + 4) * 7) % 3 == 0:
                return JADE                                          # it does not come off
        return W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "goggles"
    for e in (-1, 1):
        round_eye(w, 0.35 * e, 0.12, [(96, 24, W.BLUE), (34, 28, JADE)], 512)
        p, m = spot(FACE, 0.35 * e, 0.12, 515)
        w.ring(p + m * 20, m, 134, 46, 22, 24, GOLD); w.ring(p + m * 62, m, 134, 30, 30, 24, RUBY)
        w.rod([spot(FACE, x * e, 0.12, 540)[0] for x in (0.66, 0.80, 0.93, 0.99)], 62, 18, 50, RUBY, normal=FACE)
    w.rod([spot(FACE, x, 0.13, 566)[0] for x in (-0.07, 0.07)], 40, 24, 34, GOLD, normal=FACE)
    w.part = "nose"
    ball(w, spot(FACE, 0, -0.17, 535)[0], 52, UP, RUBY, 24, 16)
    w.part = "mouth"
    for q in range(13):
        g = math.tau * q / 13
        p, m = spot(FACE, 0.135 * math.cos(g), -0.46 + 0.095 * math.sin(g), 516)
        w.plate(p, m, X * -math.sin(g) + UP * 0.7 * math.cos(g), (26, 28, 30), RUBY)
    w.part = "hair"                                                  # it has not come down since March
    for i in range(46):
        t = (i + 0.5) / 46; g = 2.39996 * i
        th = 0.95 * math.sqrt(t)
        d = np.array([math.sin(th) * math.cos(g), math.cos(th), math.sin(th) * math.sin(g)])
        if d @ FACE > 0.62:
            continue
        L = 130 + 60 * math.sin(3.7 * i)
        w.rod([d * 505, d * (505 + L * 0.5) + X * 10 * math.sin(i), d * (505 + L)], 34, 24, 50, GOLD if i % 4 else JADE, normal=W.unit(np.cross(d, Z + 0.1 * X)), taper=lambda q: 1.25 - 0.95 * q)


def rocket(w, c, o, k, t, s, i):
    v = np.cross(UP, o)
    w.plate(c, o, UP, (40 * k, 36 * k, 104 * k), t)
    w.plate(c + UP * 22 * k + o * 3, o, UP, (43 * k, 39 * k, 17 * k), s)
    for e in (-1, 1):
        w.plate(c + UP * 78 * k + v * 9 * e * k, W.unit(o), W.unit(UP - v * e * 0.42), (21 * k, 28 * k, 48 * k), s)
    w.plate(c - UP * 134 * k + v * 24 * k, o, UP, (9 * k, 9 * k, 210 * k), W.BLUE)


def hut(w):
    A0, A1 = math.pi / 2 + 0.62, math.pi / 2 + math.tau - 0.62
    C = (RUBY, W.BLUE, GOLD, W.BLUE, JADE, W.BLUE)
    i = 0
    for q, (y, r) in enumerate(((-330, 850), (20, 880), (370, 810))):
        w.part = "rack"
        n = int((A1 - A0) * r / 112)
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            v = on_(a + math.pi / 2, 0, 1)
            w.plate(on_(a, y - 60, r + 34), on_(a, 0, 1), v, (26, 18, (A1 - A0) * r / n * 0.94), GOLD if k % 6 == 0 else W.BLUE)
        w.part = "rocket"
        n = int((A1 - A0) * r / 74)
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            if any(abs(a - b) < 0.27 for b in ((3.05, 6.35) if q == 1 else (4.71,) if q == 2 else ())):
                continue
            i += 1
            band = (k // 5 + q) % 3
            t = (RUBY, GOLD, JADE)[band] if k % 2 else W.BLUE
            rocket(w, on_(a, y, r - 8), -on_(a, 0, 1), 1.0, t, W.BLUE if k % 2 else (RUBY, GOLD, JADE)[band], i)
    w.part = "catherine wheel"
    for j, (a, y, r, K) in enumerate(((3.05, 20, 820, 1.0), (6.35, 20, 820, 1.0), (4.71, 390, 750, 1.15))):
        c, o, v = on_(a, y, r), -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        for s in range(3):
            P = [c + (v * math.cos(g + math.tau * s / 3) + UP * math.sin(g + math.tau * s / 3)) * (24 + 27 * g) * K for g in np.linspace(0.2, 5.2, 26)]
            w.rod(P, 25, 22, 34, (RUBY, GOLD, JADE)[s], normal=o)
            p = P[-1]; d = W.unit(P[-1] - P[-2])
            for b in (-0.3, 0, 0.3):
                dd = d * math.cos(b) + np.cross(o, d) * math.sin(b)
                w.plate(p + dd * 44, o, dd, (13, 10, 48), GOLD)
        w.plate(c + o * 22, o, UP, (40, 22, 40), W.BLUE)
    w.part = "wood"
    for q in range(11):
        y = -560 + 112 * q
        R = min(980, math.sqrt(1112 ** 2 - (abs(y) + 56) ** 2))
        n = 26
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5 * (q % 2)) / n
            w.plate(on_(a, y, R), on_(a, 0, 1), on_(a + math.pi / 2, 0, 1), (104, 15, (A1 - A0) * R / n * 0.94), W.BLUE)


def things(w):
    w.part = "jar"
    for k in range(26):
        a = math.pi / 2 + 0.70 + (math.tau - 1.40) * k / 25
        c = on_(a, -600, 700)
        t = (RUBY, GOLD, JADE, GOLD, RUBY)[k % 5]
        w.part = "shelf"
        w.plate(on_(a, -622, 710), UP, on_(a + math.pi / 2, 0, 1), (120, 18, 132), W.BLUE)
        w.part = "jar"
        for q in range(3):
            w.ring(c + UP * (18 + 34 * q), UP, 42, 32, 12, 9, t if q < 1 + k % 3 else W.BLUE)
        w.plate(c + UP * 118, UP, Z, (62, 18, 62), W.BLUE if k != 14 else GOLD)
    w.part = "shell"
    for i, (x, y, z, R, t) in enumerate(((620, -560, 420, 100, RUBY), (470, -650, 600, 78, GOLD), (-640, -560, 400, 92, JADE), (-480, -670, 560, 70, RUBY))):
        c = np.array([x, y, z], float)
        ball(w, c, R, UP, t, 34, 17); w.ring(c, UP, R + 14, 30, 13, 16, W.BLUE)
        w.rod([c + UP * (R + 10), c + UP * (R + 60) + X * 20, c + UP * (R + 96) - X * 16], 16, 14, 36, GOLD if t != GOLD else JADE, normal=Z)
    w.part = "dragon"
    P = [on_(1.98 + 0.80 * s, 690 + 74 * math.sin(2.1 * s), 610 + 40 * math.cos(1.7 * s)) for s in np.linspace(0, 5.9, 60)]
    for i in range(1, len(P) - 1):
        f = W.unit(P[i + 1] - P[i - 1]); R = 46 + 9 * math.sin(i) * 0 - 22 * max(0, (i - 40) / 20)
        if i % 1 == 0:
            w.ring(P[i], f, R, 40, 12, 8, (RUBY, GOLD)[i % 2])
        if i % 3 == 0:
            w.plate(P[i] + UP * (R + 24), W.unit(np.cross(f, UP)), UP, (34, 10, 38), JADE)
    h, f = P[0], W.unit(P[0] - P[3]); s = W.unit(np.cross(UP, f))
    ball(w, h + f * 56, 72, UP, RUBY, 30, 16)
    for e in (-1, 1):
        w.ring(h + f * 100 + s * 40 * e + UP * 40, W.unit(f + UP * 0.3), 24, 16, 15, 8, GOLD)
        w.rod([h + f * 40 + s * 40 * e + UP * 66, h + f * 10 + s * 70 * e + UP * 140], 22, 18, 40, GOLD, normal=f, taper=lambda t: 1.2 - 0.8 * t)
        w.rod([h + f * 124 + s * 30 * e - UP * 14, h + f * 170 + s * 90 * e - UP * 40, h + f * 150 + s * 150 * e - UP * 90], 13, 12, 40, JADE, normal=UP)
    w.part = "fuse"                                                  # it is getting shorter
    P = []
    for s in np.linspace(0, 1, 90):
        a = math.pi / 2 + 0.55 + (math.tau - 1.0) * s
        P.append(on_(a, -440 + 60 * math.sin(9 * s) + 26 * math.sin(41 * s), 650 + 26 * math.cos(33 * s)))
    P += [np.array([240.0, -500.0, 760.0]), np.array([120.0, -430.0, 850.0]), np.array([40.0, -330.0, 880.0])]
    w.rod(P, 14, 14, 40, W.BLUE, normal=UP)
    e = P[-1]
    w.part = "spark"
    for i in range(20):
        z = 1 - 2 * (i + 0.5) / 20; g = 2.39996 * i; r = math.sqrt(1 - z * z)
        d = np.array([r * math.cos(g), z, r * math.sin(g)])
        w.plate(e + d * (30 + 22 * (i % 3)), W.unit(np.cross(d, UP + 0.1 * X)), d, (9, 9, 38), GOLD if i % 3 else RUBY)
    w.part = "slippers"
    for i in range(5):
        for e in (-1, 1):
            c = np.array([-300.0 + 62 * i + 13 * e, -800.0 + 6 * abs(i - 2), 560.0])
            w.plate(c, UP, Z, (22, 20, 62), (RUBY, JADE, GOLD, JADE, RUBY)[i])
    w.part = "bucket of sand"
    c = np.array([260.0, -800.0, 520.0])
    for q in range(3):
        w.ring(c + UP * 40 * q, UP, 58 + 9 * q, 38, 14, 11, RUBY)
    w.plate(c + UP * 104, UP, X, (92, 18, 92), GOLD)


def build(w):
    maker(w)
    things(w)
    hut(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "maker", "goggles", "nose", "mouth", "hair", "rack", "rocket", "catherine wheel", "wood", "jar", "shelf", "shell", "dragon", "fuse", "spark", "slippers", "bucket of sand")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Flasks", "membrane": "Moonvillage", "cytoplasm": ("Crowsdontmind", "braid"), "sky": "Winterroom"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Firefly", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Lacewing", "element": "Space", "count": 4},
]
HIVES = []
