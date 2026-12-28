"""A printer's shop, on the night before the paper comes out."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, seen, turned, line

KEY = "runoutofthatletter"
SEED = 5123
NAME = "W Hav Run Out of That On"
DESCRIPTION = "All of the letters are made of metal, and they are back to front, and they live in little trays. You get so that you can read like that. Mr. Potts can only read like that, and he has to have a mirror for the menu. It was going very well. Then the mayor did something with a goose. It has to go on the front, and it has to be big, and there are a great many of a certain letter in it. They have used all of them. They have looked on the floor, and down the side of the press, and in the boy. They have used a three the wrong way round. They have asked if it could have been a swan. The press goes up and down all night, like an iron horse that is trying to sit, and the wet sheets hang up on strings, and the cat has walked across the mayor. It is ten to four. The core is the last one. It was at the back of the tray. It has been in every single word that anybody ever shouted, and it is worn quite smooth, and it had thought that it would have a night off. They have all turned round, very slowly, and they are looking at it."
ORIGIN = {
    "maker": "six hundred years of picking them up one at a time",
    "today": "if you find one under your shoe then bring it here",
    "needs": "walls made of rows of metal letters standing up in wooden trays, every letter back to front, big ones and small ones, some trays with gaps in them, a tall black iron press with a big wheel, a lever and an eagle on top, long sheets of paper hung on strings like washing with a picture of a goose on the front, ink rollers, a boy black to the elbows, a man with a green shade over his eyes holding tweezers, a cat with inky feet and a line of paw prints across a page, a clock, a bucket of spilled letters, and in the middle an enormous round metal letter e with a tired face in the hole of it",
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


FONT = {"A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110", "C": "01111 10000 10000 10000 10000 10000 01111", "D": "11110 10001 10001 10001 10001 10001 11110",
        "F": "11111 10000 10000 11110 10000 10000 10000", "G": "01111 10000 10000 10011 10001 10001 01111", "H": "10001 10001 10001 11111 10001 10001 10001", "J": "00111 00010 00010 00010 00010 10010 01100",
        "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111", "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 10101 10101 10011 10001 10001",
        "P": "11110 10001 10001 11110 10000 10000 10000", "R": "11110 10001 10001 11110 10100 10010 10001", "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
        "Y": "10001 10001 01010 00100 00100 00100 00100", "Z": "11111 00001 00010 00100 01000 10000 11111", "Q": "01110 10001 10001 10001 10101 10010 01101", "3": "11110 00001 00001 01110 00001 00001 11110"}


def letter(w, c, o, s, u, L, ch, t):
    """Bars, so that an upright is one prism and not seven. s runs the wrong way, because they are all back to front."""
    G = FONT[ch].split(); a = L / 7
    used = set()
    for i in range(5):                                               # uprights first
        j = 0
        while j < 7:
            k = j
            while k < 7 and G[k][i] == "1":
                k += 1
            if k - j >= 3:
                w.plate(c + s * (i - 2) * a + u * (3 - (j + k - 1) / 2) * a, o, u, (a * 0.88, 22, a * (k - j) * 0.94), t); used |= {(i, r_) for r_ in range(j, k)}
            j = max(k, j + 1)
    for j in range(7):
        i = 0
        while i < 5:
            k = i
            while k < 5 and G[j][k] == "1" and (k, j) not in used:
                k += 1
            if k > i:
                w.plate(c + s * ((i + k - 1) / 2 - 2) * a + u * (3 - j) * a, o, s, (a * 0.88, 22, a * (k - i) * 0.90), t)
            i = max(k, i + 1)


def last_one(w):
    """It had thought that it would have a night off."""
    w.part = "the last one"
    coat(w, lambda x, y, d: (None if d @ FACE > 0 and any(math.hypot(x - 0.27 * e, y - 0.27) < 0.10 for e in (-1, 1)) else W.BLUE), 1200, 490)
    w.part = "letter e"
    n = 40
    for q in range(3):
        R = (590, 530, 470)[q]
        for k in range(n):
            g = math.tau * (k + 0.5) / n
            if -0.80 < (g - math.tau if g > math.pi else g) < -0.10:
                continue                                             # the gap in it
            d = -X * math.cos(g) + UP * math.sin(g)
            w.plate(d * R + FACE * (160 + 40 * q), W.unit(FACE + d * (0.5 - 0.3 * q)), np.cross(FACE, d), (56, 60, math.tau * R / n * 0.93), GOLD)
    for q in range(2):
        w.rod([np.array([x, -14.0 - 54 * q, math.sqrt(max(0, 600 ** 2 - x * x)) * 1.0]) for x in np.linspace(-520, 440, 17)], 50, 56, 60, GOLD, normal=Z)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.27 * e, 0.27, [(60, 24, JADE), (34, 26, W.BLUE)], 516)
        w.rod([spot(FACE, 0.27 * e + 0.14 * (t - 0.5) * 2, 0.36 + 0.02 * e * (t - 0.5), 534)[0] for t in np.linspace(0, 1, 5)], 36, 30, 34, RUBY, normal=FACE)
    w.part = "mouth"
    w.rod([spot(FACE, 0.40 * (t - 0.5), -0.40 - 0.05 * math.sin(2 * math.pi * t), 524)[0] for t in np.linspace(0, 1, 9)], 30, 28, 34, RUBY, normal=FACE)


def trays(w):
    A0, A1 = math.pi / 2 + 0.60, math.pi / 2 + math.tau - 0.60
    AB = "GQSBTRHFMKPNADYCLJZ3"; m = 0
    for q, (y, L) in enumerate(((-500, 190), (-250, 150), (-20, 190), (230, 150), (460, 180), (680, 130))):
        R = min(905, math.sqrt(1070 ** 2 - (abs(y) + L / 2) ** 2))
        n = int((A1 - A0) * R / (L * 0.92))
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n; o, s = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1); m += 1
            c = on_(a, y, R)
            w.part = "tray"
            w.plate(c - o * 30, o, s, (L * 1.06, 13, (A1 - A0) * R / n * 0.94), W.BLUE)
            if (m * 7) % 17 == 0:
                continue                                             # that was one of those
            w.part = "letter"
            # seen from the middle, s runs to the reader's left: back to front means running the letter along -s twice
            letter(w, c, o, s, UP, L * 0.94, AB[(m * 7 + q) % len(AB)], (RUBY, JADE, GOLD, JADE, RUBY)[(m * 3 + q) % 5])
        w.part = "edge of the tray"
        w.rod([on_(a, y - L / 2 - 16, R - 14) for a in np.linspace(A0, A1, 46)], 18, 50, 116, W.BLUE, normal=UP)


GOOSE = ["...###......", "..#####.....", "####.##.....", "...###......", "...###......", "...###....#.", "...########.", "...########.", "....######..", ".....#.#....", "....##.##..."]


def shop(w):
    w.part = "wet sheet"
    for i, (x, y, z) in enumerate(((-430.0, 560.0, 560.0), (430.0, 560.0, 560.0), (0.0, 720.0, 560.0))):
        c = np.array([x, y, z]); o = W.unit(np.array([-x * 0.4, -y * 0.35, -z])); s = W.unit(np.cross(UP, o)); u = np.cross(o, s)
        for j in range(3):
            for k in range(4):
                w.plate(c + s * (j - 1) * 84 + u * (1.5 - k) * 84 + o * 8 * math.sin(j + k), o, u, (81, 7, 81), W.BLUE)
        w.part = "goose on the front"
        for r_, row in enumerate(GOOSE):
            k = 0
            while k < 12:
                e = k
                while e < 12 and row[e] == "#":
                    e += 1
                if e > k:
                    w.plate(c + o * 24 + s * ((k + e - 1) / 2 - 5.5) * 17 + u * (60 - 17 * r_), o, s, (16, 11, 17 * (e - k) * 0.96), (RUBY, JADE, RUBY)[i])
                k = max(e, k + 1)
        for j in range(3):
            w.plate(c + o * 20 + u * (130 - 24 * j), o, s, (12, 9, 210 - 50 * (j == 2)), GOLD)
        w.part = "wet sheet"
    w.part = "string"
    w.rod([np.array([x, 735 + 90 * math.cos(x / 420) - 90, 575.0]) for x in np.linspace(-600, 600, 18)], 7, 7, 64, GOLD, normal=UP)
    w.part = "iron press"
    c = np.array([600.0, -430.0, 430.0]); f = W.unit(np.array([-0.62, 0, 0.62])); s = np.cross(UP, f)
    for e in (-1, 1):
        w.rod([c + s * 130 * e - UP * 210, c + s * 130 * e + UP * 230], 56, 56, 74, RUBY, normal=f)
    w.rod([c - s * 160 + UP * 250, c + s * 160 + UP * 250], 60, 62, 64, RUBY, normal=UP); w.plate(c - UP * 60, UP, s, (190, 34, 210), JADE); w.plate(c + UP * 50, UP, s, (170, 40, 180), W.BLUE)
    w.rod([c + UP * 74, c + UP * 214], 50, 50, 46, GOLD, normal=f); w.rod([c + UP * 130 + f * 30, c + UP * 140 + f * 150 + s * 60, c + UP * 130 + f * 210 + s * 80], 17, 17, 56, GOLD, normal=UP)
    w.ring(c + s * 190 - UP * 30, s, 92, 22, 19, 20, JADE)
    for j in range(3):
        g = math.pi * j / 3; d = f * math.cos(g) + UP * math.sin(g); w.rod([c + s * 190 - UP * 30 - d * 82, c + s * 190 - UP * 30 + d * 82], 11, 11, 80, JADE, normal=s)
    w.part = "iron eagle"
    b = c + UP * 320; w.rod([b - UP * 30, b + UP * 30], 40, 36, 30, GOLD, normal=f); w.plate(b + UP * 58 + f * 12, f, UP, (24, 34, 22), GOLD)
    for e in (-1, 1):
        w.rod([b + s * 20 * e + UP * 10, b + s * 74 * e + UP * 50, b + s * 120 * e + UP * 20], 50, 12, 46, GOLD, normal=f, taper=lambda t: 1.2 - 0.6 * t)
    w.part = "mr. potts"
    c = np.array([-560.0, -650.0, 500.0]); f = W.unit(np.array([0.8, 0, 0.5])); s = np.cross(UP, f)
    person(w, c, UP, f, GOLD, legs=W.BLUE, k=1.65, arms=((1.5, 0.2), (0.8, 0.3))); w.plate(c + UP * 228 + f * 44, W.unit(UP + f * 0.3), s, (54, 9, 78), JADE)
    for e in (-1, 1):
        w.rod([c + UP * 176 + f * 120 + s * (60 + 8 * e), c + UP * 184 + f * 190 + s * 60], 9, 9, 40, W.BLUE, normal=UP)
    w.part = "boy, black to the elbows"
    c = np.array([-250.0, -800.0, 560.0]); f = W.unit(np.array([0.3, 0, 1.0])); person(w, c, UP, f, JADE, legs=RUBY, k=1.2, arms=((2.2, 0.6), (2.2, 0.6)))
    w.part = "spilled letters"
    b = np.array([210.0, -800.0, 560.0]); ax = W.unit(X + UP * 0.2)
    for q in range(3):
        w.ring(b + ax * (-40 + 38 * q) * -1, ax, 50 + 7 * q, 36, 13, 13, W.BLUE)
    for i, ch in enumerate("TNSRY"):
        a = 1.3 * i; p = np.array([40.0 - 42 * i if False else -20.0 + 60 * math.cos(a), -840.0 + 20 * math.sin(a), 600.0 + 50 * math.sin(2 * a)]) - X * 34 * (i - 2); nn = W.unit(UP + Z * 0.9 + X * 0.3 * math.sin(a)); s_ = W.unit(np.cross(UP + X * 0.4 * math.cos(a), nn)); letter(w, p, nn, s_, np.cross(nn, s_), 74, ch, (GOLD, RUBY, JADE)[i % 3])
    w.part = "cat who walked across the mayor"
    c = np.array([430.0, 360.0, 640.0]); w.rod([c - X * 70, c + X * 40], 52, 46, 36, JADE, normal=UP); ball(w, c + X * 72 + UP * 34, 34, UP, JADE, 18, 12)
    for e in (-1, 1):
        w.plate(c + X * 72 + UP * 72 + Z * 18 * e, X, UP, (18, 9, 26), JADE)
        for x in (-56, 30):
            w.rod([c + X * x + Z * 18 * e - UP * 26, c + X * x + Z * 18 * e - UP * 74], 15, 15, 24, W.BLUE, normal=X)
    w.rod([c - X * 78 + UP * 10, c - X * 120 + UP * 60, c - X * 110 + UP * 120], 15, 15, 36, JADE, normal=Z)


def build(w):
    last_one(w)
    shop(w)
    trays(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "the last one", "letter e", "eye", "mouth", "tray", "letter", "edge of the tray", "wet sheet", "goose on the front", "string", "iron press", "iron eagle", "mr. potts", "boy, black to the elbows", "spilled letters", "cat who walked across the mayor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Books", "membrane": "Circuit", "cytoplasm": ("Reading", "streams"), "sky": "Knewhewouldcome"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Silverfish", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Flittermouse", "element": "Space", "count": 4},
]
HIVES = []
