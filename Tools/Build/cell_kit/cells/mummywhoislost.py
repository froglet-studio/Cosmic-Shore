"""The middle of an enormous shop, five floors of it, on the last Saturday before Christmas."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "mummywhoislost"
SEED = 5107
NAME = "It Is Mummy Who Is Lost"
DESCRIPTION = "You come in by the gloves. After that there is no way of telling. There is a floor that is only hats. There is a floor with forty beds on it, all made, and a man asleep in one, and nobody likes to say. The stairs go up by themselves, and the other stairs go down by themselves, and a lady has been standing on one of them since lunch with a lamp, trying to get to Refunds. There is a brass band. There is a smell of scent and wet coat. There is a voice in the ceiling. Would the mother of a small boy in a red hat please come to the front desk. The core is the small boy. He is four. He has had a biscuit, and a go in the lift, and a policeman's helmet on, and he is being very patient with everybody. They keep on asking him if he is lost. He is not lost. He is here. He has been here the whole time. He was by the gloves, and he was holding her hand, and he looked round, and it was the hand of a dummy. It is Mummy who is lost. He hopes that somebody is looking after her. She does not like the dark."
ORIGIN = {
    "maker": "somebody very small who was standing next to the gloves",
    "today": "if you are here then you are not lost",
    "needs": "a tall round hall going up through five floors with a balcony round each of them, thin gold railings, people leaning over, moving stairs crossing from floor to floor, pillars with lights up them, counters with gloves standing up like hands, rows of hats on stands, lamps, beds, parcels with ribbon in heaps, swags of greenery with big glass balls hanging from one side to the other, a glass lift, a dome of coloured glass at the top, a brass band, dummies in coats, and in the middle a small boy's round face with a red woolly hat with a bobble, biscuit round his mouth and a label on a string",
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


def small_boy(w):
    """He is not lost. He is here."""
    w.part = "small boy"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.32 * e, y - 0.04) < 0.15 for e in (-1, 1)):
                return None
            if any(math.hypot(x - 0.56 * e, y + 0.26) < 0.17 for e in (-1, 1)):
                return RUBY
            if abs(math.hypot(x / 1.3, y + 0.46) - 0.19) < 0.05 and int(math.atan2(y + 0.46, x) * 5) % 2:
                return GOLD                                          # he has had a biscuit
        return W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.32 * e, 0.04, [(84, 24, JADE), (54, 26, JADE), (28, 24, W.BLUE)], 512)
        p, m = spot(FACE, 0.32 * e - 0.05, 0.10, 535); w.plate(p, m, UP, (28, 18, 28), W.BLUE)
        w.rod([spot(FACE, 0.32 * e + (t - 0.5) * 0.28, 0.30 + 0.05 * math.sin(math.pi * t), 520)[0] for t in np.linspace(0, 1, 5)], 24, 26, 32, JADE, normal=FACE)
    w.part = "nose"
    ball(w, spot(FACE, 0, -0.16, 525)[0], 40, UP, RUBY, 20, 15)
    w.part = "mouth"
    w.rod([spot(FACE, 0.28 * (t - 0.5), -0.44 - 0.03 * math.sin(math.pi * t), 520)[0] for t in np.linspace(0, 1, 6)], 30, 28, 30, RUBY, normal=FACE)
    w.part = "woolly hat"
    for q in range(7):
        th = 0.11 + 0.135 * q
        R = 548 if q < 5 else 566
        n = max(5, int(math.tau * R * math.sin(th) / 62))
        for k in range(n):
            a = math.tau * k / n
            d = np.array([math.sin(th) * math.cos(a), math.cos(th), math.sin(th) * math.sin(a)])
            if d[1] < 0.52:
                continue
            w.plate(d * R, d, np.cross(d, UP), (70, 28, math.tau * R * math.sin(th) / n * 0.84), RUBY if q < 5 else GOLD)
    ball(w, UP * 640, 88, UP, GOLD, 40, 22)
    w.part = "label"
    c = np.array([150.0, -590.0, 330.0])
    w.rod([spot(FACE, 0.10, -0.90, 505)[0], c + UP * 50], 8, 8, 30, W.BLUE, normal=FACE); w.plate(c, W.unit(FACE + UP * 0.2), X, (84, 10, 150), GOLD)
    for j in range(3):
        w.plate(c + UP * (24 - 24 * j) + FACE * 12, W.unit(FACE + UP * 0.2), X, (8, 8, 110 - 24 * j), JADE)


FL = (-560, -290, -20, 250, 520)


def rr(y):
    return min(900, math.sqrt(1080 ** 2 - (abs(y) + 60) ** 2))


def floors(w):
    A0, A1 = math.pi / 2 + 0.62, math.pi / 2 + math.tau - 0.62
    for q, y in enumerate(FL):
        R = rr(y)
        n = int((A1 - A0) * R / 92)
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            v = on_(a + math.pi / 2, 0, 1)
            L = (A1 - A0) * R / n * 0.95
            w.part = "balcony"
            w.plate(on_(a, y, R - 30), UP, v, (190, 24, L), W.BLUE); w.plate(on_(a, y - 6, R - 134), on_(a, 0, 1), v, (46, 15, L), RUBY if k % 2 else W.BLUE)
            w.part = "railing"
            w.plate(on_(a, y + 92, R - 126), on_(a, 0, 1), v, (15, 17, L), GOLD)
            for j in (-1, 1):
                w.plate(on_(a + 0.25 * j * 92 / R, y + 50, R - 126), on_(a, 0, 1), UP, (9, 9, 66), GOLD)
            w.part = "wall"
            for j in range(2):
                if math.hypot(R + 62, abs(y + 60 + 120 * j) + 50) < 1125:
                    w.plate(on_(a, y + 76 + 122 * j, R + 62), on_(a, 0, 1), UP, (L * 1.06, 13, 114), W.BLUE)
    w.part = "pillar"
    for i in range(7):
        a = A0 + 0.10 + (A1 - A0 - 0.20) * i / 6
        for y in range(-600, 760, 62):
            r = rr(max(FL[0], min(FL[-1], y))) - 150
            if math.hypot(r, y) < 1060:
                w.ring(on_(a, y, r), UP, 34, 57, 15, 8, JADE if (y // 62) % 3 == 0 else W.BLUE)
    w.part = "goods"
    i = 0
    for q, y in enumerate(FL):
        R = rr(y) - 40
        n = int((A1 - A0) * R / 128)
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            i += 1
            c, o, v = on_(a, y + 14, R), -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
            t = (RUBY, JADE, GOLD)[i % 3]
            if q == 0:                                               # parcels
                for j in range(1 + i % 3):
                    w.plate(c + UP * (34 + 62 * j) + v * 9 * j, o, UP, (84 - 14 * j, 74 - 10 * j, 56), t if j % 2 == 0 else W.BLUE); w.plate(c + UP * (34 + 62 * j) + v * 9 * j + o * (40 - 5 * j), o, UP, (13, 8, 57), GOLD if t != GOLD else RUBY)
            elif q == 1:                                             # gloves, standing up like hands
                w.plate(c + UP * 34, o, v, (66, 60, 116), W.BLUE)
                w.plate(c + UP * 100, o, UP, (42, 15, 56), t)
                for j in range(4):
                    w.plate(c + UP * (148 + 7 * (1 - abs(j - 1.5))) + v * (j - 1.5) * 13, o, UP, (10, 13, 42), t)
                w.plate(c + UP * 110 + v * 32, o, W.unit(UP + v * 0.8), (12, 13, 38), t)
            elif q == 2:                                             # a floor that is only hats
                w.rod([c, c + UP * 90], 13, 13, 44, W.BLUE, normal=o); w.ring(c + UP * 98, UP, 50, 11, 26, 11, t); w.ring(c + UP * 122, UP, 27, 38, 17, 8, t)
            elif q == 3:                                             # and lamps
                w.rod([c, c + UP * 100], 12, 12, 48, W.BLUE, normal=o)
                for j in range(2):
                    w.ring(c + UP * (146 - 34 * j), UP, 28 + 20 * j, 33, 11, 8 + 2 * j, GOLD if i % 2 else t)
            else:
                if k % 2:                                            # the beds
                    w.plate(c + UP * 30, UP, o, (96, 34, 130), t); w.plate(c + UP * 56 - o * 40, UP, v, (40, 20, 74), W.BLUE); w.plate(c + UP * 60 - o * 72, o, v, (92, 14, 100), GOLD)


def going_up(w):
    """The stairs go up by themselves."""
    w.part = "moving stairs"
    for (a0, a1, q) in ((2.30, 3.10, 0), (3.90, 3.10, 1), (4.05, 4.90, 2), (7.05, 6.25, 0), (5.45, 6.25, 1), (5.30, 4.55, 0), (6.35, 7.0, 2)):
        y0, y1 = FL[q], FL[q + 1]
        r = 672
        n = 13
        for k in range(n):
            t = (k + 0.5) / n
            a = a0 + (a1 - a0) * t
            y = y0 + (y1 - y0) * t
            c = on_(a, y + 10, r)
            if np.linalg.norm(c) < 600:
                continue
            v = on_(a + math.pi / 2, 0, 1)
            w.plate(c, UP, v, (84, 22, abs(a1 - a0) * r / n * 0.86), JADE if k % 2 else W.BLUE)
            for e in (-1, 1):
                w.plate(c + on_(a, 60, 50 * e), on_(a, 0, 1), W.unit(on_(a1 + math.pi / 2, 0, 1 if a1 > a0 else -1) * abs(a1 - a0) * r + UP * (y1 - y0)), (26, 11, math.hypot(abs(a1 - a0) * r, y1 - y0) / n * 0.95), RUBY)
            if k % 5 == 2:
                w.part = "shopper"
                f = v * (1 if a1 > a0 else -1); person(w, c + UP * 12, UP, f, (GOLD, RUBY, JADE)[(k + q) % 3], k=0.92, arms=((0.6, 0.4), (0.3, 0.3)))
                w.part = "moving stairs"
    w.part = "greenery"
    for i in range(8):
        a, b = math.tau * i / 8 + 0.2, math.tau * (i + 3) / 8 + 0.2
        A, B = on_(a, 740, 640), on_(b, 740, 640)
        P = []
        for t in np.linspace(0, 1, 19):
            p = A + (B - A) * t - UP * 120 * math.sin(math.pi * t)
            P.append(p)
        w.part = "greenery"
        w.rod(P, 38, 32, 52, JADE, normal=UP)
        for k in (4, 9, 14):
            w.part = "glass ball"
            ball(w, P[k] - UP * 62, 34, UP, (GOLD, RUBY)[(i + k) % 2], 20, 13)
    w.part = "dome"
    for q in range(5):
        y = 1035 - 26 * q * q * 0.55 - 20; r = 60 + 106 * q
        n = 8 + 8 * q
        for k in range(n):
            a = math.tau * (k + 0.5) / n
            if math.hypot(r, y) < 1100:
                w.plate(on_(a, y, r), W.unit(on_(a, 1000, r)), on_(a, 0, 1), (math.tau * r / n * 0.86, 10, 94), (RUBY, W.BLUE, GOLD, W.BLUE)[(k + q) % 4])


def build(w):
    small_boy(w)
    going_up(w)
    floors(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "small boy", "eye", "nose", "mouth", "woolly hat", "label", "balcony", "railing", "wall", "pillar", "goods", "moving stairs", "shopper", "greenery", "glass ball", "dome")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Skulls", "cytoplasm": ("Snowflake", "layers"), "sky": "Galleries"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Lacewing", "element": "Space", "count": 4},
]
HIVES = []
