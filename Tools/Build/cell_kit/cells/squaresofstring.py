"""A ship full of jars at the bottom of the sea, and some people who are drawing all of it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "squaresofstring"
SEED = 4793
NAME = "Do Not Sneeze on Square Nine"
DESCRIPTION = "It was two days from home with four thousand jars of olive oil. It has been here ever since, and it was going quite well until these people came. They have put string over everything, in squares, and every square has got a number. They have twenty minutes each. They come down, they lie on nothing with a pencil that works under water, and they draw every single jar in their square, exactly where it is. Nobody touches. Nobody kicks. If you sneeze on square nine you can lose a whole Roman. They go up again to have their tea. In the evening they put all of the squares together on a big table, and there is always a jar that was not there yesterday. They have words about it. They think it is Peter. The core is one of the jars. It has got an octopus in it. She has been moving things. It is her house, and she does not care for how they have got it, and she has forty minutes every day when everybody is at tea."
ORIGIN = {
    "maker": "one storm, and a great deal of olive oil",
    "today": "if they are at tea then move a jar",
    "needs": "the sea floor inside a bowl of rock and weed with the ribs and planks of an old ship, long rows of two-handled jars stacked on their sides, others standing in the sand, a net of string in squares over them all on thin poles, eight divers hanging in the water with drawing boards, bubbles going up in strings, a basket on a rope with one jar in it, a bright boat's bottom far above, fish in a ring, and in the middle one huge jar on its side with an octopus looking out of it, holding a brush and a pencil",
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


def tenant(w):
    """She has been moving things."""
    w.part = "jar"                                                   # its neck is towards the way in
    a, b = W.tangent_pair(FACE)
    def clay(x, y, d):
        c = d @ FACE
        if c > 0.86:
            return None
        return GOLD if 0.70 < c or abs(c - 0.18) < 0.05 or abs(c + 0.40) < 0.05 else W.BLUE
    coat(w, clay, 1150, 492, along=lambda d: np.cross(FACE, d) + 1e-3 * X)
    w.part = "neck"
    for q, (R, t) in enumerate(((268, GOLD), (262, W.BLUE), (268, W.BLUE), (290, GOLD))):
        w.ring(FACE * (452 + 38 * q), FACE, R, 34, 22, 34, t)
    w.part = "handle"
    for e in (-1, 1):
        P = [FACE * (560 - 22 * q * (q < 5)) + X * e * (300 + 118 * math.sin(math.pi * q / 6)) - FACE * 34 * max(0, q - 1) for q in range(7)]
        P = [p if np.linalg.norm(p) > 540 else p * 540 / np.linalg.norm(p) for p in P]
        w.rod(P, 52, 40, 52, GOLD, normal=UP)
    w.part = "octopus"
    c = FACE * 520
    v = np.cross(X, FACE) * -1
    v = v if v @ UP > 0 else -v
    ball(w, c + v * 46 - FACE * 10, 158, v, RUBY, 42, 16, skip=lambda o: o @ FACE < -0.35)
    for e in (-1, 1):
        p = c + X * 74 * e + v * 118 + FACE * 118
        n = W.unit(FACE + v * 0.3 + X * 0.35 * e)
        for R, h, t in ((50, 20, GOLD), (28, 20, W.BLUE)):
            w.ring(p + n * 14, n, R, 20, h, max(7, int(math.tau * R / 26)), t)
        w.plate(p + n * 20, n, X, (15, 13, 52), JADE)
    w.part = "arm"
    for i, (g, L, wob) in enumerate(((-2.75, 1.25, 1), (-2.35, 1.0, -1), (-1.95, 0.8, 1), (-1.45, 0.8, -1), (-1.05, 0.9, 1), (-0.70, 1.05, -1), (-0.30, 1.35, 1))):
        o = X * math.cos(g) + v * math.sin(g)
        s = np.cross(FACE, o)
        P = []
        for q in range(9):
            t = q / 8
            P.append(c + FACE * (62 + 70 * math.sin(2.3 * t)) + o * (110 + 330 * L * t) + s * wob * 88 * math.sin(3.6 * t) * t)
        w.rod(P, 58, 36, 46, RUBY, normal=FACE, taper=lambda t: 1.15 - 0.85 * t)
        for q in range(2, 8):
            w.plate(P[q] + FACE * 24, FACE, o, (13, 9, 13), GOLD)
        if i in (0, 6):                                              # a brush, and a pencil
            e = P[-1]
            w.rod([e - v * 60 + FACE * 24, e + v * 120 + FACE * 24], 16, 14, 44, JADE if i else GOLD, normal=FACE)
            w.plate(e + v * 142 + FACE * 24, FACE, v, (30 if i == 0 else 15, 18, 38), W.BLUE if i else JADE)


def amphora(w, c, go, k, t, band=None):
    """Lying or standing: go is from its foot to its mouth."""
    go = W.unit(go)
    prof = ((-96, 10), (-70, 24), (-40, 36), (-8, 42), (24, 38), (50, 22), (74, 14), (96, 17))
    for (h, r) in prof:
        w.ring(c + go * h * k, go, r * k, 27 * k, 9 * k, 9 if r > 15 else 6, band if band is not None and h in (-8, 96) else t)
    a, _ = W.tangent_pair(go)
    s = W.unit(np.cross(go, W.unit(c)))
    for e in (-1, 1):
        w.rod([c + go * 86 * k + s * 17 * k * e, c + go * 84 * k + s * 44 * k * e, c + go * 40 * k + s * 40 * k * e], 9 * k, 9 * k, 22 * k, band if band is not None else t, normal=W.unit(c))


def cargo(w):
    w.part = "cargo"
    n = 0
    for j, (y, R) in enumerate(((-560, 850), (-720, 700))):
        m = (24, 17)[j]
        for k in range(m):
            a = math.tau * (k + 0.5 * j) / m
            if abs(math.sin(a) - 1) < 0.10:
                continue
            n += 1
            up = W.unit(-on_(a, y, R) * 0.4 + UP * 420)
            g = on_(a + math.pi / 2, 0, 1)
            tilt = (0.9 * math.sin(2.7 * n)) if n % 4 else 1.5
            go = W.unit(up * math.cos(tilt) + g * math.sin(tilt))
            amphora(w, on_(a, y, R), go, 1.12, (GOLD, RUBY, W.BLUE, GOLD, JADE)[n % 5], W.BLUE if n % 5 not in (2,) else GOLD)


def grid(w):
    """In squares, and every square has got a number."""
    w.part = "string"
    ring = [(-390, 905), (-470, 760), (-560, 610)]
    M = 22
    for y, R in ring:
        for k in range(M * 2):
            a, b = math.tau * k / (M * 2), math.tau * (k + 1) / (M * 2)
            w.rod([on_(a, y, R), on_(b, y, R)], 8, 8, 70, W.BLUE if y != -470 else GOLD, normal=UP)
    for k in range(M):
        a = math.tau * (k + 0.5) / M
        w.rod([on_(a, y, R) for y, R in ring], 8, 8, 66, GOLD, normal=on_(a + math.pi / 2, 0, 1))
        w.rod([on_(a, -390, 905), on_(a, -520, 925)], 14, 14, 62, RUBY, normal=on_(a, 0, 1))
        w.part = "number"
        c = on_(a, -372, 905)
        w.plate(c + UP * 20, on_(a, 0, 1), UP, (46, 9, 38), JADE if k % 2 else W.BLUE)
        w.part = "string"


def diver(w, c, go, face, t, k=1.7):
    """Flat on nothing, with a pencil that works under water."""
    p, f, u, s = loose(c, W.unit(-face), go)
    P = lambda a, b, z=0.0: p(a * k, b * k, z * k)
    limb(w, [P(-30, 0), P(0, 3), P(26, 0)], 14 * k, t, 19 * k)
    ball(w, P(50, 4), 14 * k, u, t, 14 * k, 6 * k)
    w.plate(P(58, -5), W.unit(f - u), s, (12 * k, 6 * k, 18 * k), GOLD)
    w.rod([P(-20, 22), P(24, 22)], 17 * k, 17 * k, 22 * k, GOLD if t != GOLD else JADE, normal=u)
    for e in (-1, 1):
        w.rod([P(-34, 0, 8 * e), P(-66, -3 + 8 * e, 11 * e), P(-94, 3 + 5 * e, 13 * e)], 10 * k, 10 * k, 24 * k, t, normal=u)
        w.rod([P(-98, 3 + 5 * e, 14 * e), P(-138, 5 + 14 * e, 18 * e)], 21 * k, 5 * k, 22 * k, JADE if t != JADE else RUBY, normal=u, taper=lambda q: 0.7 + 0.6 * q)
        w.rod([P(24, -4, 15 * e), P(40, -26, 18 * e), P(56, -32, 8 * e)], 8 * k, 8 * k, 20 * k, t, normal=u)
    w.plate(P(64, -36), W.unit(u + f * 0.5), s, (32 * k, 5 * k, 42 * k), W.BLUE)
    for q in range(6):
        ball(w, P(60 + 6 * math.sin(2 * q), 0) + UP * (46 + 44 * q) * k * 0.7, (6 + 1.6 * q) * k * 0.8, UP, W.BLUE, 10 * k, 5)


def people(w):
    w.part = "diver"
    for i, (a, y, R) in enumerate(((0.86, -120, 870), (0.22, -240, 820), (-0.55, -170, 850), (-1.35, -230, 800), (-2.10, -160, 850), (-2.75, -235, 820), (2.28, -110, 870))):
        g = on_(a + (1 if i % 2 else -1) * math.pi / 2, 0, 1)
        diver(w, on_(a, y, R), W.unit(g - UP * 0.35), W.unit(-UP + on_(a, 0, 1) * 0.25), (RUBY, JADE, GOLD)[i % 3])
    w.part = "lift"
    c = np.array([-760.0, 160.0, 330.0])
    amphora(w, c, UP, 1.1, RUBY, GOLD)
    for q in range(4):
        w.ring(c + UP * (-110 + 26 * q), UP, 62 + 7 * q, 20, 9, 14, GOLD if q % 2 else JADE)
    for k in range(4):
        o = on_(math.tau * k / 4 + 0.7, 0, 1)
        w.rod([c + o * 84 - UP * 34, c + o * 50 + UP * 110, c + UP * 230], 7, 7, 66, GOLD, normal=np.cross(UP, o))
    w.rod([c + UP * 230, c + UP * 400, c * 0.86 + UP * 640], 9, 9, 74, GOLD, normal=X)
    w.part = "boat"                                                  # where they have their tea
    for i in range(11):
        t = 2 * (i + 0.5) / 11 - 1
        b = 190 * math.sqrt(1 - t * t * 0.92)
        for e in (-1, 0, 1):
            w.plate(np.array([430 * t, 985 + 34 * abs(e) - 0.0, -60 + 0.62 * b * e]), W.unit(UP - Z * 0.45 * e), X, (0.58 * b, 24, 74), GOLD if e else RUBY)
    w.ring(np.array([-450.0, 960, -60]), X, 40, 16, 24, 9, JADE)
    w.part = "fish"
    for i in range(34):
        a = math.tau * i / 34
        y = 420 + 60 * math.sin(3 * a)
        if math.sin(a) > 0.86:
            continue
        g = W.unit(on_(a + math.pi / 2, 0.25 * math.cos(3 * a), 1))
        c = on_(a, y, 830 + 26 * (-1) ** i)
        t = JADE if i % 3 else GOLD
        w.plate(c, on_(a, 0, 1), g, (24, 13, 56), t)
        w.plate(c - g * 41, on_(a, 0, 1), UP, (18, 9, 36), t)


def bed(w):
    w.part = "rib"
    for i in range(9):
        x = -560 + 140 * i
        for e in (-1, 1):
            if e > 0 and abs(x) < 480:
                continue
            P = [np.array([x, -960 + 0.0005 * x * x + 560 * t ** 1.6, e * (260 + 560 * math.sin(math.pi / 2 * t))]) for t in np.linspace(0.1, 1.0 - 0.12 * (i % 3), 7)]
            P = [p if np.linalg.norm(p) < 1110 else p * 1110 / np.linalg.norm(p) for p in P]
            w.rod(P, 44, 38, 84, JADE if i % 2 else RUBY, normal=X, taper=lambda t: 1.1 - 0.4 * t)
    w.part = "sand"
    courses(w, lambda d, i, k: W.BLUE, lo=-1.35, hi=-0.12, base=1144, tall=88, wide=90, bump=lambda d: 26 + 24 * math.sin(15 * d[0] + 5 * math.sin(5 * d[2])))
    w.part = "weed"
    for i in range(30):
        a = math.tau * i / 30
        if math.sin(a) > 0.82:
            continue
        o = on_(a, 0, 1)
        g = on_(a + math.pi / 2, 0, 1)
        L = 340 + 260 * abs(math.sin(2.1 * i))
        P = [o * (1050 - 90 * t * t) + UP * (-120 + L * t) + g * 44 * math.sin(5 * t + i) for t in np.linspace(0, 1, 8)]
        P = [p if np.linalg.norm(p) < 1130 else p * 1130 / np.linalg.norm(p) for p in P]
        w.rod(P, 50, 12, 68, (JADE, W.BLUE, W.BLUE)[i % 3], normal=o, taper=lambda t: 1.1 - 0.8 * t)


def build(w):
    tenant(w)
    people(w)
    grid(w)
    cargo(w)
    bed(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "jar", "neck", "handle", "octopus", "arm", "cargo", "string", "number", "diver", "lift", "boat", "fish", "rib", "sand", "weed")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Krakenattack", "cytoplasm": ("Schoolroom", "rays"), "sky": "Silentrunning"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "CaveFish", "element": "Mass", "count": 4},
    {"species": "Isopod", "element": "Time", "count": 2},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Firefly", "element": "Space", "count": 4},
]
HIVES = []
