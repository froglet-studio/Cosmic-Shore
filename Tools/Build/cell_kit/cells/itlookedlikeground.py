"""A cave with only one door, and the door is in the roof."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "itlookedlikeground"
SEED = 4345
NAME = "It Looked Like Ground"
DESCRIPTION = "Up on the plain there is grass, and in the grass there is a hole. It is not a very big one. You would have to be not looking. In four hundred thousand years a good many people have been not looking, and this is where they went. There is a heap. It starts at the bottom, with things that nobody has got a name for, and goes up through giant kangaroos, and some wombats the size of a car, and a bird that could not fly and found that out again, and on the top there is a sheep. The core is the skull of the lion with the pouch. She did not fall. She heard all the noise, and thought about how much dinner there must be down there, and she jumped. It was the best idea she had ever had, for about a week. Mind the edge. It still looks like ground."
ORIGIN = {
    "maker": "a hole, some long grass and a lot of time",
    "today": "if there is a great deal of free dinner in one place then ask how you get out",
    "needs": "a dark round cave with one ragged bright hole in the top and grass hanging over the edge of it, sunlight coming down in broken lines, a tall cone of bones underneath in three colours of ages with ribcages, long leg bones and skulls sticking out, a whole kangaroo skeleton still in the middle of a hop, a sheep on the way down looking surprised, and a lion's skull as big as a house with two enormous front teeth",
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


def bone(w, a, b, k, t):
    """A long one, with a knob at each end."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    f = W.unit(b - a)
    n = W.tangent_pair(f)[0]
    s = np.cross(n, f)
    L = np.linalg.norm(b - a)
    w.rod([a + f * 9 * k, b - f * 9 * k], 15 * k, 13 * k, max(30, L / 3), t, normal=n)
    for c in (a, b):
        for e in (-1, 1):
            w.plate(c + s * 10 * k * e, n, f, (18 * k, 18 * k, 21 * k), t)


def ribs(w, c, f, u, k, t, m=8, big=62):
    """A back and a row of hoops."""
    p, f, u, s = loose(c, u, f)
    for i in range(m):
        x = (i - (m - 1) / 2) * 30 * k
        R = big * k * (0.62 + 0.42 * math.sin(math.pi * (i + 0.8) / (m + 0.6)))
        w.plate(p(x, R * 0.95), u, f, (21 * k, 17 * k, 25 * k), t)
        for e in (-1, 1):
            w.rod([p(x, R * 0.86, 0.22 * R * e), p(x - 5 * k, R * 0.45, 0.86 * R * e), p(x - 9 * k, -0.25 * R, 0.90 * R * e), p(x - 6 * k, -0.8 * R, 0.42 * R * e)], 12 * k, 9 * k, 0.48 * R, t, normal=lambda q: W.unit(q - c + 1e-3))


def small_skull(w, c, f, u, k, t, hollow, horn=None):
    p, f, u, s = loose(c, u, f)
    ball(w, p(0, 0), 34 * k, u, t, 26 * k, 10 * k, skip=lambda o: o @ f > 0.45 and o @ u > -0.35)
    for e in (-1, 1):
        w.ring(p(24 * k, 6 * k, 17 * k * e), W.unit(f + s * 0.45 * e), 14 * k, 11 * k, 7 * k, 8, hollow)
        w.rod([p(20 * k, -14 * k, 14 * k * e), p(52 * k, -20 * k, 11 * k * e), p(78 * k, -24 * k, 6 * k * e)], 17 * k, 17 * k, 26 * k, t, normal=u)
        if horn:
            w.rod([p(0, 28 * k, 16 * k * e), p(-20 * k, 52 * k, 42 * k * e), p(-6 * k, 30 * k, 72 * k * e), p(16 * k, 12 * k, 66 * k * e)], 15 * k, 15 * k, 26 * k, horn, normal=f, taper=lambda q: 1.2 - 0.7 * q)
    w.plate(p(48 * k, -46 * k), u, f, (22 * k, 10 * k, 62 * k), t)


def lion(w):
    """She jumped."""
    s = np.cross(UP, FACE)
    w.part = "skull"
    EYE = [(0.30, 0.20, 0.205), (-0.30, 0.20, 0.205)]
    rows = 26
    for i in range(rows):
        la = -math.pi / 2 + math.pi * (i + 0.5) / rows
        n = max(3, int(math.tau * math.cos(la) * 497 / 62))
        for k in range(n):
            d = at(la, math.pi / 2 + math.tau * (k + 0.5 * (i % 2)) / n)
            x, y = d @ s, d @ UP
            if d @ FACE > 0.3:
                if any(math.hypot(x - a, (y - b) * 1.12) < c for a, b, c in EYE):
                    continue
                if abs(x) < 0.115 - 0.32 * abs(y + 0.10) and -0.32 < y < 0.12:
                    continue
                if y < -0.36 and abs(x) < 0.56:
                    continue
            crack = abs(math.sin(5 * x + 1.3 * math.sin(9 * y))) < 0.10 and y > 0.42
            w.plate(d * 498, d, W.unit(np.cross(UP, d)), (56, 16, 56), RUBY if crack else GOLD)
    w.part = "socket"
    for a, b, c in EYE:
        for q, (k, t) in enumerate(((0.80, RUBY), (0.52, RUBY), (0.25, JADE))):
            p, n = spot(FACE, a * 1.05, b * 1.03, 492 - 12 * q)
            w.ring(p, n, 500 * c * k, 26, 22, max(8, int(c * k * 100)), t)
    w.part = "tooth"
    for e in (-1, 1):
        b, n = spot(FACE, 0.085 * e, -0.38, 520)                     # the two enormous ones
        w.rod([b + n * 10, b + n * 46 - UP * 70, b + n * 44 - UP * 140, b + n * 16 - UP * 196], 64, 40, 50, W.BLUE, normal=n, taper=lambda t: 1.15 - 0.72 * t)
        for q in range(4):
            b, n = spot(FACE, (0.24 + 0.115 * q) * e, -0.40 + 0.012 * q, 512)
            L = (50, 58, 96, 66)[q]
            w.rod([b, b - UP * L * 0.6 + n * 8, b - UP * L], 46, 26, L / 2, JADE if q == 2 else W.BLUE, normal=n, taper=lambda t: 1.1 - 0.6 * t)
    for e in (-1, 1):
        for q in range(9):
            y = (0.02 + 0.066 * q) * e
            d = spot(FACE, y * 1.45, -0.80 + 0.09 * (q / 8) ** 2 * 3, 506)
            w.plate(d[0], d[1], s, (62, 26, 44), GOLD)
            if q in (0, 3, 5, 7):
                w.rod([d[0] + UP * 32 + d[1] * 8, d[0] + UP * (86 if q == 0 else 66) + d[1] * 16], 34, 22, 40, W.BLUE, normal=d[1], taper=lambda t: 1.1 - 0.5 * t)


def heap(w):
    """It starts at the bottom, with things that nobody has got a name for."""
    r = np.random.default_rng(12)
    age = lambda y: JADE if y < -830 else RUBY if y < -690 else GOLD
    for i in range(430):
        y = -1010 + 470 * ((i * 0.618) % 1) ** 1.25
        wide = min(math.sqrt(1060 ** 2 - y * y), 170 + (-540 - y) * 1.55)
        a = 2.39996 * i
        q = wide * math.sqrt(r.uniform(0.35, 1.0))
        c = on_(a, y, q)
        if np.linalg.norm(c) < 560 or np.linalg.norm(c) > 1080:
            continue
        o = W.unit(at(r.uniform(-0.35, 0.5), a + r.uniform(-1.6, 1.6)))
        L = r.uniform(46, 125)
        w.part = "bone"
        bone(w, c - o * L / 2, c + o * L / 2, r.uniform(0.7, 1.25), age(y))
    w.part = "ribs"
    for a, y, q, k, t in ((1.05, -640, 560, 1.7, GOLD), (2.15, -600, 600, 1.5, RUBY), (3.5, -660, 560, 1.8, JADE), (5.2, -640, 580, 1.6, RUBY), (0.1, -650, 640, 1.4, GOLD)):
        ribs(w, on_(a, y, q), on_(a + 1.3, 0, 1), W.unit(UP + on_(a, 0, 0.35)), k, t)
    w.part = "head"
    for i, (a, y, q, k) in enumerate(((1.60, -590, 610, 1.7), (0.62, -520, 700, 1.4), (2.62, -520, 700, 1.5), (4.3, -560, 640, 1.8), (5.9, -560, 660, 1.5), (3.1, -600, 640, 1.3), (1.33, -745, 760, 1.3))):
        t = (RUBY, JADE, GOLD)[i % 3]
        small_skull(w, on_(a, y, q), on_(a + 0.25, 0.1, 1), UP, k, t, (GOLD, RUBY, JADE)[i % 3], horn=(None, JADE, None)[i % 3] if t != JADE else GOLD)


def kangaroo(w):
    """Still in the middle of a hop."""
    c = np.array([-560.0, 60.0, 560.0])
    p, f, u, s = loose(c, UP, W.unit(np.array([0.55, 0, 0.75])))
    k = 1.75
    P = lambda x, y, z=0: p(x * k, y * k, z * k)
    w.part = "hop"
    spine = W.resample([P(-20, -20), P(-8, 24), P(14, 66), P(34, 104), P(44, 132)], 30)
    for a, b in zip(spine, spine[1:]):
        g = W.unit(b - a)
        w.plate((a + b) / 2, W.unit(np.cross(s, g)), g, (30, 26, 25), GOLD)
        w.plate((a + b) / 2 - W.unit(np.cross(g, s)) * -24, s, g, (24, 8, 12), GOLD)
    tail = W.resample([P(-20, -20), P(-60, -46), P(-108, -52), P(-160, -30), P(-196, 6)], 34)
    for i, (a, b) in enumerate(zip(tail, tail[1:])):
        w.plate((a + b) / 2, s, W.unit(b - a), (28 - 1.4 * i, 26 - 1.4 * i, 29), RUBY if i % 2 else GOLD)
    for i in range(6):
        t = 0.30 + 0.095 * i
        q = spine[0] + 0
        q = np.array([np.interp(t, np.linspace(0, 1, len(spine)), spine[:, j]) for j in range(3)])
        R = 40 - 3 * abs(i - 2)
        for e in (-1, 1):
            w.rod([q + s * 14 * e, q + s * R * e + f * 26, q + s * R * 0.9 * e + f * 70, q + s * 12 * e + f * 92 - u * 10], 11, 9, 32, JADE, normal=u)
    for e in (-1, 1):
        for a, b, kk in ((P(-16, -18, 13 * e), P(32, -36, 18 * e), 1.8), (P(34, -40, 18 * e), P(-24, -84, 18 * e), 1.6), (P(-22, -90, 18 * e), P(36, -112, 18 * e), 1.3),
                         (P(28, 92, 13 * e), P(44, 66, 17 * e), 1.0), (P(46, 64, 17 * e), P(70, 78, 14 * e), 0.9)):
            bone(w, a, b, kk, GOLD)
    small_skull(w, P(54, 148), f, u, 1.55, GOLD, RUBY)
    for e in (-1, 1):
        w.rod([P(44, 160, 9 * e), P(36, 196, 16 * e)], 22, 8, 34, JADE, normal=f, taper=lambda t: 1.1 - 0.5 * t)


def sheep(w):
    """Looking surprised."""
    c = np.array([420.0, 480.0, 560.0])
    f = W.unit(np.array([-0.75, -0.42, 0.55]))
    p, f, u, s = loose(c, W.unit(np.array([0.2, 0.9, 0.35])), f)
    w.part = "wool"
    for x, y, z, R in ((0, 0, 0, 74), (56, 12, 0, 52), (-58, 6, 0, 52), (10, 42, 30, 42), (-20, 42, -28, 42)):
        ball(w, p(x, y, z), R, u, W.BLUE if R != 42 else JADE, 32, 13)
    w.part = "sheep"
    ball(w, p(122, 34), 35, u, RUBY, 24, 9, tall=1.1)
    for e in (-1, 1):
        w.rod([p(112, 56, 26 * e), p(104, 62, 78 * e)], 25, 9, 48, RUBY, normal=u)
        w.ring(p(146, 48, 18 * e), W.unit(f + s * 0.5 * e), 14, 14, 9, 8, GOLD)
        for x, g in ((44, 1), (-48, -1)):
            limb(w, [p(x, -48, 32 * e), p(x + 26 * g, -96, 50 * e), p(x + 60 * g, -128, 60 * e)], 13, RUBY, 28)


def hole_(w):
    w.part = "turf"
    r = np.random.default_rng(4)
    for i in range(60):
        a = math.tau * i / 60
        q = 285 + 40 * math.sin(3 * a) + 26 * math.sin(5 * a + 1)
        top = on_(a, math.sqrt(1085 ** 2 - q * q), q)
        w.plate(top, W.unit(-on_(a, 0, 1) + UP * 0.3), np.cross(UP, on_(a, 0, 1)), (62, 30, q * math.tau / 60 * 0.92), GOLD if i % 2 else RUBY)
        L = r.uniform(60, 150)
        o = on_(a, 0, 1)
        w.rod([top - o * 22 + UP * 12, top - o * 62 + UP * 8, top - o * (76 + 0.2 * L) - UP * L * 0.6, top - o * (70 + 0.2 * L) - UP * L], 15, 7, L * 0.55, JADE, normal=o, taper=lambda t: 1.2 - 0.95 * t)
    w.part = "sun"
    for i in range(16):
        a = math.tau * i / 16
        for q in range(9):
            y = 900 - 74 * q - 20 * (i % 3)
            R = 210 + 0.30 * (900 - y)
            c = on_(a, y, R)
            if np.linalg.norm(c) > 530 and (q + i) % 4:
                w.plate(c, on_(a, 0, 1), W.unit(on_(a, -1, 0.30)), (11, 6, 50), GOLD)


def beast(w, c, f, k, t, t2, neck, legs):
    """One of the big ones, that did not get as far as the heap."""
    p, f, u, s = loose(c, UP, f)
    w.part = "ribs"
    ribs(w, c, f, UP, k, t2, m=9)
    w.part = "beast"
    for i in range(11):
        w.plate(p((i - 5) * 32 * k, (72 - 1.6 * (i - 5) ** 2) * k), u, f, (26 * k, 26 * k, 28 * k), t)
    q = W.resample([p(150 * k, 44 * k), p((150 + 40 * neck) * k, (60 + 40 * neck) * k), p((165 + 50 * neck) * k, (80 + 110 * neck) * k)], 32 * k)
    for a, b in zip(q, q[1:]):
        w.plate((a + b) / 2, s, W.unit(b - a), (24 * k, 24 * k, 27 * k), t)
    small_skull(w, q[-1] + f * 26 * k + u * 14 * k, f, u, 1.35 * k, t, JADE if t != JADE else RUBY)
    for e in (-1, 1):
        for x in ((110, -120) if legs == 4 else (-20,)):
            bone(w, p(x * k, 10 * k, 36 * k * e), p((x + 26) * k, -82 * k, 48 * k * e), 1.7 * k, t)
            bone(w, p((x + 24) * k, -90 * k, 48 * k * e), p((x - 6) * k, -178 * k, 50 * k * e), 1.5 * k, t)
            bone(w, p((x - 2) * k, -186 * k, 50 * k * e), p((x + 40) * k, -192 * k, 54 * k * e), 1.0 * k, t)


def stuck_in(w):
    """And some of it in the wall."""
    r = np.random.default_rng(31)
    w.part = "bone"
    for i in range(120):
        la = -0.62 + 0.22 * (i % 6) + r.normal(0, 0.02)
        d = at(la, 2.39996 * i)
        if d @ Z > 0.82:
            continue
        a = W.unit(np.cross(UP, d) + np.cross(d, np.cross(UP, d)) * r.uniform(-0.6, 0.6))
        L = r.uniform(60, 130)
        bone(w, d * 1092 - a * L / 2, d * 1092 + a * L / 2, r.uniform(1.0, 1.5), (JADE, RUBY, GOLD, JADE, RUBY, JADE)[i % 6])


def build(w):
    beast(w, on_(4.35, 60, 790), on_(4.35 + 1.45, 0, 1), 1.30, RUBY, GOLD, 0.0, 4)
    beast(w, on_(3.25, 190, 800), on_(3.25 - 1.45, 0, 1), 0.95, JADE, RUBY, 1.9, 2)
    beast(w, on_(5.65, 260, 800), on_(5.65 - 1.4, 0.0, 1), 0.95, GOLD, JADE, 0.3, 4)
    stuck_in(w)
    lion(w)
    kangaroo(w)
    sheep(w)
    hole_(w)
    heap(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1152, tall=100, wide=136, hole=lambda d: d @ Z > 0.90 or d[1] > 0.965)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "skull", "socket", "tooth", "bone", "ribs", "head", "hop", "beast", "wool", "sheep", "turf", "sun")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Cone", "membrane": "Strata", "cytoplasm": ("Ash", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Saxifrage", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.35},
    {"species": "Earthstar", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Kangaroo", "element": "Mass", "count": 4},
    {"species": "Echidna", "element": "Time", "count": 4},
    {"species": "Vinegaroon", "element": "Charge", "count": 3},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
