"""The Moon, on any night that you like since December 1972."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "lefttwelvecameras"
SEED = 5245
NAME = "Very Good Cameras and Nobody Has Been Back for Them"
DESCRIPTION = "There was a sum to do. If you want to come home from the Moon then every single thing that you take off with has got to be weighed. They wanted to bring as many stones as they could. So they took the film out, and they put the cameras down on the ground, and they left them there. There are twelve. They are some of the best cameras that anybody ever made, and there is no rain, and no rust, and nobody to walk off with one. That is not all of it. There are three cars. They have still got the keys in, or they would have, if they had keys. There is a hammer and there is a feather, next to each other, because somebody had wanted to see which would land first, and neither of them did. There are two golf balls. There are a lot of boots. There is a photograph of a family on a bench, in a plastic bag, that one of them left there on his way back to the ladder. On the back of it they had all written their names. It will have gone white by now. The Sun does that. The footprints are all still there. The core is what they are all pointing at."
ORIGIN = {
    "maker": "a sum about how heavy everything was",
    "today": "if you want more stones then put something down",
    "needs": "the grey ground of the Moon with round holes in it of every size and small stones, a black sky with stars that do not twinkle, a big round blue Earth hanging in the middle of it with clouds going round, twelve cameras left standing and lying about on the ground, all looking up at it, the bottom half of a lander on four legs with gold paper round it and a ladder, a car with wheels made of wire and an umbrella for an aerial, a flag with a rod along the top so that it looks as if there is some wind, a hammer and a feather, two golf balls and a long way between them, a photograph in a bag, six boots, a square of small mirrors, and lines of footprints that go out and come back",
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



def ground_(x, z):
    y = -575 + 30 * math.sin(0.006 * x + 1.0) * math.cos(0.007 * z) - 0.00010 * (x * x + z * z)
    for cx, cz, R, d in CRATERS:
        q = math.hypot(x - cx, z - cz) / R
        if q < 1.35:
            y += (-d * (1 - q * q) if q < 1 else 0) + 0.55 * d * math.exp(-((q - 1.02) / 0.16) ** 2)
    return y


CRATERS = ((-330.0, 560.0, 150, 60), (420.0, 330.0, 190, 74), (-560.0, -120.0, 210, 80), (230.0, -480.0, 230, 84), (130.0, 790.0, 90, 40), (-240.0, -640.0, 130, 50), (700.0, -170.0, 130, 54), (-760.0, 330.0, 100, 44))


def earth(w):
    def land(d):
        a = math.atan2(d[2], d[0]) + 1.5; t = math.asin(max(-1, min(1, d[1]))); return math.sin(2.3 * a + 0.4) * math.cos(1.6 * t) + 0.6 * math.sin(3.7 * a - 2.4 * t + 0.6) + 0.35 * math.sin(7 * a + 5 * t) > 0.42
    w.part = "Earth"
    coat(w, lambda x, y, d: GOLD if land(d) else JADE, 2150, 484)
    w.part = "cloud"
    for q in range(22):
        t0 = -1.15 + 2.3 * ((q * 9) % 22) / 22; a0 = 2.39996 * q; n = 5 + q % 6
        for i in range(n):
            a = a0 + 0.13 * i / max(0.35, math.cos(t0)); t = t0 + 0.05 * math.sin(1.1 * i + q) + 0.022 * i * (1 if t0 > 0 else -1); d = np.array([math.cos(a) * math.cos(t), math.sin(t), math.sin(a) * math.cos(t)]); f = math.sin(math.pi * (i + 0.6) / n); w.plate(d * 524, d, W.unit(np.cross(UP, d) + UP * 0.12), (18 + 30 * f, 13, 68), W.BLUE)


def moon(w):
    w.part = "ground"
    for i in range(-13, 14):
        for j in range(-13, 14):
            x, z = 74.0 * i + 37 * (j % 2), 70.0 * j; R = math.hypot(x, z); y = ground_(x, z)
            if R > 905 or math.sqrt(R * R + y * y) > 1105:
                continue
            n = W.unit(np.array([-(ground_(x + 6, z) - ground_(x - 6, z)) / 12, 1, -(ground_(x, z + 6) - ground_(x, z - 6)) / 12])); w.plate(np.array([x, y - 10, z]), n, W.unit(X - n * n[0]), (69, 15, 73), W.BLUE)
    w.part = "edge of a hole"
    for cx, cz, R, d in CRATERS:
        m = max(8, int(math.tau * R / 58))
        for k in range(m):
            g = math.tau * k / m; x, z = cx + R * 1.02 * math.cos(g), cz + R * 1.02 * math.sin(g)
            if math.hypot(x, z) < 880:
                w.plate(np.array([x, ground_(x, z) + 10, z]), W.unit(UP + on_(g, 0, 0.3)), on_(g + 1.57, 0, 1), (30, 17, 54), RUBY if k % 3 else W.BLUE)
    w.part = "small stone"; r = np.random.default_rng(17)
    for q in range(80):
        g = 2.39996 * q; R = 870 * math.sqrt((q + 0.5) / 80); x, z = R * math.cos(g), R * math.sin(g); s = 12 + 26 * r.random() ** 2; w.plate(np.array([x, ground_(x, z) + s * 0.45, z]), W.unit(UP + r.normal(size=3) * 0.5), on_(3 * g, 0, 1), (s, s * 0.8, s * 1.2), W.BLUE)
    w.part = "star"
    for k in range(70):
        g = 2.39996 * k; th = -0.12 + 1.3 * ((k * 23) % 70) / 70; d = np.array([math.cos(g) * math.cos(th), math.sin(th), math.sin(g) * math.cos(th)])
        if d[2] > 0.78:
            continue
        w.plate(d * 1125, d, W.unit(np.cross(d, X + UP * 0.1)), (13, 11, 13) if k % 4 else (11, 11, 54), GOLD if k % 3 else RUBY)


def camera(w, x, z, k, legs):
    y = ground_(x, z); c = np.array([x, y + (150 if legs else 34) * k, z]); f = W.unit(-c); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    if not legs:
        f = W.unit(np.array([-x, 260.0, -z])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    w.plate(c, u, f, (66 * k, 62 * k, 76 * k), RUBY); w.plate(c - f * 58 * k, u, f, (60 * k, 56 * k, 34 * k), GOLD); w.plate(c + u * 40 * k - f * 14 * k, u, s, (14 * k, 13 * k, 44 * k), GOLD)
    for j, r in enumerate((25, 29, 33)):
        w.ring(c + f * (50 + 25 * j) * k, f, r * k, 23 * k, 11 * k, 10, GOLD if j % 2 else RUBY)
    w.plate(c + f * 92 * k, f, u, (34 * k, 9 * k, 34 * k), JADE); w.plate(c + s * 40 * k, s, u, (30 * k, 12 * k, 12 * k), GOLD)
    if legs:
        for g in (0.5, 2.6, 4.7):
            b = np.array([x + 74 * k * math.cos(g), 0, z + 74 * k * math.sin(g)]); b[1] = ground_(b[0], b[2]); w.rod([c - UP * 32 * k, b], 9 * k, 9 * k, 50 * k, W.BLUE, normal=on_(g + 1.57, 0, 1))


def left_(w):
    w.part = "camera"
    for q in range(12):
        a = 0.52 + math.tau * q / 12 + 0.10 * math.sin(3 * q); R = 745 + 70 * math.sin(2.2 * q)
        if q == 2:
            a, R = 1.25, 760
        if q == 3:
            a, R = 1.98, 730
        camera(w, R * math.cos(a), R * math.sin(a), 1.55 + 0.15 * math.sin(q), q % 3 != 1)


def things(w):
    w.part = "bottom half of a lander"
    c = np.array([-600.0, 0, -470.0]); c[1] = ground_(c[0], c[2]) + 200
    for k in range(8):
        g = math.tau * (k + 0.5) / 8; w.plate(c + on_(g, 0, 122), on_(g, 0, 1), UP, (98, 22, 150), GOLD); w.plate(c + on_(g, 82, 70), W.unit(on_(g, 1.6, 1)), on_(g, -0.4, 1), (70, 12, 100), GOLD if k % 2 else RUBY)
    for k in range(4):
        g = math.pi / 2 * k + 0.4; b = c + on_(g, 0, 270); b[1] = ground_(b[0], b[2]) + 14; w.rod([c + on_(g, 50, 128), c + on_(g, 10, 200), b], 15, 15, 58, JADE, normal=on_(g + 1.57, 0, 1)); w.rod([c + on_(g, -66, 128), b + UP * 60], 9, 9, 50, JADE, normal=on_(g + 1.57, 0, 1)); w.ring(b, UP, 30, 18, 13, 9, JADE)
    g = 0.4
    for i in range(6):
        w.plate(c + on_(g, 40 - 36 * i, 178 + 14 * i), on_(g, 0.4, 1), on_(g + 1.57, 0, 1), (9, 11, 50), W.BLUE)
    w.part = "car with wheels made of wire"
    c = np.array([330.0, 0, 640.0]); c[1] = ground_(c[0], c[2]) + 62; f = W.unit(np.array([0.9, 0, -0.35])); s = np.cross(UP, f); w.plate(c + UP * 10, UP, f, (92, 13, 210), GOLD)
    for a in (-1, 1):
        for b in (-1, 1):
            p = c + f * 84 * a + s * 72 * b - UP * 16; w.ring(p, s, 40, 30, 11, 14, JADE)
            for i in range(3):
                w.plate(p, s, f * math.cos(math.pi * i / 3) + UP * math.sin(math.pi * i / 3), (7, 7 + 4 * i, 66), JADE)
            w.plate(p + UP * 50, W.unit(UP), f, (32, 8, 74), RUBY)
        w.plate(c + s * 24 * a - f * 14 + UP * 34, UP, f, (40, 10, 40), RUBY); w.plate(c + s * 24 * a - f * 38 + UP * 62, f, UP, (40, 10, 52), RUBY)
    m = c + f * 92; w.rod([m + UP * 16, m + UP * 150], 9, 9, 46, W.BLUE, normal=f); d = W.unit(-m - UP * 40)
    for i in range(10):
        g = math.tau * i / 10; e1 = W.unit(np.cross(d, UP)); e2 = np.cross(d, e1); o = e1 * math.cos(g) + e2 * math.sin(g); w.plate(m + UP * 160 + o * 38 + d * 9, W.unit(d - o * 0.45), o, (23, 6, 60), GOLD)
    w.part = "flag with a rod along the top"
    c = np.array([95.0, 0, 590.0]); c[1] = ground_(c[0], c[2]); w.rod([c, c + UP * 250], 9, 9, 60, W.BLUE, normal=Z); w.plate(c + UP * 246 - X * 78, UP, X, (9, 9, 158), W.BLUE)
    for i in range(5):
        for j in range(7):
            w.plate(c + UP * (234 - 14.5 * j) + X * (-16 - 31 * i) + Z * 9 * math.sin(1.6 * i), W.unit(Z + X * 0.3 * math.cos(1.6 * i)), X, (13, 6, 30), JADE if i < 2 and j < 4 else (RUBY if j % 2 == 0 else W.BLUE))
    w.part = "hammer"
    c = np.array([-470.0, 0, 640.0]); c[1] = ground_(c[0], c[2]) + 16; w.plate(c, UP, X, (17, 15, 130), GOLD); w.plate(c + X * 66, UP, Z, (34, 30, 76), JADE)
    w.part = "feather"
    c = np.array([-440.0, 0, 730.0]); c[1] = ground_(c[0], c[2]) + 20; w.rod([c - X * 90, c + X * 80 + UP * 10], 7, 8, 56, W.BLUE, normal=UP)
    for i in range(9):
        for e in (-1, 1):
            w.plate(c + X * (-50 + 15 * i) + Z * 20 * e + UP * 5, UP, W.unit(Z * e + X * 0.7), (11, 6, 44 - 2 * abs(i - 4)), RUBY)
    w.part = "golf ball"
    for x, z in ((40.0, 640.0), (560.0, -600.0)):
        ball(w, np.array([x, ground_(x, z) + 22, z]), 20, UP, W.BLUE, 12, 7)
    w.part = "photograph in a bag"
    c = np.array([-20.0, 0, 790.0]); c[1] = ground_(c[0], c[2]) + 30; n = W.unit(UP + Z * 0.7); u = W.unit(UP - n * n[1]); w.plate(c, n, X, (106, 7, 142), W.BLUE); w.plate(c + n * 9 - u * 28, n, X, (13, 8, 104), GOLD)
    for i, (x, h) in enumerate(((-38, 46), (-13, 40), (12, 26), (36, 24))):
        w.plate(c + n * 10 + X * x + u * (h / 2 - 22), n, u, (19, 8, h), (RUBY, JADE, RUBY, JADE)[i]); w.plate(c + n * 10 + X * x + u * (h - 14), n, u, (12, 9, 12), GOLD)
    w.part = "boot"
    for i in range(6):
        g = 0.9 * i; x, z = 590.0 + 60 * math.cos(g) + 14 * i, 470.0 + 56 * math.sin(g); c = np.array([x, ground_(x, z) + 18, z]); f = on_(1.7 * i, 0, 1); w.plate(c, UP, f, (34, 26, 72), RUBY); w.plate(c - f * 16 + UP * 38, f, UP, (32, 36, 50), RUBY)
    w.part = "square of small mirrors"
    c = np.array([740.0, 0, 210.0]); c[1] = ground_(c[0], c[2]) + 44; n = W.unit(np.array([-0.5, 0.8, 0.1])); s = W.unit(np.cross(n, UP)); u = np.cross(s, n)
    for i in range(-2, 3):
        for j in range(-2, 3):
            w.plate(c + s * 26 * i + u * 26 * j, n, u, (20, 12, 20), JADE if (i + j) % 2 else W.BLUE)
    w.part = "footprint"
    for q, (P0, P1, b) in enumerate((((-470.0, -330.0), (-120.0, 660.0), -260.0), ((-90.0, 700.0), (260.0, 700.0), 80.0), ((-520.0, -360.0), (700.0, 160.0), -330.0))):
        n = 26 if q != 1 else 9
        for i in range(n):
            t = (i + 0.5) / n; x = P0[0] + (P1[0] - P0[0]) * t; z = P0[1] + (P1[1] - P0[1]) * t; dx, dz = P1[0] - P0[0], P1[1] - P0[1]; L = math.hypot(dx, dz); v = np.array([dx / L, 0, dz / L]); s = np.cross(UP, v); bow = b * math.sin(math.pi * t); p = np.array([x, 0, z]) + s * (bow + 15 * (-1) ** i); p[1] = ground_(p[0], p[2]) + 7; w.plate(p, UP, v, (15, 8, 33), RUBY)


def build(w):
    earth(w)
    left_(w)
    things(w)
    moon(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "Earth", "cloud", "ground", "edge of a hole", "small stone", "star", "camera", "bottom half of a lander", "car with wheels made of wire", "flag with a rod along the top", "hammer", "feather", "golf ball", "photograph in a bag", "boot", "square of small mirrors", "footprint")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Constellation", "cytoplasm": ("Dust", "streams"), "sky": "Launchpads"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Tardigrade", "element": "Mass", "count": 4},
    {"species": "Comet", "element": "Time", "count": 4},
    {"species": "Mote", "element": "Charge", "count": 4},
    {"species": "Wisp", "element": "Space", "count": 4},
]
HIVES = []
