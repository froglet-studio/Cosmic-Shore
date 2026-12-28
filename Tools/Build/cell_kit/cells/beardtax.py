"""The gate of Moscow, in the snow, a few weeks after the Tsar came home."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "beardtax"
SEED = 5328
NAME = "You Could Keep It If You Paid"
DESCRIPTION = "The Tsar had been away for a year and a half to see how everybody else did things. He had learned to build ships, and to pull teeth, and he had noticed that nobody had a beard. They gave a party when he got back. He put his arms round all his old friends, one after another, and then he took out a pair of scissors and he cut off their beards himself. After that it was a tax. If you were rich you paid a hundred roubles a year, and if you came in from the country you paid a small coin every time you went through the gate, going in, and again going out. When you had paid, they gave you a token to carry. It had a beard on it, and a nose and a moustache, and nobody underneath, and on the back it said that a beard is a useless burden. If you had not got one, there was a man with a pair of shears. A good many people kept theirs in a pocket afterwards. The core is somebody who has only paid for half. The goat has been told to wait over there, while they look it up."
ORIGIN = {
    "maker": "a tsar with a pair of scissors",
    "today": "if you want to keep it then you had better have the coin",
    "needs": "a great face in a fur hat with half of a very long beard, and a huge pair of scissors just coming for the rest of it, a city wall with teeth along the top and a gate, towers with onions on them, a very tall tsar with his own scissors, a barber in an apron, men with beards in a line, a goat in the line as well, men with no beards going out with something in their pocket, a table with a box of coins and a clerk, a great copper token with a nose and a beard on it, baskets full of beards, guards with long axes, a sledge with a bear in it, crows, and snow on everything",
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



FL = -590.0


def folk(w, c, fwd, coat_, k=1.0, *a, **b):
    """Somebody of ordinary height, a hundred and thirty tall, beside the things of these scenes."""
    return man(w, c, fwd, coat_, 0.44 * k, *a, **b)
def on_face(x, y, r):
    """A place on the front of the core, x to the left on the screen and y up, at a distance r from the middle."""
    d = W.unit(np.array([x, y, math.sqrt(max(1.0, 500.0 ** 2 - x * x - y * y))])); return d * r, d


def face(w):
    w.part = "skin of the face"; n = 820
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)])
        if y > 0.52:
            continue
        back = d[2] < 0.05; w.part = "hair" if back else "skin of the face"; w.plate(d * 482, d, W.unit(UP - d * d[1]) if back else W.unit(np.cross(UP, d) + 0.001 * X), (30, 12, 50) if back else (34, 11, 46), GOLD if back else W.BLUE)
    w.part = "fur hat"; r = np.random.default_rng(6)
    for q in range(4):
        y = 250 + 40 * q; R = math.sqrt(500 ** 2 - y * y) + 46; m = int(R * math.tau / 58)
        for i in range(m):
            a = math.tau * (i + 0.5 * (q % 2)) / m; d = on_(a, 0, 1); w.plate(d * R + UP * (y + 6), W.unit(d + 0.3 * r.normal(size=3)), W.unit(UP + 0.3 * r.normal(size=3)), (46, 26, 46), RUBY)
    for i in range(90):
        y = 1 - 0.27 * (i + 0.5) / 90; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); w.plate(d * 505, d, W.unit(np.cross(UP, d) + 0.01 * X), (52, 14, 52), GOLD)
    w.part = "eye"
    for e in (-1, 1):
        p, d = on_face(150 * e, 96, 512); w.ring(p, d, 58, 24, 13, 20, JADE); u = W.unit(UP - d * d[1]); w.plate(p + u * 6, d, u, (44, 14, 44), RUBY)
        w.part = "eyebrow"
        for q in range(5):
            p, d = on_face((74 + 38 * q) * e, 196 + (14, 24, 26, 18, 2)[q], 520); w.plate(p, d, W.unit(UP - d * d[1] + X * 0.25 * e), (33, 26, 46), GOLD)
        w.part = "eye"
    w.part = "nose"
    for y, wide, out in ((100, 40, 22), (50, 48, 36), (0, 62, 50), (-48, 92, 58)):
        p, d = on_face(0, y, 486 + out); w.plate(p, d, UP, (wide, 34 + out, 47), RUBY)
    w.part = "moustache"
    for e in (-1, 1):
        if e < 0:
            continue
        for q in range(6):
            p, d = on_face(28 + 44 * q, -112 - 2 * q * q + 8 * q, 532 - 4 * q); w.plate(p, d, W.unit(np.array([1.0, -0.12 * q, 0.0])), (46 - 5 * q, 34, 42), GOLD)
    w.part = "mouth"
    for q in range(-2, 3):
        p, d = on_face(34 * q, -178 + 3 * q * q, 506); w.plate(p, d, X, (18, 16, 33), RUBY)
    w.part = "half of a beard"
    for i in range(17):
        x = 22 + 23.5 * i; top = -218 + (0.022 * (x - 20) ** 2 / 10 if x > 60 else 0) + 180 * (x / 420) ** 3
        for lay in range(2):
            p, d = on_face(min(x + 9 * lay, 455), top - 58 * lay, 520 + 24 * lay); L = (430 - 0.55 * x) * (0.9 + 0.1 * math.sin(4 * i + lay)); m = 5
            P = [p + W.unit(d * np.array([1, 0, 1])) * (54 * math.sin(1.4 * t)) - UP * L * t + X * 16 * math.sin(3 * t + i) * t for t in np.linspace(0, 1, m)]
            P = [np.array([v[0], max(v[1], -585.0), v[2]]) for v in P]; w.rod(P, 20, 15, 86, GOLD, normal=d, taper=lambda t: 1 - 0.5 * t)
    w.part = "stubble"
    for i in range(40):
        x = -40 - 330 * ((i * 0.618) % 1); y = -210 - 130 * ((i * 0.7549) % 1)
        if x * x + y * y < 470 ** 2:
            p, d = on_face(x, y, 494); w.plate(p, d, UP, (6, 14, 15), GOLD)


def scissors(w):
    w.part = "great pair of scissors"; c = np.array([-150.0, -300.0, 590.0]); n = W.unit(np.array([-0.15, -0.1, 1.0]))
    for q, (a, out) in enumerate(((0.52, 0), (0.10, 30))):
        g = np.array([math.cos(a), math.sin(a), 0.0]); g = W.unit(g - n * (g @ n)); o = c + n * out; s = np.cross(n, g)
        for i in range(5):
            w.plate(o + g * (38 + 52 * i), n, g, (44 - 6 * i, 14, 50), JADE)
        for i in range(3):
            w.plate(o - g * (34 + 48 * i) + s * (6 * i * (1 if q else -1)), n, g, (28, 16, 45), RUBY)
        w.ring(o - g * 222 + s * (26 if q else -26), n, 54, 20, 18, 16, RUBY)
    w.ring(c + n * 52, n, 13, 14, 13, 8, GOLD)


def onion(w, b, r, T):
    w.part = "tower with an onion on it"
    for y in range(4):
        w.ring(b + UP * (30 + 58 * y), UP, r * 0.86, 55, 20, 11, W.BLUE)
    for q, (h, k) in enumerate(((262, 0.92), (290, 1.24), (322, 1.36), (354, 1.16), (384, 0.76), (412, 0.38))):
        w.ring(b + UP * h, UP, r * k, 32, 18, max(6, int(12 * k)), T if q % 2 else (GOLD if T != GOLD else RUBY))
    w.plate(b + UP * 462, Z, UP, (9, 9, 66), GOLD); w.plate(b + UP * 474, Z, X, (8, 8, 40), GOLD)


def city(w):
    r = np.random.default_rng(44)
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 80.0 * i + 40 * (j % 2), 80.0 * j
            if x * x + z * z < 870 ** 2:
                w.part = "snow"; w.plate(np.array([x, FL - 14 + 5 * r.random(), z]), W.unit(UP + 0.06 * r.normal(size=3)), Z, (77, 14, 77), W.BLUE)
    w.part = "city wall"; n = 42
    for i in range(n):
        a = math.tau * i / n
        if math.sin(a) > 0.76:
            continue
        for y in range(4):
            w.plate(on_(a + 0.5 * (y % 2) * math.tau / n, FL + 28 + 56 * y, 990), on_(a, 0, 1), on_(a + 1.57, 0, 1), (53, 30, math.tau * 990 / n * 0.95), JADE if (i + 2 * y) % 4 == 0 else W.BLUE)
        w.part = "tooth of the wall"
        for e in (-1, 1):
            w.plate(on_(a, FL + 262, 985) + on_(a + 1.57, 0, 20 * e), on_(a, 0, 1), W.unit(UP + on_(a + 1.57, 0, 0.28 * e)), (28, 20, 72), W.BLUE)
        w.part = "city wall"
    for a, R, k, T in ((0.22, 880, 70, JADE), (0.58, 860, 56, GOLD), (2.56, 860, 60, RUBY), (2.92, 880, 74, GOLD), (3.6, 880, 60, JADE), (5.8, 880, 60, RUBY), (4.3, 880, 70, GOLD), (5.0, 880, 66, JADE)):
        onion(w, on_(a, FL, R), k, T)


def bearded(w, c, f, T, k=1.0, beard=True, hat=True):
    folk(w, c, f, T, k, GOLD, ((0.4, -0.7), (0.5, -0.2)), W.BLUE); s = np.cross(UP, f)
    if hat:
        w.ring(c + UP * 144 * k, UP, 22 * k, 24 * k, 13 * k, 8, RUBY if T != RUBY else W.BLUE)
    if beard:
        for q in (-1, 0, 1):
            w.plate(c + UP * (92 - 6 * (q == 0)) * k + f * 27 * k + s * 12 * q * k, W.unit(f + s * 0.2 * q), UP, (11 * k, 11 * k, (52 + 14 * (q == 0)) * k), RUBY if T != RUBY else W.BLUE)


def everybody(w):
    w.part = "man with a beard, waiting"
    for q in range(6):
        c = np.array([330.0 - 12 * q, FL + 2, 420.0 + 78 * q]); bearded(w, c, W.unit(np.array([-0.9, 0, 0.35])), (JADE, W.BLUE, RUBY)[q % 3], 0.95 + 0.06 * (q % 3))
    w.part = "goat in the line"; c = np.array([236.0, FL + 2, 800.0]); f = W.unit(np.array([-1.0, 0, 0.1])); s = np.cross(UP, f); w.plate(c + UP * 58, UP, f, (38, 40, 84), W.BLUE); h = c + f * 58 + UP * 98; w.plate(h, W.unit(UP + f * 0.4), f, (24, 26, 46), W.BLUE); w.plate(h + f * 10 - UP * 34, f, UP, (13, 9, 42), RUBY); w.plate(c + f * 40 + UP * 78, W.unit(f - UP * 0.5), UP, (22, 20, 28), W.BLUE)
    for e in (-1, 1):
        w.rod([h - f * 8 + s * 9 * e + UP * 14, h - f * 20 + s * 13 * e + UP * 42, h - f * 42 + s * 17 * e + UP * 50], 9, 9, 28, GOLD, normal=s); w.plate(h - f * 12 + s * 22 * e + UP * 4, UP, s, (11, 6, 22), W.BLUE)
        for x in (-30, 30):
            w.plate(c + f * x + s * 13 * e + UP * 18, f, UP, (10, 10, 36), W.BLUE)
    w.part = "very tall tsar"; c = np.array([-20.0, FL + 2, 700.0]); f = W.unit(np.array([0.95, 0, 0.3])); s = np.cross(UP, f); folk(w, c, f, JADE, 1.62, GOLD, ((0.8, 0.6), (0.6, -0.4)), RUBY); w.plate(c + UP * 236, UP, f, (76, 11, 84), RUBY); w.plate(c + UP * 248, UP, f, (46, 13, 46), RUBY); p = c + f * 128 + UP * 190
    w.part = "his own scissors"
    for e in (-1, 1):
        w.plate(p + f * 36 + UP * 13 * e, s, W.unit(f + UP * 0.4 * e), (8, 6, 60), JADE); w.ring(p - f * 12 - UP * 13 * e, s, 10, 7, 6, 8, GOLD)
    w.part = "barber in an apron"; c = np.array([-150.0, FL + 2, 800.0]); f = W.unit(np.array([0.9, 0, -0.4])); folk(w, c, f, RUBY, 1.05, GOLD, ((0.9, 0.3), (0.8, 0.6)), W.BLUE); w.plate(c + f * 26 + UP * 52, f, UP, (44, 5, 64), W.BLUE)
    w.part = "basket full of beards"; r = np.random.default_rng(9)
    for x, z in ((60, 830), (-60, 860), (130, 640)):
        c = np.array([float(x), FL, float(z)])
        for y in range(2):
            w.ring(c + UP * (13 + 25 * y), UP, 34 + 5 * y, 23, 9, 11, GOLD)
        for i in range(12):
            a = 2.4 * i; w.plate(c + on_(a, 58 + 9 * (i % 3), 6 + 2.2 * i), W.unit(UP + on_(a, 0, 0.6)), W.unit(on_(a, 0, 1) + 0.3 * r.normal(size=3)), (13, 9, 40), RUBY)
    w.part = "table with a box of coins"; c = np.array([-340.0, FL, 600.0]); w.plate(c + UP * 62, UP, X, (92, 11, 190), RUBY)
    for x in (-80, 80):
        for z in (-34, 34):
            w.plate(c + X * x + Z * z + UP * 28, Z, UP, (13, 13, 55), RUBY)
    w.plate(c + UP * 80 + X * 44, UP, X, (48, 24, 64), JADE)
    for q in range(8):
        w.ring(c + UP * (71 + 8 * (q % 4)) + X * (-20 - 34 * (q // 4)) + Z * 14, UP, 9, 6, 8, 7, GOLD)
    w.part = "clerk"; folk(w, c - Z * 74 + X * 10, Z, W.BLUE, 1.0, GOLD, ((0.7, 0.0), (0.7, 0.2)), W.BLUE); w.plate(c - Z * 74 + X * 10 + UP * 148, UP, Z, (46, 13, 46), RUBY)
    w.part = "great copper token"; c = np.array([-500.0, FL + 172, 470.0]); f = W.unit(np.array([0.55, 0, 0.9])); s = np.cross(UP, f)
    for i in range(70):
        t = math.sqrt((i + 0.5) / 70); a = 2.399963 * i; w.plate(c + (s * math.cos(a) + UP * math.sin(a)) * 126 * t, f, UP, (27, 16, 27), GOLD)
    w.ring(c, f, 148, 34, 22, 30, GOLD); w.part = "beard on the token"; w.plate(c + f * 20 + UP * 34, f, UP, (24, 20, 66), RUBY); w.plate(c + f * 20 - UP * 8, f, s, (17, 18, 40), RUBY)
    for e in (-1, 1):
        w.plate(c + f * 18 + s * 38 * e - UP * 22, f, W.unit(s - UP * 0.35 * e), (17, 14, 50), RUBY)
    for q in range(-3, 4):
        w.plate(c + f * 18 + s * 20 * q - UP * (72 - 3 * q * q), f, W.unit(UP - s * 0.12 * q), (16, 14, 64 - 5 * abs(q)), RUBY)
    w.plate(c - UP * 160, UP, s, (70, 24, 130), W.BLUE)
    w.part = "man with no beard, going out"
    for q, (x, z) in enumerate(((-250, 830), (-350, 780), (-440, 700))):
        c = np.array([float(x), FL + 2, float(z)]); f = W.unit(np.array([-0.8, 0, 0.35])); bearded(w, c, f, (RUBY, W.BLUE, JADE)[q], 1.0, False); w.plate(c + f * 24 + UP * 54, f, UP, (20, 10, 34), RUBY if q else JADE)
    w.part = "guard with a long axe"
    for a in (0.86, 2.30):
        c = on_(a, FL + 2, 800); f = -on_(a, 0, 1); s = np.cross(UP, f); folk(w, c, f, JADE, 1.1, GOLD, ((0.4, 0.4), (0.3, -0.8)), RUBY); w.ring(c + UP * 156, UP, 22, 22, 11, 8, RUBY); p = c + f * 50 + s * 24; w.plate(p + UP * 116, f, UP, (9, 9, 232), GOLD); w.plate(p + UP * 196 + s * 24, f, UP, (40, 7, 66), W.BLUE)
    w.part = "sledge with a bear in it"; c = np.array([460.0, FL, 640.0]); f = W.unit(np.array([0.1, 0, 1.0])); s = np.cross(UP, f)
    for e in (-1, 1):
        w.rod([c - f * 90 + s * 34 * e + UP * 9, c + f * 80 + s * 34 * e + UP * 9, c + f * 112 + s * 34 * e + UP * 40], 11, 9, 58, GOLD, normal=s)
    w.plate(c + UP * 34, UP, f, (82, 11, 170), RUBY); w.plate(c - f * 78 + UP * 74, f, UP, (82, 11, 70), RUBY); b = c - f * 22 + UP * 42; w.ring(b + UP * 34, UP, 34, 58, 22, 11, W.BLUE); w.plate(b + UP * 86, UP, f, (52, 46, 50), W.BLUE); w.plate(b + UP * 80 + f * 34, f, UP, (24, 20, 20), GOLD)
    for e in (-1, 1):
        w.plate(b + UP * 116 + s * 20 * e, f, UP, (15, 9, 15), W.BLUE)
    w.part = "crow"; r = np.random.default_rng(4)
    for q in range(9):
        a = 0.3 + 0.32 * q; c = on_(a, 330 + 70 * math.sin(3 * q), 800); g = on_(a + 1.57, 0, 1); w.plate(c, UP, g, (12, 11, 32), RUBY)
        for e in (-1, 1):
            w.plate(c + on_(a, 0, 23 * e) + UP * 9, W.unit(UP - on_(a, 0, 0.5 * e)), on_(a, 0, 1), (15, 6, 34), RUBY)
    w.part = "falling snow"
    for q in range(120):
        a = r.uniform(0, math.tau); y = r.uniform(-450, 820); R = r.uniform(620, 1000)
        if y * y + R * R < 1120 ** 2 and not (math.sin(a) > 0.7 and abs(y) < 420):
            w.plate(on_(a, y, R), W.unit(r.normal(size=3)), UP, (10, 5, 10), W.BLUE)


def build(w):
    face(w)
    scissors(w)
    everybody(w)
    city(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "skin of the face", "hair", "fur hat", "eye", "eyebrow", "nose", "moustache", "mouth", "half of a beard", "stubble", "great pair of scissors", "tower with an onion on it", "snow", "city wall", "tooth of the wall", "man with a beard, waiting", "goat in the line", "very tall tsar", "his own scissors", "barber in an apron", "basket full of beards", "table with a box of coins", "clerk", "great copper token", "beard on the token", "man with no beard, going out", "guard with a long axe", "sledge with a bear in it", "crow", "falling snow")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Swings", "membrane": "Alittleoffthetop", "cytoplasm": ("Shaving", "streams"), "sky": "Atouchoffthetop"}
FLORA = [
    {"species": "BeardLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "OldManCactus", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.51},
    {"species": "Birch", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "MuskOx", "element": "Mass", "count": 4},
    {"species": "Bactrianus", "element": "Time", "count": 2},
    {"species": "Goose", "element": "Charge", "count": 4},
    {"species": "Walrus", "element": "Space", "count": 3},
]
HIVES = []
