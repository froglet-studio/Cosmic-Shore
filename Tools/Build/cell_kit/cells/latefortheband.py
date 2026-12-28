"""The ballroom of a very big ship, which is two miles down now."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "latefortheband"
SEED = 4951
NAME = "The Band Is Still on at Eleven"
DESCRIPTION = "Everybody got off. It is important to say that first. There were boats enough and it was a flat calm, and the only thing that went down with her was the ballroom. It has been down there for ninety years. It is not in bad order. The chandeliers are all still up, and there is something growing on them that is not glass. The stair goes up round both sides to a door, and out of the door there is only the dark, and sometimes a very long face. An eel has the piano. He is not musical, but he likes to be in it. There are forty tables laid for dinner. The spoons are straight. About once a week a big slow fish comes in at one of the round windows and goes all the way round the floor, in time, or what would be in time, and out at another one. The core is the glass ball that hung in the middle, all little mirrors. There is nothing to light it. But the jellyfish have found out that it goes round."
ORIGIN = {
    "maker": "a floor that was too good to be left behind",
    "today": "if it goes round then follow it",
    "needs": "a round ballroom with tall windows and round ones, two curved stairs meeting at a door, chandeliers hanging with coral growing on the arms, tables with cloths and plates, chairs floating a little, a grand piano with an eel coming out of it, music stands with a trumpet and a drum and a double bass, a very long fish swimming slowly round the room, jellyfish with lights in them, weed coming in at the windows, sand on one side, and in the middle a great ball of small mirrors turning on a chain",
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


def mirror(w):
    """The jellyfish have found out that it goes round."""
    w.part = "mirror"
    m = 27
    for i in range(m):
        la = -math.pi / 2 + math.pi * (i + 0.5) / m
        n = max(5, int(math.tau * math.cos(la) * 492 / 62))
        for k in range(n):
            a = math.tau * k / n
            d = at(la, a)
            v = math.sin(3 * a + 5 * la) + math.sin(5 * a - 3 * la + 1)
            t = GOLD if v > 1.35 else RUBY if v < -1.45 else JADE if abs(v) < 0.12 else W.BLUE
            w.plate(d * 492, d, UP - d * d[1], (54, 16, 51), t)
    w.part = "chain"
    for q in range(12):
        c = UP * (545 + 42 * q)
        w.ring(c, X if q % 2 else Z, 26, 13, 11, 9, GOLD)
    w.part = "ray"                                                   # what light there is
    for i in range(30):
        d = at(0.75 * math.sin(1.9 * i), 2.399 * i)
        if d @ Z > 0.66:
            continue
        w.rod([d * 575, d * 700], 13, 9, 38, (GOLD, JADE, RUBY)[i % 3], normal=UP)


def lights(w):
    w.part = "chandelier"
    for i in range(9):
        a = 2.75 + 0.52 * i if i < 8 else 1.57
        r, y = (720, 560) if i < 8 else (560, 800)
        if i == 8:
            continue
        c = on_(a, y, r)
        w.rod([c, c + UP * 230], 11, 11, 44, GOLD, normal=X)
        for q, (R, h) in enumerate(((112, 0), (78, 50), (44, 96))):
            w.ring(c + UP * h, UP, R, 16, 15, int(math.tau * R / 34), GOLD)
            n = (12, 8, 5)[q]
            for k in range(n):
                g = math.tau * k / n
                b = c + UP * h + on_(g, 0, R)
                if (k + i) % 3:
                    w.plate(b - UP * 34, on_(g, 0, 1), UP, (13, 13, 42), W.BLUE)
                else:                                                # not glass
                    for e in range(3):
                        w.rod([b + UP * 14, b + UP * 44 + on_(g + 1.4 * (e - 1), 0, 20), b + UP * 78 + on_(g + 1.7 * (e - 1), 0, 38)], 15, 13, 27, RUBY if i % 2 else JADE, normal=UP + X * 0.1, taper=lambda t: 1.2 - 0.5 * t)


def hall(w):
    w.part = "window"
    for i in range(17):
        a = math.tau * (i + 0.5) / 17
        if math.sin(a) > 0.84:
            continue
        o, s = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        for q in range(9):
            for e in (-1, 1):
                w.plate(on_(a, -260 + 52 * q, 1020) + s * 104 * e, o, UP, (26, 30, 49), GOLD if q % 4 == 0 else W.BLUE)
        for k in range(9):
            g = math.pi * k / 8
            w.plate(on_(a, 206 + 106 * math.sin(g), 1020) + s * 104 * math.cos(g), o, s * math.sin(g) - UP * math.cos(g), (26, 30, 36), GOLD)
        for q in range(3):
            w.plate(on_(a, -130 + 130 * q, 1032), o, s, (13, 12, 170), W.BLUE)
        w.ring(on_(a, 440, 960), W.unit(on_(a, 440, 960)), 62, 28, 20, 13, RUBY if i % 2 else JADE)
        for k in range(3):                                           # weed coming in
            b = on_(a, -250, 990) + s * (k - 1) * 50
            P = [b + UP * 72 * j + s * 22 * math.sin(1.1 * j + i + k) - o * 9 * j for j in range(5 - k % 2)]
            w.rod(P, 27, 8, 46, JADE, normal=o, taper=lambda t: 1.1 - 0.7 * t)
    w.part = "stair"
    for e in (-1, 1):
        for q in range(22):
            a = -math.pi / 2 + e * (1.42 - 0.056 * q)
            y = -560 + 27 * q
            w.plate(on_(a, y, 800), UP, on_(a, 0, 1), (43, 22, 168), RUBY if q % 2 else W.BLUE)
            if q % 2 == 0:
                w.rod([on_(a, y + 18, 716), on_(a, y + 88, 716)], 12, 12, 34, GOLD, normal=on_(a, 0, 1))
        w.rod([on_(-math.pi / 2 + e * (1.42 - 0.056 * q), -460 + 27 * q, 716) for q in np.linspace(0, 21, 14)], 19, 15, 46, GOLD, normal=UP)
    w.part = "wall"
    def hole(d):
        a = math.atan2(d[2], d[0]) % math.tau
        x = ((a / math.tau * 17) % 1 - 0.5) * math.tau / 17 * math.cos(math.asin(d[1]))
        return (abs(x) < 0.088 and -0.24 < d[1] < 0.27) or math.hypot(x, d[1] - 0.415) < 0.055
    courses(w, lambda d, i, k: RUBY if i % 7 == 3 else W.BLUE, lo=-0.62, hi=1.05, base=1140, tall=86, wide=92, hole=hole)


def dinner(w):
    w.part = "table"
    spots = [(-470, 620), (-300, 760), (450, 640), (300, 790), (720, 260), (-730, 230), (700, -160), (-700, -160), (520, -480), (-520, -480), (0, -650)]
    for i, (x, z) in enumerate(spots):
        c = np.array([float(x), -640.0, float(z)])
        for q, R in enumerate((24, 58)):
            w.ring(c, UP, R, 13, 32, max(6, int(math.tau * R / 40)), W.BLUE)
        w.ring(c - UP * 30, UP, 78, 52, 10, 13, GOLD if i % 2 else JADE)
        for k in range(5):
            w.ring(c + UP * 16 + on_(math.tau * k / 5, 0, 46), UP, 13, 8, 8, 7, RUBY)
        for k in range(3):
            g = math.tau * k / 3 + i
            p, f, u, s = loose(c + on_(g, 20 + 26 * abs(math.sin(3 * k + i)), 136), W.unit(UP + on_(2 * i + k, 0, 0.35)), -on_(g, 0, 1))
            w.plate(p(0, 0), u, f, (46, 13, 46), RUBY)
            w.plate(p(-26, 40), f, u, (46, 11, 60), RUBY)
            for e in (-1, 1):
                for x_ in (-18, 18):
                    w.plate(p(x_, -30, 18 * e), f, u, (9, 9, 40), RUBY)


def band(w):
    w.part = "piano"
    p, f, u, s = loose(np.array([560.0, -560.0, 420.0]), UP, W.unit(np.array([-0.7, 0, 0.7])))
    for q in range(8):
        W_ = 190 - 4.0 * q * q * 0.6
        w.plate(p(-130 + 36 * q, 90, (190 - W_) / 2), u, s, (33, 46, W_), JADE)
    for q in range(8):
        W_ = 190 - 2.4 * q * q
        w.plate(p(-130 + 36 * q, 210 - 0, -96 + (190 - W_) / 2 * 0), W.unit(s + u * 0.5), f, (120, 11, 33), JADE)
    for q in range(12):
        w.plate(p(-172, 88, -84 + 15 * q), u, f, (12, 14, 50), RUBY if q % 3 == 1 else W.BLUE)
    for x, z in ((-120, -76), (-120, 76), (110, -50)):
        w.rod([p(x, 64, z), p(x, -30, z)], 22, 22, 42, GOLD, normal=f)
    w.part = "eel"
    P = [p(60, 120, 20), p(40, 190, 10), p(-30, 236, 40), p(-110, 214, 60), p(-150, 170, 20), p(-210, 190, -30), p(-268, 236, -20)]
    w.rod(P, 44, 40, 40, GOLD, normal=s + u * 0.2)
    ball(w, p(-300, 248, -14), 34, u, GOLD, 19, 9)
    for e in (-1, 1):
        w.plate(p(-318, 266, -14 + 24 * e), W.unit(-f + s * e), u, (13, 10, 13), W.BLUE)
    w.part = "fish"                                                  # all the way round the floor, in time
    A = np.linspace(2.35, 5.15, 44)
    F = lambda a: on_(a, 40 + 70 * math.sin(2.2 * a), 830 + 30 * math.sin(5 * a))
    w.rod([F(a) for a in A], 84, 30, 58, RUBY, normal=lambda q: W.unit(np.array([q[0], 0, q[2]])), taper=lambda t: 0.35 + 0.75 * math.sin(math.pi * min(1, 0.12 + 0.75 * t)))
    for k, a in enumerate(A[3:-4]):
        for e in (-1, 1):
            h = 60 * math.sin(math.pi * (0.1 + 0.8 * k / len(A)))
            w.plate(F(a) + UP * (44 + h * 0.45) * e, on_(a, 0, 1), W.unit(UP * e + on_(a + math.pi / 2, 0, -0.5)), (17, 8, 42), GOLD)
    c = F(5.20)
    ball(w, c, 50, UP, RUBY, 24, 13)
    for e in (-1, 1):
        w.ring(c + on_(5.20, 16, 40 * e), on_(5.20, 0, e), 19, 12, 10, 8, GOLD)
    w.part = "jelly"
    for i in range(12):
        a = 2.5 + 0.40 * i
        c = on_(a, 270 + 80 * math.sin(2.4 * i), 640)
        t = JADE if i % 2 else W.BLUE
        for q, (R, h) in enumerate(((46, 0), (40, 24), (22, 44))):
            w.ring(c + UP * h, UP, R, 21, 13, max(6, int(math.tau * R / 30)), t)
        ball(w, c + UP * 14, 15, UP, GOLD, 13, 8)
        for k in range(5):
            b = c + on_(math.tau * k / 5, -12, 32)
            w.rod([b, b - UP * 50 + X * 12 * math.sin(k + i), b - UP * (96 + 16 * (k % 2)) - X * 10 * math.sin(k + i)], 10, 8, 32, t, normal=Z)


def build(w):
    mirror(w)
    band(w)
    dinner(w)
    lights(w)
    hall(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "mirror", "chain", "ray", "chandelier", "window", "stair", "wall", "table", "piano", "eel", "fish", "jelly")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Chandeliers", "cytoplasm": ("Thereshe", "whorl"), "sky": "Mostofhim"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "CaveFish", "element": "Mass", "count": 4},
    {"species": "Isopod", "element": "Time", "count": 2},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Firefly", "element": "Space", "count": 4},
]
HIVES = []
