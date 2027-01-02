"""A hole in the middle of a city, on the day that somebody said stop."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, seen, line

KEY = "puttinginalift"
SEED = 4973
NAME = "They Were Only Putting In a Lift"
DESCRIPTION = "It was going to be a lift. It was for people with prams. They dug down as far as somebody's cellar, and there were some clay pipes in it, and a wig. That was a morning gone. Under the wig there was a plague, and a gentleman with a hat on. Under him there was a ship. Nobody knows what a ship was doing there. The street was the river then. Under the ship there was a floor, and it had a picture of a dog on it, in little stones, and it said look out for the dog. The man with the digger got out and had his lunch. They have got a lady with a small brush now, and there are forty of her. Under the dog there was a mammoth. She is very cross about the ship. That was seven years ago, and the lift is the wrong size, and the prams have all grown up and got jobs. The core is the dog. He has been told to look after the floor and nobody has told him to stop. He has seen the brush. He would like it a bit to the left."
ORIGIN = {
    "maker": "two thousand years of people dropping things",
    "today": "if it is old then it goes in a tray",
    "needs": "a deep round pit with every layer a different band, street and trams and lamps at the top, then cellars with pipes and bottles, then bones lying in rows with one in a hat, then the ribs of a wooden ship right round, then roman columns and a floor of small stones, then the tusks and skull of a mammoth at the bottom, ladders and planks between them all, people with brushes on their knees, trays, strings in squares, buckets going up on a rope, a yellow digger with nobody in it, a sign, and in the middle the face of a dog made out of small square stones, with its tongue out",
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


def dog(w):
    """He would like it a bit to the left."""
    w.part = "dog"
    n = 0
    m = 34
    s = W.unit(np.cross(UP, FACE))
    for i in range(m):
        la = -math.pi / 2 + math.pi * (i + 0.5) / m
        k_ = max(5, int(math.tau * math.cos(la) * 490 / 49))
        for k in range(k_):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / k_)
            x, y = d @ X, d[1]
            t = W.BLUE
            if d @ FACE > 0.05:
                if abs(x) < 0.17 - 0.12 * max(0, y) or math.hypot(x / 0.44, (y + 0.32) / 0.27) < 1:
                    t = W.BLUE                                       # his blaze, and his chops
                elif y > -0.40 and abs(x) < 0.80:
                    t = RUBY
                if math.hypot(x / 0.16, (y + 0.58) / 0.17) < 1:
                    t = JADE                                         # tongue
                if math.hypot(x / 0.17, (y + 0.13) / 0.11) < 1:
                    t = GOLD
            elif abs(y) < 0.07:
                t = GOLD if k % 2 else RUBY                          # a border all round
            elif 0.14 < abs(y) < 0.22:
                t = JADE
            if d @ FACE > 0 and any(math.hypot(x - 0.37 * e, y - 0.20) < 0.14 for e in (-1, 1)):
                continue
            w.plate(d * 490, d, UP - d * d[1], (42, 18, 40), t)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.37 * e, 0.20, [(74, 18, GOLD), (50, 17, W.BLUE), (26, 16, JADE)], 506)
    w.part = "ear"
    for e in (-1, 1):
        for q in range(5):
            P = [spot(FACE, (0.50 + 0.055 * q + 0.24 * math.sin(2.2 * t)) * e, 0.66 - 0.04 * q - (0.72 + 0.03 * q) * t, 522 + 40 * math.sin(math.pi * t))[0] for t in np.linspace(0, 1, 9)]
            w.rod(P, 39, 20, 47, GOLD if q in (0, 4) else RUBY, normal=FACE)
    w.part = "tongue"
    P = [spot(FACE, 0.16 * t, -0.50 - 0.52 * t, 524 + 70 * math.sin(1.9 * t))[0] for t in np.linspace(0, 1, 8)]
    w.rod(P, 104, 26, 40, JADE, normal=FACE, taper=lambda t: 0.85 + 0.35 * math.sin(math.pi * t))


def rr(y, R=1095):
    return math.sqrt(max(1, R ** 2 - y * y))


def band(w, y0, y1, rows, t, t2, m, gap=None):
    for q in range(rows):
        y = y0 + (y1 - y0) * (q + 0.5) / rows
        r = rr(y, 1144)
        n = int(math.tau * r / m)
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n
            if math.sin(a) * r > 0.80 * 1144 or gap and gap(a, y):
                continue
            c = on_(a, y + 7 * math.sin(3 * a + q), r)
            w.plate(c, W.unit(c), on_(a + math.pi / 2, 0, 1), (max(20, (y1 - y0) / rows * 0.9), 26, math.tau * r / n * 0.9), t2 if (k * 7 + q * 3) % 11 == 0 else t)


def layers(w):
    w.part = "layer"
    for y0, y1, rows, t, t2 in ((560, 640, 1, RUBY, RUBY), (330, 560, 3, W.BLUE, W.BLUE), (290, 330, 1, JADE, JADE), (90, 290, 3, W.BLUE, W.BLUE), (50, 90, 1, GOLD, GOLD), (-190, 50, 3, W.BLUE, W.BLUE), (-230, -190, 1, JADE, JADE), (-450, -230, 3, W.BLUE, W.BLUE), (-490, -450, 1, RUBY, RUBY), (-800, -490, 4, W.BLUE, W.BLUE)):
        band(w, y0, y1, rows, t, t2, 92)


def street(w):
    w.part = "street"
    for i in range(24):
        a = math.tau * i / 24
        if math.sin(a) > 0.90:
            continue
        o, s = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        H = 3 + (i * 5) % 4
        c = on_(a, 660, 760)
        for q in range(H):
            p = c + UP * (24 + 46 * q)
            if np.linalg.norm(p) > 1090:
                break
            for x in (-1, 0, 1):
                w.plate(p + s * 52 * x, o, UP, (43, 40, 48), (GOLD if (q + x + i) % 3 == 0 else W.BLUE))
        for q in range(2):
            w.plate(on_(a, 640, 700 - 70 * q), UP, o, (150, 17, 64), JADE if q else W.BLUE)
    w.part = "digger"                                                # with nobody in it
    p, f, u, s = loose(on_(2.55, 662, 640), UP, W.unit(np.array([0.8, 0, 0.3])))
    for e in (-1, 1):
        w.plate(p(0, 18, 44 * e), u, f, (30, 34, 150), RUBY)
    w.plate(p(-10, 62), u, f, (104, 46, 104), GOLD)
    w.plate(p(-26, 116), u, f, (70, 56, 62), GOLD)
    w.rod([p(40, 80), p(110, 170), p(196, 150)], 30, 26, 46, GOLD, normal=s)
    w.rod([p(196, 150), p(232, 70), p(216, -10)], 26, 24, 42, GOLD, normal=s)
    w.plate(p(200, -44), f, s, (70, 34, 50), RUBY)


def finds(w):
    w.part = "bottle"                                                # cellars
    for i in range(30):
        a = 0.14 + math.tau * i / 30
        if math.sin(a) > 0.74:
            continue
        c = on_(a, 342, rr(400, 1040))
        t = (JADE, RUBY, GOLD)[i % 3]
        for q, R in enumerate((20, 21, 19, 10)):
            w.ring(c + UP * (16 + 27 * q), UP, R, 24, 11, 7, t)
        if i % 3 == 0:
            for k in range(7):
                g = math.pi * k / 6
                w.plate(on_(a + 0.10, 352 + 96 * math.sin(g), rr(400, 1050)) + on_(a + math.pi / 2, 0, 74 * math.cos(g)), on_(a, 0, 1), UP * math.cos(g) + on_(a, 0, 0.01), (26, 30, 32), W.BLUE)
    w.part = "bone"                                                  # and a gentleman with a hat on
    for i in range(10):
        a = 0.35 + math.tau * i / 10
        if math.sin(a) > 0.74:
            continue
        o, s = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        c = on_(a, 190, rr(190, 1040))
        ball(w, c - s * 150, 28, UP, W.BLUE, 17, 9)
        w.rod([c - s * 112, c + s * 10], 13, 13, 30, W.BLUE, normal=o)
        for q in range(5):
            w.rod([c - s * (98 - 19 * q) + UP * 34 - o * 8, c - s * (94 - 19 * q) - o * 26, c - s * (98 - 19 * q) - UP * 34 - o * 8], 10, 10, 26, JADE, normal=s)
        for e in (-1, 1):
            w.rod([c + s * 16 + UP * 12 * e, c + s * 84 + UP * 22 * e, c + s * 158 + UP * 20 * e], 15, 14, 48, W.BLUE, normal=o)
        if i == 5:
            w.ring(c - s * 186, s, 44, 12, 26, 10, RUBY)
            w.ring(c - s * 206, s, 28, 34, 14, 8, RUBY)
    w.part = "ship"                                                  # right round
    for i in range(38):
        a = math.tau * i / 38
        if math.sin(a) > 0.80:
            continue
        P = [on_(a, y, rr(y, 1080) - 30 * math.cos(math.pi * (y + 70) / 240)) for y in np.linspace(-184, 40, 6)]
        w.rod(P, 30, 26, 46, RUBY, normal=on_(a, 0, 1))
    for y in (-150, -70, 12):
        for k in range(78):
            a = math.tau * k / 78
            if math.sin(a) < 0.80:
                w.plate(on_(a, y, rr(y, 1080) - 66), on_(a, 0, 1), UP, (30, 13, 76), GOLD)
    w.part = "column"
    for i in range(13):
        a = 0.24 + math.tau * i / 13
        if math.sin(a) > 0.76:
            continue
        c = on_(a, -440, rr(-440, 1010))
        for q in range(5 if i % 3 else 3):
            w.ring(c + UP * (22 + 41 * q), UP, 36, 36, 20, 9, JADE if q == 0 else W.BLUE)
        if i % 3:
            w.plate(c + UP * 220, UP, on_(a, 0, 1), (100, 20, 100), JADE)
    w.part = "mammoth"
    p, f, u, s = loose(np.array([-390.0, -650.0, 440.0]), UP, W.unit(np.array([0.5, 0, 0.85])))
    ball(w, p(0, 92), 78, u, W.BLUE, 28, 16, tall=1.2, skip=lambda d: d @ f > 0.45 and 0.0 < d @ u < 0.55 and abs(d @ s) > 0.25)
    for e in (-1, 1):
        w.rod([p(56, 62, 36 * e), p(150, 20, 74 * e), p(240, 50, 78 * e), p(286, 130, 40 * e), p(272, 200, 6 * e)], 28, 28, 46, GOLD, normal=u, taper=lambda t: 1.25 - 0.8 * t)


def dig(w):
    w.part = "lady"
    for i, (a, y) in enumerate(((0.55, -556), (3.30, -548), (4.30, -552), (5.30, -556), (0.05, -240), (3.75, -240), (2.80, 86), (5.80, 86))):
        o, s = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        c = on_(a, y, rr(y, 1000) - 70)
        w.plate(c - UP * 10 + o * 30, UP, o, (180, 14, 130), W.BLUE)
        g = W.unit(o + s * 0.4)
        person(w, c, UP, g, (GOLD, JADE, RUBY)[i % 3], legs=W.BLUE, k=1.35, arms=((0.9, 0.3), (0.4, 0.4)))
        w.plate(c + g * 72 + UP * 50, W.unit(UP + g * 0.4), g, (17, 13, 34), GOLD)
    w.part = "ladder"
    for a, y0, y1 in ((0.36, -450, -210), (3.02, -220, 70), (0.20, 60, 310), (3.40, 300, 600), (5.05, -450, -210)):
        s = on_(a + math.pi / 2, 0, 1)
        A, B = on_(a, y0, rr(y0, 1000) - 40), on_(a, y1 + 50, rr(y1, 1000) - 20)
        for e in (-1, 1):
            w.rod([A + s * 26 * e, B + s * 26 * e], 12, 12, 50, GOLD, normal=on_(a, 0, 1))
        for q in range(1, int((y1 - y0) / 44)):
            w.plate(A + (B - A) * q / ((y1 - y0) / 44) - on_(a, 0, 12), on_(a, 0, 1), s, (11, 9, 50), GOLD)
    w.part = "bucket"
    for i in range(5):
        c = np.array([-640.0, -420.0 + 230 * i, 300.0])
        w.rod([c + UP * 54, c + UP * 206], 8, 8, 44, JADE, normal=Z)
        for q in range(2):
            w.ring(c + UP * 26 * q, UP, 30 + 5 * q, 23, 10, 10, RUBY if i % 2 else JADE)
    w.part = "string"
    for i in range(-3, 4):
        for e, (u_, v_) in enumerate(((X, Z), (Z, X))):
            c = np.array([330.0, -742.0, 600.0]) + v_ * 58 * i
            w.rod([c - u_ * 170, c + u_ * 170], 8, 8, 52, GOLD if e else RUBY, normal=UP)


def build(w):
    dog(w)
    finds(w)
    dig(w)
    street(w)
    layers(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "dog", "eye", "ear", "tongue", "layer", "street", "digger", "bottle", "bone", "ship", "column", "mammoth", "lady", "ladder", "bucket", "string")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Comicpage", "cytoplasm": ("Bolt", "whorl"), "sky": "Downtown"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Earwig", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Centipede", "element": "Charge", "count": 2},
    {"species": "Swallow", "element": "Space", "count": 4},
]
HIVES = []
