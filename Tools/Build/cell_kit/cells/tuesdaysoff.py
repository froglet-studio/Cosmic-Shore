"""A coal mine, on a Tuesday, and nobody has got anything to listen to."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "tuesdaysoff"
SEED = 5003
NAME = "The Canary Has Tuesdays Off"
DESCRIPTION = "She goes down with them in the morning in a cage with a brass ring on the top. She is the smallest person in the mine and she has got the most important job in it, which is to sing. If she is singing then everything is all right. If she stops singing then everybody has got a minute and a half. She knows this. She has never once stopped without a reason. She has got a special house, with glass in it and a small bottle of air on the top, in case, and four big men who would get her into it before they had a thought for themselves. It says so in the rules. They made her a swing. On Tuesdays she does not come. She has a bath in a saucer and sits in the sun. So on Tuesdays it is Mr. Evans who has to do it. He has got a nice voice, but he only knows the one, and it has nine verses, and it is sad. Nobody has ever wished so hard for a Wednesday. The core is the canary. She has come down after all. She had left her seed behind. But she has heard the third verse now, and she is thinking of having a word."
ORIGIN = {
    "maker": "some men who could not smell it",
    "today": "if she stops then so do you",
    "needs": "coal seams in level black bands with bright ones between them all round a low round working, wooden props with cross beams going away on both sides, men on their knees with picks who have all stopped to look up, one big man singing with his arms out and his mouth wide open, notes coming out of him and going round the walls, small coal wagons on rails, a pony with a feather, lamps, a special small house of glass with a bottle on the top, a swing, a saucer, a sandwich, and in the middle a round yellow bird with her beak open and one eyebrow up",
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


def canary(w):
    """She is thinking of having a word."""
    w.part = "down"
    m = 30
    for i in range(m):                                               # feathers, one row over the next
        la = 1.50 - 3.0 * (i + 0.5) / m
        n = max(6, int(math.tau * math.cos(la) * 492 / 60))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            x, y = d @ X, d[1]
            if d @ FACE > 0:
                if any(math.hypot(x - 0.36 * e, y - 0.26) < 0.14 for e in (-1, 1)):
                    continue
                if math.hypot(x / 0.24, (y - 0.02) / 0.20) < 1:
                    continue
            t = W.BLUE if y < -0.45 and d @ FACE > 0.1 else GOLD
            down = UP - d * d[1]
            w.plate(d * 492, W.unit(d - W.unit(down) * 0.22), down, (55, 14, 48), t)
    w.part = "beak"
    p, n = spot(FACE, 0, 0.04, 470)
    for e, L in ((1, 190), (-1, 150)):
        for q in range(5):
            R = 1 - q / 5.4
            c = p + FACE * (30 + L * q / 5) + UP * e * (34 + 9 * q)
            w.plate(c, W.unit(UP * e + FACE * 0.22), FACE, (190 * R, 34 * R + 10, L / 5 * 0.92), RUBY)
    w.part = "tongue"
    w.plate(p + FACE * 76, UP, FACE, (62, 13, 100), JADE)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.36 * e, 0.26, [(76, 20, JADE), (52, 18, W.BLUE), (28, 17, RUBY)], 508)
        P = [spot(FACE, (0.22 + 0.30 * t) * e, 0.44 + (0.12 if e < 0 else 0.0) + 0.07 * math.sin(math.pi * t), 520)[0] for t in np.linspace(0, 1, 6)]
        w.rod(P, 30, 24, 34, RUBY, normal=FACE)                      # one of them is up
    w.part = "crest"
    for q in range(5):
        g = -0.5 + 0.25 * q
        b = UP * 510 + X * 60 * g
        w.rod([b, b + UP * 70 + X * 70 * g, b + UP * 110 + X * 170 * g], 30, 14, 44, GOLD if q % 2 else RUBY, normal=FACE, taper=lambda t: 1.2 - 0.8 * t)
    w.part = "wing"
    for e in (-1, 1):
        for q in range(5):
            P = [on_(math.pi / 2 - e * (1.30 + 0.16 * q + 0.35 * t), 120 - 330 * t - 14 * q, 508 + 46 * math.sin(math.pi * t) - 210 * max(0, t - 0.55)) for t in np.linspace(0, 1, 8)]
            w.rod(P, 58, 18, 52, W.BLUE if q % 2 else GOLD, normal=lambda v: W.unit(np.array([v[0], 0, v[2]])), taper=lambda t: 1.15 - 0.6 * t)
    w.part = "foot"
    for e in (-1, 1):
        b = np.array([110.0 * e, -500.0, 60.0])
        w.rod([b, b - UP * 70], 24, 24, 34, RUBY, normal=Z)
        for g in (-0.5, 0, 0.5):
            w.rod([b - UP * 78, b - UP * 84 + on_(math.pi / 2 + g, 0, 100)], 20, 18, 34, RUBY, normal=UP)


def coal(w):
    w.part = "seam"
    rows = 21
    for q in range(rows):
        la = -0.98 + 1.98 * (q + 0.5) / rows
        n = int(math.tau * math.cos(la) * 1146 / 96)
        j = q % 5
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n
            d = at(la + 0.03 * math.sin(3 * a), a)
            if d @ Z > 0.80:
                continue
            bright = j == 2
            R = 1146 - (0 if bright else 26 * abs(math.sin(7 * a + q)))
            w.plate(d * R, d, UP - d * d[1], (96, 30 if bright else 44, math.tau * math.cos(la) * 1146 / n * 0.9), (JADE if q % 2 else RUBY) if bright else W.BLUE)
    w.part = "prop"
    for i in range(19):
        a = math.tau * (i + 0.5) / 19
        if math.sin(a) > 0.80:
            continue
        o, s = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        for e in (-1, 1):
            w.rod([on_(a, -500, 940) + s * 104 * e, on_(a, 350, 960) + s * 96 * e], 42, 42, 60, GOLD if e > 0 else W.BLUE, normal=o)
        w.rod([on_(a, 396, 950) - s * 146, on_(a, 396, 950) + s * 146], 46, 50, 56, GOLD, normal=UP)


def note(w, c, o, k, t, two=False):
    s = W.unit(np.cross(UP, o))
    w.ring(c, o, 20 * k, 16 * k, 17 * k, 8, t)
    w.rod([c + s * 20 * k + UP * 8 * k, c + s * 20 * k + UP * 92 * k], 10 * k, 10 * k, 28 * k, t, normal=o)
    if two:
        b = c + s * 72 * k + UP * 12 * k
        w.ring(b, o, 20 * k, 16 * k, 17 * k, 8, t)
        w.rod([b + s * 20 * k + UP * 8 * k, b + s * 20 * k + UP * 80 * k], 10 * k, 10 * k, 28 * k, t, normal=o)
        w.rod([c + s * 20 * k + UP * 100 * k, b + s * 20 * k + UP * 92 * k], 10 * k, 22 * k, 28 * k, t, normal=o)
    else:
        w.rod([c + s * 24 * k + UP * 90 * k, c + s * 52 * k + UP * 62 * k], 12 * k, 14 * k, 22 * k, t, normal=o)


def singing(w):
    w.part = "evans"
    c = np.array([-540.0, -640.0, 520.0])
    g = W.unit(np.array([0.45, 0, 0.9]))
    person(w, c, UP, g, RUBY, legs=JADE, k=3.0, arms=((1.75, 0.1), (1.9, 0.1)))
    w.ring(c + UP * 236 + g * 46, g, 26, 22, 14, 9, GOLD)
    w.ring(c + UP * 290, UP, 52, 24, 20, 12, JADE)
    w.part = "note"                                                  # nine verses
    for i in range(34):
        a = 2.45 + 4.75 * i / 33
        y = 60 + 210 * math.sin(2.0 * a) + 40 * math.sin(7 * i)
        note(w, on_(a, y, 790), on_(a, 0, 1), 1.05 + 0.3 * math.sin(2.1 * i), (GOLD, RUBY, JADE)[i % 3], two=i % 3 == 0)
    w.part = "miner"
    for i in range(9):
        a = 2.72 + 0.50 * i
        c = on_(a, -520, 800)
        g = W.unit(-on_(a, 0, 1) + on_(a + math.pi / 2, 0, 0.4 * math.sin(2 * i)))
        person(w, c, UP, g, (JADE, W.BLUE)[i % 2], legs=RUBY, k=1.7, arms=((0.4, 0.2), (0.3, 0.2)))
        w.plate(c + UP * 160 + g * 24, g, UP, (15, 13, 15), GOLD)
        w.rod([c + on_(a, 0, 34) - UP * 2, c + on_(a, 0, 44) + UP * 130], 11, 11, 40, GOLD, normal=g)
        w.rod([c + on_(a + 0.09, 128, 0) + on_(a, 0, 44) - on_(a + math.pi / 2, 0, 46), c + on_(a, 138, 48), c + on_(a, 128, 44) + on_(a + math.pi / 2, 0, 46)], 13, 12, 32, W.BLUE, normal=UP)


def things(w):
    w.part = "rail"
    for r in (610, 680):
        for k in range(64):
            a = math.tau * k / 64
            w.plate(on_(a, -596, r), UP, on_(a, 0, 1), (13, 18, math.tau * r / 64 * 0.94), W.BLUE)
    for k in range(48):
        w.plate(on_(math.tau * k / 48, -616, 645), UP, on_(math.tau * k / 48, 0, 1), (150, 14, 30), RUBY if k % 6 == 0 else W.BLUE)
    w.part = "wagon"
    for i in range(7):
        a = 3.0 + 0.215 * i
        o, s = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        c = on_(a, -540, 645)
        for e in (-1, 1):
            w.plate(c + o * 48 * e + UP * 12, W.unit(o * e - UP * 0.25), s, (62, 13, 112), JADE)
            w.plate(c + s * 58 * e + UP * 12, W.unit(s * e - UP * 0.25), o, (62, 13, 84), JADE)
            for z in (-1, 1):
                w.ring(c + o * 36 * e + s * 34 * z - UP * 30, o, 15, 10, 9, 8, GOLD)
        for q in range(6):
            w.plate(c + o * (-26 + 26 * (q % 3)) + s * (-20 + 42 * (q // 3)) + UP * (48 + 8 * (q % 2)), W.unit(UP + o * 0.4 * math.sin(3 * q)), W.unit(s + o * math.sin(q)), (27, 27, 30), W.BLUE)
    w.part = "house"                                                 # with a bottle on the top
    c = np.array([500.0, -640.0, 560.0])
    for q in range(5):
        for e in (-1, 1):
            for h in (-1, 1):
                w.plate(c + np.array([66.0 * e, 24 + 44 * q, 50.0 * h]), Z, UP, (15, 15, 41), GOLD)
    for y in (0, 226):
        w.plate(c + UP * y, UP, X, (126, 18, 160), RUBY)
    w.rod([c + UP * 262 - X * 70, c + UP * 262 + X * 70], 46, 46, 34, JADE, normal=UP)
    w.rod([c + UP * 262 + X * 74, c + UP * 262 + X * 104], 18, 18, 28, GOLD, normal=UP)
    for e in (-1, 1):                                                # they made her a swing
        w.rod([c + UP * 212 + X * 28 * e, c + UP * 104 + X * 28 * e], 7, 7, 34, W.BLUE, normal=Z)
    w.rod([c + UP * 98 - X * 38, c + UP * 98 + X * 38], 12, 12, 34, RUBY, normal=UP)
    w.part = "saucer"
    b = np.array([240.0, -700.0, 720.0])
    for R, t in ((30, JADE), (58, W.BLUE), (80, JADE)):
        w.ring(b + UP * R * 0.25, W.unit(UP), R, 12, 24, max(7, int(math.tau * R / 34)), t)
    w.part = "pony"
    p, f, u, s = loose(np.array([-150.0, -600.0, -670.0]), UP, W.unit(np.array([-1.0, 0, 0.1])))
    w.rod([p(-90, 110), p(0, 104), p(80, 112)], 84, 76, 50, RUBY, normal=u)
    w.rod([p(86, 130), p(128, 212)], 50, 44, 44, RUBY, normal=s)
    w.rod([p(134, 216), p(206, 172)], 44, 40, 40, RUBY, normal=s, taper=lambda t: 1.15 - 0.3 * t)
    w.rod([p(128, 240), p(122, 330)], 16, 12, 34, GOLD, normal=s)
    for e in (-1, 1):
        for x in (-72, 66):
            w.rod([p(x, 66, 28 * e), p(x, 4, 28 * e)], 24, 24, 34, RUBY, normal=f)


def build(w):
    canary(w)
    singing(w)
    things(w)
    coal(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "down", "beak", "tongue", "eye", "crest", "wing", "foot", "seam", "prop", "evans", "note", "miner", "rail", "wagon", "house", "saucer", "pony")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bud", "membrane": "Birdcages", "cytoplasm": ("Procession", "whorl"), "sky": "Millchimneys"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Isopod", "element": "Charge", "count": 2},
    {"species": "Swallow", "element": "Space", "count": 4},
]
HIVES = []
