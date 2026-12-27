"""The telegraph wires, all over the world, on a Friday in September 1859."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "workingswitchedoff"
SEED = 5280
NAME = "It Went On Working after They Had Switched It Off"
DESCRIPTION = "A man in England was looking at the sun, on a piece of paper, which is the way to do it, and two white lights came on in it, like eyes. He ran to get somebody. When he got back they had gone out. That was on the Thursday. It got here on the Friday, at four in the morning. The sky went red as far down as Cuba. In the mountains some gold miners got up, because it was light, and made the bacon, and it was one o'clock at night. The birds started. People in New York read the paper in the street. All the telegraph wires had too much in them, and there were sparks as long as your hand, and the paper caught fire in the machines. A man in Boston said to a man in Portland, please take your battery off. He took it off. He said, I have taken it off. He said, so have I, how are you getting this. And they went on talking for two hours, with nothing plugged in at either end, on what was coming out of the sky. It was better than usual. The core is the sun, who started it. If it did it again tomorrow there would be a good deal more to go wrong."
ORIGIN = {
    "maker": "the sun, without meaning to",
    "today": "if it still works when it is switched off then keep your hands away from it",
    "needs": "the sun, with two bright eyes of white light on it, and great loops of fire that stand up out of it, rings of telegraph wire that go all the way round on tall poles with glass knobs on, sparks jumping off them, curtains of red light hanging down all round the top, two men in two wooden offices on opposite sides, each with a key to tap and no battery, a long strip of paper that is on fire, two batteries put down on the floor with their wires off, miners round a frying pan with bacon in it, a tent, birds on the wires with their mouths open, somebody reading a newspaper in the street, and an old man with a telescope and a sheet of paper",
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



FL = -430.0


def sun(w):
    r = np.random.default_rng(1859); w.part = "sun"; coat(w, lambda x, y, d: GOLD if math.sin(5 * x + 3 * math.sin(4 * y)) + math.sin(6 * y + 2 * d[2]) > 0.1 else (RUBY if math.sin(9 * x - 4 * y) > 0.2 else W.BLUE), 1000, 486, size=(46, 14, 66)); w.part = "bright eye of white light"
    for e in (-1, 1):
        d = W.unit(np.array([0.36 * e, 0.16, 0.92])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s)
        for ring, (rr, n) in enumerate(((30, 7), (62, 13), (92, 19))):
            for i in range(n):
                a = math.tau * i / n; v = s * math.cos(a) * 1.25 + u * math.sin(a); w.plate(d * (516 - 5 * ring) + v * rr, d, W.unit(v), (22, 14, 27), JADE if ring < 2 else W.BLUE)
        w.plate(d * 520, d, u, (26, 15, 26), W.BLUE)
    w.part = "loop of fire"
    for q in range(15):
        d = W.unit(r.normal(size=3))
        if d[2] > 0.62:
            d[2] *= -1
        s = W.unit(np.cross(d, r.normal(size=3))); g = r.uniform(0.16, 0.26); H = r.uniform(110, 190); P = [W.unit(d * math.cos(g * t) + s * math.sin(g * t)) * (498 + H * (1 - t * t) ** 0.8) for t in [i / 7 - 1 for i in range(15)]]; w.rod(P, 24, 18, 32, GOLD if q % 3 else RUBY, normal=np.cross(d, s)); w.rod([p * 0.94 + np.cross(d, s) * 26 for p in P[2:-2]], 13, 12, 32, RUBY if q % 3 else GOLD, normal=np.cross(d, s))


def wires(w):
    r = np.random.default_rng(1859); R = 860.0; n = 22; top = FL + 390
    for i in range(n):
        a = math.tau * (i + 0.5) / n; o, t = on_(a, 0, 1), on_(a + 1.5708, 0, 1)
        if math.sin(a) <= 0.92:
            w.part = "telegraph pole"; w.rod([on_(a, FL, R), on_(a, top + 30, R)], 20, 20, 62, RUBY, normal=o)
            for y, L in ((top, 190), (top - 66, 154)):
                w.plate(on_(a, y, R), UP, o, (18, 14, L), RUBY)
        for k, (y, x) in enumerate(((top, -84), (top, -30), (top, 30), (top, 84), (top - 66, -66), (top - 66, 66))):
            if math.sin(a) <= 0.92:
                w.part = "glass knob"; w.ring(on_(a, y + 18, R + x), UP, 10, 18, 9, 7, JADE)
            w.part = "telegraph wire"; m = 6
            for q in range(m):
                f = lambda z: on_(a + math.tau / n * z, y + 30 - 34 * 4 * z * (1 - z), R + x); A, B = f(q / m), f((q + 1) / m)
                if math.sin(a + math.tau / n * (q + 0.5) / m) > 0.90:
                    continue
                w.plate((A + B) / 2, UP, W.unit(B - A), (7, 7, float(np.linalg.norm(B - A)) * 0.99), W.BLUE)
                if r.random() < 0.065:
                    w.part = "spark"; c = (A + B) / 2 + UP * 6
                    for z in range(4):
                        v = W.unit(np.array([*r.normal(size=2), r.normal()]) + UP * 0.7); w.rod([c + v * 12, c + v * 34 + r.normal(size=3) * 7, c + v * 56], 6, 6, 24, GOLD, normal=W.unit(np.cross(v, X + 0.1 * UP)))
                    w.part = "telegraph wire"
                elif r.random() < 0.07 and k in (0, 3):
                    w.part = "bird with its mouth open"; c = (A + B) / 2 + UP * 24; w.plate(c, W.unit(UP + 0.4 * o), t, (19, 21, 24), JADE); w.plate(c + UP * 19 - o * 8, o, UP, (15, 15, 16), JADE)
                    for e in (-1, 1):
                        w.plate(c + UP * (20 + 5 * e) - o * 22, W.unit(UP - o * 0.5 * e), o, (6, 5, 15), GOLD)
                    w.part = "telegraph wire"


def lights(w):
    r = np.random.default_rng(4); w.part = "curtain of red light"
    for k, (R, y0, m, ph) in enumerate(((640, 690, 58, 0.0), (860, 520, 78, 1.3))):
        for i in range(m):
            a = math.tau * i / m; rr = R + 52 * math.sin(5 * a + ph); L = 150 + 70 * math.sin(3 * a + ph) + r.uniform(-18, 18)
            if math.sin(a) > 0.70:
                continue
            a1 = a + 0.02; g = W.unit(on_(a1, 0, R + 52 * math.sin(5 * a1 + ph)) - on_(a, 0, rr)); nn = W.unit(np.cross(UP, g))
            for q, (f, T) in enumerate(((0.5, RUBY), (-0.5, RUBY if i % 3 else JADE))):
                w.plate(on_(a, y0 + f * L * 0.5, rr), nn, UP, (math.tau * R / m * 0.60, 9, L * 0.5 - 8), T)


def office(w, x, e):
    c = np.array([x, FL + 6, 560.0]); w.part = "wooden office"; f = X * -e
    for i in range(3):
        for j in range(3):
            w.plate(c + X * 78 * (i - 1) + Z * 84 * (j - 1) - UP * 14, UP, Z, (75, 16, 81), W.BLUE)
    for i in range(3):
        for q in range(3):
            w.plate(c - Z * 128 + X * 78 * (i - 1) + UP * (32 + 62 * q), Z, X, (59, 11, 75), W.BLUE); w.plate(c + X * e * 122 + Z * 84 * (i - 1) + UP * (32 + 62 * q), X, Z, (59, 11, 81), RUBY if q == 1 else W.BLUE)
    w.part = "table"; t = c + f * 10 + UP * 74; w.plate(t, UP, Z, (92, 10, 128), GOLD)
    for a in (-1, 1):
        for b in (-1, 1):
            w.plate(t + X * 36 * a + Z * 54 * b - UP * 38, X, UP, (10, 10, 66), GOLD)
    w.part = "key to tap"; k = t + UP * 11 + Z * 30; w.plate(k, UP, X, (22, 8, 48), RUBY); w.plate(k + UP * 11, UP, X, (8, 7, 46), JADE); w.ring(k + UP * 20 + f * 18, UP, 7, 9, 7, 7, JADE); w.part = "man who is still getting it"; man(w, c - f * 76 + Z * 20, W.unit(f + Z * 0.35), JADE if e > 0 else RUBY, 0.82, GOLD, ((0.75, 0.0), (0.4, 0.8)), W.BLUE)
    w.part = "battery with its wires off"; b = c + Z * 100 + f * 56
    for q in range(3):
        w.ring(b + X * 32 * (q - 1) + UP * 20, UP, 12, 38, 9, 8, JADE); w.plate(b + X * 32 * (q - 1) + UP * 44, UP, X, (8, 10, 8), RUBY)
    w.rod([b + X * 32 + UP * 52, b + X * 54 + UP * 66, b + X * 70 + UP * 12, b + X * 96 + UP * 4], 6, 6, 24, GOLD, normal=Z)


def street(w):
    w.part = "ground"
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 92.0 * i + 46 * (j % 2), 92.0 * j; rr = math.hypot(x, z)
            if 640 < rr < 975 and not (z > 0 and abs(x) > 175 and abs(x) < 470 and 410 < z < 710):
                w.plate(np.array([x, FL - 12, z]), UP, Z, (87, 17, 87), W.BLUE)
    w.part = "strip of paper"; P = []; x0 = 256.0
    for q in range(22):
        t = q / 21; P.append(np.array([x0 - 340 * t, FL + 112 + 70 * math.sin(5.5 * t) * (0.4 + t) - 40 * t, 610 + 160 * t]))
    for q, (A, B) in enumerate(zip(P, P[1:])):
        d = W.unit(B - A); w.part = "strip of paper"; w.plate((A + B) / 2, W.unit(np.cross(d, Z)), d, (30, 6, float(np.linalg.norm(B - A)) * 0.98), W.BLUE)
        if q % 2 and q < 17:
            w.plate((A + B) / 2 + W.unit(np.cross(d, Z)) * 6 * (1 if np.cross(d, Z)[1] > 0 else -1), UP, d, (7, 5, 12 if q % 4 == 1 else 5.5), RUBY)
        if q > 14:
            w.part = "paper on fire"; h = 9 * (q - 13)
            for e in (-1, 1):
                w.plate((A + B) / 2 + UP * (18 + h * 0.5) + Z * 9 * e, Z, W.unit(UP + d * 0.35 * e), (17, 9, h), GOLD if e > 0 else RUBY)
    w.part = "miners round a frying pan"; c = np.array([-560.0, FL, 610.0])
    for a, T in ((0.2, JADE), (2.0, W.BLUE), (4.2, RUBY)):
        o = on_(a, 0, 1); man(w, c + o * 92, -o, T, 0.62, GOLD, ((0.6, -0.1), (0.4, -0.4)), RUBY if T != RUBY else JADE)
    w.ring(c + UP * 34, UP, 34, 12, 9, 12, W.BLUE); w.plate(c + UP * 28, UP, X, (48, 6, 48), W.BLUE); w.rod([c + UP * 34 + X * 40, c + UP * 38 + X * 92], 9, 8, 26, W.BLUE, normal=UP); w.part = "bacon"
    for q in range(3):
        w.plate(c + UP * 37 + Z * 15 * (q - 1), UP, X, (11, 8, 44), RUBY if q != 1 else GOLD)
    w.part = "fire"
    for q in range(7):
        a = math.tau * q / 7; w.plate(c + on_(a, 11, 19), on_(a, 0, 1), W.unit(UP - on_(a, 0, 0.4)), (15, 7, 23), GOLD)
    w.part = "tent"; c = np.array([-700.0, FL, 430.0])
    for e in (-1, 1):
        for q in range(2):
            w.plate(c + X * 46 * e + UP * 62 + Z * (44 - 88 * q), W.unit(X * e + UP * 0.72), Z, (148, 9, 85), JADE if q else RUBY)
    w.part = "somebody reading a newspaper"; c = np.array([-120.0, FL, 760.0]); man(w, c, Z, RUBY, 0.72, GOLD, ((0.6, 0.35), (0.6, 0.35)), JADE); w.plate(c + UP * 160, UP, X, (44, 34, 34), RUBY)
    for e in (-1, 1):
        w.plate(c + UP * 92 + Z * 62 + X * 25 * e, W.unit(Z + X * 0.3 * e), UP, (47, 6, 62), W.BLUE)
        for q in range(4):
            w.plate(c + UP * (112 - 13 * q) + Z * 70 + X * 25 * e, W.unit(Z + X * 0.3 * e), X, (5, 5, 34), JADE)
    w.part = "old man with a telescope"; c = np.array([600.0, FL, 560.0]); f = W.unit(-c * np.array([1, 0, 1])); man(w, c, f, W.BLUE, 0.8, GOLD, ((0.6, 0.3), (0.3, -0.4)), RUBY); b = c + f * 96 + UP * 170 - np.cross(UP, f) * 20; d = W.unit(f * 0.8 + UP * 0.6)
    for q in range(4):
        w.ring(b + d * 44 * (q - 1), d, 13 + 3 * q, 41, 8, 9, GOLD if q % 2 else JADE)
    for z in range(3):
        a = math.tau * z / 3; w.rod([b - UP * 20, b - UP * 168 + on_(a, 0, 58)], 9, 9, 50, RUBY, normal=on_(a + 1.5708, 0, 1))
    k = b - d * 96; w.plate(k, d, np.cross(d, X), (54, 6, 66), W.BLUE); w.ring(k + d * 6, d, 11, 5, 9, 9, GOLD)


def build(w):
    sun(w)
    office(w, 320.0, 1)
    office(w, -320.0, -1)
    street(w)
    wires(w)
    lights(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "sun", "bright eye of white light", "loop of fire", "telegraph pole", "glass knob", "telegraph wire", "spark", "bird with its mouth open", "curtain of red light", "wooden office", "table", "key to tap", "man who is still getting it", "battery with its wires off", "ground", "strip of paper", "paper on fire", "miners round a frying pan", "bacon", "fire", "tent", "somebody reading a newspaper", "old man with a telescope")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Veins", "cytoplasm": ("Dust", "streams"), "sky": "Beacon"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Firefly", "element": "Mass", "count": 4},
    {"species": "Comet", "element": "Time", "count": 4},
    {"species": "Lantern", "element": "Charge", "count": 4},
    {"species": "Starling", "element": "Space", "count": 4},
]
HIVES = []
