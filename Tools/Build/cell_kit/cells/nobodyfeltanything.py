"""A courtyard in Luoyang, in China, in the year 138, and one of the balls has dropped."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "nobodyfeltanything"
SEED = 5287
NAME = "Nobody Had Felt Anything"
DESCRIPTION = "It was a bronze jar, as wide as a man can reach, and it stood in a yard. There were eight dragons on it, head down, looking every way there is, and each of them had a ball in its mouth. Under each dragon there was a toad, with its mouth open. That is all it did. It stood there. The man who made it said that if the ground shook anywhere, even a very long way off, then the dragon on that side would let go. Everybody was polite about it. Then one day there was a clang. The one on the west had dropped its ball in the toad. Nobody had felt anything. The tea had not moved. So they went and found him, and told him, in a kind sort of a way, that it was not working. He looked at the toad. He did not say very much. Three days later a man came in on a horse, and he had not slept, and he said that there had been an earthquake, a terrible one, four hundred miles away, in the west. After that they wrote down whenever it went. Nobody knows what was inside. It got lost, and people have been trying to make another one ever since. The core is the jar. Seven of them are still waiting."
ORIGIN = {
    "maker": "a man who was used to not being believed",
    "today": "if it says that something has happened then go and find out before you laugh",
    "needs": "a huge bronze jar with bands of clouds and mountains on it and a lid with a knob, eight dragons climbing down it with their tails up, each with a ball in its jaws, and one with its jaws open and nothing in them, eight fat toads sitting round underneath with their mouths wide open, and one that has got the ball, a courtyard with red pillars and turned-up roofs in two rows, paper lanterns hanging quite straight, two officials laughing behind their sleeves, the man who made it, looking at the toad, a table with tea on it that has not spilled, and a long way off round the other side a road with a very tired man on a horse, and behind him some houses that have fallen down",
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
WEST = 3


def jar(w):
    def skin(x, y, d):
        if abs(d[1]) < 0.10:
            return W.BLUE
        if d[1] < -0.62:
            return RUBY if math.sin(math.atan2(d[0], d[2]) * 9) > 2.4 * (-d[1] - 0.82) * 2 else W.BLUE
        if d[1] > 0.55:
            return GOLD if math.sin(math.atan2(d[0], d[2]) * 10 + 9 * d[1]) > 0.25 else W.BLUE
        return W.BLUE
    w.part = "bronze jar"; coat(w, skin, 1050, 486, size=(48, 15, 66)); w.part = "band round the jar"
    for y, T in ((0.50, GOLD), (-0.58, GOLD), (0.17, RUBY), (-0.17, RUBY)):
        q = math.sqrt(1 - y * y); m = int(q * 62)
        for i in range(m):
            a = math.tau * i / m; d = np.array([q * math.cos(a), y, q * math.sin(a)]); w.plate(d * 511, d, np.cross(UP, d), (28, 24, math.tau * 511 * q / m * 0.96), T)
    w.part = "lid with a knob"
    for i, (y, R, T) in enumerate(((520, 176, GOLD), (552, 190, W.BLUE), (586, 150, W.BLUE), (616, 96, RUBY))):
        w.ring(UP * y, UP, R, 30, 34, int(R / 7), T)
    ball(w, UP * 676, 46, UP, GOLD, 22, 14); w.part = "foot of the jar"
    for i, (y, R) in enumerate(((-520, 170), (-552, 200))):
        w.ring(UP * y, UP, R, 30, 36, int(R / 7), GOLD if i else W.BLUE)


def dragon(w, i):
    """head down on the jar: a long back with a fin, four legs, jaws with a ball in them"""
    a = math.tau * (i + 0.5) / 8; o = on_(a, 0, 1); s = on_(a + 1.5708, 0, 1); T = JADE if i != WEST else RUBY
    B = [o * math.cos(g) * r_ + UP * math.sin(g) * r_ + s * sw for g, r_, sw in ((1.02, 530, 46), (0.88, 552, 60), (0.74, 548, 30), (0.60, 542, -24), (0.45, 546, -50), (0.30, 552, -30), (0.15, 556, 8), (0.0, 572, 16), (-0.10, 610, 4), (-0.13, 650, 0))]
    w.part = "dragon climbing down"; m = len(B) - 1
    for q in range(m):
        A, C = B[q], B[q + 1]; d = W.unit(C - A); k = (0.35, 0.55, 0.8, 1, 1, 1, 0.95, 0.85, 0.8)[q]; n = W.unit(A + C); n = W.unit(n - d * float(n @ d)); L = float(np.linalg.norm(C - A))
        for v in range(2):
            c = A + (C - A) * (v + 0.5) / 2; w.plate(c, n, d, (52 * k, 38 * k, L * 0.47), T if v else W.BLUE)
            if q < 8:
                w.plate(c + n * 28 * k, np.cross(n, d), W.unit(n - d * 0.5), (12, 8, 24), GOLD)
        if q in (3, 6):
            for e in (-1, 1):
                x = np.cross(n, d) * e; w.rod([A + x * 26, A + x * 62 + d * 22, A + x * 78 - n * 8 + d * 54], 17, 15, 34, T, normal=n)
                for z in (-1, 0, 1):
                    w.plate(A + x * (78 + 8 * z) - n * 10 + d * 72, n, d, (6, 8, 19), GOLD)
    H = B[-1] + o * 34 + UP * -4; gone = i == WEST; w.part = "head of a dragon"; w.plate(H, UP, o, (66, 40, 72), T); w.plate(H + o * 62 + UP * 16, W.unit(UP + o * 0.1), o, (48, 20, 66), T); w.plate(H + o * 90 + UP * 32, UP, s, (17, 13, 38), GOLD); j = W.unit(o - UP * (1.05 if gone else 0.62)); w.plate(H - UP * 24 + j * 52, W.unit(np.cross(j, s)), j, (42, 14, 74), T)
    for e in (-1, 1):
        w.ring(H + s * 35 * e + UP * 10 + o * 12, s, 12, 8, 7, 8, GOLD); w.rod([H + s * 21 * e + UP * 24 - o * 14, H + s * 36 * e + UP * 58 - o * 38, H + s * 34 * e + UP * 80 - o * 70], 11, 10, 28, GOLD, normal=s); w.rod([H + o * 86 + s * 24 * e + UP * 16, H + o * 118 + s * 52 * e + UP * 24, H + o * 132 + s * 66 * e - UP * 14], 6, 6, 26, GOLD, normal=UP)
        for z in range(3):
            w.plate(H + o * (48 + 18 * z) + s * 20 * e + UP * 0, o, UP, (7, 7, 13), W.BLUE)
    if not gone:
        w.part = "ball in its jaws"; ball(w, H + o * 60 - UP * 21, 19, UP, GOLD, 15, 11)
    return a, H


def toad(w, i, a, H):
    o = on_(a, 0, 1); s = on_(a + 1.5708, 0, 1); f = -o; c = on_(a, FL, 760); T = GOLD if i == WEST else JADE; w.part = "toad with its mouth open"
    for q, (x, y, b, h) in enumerate(((-52, 30, 96, 52), (-18, 40, 122, 72), (18, 46, 128, 76))):
        w.plate(c + f * x + UP * y, f, s, (h, 33, b), T if q % 2 else W.BLUE)
    w.plate(c + f * 52 + UP * 28, W.unit(UP + f * 0.15), s, (66, 24, 122), T); w.plate(c + f * 28 + UP * 100, W.unit(UP * 0.62 - f), s, (76, 20, 112), T); w.part = "inside of the mouth"; w.plate(c + f * 66 + UP * 56, W.unit(UP + f * 0.1), f, (88, 9, 50), RUBY); w.part = "toad with its mouth open"
    for e in (-1, 1):
        ball(w, c + s * 42 * e + UP * 138 - f * 2, 19, UP, W.BLUE, 14, 9); w.plate(c + s * 46 * e + UP * 142 + f * 17, f, UP, (13, 7, 17), RUBY)
        w.rod([c + s * 62 * e + f * 30 + UP * 40, c + s * 88 * e + f * 44 + UP * 30, c + s * 82 * e + f * 70 + UP * 7], 22, 19, 32, T, normal=UP); w.rod([c + s * 60 * e - f * 44 + UP * 36, c + s * 100 * e - f * 30 + UP * 52, c + s * 100 * e - f * 2 + UP * 9], 26, 22, 36, T, normal=UP)
    for z in range(6):
        w.plate(c + s * (17 * z - 42) - f * (20 + 16 * (z % 2)) + UP * (84 - 4 * abs(z - 2.5)), UP, s, (12, 10, 12), RUBY)
    if i == WEST:
        w.part = "ball that dropped"; ball(w, c + f * 56 + UP * 72, 22, UP, JADE, 16, 13)


def yard(w):
    r = np.random.default_rng(138); w.part = "stone of the yard"
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, z = 94.0 * i + 47 * (j % 2), 94.0 * j
            if x * x + z * z < 880 ** 2:
                w.plate(np.array([x, FL - 13, z]), UP, Z, (90, 18, 90), W.BLUE)
    n = 22
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        if math.sin(a) > 0.74 or (-1.9 < math.atan2(math.sin(a), math.cos(a)) < -1.2):
            continue
        o, s = on_(a, 0, 1), on_(a + 1.5708, 0, 1); w.part = "red pillar"
        for q in range(6):
            w.ring(on_(a, FL + 38 + 70 * q, 905), UP, 20, 67, 11, 8, RUBY)
        w.part = "turned-up roof"; wd = math.tau * 905 / n
        for lv, (y, R, L) in enumerate(((FL + 450, 860, 1.0), (FL + 610, 890, 0.86))):
            for e in (-1, 1):
                for q in range(3):
                    p = on_(a, y + (0, 26, 66)[q], R - 74 + 46 * q) + s * e * wd * 0.25 * L; w.plate(p, W.unit(UP - o * (0.25 + 0.38 * q)), s, (52, 14, wd * 0.49 * L), JADE if (q + lv) % 2 else W.BLUE)
            w.plate(on_(a, y + 8, R - 104), W.unit(UP + o * 0.8), s, (30, 13, wd * 0.5), GOLD)
            for q in range(4):
                w.plate(on_(a, y - 34, R + 10) + s * wd * 0.24 * (q - 1.5), o, UP, (30, 20, 44), GOLD if q % 2 else RUBY)
        w.part = "paper lantern"
        if i % 2:
            p = on_(a, FL + 356, 806); w.plate(p + UP * 62, o, UP, (5, 5, 52), W.BLUE)
            for q in range(3):
                w.ring(p + UP * (24 - 24 * q), UP, (22, 28, 22)[q], 22, 8, 9, GOLD if q != 1 else RUBY)
            w.plate(p - UP * 56, o, UP, (10, 10, 34), RUBY)


def people(w):
    w.part = "official laughing behind a sleeve"
    for x, z, T in ((-370.0, 640.0, RUBY), (-280.0, 690.0, W.BLUE)):
        c = np.array([x, FL, z]); f = W.unit(np.array([0.8, 0, 0.5 if x < -300 else 0.2])); s = np.cross(UP, f); man(w, c, f, T, 0.92, GOLD, ((0.45, 0.75), (0.3, -0.4)), T if T != W.BLUE else JADE); w.plate(c + f * 46 - s * 16 + UP * 142, f, UP, (52, 11, 66), JADE if T == RUBY else RUBY); w.plate(c + UP * 200, UP, f, (40, 17, 40), JADE); w.plate(c + UP * 206, UP, s, (10, 9, 120), JADE)
    w.part = "man who made it"; c = np.array([110.0, FL, 700.0]); f = W.unit(np.array([0.75, 0, 0.1])); man(w, c, f, JADE, 0.92, GOLD, ((0.25, -0.5), (0.25, -0.5)), W.BLUE); w.plate(c + UP * 200, UP, f, (34, 34, 34), RUBY)
    for q in range(3):
        w.plate(c + f * (28 + 3 * q) + UP * (134 - 17 * q), f, UP, (17 - 4 * q, 7, 17), W.BLUE)
    w.part = "table with tea on it"; c = np.array([-120.0, FL, 760.0]); w.plate(c + UP * 58, UP, X, (96, 12, 172), RUBY)
    for x in (-70, 70):
        for z in (-34, 34):
            w.plate(c + X * x + Z * z + UP * 26, X, UP, (12, 12, 52), RUBY)
    w.part = "tea that has not spilled"
    for q in range(3):
        p = c + X * (-58 + 38 * q) + Z * 12; w.ring(p + UP * 76, UP, 11, 17, 6, 8, GOLD); w.plate(p + UP * 78, UP, X, (15, 6, 15), JADE)
    p = c + X * 58; w.ring(p + UP * 84, UP, 20, 32, 10, 10, JADE); w.plate(p + UP * 104, UP, X, (32, 8, 32), JADE); w.rod([p + X * 22 + UP * 80, p + X * 44 + UP * 98], 9, 9, 24, JADE, normal=Z)
    w.part = "road"; r = np.random.default_rng(3)
    for i in range(5):
        for v in (-1, 0, 1):
            w.plate(np.array([92.0 * v, FL + 8, -540.0 - 78 * i]), UP, Z, (88, 16, 74), GOLD)
    w.part = "tired man on a horse"; c = np.array([0.0, FL + 16, -640.0]); f = Z; s = X
    for q in range(3):
        w.plate(c + f * (-46 + 44 * q) + UP * 104, f, UP, (56, 40, 54), RUBY)
    w.rod([c + f * 64 + UP * 116, c + f * 98 + UP * 142, c + f * 134 + UP * 128], 32, 28, 36, RUBY, normal=s)
    for e in (-1, 1):
        for x in (-48, 44):
            w.rod([c + f * x + s * 16 * e + UP * 74, c + f * (x + 9) + s * 16 * e + UP * 36, c + f * x + s * 16 * e], 14, 14, 36, RUBY, normal=s)
        w.rod([c + s * 24 * e + UP * 130, c + s * 36 * e + f * 14 + UP * 86], 15, 14, 34, W.BLUE, normal=f)
    w.plate(c + UP * 160 + f * 10, W.unit(UP * 0.35 + f), UP, (44, 28, 58), JADE); w.plate(c + UP * 198 + f * 34, W.unit(f), UP, (30, 29, 32), GOLD); w.part = "house that has fallen down"
    for x, z in ((-250.0, -760.0), (240.0, -770.0), (-120.0, -900.0), (120.0, -890.0)):
        for q in range(16):
            v = r.normal(size=3); w.plate(np.array([x + r.uniform(-74, 74), FL + 14 + 20 * (q % 4), z + r.uniform(-50, 50)]), W.unit(v + UP), W.unit(r.normal(size=3)), (34, 13, 74), (W.BLUE, RUBY, W.BLUE, JADE)[q % 4])


def build(w):
    jar(w)
    for i in range(8):
        toad(w, i, *dragon(w, i))
    people(w)
    yard(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bronze jar", "band round the jar", "lid with a knob", "foot of the jar", "dragon climbing down", "head of a dragon", "ball in its jaws", "toad with its mouth open", "inside of the mouth", "ball that dropped", "stone of the yard", "red pillar", "turned-up roof", "paper lantern", "official laughing behind a sleeve", "man who made it", "table with tea on it", "tea that has not spilled", "road", "tired man on a horse", "house that has fallen down")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bud", "membrane": "Paperdragon", "cytoplasm": ("Petal", "even"), "sky": "Pagodas"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "WaterStrider", "element": "Mass", "count": 4},
    {"species": "Flounder", "element": "Time", "count": 4},
    {"species": "Spoonbill", "element": "Charge", "count": 4},
    {"species": "Dragonfly", "element": "Space", "count": 4},
]
HIVES = []
