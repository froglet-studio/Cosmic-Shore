"""A glass house on the bottom of the sea, and two shrimps who were married in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "theycannotgetout"
SEED = 4517
NAME = "They Got In When They Were Small"
DESCRIPTION = "It is a sponge. It is made of glass, real glass, and it stands on the bottom where it is dark, and it grew itself out of nothing much. Two very small shrimps swam in through a hole in the wall one evening to look round. They liked it. They had their dinner there, because it comes in through the windows. They had some more. And then one day one of them said, shall we go out, and it was too big, and so was the other one. That was the end of going out. So they swept up. They have been sweeping it ever since, and it is the cleanest house in the sea. Their children go out through the holes when they are nobody. They wave. The core is the light that lives in the middle of the glass and shows people where the door is. It is a very small joke, and they have all got used to it, and at night they put it on and read."
ORIGIN = {
    "maker": "glass threads, two shrimps and one evening",
    "today": "if you go in to have a look then keep an eye on the size of the door",
    "needs": "the inside of a tall basket of white glass threads woven in squares with a spiral ridge winding up round it, a round lace lid over the top, long glass hairs at the foot, two large shrimps with a broom and a duster, hundreds of tiny shrimps going out through the windows in a stream, small lamps in the corners, a bed and two chairs made of shell, and a glowing round lamp in the middle with a pattern of stars",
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


def lamp(w):
    """At night they put it on and read."""
    w.part = "lamp"
    F = W.fibonacci(38)
    for i in range(1350):
        y = 1 - 2 * (i + 0.5) / 1350
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        k = int((F @ d).argmax())
        n = F[k]
        a, b = W.tangent_pair(n)
        z = d - n * (d @ n)
        r_ = math.acos(min(1, d @ n))
        th = math.atan2(z @ b, z @ a)
        edge = 0.105 + 0.085 * math.cos(6 * th)
        t = GOLD if r_ < edge else W.BLUE if r_ < edge + 0.075 else JADE if k % 2 else RUBY
        w.plate(d * (494 + (20 if t is GOLD else 0)), d, W.unit(z + 1e-3 * X - d * (z @ d)), (34, 14, 45), t)


def basket(w):
    """Woven in squares, and the cleanest house in the sea."""
    R = lambda y: math.sqrt(1062 ** 2 - y * y)
    m = 44
    w.part = "thread"
    ys = np.linspace(-820, 800, 21)
    for k in range(m):
        a = math.tau * k / m
        if math.sin(a) > 0.90:
            continue
        pts = [on_(a, y, R(y)) for y in ys]
        w.rod(pts, 17, 15, 86, W.BLUE if k % 4 else GOLD, normal=on_(a, 0, 1))
    w.part = "hoop"
    for j, y in enumerate(ys[1:-1]):
        n = 88
        for k in range(n):
            a = math.tau * (k + 0.5) / n
            if math.sin(a) > 0.90:
                continue
            w.plate(on_(a, y, R(y) - 22), on_(a, 0, 1), np.cross(UP, on_(a, 0, 1)), (15, 14, math.tau * R(y) / n * 0.92), JADE if j % 5 == 2 else W.BLUE)
    w.part = "ridge"                                                 # a spiral ridge winding up round it
    for e in (0, math.pi):
        for i in range(190):
            t = i / 189
            a = e + 2.35 * math.tau * t
            if math.sin(a) > 0.86:
                continue
            y = -780 + 1540 * t
            a2, y2 = a + 0.02, y + 1540 * 0.02 / (2.35 * math.tau)
            c = on_(a, y, R(y) - 56)
            f = W.unit(on_(a2, y2, R(y2) - 56) - c)
            w.plate(c, np.cross(f, on_(a, 0, 1)), f, (62, 13, 74 * R(y) / 1062), RUBY if i % 7 else GOLD)
    w.part = "lace"                                                  # a round lace lid
    for q, RR in enumerate((90, 190, 290, 390, 490, 590)):
        n = 8 + 6 * q
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n
            c = on_(a, math.sqrt(1040 ** 2 - RR * RR) - 8, RR)
            for e in (-1, 1):
                w.plate(c - W.unit(c) * 15 * (e > 0), W.unit(c), W.unit(on_(a, 0, 1) + np.cross(UP, on_(a, 0, 1)) * 0.95 * e), (13, 11, 76), GOLD if q % 2 else JADE)


def shrimp(w, c, u, f, t, k, tool):
    p, f, u, s = loose(c, u, f)
    w.part = "shrimp"
    P = [p(-150 * k, -88 * k), p(-128 * k, -20 * k), p(-76 * k, 32 * k), p(0, 48 * k), p(66 * k, 34 * k), p(120 * k, 18 * k)]
    for i in range(16):                                              # in plates, one over the next
        x = i / 15 * 5
        j = min(4, int(x))
        q = P[j] + (P[j + 1] - P[j]) * (x - j)
        d = W.unit(P[j + 1] - P[j])
        v = np.cross(s, d)
        v = v if v @ u > -0.2 else -v
        r_ = (18 + 26 * math.sin(math.pi * min(1, 0.12 + 0.72 * i / 15))) * k
        for g in (-1.25, -0.42, 0.42, 1.25):
            o = v * math.cos(g) + s * math.sin(g)
            w.plate(q + o * r_, W.unit(o - d * 0.35), d, (r_ * 0.78, 9 * k, 27 * k), t if i % 3 else GOLD)
    w.part = "fan"
    for g in (-0.95, 0, 0.95):
        o = W.unit(-u * math.cos(g) + s * math.sin(g) - f * 0.25)
        w.plate(P[0] + o * 78 * k, W.unit(f + u * 0.2), o, (36 * k, 8, 78 * k), t)
    w.part = "leg"
    for i in range(5):
        for e in (-1, 1):
            a = p((-46 + 28 * i) * k, 10 * k, 16 * e * k)
            w.rod([a, a - u * 52 * k + s * 30 * e * k, a - u * 104 * k + s * 24 * e * k + f * 22 * k], 9 * k, 9 * k, 36 * k, t, normal=f)
    for e in (-1, 1):
        w.part = "eye"
        w.ring(p(132 * k, 44 * k, 18 * e * k), W.unit(f + s * e), 10 * k, 13 * k, 10 * k, 7, RUBY if t != RUBY else JADE)
        w.part = "whisker"
        w.rod([p(136 * k, 26 * k, 8 * e * k), p(230 * k, 96 * k, 60 * e * k), p(190 * k, 190 * k, 130 * e * k), p(70 * k, 250 * k, 190 * e * k)], 7, 7, 54 * k, t, normal=s)
        w.part = "leg"
        w.rod([p(104 * k, 6 * k, 20 * e * k), p(156 * k, -30 * k, 36 * e * k), p(196 * k, 6 * k, 16 * e * k)], 13 * k, 12 * k, 36 * k, t, normal=u)
    w.part = "broom"
    a, b = p(196 * k, 100 * k, 0), p(214 * k, -96 * k, 0)
    w.rod([a, b], 10, 10, 60, GOLD, normal=s)
    if tool:
        for q in range(-3, 4):
            o = W.unit(-u + s * 0.17 * q)
            w.plate(b + o * 34 + s * 5 * q, f, o, (11, 11, 62), GOLD)
    else:
        for q in range(13):
            d = W.unit(np.array([math.cos(2.4 * q), 1 - 2 * (q + 0.5) / 13, math.sin(2.4 * q)]))
            w.plate(a + u * 26 + d * 30, W.tangent_pair(d)[0], d, (15, 11, 42), GOLD)


def life(w):
    r = np.random.default_rng(3)
    shrimp(w, np.array([-600.0, -170.0, 400.0]), UP, W.unit(np.array([0.95, 0, 0.32])), RUBY, 1.35, True)
    shrimp(w, np.array([600.0, 170.0, 330.0]), UP, W.unit(np.array([-0.95, 0.05, 0.45])), JADE, 1.25, False)
    w.part = "child"                                                 # they wave
    for i in range(170):
        t = i / 169
        a = -0.4 - 2.5 * t
        c = on_(a, -330 + 700 * t + 80 * math.sin(9 * t), 760 + 250 * t) + r.normal(0, 26, 3)
        if np.linalg.norm(c) > 1100:
            continue
        f = W.unit(np.cross(on_(a, 0, 1), UP) + UP * 0.35)
        o = on_(a, 0, 1)
        w.plate(c, o, f, (13, 10, 26), (GOLD, JADE, RUBY)[i % 3])
        w.plate(c - f * 22 - UP * 8, o, W.unit(-f - UP * 0.9), (9, 8, 18), (GOLD, JADE, RUBY)[i % 3])
    w.part = "bed"
    p, f, u, s = loose(np.array([-120.0, -660.0, 640.0]), W.unit(np.array([0, 0.93, 0.36])), X)
    for q in range(5):
        for z in (-1, 0, 1):
            w.plate(p(46 * (q - 2), 0, 42 * z), u, f, (39, 26, 43), JADE if q < 4 else W.BLUE)
    for q in range(7):                                               # a shell for the end of it
        g = -1.2 + 0.4 * q
        o = u * math.cos(g) + s * math.sin(g)
        w.plate(p(-122, 6) + o * 58, f, o, (24, 13, 96), GOLD if q % 2 else RUBY)
    for i in range(2):
        w.part = "chair"
        p, f, u, s = loose(np.array([250.0 + 170 * i, -640.0 + 30 * i, 660.0 - 90 * i]), UP, W.unit(np.array([-0.4 + 0.2 * i, 0, 0.9])))
        w.plate(p(0, 0), u, f, (72, 14, 70), RUBY)
        for q in range(5):
            g = -0.8 + 0.4 * q
            o = u * math.cos(g) + s * math.sin(g)
            w.plate(p(-38, 4) + o * 62, f, o, (22, 11, 88), GOLD if q % 2 else RUBY)
        for x in (-26, 26):
            for e in (-1, 1):
                w.plate(p(x, -34, 26 * e), f, u, (10, 10, 54), RUBY)
    w.part = "light"
    for i in range(20):
        a, y = 2.39996 * i, -520 + 1080 * ((i * 0.618) % 1)
        if math.sin(a) > 0.85:
            continue
        c = on_(a, y, math.sqrt(1062 ** 2 - y * y) - 110)
        w.rod([c + UP * 26, c, c - UP * 34], 26, 24, 27, GOLD, normal=on_(a, 0, 1), taper=lambda t: 1.2 - 0.7 * t)


def build(w):
    lamp(w)
    life(w)
    basket(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "lamp", "thread", "hoop", "ridge", "lace", "shrimp", "fan", "leg", "eye", "whisker", "broom", "child", "bed", "chair", "light")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Divingbell", "membrane": "Reefwall", "cytoplasm": ("Toasting", "whorl"), "sky": "Curlytails"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Glasscud", "element": "Mass", "count": 4},
    {"species": "Krill", "element": "Time", "count": 4},
    {"species": "Copepod", "element": "Charge", "count": 3},
    {"species": "Brittlestar", "element": "Space", "count": 4},
]
HIVES = []
