"""A street in Paris, in January 1910, with the river in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "puffofair"
SEED = 5339
NAME = "At Ten to Eleven They All Stopped"
DESCRIPTION = "There were clocks on all of the corners, and they all said the same thing. There was an engine house, and once a minute it gave a puff of air, and the puff went down the pipes under the streets, for miles and miles, and every clock in the city felt it and went on by one. If you had the money you could have a pipe up to your bedroom. People came from other countries to look. In thirty years it had hardly ever been late. Then it rained for a very long time, and the river came up, and it did not only come over the walls, it came up through the drains and the station and out of the cellars. And one night it got into the engine house. At about ten to eleven every clock in Paris stopped at once. Nobody noticed for a while. Everybody looked at a clock and thought that they were early. The core is the big one, on the corner. It has been ten to eleven for a week, and there is a man in a boat who only wants to know if he has missed his train."
ORIGIN = {
    "maker": "one puff of air a minute",
    "today": "a clock that has stopped is right about being early",
    "needs": "a great round clock with its hands at ten to eleven, copper pipes coming out of it and going down into the water, iron posts with smaller clocks that all say the same, a street under water with planks to walk along, a man in a rowing boat with a suitcase, a lady being carried by a policeman, a man on two chairs who is moving them one at a time, a postman in a bath, tall houses with shutters and small iron balconies, baskets of bread let down on ropes, an engine house with a chimney and no smoke, a tram that has given up, ducks, a cat on an awning, barrels floating, and a tall iron tower a long way off",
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
def dial(w, c, n, R, big=False):
    """A clock that says ten to eleven. n is where it looks, R how big."""
    n = W.unit(n); u = W.unit(UP - n * n[1]); s = np.cross(u, n); T1, T2 = (GOLD, RUBY)

    def way(h):
        a = math.tau * h / 12; return u * math.cos(a) + s * math.sin(a)
    w.ring(c, n, R, 0.20 * R, 0.17 * R, 16 if not big else 44, T1); w.plate(c - n * 0.06 * R, n, u, (1.34 * R, 0.05 * R, 1.34 * R), W.BLUE) if not big else None
    for h in range(12):
        d = way(h); w.plate(c + d * 0.78 * R + n * 0.03 * R, n, d, (0.07 * R, 0.07 * R, (0.24 if h % 3 == 0 else 0.14) * R), T2)
    for h, L, b in ((10 + 5 / 6, 0.46, 0.11), (10.0, 0.70, 0.075)):
        d = way(h); w.plate(c + d * L * R * 0.52 + n * (0.09 + 0.05 * (b < 0.1)) * R, n, d, (b * R, 0.05 * R, L * R), JADE)
    w.ring(c + n * 0.12 * R, n, 0.09 * R, 0.10 * R, 0.07 * R, 8, T1)


def great_clock(w):
    n = 640; w.part = "white face of the clock"
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); front = d[2] > 0.42; w.part = "white face of the clock" if front else "copper case of the clock"; w.plate(d * 480, d, W.unit(np.cross(d, UP) + 0.01 * X) if front else W.unit(UP - d * d[1] + 0.01 * X), (40, 13, 40) if front else (34, 15, 54), W.BLUE if front else GOLD if i % 6 else RUBY)
    w.part = "rim of the clock"; w.ring(np.array([0.0, 0, 215.0]), Z, 462, 62, 48, 46, RUBY); w.ring(np.array([0.0, 0, 262.0]), Z, 436, 24, 26, 46, GOLD)

    def on_face(x, y, r):
        d = W.unit(np.array([-x, y, math.sqrt(max(1.0, 500.0 ** 2 - x * x - y * y))])); return d * r, d
    w.part = "mark for the hour"
    for h in range(12):
        a = math.tau * h / 12
        for j in range(2 if h % 3 else 3):
            r = 352 - 44 * j; p, d = on_face(r * math.sin(a), r * math.cos(a), 522); p2, _ = on_face((r - 10) * math.sin(a), (r - 10) * math.cos(a), 522); g = W.unit(p - p2); w.plate(p, d, g, (44 if h % 3 == 0 else 26, 24, 42), RUBY)
    w.part = "mark for the minute"
    for h in range(60):
        a = math.tau * h / 60; p, d = on_face(392 * math.sin(a), 392 * math.cos(a), 520); w.plate(p, d, W.unit(X * -math.sin(a) + UP * math.cos(a)), (9, 16, 20), JADE)
    w.part = "hand of the clock"
    for h, L, b in ((10 + 5 / 6, 210, 58), (10.0, 330, 38)):
        a = math.tau * h / 12
        for j in range(7):
            r = -46 + (L + 46) * (j + 0.5) / 7; p, d = on_face(r * math.sin(a), r * math.cos(a), 556 if b > 50 else 576); w.plate(p, d, W.unit(X * -math.sin(a) + UP * math.cos(a)), (b * (1.0 if j < 6 else 0.5), 17, (L + 46) / 7 * 0.96), JADE)
    w.ring(np.array([0.0, 0, 592.0]), Z, 36, 24, 26, 12, GOLD); w.plate(np.array([0.0, 0, 596.0]), Z, UP, (34, 24, 34), GOLD)


def pipes(w):
    w.part = "copper pipe"
    for a, h in ((0.52, 120), (0.20, -60), (2.62, 120), (2.94, -60), (3.7, 60), (4.4, 160), (5.2, 160), (5.9, 40)):
        P = [on_(a, h, 478 if abs(h) < 100 else 462), on_(a, h + 30, 590), on_(a, h - 40, 670), on_(a, h - 160, 690), on_(a, FL + 20, 690)]
        for i, (A, B) in enumerate(zip(P[:-1], P[1:])):
            g = W.unit(B - A); L = np.linalg.norm(B - A); m = max(1, int(L / 70))
            for k in range(m):
                w.ring(A + g * L * (k + 0.5) / m, g, 24, L / m * 0.95, 14, 8, GOLD if (i + k) % 3 else RUBY)


def street(w):
    r = np.random.default_rng(62)
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 78.0 * i + 39 * (j % 2), 78.0 * j
            if math.hypot(x, z) < 880:
                h = 9 * math.sin(x / 46 + z / 62); w.part = "water in the street"; w.plate(np.array([x, FL - 12 + h, z]), W.unit(UP - X * 0.18 * math.cos(x / 46 + z / 62)), X, (74, 9, 70), JADE if h > 5 else W.BLUE)
    n = 22
    for i in range(n):
        a = math.tau * (i + 0.5) / n; o = on_(a, 0, 1); t = on_(a + 1.57, 0, 1); wide = math.tau * 985 / n
        if math.sin(a) > 0.76 or i in (15,):
            continue
        tall = 5 + (i * 5) % 3
        for y in range(tall):
            for k in range(3):
                h = FL + 45 + 92 * y; p = on_(a, h, 985) + t * wide * (k - 1) / 3.05
                if np.linalg.norm(p) > 1120:
                    continue
                w.part = "wall of a house"; w.plate(p, o, UP, (wide / 3.1, 22, 88), W.BLUE); w.part = "window"; w.plate(p - o * 19, o, UP, (27, 9, 54), RUBY if (i + y + k) % 4 else GOLD); w.part = "shutter"
                for e in (-1, 1):
                    w.plate(p - o * 21 + t * 25 * e, o, UP, (15, 6, 56), JADE)
            w.part = "small iron balcony"
            if y % 2:
                w.plate(on_(a, FL + 12 + 92 * y, 950), UP, t, (34, 6, wide * 0.86), RUBY)
        if tall < 7:
            w.part = "roof"; w.plate(on_(a, FL + 92 * tall + 32, 955), W.unit(UP * 0.7 - o * 0.7), t, (84, 14, wide * 0.94), RUBY)
    w.part = "iron tower a long way off"; b = on_(math.tau * 15.5 / n, FL, 960); s = on_(math.tau * 15.5 / n + 1.57, 0, 1)
    for y in range(13):
        q = 96 * (1 - y / 13) ** 1.7 + 6
        for e in (-1, 1):
            w.plate(b + UP * (24 + 50 * y) + s * q * e, -on_(4.55, 0, 1), W.unit(UP - s * 0.24 * e * (1 - y / 13)), (13, 13, 49), GOLD)
        if y in (3, 6):
            w.plate(b + UP * (24 + 50 * y), UP, s, (22, 12, 2 * q), GOLD)


def everybody(w):
    w.part = "iron post with a clock"
    for a, R, h in ((0.72, 740, 250), (0.12, 830, 290), (2.42, 740, 250), (3.02, 830, 290), (3.9, 850, 320), (5.5, 850, 320), (4.9, 860, 300)):
        b = on_(a, FL, R); o = W.unit(on_(a, 0, -1) * 0.4 + Z * 0.8) if math.sin(a) > 0 else W.unit(-b * np.array([1, 0, 1]))
        for y in range(int(h / 60)):
            w.plate(b + UP * (32 + 60 * y), Z, UP, (19 if y else 34, 19 if y else 34, 58), RUBY)
        w.part = "clock on a post"; dial(w, b + UP * (h + 62), o, 62); w.part = "iron post with a clock"
    w.part = "plank to walk along"
    for q in range(7):
        x = -270.0 + 92 * q; z = 690 + 16 * math.sin(q); w.plate(np.array([x, FL + 48, z]), UP, X, (54, 9, 88), GOLD)
        if q % 2 == 0:
            for e in (-1, 1):
                w.plate(np.array([x, FL + 22, z + 18 * e]), Z, UP, (8, 8, 44), GOLD)
    w.part = "somebody on the planks"
    for q, (x, T, f) in enumerate(((-180.0, RUBY, -X), (10.0, JADE, X), (210.0, RUBY, X))):
        c = np.array([x, FL + 54, 690 + 16 * math.sin((x + 270) / 92)]); folk(w, c, f, T, 0.95, GOLD, ((0.5, 0.2), (0.4, -0.3)), W.BLUE); w.ring(c + UP * 134, UP, 25 if q % 2 else 13, 9, 11, 10, RUBY); w.plate(c + UP * 150, UP, X, (22, 24, 22), RUBY)
    w.part = "man in a rowing boat"; c = np.array([-60.0, FL + 6, 850.0]); g = W.unit(np.array([0.94, 0, -0.3])); s = np.cross(UP, g)
    for q in range(7):
        t = (q - 3) / 3.6; h = 38 * (1 - t * t) ** 0.6 + 4
        for e in (-1, 1):
            w.plate(c + g * 31 * (q - 3) + s * h * e + UP * 20, W.unit(s * e - UP * 0.4), g, (40, 8, 30), RUBY if q % 2 else GOLD)
    folk(w, c + UP * 6 - g * 12, g, W.BLUE, 1.05, GOLD, ((0.8, 0.1), (0.8, 0.1)), JADE); w.plate(c + g * 52 + UP * 34, s, g, (40, 20, 54), JADE)
    for e in (-1, 1):
        w.rod([c + s * 34 * e + UP * 52, c + s * 84 * e + UP * 28, c + s * 128 * e + UP * 10], 7, 7, 40, GOLD, normal=g)
    w.part = "policeman carrying a lady"; c = np.array([330.0, FL + 2, 760.0]); f = W.unit(np.array([-0.5, 0, 0.8])); folk(w, c, f, JADE, 1.3, GOLD, ((0.7, 0.4), (0.7, 0.4)), JADE); w.ring(c + UP * 184, UP, 21, 22, 12, 10, RUBY); s = np.cross(UP, f); p = c + f * 46 + UP * 116; w.plate(p, UP, s, (44, 38, 108), RUBY); w.plate(p + s * 72 + UP * 8, s, UP, (30, 30, 34), GOLD); w.ring(p + s * 74 + UP * 32, UP, 30, 8, 13, 11, W.BLUE)
    w.part = "man on two chairs"; c = np.array([-420.0, FL, 640.0])
    for m in (0, 1):
        b = c + X * 84 * m - Z * 10 * m; w.plate(b + UP * 58, UP, X, (48, 9, 48), GOLD); w.plate(b + X * 24 * (2 * m - 1) + UP * 92, X, UP, (44, 8, 58), GOLD)
        for x in (-19, 19):
            for z in (-19, 19):
                w.plate(b + X * x + Z * z + UP * 28, Z, UP, (7, 7, 50), GOLD)
    folk(w, c + UP * 64, X, RUBY, 1.1, GOLD, ((1.0, -0.5), (1.0, -0.4)), W.BLUE)
    w.part = "postman in a bath"; c = np.array([470.0, FL + 4, 520.0]); w.ring(c + UP * 30, UP, 58, 50, 9, 14, W.BLUE); folk(w, c + UP * 10, W.unit(np.array([-0.4, 0, 0.9])), GOLD, 1.1, GOLD, ((0.9, 0.9), (0.4, 0.2)), JADE); w.plate(c + UP * 158, UP, X, (36, 10, 36), JADE); w.plate(c + X * 40 + UP * 74, X, UP, (42, 16, 46), RUBY)
    w.part = "basket on a rope"
    for a, h in ((0.35, -160), (2.80, -200), (2.2, -140)):
        p = on_(a, h, 880); w.rod([p + UP * 300, p + UP * 160, p + UP * 26], 5, 5, 60, GOLD, normal=on_(a, 0, 1)); w.ring(p, UP, 24, 34, 8, 9, GOLD); w.plate(p + UP * 20, UP, on_(a, 0.8, 1), (12, 12, 58), RUBY)
    w.part = "engine house with no smoke"; b = on_(3.35, FL, 860)
    for y in range(7):
        w.ring(b + UP * (30 + 60 * y), UP, 46 - 3 * y, 57, 15, 10, RUBY if y % 2 else W.BLUE)
    w.part = "tram that has given up"; b = on_(5.95, FL, 780); g = on_(5.95 + 1.57, 0, 1); o = on_(5.95, 0, 1)
    for e in (-1, 1):
        w.plate(b + UP * 44 + o * 42 * e, o, g, (62, 9, 230), JADE)
        for q in range(5):
            w.plate(b + UP * 104 + o * 42 * e + g * (-104 + 52 * q), o, UP, (9, 9, 54), GOLD)
    w.plate(b + UP * 138, UP, g, (106, 12, 250), RUBY)
    w.part = "duck"
    for q in range(6):
        c = np.array([150.0 + 46 * q, FL + 8, 860.0 - 48 * q]); f = W.unit(np.array([-0.7, 0, 0.7])); w.plate(c + UP * 9, UP, f, (20, 18, 36), GOLD if q else W.BLUE); w.plate(c + UP * 27 + f * 14, UP, f, (13, 13, 16), JADE if q else GOLD); w.plate(c + UP * 25 + f * 27, UP, f, (8, 5, 10), RUBY)
    w.part = "barrel"
    for x, z in ((-540.0, 420.0), (600.0, 360.0), (-250.0, 800.0)):
        c = np.array([x, FL + 14, z]); g = W.unit(np.array([0.6, 0.2, 0.5]))
        for q in range(3):
            w.ring(c + g * (-24 + 24 * q), g, (22, 27, 22)[q], 23, 9, 9, GOLD if q % 2 else RUBY)
    w.part = "cat on an awning"; b = on_(0.92, FL + 190, 790); o = W.unit(on_(0.92, 0, -1)); t = on_(2.49, 0, 1)
    for q in range(5):
        w.plate(b + t * 34 * (q - 2), W.unit(UP + o * 0.5), W.unit(o - UP * 0.5), (32, 7, 86), RUBY if q % 2 else W.BLUE)
    w.plate(b + UP * 34, UP, t, (28, 26, 54), JADE); w.plate(b + UP * 48 + t * 32, UP, t, (24, 24, 22), JADE); w.rod([b - t * 28 + UP * 30, b - t * 54 + UP * 40, b - t * 58 + UP * 72], 8, 8, 26, JADE, normal=o)


def build(w):
    great_clock(w)
    everybody(w)
    pipes(w)
    street(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "white face of the clock", "copper case of the clock", "rim of the clock", "mark for the hour", "mark for the minute", "hand of the clock", "copper pipe", "water in the street", "wall of a house", "window", "shutter", "small iron balcony", "roof", "iron tower a long way off", "iron post with a clock", "clock on a post", "plank to walk along", "somebody on the planks", "man in a rowing boat", "policeman carrying a lady", "man on two chairs", "postman in a bath", "basket on a rope", "engine house with no smoke", "tram that has given up", "duck", "barrel", "cat on an awning")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rushhour", "membrane": "Casements", "cytoplasm": ("Umbrella", "streams"), "sky": "Leadlight"}
FLORA = [
    {"species": "Willow", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Cygnus", "element": "Mass", "count": 2},
    {"species": "Carassius", "element": "Time", "count": 3},
    {"species": "Minnow", "element": "Charge", "count": 4},
    {"species": "Betta", "element": "Space", "count": 3},
]
HIVES = []
