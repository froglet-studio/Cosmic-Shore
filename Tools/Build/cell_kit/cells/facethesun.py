"""A hill with vines on it, near Verona, in 1935, and a house that is not where it was at breakfast."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "facethesun"
SEED = 5298
NAME = "The Whole House Went Round after the Sun"
DESCRIPTION = "He was an engineer, and he worked with ships and trains, and he wanted his mother to have the sun in her room. So he built a house that turned. It had two floors and an L shape and a tower in the middle like a lighthouse, with a spiral stair in it, and the whole thing stood on fifteen pairs of wheels, on three round rails, with two little engines. It weighed fifteen hundred tons. There were three buttons in the hall. One was for forwards, one was for backwards, and one was for stop. It took nine hours and twenty minutes to go right round, and you could not feel it. You sat down to lunch looking at the hills, and by the time there was coffee you were looking at the town. The garden kept still. People coming up the road would go to where the front door had been. He called it the sunflower. It has not moved for some years now, because the hill has slipped a little, and one of the rails is not flat, and it is waiting for somebody to come and see to it. The sunflowers round it still turn, but they stop doing that too when they are grown up. The core is the sun. The house has been looking at it all day."
ORIGIN = {
    "maker": "an engineer with a mother who felt the cold",
    "today": "if the sun will not come to the house then send the house",
    "needs": "a great sun with long rays in rings and a calm plain middle, a white house in the shape of an L with long rows of windows that stands on a round terrace, a tower with rings of windows and a stair winding up it, three round rails with pairs of wheels on them, two little engines, a hall with three big buttons, sunflowers in rows that all face the same way, vines on posts going round the hill, an old lady in a deck chair with her feet up, a man with an oil can, a visitor with a suitcase in front of a door that is not there, a coffee pot on a table, a tall thin cypress or six, a dog who is walking the other way to stay where it is, and a snail on a rail",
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


def sun(w):
    w.part = "calm middle of the sun"; coat(w, lambda x, y, d: GOLD if d[2] > 0.2 or (int((y + 2) * 7) % 3) else W.BLUE, 1150, 484, size=(48, 24, 48)); r = np.random.default_rng(35)
    for j, (z, L, wd, T, n) in enumerate(((0.62, 130, 44, RUBY, 26), (0.34, 170, 46, GOLD, 34), (0.02, 210, 50, RUBY, 38), (-0.34, 170, 46, W.BLUE, 34))):
        q = math.sqrt(1 - z * z); w.part = "ray of the sun"
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n; d = np.array([q * math.cos(a), q * math.sin(a), z]); o = W.unit(np.array([math.cos(a), math.sin(a), 0.42 * z])); LL = L * (1.0 if i % 2 else 0.68); s = W.unit(np.cross(Z, o)); p = d * 506
            for v in range(3):
                c = p + o * LL * (v + 0.5) / 3
                if c[1] < -330 or np.linalg.norm(c) < 500:
                    continue
                w.plate(c, W.unit(np.cross(s, o)), o, (wd * (1 - 0.30 * v), 15, LL / 3 * 0.94), T if v < 2 else (GOLD if T != GOLD else RUBY))


HOME = np.array([0.0, FL, 545.0])


def wall_(w, c, o, wd, floors, T):
    """a white wall with a long row of windows on each floor"""
    s = np.cross(UP, o); n = max(2, int(wd / 42)); g = wd / n
    for q in range(floors):
        for i in range(n):
            x = -wd / 2 + g * (i + 0.5); w.part = "white wall"
            for v in (0, 1):
                w.plate(c + s * x + UP * (9 + 46 * v + 56 * q), o, s, (15, 14, g * 0.96), T)
            w.part = "window in a row"; w.plate(c + s * x + UP * (32 + 56 * q), o, s, (27, 9, g * 0.80), GOLD if (i + q) % 4 == 0 else JADE)


def house(w):
    c = HOME + UP * 58; w.part = "round terrace"
    for j in range(5):
        R = 24 + 46 * j; n = max(6, int(math.tau * R / 52))
        for i in range(n):
            a = math.tau * (i + 0.5) / n; w.plate(c + on_(a, -8, R), UP, on_(a, 0, 1), (44, 13, math.tau * R / n * 0.95), W.BLUE if j != 4 else JADE)
    for e in (-1, 1):
        o = W.unit(np.array([0.62 * e, 0, 0.78])); s = np.cross(UP, o); mid = c - s * 124 * e - o * 18
        wall_(w, mid + o * 32, o, 168, 3, W.BLUE); wall_(w, mid - o * 32, -o, 168, 3, W.BLUE); w.part = "flat roof"
        for i in range(4):
            w.plate(mid + s * (-63 + 42 * i) + UP * 175, UP, o, (40, 12, 82), RUBY)
        w.part = "railing on the roof"
        for i in range(8):
            w.plate(mid + o * 38 + s * (-74 + 21 * i) + UP * 193, o, UP, (5, 5, 22), GOLD)
        w.plate(mid + o * 38 + UP * 208, o, s, (6, 6, 168), GOLD)
    w.part = "tower like a lighthouse"
    for q in range(8):
        T = W.BLUE if q % 3 else JADE; w.ring(c + UP * (22 + 42 * q), UP, 34, 38, 11, 10, T)
        if q > 3:
            w.part = "stair winding up it"
            for v in range(3):
                a = 1.1 * q + 0.36 * v; w.plate(c + on_(a, 8 + 42 * q + 14 * v, 51), UP, on_(a, 0, 1), (18, 6, 22), GOLD)
            w.part = "tower like a lighthouse"
    w.plate(c + UP * 352, UP, X, (92, 10, 92), RUBY)


def rails(w):
    c = HOME + UP * 6
    for j, (R, T) in enumerate(((110, W.BLUE), (165, JADE), (222, W.BLUE))):
        w.part = "round rail"; n = int(math.tau * R / 40)
        for i in range(n):
            a = math.tau * (i + 0.5) / n; w.plate(c + on_(a, 8, R), UP, on_(a + 1.5708, 0, 1), (10, 11, 38), T)
        w.part = "pair of wheels"; m = (6, 10, 15)[j]
        for i in range(m):
            a = math.tau * (i + 0.3 * j) / m
            for v in (-1, 1):
                b = a + 15 * v / R; w.ring(c + on_(b, 28, R), on_(b, 0, 1), 9, 10, 7, 7, GOLD)
    w.part = "little engine"
    for e in (-1, 1):
        a = math.pi / 2 + 0.62 * e; o = on_(a, 0, 1); s = np.cross(UP, o); b = c + on_(a, 0, 272); w.plate(b + UP * 26, UP, s, (46, 40, 72), JADE); w.ring(b + UP * 30 + s * 47 * e, s, 20, 11, 8, 10, GOLD); w.plate(b + UP * 60, UP, s, (11, 28, 11), GOLD)


def garden(w):
    r = np.random.default_rng(9); w.part = "sunflower, facing the sun"
    for i in range(46):
        a = math.pi / 2 + (0.35 + 0.42 * (i // 2) / 23 * 2.4) * (1 if i % 2 else -1); R = (790, 870)[(i // 2) % 2]; b = on_(a, FL, R); h = 118 + 34 * r.random(); o = W.unit(np.array([-b[0], 330.0, -b[2]])); s = W.unit(np.cross(UP, o)); u = np.cross(o, s); w.part = "sunflower, facing the sun"; w.plate(b + UP * h / 2, s, UP, (8, 8, h), JADE); f = b + UP * h + o * 12; w.plate(f, o, u, (28, 11, 28), RUBY)
        for q in range(9):
            t = math.tau * q / 9; v = s * math.cos(t) + u * math.sin(t); w.plate(f + v * 27, W.unit(o + 0.3 * v), v, (14, 6, 24), GOLD)
        for e in (-1, 1):
            w.plate(b + UP * h * 0.45 + s * 20 * e, W.unit(UP - s * 0.4 * e), s, (18, 5, 34), JADE)
    w.part = "vine on a post"
    for j in range(3):
        y = FL + 70 + 92 * j; R = 962 - 12 * j; n = 54
        for i in range(n):
            a = math.tau * i / n
            if math.sin(a) > 0.80:
                continue
            p = on_(a, y, R); w.part = "vine on a post"; w.plate(p - UP * 6, on_(a, 0, 1), UP, (9, 9, 66), RUBY)
            for q in range(3):
                w.plate(p + on_(a + 1.57, 0, 34 * (q - 1) + 8) + UP * r.uniform(4, 34) - on_(a, 0, 14), W.unit(-on_(a, 0, 1) + 0.6 * r.normal(size=3)), W.unit(r.normal(size=3)), (30, 7, 32), JADE if q else GOLD)
            w.part = "hill in steps"; w.plate(on_(a, y - 54, R - 6), UP, on_(a + 1.5708, 0, 1), (88, 18, math.tau * R / n * 0.95), W.BLUE)
    w.part = "cypress"
    for i in range(6):
        a = (0.10, -0.30, -0.85, -2.3, 3.45, 3.05)[i]; b = on_(a, FL + 230, 900)
        for q in range(5):
            w.ring(b + UP * (40 + 58 * q), UP, (30, 42, 38, 27, 13)[q], 55, 14, 8, JADE)
    w.part = "gravel"
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, z = 100.0 * i, 100.0 * j + 50 * (i % 2)
            if x * x + z * z < 900 ** 2:
                w.plate(np.array([x, FL - 18, z]), W.unit(UP + 0.04 * r.normal(size=3)), Z, (96, 14, 96), W.BLUE)


def people(w):
    w.part = "old lady in a deck chair"; c = np.array([-190.0, FL + 36, 836.0]); s = X; w.rod([c + np.array([64.0, 96, 0]), c + np.array([20.0, 30, 0]), c + np.array([-50.0, 40, 0])], 54, 8, 46, JADE, normal=UP); w.plate(c + np.array([34.0, 66, 0]), W.unit(np.array([-0.8, 0.6, 0])), W.unit(np.array([0.6, 0.8, 0])), (38, 24, 52), RUBY); w.plate(c + np.array([66.0, 118, 0]), UP, X, (27, 28, 28), GOLD); w.plate(c + np.array([72.0, 134, 0]), UP, X, (34, 9, 34), W.BLUE)
    for e in (-1, 1):
        w.rod([c + np.array([14.0, 48, 11 * e]), c + np.array([-32.0, 62, 11 * e]), c + np.array([-82.0, 58, 11 * e])], 14, 14, 44, W.BLUE, normal=Z); w.plate(c + np.array([20.0, -8, 28.0 * e]), Z, W.unit(X + UP * 0.8 * e), (7, 7, 88), GOLD)
    w.part = "coffee pot on a table"; c = np.array([-70.0, FL, 848.0]); w.ring(c + UP * 64, UP, 26, 8, 40, 9, W.BLUE); w.plate(c + UP * 30, X, UP, (10, 10, 60), RUBY); w.ring(c + UP * 88, UP, 13, 34, 7, 8, GOLD); w.plate(c + np.array([26.0, 92, 0]), Z, W.unit(X + UP * 0.8), (7, 7, 24), GOLD); w.plate(c + np.array([-30.0, 74, 6]), UP, X, (13, 11, 13), JADE)
    w.part = "man with an oil can"; c = np.array([300.0, FL + 2, 850.0]); man(w, c, W.unit(np.array([-0.4, 0, -1.0])), JADE, 0.86, GOLD, ((0.7, 0.2), (0.6, -0.2)), RUBY); w.plate(c + np.array([-44.0, 78, -52]), UP, X, (24, 26, 24), RUBY); w.plate(c + np.array([-66.0, 92, -64]), Z, W.unit(X - UP * 0.6), (6, 6, 34), GOLD)
    w.part = "visitor with a suitcase"; c = np.array([90.0, FL + 2, 860.0]); man(w, c, -Z, RUBY, 0.86, GOLD, ((0.9, 0.0), (0.5, 1.1)), W.BLUE); w.plate(c + np.array([44.0, 26, 0]), X, Z, (42, 18, 60), GOLD)
    w.part = "three big buttons"; c = np.array([-330.0, FL, 760.0]); o = W.unit(np.array([0.35, 0, 1.0])); s = np.cross(UP, o); w.plate(c + UP * 84, o, UP, (132, 14, 160), W.BLUE)
    for q in range(3):
        w.ring(c + UP * (130 - 46 * q) + o * 14, o, 13, 12, 15, 9, (JADE, GOLD, RUBY)[q]); w.plate(c + UP * (130 - 46 * q) + o * 11 + s * -40, o, s, (7, 7, 30), (JADE, GOLD, RUBY)[q])
    w.part = "dog walking the other way"; c = np.array([190.0, FL + 34, 700.0]); w.plate(c + UP * 34, UP, X, (24, 26, 62), GOLD); w.plate(c + UP * 54 + X * 42, UP, X, (24, 24, 32), GOLD); w.plate(c + UP * 58 - X * 42, Z, W.unit(UP - X * 0.5), (7, 7, 30), GOLD)
    for x in (-22, 22):
        for z in (-8, 8):
            w.plate(c + X * x + Z * z + UP * 9, Z, W.unit(UP + X * 0.3), (8, 8, 26), GOLD)
    w.part = "snail on a rail"; c = np.array([-20.0, FL + 26, 766.0]); w.plate(c, UP, X, (13, 9, 46), JADE); w.ring(c + UP * 19 - X * 4, Z, 11, 14, 8, 8, RUBY); w.plate(c + X * 24 + UP * 11, Z, UP, (5, 5, 16), JADE)


def build(w):
    sun(w)
    people(w)
    house(w)
    rails(w)
    garden(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "calm middle of the sun", "ray of the sun", "round terrace", "white wall", "window in a row", "flat roof", "railing on the roof", "tower like a lighthouse", "stair winding up it", "round rail", "pair of wheels", "little engine", "sunflower, facing the sun", "vine on a post", "hill in steps", "cypress", "gravel", "old lady in a deck chair", "coffee pot on a table", "man with an oil can", "visitor with a suitcase", "three big buttons", "dog walking the other way", "snail on a rail")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Nobodysawathing", "cytoplasm": ("Repairs", "rays"), "sky": "Somebodywillbethere"}
FLORA = [
    {"species": "Sunflower", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Hops", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.51},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Bee", "element": "Mass", "count": 4},
    {"species": "Gecko", "element": "Time", "count": 4},
    {"species": "Cicada", "element": "Charge", "count": 4},
    {"species": "Swallow", "element": "Space", "count": 4},
]
HIVES = []
