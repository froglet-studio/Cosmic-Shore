"""A great deal of grass in the west of Texas, on a Saturday night in about 1902."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, turned, line

KEY = "fencewasthephone"
SEED = 5251
NAME = "Everybody Was on the Line, and So Was the Cow"
DESCRIPTION = "The telephone company had looked at the map and said no. There were nine farms, and they were ten miles from each other, and it was not worth the wire. But there was wire. It went all the way round every one of them, with spikes on, to keep the cows in. So somebody screwed a telephone to the end of the fence and somebody else screwed one on at the other end, and turned the handle, and it rang. After that the fence was the telephone. If you wanted the Hendersons it was two long rings and a short one, and everybody heard it, because it rang everywhere, and so everybody picked it up. You got your news like that. At seven o\'clock somebody told you the time, and at half past there was a man with a fiddle. They had to hang the wire from the necks of broken bottles, or it went into the posts. When it rained you could not hear a thing. When it stopped in the middle of a word then that was a cow, scratching, and somebody had to get on a horse and go and find which one. The core is the cow. She has had a lovely scratch. She is wondering why it has all gone so quiet."
ORIGIN = {
    "maker": "some people who had a fence already",
    "today": "if they will not bring you a telephone then use what you have got",
    "needs": "a very big cow in the middle with wide horns and a bit of grass in her mouth and a yellow label in her ear, three wires going round and round her from post to post, with a coloured bottle neck at every post, a broken place just by her shoulder with the ends curled up, low hills all the way round with stripes of grass on, nine small houses with the front off and one person in each with something held to his ear, a man with a fiddle playing to a box on the wall, a wind pump with its tail out, one rain cloud a long way off with the rain coming down, a man on a horse with a pair of pliers and a hat, a hawk on a post, and some other cows who did not do it",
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


def horse(w, c, f, team, K=1.5):
    """The horses do not know."""
    s = np.cross(UP, f)
    def q(x, y, z=0.0):
        return c + (f * x + UP * y + s * z) * K
    def rod(pts, a, b, l, t, **k):
        w.rod(pts, a * K, b * K, l * K, t, **k)
    def plate(p, n, g, size, t):
        w.plate(p, n, g, tuple(K * z for z in size), t)
    t2 = GOLD if team != GOLD else RUBY; t3 = RUBY if team != RUBY else JADE
    w.part = "horse"
    rod([q(-74, 0), q(-30, -4), q(20, -2), q(70, 8)], 62, 72, 44, team, normal=UP)
    rod([q(74, 26), q(102, 74), q(112, 116)], 46, 36, 38, team, normal=f, taper=lambda t: 1.2 - 0.4 * t)
    rod([q(112, 122), q(150, 104), q(178, 84)], 34, 32, 30, team, normal=UP, taper=lambda t: 1.15 - 0.4 * t)
    for e in (-1, 1):
        plate(q(108, 148, 11 * e), f, UP, (11, 11, 24), team); plate(q(138, 118, 19 * e), s, UP, (13, 7, 13), t3)
        rod([q(62, -24, 20 * e), q(96 + 16 * e, -62, 20 * e), q(74 + 16 * e, -104, 20 * e)], 20, 20, 40, team, normal=s); rod([q(-66, -24, 20 * e), q(-88 - 16 * e, -70, 20 * e), q(-116 - 14 * e, -104, 20 * e)], 20, 20, 40, team, normal=s)
        plate(q(72 + 16 * e, -112, 20 * e), UP, f, (24, 16, 28), t2); plate(q(-118 - 14 * e, -112, 20 * e), UP, f, (24, 16, 28), t2)
    w.part = "mane and tail"
    for i in range(5):
        plate(q(60 + 11 * i, 58 + 20 * i), W.unit(-f + UP * 0.4), UP, (12, 26, 23), t2)
    rod([q(-84, 14), q(-124, 0), q(-136, -52)], 24, 22, 32, t2, normal=s)
    w.part = "saddle"
    plate(q(-10, 41), UP, f, (60, 12, 62), t3)
    for e in (-1, 1):
        plate(q(-10, 8, 38 * e), s, UP, (56, 9, 52), t3)



FL = -660.0


def cow(w):
    w.part = "cow"
    def hide(x, y, d):
        if d[2] > 0.1 and any(math.hypot(x - 0.44 * e, y - 0.24) < 0.17 for e in (-1, 1)):
            return None
        return W.BLUE if abs(x) < 0.17 + 0.08 * max(0, y) and d[2] > 0 else RUBY if math.sin(3.1 * x + 1.7 * math.sin(2.3 * y) + 0.6) + math.sin(3.7 * y + x) > -0.35 else W.BLUE
    coat(w, hide, 1100, 492, size=(52, 15, 66), along=lambda d: d * d[1] - UP + 1e-3 * X)
    w.part = "eye that is wondering"
    for e in (-1, 1):
        for R, m, wd, t, r in ((98, 14, 24, GOLD, 514), (52, 9, 40, RUBY, 520)):
            p, n = spot(Z, 0.44 * e, 0.24, r); u = W.unit(UP - n * n[1]); s = np.cross(u, n)
            for i in range(m):
                g = math.tau * i / m; o = s * math.cos(g) + u * math.sin(g); tn = -s * math.sin(g) + u * math.cos(g); w.plate(p + o * R, n, tn, (wd, 16, math.tau * R / m * 0.9), t)
        p, n = spot(Z, 0.44 * e, 0.24, 530); w.plate(p, n, UP, (58, 16, 58), RUBY); p, n = spot(Z, 0.47 * e, 0.29, 540); w.plate(p, n, UP, (22, 12, 22), GOLD)
        for i in range(5):
            p, n = spot(Z, (0.44 + 0.075 * (i - 2)) * e, 0.51 - 0.012 * (i - 2) ** 2, 528); w.plate(p, W.unit(n + UP * 0.4), W.unit(UP + n * 0.6 + X * 0.35 * (i - 2) * e), (15, 12, 52), RUBY)
    w.part = "muzzle"
    for j in range(5):
        th = -0.34 + 0.17 * j; m = 11
        for i in range(m):
            x = -1.05 + 2.1 * i / (m - 1); q = np.array([228 * math.sin(x), -192 + 205 * math.sin(th * 1.5), 500 + 150 * math.cos(x) * math.cos(th)]); n = W.unit(np.array([math.sin(x), 1.1 * math.sin(th * 1.5), math.cos(x)])); w.plate(q, n, W.unit(np.cross(UP, n)), (50, 18, 228 * 2.1 / m * 0.98), GOLD)
    for e in (-1, 1):
        w.part = "nostril"; w.ring(np.array([92.0 * e, -138, 668]), W.unit(np.array([0.45 * e, 0.2, 1])), 32, 22, 12, 8, RUBY)
        w.part = "ear"; b = np.array([420.0 * e, 250, 170]); a = W.unit(np.array([1.0 * e, -0.10 if e > 0 else 0.30, 0.10])); f = W.unit(Z - a * a[2] + UP * 0.2)
        s = np.cross(a, f)
        for i in range(6):
            wd = 128 * math.sin(math.pi * (i + 1.2) / 7.4)
            for h in (-1, 1):
                w.plate(b + a * (18 + 44 * i) + s * h * wd * 0.42, W.unit(f - s * h * 0.35), a, (wd * 0.78, 16, 41), RUBY)
        w.part = "horn"; P = [np.array([(230 + 330 * math.sin(1.35 * t)) * e, 410 + 235 * t * t + 40 * t, 40 + 60 * t]) for t in np.linspace(0, 1, 9)]
        w.rod(P, 62, 62, 40, JADE, normal=Z, taper=lambda t: 1.0 - 0.75 * t)
    w.part = "yellow label"; pan(w, np.array([600.0, 170.0, 150.0]), W.unit(np.array([0.2, 0, 1])), UP, 104, 84, GOLD, s=60, thick=12)
    w.part = "bit of grass"
    for i, (g, L) in enumerate(((0.4, 210), (0.9, 170), (-0.25, 140))):
        q = np.array([96.0 + 12 * i, -270, 634]); P = [q + np.array([math.sin(g) * L * t + 46 * t * t, -26 * t - 60 * t * t, 40 * t]) for t in np.linspace(0, 1, 6)]; w.rod(P, 17, 9, 40, JADE, normal=Z)


def fence(w):
    n = 22; tops = []
    for k in range(n):
        a = math.tau * (k + 0.5) / n; R = 740 + 26 * math.sin(3 * a); y = FL + 24 * math.sin(2 * a); tops.append((a, R, y)); w.part = "post"
        for j in range(3):
            w.plate(on_(a, y + 38 + 70 * j, R), on_(a, 0, 1), UP, (26, 26, 67), GOLD)
        w.part = "bottle neck"
        for j in range(3):
            w.ring(on_(a, y + 66 + 58 * j, R - 24), on_(a, 0, 1), 12, 24, 7, 7, (JADE, RUBY, JADE)[(j + k) % 3])
    w.part = "wire"
    for k in range(n):
        a, R, y = tops[k]; b, S, v = tops[(k + 1) % n]; broken = k == 7
        for j in range(3):
            p, q = on_(a, y + 66 + 58 * j, R - 24), on_(b, v + 66 + 58 * j, S - 24)
            if broken:
                w.part = "broken end"
                for c, d, sg in ((p, W.unit(q - p), 1), (q, W.unit(p - q), -1)):
                    P = [c + d * (62 * t) + UP * (30 * (j + 1) * t * t) + d * -26 * t * t for t in np.linspace(0, 1, 5)]; w.rod(P, 8, 8, 16, RUBY, normal=UP)
                w.part = "wire"; continue
            m = 6
            for i in range(m):
                t = (i + 0.5) / m; c = p + (q - p) * t - UP * 26 * 4 * t * (1 - t) * 0.5; w.plate(c, UP, W.unit(q - p - UP * 26 * 2 * (1 - 2 * t)), (8, 8, float(np.linalg.norm(q - p)) / m * 0.80), W.BLUE)
                if i % 2:
                    w.plate(c + (q - p) / m * 0.5, W.unit(q - p), W.unit(UP + on_(a, 0, 0.6 * (-1) ** i)), (8, 8, 30), RUBY)


def hills(w):
    r = np.random.default_rng(1902)
    top = lambda a: -330 + 90 * math.sin(3 * a + 0.4) + 50 * math.sin(7 * a)
    n = 46
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if math.sin(a) > 0.78:
            continue
        for j in range(5):
            t = j / 4; y = FL + 10 + (top(a) - FL) * t; R = min(1010, math.sqrt(1150 ** 2 - (abs(y) + 50) ** 2) - 4) - 60 * (1 - t); w.part = "hill"; w.plate(on_(a, y, R), W.unit(on_(a, -0.9, 1)), on_(a + 1.57, 0, 1), ((top(a) - FL) / 4 * 1.12, 16, math.tau * R / n * 0.95), JADE if (j + int(1.7 * math.sin(3 * a))) % 3 == 0 else W.BLUE)
    w.part = "grass"
    for i in range(230):
        g = 2.39996 * i; R = 850 * math.sqrt((i + 6) / 236)
        q = np.array([R * math.cos(g), FL - 6, R * math.sin(g)])
        for e in (-1, 1):
            w.plate(q + UP * 20 + X * 17 * e, W.unit(Z + X * 0.4 * e), W.unit(UP + X * 0.45 * e), (11, 6, 46 + 14 * (i % 3)), JADE)
    w.part = "ground"
    for i in range(-7, 8):
        for j in range(-7, 8):
            x, z = 114.0 * i, 114.0 * j
            if x * x + z * z < 850 ** 2:
                w.plate(np.array([x, FL - 26, z]), UP, Z, (110, 16, 110), W.BLUE)
    for i in range(9):
        a = 0.80 - 4.75 * i / 8; o = on_(a, 0, 1); s = on_(a + 1.5708, 0, 1); y = top(a) + 24; c = on_(a, y, min(930, math.sqrt(1130 ** 2 - (abs(y) + 170) ** 2)) - 40)
        w.part = "house with the front off"; pan(w, c + UP * 74 + o * 52, o, UP, 148, 176, GOLD, s=80, thick=14); w.plate(c - UP * 6, UP, s, (118, 14, 184), GOLD)
        for e in (-1, 1):
            pan(w, c + UP * 74 + s * 90 * e, s, UP, 148, 104, GOLD, s=100, thick=14); w.plate(c + UP * 182 + s * 50 * e, W.unit(UP + s * 0.72 * e), o, (132, 16, 142), RUBY)
        w.part = "telephone on the wall"; w.plate(c + UP * 96 + o * 38 - s * 44, o, UP, (34, 18, 54), RUBY); w.part = "somebody listening"
        p, f, u, s2 = man(w, c + s * 8, W.unit(-o - s * 0.5), (JADE, W.BLUE, RUBY)[i % 3], 0.46, GOLD, ((0.15, 0.9), (0.3, -0.3)), RUBY if i % 3 != 2 else JADE); w.part = "thing held to his ear"; w.plate(p(4, 137, -40), s2, u, (22, 26, 30), JADE); w.plate(p(4, 160, -46), s2, u, (12, 14, 14), JADE)
        w.part = "wire up to the house"; q = on_(a, FL + 180, 726)
        for t in np.linspace(0.1, 0.9, 7):
            w.plate(q + (c + UP * 120 - o * 40 - q) * t - UP * 40 * 4 * t * (1 - t) * 0.6, o, W.unit(c + UP * 120 - o * 40 - q), (6, 6, 34), W.BLUE)


def others(w):
    w.part = "man with a fiddle"
    p, f, u, s = man(w, np.array([255.0, FL - 14, 640.0]), W.unit(np.array([0.6, 0, 0.8])), JADE, 0.86, GOLD, ((0.9, 0.3), (0.7, 0.2)), RUBY); w.part = "fiddle"; q = p(66, 236, -30); d = W.unit(f * 0.8 - s * 0.7 + u * 0.1)
    for x, wd in ((-34, 44), (-8, 34), (18, 40)):
        w.plate(q + d * x, W.unit(u + f * 0.3), d, (wd, 14, 24), RUBY)
    w.rod([q + d * 32, q + d * 104], 10, 10, 36, RUBY, normal=u); w.rod([q + u * 14 - f * 70 + s * 40, q + u * 20 + f * 90 - s * 10], 6, 6, 40, W.BLUE, normal=u)
    w.part = "box on the wall"; c = p(150, 190, 40); w.plate(c, f, u, (74, 40, 118), GOLD); w.ring(c - f * 30 + u * 6, f, 16, 34, 9, 9, RUBY)
    for e in (-1, 1):
        w.plate(c - f * 24 + u * 44 + s * 18 * e, f, u, (20, 14, 20), JADE)
    for j in range(2):
        w.plate(c - u * (100 + 78 * j) + f * 10, f, u, (26, 26, 74), GOLD)
    w.part = "man on a horse"
    c = np.array([-330.0, FL - 10, 640.0]); f = W.unit(np.array([0.85, 0, 0.55])); s = np.cross(UP, f)
    for a in (-1, 1):
        for b in (-1, 1):
            w.rod([c + f * 72 * a + s * 24 * b, c + f * 66 * a + s * 22 * b + UP * 96], 22, 24, 48, RUBY, normal=f)
    for i in range(5):
        for e in (-1, 1):
            w.plate(c + f * (-76 + 38 * i) + s * 20 * e + UP * (132 + 3 * abs(i - 2)), W.unit(s * e + UP * 0.35), f, (72, 32, 36), RUBY)
    w.rod([c + f * 88 + UP * 150, c + f * 132 + UP * 224], 44, 34, 40, RUBY, normal=s); w.plate(c + f * 160 + UP * 226, W.unit(UP + f * 0.5), W.unit(f - UP * 0.5), (34, 34, 76), RUBY)
    for i in range(4):
        w.plate(c - f * (100 + 9 * i) + UP * (140 - 30 * i), f, W.unit(UP + f * 0.3), (20, 12, 30), JADE)
    p, f2, u, s2 = man(w, c + UP * 92 + f * 4, W.unit(np.array([0.5, 0, 0.9])), GOLD, 0.66, JADE, ((0.7, 0.9), (0.6, -0.1)), JADE); w.plate(p(4, 218, 0), u, f2, (104, 9, 104), W.BLUE); w.ring(p(4, 236, 0), u, 26, 28, 10, 9, W.BLUE); w.part = "pliers"
    for e in (-1, 1):
        w.plate(p(66, 232, -34 + 7 * e), f2, W.unit(u + s2 * 0.25 * e), (8, 8, 54), RUBY)
    w.part = "cow who did not do it"
    for x, z, dx, dz in ((-700.0, 330.0, 0.6, 0.8), (640.0, 440.0, -0.9, 0.3), (-560.0, -560.0, 1, 0.2), (520.0, -560.0, -1, 0.4)):
        c = np.array([x, FL - 12, z]) * np.array([0.86, 1, 0.86]); f = W.unit(np.array([dx, 0, dz])); s = np.cross(UP, f)
        for a in (-1, 1):
            for b in (-1, 1):
                w.plate(c + f * 48 * a + s * 22 * b + UP * 30, f, UP, (20, 20, 58), W.BLUE)
        for i in range(4):
            w.plate(c + f * (-54 + 36 * i) + UP * 92, UP, f, (76, 66, 34), W.BLUE if i % 2 else RUBY)
        w.plate(c + f * 94 + UP * 96, f, UP, (42, 40, 58), RUBY); w.plate(c + f * 120 + UP * 84, f, UP, (34, 16, 26), GOLD); w.rod([c + f * 92 + UP * 146 - s * 46, c + f * 92 + UP * 132, c + f * 92 + UP * 146 + s * 46], 10, 10, 24, JADE, normal=f)
    w.part = "wind pump"
    c = np.array([680.0, FL - 10, -120.0])
    for a in (-1, 1):
        for b in (-1, 1):
            w.rod([c + X * 74 * a + Z * 74 * b, c + UP * 640 + X * 16 * a + Z * 16 * b], 14, 14, 78, GOLD, normal=X)
    h = c + UP * 672; ax = W.unit(np.array([-0.45, 0, 0.9]))
    for i in range(14):
        g = math.tau * i / 14; o = UP * math.cos(g) + np.cross(ax, UP) * math.sin(g); w.plate(h + ax * 34 + o * 92, W.unit(ax + np.cross(ax, o) * 0.7), o, (34, 8, 98), JADE if i % 2 else GOLD)
    w.ring(h + ax * 34, ax, 28, 14, 14, 9, RUBY); w.rod([h, h - ax * 120], 11, 11, 40, GOLD, normal=UP); w.plate(h - ax * 158, np.cross(ax, UP), ax, (84, 9, 74), RUBY)
    w.part = "rain cloud"
    c = np.array([-690.0, 520.0, 60.0])
    for i in range(9):
        g = 2.39996 * i; ball(w, c + np.array([math.cos(g) * 40 * math.sqrt(i) * 0.7, 14 * math.sin(3 * i), math.sin(g) * 58 * math.sqrt(i)]), 74 - 4 * i, UP, W.BLUE, 48, 13)
    w.part = "rain"
    for i in range(48):
        g = 2.39996 * i; R = 19 * math.sqrt(i); w.plate(c + np.array([math.cos(g) * R * 0.8, -110 - 61 * (i * 7 % 11), math.sin(g) * R * 1.3]), Z, W.unit(UP + X * 0.12), (7, 7, 50), W.BLUE)
    w.part = "hawk on a post"
    c = on_(math.tau * 3.5 / 22, FL + 297, 742)
    ball(w, c + UP * 26, 28, UP, RUBY, 20, 9); ball(w, c + UP * 66, 18, UP, GOLD, 14, 7); w.plate(c + UP * 62 + Z * 20, W.unit(Z - UP * 0.4), UP, (8, 9, 15), RUBY)
    for e in (-1, 1):
        w.plate(c + UP * 22 + X * 28 * e, X, W.unit(UP * -1 - Z * 0.4), (32, 8, 62), GOLD)


def build(w):
    cow(w)
    fence(w)
    others(w)
    hills(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cow", "eye that is wondering", "muzzle", "nostril", "ear", "horn", "yellow label", "bit of grass", "post", "bottle neck", "wire", "broken end", "hill", "grass", "ground", "house with the front off", "telephone on the wall", "somebody listening", "thing held to his ear", "wire up to the house", "man with a fiddle", "fiddle", "box on the wall", "man on a horse", "pliers", "cow who did not do it", "wind pump", "rain cloud", "rain", "hawk on a post")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Wagontrain", "membrane": "Wagontrain", "cytoplasm": ("Burr", "streams"), "sky": "Tipis"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Bison", "element": "Mass", "count": 4},
    {"species": "Grasshopper", "element": "Time", "count": 4},
    {"species": "Kestrel", "element": "Charge", "count": 4},
    {"species": "Hornet", "element": "Space", "count": 4},
]
HIVES = []
