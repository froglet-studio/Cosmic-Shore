"""A loft in a silk house, in the last week of May, with forty thousand people having their dinner."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "onlythesoundofeating"
SEED = 5034
NAME = "No, That Is Not the Rain"
DESCRIPTION = "You think it is raining. Everybody does. They go and look out of the window with a hand out. It is dry. It is them. There are forty thousand of them on the trays, and they are eating mulberry leaves, and each of them is only making a very small noise. They have been eating for twenty-six days and nights. When they came they were as big as a comma. Now they are as long as your finger, and they have grown out of four skins. They do not walk about. They do not look at the view. They will not eat anything else, not even lettuce, and they are upset by loud voices and by onions. So the family goes about in its socks. There is a girl called Mei who runs up with the leaves, and runs down, and runs up. On Thursday it will all go quiet. Everybody will stop and lift up their heads, and look a bit surprised, and begin to spin. The core is one of the trays' best eaters. It has not looked up yet. It has got half a leaf to go."
ORIGIN = {
    "maker": "a moth, who laid five hundred eggs and went away",
    "today": "if it goes quiet then stop and look",
    "needs": "tall racks of round flat trays all the way round and nine trays high, a heap of green leaves on every tray with bites out of them and fat pale worms on top, wooden frames of little square boxes with a white cocoon in each, a big wheel winding a thread off in a long shining line, a girl running up a ladder with a basket of leaves, a grandmother with a finger up listening, paper windows, roof beams, and in the middle the face of a silkworm with its cheeks full holding half a mulberry leaf in six small feet",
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


def eater(w):
    """It has not looked up yet."""
    w.part = "skin"
    m = 17
    for i in range(m):                                               # fat rolls, one behind another
        la = 1.48 - 2.96 * (i + 0.5) / m
        n = max(6, int(math.tau * math.cos(la) * 492 / 62))
        for k in range(n):
            g = math.tau * (k + 0.5 * (i % 2)) / n
            # rolls go round the line from front to back
            d = FACE * math.sin(la) + (UP * math.cos(g) + X * math.sin(g)) * math.cos(la)
            x, y = d @ X, d[1]
            if d @ FACE > 0:
                if any(math.hypot(x - 0.42 * e, y - 0.30) < 0.17 for e in (-1, 1)):
                    continue
                if math.hypot(x / 0.26, (y + 0.06) / 0.20) < 1:
                    continue
            o = W.unit(d - FACE * (0.30 if i % 2 else -0.30))
            t = GOLD if i % 2 and i > 4 else W.BLUE
            w.plate(d * (496 if i % 2 else 480), o, FACE - d * (d @ FACE), (57, 16, 86), t)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.42 * e, 0.30, [(92, 26, RUBY), (60, 24, W.BLUE), (30, 22, RUBY)], 520)
        P = [spot(FACE, (0.24 + 0.36 * t) * e, 0.53 + 0.05 * math.sin(math.pi * t), 522)[0] for t in np.linspace(0, 1, 6)]
        w.rod(P, 26, 22, 34, RUBY, normal=FACE)
    w.part = "jaw"                                                   # sideways, as they do
    for e in (-1, 1):
        for q in range(4):
            p, n = spot(FACE, (0.21 - 0.045 * q) * e, 0.06 - 0.10 * q, 545 + 14 * math.sin(q))
            w.plate(p, W.unit(n + X * 0.4 * e), UP, (86, 44, 50), RUBY)
        ball(w, spot(FACE, 0.46 * e, -0.10, 500)[0], 74, UP, GOLD, 30, 14)
    w.part = "leaf"                                                  # half a leaf to go
    p = FACE * 600 - UP * 190
    f = W.unit(FACE * 0.45 - UP * 1.0)
    s = X
    n = W.unit(np.cross(s, f))
    for q in range(8):
        y = (q - 0.3) * 44
        half = 210 * math.sin(math.pi * min(1, (q + 1.5) / 9.3)) ** 0.7
        m = int(half / 40)
        for k in range(-m, m + 1):
            x = k * 42
            if math.hypot(x - 20, y + 30) < 104 or math.hypot(x + 150, y - 20) < 70:
                continue                                             # bites
            w.plate(p + s * x + f * (y - abs(x) * 0.18) + n * 0.0007 * x * x, W.unit(n + s * 0.002 * x), W.unit(f + s * 0.4 * np.sign(k)), (38, 13, 39), GOLD if k == 0 else JADE)
    w.rod([p + f * 320, p + f * 380 + X * 14, p + f * 440 + X * 44], 20, 20, 40, GOLD, normal=n)
    w.part = "foot"
    for e in (-1, 1):
        for q in range(3):
            b = spot(FACE, 0.30 * e, -0.50 - 0.16 * q, 500)[0]
            t_ = p + X * (120 - 22 * q) * e + f * (110 + 62 * q)
            w.rod([b, (b + t_) / 2 + X * 44 * e, t_], 34, 30, 40, RUBY, normal=FACE, taper=lambda t: 1.2 - 0.5 * t)


def tray(w, c, o, i, R=118):
    """One tray, with dinner on it."""
    w.ring(c, UP, R, 46, 11, 15, RUBY)
    v = np.cross(UP, o)
    for q in range(5):
        w.plate(c - UP * 14 + v * (q - 2) * 44, UP, o, (40, 10, 2 * math.sqrt(max(1, (R - 14) ** 2 - ((q - 2) * 44) ** 2))), W.BLUE)
    for q in range(7):
        g = 2.399 * q + i
        r = 34 * math.sqrt(q + 0.3)
        w.plate(c + UP * (9 + 5 * (q % 2)) + v * r * math.cos(g) + o * r * math.sin(g), W.unit(UP + 0.3 * v * math.sin(3 * q + i)), v * math.cos(g + 0.6) + o * math.sin(g + 0.6), (38, 13, 54), JADE)
    for q in range(3):
        g = 2.1 * q + 0.7 * i
        b = c + UP * 34 + v * 52 * math.cos(g) + o * 52 * math.sin(g)
        f = v * math.cos(g + 1.2) + o * math.sin(g + 1.2)
        for j in range(4):
            w.plate(b + f * (j - 1.5) * 21 + UP * 7 * (j % 2), UP, f, (23, 21, 18), RUBY if j == 3 else W.BLUE)


def loft(w):
    w.part = "tray"
    i = 0
    A = [math.pi / 2 + 0.72 + (math.tau - 1.44) * k / 13 for k in range(14)]
    for k, a in enumerate(A):
        if k % 4 == 2:
            continue
        o = on_(a, 0, 1)
        for y in (-480, -330, -180, -30, 120, 270, 420):
            tray(w, on_(a, y, 890), o, i)
            i += 1
    w.part = "post"
    for k, a in enumerate(A):
        if k % 4 == 2:
            continue
        for e in (-1, 1):
            for r in (800, 980):
                P = on_(a + e * 118 / r, 0, r)
                lim = math.sqrt(1160 ** 2 - r * r)
                w.rod([P - UP * min(lim, 560), P + UP * min(lim, 520)], 17, 17, 88, GOLD, normal=on_(a, 0, 1))
    w.part = "cocoon"                                                # by Friday
    for k, a in enumerate(A):
        if k % 4 != 2:
            continue
        o, v = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        for q in range(9):
            y = -440 + 104 * q
            c = on_(a, y, 920)
            for j in range(-2, 3):
                b = c + v * 78 * j
                w.plate(b - UP * 52, UP, v, (56, 12, 74), W.BLUE)
                w.plate(b + v * 39, v, UP, (56, 12, 86), W.BLUE)
                if (q + j) % 5 == 0:
                    continue
                f = W.unit(v + UP * 0.5 * (1 if (q + j) % 2 else -1))
                for z, R in ((-21, 13), (0, 20), (21, 13)):
                    w.ring(b + f * z - o * 6, f, R, 20, 11, 6, GOLD if (q * 3 + j) % 7 else JADE)
    w.part = "wheel"
    c = np.array([-560.0, -330.0, 560.0])
    ax = W.unit(np.array([0.5, 0, 0.75]))
    s = np.cross(UP, ax)
    for e in (-1, 1):
        w.ring(c + ax * 34 * e, ax, 130, 40, 15, 20, RUBY)
        w.rod([c + ax * 60 * e, c + ax * 60 * e - UP * 260 + s * 60], 24, 24, 52, GOLD, normal=ax)
    for q in range(8):
        g = math.tau * q / 8
        d = UP * math.cos(g) + s * math.sin(g)
        w.rod([c + d * 24, c + d * 118], 14, 14, 46, GOLD, normal=ax)
        w.plate(c + d * 138, d, ax, (38, 12, 76), W.BLUE)
    for j in range(4):                                               # one thread, and it is very long
        P = [c + UP * 138 + (np.array([560.0 - 40 * j, 330 + 20 * j, 560.0]) - c - UP * 138) * t + UP * 520 * math.sin(math.pi * t) + UP * 9 * j for t in np.linspace(0, 1, 20)]
        P = [p if np.linalg.norm(p) > 660 else p * 660 / np.linalg.norm(p) for p in P]
        w.rod(P, 9, 9, 52, W.BLUE if j % 2 else JADE, normal=UP)
    w.part = "Mei"
    c = np.array([600.0, -250.0, 500.0])
    g = W.unit(np.array([0.7, 0, -0.5]))
    s = np.cross(UP, g)
    for e in (-1, 1):
        w.rod([c + s * 34 * e + g * 44 - UP * 420, c + s * 34 * e + g * 74 + UP * 300], 15, 15, 58, GOLD, normal=g)
    for q in range(13):
        w.plate(c + g * (44 + 2.2 * q) + UP * (-390 + 54 * q), g, s, (13, 12, 62), GOLD)
    person(w, c, UP, g, RUBY, legs=JADE, k=2.0, arms=((1.2, 0.8), (0.6, 0.9)))
    b = c + UP * 128 - g * 74
    for q in range(3):
        w.ring(b + UP * 25 * q, UP, 34 + 7 * q, 24, 12, 11, GOLD)
    for q in range(8):
        w.plate(b + UP * (76 + 8 * (q % 3)) + on_(2.4 * q, 0, 11 * math.sqrt(q)), W.unit(on_(2.4 * q, 1.4, 1)), on_(q, 0.2, 1), (34, 10, 46), JADE)
    w.part = "grandmother"
    c = np.array([170.0, -660.0, 700.0])
    person(w, c, UP, Z, JADE, legs=RUBY, k=2.3, arms=((0.4, 1.2), (0.5, -0.6)))
    ball(w, c + UP * 236, 20, UP, W.BLUE, 16, 9)
    w.part = "beam"
    for q in range(-4, 5):
        x = 190 * q
        h = 560 + 330 * (1 - abs(q) / 4.6)
        z = math.sqrt(max(1, 1150 ** 2 - x * x - h * h))
        w.rod([np.array([x, h, -z]), np.array([x, h, z * 0.86])], 38, 34, 118, GOLD if q % 2 == 0 else RUBY, normal=UP)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)


def build(w):
    eater(w)
    loft(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "skin", "eye", "jaw", "leaf", "foot", "tray", "post", "cocoon", "wheel", "Mei", "grandmother", "beam", "floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Moths", "membrane": "Insidethefridge", "cytoplasm": ("Webbing", "streams"), "sky": "Dawn"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Swallow", "element": "Space", "count": 4},
]
HIVES = []
