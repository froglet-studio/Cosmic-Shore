"""The inside of the water tower, on the hottest night of the summer."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "everybodyhasdrunkit"
SEED = 5087
NAME = "Everybody in Town Has Drunk This"
DESCRIPTION = "It stands on six legs at the end of the town with the name of the town on it, spelled wrong. There are ninety-one steps up the outside, and then a round lid. You are not allowed. It says so on the lid, and underneath it says Billy, and Ruth, and Class of 1958. Inside it is as big as a church and as dark as a pocket, and it is all water. It is so cold that you can hear it. When somebody down there runs a bath the whole lake goes down by the thickness of a hair. Everything that you do comes back off the iron. If you say hello there are nine of you. The pigeons have been walking about on the roof all night with their shoes on. There is a catfish at the bottom. He was very small when he came up the pipe, in the war, and now he is not. He has never seen anybody. He did not know that they had feet. The core is a girl called Ruth. She said that she could swim right round it under the water. She is nearly round. In the morning everybody in town will have a cup of tea, and say that it has got a bit of a taste, and that it is rather nice."
ORIGIN = {
    "maker": "a flat town that wanted its water to come downstairs",
    "today": "if it is a hot night then do not tell your mother",
    "needs": "the inside of a huge round iron tank with rows of rivets and a pointed roof, a small round lid open at the top with a beam of moonlight coming down through it, an iron ladder on the wall, water half way up with rings spreading on it, names scratched in the rust, a pair of shoes and a towel on a ledge, a red float on a long arm, a thick pipe in the floor, pigeons in a row, bubbles, a very old catfish with long whiskers lying round the bottom, and in the middle a head in a stripy swimming cap with both cheeks blown out, holding her breath",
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


def ruth(w):
    """She is nearly round."""
    w.part = "ruth"
    def skin_(x, y, d):
        if d[1] > 0.30 + 0.16 * (d @ FACE):
            return RUBY if int((math.acos(max(-1, min(1, d[1]))) * 11)) % 2 else GOLD
        if d @ FACE > 0:
            if any(((x - 0.34 * e) / 0.16) ** 2 + ((y - 0.16) / 0.13) ** 2 < 1 for e in (-1, 1)):
                return None
            if any(math.hypot(x - 0.52 * e, y + 0.26) < 0.24 for e in (-1, 1)):
                return RUBY if math.hypot(x - 0.52 * (1 if x > 0 else -1), y + 0.26) < 0.13 else None
        return W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "cheek"                                                 # both of them blown out
    for e in (-1, 1):
        c, m = spot(FACE, 0.50 * e, -0.26, 470)
        n = 60
        for k in range(n):
            z = 1 - 0.95 * (k + 0.5) / n
            g = 2.39996 * k
            u = W.unit(np.cross(UP, m)); v = np.cross(m, u)
            d = m * z + math.sqrt(1 - z * z) * (u * math.cos(g) + v * math.sin(g))
            p = c + d * 142
            if np.linalg.norm(p) < 512:
                continue
            w.plate(p, d, W.unit(np.cross(d, u)), (40, 20, 40), RUBY if z > 0.72 else W.BLUE)
    w.part = "goggle"
    for e in (-1, 1):
        round_eye(w, 0.34 * e, 0.16, [(104, 26, JADE), (74, 24, W.BLUE), (36, 26, JADE)], 516)
        w.rod([spot(FACE, 0.56 * e, 0.17, 520)[0], W.unit(X * 0.9 * e + UP * 0.16 + Z * 0.3) * 522, W.unit(X * e + UP * 0.16 - Z * 0.35) * 522], 34, 20, 44, JADE, normal=lambda v: W.unit(v))
    w.rod([spot(FACE, -0.12, 0.17, 530)[0], spot(FACE, 0.12, 0.17, 530)[0]], 30, 24, 40, JADE, normal=FACE)
    w.part = "mouth"
    for q in range(9):
        g = math.tau * q / 9
        p, m = spot(FACE, 0.055 * math.cos(g), -0.34 + 0.05 * math.sin(g), 520)
        w.plate(p, m, X * -math.sin(g) + UP * math.cos(g), (24, 28, 20), GOLD)
    w.rod([spot(FACE, 0, 0.04, 512)[0], spot(FACE, 0, -0.10, 545)[0], spot(FACE, 0, -0.17, 525)[0]], 46, 34, 32, GOLD, normal=FACE)
    w.part = "bubble"
    for i in range(15):
        p = FACE * (640 + 14 * math.sin(3 * i)) + UP * (-190 + 47 * i) + X * (40 + 60 * math.sin(1.7 * i) + 14 * i)
        w.ring(p, FACE, 13 + 3 * (i % 5), 15, 12, 7, JADE if i % 3 else W.BLUE)


def tank(w):
    A0, A1 = math.pi / 2 + 0.60, math.pi / 2 + math.tau - 0.60
    n, rows, H0, H1 = 30, 9, -620, 520
    w.part = "iron"
    for q in range(rows):
        y = H0 + (H1 - H0) * (q + 0.5) / rows
        R = min(960, math.sqrt(1105 ** 2 - (abs(y) + 40) ** 2))
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5 * (q % 2)) / n
            w.plate(on_(a, y, R), on_(a, 0, 1), UP, ((A1 - A0) * R / n * 0.95, 15, (H1 - H0) / rows * 0.94), JADE if (k * 5 + q * 3) % 23 == 0 else W.BLUE)
        w.part = "rivet"
        for k in range(n * 2):
            a = A0 + (A1 - A0) * (k + 0.5) / (n * 2)
            w.plate(on_(a, y - (H1 - H0) / rows * 0.40, R - 16), on_(a, 0, 1), UP, (17, 17, 17), GOLD)
        w.part = "iron"
    w.part = "roof"
    for q in range(5):
        r = 900 - 165 * q
        y = 590 + 92 * q
        m = max(10, int(math.tau * r / 128))
        for k in range(m):
            a = math.tau * (k + 0.5) / m
            f = W.unit(UP * 92 - on_(a, 0, 165))
            w.plate(on_(a, y, r), W.unit(on_(a, 0, 92) + UP * 165), f, (math.tau * r / m * 0.94, 14, 176), W.BLUE if (k + q) % 6 else JADE)
    w.part = "lid"                                                   # you are not allowed
    w.ring(UP * 1030, UP, 130, 40, 36, 16, GOLD)
    w.ring(UP * 1070 - X * 210, W.unit(UP + X * 0.9), 100, 80, 16, 14, RUBY)
    w.part = "moonlight"
    for i in range(7):
        g = math.tau * i / 7
        a = UP * 1000 + on_(g, 0, 92)
        b = np.array([-330.0, 215.0, 640.0]) + on_(g, 0, 150)
        for s in range(9):
            p = a + (b - a) * (s + 0.5) / 9
            if np.linalg.norm(p) < 520:
                continue
            w.plate(p, on_(g, 0, 1), W.unit(b - a), (13, 9, 70), GOLD if i % 2 else W.BLUE)
    w.part = "water"
    for q in range(9):
        r = 600 + 42 * q
        m = int(math.tau * r / 84)
        for k in range(m):
            a = math.tau * (k + 0.5 * (q % 2)) / m
            c = on_(a, 205, r)
            if q % 3 == 2 and k % 2:
                continue
            dd = np.linalg.norm(c - np.array([-330.0, 205.0, 640.0]))
            wv = math.sin(dd / 26)
            if np.linalg.norm(c) > 930 and c[2] > 640:
                continue
            w.plate(c + UP * 9 * wv, W.unit(UP + 0.25 * math.cos(dd / 26) * on_(a, 0, 1)), on_(a + math.pi / 2, 0, 1), (33, 9, 74), JADE if wv > 0.45 else W.BLUE)
    w.part = "ladder"
    a = 2.62
    for e in (-1, 1):
        w.rod([on_(a, -560, 920) + on_(a + math.pi / 2, 0, 1) * 42 * e, on_(a, 520, 905) + on_(a + math.pi / 2, 0, 1) * 42 * e], 17, 17, 76, GOLD, normal=on_(a, 0, 1))
    for q in range(18):
        w.plate(on_(a, -530 + 61 * q, 912), on_(a, 0, 1), on_(a + math.pi / 2, 0, 1), (15, 15, 72), GOLD)


def things_in_it(w):
    w.part = "catfish"                                               # he did not know that they had feet
    P = [on_(2.2 + 2.9 * t, -560 + 50 * math.sin(5 * t), 720 + 30 * math.sin(6 * t)) for t in np.linspace(0, 1, 15)]
    w.rod(P, 210, 150, 58, RUBY, normal=UP, taper=lambda t: 1.12 - 0.92 * t ** 1.4)
    h, f = P[0], W.unit(P[0] - P[1])
    s = W.unit(np.cross(UP, f))
    w.rod([h, h + f * 74], 230, 124, 40, RUBY, normal=UP)
    for e in (-1, 1):
        w.ring(h + UP * 70 + s * 78 * e + f * 30, W.unit(UP + s * e * 0.6), 21, 17, 18, 8, GOLD)
        for j in range(3):
            a = h + f * 90 + s * (40 + 30 * j) * e
            w.rod([a, a + f * 110 + s * 90 * e * (j + 0.4) + UP * (50 - 40 * j), a + f * 150 + s * 170 * e * (j + 0.4) + UP * (10 - 30 * j)], 12, 11, 46, GOLD, normal=UP)
    e0 = P[-1]
    for e in (-1, 1):
        w.rod([e0, e0 + W.unit(P[-1] - P[-2]) * 130 + UP * 80 * e], 60, 15, 46, RUBY, normal=on_(5.1, 0, 1))
    w.part = "float"
    c = np.array([720.0, 235.0, 330.0])
    ball(w, c, 82, UP, RUBY, 33, 16)
    w.rod([c - X * 70, np.array([420.0, 330.0, 560.0]), np.array([330.0, 560.0, 640.0])], 22, 22, 56, GOLD, normal=Z)
    w.part = "shoes"
    for q in range(6):
        w.plate(on_(2.70 + 0.075 * q, 300, 860), UP, on_(2.7, 0, 1), (60, 15, 110), GOLD)
    for i, a in enumerate((2.76, 2.83)):
        o, v = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        c = on_(a, 330, 840)
        w.rod([c - o * 30, c + o * 50], 38, 28, 36, RUBY, normal=UP); w.plate(c - o * 24 + UP * 24, UP, o, (34, 24, 34), RUBY)
    for j in range(5):
        w.plate(on_(2.98, 312 - 34 * j, 812), on_(2.98, 0, 1), UP, (84, 11, 30), JADE if j % 2 else W.BLUE)
    w.part = "pigeon"
    for i in range(9):
        a = 3.5 + 0.30 * i
        c = on_(a, 585, 700); f = on_(a + math.pi / 2, 0, (-1) ** (i // 2))
        w.rod([c - f * 54, c, c + f * 32 + UP * 14], 44, 40, 34, W.BLUE if i % 3 else GOLD, normal=UP, taper=lambda t: 0.5 + 0.8 * math.sin(math.pi * min(1, 0.2 + 0.65 * t)))
        ball(w, c + f * 48 + UP * 42, 17, UP, JADE if i % 3 else RUBY, 14, 9)
    w.part = "name"                                                  # and Class of 1958
    for i in range(5):
        a = 3.05 + 0.75 * i
        o, v = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        for j in range(5):
            c = on_(a, -60 - 40 * (i % 2), 905) + v * (j - 2) * 46
            w.plate(c - v * 13, o, UP, (10, 14, 58), GOLD)
            w.plate(c + v * 4 + UP * (22 - 22 * ((i + j) % 3)), o, v, (10, 14, 28), GOLD)
            if (i + j) % 2:
                w.plate(c + v * 16, o, UP, (10, 14, 52), GOLD)


def build(w):
    ruth(w)
    things_in_it(w)
    tank(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "ruth", "cheek", "goggle", "mouth", "bubble", "iron", "rivet", "roof", "lid", "moonlight", "water", "ladder", "catfish", "float", "shoes", "pigeon", "name")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Wishingwell", "membrane": "Buildingsite", "cytoplasm": ("Nightwatch", "layers"), "sky": "Lamplighters"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "CaveFish", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Flittermouse", "element": "Charge", "count": 4},
    {"species": "Isopod", "element": "Space", "count": 2},
]
HIVES = []
