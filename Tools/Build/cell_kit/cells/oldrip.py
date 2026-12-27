"""The corner of a courthouse in Eastland, in Texas, in February 1928, with the rest of the courthouse gone."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "oldrip"
SEED = 5386
NAME = "They Took the Wall Down and He Was Asleep in It"
DESCRIPTION = "In 1897 they built a courthouse, and the first stone was hollow, for putting things in. They put in a Bible, and a newspaper, and some coins. The county clerk's boy had a horned toad with him, and one thing led to another. Then they put the lid on and built three floors on top. Thirty-one years later the courthouse was coming down, and somebody remembered, and three thousand people came to look. The lid came off. There was the Bible. There was the newspaper. A man put his hand in and held up something flat and dusty by one back leg, and the other back leg moved. After that he went on a tour. He met the president, who came out of a meeting to look at him, and neither of them said anything, which was usual for both. Scientists say it cannot have happened. The core is the toad. He is not a toad either."
ORIGIN = {
    "maker": "a county clerk, his boy and a lot of stone",
    "today": "do not wake him all at once",
    "needs": "a horned toad as big as a hill just opening one eye with a crown of horns and a fringe of spikes, the hollow stone he was in with its lid hanging from a crane, courses of cut stone broken off all round, a Bible, a newspaper, coins, a bottle with some of it gone, a man with a pick, a preacher with his hand up, a judge on a chair, a boy who has grown up and brought his own boy, people on each other's shoulders, a band with a tuba, a president with a hat and nothing to say, a scientist shaking his head, a reporter running for the telephone, a photographer under a cloth, a clock that stopped, a steam shovel, ants who have been waiting for thirty-one years, cactuses, a hen, a star on a pole, and dust",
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

def leafy(w, c, r, n, T, k=1.0, every=0, U=GOLD):
    """A round bush of leaves: n leaves, each tipped its own way, and one in every so many in another team."""
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; m = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([m * math.cos(t), y, m * math.sin(t)]); w.plate(c + d * r, W.unit(d + 0.25 * np.array([math.sin(3 * i), math.cos(5 * i), math.sin(7 * i)])), W.unit(np.cross(d, UP) + 0.01 * X), (24 * k, 8 * k, 34 * k), U if every and i % every == every - 1 else T)
def orb(w, c, R, n, T, thick=12, k=1.0):
    for i in range(n):
        v = 1 - 2 * (i + 0.5) / n; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([m * math.cos(a), v, m * math.sin(a)]); size = np.asarray(R, float).max() * 3.1 / math.sqrt(n) * k; w.plate(c + d * R, d, W.unit(np.cross(d, UP) + 0.01 * X), (size, thick, size), T)


FLOOR = -640.0


def spike(w, p, g, long, wide, T, n=3):
    g = W.unit(g); s = W.unit(np.cross(g, Z + 0.1 * X)); u = np.cross(g, s)
    for k in range(n):
        m = wide * (1 - 0.86 * (k + 0.5) / n); w.plate(p + g * long * (k + 0.5) / n, s, g, (m, m, long / n - 3), T)


def toad(w):
    """The core is his head: scales in rows, one eye open, one shut, a wide mouth, and horns that go back from the brow."""
    N = 520
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); pale = v < -0.30; w.part = "throat of the toad" if pale else "horned toad"; w.plate(d * 487, W.unit(d + UP * 0.10), W.unit(np.cross(d, UP) + 0.01 * X), (54, 14, 54), W.BLUE if pale else GOLD if (i * 5) % 9 else RUBY)
    w.part = "eye that is open"; d = W.unit(np.array([0.44, 0.24, 0.86])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 525; w.ring(c, d, 98, 50, 26, 22, RUBY); w.ring(c + d * 18, d, 66, 16, 36, 15, W.BLUE); w.plate(c + d * 22, d, u, (62, 22, 64), W.BLUE); w.plate(c + d * 36 + u * 4, d, u, (24, 16, 86), RUBY); w.part = "eye that is shut"; d = W.unit(np.array([-0.44, 0.22, 0.86])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 522
    for q in range(5):
        w.plate(c + u * (52 - 26 * q) + d * (8 - 3.5 * (q - 2) ** 2), W.unit(d + u * 0.18 * (2 - q)), s, (24, 24, 140 - 10 * (q - 2) ** 2), JADE if q % 2 else GOLD)
    for q in range(11):
        t = q / 5 - 1; w.plate(c + s * 80 * t - u * (66 - 36 * t * t) + d * 14, d, W.unit(s + u * 0.75 * t), (17, 24, 23), RUBY)
    w.part = "mouth of the toad"
    for q in range(27):
        t = q / 13 - 1; p = np.array([0.80 * t, -0.27 + 0.13 * t * t + 0.02 * math.cos(9 * t), 0]); p[2] = math.sqrt(max(0.05, 1 - p[0] ** 2 - p[1] ** 2)); w.plate(p * 524, p, W.unit(np.array([1, 0.30 * t, -p[0] / p[2]])), (28, 36, 33), RUBY)
    w.part = "nose of the toad"
    for e in (-1, 1):
        d = W.unit(np.array([0.09 * e, 0.02, 1])); w.ring(d * 512, d, 21, 17, 12, 8, RUBY)
    w.part = "horn of the toad"
    for q in range(9):
        t = (q - 4) / 4; a = math.pi / 2 - 1.28 * t; big = 1.0 + 0.55 * (abs(q - 4) in (1, 2)); p = np.array([math.cos(a) * 0.93, math.sin(a) * 0.93, 0.30]) * 512; g = np.array([math.cos(a), math.sin(a) + 0.2, -0.05]); spike(w, p, g, 190 * big, 96, W.BLUE if q % 2 else JADE, 4)
    w.part = "fringe of spikes"
    for e in (-1, 1):
        for row in range(2):
            for q in range(8):
                y = 60 - 62 * q; r = math.sqrt(max(0, 1 - (y / 490) ** 2)); d = np.array([r * e * math.cos(0.28 + 0.34 * row), y / 490, r * math.sin(0.28 + 0.34 * row)]); spike(w, d * 512, W.unit(d + np.array([0.5 * e, -0.15, 0.2])), 92 - 18 * row, 36, JADE if (q + row) % 2 else W.BLUE, 2)
    w.part = "hand of the toad"
    for e in (-1, 1):
        w.rod([np.array([430.0 * e, -330, 210]), np.array([530.0 * e, -470, 330]), np.array([440.0 * e, FLOOR + 40, 470])], 92, 80, 74, GOLD, normal=Z, taper=lambda t: 1 - 0.35 * t)
        for q in range(5):
            b = 0.35 + 0.5 * q; g = np.array([math.cos(b) * e, 0, math.sin(b)]); o = np.array([440.0 * e, FLOOR + 22, 480]); w.plate(o + g * 66, UP, g, (22, 22, 84), GOLD); w.plate(o + g * 122, UP, g, (12, 13, 28), RUBY)


def stones(w):
    """The hollow stone, and the wall it was the corner of, broken off all round."""
    w.part = "hollow stone he was in"
    for k in range(9):
        R = 40 + 74.0 * k; n = max(5, int(R * math.tau / 96))
        for q in range(n):
            a = math.tau * (q + 0.5 * (k % 2)) / n; w.plate(on_(a, FLOOR - 9, R), UP, on_(a + 1.57, 0, 1), (70, 16, R * math.tau / n - 5), W.BLUE)
    r = np.random.default_rng(17); w.part = "broken wall of the courthouse"
    for k in range(11):
        y = FLOOR + 38 + 92.0 * k; n = 34
        for q in range(n):
            a = math.tau * (q + 0.5 * (k % 2)) / n; front = abs((a - math.pi / 2 + math.pi) % math.tau - math.pi); top = 1 + 9.5 * min(1, max(0, front - 0.95) / 1.2) + 1.6 * math.sin(3.1 * a) + r.uniform(-0.6, 0.6); R = 790
            if k < top and front > 0.95:
                p = on_(a, y, R)
                if np.linalg.norm(p) < 1085:
                    w.plate(p, on_(a, 0, 1), UP, (R * math.tau / n - 6, 74, 86), RUBY if (q * 5 + k * 7) % 11 == 0 else W.BLUE); w.plate(on_(a, y, R - 44), on_(a, 0, 1), UP, (R * math.tau / n - 40, 10, 54), GOLD if (q + k) % 3 == 0 else W.BLUE)
    w.part = "stone lying about"
    for q in range(16):
        a = 0.75 + 1.65 * q / 15; R = 800 + 60 * (q % 2); w.plate(on_(a, FLOOR + 14 + 6 * (q % 3), R), W.unit(UP + r.normal(size=3) * 0.25), on_(a + 1.2 * r.uniform(), 0, 1), (70, 46, 104), W.BLUE if q % 4 else RUBY)
    w.part = "lid of the stone"; c = np.array([330.0, 640.0, 470.0]); f = W.unit(np.array([0.25, 0.35, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for i in range(-2, 3):
        for j in range(-1, 2):
            w.plate(c + s * 74 * i + u * 74 * j, f, s, (70, 46, 70), W.BLUE if (i + j) % 2 else GOLD)
    w.part = "crane"; top = np.array([560.0, 900.0, 200.0])
    for e in (-1, 1):
        w.plate(c + s * 90 * e + (top - c) * 0.36, Z, W.unit(top - c - s * 90 * e), (8, 8, 180), GOLD)
    w.rod([np.array([800.0, FLOOR, 330.0]), np.array([760.0, 100.0, 290.0]), top], 36, 36, 84, RUBY, normal=Z)


def box(w):
    y = FLOOR; w.part = "Bible out of the stone"; c = np.array([-130.0, y + 22, 560.0]); w.plate(c, UP, W.unit(X + Z * 0.3), (84, 34, 112), RUBY); w.plate(c + UP * 21, UP, W.unit(X + Z * 0.3), (17, 8, 60), GOLD); w.plate(c + UP * 22, UP, W.unit(Z - X * 0.3), (15, 7, 44), GOLD); w.part = "newspaper out of the stone"; c = np.array([60.0, y + 8, 590.0])
    for e in (-1, 1):
        w.plate(c + X * 44 * e + UP * 8, W.unit(UP + X * 0.25 * e), Z, (84, 6, 116), W.BLUE)
        for q in range(4):
            w.plate(c + X * 44 * e + UP * 17 + Z * (24 * q - 40), W.unit(UP + X * 0.25 * e), X, (7, 6, 60 - 13 * (q % 2)), GOLD)
    w.part = "coin out of the stone"
    for q in range(12):
        a = 1.9 * q; w.ring(np.array([-20.0, y + 7 + 9 * (q % 3), 470.0]) + on_(a, 0, 17 + 6 * q), UP, 13, 7, 12, 6, GOLD)
    w.part = "bottle with some of it gone"; c = np.array([210.0, y, 530.0]); w.ring(c + UP * 40, UP, 25, 74, 10, 9, JADE); w.ring(c + UP * 92, UP, 11, 30, 8, 6, JADE); w.plate(c + UP * 113, UP, X, (17, 15, 17), GOLD)


def crowd(w):
    y = FLOOR; r = np.random.default_rng(6); w.part = "man with a pick"; c = np.array([-330.0, y, 640.0]); f = W.unit(np.array([0.7, 0, 0.5])); folk(w, c, f, JADE, 1.2, GOLD, ((0.6, 1.0), (0.6, 0.9)), RUBY); p = c + f * 30 + UP * 178; w.plate(p, np.cross(UP, f), W.unit(UP + f * 0.5), (11, 11, 124), GOLD); w.plate(p + UP * 58 + f * 28, np.cross(UP, f), W.unit(f - UP * 0.5), (15, 15, 106), W.BLUE); w.part = "preacher with his hand up"; c = np.array([330.0, y, 660.0]); folk(w, c, W.unit(np.array([-0.6, 0, 0.6])), RUBY, 1.2, RUBY, ((0.2, 1.3), (0.5, 0.2)), W.BLUE); w.part = "judge on a chair"; c = np.array([470.0, y, 560.0]); f = W.unit(np.array([-0.6, 0, 0.7])); w.plate(c + UP * 34, UP, f, (72, 14, 66), GOLD); w.plate(c + UP * 84 - f * 36, f, UP, (72, 13, 110), GOLD); folk(w, c + UP * 34, f, RUBY, 1.0, W.BLUE, ((0.5, 0.1), (0.5, 0.1)), RUBY)
    w.part = "boy who has grown up"; c = np.array([-470.0, y, 540.0]); f = W.unit(np.array([0.7, 0, 0.4])); folk(w, c, f, W.BLUE, 1.2, GOLD, ((0.8, 0.8), (0.3, 0.0)), GOLD); w.part = "his own boy"; folk(w, c + np.array([-40.0, 0, 62]), f, GOLD, 0.7, RUBY, ((0.3, 1.2), (0.3, 1.2)), JADE); w.part = "scientist shaking his head"; c = np.array([170.0, y, 700.0]); folk(w, c, W.unit(np.array([-0.2, 0, 1.0])), W.BLUE, 1.1, JADE, ((0.4, 0.2), (0.4, 0.2)), JADE); w.part = "president with nothing to say"; c = np.array([-190.0, y, 700.0]); folk(w, c, W.unit(np.array([0.2, 0, -1.0])), RUBY, 1.2, RUBY, ((0.2, 0.0), (0.2, 0.0)), JADE); w.ring(c + UP * 176, UP, 25, 34, 9, 9, RUBY)
    w.part = "person come to look"
    for q in range(26):
        row = q % 2; a = 0.62 + 1.92 * (q // 2) / 12 + 0.06 * row; c = on_(a, y - 20 + 58 * row, 880 + 60 * row)
        if row:
            w.plate(c - UP * 30, UP, on_(a, 0, 1), (70, 52, 70), GOLD)
        folk(w, c, W.unit(-on_(a, 0, 1) + 0.3 * X * r.normal()), (RUBY, JADE, W.BLUE, GOLD)[q % 4], r.uniform(0.85, 1.1), (GOLD, RUBY, JADE)[q % 3], ((0.2, 1.2), (0.3, 0.2)) if q % 5 == 0 else ((0.5, 0.2), (0.3, 0.1)), (W.BLUE, GOLD, RUBY)[q % 3])
        if q % 6 == 2:
            folk(w, c + UP * 148, W.unit(-on_(a, 0, 1)), JADE, 0.62, RUBY, ((0.4, 0.4), (0.4, 0.4)), GOLD)
    w.part = "photographer under a cloth"; c = np.array([20.0, y, 780.0])
    for q in range(3):
        a = 2.1 * q + 0.5; w.plate(c + on_(a, 40, 22), on_(a, 0, 1), W.unit(UP - on_(a, 0, 0.35)), (8, 8, 88), GOLD)
    w.plate(c + UP * 104, Z, UP, (52, 48, 46), RUBY); w.ring(c + UP * 104 - Z * 34, Z, 15, 21, 7, 8, GOLD); w.plate(c + UP * 100 + Z * 50, W.unit(Z + UP), W.unit(UP - Z), (62, 44, 66), W.BLUE); w.part = "tuba in the band"
    for x in (-560.0, -640.0):
        c = np.array([x, y, 440.0]); f = W.unit(np.array([0.6, 0, 0.6])); folk(w, c, f, RUBY, 1.05, RUBY, ((0.6, 0.3), (0.6, 0.3)), GOLD); w.ring(c + f * 44 + UP * 66, f, 33, 17, 13, 12, GOLD)
        for q in range(4):
            w.ring(c + f * 36 + np.cross(UP, f) * 34 + UP * (106 + 20 * q), W.unit(UP + f * 0.3), 13 + 10 * q, 18, 8, 7 + 2 * q, GOLD)


def rest(w):
    y = FLOOR; w.part = "clock that stopped"; c = np.array([-430.0, 560.0, 520.0]); f = W.unit(np.array([0.35, -0.15, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for k in range(4):
        for q in range(max(1, 7 * k)):
            a = math.tau * q / max(1, 7 * k); w.plate(c + (s * math.cos(a) + u * math.sin(a)) * 34 * k, f, u, (31, 13, 31), W.BLUE)
    w.ring(c, f, 130, 36, 20, 24, GOLD); w.plate(c + f * 14 + u * 36, f, u, (13, 10, 76), RUBY); w.plate(c + f * 22 + s * 26 - u * 12, f, W.unit(s - u * 0.5), (13, 9, 60), RUBY)
    for q in range(12):
        a = math.tau * q / 12; w.plate(c + f * 12 + (s * math.cos(a) + u * math.sin(a)) * 98, f, s * math.cos(a) + u * math.sin(a), (8, 9, 19), RUBY)
    w.part = "steam shovel"; c = np.array([-800.0, y, 300.0]); g = W.unit(np.array([0.5, 0, 0.8])); s = np.cross(UP, g); w.plate(c + UP * 84, UP, g, (90, 90, 120), JADE); w.plate(c + UP * 136, UP, g, (104, 11, 136), RUBY); w.rod([c - g * 34 + UP * 142, c - g * 34 + UP * 214], 26, 26, 34, GOLD, normal=s); w.rod([c + g * 62 + UP * 80, c + g * 150 + UP * 300], 21, 21, 74, GOLD, normal=s); w.rod([c + g * 150 + UP * 300, c + g * 220 + UP * 170], 17, 17, 70, GOLD, normal=s); w.plate(c + g * 220 + UP * 140, UP, g, (56, 48, 56), RUBY)
    for e in (-1, 1):
        w.plate(c + UP * 20 + s * 44 * e, UP, g, (32, 38, 142), RUBY)
    w.part = "ant who has been waiting"
    for q in range(20):
        t = q / 19; p = np.array([-300 + 590 * t, y + 9, 440 + 70 * math.sin(3 * t) + 330 * 0]); g = W.unit(np.array([1.0, 0, 0.35 * math.cos(3 * t)]))
        if np.linalg.norm(p) > 560:
            for m in (-1, 0, 1):
                w.plate(p + g * 12 * m, UP, g, (9 + 2 * (m < 0), 9, 10), RUBY)
    w.part = "hen"; c = np.array([400.0, y, 770.0]); w.plate(c + UP * 31, UP, X, (36, 34, 50), GOLD); w.plate(c + UP * 56 - X * 27, Z, UP, (21, 20, 34), GOLD); w.plate(c + UP * 77 - X * 27, Z, X, (17, 6, 11), RUBY); w.plate(c + UP * 62 - X * 43, Z, X, (8, 8, 13), RUBY); w.plate(c + UP * 50 + X * 32, Z, W.unit(UP + X * 0.6), (30, 9, 36), JADE)
    w.part = "cactus"
    for a, R, k in ((0.42, 800, 1.2), (2.72, 780, 1.05), (0.55, 930, 0.8)):
        c = on_(a, y, R)
        for x, y0, y1 in ((0, 0, 200), (50, 80, 160), (-50, 104, 180)):
            w.rod([c + X * x * k + UP * y0 * k, c + X * x * k + UP * y1 * k], (42 if x == 0 else 28) * k, (42 if x == 0 else 28) * k, 50, JADE, normal=Z); w.plate(c + X * x * k + UP * (y1 + 7) * k, UP, X, (30 * k if x == 0 else 21 * k, 12, 30 * k if x == 0 else 21 * k), RUBY)
            if x:
                w.plate(c + X * x * 0.6 * k + UP * (y0 + 7) * k, UP, X, (20 * k, 20 * k, 34 * k), JADE)
    w.part = "star on a pole"; c = np.array([-60.0, 905.0, 330.0]); w.plate(c - UP * 118, Z, UP, (13, 13, 130), W.BLUE)
    for q in range(5):
        a = math.pi / 2 + math.tau * q / 5; g = X * math.cos(a) + UP * math.sin(a); w.plate(c + g * 34, Z, g, (38, 17, 40), GOLD); w.plate(c + g * 70, Z, g, (18, 15, 32), GOLD)
    w.plate(c, Z, UP, (40, 19, 40), GOLD); w.part = "reporter running"; c = np.array([640.0, y, 480.0]); folk(w, c, W.unit(np.array([0.9, 0, 0.2])), JADE, 1.05, RUBY, ((0.9, 0.7), (0.6, 0.0)), GOLD); w.plate(c + np.array([64.0, 116, 14]), Z, UP, (34, 6, 42), W.BLUE); w.part = "dust"; r = np.random.default_rng(31)
    for q in range(60):
        a = r.uniform(0.2, 2.9); p = on_(a, r.uniform(-520, 420), r.uniform(600, 760)); w.plate(p, W.unit(r.normal(size=3)), W.unit(np.cross(r.normal(size=3), UP) + 0.01 * X), (9, 9, 12), W.BLUE if q % 3 else GOLD)


def build(w):
    toad(w)
    stones(w)
    box(w)
    crowd(w)
    rest(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "horned toad", "throat of the toad", "eye that is open", "eye that is shut", "mouth of the toad", "nose of the toad", "horn of the toad", "fringe of spikes", "hand of the toad", "hollow stone he was in", "broken wall of the courthouse", "stone lying about", "lid of the stone", "crane", "Bible out of the stone", "newspaper out of the stone", "coin out of the stone", "bottle with some of it gone", "man with a pick", "preacher with his hand up", "judge on a chair", "boy who has grown up", "his own boy", "scientist shaking his head", "president with nothing to say", "person come to look", "photographer under a cloth", "tuba in the band", "clock that stopped", "steam shovel", "ant who has been waiting", "hen", "cactus", "star on a pole", "reporter running", "dust")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Pumice", "membrane": "Beetles", "cytoplasm": ("Sherd", "clumps"), "sky": "Pumpjacks"}
FLORA = [
    {"species": "PricklyPear", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "BarrelCactus", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.58},
    {"species": "CenturyPlant", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Lithops", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Phrynosoma", "element": "Mass", "count": 3},
    {"species": "Heloderma", "element": "Time", "count": 3},
    {"species": "Geococcyx", "element": "Charge", "count": 2},
    {"species": "Vipera", "element": "Space", "count": 2},
]
HIVES = []
