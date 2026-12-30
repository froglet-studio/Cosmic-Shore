"""The middle of the worst storm for a hundred years, from the bottom of a wave."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "onlywantedtoask"
SEED = 5106
NAME = "It Only Wanted to Ask the Way"
DESCRIPTION = "There is a barrel at the top of the mast, and there is a boy in it. When the ship leans over to the left he is out over the sea, and he can look straight down, and when it leans over to the right he is out over the sea on the other side. In between there is a moment when he goes past the ship. He has been told that he is to shout if he sees anything. The waves are as high as a church, and they come from behind, and each one of them has a look at you first. The sails have gone. The cook has gone to bed in the oven. It rains upwards. And the lightning goes, and for one second it is all as clear as a kitchen, and there is an eye. It is as big as the barrel. It is quite close. The core is what the eye belongs to. She is about four hundred years old and she hardly ever comes up, because people make such a fuss. She has gone wrong somewhere. She thinks that it was at Iceland. She has cleared her throat. She does not want to be a trouble to anybody, but if he could just point."
ORIGIN = {
    "maker": "a very old lady with a very long neck",
    "today": "if you see anything then shout",
    "needs": "huge waves going up on every side like walls of a pit, dark and striped with curling tops of foam, a small wooden ship lying right over on her side half way up one of them with torn sails, a barrel at the top of the mast with a boy in it holding a lantern, forks of lightning, clouds, ropes flying loose, a goat in a lifebelt, a floating barrel, humps of a long scaly back going in and out of the water all the way round, a tail a long way off, and in the middle a very large kind face with big eyes, seaweed for eyebrows, whiskers, barnacles and a polite sort of a smile",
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


def monster(w):
    """She thinks that it was at Iceland."""
    w.part = "face"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.38 * e, y - 0.18) < 0.21 for e in (-1, 1)):
                return None
            if x * x * 0.8 + (y + 0.40) ** 2 < 0.16:
                return W.BLUE
        return JADE if (int((d[1] + 1) * 13) + int((math.atan2(d[2], d[0]) + 4) * 5)) % 3 else W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.38 * e, 0.18, [(126, 26, GOLD), (94, 26, W.BLUE)], 512)
        p, m = spot(FACE, 0.38 * e - 0.03, 0.17, 526); w.ring(p, m, 44, 32, 30, 12, RUBY); w.plate(p + m * 14 + X * 20 + UP * 22, m, UP, (24, 14, 24), W.BLUE)
    w.part = "seaweed"
    for e in (-1, 1):
        for j in range(5):
            b = spot(FACE, e * (0.20 + 0.10 * j), 0.52 - 0.015 * (j - 2) ** 2, 520)[0]
            w.rod([b, b + UP * 50 + X * e * (6 + 9 * j) + FACE * 34, b + UP * 40 + X * e * (24 + 20 * j) + FACE * 72], 38, 16, 38, RUBY, normal=FACE, taper=lambda t: 1.15 - 0.6 * t)
    w.part = "nostril"
    for e in (-1, 1):
        p, m = spot(FACE, 0.10 * e, -0.16, 520); w.ring(p, m, 26, 24, 20, 8, JADE)
    w.part = "smile"
    w.rod([spot(FACE, 0.90 * (t - 0.5), -0.36 - 0.17 * math.sin(math.pi * t), 520)[0] for t in np.linspace(0, 1, 15)], 36, 32, 34, RUBY, normal=FACE)
    for e in (-1, 1):
        w.part = "whisker"
        for j in range(3):
            b = spot(FACE, 0.52 * e, -0.22 - 0.10 * j, 515)[0]
            w.rod([b + X * e * 52 * s + FACE * (30 * s - 5 * s * s) - UP * (16 - 14 * j) * math.sin(0.9 * s) * s * 0.6 for s in np.linspace(0, 5, 11)], 17, 15, 40, GOLD, normal=FACE, taper=lambda t: 1.2 - 0.7 * t)
        w.part = "fin"
        for j in range(5):
            g = 0.75 - 0.38 * j
            d = W.unit(X * e * math.cos(g) + UP * math.sin(g) - FACE * 0.15)
            w.rod([d * 508, d * (585 + 14 * (2 - abs(j - 2))), d * (650 + 30 * (2 - abs(j - 2)))], 74, 15, 60, RUBY if j % 2 else JADE, normal=FACE, taper=lambda t: 1.1 - 0.3 * t)
    w.part = "barnacle"
    for i in range(14):
        g = 2.39996 * i; x, y = 0.62 + 0.20 * math.sin(g), 0.42 + 0.30 * math.cos(1.7 * g)
        if i % 2:
            x, y = -0.70 + 0.12 * math.sin(g), -0.30 + 0.22 * math.cos(1.3 * g)
        if x * x + y * y < 0.90:
            p, m = spot(FACE, x, y, 508); w.ring(p + m * 8, m, 15 + 4 * (i % 3), 26, 11, 6, W.BLUE)


def hump(w, a0, a1, R, r, h, t):
    P = [on_(a0 + (a1 - a0) * s, -330 + h * math.sin(math.pi * s), r) for s in np.linspace(0, 1, 17)]
    for i in range(1, len(P) - 1):
        f = W.unit(P[i + 1] - P[i - 1])
        w.part = "scaly back"
        w.ring(P[i], f, R, np.linalg.norm(P[i + 1] - P[i]) * 0.92, 18, 13, t if i % 2 else W.BLUE)
        u = W.unit(np.cross(f, np.cross(UP, f)))
        w.part = "back fin"
        w.plate(P[i] + u * (R + 34), W.unit(np.cross(f, u)), u, (44, 12, 66 if i % 2 else 44), RUBY)


def sea(w):
    """Each one of them has a look at you first."""
    def S(a, s):
        crest = 0.5 + 0.5 * math.sin(3 * a + 0.8) ** 2
        rr = 360 + 640 * s - 60 * s * math.sin(5 * a)
        y = -690 + 250 * s + (640 * crest + 220) * s ** 3.0 + 46 * math.sin(9 * s + 3 * a)
        if s > 0.92:
            rr -= 90 * (s - 0.92) / 0.08
        L = math.hypot(rr, y)
        if L > 1062:
            k = 1062 / L; rr *= k; y *= k
        return on_(a, y, rr)
    nv = 13
    for q in range(nv):
        s = (q + 0.5) / nv
        n = int(24 + 40 * s)
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n
            if math.sin(a) > 0.87 - 0.10 * (1 - s) and q > 2:
                continue
            p = S(a, s)
            if np.linalg.norm(p) < 590:
                continue
            da = (S(a + 0.01, s) - S(a - 0.01, s)) / 0.02 * math.tau / n; ds = (S(a, s + 0.01) - S(a, s - 0.01)) / 0.02 / nv
            nn = W.unit(np.cross(da, ds))
            w.part = "foam" if q == nv - 1 else "wave"
            t = GOLD if q == nv - 1 else ((JADE, RUBY)[(q // 2) % 2] if (q + int(2 * math.sin(3 * a) + 2)) % 5 == 0 else W.BLUE)
            w.plate(p, nn, W.unit(ds), (np.linalg.norm(da) * 0.93, 18, np.linalg.norm(ds) * 0.93), W.BLUE if q == nv - 1 and k % 2 else t)
            if q == nv - 1 and k % 2 == 0:
                w.part = "foam"
                i = -on_(a, 0, 1)
                w.rod([p + UP * 20, p + UP * 50 + i * 50, p + UP * 26 + i * 104], 46, 16, 48, W.BLUE, normal=on_(a + math.pi / 2, 0, 1), taper=lambda t: 1.1 - 0.6 * t)


def storm(w):
    w.part = "ship"
    c = np.array([-680.0, 40.0, 560.0]); u = W.unit(np.array([0.74, 0.62, 0.10])); f = W.unit(np.array([-0.35, 0.30, 0.80])); f = W.unit(f - u * (u @ f)); s = np.cross(f, u)
    for q in range(5):
        L = (150, 210, 250, 270, 290)[q]
        for e in (-1, 1):
            wd = (20, 42, 56, 62, 60)[q]
            w.rod([c + u * (34 * q - 60) - f * L / 2 + s * wd * 0.6 * e, c + u * (34 * q - 60) + s * wd * e, c + u * (34 * q - 60) + f * L * 0.35 + s * wd * 0.6 * e, c + u * (34 * q - 60) + f * L / 2 + s * 6 * e], 31, 15, 42, GOLD if q in (2, 4) else W.BLUE, normal=s * e)
    for q in range(5):
        w.plate(c + u * 66 + f * (q - 2) * 48, u, s, (44, 12, 100), W.BLUE)
    for i, x in enumerate((-80, 10, 92)):
        L = (210, 330, 190)[i]
        w.part = "mast"
        w.rod([c + u * 70 + f * x, c + u * (70 + L) + f * x], 15, 15, 48, GOLD, normal=f)
        for q in range(2 if i != 1 else 3):
            y = 120 + 80 * q
            w.rod([c + u * y + f * x - s * 72, c + u * y + f * x + s * 72], 10, 10, 48, GOLD, normal=u)
            w.part = "torn sail"
            for k in range(3):
                if (k + q + i) % 3 != 2:
                    w.plate(c + u * (y - 34) + f * (x + 14) + s * (k - 1) * 44, W.unit(f + u * 0.2), u, (40, 7, 58 - 12 * ((k + i) % 2)), RUBY)
            w.part = "mast"
    n = c + u * 415 + f * 10
    w.part = "crow's nest"
    for q in range(2):
        w.ring(n + u * (30 * q - 10), u, 30 + 4 * q, 28, 11, 9, GOLD if q else W.BLUE)
    ball(w, n + u * 62, 19, u, W.BLUE, 13, 9); w.rod([n + u * 34, n + u * 50 + f * 44, n + u * 70 + f * 76], 13, 12, 30, RUBY, normal=u)
    w.part = "lantern"
    w.ring(n + u * 60 + f * 94, u, 14, 26, 10, 7, GOLD)
    w.part = "lightning"                                             # as clear as a kitchen
    for (a, x) in ((2.55, 0), (4.0, 1), (5.4, 2), (6.75, 3)):
        P = [on_(a, 960, 430)]
        for j in range(7):
            P.append(on_(a + 0.10 * (-1) ** j + 0.03 * j * (-1) ** x, 960 - 95 * (j + 1), 430 + 58 * (j + 1)))
        P = [p for p in P if np.linalg.norm(p) < 1090]
        w.rod(P, 30, 16, 52, GOLD, normal=on_(a, 0, 1), taper=lambda t: 1.3 - 0.9 * t)
        w.rod([P[3], P[3] + on_(a + math.pi / 2, -70, 80), P[3] + on_(a + math.pi / 2, -170, 100)], 18, 13, 48, GOLD, normal=on_(a, 0, 1), taper=lambda t: 1.1 - 0.7 * t)
    w.part = "cloud"
    for i in range(17):
        g = 2.39996 * i; r = 120 + 108 * math.sqrt(i)
        c = np.array([r * math.cos(g), 0, r * math.sin(g)]); c = c + UP * (math.sqrt(1010 ** 2 - r * r) - 20)
        ball(w, c * 0.985, 84 + 16 * (i % 3), UP, W.BLUE if i % 4 else RUBY, 46, 20, tall=0.6)
    w.part = "goat in a lifebelt"
    c = np.array([430.0, -470.0, 640.0])
    w.ring(c, W.unit(UP + X * 0.2), 74, 44, 36, 13, RUBY)
    w.rod([c - X * 30, c + UP * 20 + X * 20], 54, 44, 34, W.BLUE, normal=UP); w.rod([c + X * 24 + UP * 30, c + X * 44 + UP * 92], 30, 28, 34, W.BLUE, normal=Z); w.rod([c + X * 44 + UP * 104, c + X * 96 + UP * 92], 32, 26, 30, W.BLUE, normal=UP)
    for e in (-1, 1):
        w.rod([c + X * 40 + UP * 120 + Z * 12 * e, c + X * 14 + UP * 160 + Z * 22 * e, c - X * 18 + UP * 164 + Z * 28 * e], 12, 11, 28, GOLD, normal=Z)


def build(w):
    monster(w)
    storm(w)
    hump(w, 2.55, 3.35, 74, 800, 430, JADE)
    hump(w, 3.70, 4.40, 68, 790, 380, JADE)
    hump(w, 4.75, 5.35, 58, 780, 320, JADE)
    hump(w, 5.70, 6.20, 46, 770, 250, JADE)
    sea(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "eye", "seaweed", "nostril", "smile", "whisker", "fin", "barnacle", "scaly back", "back fin", "wave", "foam", "ship", "mast", "torn sail", "crow's nest", "lantern", "lightning", "cloud", "goat in a lifebelt")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Stormcloud", "membrane": "Breakers", "cytoplasm": ("Thunderstorm", "rays"), "sky": "Nothingbutagull"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "CaveFish", "element": "Mass", "count": 4},
    {"species": "Swallow", "element": "Time", "count": 4},
    {"species": "Isopod", "element": "Charge", "count": 2},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
