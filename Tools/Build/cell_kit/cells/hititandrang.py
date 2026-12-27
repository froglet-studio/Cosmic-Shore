"""The inside of the moon, about ten minutes after somebody threw a rocket at it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, line

KEY = "hititandrang"
SEED = 5041
NAME = "They Hit It and It Rang"
DESCRIPTION = "It was only so that they could see what would happen. They had finished with that bit of the rocket, and they pointed it at the moon, and let go. They had left a little box there to listen. They thought that it would go thud. It went bong. It went on going bong for an hour. A man in Houston took his headphones off and looked at them. It is because it is so dry, they say, and there is nothing in there to soak it up, and nobody has ever said that it is hollow. Well, he was asleep. He has got the whole place to himself and he likes it quiet. All the hills are inside out in here. There was a bit of a bump, and a leg came through the ceiling, and then it began. He has got a finger in each ear. He thinks that it has nearly stopped. He has thought so four times. The core is the Man in the Moon. He would like it written down that he has never thrown anything at them."
ORIGIN = {
    "maker": "three men who had finished with a rocket",
    "today": "if it goes bong then so will you",
    "needs": "a great round room with hills hanging inwards from every wall and rings inside rings on them, waves of sound standing in hoops one round another and shivering, a gold lander with thin legs come half way through the ceiling with bits of the roof falling, dust hanging in the air, a listening box with a dish on it, a bed with the covers thrown off, slippers, and in the middle the Man in the Moon in a night cap with his eyes screwed up and a finger in each ear",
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


def moon_man(w):
    """He thinks that it has nearly stopped."""
    w.part = "face"
    P = [(0.55, -0.50, 0.17), (-0.62, -0.30, 0.13), (0.10, 0.62, 0.14), (-0.15, -0.72, 0.11), (0.74, 0.40, 0.11)]
    def skin_(x, y, d):
        if d @ FACE > 0:
            for a, b, r in P:
                h = math.hypot(x - a, y - b)
                if h < r:
                    return JADE if h > r * 0.55 else W.BLUE          # he has got craters
            if (x / 0.23) ** 2 + ((y + 0.40) / 0.13) ** 2 < 1:
                return None
        return GOLD if math.sin(5 * d[0]) * math.sin(4 * d[1] + 1) * math.sin(5 * d[2] + 2) > 0.36 else W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "eye"                                                   # screwed up
    for e in (-1, 1):
        for q in range(3):
            A = [spot(FACE, (0.17 + 0.36 * t) * e, 0.17 + (q - 1) * 0.11 * (1.0 - 1.7 * t if q != 1 else 0), 520)[0] for t in np.linspace(0, 1, 6)]
            w.rod(A, 24, 22, 34, RUBY, normal=FACE)
        A = [spot(FACE, (0.10 + 0.44 * t) * e, 0.33 + 0.12 * t, 524)[0] for t in np.linspace(0, 1, 6)]
        w.rod(A, 34, 26, 38, GOLD, normal=FACE)
    w.part = "nose"
    A = [spot(FACE, 0, 0.12 - 0.30 * t, 520 + 70 * t)[0] for t in np.linspace(0, 1, 5)]
    w.rod(A, 56, 40, 40, W.BLUE, normal=FACE, taper=lambda t: 0.6 + 0.6 * t)
    w.part = "mouth"
    for q in range(20):                                              # ow
        g = math.tau * q / 20
        p, n = spot(FACE, 0.25 * math.cos(g), -0.40 + 0.15 * math.sin(g) + 0.02 * math.sin(6 * g), 512)
        w.plate(p, n, UP * math.cos(g) - X * math.sin(g), (24, 24, 34), RUBY)
    w.part = "hand"
    for e in (-1, 1):
        b = X * 540 * e + UP * 20 + Z * 60
        w.rod([X * 500 * e + UP * 20 + Z * 50, X * 640 * e + UP * 10 + Z * 60], 34, 34, 44, GOLD, normal=Z)
        for q in range(4):
            c = X * (650 + 6 * q) * e + UP * (30 - 36 * q) + Z * 64
            w.rod([c - X * 40 * e, c + X * 10 * e + Z * 20, c + X * 44 * e], 31, 36, 36, GOLD, normal=Z)
        w.rod([X * 700 * e - UP * 40 + Z * 50, X * 720 * e - UP * 190 + Z * 20, X * 560 * e - UP * 400], 74, 60, 56, JADE, normal=Z)
    w.part = "cap"
    for q in range(12):
        t = q / 11
        c = UP * (300 + 440 * t - 150 * t ** 3) + X * 290 * t ** 2.4
        R = 392 * (1 - t) ** 0.9 + 26
        n = max(6, int(math.tau * R / 62))
        w.ring(c, W.unit(UP + X * 0.9 * t ** 2), R, math.tau * R / n * 0.86, 20, n, RUBY if q % 3 == 0 else JADE)
    ball(w, UP * 560 + X * 330, 52, UP, GOLD, 24, 14)


def shell(w):
    """All the hills are inside out in here."""
    H = []
    for i in range(30):
        d = np.array(list(W.fibonacci(30))[i])
        if d[2] > 0.70:
            continue
        H.append((d, 0.13 + 0.11 * abs(math.sin(2.7 * i))))
    w.part = "roof"
    for d in W.fibonacci(1500):
        d = np.array(d)
        if d[2] > 0.80 or d @ W.unit(np.array([-0.55, 0.80, 0.05])) > 0.965:
            continue
        if any(d @ h > math.cos(r) for h, r in H):
            continue
        v = W.unit(np.cross(UP, d) + 1e-3 * X)
        g = math.sin(6 * d[0] + 2 * d[1]) * math.sin(5 * d[2] - 3 * d[1])
        w.plate(d * (1130 + 14 * g), W.unit(d + 0.12 * g * v), v, (50, 16, 58), W.BLUE)
    w.part = "hill"
    for j, (h, r) in enumerate(H):
        s = W.unit(np.cross(UP, h) + 1e-3 * X)
        u = np.cross(h, s)
        t = (JADE, RUBY, GOLD)[j % 3]
        for q in range(4):
            a = r * (1 - 0.25 * q)
            R = 1120 * math.sin(a) * 0.95
            D = 1120 * math.cos(a) - (34 + 40 * q - (52 if q == 3 else 0))
            n = max(5, int(math.tau * R / 64))
            w.ring(h * D, W.unit(h), R, math.tau * R / n * 0.86, 40 if q else 26, n, t if q in (0, 2) else W.BLUE)
    w.part = "bong"                                                  # one round another
    for q in range(6):
        ax = W.unit(np.array([0.28 * math.sin(1.1 * q), 1.0, 0.24 * math.cos(1.7 * q)]))
        s = W.unit(np.cross(ax, Z)); u = np.cross(ax, s)
        R = 640 + 72 * q
        n = int(math.tau * R / 60)
        for k in range(n):
            g = math.tau * k / n
            d = s * math.cos(g) + u * math.sin(g)
            if d[2] > 0.80 and R > 700:
                continue
            f = -s * math.sin(g) + u * math.cos(g)
            y = 34 * math.sin(18 * g + q) + (q - 2.5) * 14
            w.plate(d * R + ax * y, W.unit(ax - f * 0.75 * math.cos(18 * g + q)), f, (24 - 2 * q, 12, 50), (GOLD, JADE, RUBY)[q % 3])


def visitors(w):
    w.part = "lander"
    d = W.unit(np.array([-0.55, 0.80, 0.05]))
    c = d * 930
    s = W.unit(np.cross(d, Z)); u = np.cross(d, s)
    for q, R in enumerate((70, 96, 96, 70)):
        w.ring(c + d * (q - 1.5) * 46, d, R, 58, 42, 9, GOLD if q % 2 else RUBY)
    for j in range(4):
        g = math.tau * j / 4 + 0.4
        f = s * math.cos(g) + u * math.sin(g)
        w.rod([c + f * 96, c + f * 170 - d * 90, c + f * 210 - d * 190], 17, 17, 48, GOLD, normal=u)
        w.ring(c + f * 212 - d * 204, d, 34, 26, 14, 8, JADE)
    w.part = "rubble"
    for q in range(34):
        g = 2.399 * q
        r = 40 + 38 * math.sqrt(q)
        p = c - d * (60 + 13 * q) + (s * math.cos(g) + u * math.sin(g)) * r
        if np.linalg.norm(p) < 640:
            continue
        w.plate(p, W.unit(np.array([math.sin(q), math.cos(2 * q), math.sin(3 * q)])), W.unit(np.array([math.cos(q), 0.3, math.sin(q)])), (34 + 14 * math.sin(q), 24, 40), W.BLUE if q % 4 else JADE)
    w.part = "bed"
    c = np.array([520.0, -610.0, 330.0])
    g = W.unit(np.array([-0.5, 0, 1.0])); s = np.cross(UP, g)
    for q in range(5):
        w.plate(c + g * (q - 2) * 60, UP, s, (56, 34, 190), W.BLUE)
        w.plate(c + g * (q - 2) * 60 + UP * (34 + 16 * math.sin(2 * q)) - s * (50 + 14 * q), W.unit(UP - s * 0.5 + g * 0.3 * math.sin(q)), g, (170, 12, 54), JADE if q % 2 else RUBY)
    for e in (-1, 1):
        w.rod([c + g * 170 * e - s * 90 + UP * 60, c + g * 170 * e + UP * (110 + 30 * e), c + g * 170 * e + s * 90 + UP * 60], 30, 24, 44, GOLD, normal=g)
        w.plate(c + g * (250 + 30 * e) + s * 50 * e - UP * 20, UP, g, (34, 26, 70), RUBY)
    w.part = "box"
    c = np.array([-560.0, -590.0, 380.0])
    ball(w, c, 58, UP, GOLD, 34, 16, tall=0.8)
    for q, R in enumerate((20, 44, 70)):
        w.ring(c + UP * (92 + 18 * q) + Z * 12 * q, W.unit(UP + Z * 0.7), R, 30, 12, max(6, int(math.tau * R / 34)), JADE if q % 2 else RUBY)
    for j in range(3):
        f = on_(math.tau * j / 3, 0, 1)
        w.rod([c + f * 40 - UP * 30, c + f * 130 - UP * 110], 16, 16, 44, W.BLUE, normal=UP)


def build(w):
    moon_man(w)
    visitors(w)
    shell(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "eye", "nose", "mouth", "hand", "cap", "roof", "hill", "bong", "lander", "rubble", "bed", "box")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Starbursts", "cytoplasm": ("Filament", "whorl"), "sky": "Skyrockets"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Silverfish", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Isopod", "element": "Charge", "count": 2},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
