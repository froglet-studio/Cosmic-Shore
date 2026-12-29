"""The house where the fog horn lives, on a rock, on the ninth day of fog."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "inthemiddleofa"
SEED = 4889
NAME = "You Get Used to Stopping in the Middle of a"
DESCRIPTION = "It goes every ninety seconds. You can feel it coming, there is a sort of breath first, and all of the cups turn round on their hooks. So you stop. You could be in the middle of a. Then it goes. It goes through the wall, and through your dinner, and out across eleven miles of sea, and somebody in a small boat says oh, there it is. Then it is finished and you go on with what you were saying. Sentence, says Arthur. They have been here for three weeks. They have got so used to it that Arthur stops for the horn when he is at home. He stops in the bank. He stopped at his own wedding, after I. The sheep outside have been given ear muffs, and it was kindly meant. The gulls get up, all of them, every time, and are furious, and sit down again. The core is the horn. It only knows the one word. It does not know what it means. But it has noticed that when it says it, everybody comes home."
ORIGIN = {
    "maker": "some fog and some rocks",
    "today": "if you cannot see it then listen",
    "needs": "a round room on a rock with a huge open horn facing the way in and rings of sound going out from it across the walls, two keepers at a table with cards in the air and their mouths open, big engines with flywheels and belts, tall air tanks with rivets, cups swinging on hooks, a stove, a clock, bunks, waves coming up outside, gulls all taking off at once, four sheep in ear muffs, a small boat with one man in it standing up to listen, banks of fog, and in the middle the round mouth of the horn",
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


def horn(w):
    """It only knows the one word."""
    w.part = "bell"                                                  # rings going in, down its throat
    a, b = W.tangent_pair(FACE)
    for i in range(15):
        r = 0.10 + 0.105 * i
        n = max(6, int(math.tau * math.sin(r) * 494 / 52))
        t = (GOLD, W.BLUE, RUBY, W.BLUE)[i % 4] if i < 11 else W.BLUE
        for k in range(n):
            g = math.tau * (k + 0.5 * (i % 2)) / n
            o = a * math.cos(g) + b * math.sin(g)
            d = W.unit(FACE * math.cos(r) + o * math.sin(r))
            w.plate(d * 494, W.unit(d - FACE * 0.25), np.cross(FACE, o), (47, 14, 49), t)
    w.part = "lip"
    for r, t in ((1.24, GOLD), (1.40, JADE)):
        n = int(math.tau * math.sin(r) * 536 / 64)
        for k in range(n):
            g = math.tau * k / n
            o = a * math.cos(g) + b * math.sin(g)
            d = W.unit(FACE * math.cos(r) + o * math.sin(r))
            w.plate(d * 536, d, np.cross(FACE, o), (74, 40, 60), t)
    w.part = "pipe"
    for i in range(14):
        r = 1.60 + 0.105 * i
        n = max(6, int(math.tau * math.sin(r) * 494 / 56))
        for k in range(n):
            g = math.tau * (k + 0.5 * (i % 2)) / n
            o = a * math.cos(g) + b * math.sin(g)
            d = W.unit(FACE * math.cos(r) + o * math.sin(r))
            w.plate(d * 494, d, np.cross(FACE, o), (47, 14, 52), JADE if i % 5 == 2 else W.BLUE)


def word(w):
    """It goes through the wall, and through your dinner."""
    w.part = "sound"
    for i, (r, R) in enumerate(((0.86, 1000), (1.08, 1030), (1.30, 1050), (1.54, 1060), (1.80, 1060), (2.08, 1050), (2.38, 1030), (2.70, 1010))):
        n = int(math.tau * math.sin(r) * R / 82)
        a, b = W.tangent_pair(Z)
        for k in range(n):
            g = math.tau * k / n
            o = a * math.cos(g) + b * math.sin(g)
            d = W.unit(Z * math.cos(r) + o * math.sin(r))
            if d[1] < -0.36:
                continue
            q = R + 13 * math.sin(16 * g)
            w.plate(d * q, d, np.cross(Z, o), (44, 15, 76), (GOLD, RUBY)[i % 2] if i % 2 == 0 or k % 2 else W.BLUE)


def keepers(w):
    w.part = "table"
    c = np.array([-470.0, -590.0, 590.0])
    for i in range(-2, 3):
        w.plate(c + X * 54 * i, UP, Z, (51, 16, 190), RUBY if i % 2 else JADE)
    for e in (-1, 1):
        w.rod([c + X * 90 * e - UP * 14, c + X * 90 * e - UP * 130], 26, 26, 54, RUBY, normal=Z)
    w.part = "keeper"
    for e, t, f in ((-1, GOLD, 1), (1, JADE, -1)):
        q = c + X * 190 * e - UP * 130
        g = W.unit(X * f + Z * 0.35)
        person(w, q, UP, g, t, legs=RUBY, k=2.3, arms=((1.2, 0.5), (1.0, 1.2)))
        w.plate(q + UP * 188 + g * 27, g, UP, (15, 10, 21), W.BLUE)  # stopped in the middle of a
        w.ring(q + UP * 214, UP, 26, 17, 8, 9, W.BLUE)
    w.part = "card"
    for i in range(7):
        w.plate(c + np.array([-90.0 + 30 * i, 50 + 34 * math.sin(2.1 * i), 30 * math.cos(3 * i)]), W.unit(np.array([0.5 * math.sin(i), 0.4, 1])), UP, (32, 6, 46), W.BLUE if i % 2 else RUBY)
    w.part = "cup"
    for i in range(13):
        a = 2.35 + 0.125 * i
        q = on_(a, 330, 880)
        lean = on_(a + math.pi / 2, 0.0, 0.6 * (-1) ** i)
        up = W.unit(UP + lean)
        for y, R in ((0, 24), (22, 30)):
            w.ring(q - up * (60 - y), up, R, 20, 8, 9, (GOLD, JADE, RUBY)[i % 3])
        w.rod([q - up * 24, q], 6, 6, 22, W.BLUE, normal=on_(a, 0, 1))
        w.plate(on_(a, 348, 900), UP, on_(a + math.pi / 2, 0, 1), (90, 18, 106), RUBY)


def engines(w):
    w.part = "tank"
    for a in (0.32, -0.02, 3.42):
        for q in range(9):
            y = -470 + 72 * q
            R = 118 if q not in (0, 8) else 88
            w.ring(on_(a, y, 890), UP, R, 66, 17, 17, JADE if q % 4 == 0 else W.BLUE)
    w.part = "rivet"
    for a in (0.32, -0.02, 3.42):
        for q in (2, 6):
            for k in range(12):
                g = math.tau * k / 12
                w.plate(on_(a, -470 + 72 * q, 890) + on_(g, 0, 134), on_(g, 0, 1), UP, (15, 13, 15), GOLD)
    w.part = "wheel"
    for a, R in ((-0.62, 172), (-1.35, 200), (-2.20, 172)):
        c = on_(a, -330, 830)
        ax = on_(a, 0, 1)
        g = on_(a + math.pi / 2, 0, 1)
        w.ring(c, ax, R, 48, 30, int(math.tau * R / 54), RUBY)
        for k in range(6):
            o = UP * math.cos(math.tau * k / 6 + a) + g * math.sin(math.tau * k / 6 + a)
            w.rod([c + o * 40, c + o * (R - 18)], 30, 22, 56, GOLD, normal=ax)
        ball(w, c, 38, UP, JADE, 24, 10)
        for q in range(3):
            w.plate(c + ax * 110 + UP * (-120 + 86 * q), ax, UP, (170 - 26 * q, 60, 82), W.BLUE if q != 1 else JADE)


def outside(w):
    w.part = "gull"                                                  # and are furious
    for i in range(24):
        a = 2.4 + 0.24 * i
        d = at(0.80 + 0.16 * math.sin(2.7 * i), a)
        if d @ Z > 0.76:
            continue
        s = W.unit(np.cross(UP, d))
        v = np.cross(d, s)
        c = d * 900
        w.rod([c - s * 30, c + s * 34], 20, 17, 30, W.BLUE, normal=v)
        w.plate(c + s * 48, s, v, (11, 13, 11), GOLD)
        for e in (-1, 1):
            w.rod([c + d * 10 * e, c + d * 58 * e + v * 44, c + d * 104 * e + v * 26], 28, 6, 50, W.BLUE if i % 3 else JADE, normal=v, taper=lambda t: 1.1 - 0.5 * t)
    w.part = "sheep"                                                 # it was kindly meant
    for i, a in enumerate((1.02, 0.74, 2.42, 2.72)):
        p, f, u, s = loose(on_(a, -700, 760), UP, W.unit(on_(a + math.pi / 2, 0, 1 if i % 2 else -1) - on_(a, 0, 0.7)))
        ball(w, p(0, 62), 64, u, W.BLUE, 25, 22, tall=0.85)
        ball(w, p(66, 92), 31, u, RUBY, 18, 8)
        for e in (-1, 1):
            w.ring(p(62, 96, 38 * e), s, 21, 15, 12, 9, GOLD)
            for x in (-32, 34):
                w.rod([p(x, 16, 26 * e), p(x, -26, 26 * e)], 14, 14, 26, RUBY, normal=f)
        w.rod([p(62, 116, -38), p(62, 138, 0), p(62, 116, 38)], 11, 11, 30, GOLD, normal=f)
    w.part = "boat"
    p, f, u, s = loose(np.array([250.0, -800.0, 640.0]), W.unit(np.array([0.12, 0.95, 0.2])), W.unit(np.array([0.9, 0, -0.2])))
    for q in range(3):
        for e in (-1, 1):
            w.rod([p(-120, 18 * q, 6 * e), p(-60, 18 * q, (34 + 8 * q) * e), p(40, 18 * q, (38 + 8 * q) * e), p(128, 26 * q + 8, 6 * e)], 18, 10, 48, GOLD if q == 2 else RUBY, normal=s)
    person(w, p(-10, 10), u, -f, JADE, k=1.5, arms=((0.2, 1.2), (0.9, 0.2)))
    w.part = "wave"
    for i in range(3):
        R, y = 1000 - 90 * i, -470 - 110 * i
        for k in range(64):
            a = math.tau * k / 64
            h = 52 * abs(math.sin(4.5 * a + i)) ** 1.5
            c = on_(a, y + h, R)
            if np.linalg.norm(c) < 1130 and math.sin(a) < 0.86:
                w.plate(c, W.unit(UP + on_(a, 0, 0.5)), on_(a + math.pi / 2, 0, 1), (90, 18, math.tau * R / 64 * 0.92), JADE if h > 34 else W.BLUE)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, lo=-1.38, hi=-0.60, base=1146, tall=92, wide=94, bump=lambda d: 20 + 20 * math.sin(9 * d[0] + 8 * d[2]))
    w.part = "fog"
    for i in range(26):
        d = at(-0.16 + 0.42 * (i % 4), 0.4 + 2.399 * i)
        if d @ Z > 0.80:
            continue
        s = W.unit(np.cross(UP, d))
        for q in range(3):
            c = d * 1105 + UP * 36 * (q - 1)
            L = 150 - 34 * abs(q - 1)
            w.rod([c - s * L + s * 40 * (q - 1), c + s * L + s * 40 * (q - 1)], 27, 14, 80, W.BLUE, normal=d)


def build(w):
    horn(w)
    keepers(w)
    engines(w)
    outside(w)
    word(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bell", "lip", "pipe", "sound", "table", "keeper", "card", "cup", "tank", "rivet", "wheel", "gull", "sheep", "boat", "wave", "rock", "fog")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lightkeepers", "membrane": "Buoys", "cytoplasm": ("Ring", "rays"), "sky": "Notfinished"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Isopod", "element": "Time", "count": 2},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Lacewing", "element": "Space", "count": 4},
]
HIVES = []
