"""A street in London, on the twenty-seventh of November 1810, at about eleven in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "numberfiftyfour"
SEED = 5309
NAME = "Everything in London Came to Number Fifty-Four"
DESCRIPTION = "He had made a bet, for one guinea. He said that he could take any house in London, and it did not matter which, and that inside a week it would be the most talked about house in the city. His friend picked an ordinary one, in Berners Street, with a lady called Mrs Tottenham in it, who had not done anything. Then he and two others sat down and wrote four thousand letters. The chimney sweep came at five in the morning, and she told him that she had not sent for him. Then eleven more sweeps came. Then the coal, a lot of carts of it. Then the wedding cakes, and the man with the boots, and a dozen pianos, and an organ with six men to carry it, and the fishmonger, and forty doctors with their bags, and somebody who had come to measure her for a coffin. It was all for number 54. Nobody could get out again, because of everybody who was getting in. The Governor of the Bank of England came. So did the Lord Mayor, and he did not stay for long. The core is the letters. The one who did it had taken a room over the road, and he is at the window with a friend, and he has got a cup of tea."
ORIGIN = {
    "maker": "three friends and a great deal of ink",
    "today": "if it is addressed to her then bring it to the door",
    "needs": "a great ball of folded letters with a red seal as big as a cartwheel on the front of it, a street of tall houses with rows of windows, a front door with 54 on it and a lady standing in it with her hands up, a line of sweeps with round brushes, carts full of coal, two wedding cakes, pianos, an organ with pipes, a coffin on two men\'s shoulders, doctors with bags, a very large fish, a golden coach for the Lord Mayor, horses, hats that have come off, a lamp post, two men at a window over the road, one guinea on the pavement, and rows of chimneys with smoke",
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


def letters(w):
    r = np.random.default_rng(54); w.part = "letter"; n = 330
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); a = 2.399963 * i; d = np.array([q * math.cos(a), y, q * math.sin(a)])
        if d[2] > 0.93:
            continue
        o = W.unit(d + 0.16 * r.normal(size=3)); t = W.unit(np.cross(o, r.normal(size=3))); s = np.cross(o, t); c = d * (476 + 13 * (i % 4)); T = (W.BLUE, W.BLUE, JADE)[i % 3] if i != 101 else W.BLUE; w.part = "letter"; w.plate(c, o, t, (62, 7, 98), T)
        w.part = "fold of a letter"
        for e in (-1, 1):
            w.plate(c + o * 8 + t * 24 * e + s * 8, o, W.unit(t * e * 1.0 - s * 0.62), (6, 6, 52), JADE if T == W.BLUE else W.BLUE)
        w.part = "seal on a letter"; w.plate(c + o * 10 - s * 6, o, t, (17, 8, 17), RUBY)
    w.part = "great red seal"
    for i in range(130):
        t = math.sqrt((i + 0.5) / 130); a = 2.399963 * i; x, y = 176 * t * math.cos(a), 176 * t * math.sin(a); w.plate(np.array([x, y, 546 - 40 * t * t]), W.unit(np.array([x * 0.0016, y * 0.0016, 1.0])), UP, (30, 24, 30), RUBY)
    for i in range(22):
        a = math.tau * i / 22; R = 190 + 9 * math.sin(3 * a) + 7 * math.sin(5 * a + 1); w.plate(np.array([R * math.cos(a), R * math.sin(a), 512.0]), Z, W.unit(np.array([-math.sin(a), math.cos(a), 0.0])), (42, 40, 50), RUBY)
    w.part = "number pressed in the seal"; z = 572.0
    for x, y, vx, vy, L in ((-52, 72, 1, 0, 78), (-82, 40, 0, 1, 44), (-54, 9, 1, 0, 72), (-28, -26, 0, 1, 50), (-56, -61, 1, 0, 74), (36, 38, 0.55, 1, 76), (32, -14, 1, 0, 66), (76, 0, 0, 1, 146)):
        w.plate(np.array([-1.1 * x, 1.1 * y, z]), Z, W.unit(np.array([-vx, vy, 0.0])), (18, 18, 1.08 * L), GOLD)


def street(w):
    w.part = "cobbles"
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 88.0 * i, 88.0 * j + 44 * (i % 2)
            if x * x + z * z < 880 ** 2:
                w.plate(np.array([x, FL - 14, z]), W.unit(UP + 0.04 * np.array([math.sin(3 * i + j), 0, math.cos(i - 2 * j)])), Z, (85, 16, 85), W.BLUE if (2 * i + 3 * j) % 7 else JADE)
    n = 26
    for i in range(n):
        a = math.tau * i / n; f = -on_(a, 0, 1); s = np.cross(f, UP); L = math.tau * 985 / n
        if math.sin(a) > 0.80:
            continue
        k = 5 + (i * 7) % 3; w.part = "tall house"
        for j in range(k):
            y = FL + 40 + 92 * j
            if y * y + 1020 ** 2 > 1168 ** 2:
                break
            c = on_(a, y, 985); w.part = "tall house"
            for x in (-1, 0, 1):
                w.plate(c + s * x * L / 3, f, UP, (L / 3 * 0.34, 26, 88), W.BLUE if i % 3 else RUBY)
            if not (j == 0 and i == 0):
                w.part = "window"
                for x in (-0.5, 0.5):
                    w.plate(c + s * x * L / 3 + f * 2, f, UP, (L / 3 * 0.52, 12, 62), GOLD if (i * 5 + j * 3 + int(x + 1)) % 4 == 0 else JADE)
        w.part = "chimney"; y = FL + 40 + 92 * min(k, 6) - 22; c = on_(a, y, 955)
        if np.linalg.norm(c) < 1120:
            w.plate(c + s * 60, f, UP, (30, 30, 66), RUBY); w.part = "smoke"
            for q in range(4):
                p = c * (1 - 0.018 * q) + s * (60 + 14 * math.sin(q + i)) + UP * (58 + 38 * q)
                if np.linalg.norm(p) < 1120:
                    w.ring(p, W.unit(UP + s * 0.3), 9 + 4 * q, 9, 7, 7 + q, W.BLUE)
    w.part = "front door of number 54"; a = 2.95; f = -on_(a, 0, 1); s = np.cross(f, UP); c = on_(a, FL, 860)
    for e in (-1, 1):
        w.plate(c + s * 58 * e + UP * 112, f, UP, (22, 24, 218), GOLD)
    w.plate(c + UP * 238, f, s, (30, 40, 168), GOLD); w.plate(c + UP * 112 - f * 14, f, UP, (90, 12, 210), RUBY)
    for q in range(3):
        w.plate(c + UP * (6 + 11 * q) + f * (78 - 24 * q), UP, s, (24, 10, 150), W.BLUE)
    w.part = "54 over the door"; m = c + UP * 304 + f * 12; k = 0.62
    w.plate(m - f * 10, f, s, (128, 10, 150), JADE)
    for x, y, vx, vy, L in ((-52, 72, 1, 0, 78), (-82, 40, 0, 1, 44), (-54, 9, 1, 0, 72), (-28, -26, 0, 1, 50), (-56, -61, 1, 0, 74), (36, 38, 0.55, 1, 76), (32, -14, 1, 0, 66), (76, 0, 0, 1, 146)):
        w.plate(m - s * 0 + s * x * k + UP * y * k * 0.72, f, W.unit(s * vx + UP * vy), (11, 11, L * k * (0.72 if vx < 0.5 else 1)), GOLD)
    w.part = "Mrs Tottenham"; folk(w, c + UP * 36 + f * 44, f, RUBY, 0.92, GOLD, ((0.9, 1.35), (0.9, 1.35)), W.BLUE)
    w.part = "window over the road"; a = 0.10; f = -on_(a, 0, 1); s = np.cross(f, UP); c = on_(a, -190, 850)
    for e in (-1, 1):
        w.plate(c + s * 92 * e, f, UP, (20, 24, 176), GOLD); w.plate(c + UP * 88 * e, f, s, (20, 24, 200), GOLD); w.plate(c + s * 76 * e + UP * 8 + f * 8, f, W.unit(UP + s * 0.2 * e), (32, 9, 142), RUBY)
    w.part = "friend at the window"
    for e in (-1, 1):
        b = c + s * 34 * e - UP * 34; w.plate(b, f, UP, (48, 26, 66), JADE if e > 0 else W.BLUE); w.plate(b + UP * 52, f, UP, (27, 26, 30), GOLD); w.plate(b + UP * 74, UP, s, (40, 7, 40), RUBY); w.plate(b + UP * 91, f, UP, (27, 27, 27), RUBY)
    w.part = "cup of tea"; w.ring(c - UP * 40 + f * 36, UP, 9, 15, 6, 7, W.BLUE); w.ring(c - UP * 50 + f * 36, UP, 15, 4, 7, 8, W.BLUE)


def horse(w, c, g, T):
    s = np.cross(UP, g); w.plate(c + UP * 72, UP, g, (34, 40, 92), T); w.plate(c + UP * 112 + g * 50, W.unit(g - UP * 0.5), W.unit(UP + g * 0.5), (22, 28, 58), T); w.plate(c + UP * 138 + g * 78, UP, W.unit(g - UP * 0.4), (19, 21, 48), T); w.plate(c + UP * 62 - g * 54, g, W.unit(UP + g * 0.3), (10, 10, 50), GOLD)
    for x in (-34, 34):
        for e in (-1, 1):
            w.plate(c + g * x + s * 11 * e + UP * 26, s, UP, (11, 11, 50), T)


def wheels(w, c, g, half, r, gaps):
    s = np.cross(UP, g)
    for x in gaps:
        for e in (-1, 1):
            w.ring(c + g * x + s * half * e + UP * r, s, r - 4, 9, 8, 11, GOLD)


def everybody(w):
    r = np.random.default_rng(8)
    w.part = "chimney sweep"
    for i in range(6):
        c = np.array([-455.0 + 58 * i, FL + 2, 560.0 + 33 * i]); f = W.unit(np.array([-0.7, 0, 0.7])); w.part = "chimney sweep"; folk(w, c, f, JADE, 0.66, W.BLUE, ((0.8, 1.1), (0.2, -0.9)), JADE); w.part = "sweep\'s round brush"; p = c + np.array([26.0, 40, 10]); w.rod([p, p + UP * 150], 6, 6, 50, RUBY, normal=Z)
        for q in range(8):
            a = math.tau * q / 8; w.plate(p + UP * 158 + X * 20 * math.cos(a) + UP * 20 * math.sin(a), Z, X * math.cos(a) + UP * math.sin(a), (5, 8, 28), JADE)
    w.part = "cart full of coal"
    for a, R in ((3.45, 740.0), (3.95, 760.0), (5.6, 760.0)):
        g = on_(a - 1.5708, 0, 1); c = on_(a, FL + 2, R); s = np.cross(UP, g); w.part = "cart full of coal"; w.plate(c + UP * 42, UP, g, (68, 10, 130), RUBY)
        for e in (-1, 1):
            w.plate(c + UP * 62 + s * 34 * e, s, g, (34, 8, 130), RUBY)
        for q in range(15):
            w.plate(c + UP * (62 + 15 * r.random()) + g * (-50 + 25 * (q % 5)) + s * (-18 + 18 * (q // 5)), W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (20, 18, 22), JADE)
        wheels(w, c, g, 46, 30, (-40, 40)); w.part = "horse"; horse(w, c + g * 150, g, W.BLUE)
    w.part = "wedding cake"
    for x, z in ((210.0, 800.0), (-110.0, 850.0)):
        c = np.array([x, FL + 2, z])
        for q in range(4):
            w.ring(c + UP * (15 + 29 * q), UP, 46 - 11 * q, 26, 15, 15 - 3 * q, W.BLUE); w.ring(c + UP * (28 + 29 * q), UP, 50 - 11 * q, 6, 7, 14 - 3 * q, GOLD)
        w.plate(c + UP * 126, UP, X, (15, 15, 15), RUBY)
    w.part = "piano"
    for x, z, t in ((330.0, 700.0, -0.6), (400.0, 590.0, -0.9), (-300.0, 800.0, 0.5)):
        c = np.array([x, FL + 2, z]); f = W.unit(np.array([math.sin(t), 0, math.cos(t)])); s = np.cross(UP, f); w.part = "piano"; w.plate(c + UP * 54, f, s, (106, 26, 120), RUBY); w.plate(c + UP * 52 + f * 28, UP, s, (32, 12, 120), RUBY); w.part = "piano key"
        for q in range(12):
            w.plate(c + UP * 62 + f * 29 + s * (-51 + 9.3 * q), UP, f, (7, 6, 26), JADE if q % 5 in (1, 3) else W.BLUE)
    w.part = "organ with pipes"; c = np.array([500.0, FL + 2, 430.0]); f = W.unit(np.array([-0.55, 0, 0.8])); s = np.cross(UP, f); w.plate(c + UP * 46, f, s, (88, 60, 190), RUBY)
    for q in range(11):
        h = 90 + 15 * (5 - abs(q - 5)); w.plate(c + s * (-85 + 17 * q) + UP * (92 + h / 2), f, UP, (14, 14, h), GOLD)
    w.part = "coffin on two shoulders"; c = np.array([60.0, FL + 2, 700.0]); w.plate(c + UP * 140, UP, X, (52, 34, 90), RUBY); w.plate(c + UP * 140 + X * 78, UP, X, (38, 32, 62), RUBY); w.plate(c + UP * 140 - X * 64, UP, X, (38, 32, 34), RUBY); w.plate(c + UP * 160, UP, X, (7, 6, 90), GOLD); w.plate(c + UP * 160 - X * 18, UP, Z, (7, 6, 36), GOLD); w.part = "man with the coffin"
    for x in (-58, 78):
        folk(w, c + X * x, W.unit(np.array([-1.0, 0, 0.3])), W.BLUE, 0.72, GOLD, ((0.3, 1.2), (0.3, 1.2)), JADE)
    w.part = "doctor with a bag"
    for i in range(5):
        a = 0.35 - 0.20 * i; c = on_(a, FL + 2, 660 + 40 * (i % 2)); folk(w, c, W.unit(np.array([-0.8, 0, 0.6])), W.BLUE, 0.74, GOLD, ((0.3, -0.9), (0.3, -0.9)), JADE); w.plate(c + np.array([-28.0, 24, 28]), Z, X, (24, 16, 34), RUBY); w.plate(c + np.array([-28.0, 39, 28]), Z, X, (5, 5, 16), GOLD)
    w.part = "very large fish"; c = np.array([-20.0, FL + 14, 780.0])
    for q in range(7):
        h = (20, 38, 46, 44, 34, 22, 12)[q]; w.plate(c + X * (-60 + 20 * q), UP, Z, (19, 16, h), JADE)
    w.plate(c + X * 80, UP, Z, (16, 8, 50), GOLD); w.plate(c + np.array([-58.0, 10, 0]), UP, X, (8, 6, 8), GOLD)
    w.part = "golden coach"; a = 2.42; c = on_(a, FL + 2, 700); g = on_(a + 1.5708, 0, 1); s = np.cross(UP, g); w.plate(c + UP * 52, UP, g, (70, 12, 120), GOLD); w.plate(c + UP * 142, UP, g, (76, 12, 132), GOLD)
    for x in (-54, 0, 54):
        for e in (-1, 1):
            w.plate(c + g * x + s * 32 * e + UP * 97, s, UP, (10, 10, 78), GOLD)
    for x in (-27, 27):
        w.plate(c + g * x - s * 30 + UP * 74, s, g, (32, 8, 44), RUBY); w.plate(c + g * x + s * 30 + UP * 74, s, g, (32, 8, 44), RUBY)
    w.ring(c + UP * 158, UP, 20, 14, 10, 9, GOLD); wheels(w, c, g, 48, 36, (-58, 58)); w.part = "horse"; horse(w, c + g * 156, g, W.BLUE)
    w.part = "hat that has come off"
    for i in range(12):
        a = 0.5 * i + 0.3; p = on_(a, -330 + 60 * math.sin(2.4 * i), 700 + 30 * (i % 3)); o = W.unit(UP + 0.7 * r.normal(size=3)); t = W.unit(np.cross(o, X)); w.plate(p, o, t, (44, 6, 44), RUBY if i % 2 else JADE); w.plate(p + o * 20, o, t, (28, 32, 28), RUBY if i % 2 else JADE)
    w.part = "lamp post"
    for x, z in ((-560.0, 420.0), (250.0, 610.0)):
        c = np.array([x, FL, z]); w.rod([c, c + UP * 270], 13, 13, 56, JADE, normal=Z); w.plate(c + UP * 296, Z, UP, (34, 34, 46), GOLD); w.plate(c + UP * 324, UP, X, (46, 8, 46), JADE)
    w.part = "one guinea"; w.ring(np.array([120.0, FL + 5, 870.0]), UP, 13, 6, 14, 10, GOLD)


def build(w):
    letters(w)
    everybody(w)
    street(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "letter", "fold of a letter", "seal on a letter", "great red seal", "number pressed in the seal", "cobbles", "tall house", "window", "chimney", "smoke", "front door of number 54", "54 over the door", "Mrs Tottenham", "window over the road", "friend at the window", "cup of tea", "chimney sweep", "sweep\'s round brush", "cart full of coal", "horse", "wedding cake", "piano", "piano key", "organ with pipes", "coffin on two shoulders", "man with the coffin", "doctor with a bag", "very large fish", "golden coach", "hat that has come off", "lamp post", "one guinea")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rushhour", "membrane": "Flats", "cytoplasm": ("Mitten", "streams"), "sky": "Streetlamps"}
FLORA = [
    {"species": "Hollyhock", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Pumpkin", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [
    {"species": "Poodle", "element": "Mass", "count": 2},
    {"species": "Meleagris", "element": "Time", "count": 2},
    {"species": "Greyhound", "element": "Charge", "count": 2},
    {"species": "Cacatua", "element": "Space", "count": 3},
]
HIVES = []
