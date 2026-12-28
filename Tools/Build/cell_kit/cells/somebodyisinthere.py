"""The back room of a man who mends clockwork people, at ten to six."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "somebodyisinthere"
SEED = 5129
NAME = "They Did Not Ask Who Was Inside It"
DESCRIPTION = "Nobody in here is anybody. The boy at the desk can write a letter, and it is a nice letter, and it is always the same one. The duck eats a grain of corn and then does what a duck does, and it was shown to two kings. The lady plays the flute, and she really does play it, with her fingers, and there is a small leather lung in her that needs doing with butter. They have all got their backs open. There are wheels on the wall, in sizes, from one that would do for a church to one that you have to hold your breath to look at. There are four hundred keys and there is no label on any of them. At six he goes round and he lets them all run down, and it goes tick, and then tick, and then there is a very long one. The core is the famous one. It plays at chess. It has beaten a general, and a bishop, and everybody at the university, and it goes all round the world in a box with straw in. He has had it on the bench since March. He cannot find the spring. He has looked everywhere, and it is very heavy, and this morning there was a crumb. There is a little door in the side, and it is open by about a finger, and somebody in there would very much like to know if he has gone home."
ORIGIN = {
    "maker": "a great clockmaker, and a small person who is very good at chess",
    "today": "if you cannot find the spring then ask it if it wants a sandwich",
    "needs": "a round workshop with walls of brass gear wheels of every size meshed together, arched niches with clockwork figures in them with their backs open and keys turning, a boy writing at a desk with a quill, a duck with a plate of corn, a lady with a flute, a silver swan on glass water, a dancer on one toe, a drummer, rows of keys on hooks, springs uncoiled and hanging, a bench with a lamp and pliers and an eyeglass, a chequered floor with chess pieces as tall as a man, and in the middle a huge round brass case banded with rivets, with an enormous key in its side, chessmen in a row on a tray in front, and one small door ajar with two eyes in the dark",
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


def cog(w, c, n, r, t, teeth=None, thick=22, spokes=4, turn=0.0):
    """A gear wheel, its flat face looking along n."""
    u = W.unit(np.cross(n, UP if abs(n[1]) < 0.9 else X)); v = np.cross(n, u); m = teeth or max(7, int(math.tau * r / 46))
    w.ring(c, n, r * 0.86, thick, r * 0.20, max(8, int(math.tau * r / 40)), t)
    for k in range(m):
        g = math.tau * k / m + turn; d = u * math.cos(g) + v * math.sin(g); w.plate(c + d * r * 1.05, n, d, (math.pi * r / m * 0.95, thick, r * 0.15 + 8), t)
    for k in range(spokes):
        g = math.tau * k / spokes + turn; d = u * math.cos(g) + v * math.sin(g); w.plate(c + d * r * 0.50, n, d, (max(9, r * 0.13), thick * 0.7, r * 0.46), t)
    w.ring(c, n, r * 0.20, thick * 1.3, r * 0.12 + 5, 7, W.BLUE)


def famous(w):
    """This morning there was a crumb."""
    w.part = "brass case"
    def skin_(x, y, d):
        if d @ FACE > 0 and abs(x - 0.02) < 0.25 and abs(y - 0.20) < 0.25:
            return None                                              # the little door
        q = abs(d[1])
        return GOLD if q > 0.86 or 0.40 < d[1] * -1 < 0.52 or 0.56 < d[1] < 0.66 else (W.BLUE if q < 0.86 else RUBY)
    coat(w, skin_, 1400, 490)
    w.part = "band with rivets"
    for y in (-0.46, 0.61):
        r = math.sqrt(1 - y * y) * 518; w.ring(UP * y * 518, UP, r, 62, 20, int(math.tau * r / 74), GOLD)
        for k in range(26):
            g = math.tau * k / 26; p = UP * y * 540 + on_(g, 0, r * 1.045); w.plate(p, W.unit(p), UP, (18, 13, 18), JADE)
    w.part = "door ajar"
    for q in range(4):
        x0, y0, x1, y1 = ((-0.25, -0.07, 0.29, -0.07), (0.29, -0.07, 0.29, 0.47), (0.29, 0.47, -0.25, 0.47), (-0.25, 0.47, -0.25, -0.07))[q]
        w.rod([spot(FACE, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 516)[0] for t in np.linspace(0, 1, 7)], 30, 26, 40, JADE, normal=FACE)
    h, _ = spot(FACE, -0.27, 0.20, 540); d = W.unit(-X * 0.62 + Z * 0.78); nn = np.cross(d, UP)
    for i in range(4):
        for j in range(5):
            w.plate(h + d * (38 + 58 * i) + UP * (-108 + 54 * j), nn, UP, (54, 14, 50), GOLD if i in (0, 3) or j in (0, 4) else W.BLUE)
    w.ring(h + d * 210 - nn * 18, nn, 20, 13, 9, 9, RUBY)
    w.part = "somebody in there"
    for e in (-1, 1):
        p, m = spot(FACE, 0.02 + 0.115 * e, 0.22, 492); w.ring(p, m, 40, 16, 24, 15, GOLD); w.plate(p + X * 5, m, UP, (30, 12, 30), RUBY)
    w.part = "enormous key"
    b = -X * 500 + UP * 70 + Z * 60; d = -X
    w.rod([b, b + d * 170], 50, 50, 42, GOLD, normal=UP); w.ring(b + d * 60, d, 48, 22, 22, 13, JADE)
    for e in (-1, 1):
        w.ring(b + d * 262 + UP * 92 * e, Z, 74, 34, 34, 15, GOLD)
    w.part = "tray with chessmen"
    for i in range(-4, 5):
        for j in range(2):
            g = math.pi / 2 + 0.125 * i; w.plate(on_(g, -330, 520 + 74 * j), UP, on_(g, 0, 1), (62 + 8 * j, 18, 66), W.BLUE if (i + j) % 2 else RUBY)
        chessman(w, on_(math.pi / 2 + 0.125 * i, -318, 590), abs(i), 0.44, JADE if i % 2 else GOLD)


def chessman(w, c, kind, k, t):
    w.ring(c + UP * 14 * k, UP, 50 * k, 28 * k, 26 * k, 11, t); w.ring(c + UP * 42 * k, UP, 36 * k, 26 * k, 20 * k, 9, t)
    H = (250, 230, 190, 180, 150)[min(kind, 4)] * k
    w.rod([c + UP * 54 * k, c + UP * (H - 40 * k)], 40 * k, 40 * k, 40 * k, t, normal=Z, taper=lambda q: 1.25 - 0.45 * q); w.ring(c + UP * (H - 32 * k), UP, 36 * k, 13 * k, 18 * k, 9, W.BLUE)
    if kind == 0:
        w.plate(c + UP * (H + 20 * k), Z, UP, (16 * k, 15 * k, 74 * k), t); w.plate(c + UP * (H + 28 * k) + Z * 16 * k, Z, X, (15 * k, 13 * k, 50 * k), t)
    elif kind == 1:
        for j in range(6):
            g = math.tau * j / 6; w.plate(c + UP * (H + 4 * k) + on_(g, 0, 28 * k), on_(g, 0, 1), UP, (16 * k, 12 * k, 40 * k), t)
    elif kind == 2:
        w.rod([c + UP * (H - 16 * k), c + UP * (H + 30 * k), c + UP * (H + 36 * k) + X * 50 * k], 44 * k, 30 * k, 40 * k, t, normal=Z)
        w.plate(c + UP * (H + 66 * k) - X * 6 * k, Z, UP, (13 * k, 12 * k, 26 * k), t)
    elif kind == 3:
        for j in range(4):
            g = math.tau * j / 4 + 0.4; w.plate(c + UP * (H + 6 * k) + on_(g, 0, 30 * k), on_(g, 0, 1), UP, (30 * k, 16 * k, 42 * k), t)
    else:
        ball(w, c + UP * (H + 6 * k), 30 * k, UP, t, 22 * k, 13 * k)


def figures(w):
    n = 8; A0, A1 = math.pi / 2 + 0.72, math.pi / 2 + math.tau - 0.72
    for i in range(n):
        a = A0 + (A1 - A0) * (i + 0.5) / n; o, s = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1); b = on_(a, -380, 850); t = (RUBY, JADE, GOLD)[i % 3]
        w.part = "niche"
        for e in (-1, 1):
            w.rod([b + s * 196 * e - UP * 60, b + s * 196 * e + UP * 290], 34, 46, 58, W.BLUE, normal=o)
        w.rod([b + UP * 290 + (s * math.cos(g) + UP * math.sin(g)) * 196 for g in np.linspace(0, math.pi, 13)], 34, 46, 52, GOLD, normal=o)
        w.part = "stand"
        w.ring(b - UP * 40, UP, 118, 44, 20, 17, t); w.ring(b - UP * 12, UP, 78, 14, 78, 13, W.BLUE)
        c = b
        w.part = "clockwork figure"
        if i in (2, 5):                                              # the duck and the swan
            w.rod([c - s * 84 + UP * 60, c + UP * 56, c + s * 74 + UP * 70], 96, 82, 46, t if i == 2 else W.BLUE, normal=UP, taper=lambda q: 0.7 + 0.5 * math.sin(math.pi * q))
            top = 170 if i == 2 else 290
            w.rod([c + s * 74 + UP * 90, c + s * 96 + UP * (top * 0.62), c + s * 60 + UP * (top - 20), c + s * 84 + UP * top], 36, 34, 36, t if i == 2 else W.BLUE, normal=o); ball(w, c + s * 100 + UP * (top + 22), 34, UP, t if i == 2 else W.BLUE, 24, 13); w.rod([c + s * 134 + UP * (top + 16), c + s * 186 + UP * (top + 4)], 30, 16, 26, GOLD if t != GOLD else RUBY, normal=UP)
            for q in range(4):
                w.plate(c - s * (30 + 30 * q) + UP * (110 + 12 * q) + o * 50, W.unit(o + UP * 0.4), -s, (30, 10, 52), (JADE, GOLD)[q % 2])
            w.part = "dish of corn" if i == 2 else "glass water"
            w.ring(c + s * 150 + UP * 8 + o * 30, UP, 34, 13, 14, 10, GOLD)
        else:
            w.rod([c, c + UP * 60, c + UP * 122], 104, 96, 38, t, normal=o, taper=lambda q: 1.35 - 0.6 * q)
            w.rod([c + UP * 126, c + UP * 214], 72, 54, 40, W.BLUE, normal=o); ball(w, c + UP * 264, 44, UP, W.BLUE, 28, 15); w.ring(c + UP * 290, UP, 46, 22, 14, 11, t)
            for e in (-1, 1):
                w.plate(c + UP * 268 + o * 46 + s * 16 * e, o, UP, (11, 9, 17), t)
            hands = {0: ((70, -30, 80), (60, 20, 90)), 1: ((30, 40, 66), (96, 40, 66)), 3: ((-120, 110, 10), (120, 120, 10)), 4: ((-60, -10, 90), (60, 30, 90)), 6: ((-110, 90, 40), (90, -50, 60)), 7: ((40, 36, 66), (100, 36, 66))}[i]
            for e, (x, y, z) in zip((-1, 1), hands):
                sh = c + UP * 200 + s * 44 * e; w.rod([sh, sh * 0.5 + (c + UP * (200 + y) + s * x + o * z) * 0.5 - UP * 22, c + UP * (200 + y) + s * x + o * z], 22, 20, 36, t, normal=o)
            if i in (1, 7):
                w.part = "flute"; w.rod([c + UP * 246 + o * 62 - s * 4, c + UP * 238 + o * 72 + s * 150], 14, 14, 36, GOLD, normal=o)
            elif i == 0:
                w.part = "letter"; w.plate(c + UP * 150 + o * 100 + s * 40, W.unit(UP + o * 0.5), s, (74, 9, 96), W.BLUE); w.rod([c + UP * 170 + o * 90 + s * 66, c + UP * 262 + o * 80 + s * 100], 13, 7, 40, GOLD, normal=o)
                w.plate(c + UP * 128 + o * 100 + s * 30, UP, s, (110, 16, 190), RUBY if t != RUBY else JADE)
            elif i == 4:
                w.part = "drum"; w.ring(c + UP * 110 + o * 96, UP, 52, 62, 11, 13, RUBY if t != RUBY else GOLD); w.ring(c + UP * 144 + o * 96, UP, 30, 8, 44, 10, W.BLUE)
        w.part = "key in the back"
        q = c + UP * 130 - s * 150 + o * 20; w.rod([c + UP * 130 - s * 60 + o * 10, q], 14, 14, 40, GOLD, normal=o)
        for e in (-1, 1):
            w.ring(q + UP * 22 * e - s * 12, o, 21, 11, 11, 8, GOLD)


def works(w):
    """in sizes, from one that would do for a church"""
    m = 0
    for (y0, R, rs) in ((330, 900, (150, 88, 118, 64)), (560, 770, (112, 70, 134, 52)), (-520, 800, (74, 118, 58))):
        A0, A1 = math.pi / 2 + 0.56, math.pi / 2 + math.tau - 0.56; a = A0 + 0.08
        while a < A1:
            r = rs[m % len(rs)]; a += 1.12 * r / R; y = y0 + (r - 90) * 0.4 * (-1) ** m; c = on_(a, y, R); m += 1
            if a < A1 and np.linalg.norm(c) + r < 1140:
                w.part = "big wheel" if r > 100 else "wheel"
                cog(w, c, W.unit(c * np.array([1, 0.55, 1])), r, (GOLD, W.BLUE, RUBY, W.BLUE, JADE)[m % 5], turn=0.3 * m, spokes=4 + m % 3)
            a += 1.12 * r / R
    w.part = "key on a hook"
    for i in range(30):
        a = math.pi / 2 + 0.72 + (math.tau - 1.44) * i / 29; c = on_(a, 178 - 20 * (i % 2), 905); o, s = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1); t = (GOLD, JADE, RUBY)[i % 3]
        w.ring(c, o, 22, 12, 11, 8, t); w.rod([c - UP * 26, c - UP * 88], 11, 11, 32, t, normal=o); w.plate(c - UP * 78 + s * 14, o, s, (22, 9, 18), t)
    w.part = "spring"
    for (x, z, y1, t) in ((-470, 420, 760, JADE), (420, 470, 780, RUBY), (30, -560, 800, JADE)):
        P = [np.array([x + (34 + 30 * q) * math.cos(17 * q), y1 - 330 * q, z + (34 + 30 * q) * math.sin(17 * q)]) for q in np.linspace(0, 1, 46)]; w.rod([p for p in P if np.linalg.norm(p) > 600], 26, 9, 34, t, normal=UP)
    w.part = "chequered floor"
    for i in range(-7, 8):
        for j in range(-7, 8):
            x, z = 112.0 * i, 112.0 * j
            if 200 < math.hypot(x, z) < 800:
                w.plate(np.array([x, -712.0, z]), UP, X, (104, 16, 104), W.BLUE if (i + j) % 2 else (RUBY if (i * 3 + j) % 4 else JADE))
    w.part = "chessman as tall as a man"
    for i, (a, kind) in enumerate(((0.62, 2), (1.16, 0), (2.02, 1), (2.56, 3), (3.5, 4), (4.3, 2), (5.1, 0), (5.8, 4))):
        chessman(w, on_(a, -696, 690), kind, 1.0 if i in (1, 2) else 1.15, (JADE, GOLD)[i % 2])


def build(w):
    famous(w)
    figures(w)
    works(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "brass case", "band with rivets", "door ajar", "somebody in there", "enormous key", "tray with chessmen", "niche", "stand", "clockwork figure", "dish of corn", "glass water", "letter", "drum", "flute", "key in the back", "big wheel", "wheel", "key on a hook", "spring", "chequered floor", "chessman as tall as a man")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gears", "membrane": "Robot", "cytoplasm": ("Assemblyline", "streams"), "sky": "Smoke"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
