"""San Diego in January 1916, in the fourth week."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "hecouldmakeitrain"
SEED = 5263
NAME = "He Said That He Could Make It Rain, and Then He Could"
DESCRIPTION = "There was a man who sold sewing machines, and he said that he could make it rain. The lake was a third full, so the town said that if he filled it they would give him ten thousand dollars, and everybody laughed, and nobody wrote it down. He built a tower by the lake and put some pans on the top, and he would not say what was in the pans. It smelled. On the fifth of January it rained. That was very good. On the tenth it rained harder. They rang him up, and he said that he had not really started. Then the river went over the top, and the bridges went, and they put wagons full of coal on the railway bridge to hold it down, and it took the wagons. Then one dam went. He walked sixty miles into town to get his money, and there was a crowd, so he told them that he was somebody else. The council said that it had been an act of God. He said in that case God had been very prompt. The core is the cloud. It had been on its way there anyway. It has never told anybody."
ORIGIN = {
    "maker": "a sewing machine salesman and some pans",
    "today": "if somebody says that they can do a thing then write down what you will pay",
    "needs": "a cloud with lumps all over it and lightning coming out, and long slanting rods of rain under it everywhere, a tall wooden tower with pans on the top and steam going up out of them, a man in a hat on a ladder with a spoon, a railway bridge with wagons on it and the end of it gone, wagons in the water, houses floating with people sitting on the roofs, a dam with a hole in it and the water coming through, a cow on a door, four men from the town in tall hats holding one umbrella, a rowing boat in the main street, and waves all over the floor",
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



FL = -560.0
wave = lambda x, z: 20 * math.sin(x * 0.011 + 0.6 * math.sin(z * 0.006)) + 13 * math.sin(z * 0.016 + x * 0.004)


def cloud(w):
    r = np.random.default_rng(1916); K = [(W.unit(np.array([r.normal(), r.normal() * 0.8, r.normal()])), r.uniform(90, 175)) for _ in range(30)]; w.part = "cloud"
    for k, R in K:
        c = k * 505; m = int(R * R / 270)
        for d in W.fibonacci(m):
            p = c + d * R; n = np.linalg.norm(p)
            if n < 500 or float(d @ k) < 0.05 or any(np.linalg.norm(p - a * 505) < b - 12 for a, b in K if a is not k):
                continue
            w.plate(p, d, W.unit(np.cross(d, UP) + 1e-3 * X), (40, 17, 52), RUBY if d[1] < -0.15 else W.BLUE)
    coat(w, lambda x, y, d: RUBY if y < -0.1 else W.BLUE, 620, 486, size=(60, 14, 74)); w.part = "lightning"
    for i, (a, b) in enumerate(((1.02, 0.6), (2.02, -0.6), (0.1, 0.4), (3.2, -0.4), (-1.2, 0.3))):
        c = on_(a, -120, 660); s = on_(a + 1.5708, 0, 1); P = [c]
        for q in range(5):
            P.append(P[-1] - UP * (104 if q % 2 == 0 else 40) + s * (62 if q % 2 else -48) * b * 2)
        P = [p for p in P if p[1] > FL + 10]; w.rod(P, 38, 20, 40, GOLD, normal=on_(a, 0, 1), taper=lambda t: 1.1 - 0.6 * t)


def rain(w):
    r = np.random.default_rng(10000); w.part = "rain"; d = W.unit(np.array([0.24, -1, 0.0]))
    for i in range(430):
        a = r.uniform(0, math.tau); R = math.sqrt(r.uniform(0.30, 1)) * 960; y = r.uniform(FL + 50, 160); p = on_(a, y, R)
        if np.linalg.norm(p) > 1080 or np.linalg.norm(p) < 640 or (abs(p[0]) < 120 and p[2] > 700):
            continue
        w.plate(p, on_(a, 0, 1), d, (9, 9, r.uniform(54, 118)), JADE if i % 3 else W.BLUE)


def flood(w):
    w.part = "flood"
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, z = 98.0 * i + 49 * (j % 2), 98.0 * j
            if x * x + z * z < 940 ** 2:
                h = wave(x, z); n = W.unit(np.array([-(wave(x + 9, z) - wave(x - 9, z)) / 18, 1, -(wave(x, z + 9) - wave(x, z - 9)) / 18])); w.plate(np.array([x, FL + h, z]), n, W.unit(Z - n * n[2]), (94, 18, 94), JADE if h > 21 else W.BLUE)
    w.part = "house that is floating"
    for i, (x, z, a, t) in enumerate(((-640.0, 330.0, 0.5, 0.16), (560.0, 420.0, 2.2, -0.2), (-720.0, -20.0, 1.4, 0.13), (720.0, -120.0, 0.3, 0.2), (-430.0, -640.0, 2.0, -0.15), (400.0, -660.0, 1.0, 0.15))):
        c = np.array([x, FL + wave(x, z) + 8, z]); u = W.unit(UP + on_(a, 0, t)); f = W.unit(on_(a, 0, 1) - u * float(u @ on_(a, 0, 1))); s = np.cross(u, f); T = (GOLD, RUBY)[i % 2]
        for e in (-1, 1):
            for q in (-1, 1):
                w.plate(c + s * 72 * e + f * 46 * q + u * 58, s, f, (112, 13, 88), T); w.plate(c + f * 92 * e + s * 36 * q + u * 58, f, s, (112, 13, 69), T); w.plate(c + f * 100 * e + s * 36 * q + u * 66, f, u, (32, 9, 40), JADE)
            w.plate(c + s * 45 * e + u * 144, W.unit(u + s * 0.8 * e), f, (118, 14, 218), W.BLUE)
        w.part = "person on a roof"; man(w, c + u * 172, Z if z > 0 else -Z, JADE if i % 2 else RUBY, 0.46, GOLD, ((0.1, 1.0), (0.2, 0.9)), RUBY if i % 2 else JADE); w.part = "house that is floating"
    w.part = "cow on a door"; c = np.array([-90.0, FL + 34, 840.0]); c = np.array([215.0, FL + wave(215, 830) + 18, 830.0]); f = W.unit(np.array([-1.0, 0, 0.25])); s = np.cross(UP, f); w.plate(c, UP, f, (104, 13, 212), GOLD)
    for i in range(3):
        for e in (-1, 1):
            w.plate(c + f * (-50 + 38 * i) + s * 24 * e + UP * 74, s, f, (54, 12, 36), RUBY if (i + e) % 2 else W.BLUE)
        w.plate(c + f * (-50 + 38 * i) + UP * 104, UP, f, (48, 12, 36), W.BLUE)
    for e in (-1, 1):
        for x in (-48, 26):
            w.plate(c + f * x + s * 18 * e + UP * 26, s, UP, (13, 13, 44), W.BLUE)
        w.plate(c + f * 66 + s * 30 * e + UP * 128, f, s, (11, 8, 25), RUBY)
    w.plate(c + f * 72 + UP * 112, f, UP, (32, 40, 48), RUBY); w.plate(c + f * 96 + UP * 100, f, s, (20, 13, 30), GOLD)


def tower(w):
    c = np.array([-430.0, FL + 6, 560.0]); w.part = "wooden tower"; H = 330
    for sx in (-1, 1):
        for sz in (-1, 1):
            w.rod([c + X * 74 * sx + Z * 74 * sz, c + X * 46 * sx + Z * 46 * sz + UP * H], 17, 17, 60, GOLD, normal=X)
    for j in range(4):
        b = 70 - 7 * j; y = 40 + 76 * j
        for q in range(4):
            g = q * 1.5708; o = on_(g, 0, 1); t = on_(g + 1.5708, 0, 1); w.plate(c + o * b + UP * y, o, t, (13, 11, 2 * b), RUBY); w.plate(c + o * (b - 3) + UP * (y + 38), o, W.unit(t * b * 2 + UP * 76 * (-1) ** (j + q)), (10, 9, 1.9 * b), GOLD)
    for q in range(4):
        w.plate(c + UP * H + X * (-51 + 34 * q), UP, Z, (32, 14, 142), RUBY)
    w.part = "pan"
    for x, z in ((-36, -36), (36, -30), (-34, 36), (38, 38)):
        p = c + X * x + Z * z + UP * (H + 18); w.ring(p, UP, 29, 21, 9, 10, JADE); w.plate(p - UP * 4, UP, X, (40, 9, 40), GOLD); w.part = "steam"
        for k in range(7):
            w.plate(p + UP * (30 + 27 * k) + X * 15 * math.sin(k * 1.1 + x) + Z * 11 * math.cos(k + z), UP, on_(k, 0, 1), (18 + 4 * k, 10, 24 + 4 * k), W.BLUE if k % 3 else RUBY)
        w.part = "pan"
    w.part = "man on the ladder"; f = W.unit(np.array([0.5, 0, 0.86])); s = np.cross(UP, f); b = c + f * 122
    for e in (-1, 1):
        w.rod([b + s * 22 * e, c + f * 66 + s * 22 * e + UP * (H - 4)], 10, 10, 52, W.BLUE, normal=f)
    for q in range(9):
        t = q / 8.5; w.plate(b * (1 - t) + (c + f * 66 + UP * H) * t, f, s, (9, 9, 42), W.BLUE)
    p = b * 0.45 + (c + f * 66 + UP * H) * 0.55 + f * 26; man(w, p, -f, JADE, 0.66, GOLD, ((0.3, 0.9), (0.6, 0.2)), RUBY); w.plate(p + UP * 142, UP, s, (72, 9, 72), RUBY); w.ring(p + UP * 154, UP, 20, 20, 9, 9, RUBY)


def townsmen(w):
    w.part = "man from the town in a tall hat"; c = np.array([30.0, FL + 26, 720.0])
    for i in range(4):
        p = c + X * (-93 + 62 * i) + Z * 12 * (i % 2); p = p * np.array([1, 0, 1]) + UP * (FL + wave(p[0], p[2]) - 12); man(w, p, W.unit(Z + X * (0.4 if i < 2 else -0.4)), RUBY if i % 2 else JADE, 0.70, GOLD, ((0.6, 0.1), (0.5, 0.2)), W.BLUE); w.ring(p + UP * 170, UP, 20, 44, 9, 9, RUBY if i % 2 else JADE); w.plate(p + UP * 150, UP, X, (58, 9, 58), RUBY if i % 2 else JADE)
    w.part = "umbrella"; h = c + UP * 262; w.rod([c + UP * 90, h], 9, 9, 50, W.BLUE, normal=Z)
    for q in range(12):
        for j in range(2):
            g = q * math.tau / 12; o = on_(g, 0, 1); w.plate(h + o * (32 + 54 * j) - UP * (3 + 23 * j), W.unit(UP + o * (0.2 + 0.4 * j)), o, ((32 + 54 * j) * 0.50, 10, 54), GOLD if q % 2 else RUBY)


def bridge(w):
    w.part = "railway bridge"
    for i in range(16):
        a = 0.62 - 0.115 * i; c = on_(a, -250, 830); s = on_(a + 1.5708, 0, 1); o = on_(a, 0, 1); drop = 0 if i > 3 else (4 - i) ** 2 * 13; c = c - UP * drop; t = W.unit(s - UP * 0.0 + UP * (-0.55 * (4 - i) / 4 if i < 4 else 0) * 1)
        if i in (3, 4):
            continue
        w.plate(c, UP if i > 3 else W.unit(np.cross(t, o)), t, (74, 15, 93), RUBY)
        for e in (-1, 1):
            w.plate(c + o * 30 * e + UP * 13, UP, t, (9, 11, 93), W.BLUE)
        if i % 2 and i > 3:
            for e in (-1, 1):
                w.rod([c + o * 28 * e - UP * 10, c + o * 58 * e - UP * 290], 16, 16, 56, GOLD, normal=s)
            w.plate(c - UP * 150, s, o, (13, 11, 88), GOLD)
    w.part = "wagon full of coal"
    for i in (5, 6, 7, 8, 9, 11, 12):
        a = 0.62 - 0.115 * i; c = on_(a, -222, 830); s = on_(a + 1.5708, 0, 1); o = on_(a, 0, 1)
        for e in (-1, 1):
            w.plate(c + o * 30 * e + UP * 28, o, s, (46, 10, 80), JADE)
        for q in range(4):
            w.plate(c + UP * (48 + 7 * (q % 2)) + s * (-28 + 19 * q), W.unit(UP + s * 0.4 * (-1) ** q), o, (24, 20, 46), W.BLUE)
    w.part = "wagon in the water"
    for x, z, a in ((620.0, 640.0, 0.6), (840.0, 210.0, 1.9)):
        c = np.array([x, FL + 40, z]); u = W.unit(on_(a, 1, 1)); f = W.unit(np.cross(u, UP)); s = np.cross(u, f)
        if np.linalg.norm(c) < 1080:
            for e in (-1, 1):
                w.plate(c + s * 32 * e, s, f, (56, 11, 104), JADE)
            w.plate(c - u * 26, u, f, (60, 11, 104), RUBY)
            for q in (-1, 1):
                w.ring(c - u * 44 + f * 34 * q, s, 17, 9, 9, 9, GOLD)


def dam(w):
    w.part = "dam with a hole in it"
    for i in range(15):
        a = math.pi + 0.62 - 0.118 * i + (0.0); a = math.pi - 0.55 + 0.118 * i; o = -on_(a, 0, 1); s = on_(a + 1.5708, 0, 1)
        for j in range(6):
            if (i - 7) ** 2 / 5.0 + (j - 2.5) ** 2 / 4.0 < 1:
                continue
            w.plate(on_(a, FL + 60 + 76 * j, 930 + 5 * j), W.unit(o + UP * 0.1), s, (73, 26, 106), W.BLUE if (i + j) % 6 else GOLD)
    w.part = "water coming through"; a = math.pi - 0.55 + 0.118 * 7; o = -on_(a, 0, 1); s = on_(a + 1.5708, 0, 1)
    for k in range(5):
        for q in range(8):
            f = q / 7; w.plate(on_(a, 0, 1) * (930 - 300 * f) + s * (k - 2) * (48 + 34 * f) + UP * (FL + 230 - 200 * f * f), W.unit(UP + o * 1.1 * f + 0.5 * o), W.unit(o - UP * 1.2 * f), (46 + 20 * f, 16, 50), JADE if (k + q) % 3 else W.BLUE)


def build(w):
    cloud(w)
    tower(w)
    townsmen(w)
    bridge(w)
    dam(w)
    flood(w)
    rain(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cloud", "lightning", "rain", "flood", "house that is floating", "person on a roof", "cow on a door", "wooden tower", "pan", "steam", "man on the ladder", "man from the town in a tall hat", "umbrella", "railway bridge", "wagon full of coal", "wagon in the water", "dam with a hole in it", "water coming through")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Suds", "membrane": "Brollies", "cytoplasm": ("Drop", "rings"), "sky": "Perfectlysafe"}
FLORA = [
    {"species": "Willow", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "GiantPad", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.55},
    {"species": "WaterHyacinth", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PampasGrass", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Tadpole", "element": "Mass", "count": 4},
    {"species": "Heron", "element": "Time", "count": 4},
    {"species": "TreeFrog", "element": "Charge", "count": 4},
    {"species": "Mayfly", "element": "Space", "count": 4},
]
HIVES = []
