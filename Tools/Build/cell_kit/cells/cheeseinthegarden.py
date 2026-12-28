"""A hole in a garden in London, at about eleven at night, on the fourth of September 1666."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "cheeseinthegarden"
SEED = 5178
NAME = "He Has Buried the Cheese"
DESCRIPTION = "It started in a baker's. By Sunday morning you could see it from the other side of the river, and the Lord Mayor was got out of bed to look, and said that it was nothing much, and went back. That was on Sunday. Now it is Tuesday, and it is at the end of the road. You have to pick what to take. All down the street people are throwing things out of the windows and into boats, and one boat in every three has got a harpsichord in it. The man at the top of this hole works for the navy, and he knows the king, and he writes everything down. He has moved the money, and the plates, and his wife. He did that in a cart, in his night shirt, which he also wrote down. Now there is the wine to do. And then there is the cheese. It is a whole one, from Parma, it takes two men to lift, and it was the best present that anybody ever gave him, and it is not going to be toasted. So he has dug a pit, with a friend, in the dark, with the sky all red. The fire stopped at the church on the corner. His house was all right. He wrote about that, too, and about the cat with no fur on that they got out of a chimney, and it was alive. He never wrote down if he went back for the cheese. The core is the cheese."
ORIGIN = {
    "maker": "a man who wrote everything down",
    "today": "if the sky is red then dig",
    "needs": "a deep round pit in black earth in layers, with roots coming through and bones and broken pots and an old Roman pavement at the bottom, spades and a lantern, wine bottles lying in rows in a ledge in the wall, ropes going down over the edge from a tripod, two men in long wigs and night shirts pulling, a wife with a candle, above them a ring of leaning houses with their windows lit up red and flames standing over the roofs, sparks, pigeons who would not leave, a very annoyed cat, and in the middle an enormous round cheese with dots all round the rind and one piece missing",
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

def man(w, c, fwd, coat_, k=1.0, face=W.BLUE, hands=((0.9, 0.2), (0.9, 0.2)), legs=W.BLUE, bare=False):
    """Three hundred tall, and stout."""
    p, f, u, s = loose(c, UP, fwd)
    for e in (-1, 1):
        w.rod([p(0, 6 * k, 30 * e * k), p(0, 116 * k, 26 * e * k)], 48 * k, 48 * k, 40 * k, legs, normal=f); w.plate(p(18 * k, 9 * k, 32 * e * k), u, f, (44 * k, 18 * k, 78 * k), RUBY if not bare else legs)
    for j in range(4):
        for e in (-1, 1):
            w.plate(p(24 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_); w.plate(p(-22 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_)
    ball(w, p(4 * k, 296 * k), 42 * k, u, face, 22 * k, 12 * k)
    for e in (-1, 1):
        w.plate(p(46 * k, 304 * k, 15 * e * k), f, u, (11 * k, 9 * k, 14 * k), GOLD if face == RUBY else RUBY)
    w.plate(p(50 * k, 290 * k), f, u, (13 * k, 14 * k, 14 * k), coat_)
    for e, (a, b) in zip((-1, 1), hands):
        w.rod([p(0, 240 * k, 66 * e * k), p(52 * a * k, (240 + 52 * b) * k, 74 * e * k), p(120 * a * k, (240 + 120 * b) * k, 46 * e * k)], 30 * k, 30 * k, 34 * k, coat_, normal=u + 0.3 * f)
    return p, f, u, s



def pan(w, c, n, a, la, lb, team, s=74, thick=16):
    """A flat side of something, in panels: la along a, lb across."""
    n = W.unit(n); a = W.unit(a); b = np.cross(n, a); i = max(1, round(la / s)); j = max(1, round(lb / s))
    for x in range(i):
        for y in range(j):
            w.plate(np.asarray(c, float) + a * la * ((x + 0.5) / i - 0.5) + b * lb * ((y + 0.5) / j - 0.5), n, a, (lb / j * 0.93, thick, la / i * 0.93), team(x, y) if callable(team) else team)



FL = -720.0
FACE = Z


def cheese(w):
    """It is not going to be toasted."""
    cut = lambda d: d[2] > 0 and -0.62 < math.atan2(d[0], d[2]) < 0.10 and d[1] > -0.10
    w.part = "rind"
    for d in W.fibonacci(2100):
        if cut(d):
            continue
        w.plate(d * 497, d, np.cross(UP, d) if abs(d[1]) < 0.96 else X, (45, 17, 45), GOLD)
    w.part = "inside of the cheese"
    for d in W.fibonacci(2600):
        if cut(d) and d[1] > -0.06 and -0.57 < math.atan2(d[0], d[2]) < 0.05:
            w.plate(d * 446, d, np.cross(UP, d), (38, 14, 38), W.BLUE)
    w.part = "edge of the cut"
    P = []
    for t in np.linspace(0.06, 1.45, 14):
        P.append(W.unit(np.array([math.sin(-0.62) * math.cos(t), math.sin(t), math.cos(-0.62) * math.cos(t)])))
    Q_ = [W.unit(np.array([math.sin(0.10) * math.cos(t), math.sin(t), math.cos(0.10) * math.cos(t)])) for t in np.linspace(0.06, 1.45, 14)]
    B_ = [W.unit(np.array([math.sin(g), -0.10, math.cos(g)])) for g in np.linspace(-0.62, 0.10, 8)]
    for L in (P, Q_, B_):
        for a, b in zip(L, L[1:]):
            m = W.unit(a + b); w.plate(m * 522, m, b - a, (26, 26, 0.92 * 522 * float(np.linalg.norm(b - a))), JADE)
    w.part = "dotted letter"
    r = np.random.default_rng(6)
    for row, y in enumerate((-0.34, -0.62, 0.30)):
        n = 15 if row != 1 else 12
        for k in range(n):
            g0 = math.tau * k / n + 0.17 * row; keep = r.random((5, 3)) < 0.62
            for i in range(5):
                for j in range(3):
                    if keep[i, j]:
                        g = g0 + 0.052 * (j - 1); la = y + 0.045 * (i - 2); d = np.array([math.sin(g) * math.cos(la), math.sin(la), math.cos(g) * math.cos(la)])
                        if not cut(d) and not cut(W.unit(d + UP * 0.05)):
                            w.plate(d * 516, d, UP, (14, 15, 14), RUBY)
    w.part = "rope"
    for g in (0.62, -1.15, 2.2, -2.5):
        P = [np.array([math.sin(g) * math.cos(t), math.sin(t), math.cos(g) * math.cos(t)]) * 532 for t in np.linspace(-1.35, 1.30, 26)]; w.rod(P, 22, 22, 48, JADE, normal=UP * 0.2 + on_(math.pi / 2 - g, 0, 1))
    w.rod([np.array([10.0 * math.sin(9 * t), 545 + 330 * t, 0.0]) for t in np.linspace(0, 1, 9)], 28, 28, 40, JADE, normal=Z)


def pit(w):
    n = 38; r = np.random.default_rng(2)
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1)
        if math.sin(a) > 0.74:
            continue
        for j in range(9):
            y = -665 + 102 * j; R = min(960, math.sqrt(1115 ** 2 - (abs(y) + 52) ** 2) - 12) + 26 * math.sin(2.1 * k + 1.3 * j) * 0.5 - 13
            if j in (3, 4) and k % 9 in (3, 4, 5):
                continue
            w.part = "earth"; w.plate(on_(a, y, R), o + UP * 0.12 * r.normal(), UP, (math.tau * R / n * 0.95, 20, 96), W.BLUE)
    w.part = "root"
    for q in range(17):
        a = 0.6 - q * (math.pi + 1.2) / 16; y = 170 - 60 * (q % 3); P = [on_(a + 0.10 * math.sin(4 * t + q), y - 330 * t + 0, 925 - 90 * math.sin(math.pi * t) - 30 * t) for t in np.linspace(0, 1, 8)]; w.rod(P, 26, 22, 44, RUBY if q % 2 else W.BLUE, normal=on_(a, 0, 1), taper=lambda t: 1.2 - 0.95 * t)
    w.part = "bone and broken pot"
    for q in range(12):
        a = 0.7 - q * (math.pi + 1.4) / 11; y = -470 - 70 * (q % 2); R = min(925, math.sqrt(1100 ** 2 - (abs(y) + 60) ** 2) - 60); c = on_(a, y, R); o = -on_(a, 0, 1); t = np.cross(UP, o); v = W.unit(t + UP * math.sin(3 * q))
        if q % 2:
            w.rod([c - v * 48, c + v * 48], 17, 17, 46, W.BLUE, normal=o)
            for e in (-1, 1):
                for z in (-1, 1):
                    w.plate(c + v * 58 * e + np.cross(o, v) * 13 * z, o, v, (20, 18, 22), W.BLUE)
        else:
            for z in range(9):
                g = math.tau * z / 12; w.plate(c + (t * math.cos(g) + UP * math.sin(g)) * 40, o, -t * math.sin(g) + UP * math.cos(g), (24, 15, 20), JADE)
    w.part = "wine bottle"
    for q, a in enumerate((math.tau * 31.5 / 38, math.tau * 22.5 / 38)):
        for i in range(4):
            for j in range(3):
                o = -on_(a, 0, 1); t = np.cross(UP, o); c = on_(a, -385 + 62 * j, 955) + t * (62 * (i - 1.5) + 31 * (j % 2))
                if math.sin(a) > 0.80 or float(np.linalg.norm(c)) > 1090:
                    continue
                w.ring(c, o, 26, 82, 12, 8, JADE); w.ring(c + o * 60, o, 13, 40, 10, 6, JADE); w.plate(c + o * 84, o, UP, (17, 12, 17), RUBY)
    w.part = "Roman pavement"
    for i in range(-9, 10):
        for j in range(-9, 10):
            p = np.array([78.0 * i, FL - 12, 78.0 * j]); R = math.hypot(p[0], p[2])
            if R < 790:
                k = (i + j) % 2 == 0; w.plate(p, UP, X, (70, 16, 70), JADE if (abs(i) + abs(j)) % 6 == 0 else W.BLUE)


def above(w):
    n = 13
    for k in range(n):
        a = 0.62 - k * (math.pi + 1.24) / (n - 1); o = on_(a, 0, 1); t = np.cross(UP, o); lean = 0.10 * math.sin(2.7 * k); u = W.unit(UP + t * lean - o * 0.10); f = -o; c = on_(a, 245, 890)
        w.part = "leaning house"; W_ = 176; H = 140 + 70 * (k % 2)
        for i in range(3):
            for j in range(int(H / 70)):
                p = c + t * (58 * (i - 1)) + u * (35 + 70 * j)
                if i == 1 and j >= 1:
                    w.part = "lit window"; w.plate(p, f, u, (46, 12, 54), GOLD); w.part = "leaning house"; continue
                if float(np.linalg.norm(p)) < 1110:
                    w.plate(p, f, u, (54, 14, 66), W.BLUE)
        for e in (-1, 1):
            b0 = c + u * H + t * 100 * e; b1 = c + u * (H + 96)
            if float(np.linalg.norm(b1)) < 1130:
                w.rod([b0, (b0 + b1) / 2, b1], 26, 24, 60, W.BLUE, normal=f)
        w.part = "flame"
        for q in range(3):
            b = c + u * (H + 10 + 30 * (q == 1)) + t * (62 * (q - 1)) + o * 34; h = 400 + 110 * (q == 1) + 40 * math.sin(3 * k + q)
            P = [b + u * h * s_ + t * 20 * math.sin(5 * s_ + k + q) - o * 300 * s_ ** 1.3 for s_ in np.linspace(0, 1, 7)]; P = [p for p in P if float(np.linalg.norm(p)) < 1110]
            if len(P) > 2:
                w.rod(P, 84, 12, 46, RUBY if q != 1 else GOLD, normal=f, taper=lambda s_: 1.15 - 0.95 * s_)
    w.part = "edge of the pit"
    for k in range(54):
        a = math.tau * k / 54
        if math.sin(a) < 0.80:
            w.plate(on_(a, 212, 880), UP, on_(a, 0, 1), (94, 17, 100), JADE if k % 2 else W.BLUE)
    w.part = "spark"
    r = np.random.default_rng(12)
    for q in range(90):
        a = r.random() * math.tau; y = 330 + 560 * r.random(); R = 300 + 500 * r.random(); c = on_(a, y, R)
        if 560 < float(np.linalg.norm(c)) < 1080:
            w.plate(c, W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (13, 9, 17), GOLD)


def people(w):
    for x, z, t, h in ((560, -560, JADE, ((0.9, 0.3), (0.9, 0.5))), (-560, -560, RUBY, ((0.9, 0.5), (0.9, 0.3)))):
        w.part = "man in a wig and a night shirt"; c = np.array([float(x), 224.0, float(z)]); f = W.unit(-c * np.array([1, 0, 1])); s = np.cross(UP, f)
        for j in range(5):
            w.ring(c + UP * (24 + 42 * j), UP, (74, 66, 58, 54, 44)[j], 39, 17, (13, 12, 11, 10, 9)[j], t)
        ball(w, c + UP * 256, 36, UP, W.BLUE, 20, 11)
        for e in (-1, 1):
            for j in range(4):
                w.ring(c + UP * (282 - 36 * j) + s * (30 + 5 * j) * e - f * 8, UP, 21, 31, 13, 7, GOLD)
            w.rod([c + UP * 200 + s * 52 * e, c + UP * 190 + s * 60 * e + f * 70, c + UP * 214 + s * 26 * e + f * 140], 24, 24, 38, t, normal=UP)
    w.part = "three poles over the pit"
    top = np.array([0.0, 930.0, 0.0])
    for a in (-math.pi / 2, 0.52, math.pi - 0.52):
        w.rod([on_(a, 230, 820) * (1 - t) + top * t for t in np.linspace(0, 1, 15)], 32, 32, 76, W.BLUE if a < 0 else JADE, normal=on_(a + 1.57, 0, 1))
    w.part = "lantern"
    for x, z in ((620, 420), (-620, 420)):
        c = np.array([float(x), FL, float(z)])
        for y in (10, 128):
            w.ring(c + UP * y, UP, 36, 14, 34, 9, RUBY)
        for g in range(4):
            w.rod([c + on_(g * math.pi / 2, 16, 40), c + on_(g * math.pi / 2, 122, 40)], 10, 10, 52, RUBY, normal=X)
        ball(w, c + UP * 66, 25, UP, GOLD, 16, 10); w.ring(c + UP * 168, X, 27, 10, 9, 9, RUBY)
    w.part = "spade"
    for x, z, a in ((-430, 640, 0.35), (400, 690, -0.3)):
        c = np.array([float(x), FL + 30, float(z)]); u = W.unit(UP + X * a); w.plate(c + u * 40, Z, u, (96, 13, 124), JADE); w.rod([c + u * 110, c + u * 370], 17, 17, 62, RUBY, normal=Z); w.plate(c + u * 384, Z, np.cross(u, Z), (18, 18, 82), RUBY)
    w.part = "very annoyed cat"
    c = np.array([110.0, FL + 6, 800.0]); f = W.unit(Z * 0.8 - X * 0.6); s = np.cross(UP, f)
    for j in range(3):
        w.ring(c + UP * (20 + 32 * j) - f * 4 * j, UP, 44 - 8 * j, 30, 15, 10, RUBY)
    ball(w, c + UP * 134 + f * 8, 34, UP, RUBY, 18, 11)
    for e in (-1, 1):
        w.plate(c + UP * 172 + s * 20 * e + f * 6, f, UP + s * 0.3 * e, (17, 9, 32), RUBY); w.plate(c + UP * 140 + s * 13 * e + f * 45, f, s, (9, 8, 17), GOLD)
    w.rod([c - f * 40 + UP * 10, c - f * 84 + UP * 40, c - f * 74 + UP * 118, c - f * 98 + UP * 164], 15, 15, 28, RUBY, normal=s)


def build(w):
    cheese(w)
    people(w)
    above(w)
    pit(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "rind", "inside of the cheese", "edge of the cut", "dotted letter", "rope", "earth", "root", "bone and broken pot", "wine bottle", "Roman pavement", "leaning house", "lit window", "flame", "edge of the pit", "spark", "man in a wig and a night shirt", "three poles over the pit", "lantern", "spade", "very annoyed cat")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Allotment", "membrane": "Giantskitchen", "cytoplasm": ("Digging", "streams"), "sky": "Andthenthemouse"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Hedgehog", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
