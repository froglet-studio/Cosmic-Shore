"""A ballroom in Vienna, in 1809, with an emperor in it who does not like losing."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "hadacold"
SEED = 5191
NAME = "It Was a Machine, and It Had a Cold"
DESCRIPTION = "You could look inside. That was the clever bit. He opened the doors, one after the other, and held a candle up behind, and there was nothing in there but wheels. Then he shut them, and wound it up with a big key, and you could hear it. It was a man made of wood, in a turban, sitting at a box with a chess board on it. He looked at the board. He looked at you. He put out his left hand, and picked up a pawn, and moved it, and he beat nearly everybody. He beat Benjamin Franklin. He rolled his eyes if you were slow. This one is Napoleon, who has just made a move that is not allowed, to see what would happen. It put the piece back. He did it again. It took the piece off the board. He did it again, and it swept its arm right across, and all of the pieces went on the floor, and he was delighted. It went on for eighty-four years. People wrote whole books about how it was done. They said magnets. They said a very small child, or a monkey. There was a man in it, of course. There was a seat on rails, so that he could slide out of the way while they looked, and a candle, and it was very hot. They had fifteen different ones over the years. Somebody once shouted Fire, to see. The core is the wooden man. He has just sneezed."
ORIGIN = {
    "maker": "a man who told an empress that he could do better than that",
    "today": "if they open the left door then slide to the right",
    "needs": "a ballroom with tall columns and chandeliers and a gallery with people leaning over, a floor that is one enormous chess board with chess men as high as houses, some of them lying down, a small emperor with his hat on sideways and one hand in his coat, ladies with fans, a man in a long coat with a key as long as his arm, and in the middle the enormous wooden face of a man in a striped turban with a feather, a long moustache, eyes looking sideways, and a pipe",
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
FACE = Z


def player(w):
    """He has just sneezed."""
    def skin_(x, y, d):
        if y > 0.44:
            return None
        if d @ FACE < 0.10:
            return W.BLUE if y > -0.5 else RUBY
        if y < -0.70:
            return RUBY
        return GOLD
    w.part = "wooden face"
    coat(w, skin_, 2450, 490)
    w.part = "striped turban"
    for q in range(9):
        lift = 0.36 + 0.135 * q; tilt = 0.20 * (1 if q % 2 else -1)
        R = 530 + 46 * math.sin(math.pi * min(1, (q + 1.4) / 9)); m = max(9, int(math.tau * R * math.cos(lift) / 72))
        for k in range(m):
            g = math.tau * (k + 0.5 * (q % 2)) / m; la = lift + tilt * 0.35 * math.sin(g); d = on_(g, math.sin(la), math.cos(la)); w.plate(d * R, d, on_(g + math.pi / 2, 0.12 * tilt * math.cos(g), 1), (74, 26, math.tau * R * math.cos(la) / m * 0.94), JADE if q % 2 else W.BLUE)
    w.part = "jewel and feather"
    c = np.array([0.0, 330.0, 500.0]); n = W.unit(c)
    for R, t in ((22, RUBY), (52, GOLD)):
        w.ring(c + n * 8, n, R, 24, 26, max(6, int(R / 5)), t)
    P = [c + n * 20 + UP * (40 + 420 * t) + X * 60 * math.sin(2.2 * t) - Z * 170 * t for t in np.linspace(0, 1, 11)]; w.rod(P, 11, 11, 42, GOLD, normal=Z)
    for i in range(1, 11):
        for e in (-1, 1):
            w.rod([P[i], P[i] + X * e * (74 - 4 * i) + UP * 34], 17, 6, 38, RUBY, normal=Z)
    w.part = "eye looking sideways"
    for e in (-1, 1):
        for z, h in ((1, 0.055), (-1, -0.050)):
            for k in range(8):
                g = -1 + 2 * (k + 0.5) / 8; p, n = spot(FACE, e * 0.30 + 0.15 * g, 0.12 + h * (1 - g * g) * 1.3, 518); w.plate(p, n, X - UP * g * z * 0.8, (13, 24, 21), RUBY)
        p, n = spot(FACE, e * 0.30 + 0.055, 0.12, 516); w.ring(p, n, 21, 20, 20, 8, JADE); w.plate(p + n * 3, n, UP, (13, 22, 13), RUBY)
        for g in (-0.10, -0.045):
            p, n = spot(FACE, e * 0.30 + g, 0.12, 510); w.plate(p, n, UP, (24, 18, 34), W.BLUE)
        for k in range(8):
            g = k / 7; p, n = spot(FACE, e * (0.12 + 0.38 * g), 0.27 + 0.07 * math.sin(2.4 * g) - 0.02 * g, 522); w.plate(p, n, X * e + UP * (0.7 - 1.2 * g), (26 - 10 * g, 28, 27), RUBY)
    w.part = "nose"
    for k in range(6):
        g = k / 5; p, n = spot(FACE, 0.0, 0.10 - 0.28 * g, 520 + 50 * g); w.plate(p, n, UP, (38 + 34 * g, 40, 30), GOLD)
    w.part = "long moustache"
    for e in (-1, 1):
        P = [spot(FACE, e * (0.03 + 0.62 * t), -0.27 - 0.13 * math.sin(math.pi * t * 0.9) + 0.22 * t ** 3, 526)[0] for t in np.linspace(0, 1, 11)]; w.rod(P, 46, 28, 38, RUBY, normal=Z + X * 0.5 * e, taper=lambda t: 1.1 - 0.75 * t)
    w.part = "jaw that drops"
    for k in range(9):
        g = -1 + 2 * (k + 0.5) / 9; p, n = spot(FACE, 0.18 * g, -0.45 + 0.012 * g * g, 520); w.plate(p, n, X, (17, 24, 20), JADE)
    for e in (-1, 1):
        for k in range(5):
            p, n = spot(FACE, 0.21 * e, -0.44 - 0.05 * k, 518); w.plate(p, n, UP, (8, 22, 24), RUBY)
    w.part = "pipe"
    w.rod([np.array([-90.0, -230.0, 500.0]), np.array([-190.0, -330.0, 610.0]), np.array([-330.0, -440.0, 640.0])], 19, 19, 48, W.BLUE, normal=UP); w.ring(np.array([-352.0, -424.0, 642.0]), UP, 32, 60, 13, 10, RUBY)
    for z in range(7):
        w.ring(np.array([-352.0 + 24 * math.sin(1.3 * z), -350.0 + 58 * z, 642.0]), UP, 16 + 4 * z, 8, 13, 7 + z, JADE)


def hall(w):
    n = 36
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1); t = np.cross(UP, o)
        if math.sin(a) > 0.74:
            continue
        for j in range(11):
            y = -630 + 112 * j; R = min(1050, math.sqrt(1125 ** 2 - (abs(y) + 58) ** 2) - 12); w.part = "wall of the ballroom"
            w.plate(on_(a, y, R), o, UP, (math.tau * R / n * 0.95, 14, 107), W.BLUE)
        if k % 3 == 1:
            w.part = "column"; c = on_(a, 0, 930)
            for j in range(11):
                y = -640 + 92 * j
                if math.hypot(930 + 50, abs(y) + 46) < 1122 or True:
                    q = on_(a, y, min(930, math.sqrt(1118 ** 2 - (abs(y) + 48) ** 2) - 52)); w.ring(q, UP, 46 if 0 < j < 10 else 60, 86 if 0 < j < 10 else 60, 13, 11, W.BLUE if 0 < j < 10 else GOLD)
    w.part = "gallery"
    for k in range(48):
        a = math.tau * k / 48
        if math.sin(a) > 0.72:
            continue
        w.plate(on_(a, 250, 900), UP, on_(a, 0, 1), (112, 17, 100), W.BLUE); w.plate(on_(a, 330, 856), UP, on_(a + math.pi / 2, 0, 1), (22, 16, 104), GOLD); w.rod([on_(a, 262, 856), on_(a, 322, 856)], 14, 14, 30, GOLD, normal=X)
    w.part = "somebody leaning over the gallery"
    for q in range(19):
        a = 0.55 - q * (math.pi + 1.1) / 18; c = on_(a, 262, 905); t = (RUBY, JADE)[q % 2]
        w.ring(c + UP * 36, UP, 32, 54, 13, 8, t); ball(w, c + UP * 98 - on_(a, 0, 26), 27, UP, GOLD, 16, 10); w.ring(c + UP * 122 - on_(a, 0, 22), UP, 24, 24, 10, 8, W.BLUE if q % 3 else RUBY)
    w.part = "square of the board"
    s = 118.0
    for i in range(-7, 7):
        for j in range(-7, 7):
            p = np.array([s * (i + 0.5), FL - 13, s * (j + 0.5)])
            if math.hypot(p[0], p[2]) < 830:
                pan(w, p, UP, X, 113, 113, RUBY if (i + j) % 2 else W.BLUE, 60, 13)


def piece(w, c, kind, t, up=UP):
    u = W.unit(up); s, v = W.tangent_pair(u)
    prof = {"pawn": ((52, 0), (44, 34), (28, 68), (22, 102), (34, 132)), "rook": ((60, 0), (50, 38), (38, 78), (36, 118), (40, 158), (56, 198)), "queen": ((64, 0), (54, 40), (36, 82), (28, 124), (28, 166), (36, 208), (54, 244))}[kind]
    for R, h in prof:
        w.ring(c + u * (h + 18), u, R, 34 if kind == "pawn" else 38, 15, max(7, int(R / 4.4)), t)
    top = c + u * (prof[-1][1] + 40)
    if kind == "pawn":
        ball(w, top + u * 28, 36, u, t, 20, 12)
    elif kind == "rook":
        for k in range(6):
            g = math.tau * k / 6; o = s * math.cos(g) + v * math.sin(g); w.plate(top + o * 50 + u * 16, o, u, (30, 18, 32), t)
    else:
        for k in range(8):
            g = math.tau * k / 8; o = s * math.cos(g) + v * math.sin(g); w.plate(top + o * 56 + u * 14, o - u * 0.3, u + o * 0.3, (22, 13, 44), t)
        ball(w, top + u * 24, 24, u, GOLD, 14, 10)


def people(w):
    w.part = "chess man"
    for x, z, k, t, up_ in ((-590, 470, "rook", JADE, UP), (-354, 707, "pawn", JADE, UP), (590, 470, "queen", GOLD, UP), (236, 800, "pawn", GOLD, X * 0.9 + UP * 0.15 - Z * 0.3), (-700, 118, "queen", JADE, UP), (707, 118, "rook", GOLD, UP), (-590, -354, "pawn", GOLD, UP), (590, -354, "pawn", JADE, UP)):
        piece(w, np.array([float(x), FL + (0 if up_ is UP else 52), float(z)]), k, t, up_)
    w.part = "small emperor"
    p, f, u, s = man(w, np.array([-150.0, FL, 790.0]), W.unit(X * 0.3 - Z * 0.8), W.BLUE, 0.85, GOLD, ((0.4, -0.3), (0.9, 0.5)), W.BLUE)
    for x in range(-3, 4):
        w.plate(p(0, 290 - 5 * abs(x), 26 * x), u, s, (62 - 11 * abs(x), 34 - 5 * abs(x), 24), RUBY)
    w.part = "man with a very long key"
    p, f, u, s = man(w, np.array([430.0, FL, 700.0]), W.unit(-X * 0.7 + Z * 0.5), JADE, 1.0, GOLD, ((0.8, 0.1), (0.9, 0.4)), W.BLUE)
    a = p(120, 274, 40); w.rod([a, a + u * 220], 15, 15, 48, GOLD, normal=f); w.ring(a + u * 262, f, 38, 14, 15, 12, GOLD); w.plate(a + u * 26 + s * 28, f, s, (44, 11, 40), GOLD)


def build(w):
    player(w)
    people(w)
    hall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "wooden face", "striped turban", "jewel and feather", "eye looking sideways", "nose", "long moustache", "jaw that drops", "pipe", "wall of the ballroom", "column", "gallery", "somebody leaning over the gallery", "square of the board", "chess man", "small emperor", "man with a very long key")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Chessmen", "membrane": "Suits", "cytoplasm": ("Filament", "whorl"), "sky": "Sittinginfront"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Dobsonfly", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
