"""The end of a tunnel in a mountain, on an island, not very far from the North Pole."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "incaseweneedthem"
SEED = 5227
NAME = "In Case We Need Them Later"
DESCRIPTION = "There is a door in the snow. It is a thin one, like a slice of something, and there is a light over it. There are no windows. You go in, and it is a hundred and thirty metres, downhill, with your breath going in front of you, and then there are three more doors with ice on them. And then there are shelves. It is seeds. It is some of everything that anybody has ever grown. There are two hundred thousand kinds of rice, and there is wheat, and beans, and a lettuce, all in little silver packets, in boxes, and the boxes have come from nearly every country there is, and they are stood next to each other in the order that they came. Some of those countries are not speaking. The boxes do not know. Nobody is allowed to open another country's box. If the electricity stopped it would stay frozen by itself for about two hundred years. It is for when something has gone wrong. Something did go wrong, in one place, and they wrote and asked for theirs, and they had them back, and they grew them, and then they sent some more. Nobody lives there. A person comes round to look at the thermometer. The core is one bean. It has been told to wait."
ORIGIN = {
    "maker": "nearly everybody",
    "today": "if something goes wrong then we have kept you some",
    "needs": "a round cold room at the end of a long tunnel, cut in the rock, with frost all over the walls like fur, shelves going up and up with boxes on them in every colour, each with a different mark on the front, a bean in the middle, as big as a house, wrapped up in a scarf, with one very small green shoot that should not be there yet, silver packets, long icicles, fans with frost on the blades, a door in the snow at the top with a light on, a polar bear looking in at the door, somebody in a very big coat with a clipboard and a thermometer, and a sleigh of new boxes with a rope on it",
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



FL = -690.0


def bean(w):
    def skin_(x, y, d):
        if d[2] > 0 and (x / 0.13) ** 2 + ((y - 0.02) / 0.30) ** 2 < 1:
            return W.BLUE
        if d[2] > 0 and (x / 0.20) ** 2 + ((y - 0.02) / 0.40) ** 2 < 1:
            return GOLD
        k = math.sin(5 * d[0] + 3 * d[1]) * math.sin(4 * d[1] - 5 * d[2] + 1)
        return GOLD if k > 0.52 else RUBY
    w.part = "bean"
    coat(w, skin_, 2450, 490)
    w.part = "scarf"
    for j in range(3):
        y = -250.0 + 52 * j; R = math.sqrt(526 ** 2 - y * y); m = 44
        for k in range(m):
            a = math.tau * k / m; w.plate(on_(a, y + 14 * math.sin(2 * a), R + 6), on_(a, 0, 1), on_(a + math.pi / 2, 0, 1), (49, 28, math.tau * R / m * 0.94), JADE if (k // 3) % 2 else W.BLUE)
    for i in range(6):
        for j in (-1, 1):
            w.plate(np.array([-190.0 + 34 * j - 12 * i, -300.0 - 50 * i, 520 + 10.0 * i]), W.unit(Z + X * -0.2), UP, (62, 22, 47), JADE if i % 2 else W.BLUE)
    w.part = "shoot that should not be there yet"
    P = [np.array([0.0, 500.0, 0.0]), np.array([20.0, 580.0, 30.0]), np.array([70.0, 660.0, 60.0]), np.array([50.0, 730.0, 80.0])]; w.rod(P, 38, 38, 42, JADE, normal=Z)
    for e in (-1, 1):
        for i in range(5):
            t = i / 4; w.plate(P[-1] + np.array([e * (30 + 38 * i), 26 + 20 * i - 9 * i * i, 8]), W.unit(UP * 0.6 + Z * 0.8 - X * e * 0.4 * (t - 0.4)), X, (112 * math.sin(math.pi * (0.2 + 0.7 * t)), 13, 36), JADE)


def vault(w):
    n = 16; r = np.random.default_rng(14); w.part = "shelf"
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if math.sin(a) > 0.72:
            continue
        o = on_(a, 0, 1); s = np.cross(UP, o); W2 = math.tau * 850 / n * 0.90
        for j in range(8):
            y = FL + 40 + 150 * j; w.part = "shelf"
            if math.hypot(y + 100, 890) > 1130 or (abs(k - 11.5) < 1 and j > 5):
                continue
            w.plate(on_(a, y, 850), UP, s, (128, 14, W2), W.BLUE)
            if j < 7 and math.hypot(y + 250, 890) < 1130:
                for e in (-1, 1):
                    w.plate(on_(a, y + 75, 850) + s * e * W2 / 2, s, UP, (22, 14, 132), W.BLUE)
            for i in range(4):
                if r.random() < 0.10:
                    continue
                t = (GOLD, RUBY, JADE, W.BLUE)[int(r.integers(0, 4))]; hh = 74 + 26 * r.random(); c = on_(a, y + 10 + hh / 2, 846) + s * (W2 * (i - 1.5) / 4.3); w.part = "box from somewhere"; w.plate(c, o, UP, (W2 / 4.3 * 0.86, 96, hh), t)
                w.part = "mark on a box"; q = c - o * 54; t2 = {GOLD: RUBY, RUBY: GOLD, JADE: GOLD, W.BLUE: JADE}[t]; g = int(r.integers(0, 4))
                if g == 0:
                    w.plate(q, o, s, (12, 8, 42), t2); w.plate(q + UP * 20, o, s, (12, 8, 42), t2)
                elif g == 1:
                    w.ring(q, o, 13, 8, 8, 7, t2)
                elif g == 2:
                    w.plate(q, o, UP, (10, 8, 44), t2); w.plate(q - o * 8, o, s, (10, 7, 44), t2)
                else:
                    w.plate(q, o, W.unit(UP + s), (26, 8, 26), t2)
    w.part = "rock with frost on it"
    m = 46
    for k in range(m):
        a = math.tau * (k + 0.5) / m; o = on_(a, 0, 1)
        if math.sin(a) > 0.74:
            continue
        for j in range(12):
            th = -0.62 + 0.124 * j; R = 1092 * math.cos(th)
            if abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2))) < 0.24 and 0.42 < th < 0.80:
                continue
            w.plate(on_(a, 1092 * math.sin(th), R), W.unit(o * math.cos(th) + UP * math.sin(th) + r.normal(size=3) * 0.06), W.unit(UP * math.cos(th) - o * math.sin(th)), (math.tau * R / m * 0.93, 13, 126), W.BLUE)
    w.part = "icicle"
    for q in range(36):
        g = 2.39996 * q; R = 300 + 420 * math.sqrt((q + 0.5) / 36); y = math.sqrt(1060 ** 2 - R * R) - 10
        if math.sin(g) > 0.80:
            continue
        L = 3 + q % 4
        for i in range(L):
            c = on_(g, y - 30 - 56 * i, R); rr = 34 * (1 - i / L) + 7
            if float(np.linalg.norm(c)) > 740:
                w.plate(c, on_(g, 0, 1), UP, (rr, rr, 53), JADE if q % 3 else W.BLUE)


def door(w):
    w.part = "door in the snow"
    c = np.array([0.0, 650.0, -830.0]); n = W.unit(np.array([0.0, -0.35, 1.0])); u = W.unit(UP - n * n[1])
    for e in (-1, 1):
        for j in range(5):
            w.plate(c + X * 122 * e + u * (-130 + 64 * j), n, u, (34, 60, 61), GOLD)
    for i in range(-2, 3):
        w.plate(c + u * 180 + X * 56 * i, n, X, (34, 60, 54), GOLD)
        w.plate(c - u * 176 + X * 56 * i, n, X, (30, 80, 54), GOLD)
    w.part = "light over the door"
    for i in range(9):
        g = 0.3 + (math.pi - 0.6) * i / 8; o = X * math.cos(g) + u * math.sin(g); w.plate(c + u * 212 + o * 66 + n * 20, n, o, (9, 9, 56), GOLD)
    w.part = "polar bear looking in"
    h = c + n * 24 - u * 20; ball(w, h, 74, u, W.BLUE, 30, 15); ball(w, h + n * 78 - u * 18, 36, u, W.BLUE, 20, 11); w.plate(h + n * 118 - u * 8, n, X, (18, 14, 28), RUBY)
    for e in (-1, 1):
        w.ring(h + X * 60 * e + u * 66, n, 18, 16, 11, 8, W.BLUE); w.plate(h + X * 32 * e + n * 78 + u * 20, n, u, (13, 9, 17), RUBY); w.plate(h + X * 78 * e - u * 112 + n * 62, n, u, (62, 36, 50), W.BLUE)
        for i in (-1, 0, 1):
            w.plate(h + X * (78 * e + 19 * i) - u * 142 + n * 72, n, u, (9, 9, 20), JADE)


def cold(w):
    r = np.random.default_rng(2); w.part = "floor of ice"
    for R in range(60, 800, 82):
        m = max(6, int(math.tau * R / 98))
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 82) % 2)) / m; w.plate(on_(a, FL - 14, R), UP, on_(a, 0, 1), (math.tau * R / m * 0.95, 18, 77), W.BLUE)
    w.part = "somebody in a very big coat"
    c = np.array([-420.0, FL, 630.0]); f = W.unit(np.array([0.7, 0, -0.35])); s = np.cross(UP, f)
    for j in range(6):
        R = 78 - 5 * j; w.ring(c + UP * (44 + 38 * j), UP, R, 36, 24, 13, RUBY)
    for e in (-1, 1):
        w.plate(c + UP * 12 + s * 36 * e + f * 12, UP, f, (40, 22, 74), JADE); w.rod([c + UP * 222 + s * 60 * e, c + UP * 180 + s * 92 * e + f * 50, c + UP * 196 + s * 44 * e + f * 108], 36, 36, 42, RUBY, normal=UP)
    ball(w, c + UP * 296 + f * 6, 38, UP, GOLD, 20, 11)
    for i in range(12):
        g = 0.55 + (math.tau - 1.1) * i / 11; v = f * math.cos(g) + s * math.sin(g); w.plate(c + UP * 300 + v * 56, v, UP, (27, 16, 92), W.BLUE)
    w.plate(c + UP * 206 + f * 138, W.unit(-f + UP * 0.8), UP, (84, 9, 108), GOLD)
    w.part = "thermometer"
    c = np.array([420.0, FL + 40, 700.0]); w.plate(c + UP * 150, Z, UP, (74, 14, 330), W.BLUE); ball(w, c + np.array([0, 24, 24.0]), 24, UP, RUBY, 15, 9); w.plate(c + np.array([0, 86, 24.0]), Z, UP, (13, 10, 78), RUBY)
    for i in range(8):
        w.plate(c + np.array([24.0, 70 + 32.0 * i, 14]), Z, X, (6, 8, 26 if i % 2 else 16), GOLD)
    w.part = "sleigh of new boxes"
    c = np.array([600.0, FL, 420.0]); f = W.unit(np.array([-0.5, 0, 0.8])); s = np.cross(UP, f)
    for e in (-1, 1):
        w.rod([c - f * 130 + s * 56 * e + UP * 12, c + f * 110 + s * 56 * e + UP * 12, c + f * 160 + s * 56 * e + UP * 52, c + f * 140 + s * 56 * e + UP * 88], 14, 18, 42, GOLD, normal=s)
    for i in range(4):
        w.plate(c + f * (-96 + 62 * i) + UP * 44, UP, s, (56, 12, 132), GOLD)
    for q, (i, j, k) in enumerate(((-1, -1, 0), (-1, 1, 0), (0, -1, 0), (0, 1, 0), (1, 0, 0), (-1, 0, 1), (0, 0, 1))):
        w.plate(c + f * 70 * i + s * 32 * j + UP * (84 + 66 * k), UP, f, (60, 62, 64), (RUBY, JADE, GOLD)[q % 3])
    w.part = "silver packet"
    for q in range(22):
        g = 2.39996 * q; p = np.array([-640.0, FL + 6, 380.0]) + on_(g, 0, 28 * math.sqrt(q)) + UP * 14 * (q % 3); w.plate(p, W.unit(UP + r.normal(size=3) * 0.25), on_(g, 0, 1), (38, 8, 54), JADE)
    w.part = "fan with frost on it"
    for x in (-1, 1):
        d = W.unit(np.array([0.80 * x, 0.58, 0.02])); c = d * 940; n = -d; e1 = W.unit(np.cross(n, UP)); e2 = np.cross(n, e1); w.ring(c, n, 104, 40, 16, 20, GOLD)
        for i in range(5):
            g = math.tau * i / 5; o = e1 * math.cos(g) + e2 * math.sin(g); t = np.cross(n, o); w.plate(c + o * 54, W.unit(n + t * 0.5), o, (40, 9, 74), JADE)


def build(w):
    bean(w)
    vault(w)
    door(w)
    cold(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bean", "scarf", "shoot that should not be there yet", "shelf", "box from somewhere", "mark on a box", "rock with frost on it", "icicle", "door in the snow", "light over the door", "polar bear looking in", "floor of ice", "somebody in a very big coat", "thermometer", "sleigh of new boxes", "silver packet", "fan with frost on it")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Igloo", "membrane": "Terminus", "cytoplasm": ("Nightshift", "even"), "sky": "Tube"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Maize", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Snowflake", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Conifer", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "MuskOx", "element": "Mass", "count": 4},
    {"species": "Penguin", "element": "Time", "count": 3},
    {"species": "Snakefly", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
