"""The store room of a museum, a long way under the part with the gift shop."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "mothinthebear"
SEED = 5101
NAME = "There Is a Moth in the Bear"
DESCRIPTION = "Upstairs there are forty things in glass boxes. Down here there are four million. Nobody ever threw anything away. There is a giraffe that would not go through the door, so it is in two halves, and they are kept on different floors because of the look on its face. There are drawers of beetles, every one with a pin and a very small label. There are eggs. There is a whale, hanging up, with nothing on. There is a dodo that somebody made out of a swan and a lot of hope, and an extremely old sandwich that was on a shelf when they came to write the list, and so it is on the list. Everything has a label tied to its foot. The young man who does the labels has been told that he must on no account tie one to Mr Fairweather, who sits very still. The core is the bear. He was shot by an earl, and stuffed by somebody who had never seen a bear but who had once been told about one. He has been very brave about it. Something has been tickling since about Easter. He would give anything to be able to scratch his ear."
ORIGIN = {
    "maker": "people who could not throw things away",
    "today": "if it is sitting very still then ask before you tie a label on it",
    "needs": "a deep round store with steel shelves of stuffed animals under dust sheets with only their feet and ears showing, a whale's skeleton hanging from the roof all the way round with its ribs curving down, wide flat drawers pulled out with rows of beetles and eggs, brown labels on strings, the front half of a giraffe, a dodo, a rhinoceros with its horn on back to front, antlers, a ladder on wheels, a man asleep on a chair, a sandwich in a jar, pale moths, and in the middle the head of a bear with glass eyes that do not match and a moth coming out of its ear",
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


def bear(w):
    """He would give anything to be able to scratch his ear."""
    w.part = "bear"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.36 * e, y - 0.20) < 0.15 for e in (-1, 1)):
                return None
            if x * x + (y + 0.22) ** 2 < 0.09:
                return W.BLUE
            if abs(x - 0.02) < 0.05 and y > 0.42:
                return W.BLUE                                        # the seam
        if d @ FACE < -0.1 and int((d[1] + 1) * 11) % 2:
            return W.BLUE
        return GOLD
    coat(w, skin_, 1300, 490)
    w.part = "muzzle"
    for q in range(4):
        R = (150, 136, 112, 70)[q]
        w.ring(spot(FACE, 0, -0.22, 500 + 40 * q)[0], W.unit(FACE - UP * 0.12), R, 38, 26, (24, 22, 18, 11)[q], W.BLUE)
    p, m = spot(FACE, 0, -0.10, 650)
    ball(w, p, 52, UP, JADE, 26, 18)
    w.rod([p - UP * 46 + FACE * 8, p - UP * 110 - FACE * 14], 20, 24, 34, JADE, normal=FACE)
    for e in (-1, 1):
        w.rod([p - UP * 110 - FACE * 14, p - UP * 140 + X * 60 * e - FACE * 30, p - UP * 116 + X * 120 * e - FACE * 70], 22, 24, 34, RUBY, normal=FACE)
    w.part = "glass eye"                                             # they do not match
    round_eye(w, -0.36, 0.20, [(82, 24, JADE), (56, 26, W.BLUE), (26, 26, JADE)], 512); round_eye(w, 0.36, 0.20, [(62, 24, RUBY), (36, 26, W.BLUE), (14, 24, RUBY)], 512)
    w.rod([spot(FACE, -0.36 + (t - 0.5) * 0.36, 0.46 + 0.05 * math.sin(math.pi * t), 520)[0] for t in np.linspace(0, 1, 5)], 34, 28, 36, W.BLUE, normal=FACE); w.rod([spot(FACE, 0.36 + (t - 0.5) * 0.36, 0.40 + 0.09 * t, 520)[0] for t in np.linspace(0, 1, 5)], 34, 28, 36, W.BLUE, normal=FACE)
    w.part = "ear"
    for e in (-1, 1):
        c = X * 350 * e + UP * 430 + FACE * 60
        w.ring(c, FACE, 96, 62, 40, 15, GOLD); w.ring(c, FACE, 50, 44, 26, 9, W.BLUE)
    w.part = "stitches"
    for k in range(9):
        y = 0.44 + 0.055 * k
        if y < 0.94:
            p, m = spot(FACE, 0.02, y, 518); w.plate(p, m, X, (12, 16, 58), RUBY)
    w.part = "moth"
    moth(w, X * -350 + UP * 440 + FACE * 170, FACE, 1.5, W.BLUE, RUBY)


def moth(w, c, o, k, t, s):
    o = W.unit(o); u = W.unit(UP - o * (o @ UP)); v = np.cross(u, o)
    w.rod([c - u * 34 * k, c + u * 26 * k], 16 * k, 15 * k, 30 * k, s, normal=o)
    for e in (-1, 1):
        for (a, L, wd) in ((0.45, 66, 40), (-0.45, 48, 36)):
            d = W.unit(v * e * math.cos(a) + u * math.sin(a))
            w.plate(c + d * L * 0.62 * k + o * 10, W.unit(o + v * e * 0.4), d, (wd * k, 7, L * k), t)
            w.plate(c + d * L * 0.72 * k + o * 18, W.unit(o + v * e * 0.4), d, (wd * 0.35 * k, 6, L * 0.3 * k), s)
        w.rod([c + u * 30 * k, c + u * 56 * k + v * e * 26 * k], 6, 6, 30, s, normal=o)


def label(w, c, o, k=1.0):
    w.part = "label"
    w.plate(c, o, UP, (30 * k, 7, 46 * k), GOLD); w.plate(c + UP * 40 * k, o, UP, (5, 5, 34 * k), W.BLUE)


def whale(w):
    """Hanging up, with nothing on."""
    a0, a1 = math.pi / 2 + 0.62, math.pi / 2 + math.tau - 0.80
    N = 46
    for i in range(N):
        t = i / (N - 1)
        a = a0 + (a1 - a0) * t
        y = 700 - 50 * t + 30 * math.sin(5 * t)
        c = on_(a, y, 560)
        f = on_(a + math.pi / 2, 0, 1); o = on_(a, 0, 1)
        R = 46 * (1 - 0.72 * max(0, t - 0.25))
        w.part = "whale's spine"
        w.ring(c, f, R * 0.62, 44, 20, 8, W.BLUE)
        w.plate(c + UP * (R + 36), f, UP, (22, 15, 64 * (1 - 0.6 * t)), W.BLUE)
        for e in (-1, 1):
            w.plate(c + o * e * (R + 28), UP, o, (22, 13, 52 * (1 - 0.6 * t)), W.BLUE)
        if 5 <= i <= 21:
            w.part = "whale's rib"
            L = math.sin(math.pi * (i - 3) / 21)
            for e in (-1, 1):
                P = [c + o * e * (R + 20 + 150 * L * math.sin(g)) - UP * 330 * L * (1 - math.cos(g)) * 0.62 for g in np.linspace(0.15, 2.0, 9)]
                P = [p for p in P if 545 < np.linalg.norm(p) < 1070]
                if len(P) > 2:
                    w.rod(P, 21, 18, 42, JADE if i % 4 == 1 else W.BLUE, normal=f)
    w.part = "whale's skull"
    c = on_(a0 - 0.03, 700, 560); f = -on_(a0 + math.pi / 2, 0, 1); o = on_(a0, 0, 1)
    ball(w, c + f * 20, 78, UP, W.BLUE, 32, 20)
    for e in (-1, 1):
        w.rod([c + f * 40 + o * 60 * e, c + f * 180 + o * 90 * e - UP * 30, c + f * 330 + o * 20 * e - UP * 40], 40, 28, 48, W.BLUE, normal=UP, taper=lambda t: 1.2 - 0.6 * t)
        w.rod([c + f * 20 + o * 90 * e - UP * 60, c + f * 180 + o * 140 * e - UP * 110, c + f * 340 + o * 16 * e - UP * 120], 30, 26, 48, JADE, normal=UP)
    w.part = "wire"
    for i in range(0, N, 5):
        a = a0 + (a1 - a0) * i / (N - 1); w.rod([on_(a, 790, 555), on_(a, 930, 500)], 7, 7, 60, GOLD, normal=on_(a, 0, 1))


def store(w):
    A0, A1 = math.pi / 2 + 0.66, math.pi / 2 + math.tau - 0.66
    w.part = "shelf"
    for q, y in enumerate((-560, -270, 20, 310)):
        r = min(880, math.sqrt(1050 ** 2 - (abs(y) + 60) ** 2))
        n = int((A1 - A0) * r / 118)
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            w.plate(on_(a, y, r), UP, on_(a + math.pi / 2, 0, 1), (190, 18, (A1 - A0) * r / n * 0.95), W.BLUE)
            if k % 4 == 0:
                w.plate(on_(a, y + 144, r - 84), on_(a, 0, 1), UP, (22, 20, 262), JADE)
    rng = 0
    for q, y in enumerate((-560, -270, 20)):
        r = min(880, math.sqrt(1050 ** 2 - (abs(y) + 60) ** 2)) - 10
        n = int((A1 - A0) * r / 236)
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            c, o, v = on_(a, y + 10, r), -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
            kind = (k * 3 + q * 2) % 5
            rng += 1
            if kind in (0, 3):                                       # under a sheet, with only its feet showing
                w.part = "dust sheet"
                H = 150 + 50 * ((k + q) % 3)
                for j in range(4):
                    t = j / 3
                    R = 92 - 52 * t ** 1.6
                    m = 11 - 2 * j
                    for g in range(m):
                        b = math.tau * (g + 0.5 * (j % 2)) / m
                        d = v * math.cos(b) + o * math.sin(b) * 0.8
                        w.plate(c + UP * (38 + (H - 40) * t) + d * R, W.unit(d + UP * (0.25 + 0.5 * t)), W.unit(UP - d * 0.5), (math.tau * R / m * 0.96, 11, (H - 40) / 3 * 0.98), W.BLUE)
                w.part = "feet"
                for e in (-1, 1):
                    w.plate(c + UP * 14 + v * 40 * e + o * 74, UP, o, (36, 24, 54), (GOLD, RUBY, JADE)[rng % 3])
                if kind == 3:
                    for e in (-1, 1):
                        w.rod([c + UP * (H + 10) + v * 24 * e, c + UP * (H + 60) + v * 40 * e], 20, 13, 32, (GOLD, RUBY, JADE)[rng % 3], normal=o)
                label(w, c + UP * 40 + v * 80 + o * 90, o)
            elif kind in (1, 4):                                     # drawers of beetles, every one with a pin
                for j in range(4):
                    pull = 50 if (j + k) % 4 == 1 else 0
                    w.part = "drawer"
                    w.plate(c + UP * (34 + 56 * j) + o * (76 + pull), o, v, (48, 16, 186), JADE if j % 2 else W.BLUE); w.plate(c + UP * (34 + 56 * j) + o * (92 + pull), o, v, (12, 14, 34), GOLD)
                w.part = "beetle"
                for aa in range(5):
                    p = c + UP * 262 + v * (aa - 2) * 38 + o * 30
                    w.plate(p, UP, o, (22, 13, 34), (RUBY, GOLD, JADE)[(aa + k) % 3]); w.plate(p + o * 25, UP, o, (13, 10, 12), W.BLUE)
            else:
                w.part = "antlers"
                p = c + UP * 60 + o * 30
                ball(w, p + UP * 30, 48, UP, RUBY, 24, 14, tall=1.3)
                for e in (-1, 1):
                    B = [p + UP * 84 + v * 20 * e, p + UP * 130 + v * 70 * e, p + UP * 200 + v * 84 * e]
                    w.rod(B, 16, 16, 34, GOLD, normal=o)
                    for z in (0.35, 0.7):
                        s = B[0] + (B[2] - B[0]) * z + v * e * 22; w.rod([s, s + UP * 40 + v * 46 * e], 12, 12, 30, GOLD, normal=o)
                label(w, p + o * 60 - UP * 10, o)


def odd(w):
    w.part = "giraffe"                                               # because of the look on its face
    c = np.array([560.0, -640.0, 520.0]); f = W.unit(np.array([-0.55, 0, 0.5]))
    P = [c, c + UP * 130 + f * 10, c + UP * 280 + f * 40, c + UP * 430 + f * 60]
    for i in range(12):
        t = i / 11
        p = c + UP * 430 * t + f * 60 * t * t
        w.ring(p, W.unit(UP + f * 0.25 * t), 62 - 28 * t, 36, 16, int(12 - 4 * t), GOLD if i % 2 else W.BLUE)
    h = P[-1] + UP * 30
    w.rod([h - f * 20, h + f * 50, h + f * 110 - UP * 24], 52, 46, 40, GOLD, normal=UP, taper=lambda t: 1.1 - 0.35 * t)
    s = np.cross(UP, f)
    for e in (-1, 1):
        w.rod([h + UP * 26 + s * 16 * e, h + UP * 70 + s * 20 * e], 11, 11, 30, RUBY, normal=f); w.rod([h + s * 30 * e, h + s * 74 * e + UP * 14], 24, 11, 32, GOLD, normal=UP); w.plate(h + f * 40 + s * 28 * e + UP * 12, s * e, UP, (16, 12, 16), JADE)
    label(w, c + f * 90 + UP * 60, f, 1.4)
    w.part = "dodo"
    c = np.array([-520.0, -600.0, 540.0]); f = W.unit(np.array([0.6, 0, 0.6])); s = np.cross(UP, f)
    ball(w, c, 104, UP, W.BLUE, 44, 20); ball(w, c + f * 90 + UP * 120, 54, UP, W.BLUE, 24, 15)
    w.rod([c + f * 134 + UP * 122, c + f * 190 + UP * 112, c + f * 214 + UP * 72], 38, 32, 36, GOLD, normal=s, taper=lambda t: 1.2 - 0.5 * t)
    for e in (-1, 1):
        w.plate(c + f * 116 + UP * 140 + s * 44 * e, W.unit(s * e + f * 0.4), UP, (18, 13, 18), RUBY); w.rod([c - UP * 100 + s * 40 * e, c - UP * 170 + s * 44 * e], 18, 18, 34, GOLD, normal=f); w.plate(c - UP * 184 + s * 44 * e + f * 20, UP, f, (44, 14, 66), GOLD)
        w.plate(c + s * 104 * e + UP * 10, s * e, f, (52, 13, 74), JADE)
    for j in (-1, 0, 1):
        w.rod([c - f * 100 + UP * 40, c - f * 140 + UP * 100 + s * 30 * j, c - f * 120 + UP * 140 + s * 46 * j], 22, 11, 36, JADE, normal=f)
    label(w, c - UP * 120 + f * 70, f, 1.4)
    w.part = "moth"
    for i in range(9):
        a = 1.9 + 0.62 * i
        c = on_(a, -330 + 140 * (i % 6), 640)
        if abs(c[0] - 560) < 200 and abs(c[2] - 480) < 200 or np.linalg.norm(c) < 580:
            continue
        w.part = "moth"
        moth(w, c, W.unit(np.array([math.sin(2 * i), 0.4, math.cos(2 * i)])), 0.9, W.BLUE, (RUBY, GOLD)[i % 2])


def build(w):
    bear(w)
    odd(w)
    whale(w)
    store(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bear", "muzzle", "glass eye", "ear", "stitches", "moth", "whale's spine", "whale's rib", "whale's skull", "wire", "shelf", "dust sheet", "feet", "drawer", "beetle", "antlers", "label", "giraffe", "dodo")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Dinohall", "membrane": "Nolongertired", "cytoplasm": ("Fairground", "layers"), "sky": "Silentrunning"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Longhorn", "element": "Space", "count": 4},
]
HIVES = []
