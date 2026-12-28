"""A workshop where they make church windows, on the day before it has to be ready."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "usedthecat"
SEED = 5084
NAME = "He Used the Cat for the Face"
DESCRIPTION = "It is a jigsaw, and somebody has to make all the pieces first. He draws it out on the table as big as it is going to be. Then there is the glass, and it comes in sheets, and it is red all the way through like a sweet. You run a wheel along it and give it a tap, and it breaks where you asked it to, or it does not. Then you lead it all up. There are eleven hundred bits in this one. There are two angels, a fish, and a sheep who came out better than anybody. It has taken a year and a half and the bishop is coming tomorrow at ten. And there was one hole left, at the top, in the middle, with a gold ring all round it. He had been putting it off. It is hard, a face. It has to look as if it knows something, and is not cross about it, and has got all the time in the world. He sat and looked at the drawing until it was dark. Then he looked at what was sitting on the drawing. The core is the saint. Everybody says that they feel much better when they have looked at it, and they do not know why. It is thinking about fish."
ORIGIN = {
    "maker": "a man with a lot of glass and one day left",
    "today": "if you have to do a face then use somebody who is not worried",
    "needs": "a high round workshop with nine tall pointed windows standing round the walls, each full of small bright pieces of glass in patterns with dark lines between them, roses at the top, a long table with a drawing on it, racks of coloured sheets standing on edge, a stove with a door, strips of lead in coils, a ladder on wheels with a man on it holding up a piece to the light, patches of colour lying on the floor, two angels, a fish, a very good sheep, and in the middle a great round face with a ring of gold rays, whiskers and pointed ears, all made out of glass",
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


def saint(w):
    """It is thinking about fish."""
    w.part = "saint"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(((x - 0.36 * e) / 0.17) ** 2 + ((y - 0.10) / 0.11) ** 2 < 1 for e in (-1, 1)):
                return None
            g, r = math.atan2(y, x), math.hypot(x, y)
            i = int((g % math.tau) / (math.tau / 12)); j = int(r * 3.4)
            if (r * 3.4) % 1 < 0.10 or ((g % math.tau) / (math.tau / 12)) % 1 < 0.055 / max(0.2, r):
                return None                                          # lead
            if (x / 0.30) ** 2 + ((y + 0.32) / 0.24) ** 2 < 1:
                return W.BLUE
            if y > 0.30:
                return RUBY if i % 2 else GOLD
            if any(math.hypot(x - 0.62 * e, y + 0.20) < 0.17 for e in (-1, 1)):
                return RUBY
            return GOLD if abs(x) > 0.66 and j % 2 else W.BLUE
        return JADE if int(6 * d[1] + 6) % 2 else W.BLUE
    coat(w, skin_, 1500, 490)
    w.part = "saint ear"
    for e in (-1, 1):
        o = X * 300 * e + UP * 400 + Z * 70
        for q in range(6):
            wd = 230 * (1 - q / 6.4)
            for j in range(3):
                w.plate(o + X * e * (10 * q) + UP * (30 + 46 * q) + X * (j - 1) * wd / 3, W.unit(Z + UP * 0.2), UP, (wd / 3 * 0.88, 22, 42), RUBY if j == 1 else GOLD)
    w.part = "halo"
    n = 28
    for k in range(n):
        g = math.tau * (k + 0.5) / n
        d = X * math.cos(g) + UP * math.sin(g)
        for q in range(4):
            R = 572 + 60 * q
            if k % 2 and q == 3:
                continue
            w.plate(d * R - Z * 90, Z, d, (math.tau * R / n * 0.84, 17, 54), GOLD if (k + q) % 2 else (RUBY if q == 2 else W.BLUE))
    w.part = "eye"                                                   # all the time in the world
    for e in (-1, 1):
        for s in (1, -1):
            w.rod([spot(FACE, 0.36 * e + 0.185 * math.cos(g), 0.10 + s * (0.115 if s > 0 else 0.10) * math.sin(g), 518)[0] for g in np.linspace(0, math.pi, 9)], 34, 30, 28, JADE, normal=FACE)
        p, m = spot(FACE, 0.36 * e, 0.10, 512)
        w.plate(p + m * 8, m, UP, (24, 24, 92), JADE)
        for s in (-1, 1):
            w.plate(p + W.unit(np.cross(UP, m)) * 40 * s, m, UP, (40, 14, 74), GOLD)
    w.part = "nose"
    for q in range(3):
        for k in range(3 - q):
            p, m = spot(FACE, (k - (2 - q) / 2) * 0.07, -0.14 - 0.055 * q, 530)
            w.plate(p, m, UP, (33, 30, 27), RUBY)
    for e in (-1, 1):
        w.rod([spot(FACE, 0.20 * e * t, -0.31 - 0.08 * math.sin(math.pi * t), 520)[0] for t in np.linspace(0, 1, 6)], 20, 22, 24, JADE, normal=FACE)
        for j in range(3):
            a = spot(FACE, 0.26 * e, -0.25 - 0.045 * j, 520)[0]
            w.rod([a, a + X * 150 * e + UP * (24 - 24 * j) + FACE * 60, a + X * 300 * e + UP * (20 - 52 * j) + FACE * 40], 10, 10, 56, W.BLUE, normal=FACE)


def lancet(w, a, i):
    """One year and a half of it."""
    o, v = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
    WD, Y0, Y1 = 230.0, -440.0, 330.0
    def half(y):
        if y < Y1:
            return WD / 2
        s = (y - Y1) / 270
        return WD / 2 * math.sqrt(max(0, 1 - s * s)) if s < 1 else 0
    w.part = "window"
    rows, cols = 19, 5
    for q in range(rows):
        y = Y0 + (Y1 + 250 - Y0) * (q + 0.5) / rows
        for k in range(cols):
            x = -WD / 2 + WD * (k + 0.5) / cols
            if abs(x) > half(y) - 8:
                continue
            R = min(930, math.sqrt(1080 ** 2 - y * y))
            m = q % 6
            kk = abs(k - 2)
            if i % 3 == 0:
                t = GOLD if (kk + m) % 6 == 2 or (kk - m) % 6 == 4 else RUBY if kk < 2 and 1 <= m <= 4 else W.BLUE
            elif i % 3 == 1:
                t = (JADE, W.BLUE, GOLD)[(q // 2 + kk) % 3]
            else:
                t = RUBY if (q + k) % 4 == 0 else JADE if (q - k) % 4 == 0 else W.BLUE
            w.plate(on_(a, y, R) + v * x, W.unit(o + 0.10 * math.sin(5 * q + 3 * k) * v), UP if (q + k) % 2 else W.unit(UP + 0.16 * v), (39, 11, 38), t)
    w.part = "stone"
    for e in (-1, 1):
        P = [on_(a, y, min(916, math.sqrt(1070 ** 2 - y * y))) + v * e * (half(y) + 20) for y in np.linspace(Y0 - 20, Y1 + 262, 15)]
        w.rod(P, 40, 44, 60, W.BLUE, normal=o)
        P = [on_(a, y, min(900, math.sqrt(1060 ** 2 - y * y))) + v * e * 126 for y in np.linspace(Y0 - 60, Y1 + 40, 8)]
    for j in range(3):
        w.plate(on_(a, Y0 - 40, 900) + v * (j - 1) * 96, UP, v, (100, 24, 88), W.BLUE)


def shop(w):
    A0, A1 = math.pi / 2 + 0.80, math.pi / 2 + math.tau - 0.80
    for i in range(11):
        lancet(w, A0 + (A1 - A0) * i / 10, i)
    w.part = "colour on the floor"
    for i in range(11):
        a = A0 + (A1 - A0) * i / 10
        for q in range(5):
            for k in range(3):
                c = on_(a, -640 - 22 * (4 - q), 830 - 74 * q) + on_(a + math.pi / 2, 0, 1) * (k - 1) * 52
                w.plate(c, UP, on_(a, 0, 1), (43, 9, 62), ((RUBY, GOLD, RUBY), (JADE, GOLD, JADE), (RUBY, JADE, RUBY))[i % 3][k] if (q + k) % 3 else W.BLUE)
    w.part = "rose"
    for i in range(6):
        a = A0 + (A1 - A0) * (i + 0.5) / 6
        c = on_(a, 760, 610); o = W.unit(-c); u = W.unit(np.cross(UP, o)); v = np.cross(o, u)
        w.ring(c, o, 128, 28, 26, 20, W.BLUE); w.ring(c, o, 26, 26, 22, 7, GOLD)
        for k in range(8):
            g = math.tau * k / 8
            d = u * math.cos(g) + v * math.sin(g)
            w.plate(c + d * 76, o, d, (48, 11, 62), (RUBY, JADE)[k % 2])
    w.part = "sheet"                                                 # red all the way through
    for i in range(16):
        c = np.array([-840.0 + 8 * (i % 2), -430.0, -90.0 + 34 * i])
        if np.linalg.norm(c) > 1090:
            continue
        w.plate(c + UP * 30 * (i % 3), Z, UP, (210, 9, 230), (RUBY, GOLD, JADE, W.BLUE)[i % 4])
    w.part = "table"
    c = np.array([330.0, -560.0, 600.0]); n = W.unit(np.array([-0.05, 0.9, 0.35])); u = X; v = W.unit(np.cross(u, n))
    for i in range(6):
        for j in range(3):
            w.plate(c + u * (i - 2.5) * 88 + v * (j - 1) * 88, n, u, (82, 16, 82), W.BLUE)
    for k in range(18):
        g = math.tau * k / 18
        w.plate(c + n * 16 + u * 84 * math.cos(g) + v * 84 * math.sin(g), n, -u * math.sin(g) + v * math.cos(g), (10, 9, 25), JADE)
    for e in (-1, 1):
        w.rod([c + u * 230 * e - n * 20, c + u * 230 * e - UP * 200], 30, 30, 52, GOLD, normal=Z)
    w.part = "ladder"
    b = np.array([-520.0, -600.0, 560.0]); t = np.array([-620.0, 330.0, 420.0]); s = W.unit(np.cross(t - b, Z))
    for e in (-1, 1):
        w.rod([b + s * 44 * e, t + s * 44 * e], 17, 17, 66, GOLD, normal=Z)
    for q in range(15):
        w.plate(b + (t - b) * (q + 0.5) / 15, Z, s, (16, 15, 76), GOLD)
    m = b + (t - b) * 0.62 + Z * 34
    person(w, m, UP, W.unit(np.array([0.5, 0, -0.5])), JADE, legs=RUBY, k=1.9, arms=((1.5, 1.4), (1.2, 0.4)))
    w.plate(m + UP * 300 + X * 60, Z, W.unit(UP + X * 0.3), (62, 11, 80), RUBY)
    w.part = "sheep"                                                 # came out better than anybody
    c = np.array([-330.0, -600.0, 700.0])
    ball(w, c, 82, UP, W.BLUE, 34, 17, tall=0.75)
    ball(w, c + X * 96 + UP * 40, 34, UP, JADE, 20, 12)
    for x in (-44, 44):
        for z in (-28, 28):
            w.rod([c + np.array([x, -62.0, z]), c + np.array([x, -132.0, z])], 18, 18, 34, JADE, normal=Z)
    w.part = "lead"
    P = [np.array([720.0 + (40 + 7 * s) * math.cos(1.3 * s), -520.0 + 8 * s, 300.0 + (40 + 7 * s) * math.sin(1.3 * s)]) for s in np.linspace(0, 11, 44)]
    w.rod(P, 17, 15, 40, W.BLUE, normal=UP)


def build(w):
    saint(w)
    shop(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "saint", "saint ear", "halo", "eye", "nose", "window", "stone", "colour on the floor", "rose", "sheet", "table", "ladder", "sheep", "lead")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Thereismoreofhim", "cytoplasm": ("Splinter", "rays"), "sky": "Beingreasonable"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
