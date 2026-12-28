"""A house on the bottom of the sea, with three men in it and a great many visitors."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, hull, line

KEY = "nobodycanwhistle"
SEED = 4987
NAME = "Nobody Can Whistle Down Here"
DESCRIPTION = "It has got three bunks and a kettle, and a telephone, and it is standing on the bottom of the sea on four legs. They are in there for a month to see what happens. This is what has happened. The air is a special sort, and it has made everybody talk like a duck. The Captain rang up the Admiral to say that it was all going very well, and the Admiral thought that it was children. You cannot whistle. You cannot light a match. A cake will not go up. They have got a hole in the floor for a front door, and the sea just stays in it, looking up. The post comes at ten, in a pot, on a rope. It is a very good place to look at fish. They had not thought of it the other way round. By the second week there were some every evening. By the third week they were bringing the family. There is a big one with a chin, and he comes at six, and he gets up close, and he looks at them having their supper until they have finished it. The core is the house. The lights are on. Everybody can see right in."
ORIGIN = {
    "maker": "some people who had run out of upstairs",
    "today": "if you must sing then go outside",
    "needs": "a round steel house on four legs with rivets and big round windows and a face at every window, fish of all sizes sitting in rows on the rocks looking in with their mouths open as if at a theatre, one very large one with a chin, a man in flippers on a long hose bringing in the washing, a line with vests on it, a pot coming down on a rope, a ladder up into the hole in the floor, a small garden with a fence, bubbles, tall weed, a ship's bottom far up, rays going over, and light coming down",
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


PORT = [(1.0, 0.0, 0.0), (-1.0, 0.0, 0.0), (0.0, 0.0, -1.0), (0.68, 0.62, -0.38), (-0.68, 0.62, -0.38)]


def head(w, p, n, k, t, hat, skin=W.BLUE):
    a = W.unit(np.cross(UP, n)) if abs(n @ UP) < 0.95 else X
    v = np.cross(n, a)
    ball(w, p, 62 * k, v, skin, 24 * k + 3, 12)
    for e in (-1, 1):
        w.ring(p + n * 58 * k + a * 23 * e * k + v * 10 * k, n, 20 * k, 14, 13 * k + 2, 8, t)
    w.ring(p + n * 62 * k - v * 24 * k, n, 13 * k, 10, 9 * k + 2, 7, RUBY)
    for q in range(3):
        w.ring(p + v * (46 + 17 * q) * k, v, (52 - 15 * q) * k, 16 * k, 14 * k + 2, max(5, 12 - 3 * q), hat)


def house(w):
    """Everybody can see right in."""
    w.part = "hull"
    ports = [(W.unit(np.array(p)), 0.30) for p in PORT] + [(FACE, 0.56)]
    m = 27
    for i in range(m):
        la = -math.pi / 2 + math.pi * (i + 0.5) / m
        n = max(5, int(math.tau * math.cos(la) * 492 / 60))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            if any(math.acos(max(-1, min(1, d @ c))) < R for c, R in ports) or d[1] < -0.93:
                continue
            t = GOLD if i in (8, 18) else RUBY if i % 9 == 4 and k % 3 == 0 else W.BLUE
            w.plate(d * 492, d, UP - d * d[1], (54, 20, 52), t)
    w.part = "window"
    for j, (c, R) in enumerate(ports):
        a, b = W.tangent_pair(c)
        for q, (r, t) in enumerate(((R + 0.035, GOLD), (R - 0.05, JADE))):
            n = int(math.tau * math.sin(r) * 505 / 44)
            for k in range(n):
                g = math.tau * k / n
                o = a * math.cos(g) + b * math.sin(g)
                d = c * math.cos(r) + o * math.sin(r)
                w.plate(d * (512 - 14 * q), W.unit(d), np.cross(c, o), (38, 30, 40), t)
                if q == 0 and k % 2:
                    w.plate(d * 536, W.unit(d), o, (15, 15, 15), RUBY)
    w.part = "man"
    for j, (x, y, k, t, hat) in enumerate(((-0.27, 0.02, 1.02, JADE, GOLD), (0.25, 0.08, 1.0, GOLD, JADE), (0.0, -0.30, 0.92, JADE, GOLD))):
        p, n = spot(FACE, x, y, 500)
        head(w, p, FACE, k * 1.12, W.BLUE, hat, skin=(RUBY, GOLD, JADE)[j])
    for j, (c, R) in enumerate(ports[:-1]):
        head(w, c * 494, c, 0.95, (JADE, GOLD)[j % 2], (GOLD, JADE, RUBY)[j % 3])
    w.part = "leg"
    for i in range(4):
        a = math.tau * (i + 0.5) / 4
        P = [on_(a, -380, 350), on_(a, -520, 440), on_(a, -700, 500), on_(a, -800, 530)]
        w.rod(P, 58, 58, 54, RUBY, normal=on_(a + math.pi / 2, 0, 1))
        w.ring(on_(a, -806, 530), UP, 70, 18, 44, 11, GOLD)
    w.part = "way in"
    for q in range(5):
        w.ring(UP * (-500 - 9 * q) * 1.0, UP, 60 + 26 * q, 15, 20, 8 + 4 * q, JADE if q % 2 else W.BLUE)
    for e in (-1, 1):
        w.rod([np.array([38.0 * e, -540, 190.0]), np.array([38.0 * e, -760, 250.0])], 13, 13, 46, GOLD, normal=Z)
    for q in range(5):
        w.plate(np.array([0.0, -556 - 44 * q, 194 + 12.0 * q]), Z, X, (12, 12, 72), GOLD)


def fish(w, c, f, k, t, t2, fat=1.0, chin=False):
    s = W.unit(np.cross(UP, f))
    P = [c - f * 78 * k, c - f * 30 * k, c + f * 22 * k, c + f * 66 * k]
    w.rod(P, 66 * k * fat, 34 * k * fat, 34 * k, t, normal=s, taper=lambda x: 0.45 + 0.85 * math.sin(math.pi * (0.12 + 0.62 * x)))
    for e in (-1, 1):
        w.rod([c - f * 82 * k, c - f * 116 * k + UP * 36 * e * k], 24 * k, 9, 30 * k, t2, normal=s)
        w.ring(c + f * 48 * k + s * (23 * k * fat + 4) * e + UP * 10 * k, s, 13 * k, 10, 9 * k, 7, GOLD if t != GOLD else JADE)
        w.plate(c + f * 4 * k + s * (24 * k * fat + 6) * e - UP * 8 * k, W.unit(s * e + f * 0.4), f, (22 * k, 8, 34 * k), t2)
    w.plate(c - f * 4 * k + UP * 44 * k * fat, s, f, (28 * k, 9, 62 * k), t2)
    w.ring(c + f * 84 * k, f, 17 * k * fat, 13 * k, 10 * k, 8, t2)
    if chin:
        w.rod([c + f * 20 * k - UP * 44 * k, c + f * 66 * k - UP * 50 * k, c + f * 104 * k - UP * 26 * k], 34 * k, 40 * k, 34 * k, t2, normal=s)


def visitors(w):
    w.part = "fish"
    n = 0
    for lay, (y, r) in enumerate(((-420, 900), (-180, 970), (70, 1000), (310, 960))):
        m = (15, 17, 17, 15)[lay]
        for i in range(m):
            a = 2.30 + 4.83 * i / (m - 1) + 0.07 * (lay % 2)
            if math.sin(a) > 0.72:
                continue
            c = on_(a, y, r - 60)
            k = 0.86 + 0.46 * abs(math.sin(2.7 * n))
            t = (RUBY, GOLD, JADE, RUBY, JADE)[n % 5]
            fish(w, c, W.unit(-c), k, t, (GOLD, RUBY, GOLD, JADE, RUBY)[n % 5], fat=0.8 + 0.4 * abs(math.sin(1.3 * n)))
            n += 1
        w.part = "seat"
        for k in range(80):
            a = math.tau * k / 80
            if math.sin(a) > 0.78:
                continue
            c = on_(a, y - 84 + 8 * math.sin(5 * a + lay), r)
            w.plate(c, W.unit(UP + on_(a, 0, 0.2 * math.sin(7 * a))), on_(a, 0, 1), (112, 36, math.tau * r / 80 * 0.9), W.BLUE)
        w.part = "fish"
    w.part = "chin"
    c = np.array([-590.0, -60.0, 560.0])
    fish(w, c, W.unit(np.array([0.86, 0.02, -0.42])), 1.95, JADE, RUBY, fat=1.25, chin=True)


def outside(w):
    w.part = "washing"
    A, B = np.array([700.0, -330.0, 250.0]), np.array([380.0, -430.0, 760.0])
    for e in (A, B):
        w.rod([e - UP * 330, e], 16, 16, 46, GOLD, normal=X)
    L = lambda t: A + (B - A) * t - UP * 26 * math.sin(math.pi * t)
    w.rod([L(t) for t in np.linspace(0.03, 0.97, 13)], 8, 8, 40, GOLD, normal=UP)
    f = W.unit(np.cross(UP, B - A))
    s = W.unit(B - A)
    for i in range(5):
        p = L(0.14 + 0.18 * i) - UP * 14
        for q in range(3):
            w.plate(p - UP * (24 + 34 * q), f, s, (31, 9, 58 if q else 74), RUBY if (i + q) % 2 else W.BLUE)
    w.part = "diver"
    c = np.array([420.0, -610.0, 600.0])
    g = W.unit(np.array([0.5, 0.1, 0.6]))
    person(w, c, W.unit(UP + X * 0.25), g, JADE, legs=JADE, k=2.0, arms=((2.0, 0.3), (1.6, 0.5)))
    w.ring(c + UP * 168 + X * 42, W.unit(g), 40, 24, 13, 12, GOLD)
    P = [c + UP * 120, c + np.array([-60.0, 160, -120]), c + np.array([-150.0, 60, -200]), np.array([170.0, -560, 330.0])]
    w.rod(P, 17, 17, 40, RUBY, normal=UP + X * 0.2)
    w.part = "pot"
    c = np.array([-430.0, 420.0, 470.0])
    w.rod([c + UP * 80, c + UP * 480], 10, 10, 50, GOLD, normal=Z)
    for q, R in enumerate((44, 56, 60, 54, 34)):
        w.ring(c + UP * (-46 + 32 * q), UP, R, 28, 20, 12, RUBY if q == 2 else GOLD)
    w.part = "ship"
    p, f_, u, s_ = loose(np.array([-330.0, 830.0, 260.0]), UP, W.unit(np.array([0.9, 0, -0.35])))
    for q in range(4):
        for e in (-1, 1):
            w.rod([p(-230, 20 * q, 6 * e), p(-110, 20 * q - 14, (22 + 22 * q) * e), p(80, 20 * q - 14, (24 + 22 * q) * e), p(240, 22 * q + 6, 6 * e)], 26, 14, 58, RUBY, normal=u)
    w.part = "ray"
    for i in range(6):
        a = 2.7 + 0.86 * i
        c = on_(a, 610 + 40 * math.sin(2 * i), 560)
        g = on_(a + math.pi / 2, 0.1, 1)
        s = W.unit(np.cross(UP, g))
        w.rod([c - g * 70, c, c + g * 60], 60, 24, 44, W.BLUE, normal=UP, taper=lambda t: 0.8 + 0.4 * t)
        for e in (-1, 1):
            w.rod([c + s * 26 * e, c + s * 90 * e + UP * 24, c + s * 158 * e + UP * 4], 96, 12, 50, JADE if i % 2 else W.BLUE, normal=UP, taper=lambda t: 1.15 - 0.85 * t)
        w.rod([c - g * 82, c - g * 240 + UP * 20], 11, 11, 40, GOLD, normal=UP)
    w.part = "weed"
    for i in range(26):
        a = 0.1 + math.tau * i / 26
        if math.sin(a) > 0.84:
            continue
        c = on_(a, -660, 850)
        P = [c + UP * 96 * j + on_(a + math.pi / 2, 0, 34 * math.sin(0.8 * j + i)) + on_(a, 0, 170 * math.sin(math.pi * j / 12)) for j in range(9 + i % 4)]
        w.rod(P, 38, 9, 58, JADE if i % 4 else GOLD, normal=on_(a, 0, 1), taper=lambda t: 1.1 - 0.75 * t)
    w.part = "bubble"
    for i in range(30):
        c = np.array([90.0 * math.sin(2.1 * i) - 40, 540 + 17 * i, 330 + 70 * math.cos(1.7 * i)])
        if np.linalg.norm(c) < 1090:
            R = 14 + 13 * abs(math.sin(2.9 * i))
            w.ring(c, FACE, R, 11, 9, max(6, int(math.tau * R / 13)), W.BLUE if i % 3 else JADE)
    w.part = "garden"
    c = np.array([-440.0, -716.0, 610.0])
    for k in range(16):
        g = math.tau * k / 16
        w.plate(c + on_(g, 26, 150), on_(g, 0, 1), UP, (26, 10, 62), GOLD)
    for i in range(9):
        b = c + np.array([-80.0 + 80 * (i % 3), 0, -80.0 + 80 * (i // 3)])
        w.rod([b, b + UP * 44], 8, 8, 24, JADE, normal=Z)
        w.ring(b + UP * 58, FACE, 17, 10, 14, 7, RUBY)


def build(w):
    house(w)
    outside(w)
    visitors(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hull", "window", "man", "leg", "way in", "fish", "seat", "chin", "washing", "diver", "pot", "ship", "ray", "weed", "bubble", "garden")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Flock", "membrane": "Holdthereins", "cytoplasm": ("Minnow", "rings"), "sky": "Bringingalamp"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "CaveFish", "element": "Mass", "count": 4},
    {"species": "Lacewing", "element": "Time", "count": 4},
    {"species": "Isopod", "element": "Charge", "count": 2},
    {"species": "Firefly", "element": "Space", "count": 4},
]
HIVES = []
