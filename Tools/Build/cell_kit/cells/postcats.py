"""The rooftops of Liege, in Belgium, in the evening, in 1879."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "postcats"
SEED = 5370
NAME = "All Thirty-Seven of Them Went Home, in the End"
DESCRIPTION = "There was a society for improving the domestic cat. It had noticed that if you take a cat a long way off and let it go, it comes back, and it thought that somebody ought to be making use of that. So they took thirty-seven cats out into the country and let them all go at two in the afternoon. The first one was home before seven. All of them were home by the next day. They were very pleased with that. The plan was to have a cat for every village, and give each one a bag for its neck, waterproof, with the letters in. It was in the newspaper in New York. Nobody asked the cats. One of them stopped at a fish shop, and one of them had an appointment on a wall. The post office kept the postmen. The core is the bag, and there is something in it for you, but it has been sat on."
ORIGIN = {
    "maker": "a society with good intentions",
    "today": "come back when you are ready",
    "needs": "a leather bag as big as a house with a buckle on it and letters sticking out, a ring of steep rooftops with chimneys, cats with small bags going along the ridges in both directions, a cat asleep on a letter, two cats having words, a cat looking at a fish shop, a cat stuck on a lamp post, a cat on its back, a church with a clock at five to seven, a society of five gentlemen with a banner and a stopwatch, a row of empty baskets with lids open, a worried postman with his bicycle, a lady at a window with a saucer, a line of washing with a cat in the sock, weathercocks, pigeons who have gone up one roof, a dog who has been told about it, three mice reading a postcard, and the moon",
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
STREET = -790.0


def cat(w, c, g, T, k=1.0, pose="walk", bag=True, up=UP):
    """A cat at c, looking along g. Poses: walk, sit, sleep, arch, back."""
    s = W.unit(np.cross(up, g)); g = W.unit(np.cross(s, up)); w.part = "cat"

    def put(f, h, e, n, a, size, U=None):
        w.plate(c + g * f * k + up * h * k + s * e * k, W.unit(g * n[0] + up * n[1] + s * n[2]), W.unit(g * a[0] + up * a[1] + s * a[2]), tuple(v * k for v in size), T if U is None else U)

    if pose == "sleep":
        for q in range(11):
            b = 0.35 + 5.2 * q / 10; put(34 * math.cos(b), 17, 34 * math.sin(b), (0, 1, 0), (-math.sin(b), 0, math.cos(b)), (34 - 1.8 * q, 32 - 1.6 * q, 21))
        hx, hy, hz = 30, 24, 0
    elif pose == "back":
        put(0, 20, 0, (0, 1, 0), (1, 0, 0), (36, 30, 78)); hx, hy, hz = 54, 18, 0
        for f in (-24, 24):
            for e in (-1, 1):
                put(f, 50, 11 * e, (0, 0, 1), (0.3, 1, 0), (10, 10, 34))
        put(-58, 14, 12, (0, 1, 0), (-1, 0, 0.6), (10, 9, 44))
    elif pose == "sit":
        put(-6, 30, 0, (1, 0.35, 0), (-0.35, 1, 0), (42, 36, 62)); hx, hy, hz = 10, 78, 0
        for e in (-1, 1):
            put(17, 20, 10 * e, (1, 0, 0), (0, 1, 0), (10, 11, 40)); put(4, 7, 20 * e, (0, 1, 0), (1, 0, 0), (14, 13, 34))
        for q in range(5):
            put(-28 + 13 * q, 6, 32 + 3 * math.sin(q), (0, 1, 0), (1, 0, 0.2), (10, 9, 15))
    else:
        h = 66 if pose == "arch" else 46
        put(-20, h - (6 if pose == "arch" else 0), 0, (0.4 if pose == "arch" else 0, 1, 0), (1, 0.4 if pose == "arch" else 0, 0), (30, 30, 42)); put(20, h - (6 if pose == "arch" else 0), 0, (-0.4 if pose == "arch" else 0, 1, 0), (1, -0.4 if pose == "arch" else 0, 0), (30, 30, 42)); hx, hy, hz = 50, 60, 0
        for f, d in ((-30, -0.35), (-24, 0.35), (26, -0.35), (32, 0.35)):
            put(f + 12 * d, 16, 9 if d > 0 else -9, (0, 0, 1), (d if pose == "walk" else 0, 1, 0), (10, 10, 38))
        for q in range(4):
            put(-44 - (6 - q) * q * 1.5, h + 6 + 17 * q, 0, (0, 0, 1), (-0.35 + 0.2 * q, 1, 0), (17 if pose == "arch" else 9, 9, 19))
    put(hx, hy, hz, (1, 0, 0), (0, 0, 1), (30, 31, 37)); put(hx + 18, hy - 7, hz, (1, 0, 0), (0, 0, 1), (11, 9, 18), W.BLUE)
    for e in (-1, 1):
        put(hx - 1, hy + 21, hz + 12 * e, (1, 0, 0), (0, 1, 0.25 * e), (14, 9, 17)); put(hx + 17, hy + 5, hz + 9 * e, (1, 0, 0), (0, 1, 0), (7, 5, 9), W.BLUE)
    if bag and pose != "sleep":
        w.part = "bag on a cat"; put(hx + 13, hy - 27, hz, (1, 0, 0), (0, 0, 1), (19, 15, 24), RUBY if T != RUBY else GOLD)


def bag(w):
    """The same bag that the cats have, but bigger."""
    N = 520; w.part = "leather bag"
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); p = d * np.array([560, 484, 484.0])
        if v < 0.60:
            w.plate(p, W.unit(d / np.array([560, 484, 484.0])), W.unit(np.cross(d, UP) + 0.001 * X), (58, 13, 62), W.BLUE if i % 7 else RUBY)
    w.part = "flap of the bag"
    for i in range(-9, 10):
        x = 57.0 * i; low = -120 + 0.00085 * x * x
        for k in range(18):
            b = -0.95 + 0.132 * k; y, z = 556 * math.cos(b), 556 * math.sin(b)
            if y < low or abs(x) > 575 * math.sqrt(max(0.0, 1 - (0.0006 * y) ** 2)):
                continue
            edge = y - 74 < low or abs(i) == 9; n = np.array([0.0003 * x, math.cos(b), math.sin(b)]); w.plate(np.array([x, y, z]), W.unit(n), np.array([0, -math.sin(b), math.cos(b)]), (54, 16, 68), GOLD if edge else RUBY)
            if edge and y > low and k > 8:
                w.part = "stitch"; w.plate(np.array([x, y, z]) + W.unit(n) * 17, W.unit(n), X, (8, 7, 26), W.BLUE); w.part = "flap of the bag"
    w.part = "strap and buckle"
    for k in range(8):
        b = 0.86 + 0.128 * k; n = np.array([0, math.cos(b), math.sin(b)]); w.plate(n * 584, n, np.array([0, -math.sin(b), math.cos(b)]), (92, 20, 70), GOLD)
        if k > 4:
            w.plate(n * 599, n, X, (13, 9, 13), RUBY)
    for a in range(16):
        b = math.tau * a / 16; x, y = 84 * math.cos(b), -20 + 92 * math.sin(b); w.plate(np.array([x, y, 612.0]), Z, np.array([-math.sin(b), math.cos(b), 0]), (25, 22, 40), W.BLUE)
    w.plate(np.array([0.0, -20, 630.0]), Z, UP, (17, 15, 176), W.BLUE); w.part = "letter sticking out"
    for q, (x, y, t) in enumerate(((-420, -120, 0.35), (-250, -215, -0.2), (250, -205, 0.25), (415, -125, -0.4))):
        u = W.unit(np.array([math.sin(t), -math.cos(t), 0.0])); c = np.array([float(x), float(y), 0]); c[2] = math.sqrt(max(1, 548 ** 2 - (x * 0.93) ** 2 - y * y)) + 14; n = W.unit(np.array([x * 0.8, y, c[2]])); c = c + n * 14; u = W.unit(u - n * (u @ n)); o = np.cross(n, u)
        for i in (-1, 0, 1):
            w.plate(c + o * 46 * i, n, u, (44, 9, 104), JADE)
        w.plate(c + n * 9 + o * 42 + u * 26, n, u, (26, 7, 30), (GOLD, RUBY, GOLD, RUBY)[q])
        for m in range(3):
            w.plate(c + n * 9 - o * 22 + u * (30 - 17 * m), n, o, (7, 7, 58 - 10 * m), W.BLUE)


HOUSES = [(0.42 + math.tau * q / 15, q) for q in range(15)]


def roofs(w):
    """Fifteen steep houses in a ring, lower at the front so that you can see over."""
    tops = []
    for a, q in HOUSES:
        front = max(0.0, math.sin(a)); R = 838 - 40 * front; h = 300 + 60 * (q % 3) - 235 * front; c = on_(a, STREET, R); f = -on_(a, 0, 1); s = np.array([-math.sin(a), 0, math.cos(a)]); wide = 122 if front < 0.4 else 116; T = (RUBY, W.BLUE, JADE)[q % 3]; w.part = "house"; n = max(1, int(h / 58))
        for k in range(n):
            for i in (-1, 0, 1):
                lit = i and k % 2 == 1 or (i == 0 and k == n - 1); w.plate(c + UP * (h / n) * (k + 0.5) + s * wide / 1.5 * i + f * 56, f, UP, (wide / 1.5 - 4, 15, h / n - 4), W.BLUE); w.part = "window" if lit else "house"
                if lit:
                    w.plate(c + UP * (h / n) * (k + 0.5) + s * wide / 1.5 * i + f * 67, f, UP, (32, 8, 36), GOLD)
                w.part = "house"
        w.part = "steep roof"; top = c + UP * (h + 128)
        for e in (-1, 1):
            nn = W.unit(UP * 0.62 + f * e); d = W.unit(UP - nn * nn[1])
            for k in range(3):
                for i in range(-2, 3):
                    w.plate(top + s * wide / 2.35 * i + f * (17 + 26 * k) * e - UP * (24 + 41 * k), nn, d, (wide / 2.4, 11, 45), T if (i + k) % 4 else W.BLUE)
        w.plate(top + UP * 6, UP, s, (17, 13, wide * 2.05), GOLD); w.part = "chimney"; p = top + s * wide * 0.72 - f * 34 + UP * 16; w.plate(p, f, UP, (38, 34, 96), RUBY if T != RUBY else W.BLUE); w.plate(p + UP * 54, UP, s, (46, 11, 46), GOLD)
        tops.append((top + UP * 13, s, f, wide))
    return tops


def cats(w, tops):
    for q, (p, s, f, wide) in enumerate(tops):
        for j in range(2):
            pose = ("walk", "walk", "sit", "walk", "arch", "walk", "walk", "sit")[(q * 2 + j) % 8]; g = s if q % 4 != 3 else -s
            if q == 4 and j == 1:
                pose = "back"
            cat(w, p + s * wide * (0.42 - 0.95 * j), g if pose != "sit" else f, (GOLD, JADE, W.BLUE, RUBY, GOLD)[(q + 2 * j) % 5], 0.98, pose)
    y = STREET + 6
    cat(w, np.array([140.0, y, 560.0]), np.array([0.6, 0, 0.8]), GOLD, 1.25, "walk"); w.part = "letter that has been sat on"; w.plate(np.array([-110.0, y + 6, 600.0]), UP, X, (112, 9, 150), W.BLUE); w.plate(np.array([-150.0, y + 13, 640.0]), UP, X, (28, 6, 32), RUBY); cat(w, np.array([-100.0, y + 11, 588.0]), Z, GOLD, 1.35, "sleep"); cat(w, np.array([300.0, y, 480.0]), np.array([-1.0, 0, 0.2]), JADE, 1.15, "arch"); cat(w, np.array([160.0, y, 460.0]), np.array([1.0, 0, -0.1]), RUBY, 1.15, "arch"); cat(w, np.array([-330.0, y, 520.0]), np.array([-0.7, 0, 0.4]), W.BLUE, 1.2, "sit"); cat(w, np.array([-20.0, y, 480.0]), np.array([0.3, 0, 1.0]), JADE, 1.2, "back")
    w.part = "lamp post with a cat on it"; c = np.array([395.0, y, 380.0]); w.rod([c, c + UP * 215], 16, 16, 44, W.BLUE, normal=Z); w.plate(c + UP * 238, X, UP, (38, 38, 42), GOLD); w.plate(c + UP * 264, UP, X, (56, 9, 56), RUBY); cat(w, c + UP * 269, Z, GOLD, 0.95, "sit")


def street(w):
    y = STREET; w.part = "cobbles"
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 72.0 * i, 72.0 * j
            if math.hypot(x, z) < 735:
                w.plate(np.array([x, y - 8, z]), UP, X, (67, 14, 67), JADE if (i * 3 + j * 5) % 7 == 0 else W.BLUE)
    w.part = "church with a clock"; c = np.array([0.0, y, -880.0])
    for k in range(20):
        if math.hypot(880, y + 60 * k) < 1150:
            for e in (-1, 1):
                w.plate(c + UP * (30 + 60 * k) + X * 46 * e, Z, UP, (88, 60, 56), W.BLUE if k % 5 else JADE)
    w.ring(c + np.array([0, 1170.0, 62]), Z, 88, 23, 17, 22, GOLD); w.plate(c + np.array([-10.0, 1195, 68]), Z, W.unit(np.array([-0.2, 1, 0])), (10, 9, 66), RUBY); w.plate(c + np.array([16.0, 1140, 68]), Z, W.unit(np.array([0.4, -1, 0])), (12, 9, 46), RUBY)
    for m in range(4):
        w.ring(c + UP * (1262 + 36 * m), UP, 66 - 17 * m, 33, 14, max(5, 11 - 2 * m), RUBY)
    w.part = "gentleman of the society"
    for q in range(5):
        p = np.array([-230.0 + 62 * q, y, 330.0 + 18 * (q % 2)]); folk(w, p, W.unit(np.array([0.1, 0, 1.0])), (JADE, W.BLUE, RUBY)[q % 3], 1.15, GOLD, ((0.8, 0.5) if q == 2 else (0.3, 1.0) if q in (0, 4) else (0.4, 0.1), (0.4, 0.0)), W.BLUE); w.ring(p + UP * 166, UP, 17, 32, 8, 8, W.BLUE)
    w.part = "banner"
    for q in range(6):
        w.plate(np.array([-230.0 + 50 * q, y + 232, 336.0]), Z, X, (56, 8, 47), GOLD if q % 2 else RUBY)
    w.ring(np.array([-66.0, y + 118, 402.0]), Z, 15, 9, 7, 9, GOLD); w.part = "basket with the lid open"
    for q in range(7):
        a = 0.95 + 0.21 * q; p = on_(a, y, 700)
        for k in range(2):
            w.ring(p + UP * (15 + 25 * k), UP, 33, 24, 9, 10, GOLD if k else RUBY)
        f = on_(a, 0, 1); w.plate(p - f * 40 + UP * 74, W.unit(f + UP * 0.2), UP, (62, 8, 56), GOLD)
    w.part = "worried postman"; c = np.array([440.0, y, 560.0]); folk(w, c, W.unit(np.array([-0.5, 0, 0.7])), JADE, 1.1, GOLD, ((0.6, 1.4), (0.3, 0.0)), RUBY); w.part = "bicycle"; b = c + np.array([-64.0, 40, 86.0])
    for e in (-1, 1):
        w.ring(b + X * 52 * e, Z, 36, 9, 7, 14, W.BLUE)
    w.rod([b - X * 52, b - X * 14 + UP * 40, b + X * 34 + UP * 40, b + X * 52], 8, 8, 34, RUBY, normal=Z); w.plate(b - X * 18 + UP * 54, UP, X, (13, 8, 28), GOLD); w.part = "fish shop"; c = np.array([-470.0, y, 440.0]); f = W.unit(np.array([0.5, 0, 0.8])); s = np.cross(UP, f); w.plate(c + UP * 36, W.unit(UP + f * 0.4), s, (76, 14, 176), W.BLUE)
    for e in (-1, 1):
        w.plate(c + s * 92 * e + UP * 74 - f * 40, f, UP, (12, 12, 148), W.BLUE)
    for q in range(7):
        w.plate(c + UP * 150 + s * 28 * (q - 3) - f * 22, W.unit(UP + f * 0.5), f, (26, 7, 80), JADE if q % 2 else W.BLUE)
    for q in range(6):
        p = c + UP * 56 + s * 27 * (q - 2.5) + f * 4; w.plate(p, W.unit(UP + f * 0.4), f, (15, 9, 40), (RUBY, JADE)[q % 2]); w.plate(p - f * 30 + UP * 11, W.unit(UP + f * 0.4), s, (13, 7, 21), (RUBY, JADE)[q % 2])
    w.part = "dog who has been told"; c = np.array([20.0, y, 700.0]); w.plate(c + UP * 34, UP, X, (32, 32, 62), W.BLUE); w.plate(c + UP * 56 + X * 42, UP, X, (32, 30, 34), W.BLUE); w.plate(c + UP * 50 + X * 67, UP, X, (18, 16, 20), GOLD)
    for e in (-1, 1):
        w.plate(c + UP * 50 + X * 38 + Z * 21 * e, Z, UP, (16, 7, 32), RUBY)
        for m in (-1, 1):
            w.plate(c + UP * 9 + X * 22 * m + Z * 11 * e, X, UP, (11, 11, 18), W.BLUE)
    w.part = "mouse with a postcard"; c = np.array([260.0, y, 690.0]); w.plate(c + UP * 24, W.unit(Z + UP * 0.5), X, (46, 5, 70), W.BLUE)
    for q in range(3):
        p = c + np.array([32.0 * (q - 1), 13, -36.0]); w.plate(p, UP, Z, (17, 20, 24), RUBY); w.plate(p + UP * 18 + Z * 8, UP, Z, (13, 14, 16), RUBY)
        for e in (-1, 1):
            w.plate(p + np.array([9.0 * e, 30, 5]), Z, UP, (11, 4, 11), GOLD)


def sky(w, tops):
    w.part = "weathercock"
    for q in (2, 6, 9, 13):
        p, s, f, wide = tops[q]; p = p - s * wide * 0.98
        w.plate(p + UP * 40, f, UP, (7, 7, 84), W.BLUE); w.plate(p + UP * 90, f, s, (20, 9, 38), GOLD); w.plate(p + UP * 108 - s * 20, f, UP, (15, 8, 28), GOLD); w.plate(p + UP * 104 + s * 24, f, UP, (13, 8, 34), RUBY)
    w.part = "line of washing"; a, b = np.array([-520.0, 300.0, 520.0]), np.array([-760.0, 330.0, 40.0]); P = [a + (b - a) * t - UP * 60 * math.sin(math.pi * t) for t in np.linspace(0, 1, 14)]; w.rod(P, 5, 5, 40, W.BLUE, normal=UP); f = W.unit(np.cross(b - a, UP)); g = W.unit(b - a)
    for q in range(6):
        p = P[2 + 2 * q] if 2 + 2 * q < 14 else P[12]; T = (RUBY, GOLD, JADE)[q % 3]; w.plate(p - UP * 44, f, UP, (44, 7, 76), T)
        if q % 2 == 0:
            for e in (-1, 1):
                w.plate(p - UP * 24 + g * 34 * e, f, W.unit(g * e - UP * 0.5), (18, 7, 30), T)
    w.part = "cat in the sock"; p = P[7] - UP * 118; w.plate(p + UP * 8, f, UP, (30, 26, 74), GOLD); w.plate(p + UP * 58, f, g, (30, 30, 36), JADE)
    for e in (-1, 1):
        w.plate(p + UP * 80 + g * 12 * e, f, UP, (13, 9, 17), JADE)
    w.part = "pigeon who has gone up one roof"
    for q in range(14):
        a = 3.5 + 0.21 * q; p = on_(a, 420 + 26 * math.sin(2.2 * q), 780); g = np.array([-math.sin(a), 0.2, math.cos(a)]); w.plate(p, UP, g, (17, 15, 38), W.BLUE)
        for e in (-1, 1):
            w.plate(p + np.cross(UP, W.unit(g)) * 23 * e + UP * 8, W.unit(UP - np.cross(UP, W.unit(g)) * 0.4 * e), g, (30, 6, 19), JADE if q % 3 else RUBY)
    w.part = "moon"; c = np.array([340.0, 890.0, 60.0])
    for i in range(70):
        v = (i + 0.5) / 70; R = 142 * math.sqrt(v); a = 2.399963 * i; w.plate(c + np.array([R * math.cos(a), R * math.sin(a), 0]), W.unit(Z + np.array([math.cos(a), math.sin(a), 0]) * R * 0.004), UP, (29, 10, 31), GOLD if i % 6 else W.BLUE)
    w.part = "lady at a window with a saucer"; p, s, f, wide = tops[11]; q = p - UP * 175 + f * 150; w.plate(q - UP * 14, UP, s, (56, 10, 110), GOLD); folk(w, q - UP * 8, f, RUBY, 0.95, GOLD, ((0.8, 0.1), (0.8, 0.1)), W.BLUE); w.ring(q + f * 46 + UP * 66, UP, 17, 7, 9, 9, W.BLUE)


def build(w):
    bag(w)
    tops = roofs(w)
    cats(w, tops)
    street(w)
    sky(w, tops)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "leather bag", "flap of the bag", "stitch", "strap and buckle", "letter sticking out", "house", "window", "steep roof", "chimney", "cat", "bag on a cat", "letter that has been sat on", "lamp post with a cat on it", "cobbles", "church with a clock", "gentleman of the society", "banner", "basket with the lid open", "worried postman", "bicycle", "fish shop", "dog who has been told", "mouse with a postcard", "weathercock", "line of washing", "cat in the sock", "pigeon who has gone up one roof", "moon", "lady at a window with a saucer")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Village", "membrane": "Pawprints", "cytoplasm": ("Envelope", "streams"), "sky": "Hearth"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Chestnut", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.51},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.51},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Swift", "element": "Time", "count": 4},
    {"species": "Acherontia", "element": "Charge", "count": 2},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
