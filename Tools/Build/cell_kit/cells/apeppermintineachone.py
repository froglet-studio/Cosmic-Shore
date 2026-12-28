"""A hall where parachutes are packed, with a tower to dry them in."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, picture, line

KEY = "apeppermintineachone"
SEED = 5122
NAME = "She Puts a Peppermint in Every One"
DESCRIPTION = "You fold it, and then you fold it again, and you smooth it with your arm, and you put the lines in one at a time, like plaits. You must not think about anything else. If the telephone rings then you start again. If you sneeze then you start again. There are forty of them hanging up in the tower to dry, all the way to the top, and when somebody opens the door they breathe. It is like being under a lot of jellyfish. There is a sign on the wall. It says that somebody is going to jump out of a plane with this. It does not say anything else. Nobody talks when they get to the corners. The core is Doreen. She has done four thousand, and she has never been higher than the bus. When she gets to the end, and it is all in, and it is tied, she lifts up the flap and she puts in a peppermint. It is not allowed. Nobody has ever told her to stop. She gets postcards. They are from all over the place, and they have not got her name on them, because they do not know it. They say thank you. They say, whoever you are, it opened, and I was very glad of the mint."
ORIGIN = {
    "maker": "four thousand goes at getting the corners right",
    "today": "if you are not sure then take it all out and start again",
    "needs": "a very tall round tower full of hanging parachutes like huge pale bells with scalloped edges and long lines gathered to a point under each, packing tables like spokes of a wheel with folded silk laid along them in pleats, neat packs with straps and buckles in rows on shelves, women in overalls bent over the tables, a wall of picture postcards, one parachute open at the top with a tiny man under it, a mouse with a pocket handkerchief for a parachute, peppermints, a telephone, and in the middle a kind round face with a spotted scarf tied at the front and her tongue between her teeth",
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


def doreen(w):
    """She has never been higher than the bus."""
    w.part = "doreen"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.32 * e, y - 0.06) < 0.13 for e in (-1, 1)):
                return None
            if any(math.hypot(x - 0.56 * e, y + 0.22) < 0.13 for e in (-1, 1)):
                return RUBY
        if d[1] > 0.44 - (0.8 if d @ FACE < 0.15 else 0) * 0.9:
            a = math.atan2(d[2], d[0])
            u, v = (a * 4.4) % 1.0 - 0.5, (d[1] * 6.5 + 0.5 * (int(a * 4.4 + 40) % 2)) % 1.0 - 0.5
            return W.BLUE if math.hypot(u, v) < 0.30 else RUBY       # spots
        return W.BLUE
    coat(w, skin_, 1500, 490)
    w.part = "knot of the scarf"
    b = W.unit(UP * 0.86 + FACE * 0.52) * 535
    ball(w, b, 48, UP, RUBY, 24, 16)
    for e in (-1, 1):
        w.rod([b + X * 40 * e, b + X * 110 * e + UP * 60, b + X * 160 * e + UP * 50], 78, 24, 46, RUBY, normal=FACE, taper=lambda t: 0.7 + 0.7 * t)
    w.part = "eye"
    for e in (-1, 1):                                                # looking down at what she is doing
        w.rod([spot(FACE, 0.32 * e + 0.15 * math.cos(g), 0.10 - 0.11 * math.sin(g), 524)[0] for g in np.linspace(0, math.pi, 9)], 32, 28, 34, JADE, normal=FACE)
        for j in range(4):
            g = math.pi * (0.2 + 0.2 * j); p = spot(FACE, 0.32 * e + 0.20 * math.cos(g), 0.08 - 0.17 * math.sin(g), 526)[0]; w.plate(p, FACE, W.unit(X * math.cos(g) - UP * math.sin(g)), (12, 14, 36), JADE)
        w.rod([spot(FACE, 0.18 * e, 0.29, 522)[0], spot(FACE, 0.32 * e, 0.33, 524)[0], spot(FACE, 0.47 * e, 0.28, 520)[0]], 24, 24, 36, GOLD, normal=FACE)
    w.part = "nose"
    ball(w, spot(FACE, 0, -0.14, 528)[0], 38, UP, RUBY, 20, 14)
    w.part = "tongue between her teeth"
    w.rod([spot(FACE, 0.44 * (t - 0.5), -0.40 - 0.05 * math.sin(math.pi * t), 520)[0] for t in np.linspace(0, 1, 9)], 28, 26, 32, RUBY, normal=FACE)
    p, m = spot(FACE, 0.13, -0.50, 526); w.plate(p, m, UP, (50, 26, 58), GOLD)


def chute(w, top, R, o, t, sway):
    """When somebody opens the door they breathe."""
    ax = W.unit(UP + sway * 0.12); u = W.unit(np.cross(ax, Z)); v = np.cross(ax, u)
    n = 14
    w.part = "parachute"
    for q in range(4):
        th = 0.24 + 0.36 * q
        r = R * math.sin(th); y = -R * 0.95 * (1 - math.cos(th))
        for k in range(n):
            g = math.tau * (k + 0.5) / n; d = u * math.cos(g) + v * math.sin(g)
            p = top + ax * y + d * r
            if np.linalg.norm(p) < 570 or np.linalg.norm(p) > 1090:
                continue
            w.plate(p, W.unit(ax * math.cos(th) + d * math.sin(th)), np.cross(ax, d), (R * 0.33, 9, math.tau * r / n * 0.90), t if k % 2 else W.BLUE)
    w.part = "line"
    foot = top - ax * R * 2.3
    for k in range(0, n, 2):
        g = math.tau * k / n; d = u * math.cos(g) + v * math.sin(g); a = top - ax * R * 0.72 + d * R * 0.98
        P = [a + (foot - a) * s_ for s_ in np.linspace(0.04, 0.92, 4)]; P = [p for p in P if 560 < np.linalg.norm(p) < 1090]
        if len(P) > 1:
            w.rod(P, 5, 5, 66, W.BLUE, normal=d)


def tower(w):
    m = 0
    for (n, r, y, R) in ((15, 830, 330, 150), (13, 740, 640, 140), (15, 880, -10, 128), (6, 430, 860, 112)):
        for k in range(n):
            a = math.pi / 2 + 0.52 + (math.tau - 1.04) * (k + 0.5) / n
            if n == 6:
                a = math.tau * k / 6 + 0.5
            m += 1
            chute(w, on_(a, y + 34 * math.sin(2.4 * k), r), R, None, (JADE, GOLD, W.BLUE, RUBY, JADE)[m % 5], on_(1.7 * k, 0, 1))


def bench(w):
    for i in range(9):
        a = math.pi / 2 + 0.60 + (math.tau - 1.2) * (i + 0.5) / 9
        d, s = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        w.part = "table"
        c = d * 700 - UP * 610
        for q in range(4):
            w.plate(d * (520 + 96 * q) - UP * 610, UP, d, (150, 17, 92), W.BLUE)
        for r_ in (560, 800):
            for e in (-1, 1):
                w.rod([d * r_ + s * 58 * e - UP * 622, d * r_ + s * 58 * e - UP * 700], 14, 14, 40, W.BLUE, normal=s)
        w.part = "folded silk"
        for q in range(11):
            w.plate(d * (520 + 31 * q) - UP * 590, W.unit(UP + d * (0.8 if q % 2 else -0.8)), s, (24, 7, 106 - 5 * q), (GOLD, JADE, RUBY)[i % 3] if q % 2 else W.BLUE)
        w.part = "packer"
        f = -s; c = d * 660 + s * 120 - UP * 690; person(w, c, UP, f, (JADE, RUBY)[i % 2], legs=GOLD, k=1.3, arms=((0.9, 0.3), (0.9, 0.3)))
        ball(w, c + UP * 176, 28, UP, RUBY if i % 2 == 0 else GOLD, 16, 10, skip=lambda q: q[1] < 0.1)
    w.part = "pack"
    for k in range(18):
        a = math.pi / 2 + 0.56 + (math.tau - 1.12) * (k + 0.5) / 18
        o, s = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1); c = on_(a, -330, 960)
        w.plate(c, o, UP, (96, 60, 130), (RUBY, JADE, GOLD)[k % 3])
        for e in (-1, 1):
            w.plate(c + s * 26 * e + o * 36, o, UP, (13, 9, 142), W.BLUE)
        w.plate(c + o * 38 + UP * 14, o, s, (26, 10, 26), GOLD if k % 3 != 2 else RUBY)
    w.part = "pack shelf"
    w.rod([on_(a, -412, 960) for a in np.linspace(math.pi / 2 + 0.54, math.pi / 2 + math.tau - 0.54, 48)], 110, 18, 104, W.BLUE, normal=UP)
    w.part = "peppermint"
    for i in range(7):
        c = np.array([-300 + 100 * i, -800.0 + 0.0008 * (100 * i - 300) ** 2, 560.0]); w.ring(c, W.unit(UP + Z * 0.7), 17, 13, 26, 7, W.BLUE if i % 2 else JADE)
    w.part = "mouse with a handkerchief"
    c = np.array([-330.0, 420.0, 700.0])
    for q in range(-1, 2):
        for r_ in range(-1, 2):
            w.plate(c + X * 46 * q + Z * 46 * r_ - UP * 9 * (q * q + r_ * r_), W.unit(UP + (X * q + Z * r_) * 0.35), X, (43, 8, 43), RUBY if (q + r_) % 2 else W.BLUE)
    for e in (-1, 1):
        for g in (-1, 1):
            w.rod([c + X * 62 * e + Z * 62 * g - UP * 24, c - UP * 130], 5, 5, 60, W.BLUE, normal=Z)
    w.rod([c - UP * 140, c - UP * 200], 38, 34, 32, GOLD, normal=Z); w.plate(c - UP * 128 + Z * 16, Z, UP, (24, 22, 24), GOLD); w.rod([c - UP * 204, c - UP * 260 + X * 20, c - UP * 290 - X * 10], 6, 6, 34, RUBY, normal=Z)
    for e in (-1, 1):
        w.ring(c - UP * 112 + X * 17 * e, Z, 12, 9, 9, 7, GOLD)


def build(w):
    doreen(w)
    bench(w)
    tower(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "doreen", "knot of the scarf", "eye", "nose", "tongue between her teeth", "parachute", "line", "table", "folded silk", "packer", "pack", "pack shelf", "peppermint", "mouse with a handkerchief")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bakes", "membrane": "Buildingsite", "cytoplasm": ("Pappus", "layers"), "sky": "Ifyouwouldntmind"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
