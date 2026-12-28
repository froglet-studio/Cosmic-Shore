"""A hangar for airships in North Carolina, in 1959, with one thing in it, being blown up to see if it leaks."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "silverballoon"
SEED = 5371
NAME = "You Could See It from Your Own Garden"
DESCRIPTION = "It is a hundred feet high and it weighs less than a piano. It is only a skin, half as thick as a sandwich bag, with silver on it. It took two years to learn how to fold it, because it has to go into a ball that you could get your arms round. The man who worked it out was looking at a rain hat that belonged to somebody's wife. Up there it opens by itself, since there is nothing outside to stop it. Then you can send a voice up from California, and it bounces off, and comes down in New Jersey. That was a president, saying hello. But what people remember is standing on the lawn in their slippers in August 1960, with the children up late, and there it was, brighter than anything, going over without a sound. It stayed up for nearly eight years. The core is what it is full of, and that is nearly nothing."
ORIGIN = {
    "maker": "people in white coats who had to learn to fold",
    "today": "go outside and look up",
    "needs": "a silver balloon as big as a building with its seams showing and the lamps of the hangar bent in it, a hangar of ribs all the way round, a car parked underneath to show how big it is, people in white coats holding on to it by strings, one of them up a long ladder listening for a leak, the ball it has to fold into standing open, a table where they fold and a rain hat on it, a pump and a hose, a horn as big as a house for listening with, a message going up and coming down again in dashes, a president at a microphone, a family on a lawn in their slippers looking up, a deck chair, a cat, a dog, a garden fence with neighbours at it, a rocket the right way up, a piano on a pair of scales, a moth who has made a mistake, and stars",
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
FLOOR = -800.0


def balloon(w):
    """Long silver gores from pole to pole with a seam between, and what the hangar looks like in it."""
    A = W.unit(np.array([0.28, 1.0, 0.22])); s = W.unit(np.cross(A, Z)); u = np.cross(s, A); M = 24
    for m in range(M):
        for k in range(23):
            th = math.pi * (k + 0.5) / 23; a = math.tau * (m + 0.5) / M; d = A * math.cos(th) + (s * math.cos(a) + u * math.sin(a)) * math.sin(th); wide = math.tau * 496 * math.sin(th) / M
            if wide < 14:
                continue
            down = np.cross(d, W.unit(np.cross(A, d))); w.part = "silver skin"; w.plate(d * 496, d, down, (wide - 9 if wide < 60 else wide - 11, 11, 60), W.BLUE); a = math.tau * m / M; e = A * math.cos(th) + (s * math.cos(a) + u * math.sin(a)) * math.sin(th)
            if wide > 40:
                w.part = "seam"; w.plate(e * 505, e, np.cross(e, W.unit(np.cross(A, e))), (8, 13, 60), JADE)
    for e in (-1, 1):
        w.part = "end cap"; w.ring(A * 498 * e, A, 46, 26, 17, 14, GOLD); w.plate(A * 502 * e, A, s, (52, 15, 52), RUBY)
    w.part = "lamp bent in the silver"
    for row, (y0, dip) in enumerate(((250.0, 95.0), (330.0, 60.0))):
        for q in range(15):
            t = -1.05 + 0.15 * q; x = 400 * math.sin(t); y = y0 - dip * math.sin(t) ** 2 * 1.6; z = math.sqrt(max(1, 520 ** 2 - x * x - y * y)); p = np.array([x, y, z]); w.plate(p, W.unit(p), W.unit(np.array([math.cos(t), -1.2 * dip / 100 * math.sin(2 * t), 0.001])), (17 - 4 * row, 9, 34), GOLD)
    w.part = "person bent in the silver"
    for q in range(7):
        x = -330 + 110.0 * q; y = -265 + 0.0004 * x * x; z = math.sqrt(max(1, 520 ** 2 - x * x - y * y)); p = np.array([x, y, z]); g = W.unit(np.array([0.0011 * x, 1, 0])); n = W.unit(p); w.plate(p, n, g, (15, 8, 68), RUBY if q % 2 else JADE); w.plate(p + g * 50, W.unit(p + g * 50), g, (17, 8, 18), GOLD)


def hangar(w):
    w.part = "rib of the hangar"
    for j in range(7):
        z = -640.0 + 178 * j; R = math.sqrt(max(1.0, 1090.0 ** 2 - z * z)) - 12; n = 32
        for q in range(n):
            a = -0.44 + (math.pi + 0.88) * (q + 0.5) / n; c = np.array([R * math.cos(a), R * math.sin(a), z])
            if c[1] < FLOOR + 20 or (z > 420 and abs(c[0]) < 330 and c[1] > 0):
                continue
            w.part = "rib of the hangar"; L = R * (math.pi + 0.88) / n; w.plate(c, np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]), (26, 34, L - 7), RUBY if j % 2 else W.BLUE)
            if q % 4 == 2 and c[1] > 200:
                w.part = "lamp"; w.plate(c * np.array([0.955, 0.955, 1]), np.array([math.cos(a), math.sin(a), 0]), Z, (42, 15, 42), GOLD)
    w.part = "roof of the hangar"
    for j in range(6):
        z = -551.0 + 178 * j; R = math.sqrt(1090.0 ** 2 - max(abs(z) + 60, 1) ** 2) - 30
        for q in range(20):
            a = -0.40 + (math.pi + 0.80) * (q + 0.5) / 20; c = np.array([R * math.cos(a), R * math.sin(a), z])
            if j < 4 and (q + j) % 2 == 0 and c[1] > FLOOR + 40:
                w.plate(c, np.array([math.cos(a), math.sin(a), 0]), Z, (R * 0.17, 9, 122), W.BLUE)
    w.part = "hangar floor"
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 74.0 * i, 74.0 * j
            if math.hypot(x, z) < 790:
                lawn = x < -240 and z > 250; w.part = "lawn" if lawn else "hangar floor"; w.plate(np.array([x, FLOOR - 9, z]), UP, X, (71, 13, 71), JADE if lawn else GOLD if i == 0 and j % 2 else W.BLUE)


def people(w):
    y = FLOOR; w.part = "string"; hold = [(-190.0, 330.0), (-70.0, 380.0), (70.0, 390.0), (330.0, 250.0), (-330.0, 130.0), (430.0, 60.0)]
    for x, z in hold:
        d = W.unit(np.array([x * 0.8, -420, z * 0.8])); a = d * 505; b = np.array([x, y + 128, z]); w.part = "string"; w.rod([a, b], 6, 6, 34, GOLD, normal=X); w.part = "person in a white coat"; folk(w, np.array([x, y, z]), W.unit(np.array([-x, 0, 400.0])), W.BLUE, 1.0, GOLD, ((0.1, 1.2), (0.1, 1.2)), RUBY)
    w.part = "somebody listening for a leak"; c = np.array([470.0, -120.0, 330.0]); f = W.unit(np.array([-0.8, 0.2, -0.55])); folk(w, c - UP * 100, W.unit(f * np.array([1, 0, 1])), W.BLUE, 1.2, GOLD, ((0.7, 0.8), (0.6, 0.3)), JADE); w.ring(c + UP * 62 + f * 48, f, 21, 22, 7, 9, GOLD); w.part = "long ladder"
    a, b = np.array([640.0, y, 390.0]), np.array([500.0, -118.0, 345.0]); g = W.unit(b - a); s = W.unit(np.cross(g, X)); L = np.linalg.norm(b - a)
    for e in (-1, 1):
        w.rod([a + s * 32 * e, b + s * 32 * e], 12, 12, 56, RUBY, normal=X)
    for k in range(int(L / 42)):
        w.plate(a + g * (20 + 42 * k), g, s, (10, 10, 50), GOLD)
    w.part = "car to show how big it is"; c = np.array([20.0, y, 560.0]); w.plate(c + UP * 34, UP, X, (92, 36, 214), RUBY); w.plate(c + UP * 72 - X * 8, UP, X, (82, 36, 116), W.BLUE); w.plate(c + UP * 95 - X * 8, UP, X, (86, 9, 120), RUBY)
    for e in (-1, 1):
        for m in (-1, 1):
            w.ring(c + X * 66 * m + Z * 52 * e + UP * 20, Z, 15, 13, 11, 10, W.BLUE); w.plate(c + X * 109 * e + Z * 30 * m + UP * 38, X, UP, (19, 8, 19), GOLD)
        w.plate(c + X * (96 * e) + UP * 54, W.unit(UP + X * 0.3 * e), Z, (26, 7, 86), RUBY)
    w.part = "ball that it has to fold into"; c = np.array([250.0, y + 78, 640.0])
    for e in (-1, 1):
        A = W.unit(np.array([0.55 * e, 0.8 * e, 0.4]))
        for k in range(4):
            t = 0.25 + 0.36 * k; w.ring(c + X * 78 * e + A * 60 * math.cos(t) * 0.9, A, 62 * math.sin(t) + 8, 24, 10, max(6, int(15 * math.sin(t))), GOLD if k == 3 else JADE)
    w.part = "table for folding on"; c = np.array([190.0, y, 800.0]); w.plate(c + UP * 62, UP, X, (92, 11, 210), GOLD)
    for ex in (-1, 1):
        for ez in (-1, 1):
            w.plate(c + np.array([92.0 * ex, 28, 34.0 * ez]), X, UP, (11, 11, 54), W.BLUE)
    for q in range(9):
        w.plate(c + np.array([-76.0 + 14 * q, 78 + 5 * (q % 2), 0]), W.unit(UP + X * (0.7 if q % 2 else -0.7)), Z, (15, 5, 78), W.BLUE)
    w.part = "rain hat"; w.ring(c + np.array([76.0, 75, 0]), UP, 30, 7, 19, 11, RUBY); w.ring(c + np.array([76.0, 88, 0]), UP, 17, 16, 11, 9, RUBY); w.part = "pump and hose"; c = np.array([-60.0, y, 690.0]); w.plate(c + UP * 34, UP, X, (62, 66, 74), JADE); w.ring(c + UP * 76, UP, 21, 14, 9, 10, GOLD); w.rod([c + UP * 40 - X * 40, c - X * 110 + UP * 14, c + np.array([-120.0, 14, -110]), c + np.array([-60.0, 60, -230]), np.array([-30.0, -520, 200])], 20, 20, 34, GOLD, normal=UP); w.part = "piano on the scales"; c = np.array([-380.0, 40.0, 700.0]); f = W.unit(np.array([0.45, 0, 0.85])); s = np.cross(UP, f)
    w.plate(c - UP * 78, UP, s, (110, 15, 190), JADE); w.ring(c - UP * 78 + f * 60, f, 22, 9, 8, 11, GOLD); w.plate(c - UP * 8 - f * 22, f, s, (112, 34, 156), RUBY); w.plate(c - UP * 14 + f * 18, UP, s, (44, 15, 156), RUBY)
    for q in range(11):
        w.plate(c - UP * 1 + f * 24 + s * 13 * (q - 5), UP, f, (11, 8, 34), W.BLUE if q % 3 else GOLD)


def outside(w):
    y = FLOOR; w.part = "family on the lawn"
    for q, (x, z, k, T) in enumerate(((-430.0, 500.0, 1.15, RUBY), (-350.0, 540.0, 1.05, W.BLUE), (-300.0, 600.0, 0.7, GOLD), (-400.0, 610.0, 0.6, RUBY))):
        c = np.array([x, y, z]); folk(w, c, W.unit(np.array([0.6, 0, 0.5])), T, k, GOLD, ((0.2, 1.1) if q % 2 == 0 else (0.4, 0.0), (0.3, 0.0)), W.BLUE)
        for e in (-1, 1):
            w.plate(c + np.array([13.0 * e * k, 5, 17 * k]), UP, Z, (15 * k, 9, 26 * k), RUBY if T != RUBY else GOLD)
    w.part = "deck chair"; c = np.array([-500.0, y, 400.0]); g = W.unit(np.array([0.7, 0, 0.7])); s = np.cross(UP, g)
    for k in range(5):
        w.plate(c + g * (44 - 24 * k) + UP * (26 + 4.5 * k * k), W.unit(UP + g * 0.28 * k), s, (26, 6, 76), RUBY if k % 2 else W.BLUE)
    for e in (-1, 1):
        w.rod([c + s * 44 * e + g * 62 + UP * 4, c + s * 44 * e - g * 66 + UP * 104], 9, 9, 40, GOLD, normal=s)
    w.part = "garden fence"
    for q in range(15):
        a = 2.42 + 0.052 * q; p = on_(a, y, 735); w.plate(p + UP * 48, on_(a, 0, 1), UP, (29, 9, 96), W.BLUE); w.plate(p + UP * 101, on_(a, 0, 1), UP, (15, 9, 13), W.BLUE)
    w.part = "neighbour at the fence"
    for q in range(4):
        folk(w, on_(2.50 + 0.17 * q, y + 14, 785), on_(2.50 + 0.17 * q, 0, -1), (JADE, RUBY, GOLD, JADE)[q], 1.0, GOLD, ((0.2, 1.0), (0.3, 0.0)), W.BLUE)
    w.part = "dog on the lawn"; c = np.array([-250.0, y, 690.0]); w.plate(c + UP * 28, W.unit(UP + X * 0.3), X, (26, 26, 54), GOLD); w.plate(c + UP * 56 + X * 26, W.unit(UP - X * 0.5), X, (26, 25, 38), GOLD); w.part = "cat on the lawn"; c = np.array([-480.0, y, 660.0]); w.plate(c + UP * 25, UP, Z, (28, 48, 32), W.BLUE); w.plate(c + UP * 62 + Z * 5, UP, Z, (30, 26, 28), W.BLUE)
    for e in (-1, 1):
        w.plate(c + UP * 82 + X * 9 * e + Z * 4, Z, UP, (11, 7, 14), W.BLUE)
    w.part = "horn as big as a house"; c = np.array([700.0, 250.0, 330.0]); g = W.unit(np.array([-0.5, 0.75, 0.42])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s)
    for k in range(7):
        R = 34 + 19 * k
        for q, (o, t) in enumerate(((s, u), (-s, u), (u, s), (-u, s))):
            w.plate(c + g * (46 * k - 150) + o * R, W.unit(o - g * 0.4), t, (47, 10, 2 * R - 8), GOLD if k == 6 else W.BLUE if k % 2 else JADE)
    w.plate(c - g * 190 - UP * 30, UP, s, (86, 74, 86), RUBY); w.ring(c - g * 190 - UP * 86, UP, 78, 26, 34, 17, W.BLUE); w.part = "message"
    A, B = np.array([-640.0, -330.0, 640.0]), c + g * 160
    for q in range(24):
        t = (q + 0.5) / 24; top = np.array([40.0, 640.0, 340.0]); m1, m2 = (A * (1 - t * 2) + top * t * 2, W.unit(top - A)) if t < 0.5 else (top * (2 - 2 * t) + B * (2 * t - 1), W.unit(B - top))
        if np.linalg.norm(m1) > 560:
            w.plate(m1, W.unit(np.cross(m2, X)), m2, (9, 9, 26), RUBY)
    w.part = "president at a microphone"; c = np.array([-690.0, -470.0, 560.0]); w.plate(c - UP * 10, UP, X, (120, 15, 120), GOLD); folk(w, c, W.unit(np.array([0.6, 0, 0.7])), JADE, 1.15, GOLD, ((0.5, 0.2), (0.3, 0.0)), W.BLUE); w.rod([c + np.array([32.0, 0, 38]), c + np.array([32.0, 118, 38])], 7, 7, 40, W.BLUE, normal=Z); w.plate(c + np.array([28.0, 130, 34]), UP, Z, (15, 20, 15), RUBY); w.part = "rocket the right way up"; c = np.array([-760.0, -60.0, 60.0])
    for k in range(9):
        w.ring(c + UP * (46 * k - 200), UP, 48 if k < 6 else 48 - 14 * (k - 5), 42, 13, 11 if k < 7 else 7, (W.BLUE, W.BLUE, RUBY)[k % 3])
    for q in range(4):
        a = math.pi / 2 * q + 0.6; d = on_(a, 0, 1); w.plate(c - UP * 196 + d * 78, np.cross(d, UP), W.unit(UP - d * 0.4), (44, 9, 82), GOLD)
    w.part = "moth who has made a mistake"; c = np.array([190.0, 300.0, 460.0]); c = c * 600 / np.linalg.norm(c); n = W.unit(c); g = W.unit(UP - n * n[1]); s = np.cross(n, g); w.plate(c, n, g, (13, 13, 46), GOLD)
    for e in (-1, 1):
        w.plate(c + s * 32 * e + g * 11, W.unit(n - s * 0.4 * e), W.unit(s * e + g * 0.4), (34, 6, 50), W.BLUE); w.plate(c + s * 24 * e - g * 20, W.unit(n - s * 0.4 * e), W.unit(s * e - g * 0.5), (24, 6, 34), RUBY)


def build(w):
    balloon(w)
    hangar(w)
    people(w)
    outside(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "silver skin", "seam", "end cap", "lamp bent in the silver", "person bent in the silver", "rib of the hangar", "lamp", "roof of the hangar", "hangar floor", "lawn", "string", "person in a white coat", "somebody listening for a leak", "long ladder", "car to show how big it is", "ball that it has to fold into", "table for folding on", "rain hat", "pump and hose", "piano on the scales", "family on the lawn", "deck chair", "garden fence", "neighbour at the fence", "dog on the lawn", "cat on the lawn", "horn as big as a house", "message", "president at a microphone", "rocket the right way up", "moth who has made a mistake")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Satellites", "membrane": "Planets", "cytoplasm": ("Airshow", "layers"), "sky": "Balloons"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "PampasGrass", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Magnolia", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Watusi", "element": "Mass", "count": 3},
    {"species": "Actias", "element": "Time", "count": 2},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Bison", "element": "Space", "count": 4},
]
HIVES = []
