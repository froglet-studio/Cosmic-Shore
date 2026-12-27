"""The inside of a bonfire, at twenty to seven, before anybody has got the matches out."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "donotlightityet"
SEED = 5054
NAME = "Do Not Light It Yet"
DESCRIPTION = "They have been building it since half term. It is as high as a house. There are two sheds in it, and a wardrobe, and a door, and somebody's piano stool, and all of last winter, and right on the top there is a man made of trousers. From the outside it is only a heap. But from the inside it is dry, and it is dark, and there are leaves right up to the ceiling, and it is far and away the best bedroom in the parish. Mrs. Prickett could not believe that it was free. She moved in on Tuesday. She has done a room for each of the children, and she has eaten four hundred slugs, and she has said good night until April. There is a rule in the village, and it is older than the church. Before you light it, you get down on your knees in the mud, all of you, in your good coats, with a torch, and you have a look. The core is Mrs. Prickett. There is a very bright light in her bedroom. She is going to say something about it in a minute."
ORIGIN = {
    "maker": "a whole village and one long wet summer",
    "today": "if you have not looked underneath then you have not finished",
    "needs": "a tall round heap of branches seen from the inside, hundreds and hundreds of sticks leaning in together to a point, planks and broken chairs and a door and a wardrobe and half of a bed stuck in it, drifts of dry leaves, a man made of old clothes sitting on the top with a turnip for a head, four small hedgehogs rolled up in a row, mushrooms, beams from torches coming in between the sticks, a ring of faces on their hands and knees looking in, and in the middle a big hedgehog under a quilt of leaves, opening one eye",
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


def prickett(w):
    """She is going to say something about it in a minute."""
    w.part = "fur"
    def face(x, y):
        return (x / 0.74) ** 2 + ((y + 0.10) / 0.52) ** 2 < 1
    def skin_(x, y, d):
        if d @ FACE > 0 and face(x, y):
            for e in (-1, 1):
                if math.hypot(x - 0.32 * e, y - 0.10) < 0.12:
                    return None
            return W.BLUE
        return None
    coat(w, skin_, 1300, 490)
    w.part = "spine"
    i = 0
    for d in W.fibonacci(620):
        d = np.array(d)
        i += 1
        x, y = math.asin(max(-1, min(1, d @ X))), math.asin(max(-1, min(1, d[1])))
        if d @ FACE > 0 and face(x * 0.94, y * 0.94) or d[1] < -0.62:
            continue
        f = W.unit(d + 0.55 * W.unit(-FACE + UP * 0.2) + 0.18 * np.array([math.sin(3 * i), math.sin(5 * i), 0]))
        L = 104 + 26 * math.sin(2.7 * i)
        w.rod([d * 474, d * 474 + f * L, d * 474 + f * L * 1.55], 20, 17, 80, (RUBY, GOLD, RUBY)[i % 3], normal=np.cross(f, UP), taper=lambda t: 1.15 - 0.7 * t)
    w.part = "eye"
    round_eye(w, 0.32, 0.10, [(58, 20, GOLD), (32, 22, JADE)], 510)  # opening one
    P = [spot(FACE, -0.32 + 0.13 * math.cos(g), 0.11 - 0.05 * math.sin(g), 514)[0] for g in np.linspace(0, math.pi, 7)]
    w.rod(P, 22, 22, 26, RUBY, normal=FACE)
    for e in (-1, 1):
        P = [spot(FACE, (0.18 + 0.28 * t) * e, 0.31 - 0.05 * t * (1 if e > 0 else -1), 516)[0] for t in np.linspace(0, 1, 5)]
        w.rod(P, 22, 20, 30, GOLD, normal=FACE)
    w.part = "snout"
    p = FACE * 490 - UP * 80
    for q, R in enumerate((104, 84, 64, 48)):
        w.ring(p + FACE * 38 * q + UP * 7 * q, W.unit(FACE + UP * 0.2), R, 38, 21, int(math.tau * R / 42), W.BLUE)
    ball(w, p + FACE * 172 + UP * 30, 46, UP, RUBY, 24, 14)
    P = [spot(FACE, x, -0.44 + 0.10 * math.cos(6 * x), 512)[0] for x in np.linspace(-0.26, 0.26, 7)]
    w.rod(P, 20, 20, 32, RUBY, normal=FACE)
    w.part = "quilt"                                                 # leaves
    for q in range(170):
        g = 2.399 * q
        r = 330 + 330 * math.sqrt(q / 170)
        c = on_(g, -400 - 60 * (r - 330) / 330 + 60 * abs(math.sin(1.7 * q)), r)
        if np.linalg.norm(c) < 500:
            c = c * 520 / np.linalg.norm(c)
        w.plate(c, W.unit(UP + 0.7 * np.array([math.sin(3 * q), 0, math.cos(2 * q)])), W.unit(np.array([math.cos(q), 0.2, math.sin(q)])), (52, 11, 76), (GOLD, JADE, RUBY, GOLD)[q % 4])


def heap(w):
    """All of last winter."""
    w.part = "stick"
    n = 210
    for i in range(n):
        a = math.tau * (i * 0.618034 % 1.0)
        if math.sin(a) > 0.86:
            continue
        lay = i % 3
        b = a + 0.55 * math.sin(2.3 * i)
        r0 = 985 - 85 * lay
        P = [on_(a, -560, r0 if r0 < 940 else 940), on_(a + (b - a) * 0.35, -120, r0 + 10 * math.sin(i)), on_(a + (b - a) * 0.7, 320, r0 * 0.83), on_(b, 690, r0 * 0.50 + 40)]
        k = 1.1 - 0.25 * lay
        w.rod(P, 38 * k, 34 * k, 104, (W.BLUE, JADE, RUBY, W.BLUE, GOLD, W.BLUE, JADE)[i % 7], normal=on_(a, 0, 1), taper=lambda t: 1.15 - 0.6 * t)
        if i % 3 == 1:                                               # and a twig
            p = P[1] * 0.985
            f = W.unit(on_(a + math.pi / 2, 0, 1 if i % 2 else -1) + UP * 0.9)
            w.rod([p, p + f * 90, p + f * 150 + UP * 30], 15, 14, 48, JADE if i % 2 else W.BLUE, normal=on_(a, 0, 1), taper=lambda t: 1.1 - 0.5 * t)


def things_in_it(w):
    w.part = "door"
    o = on_(3.02, 0, 1); v = np.cross(UP, o); c = on_(3.02, -90, 790)
    u = W.unit(UP + v * 0.22 - o * 0.12); v = W.unit(np.cross(u, o))
    for q in range(4):
        for j in range(3):
            w.plate(c + u * (q - 1.5) * 116 + v * (j - 1) * 84, o, u, (76, 18, 108), JADE if (q + j) % 2 else GOLD)
    ball(w, c - o * 26 + v * 100, 17, UP, RUBY, 14, 9)
    w.part = "chair"
    for a, y, t, tilt in ((0.22, -190, RUBY, 0.5), (3.75, 160, GOLD, -0.6), (5.75, 190, JADE, 0.8), (4.75, -260, RUBY, 0.3)):
        o = on_(a, 0, 1); c = on_(a, y, 760)
        u = W.unit(UP + np.cross(UP, o) * tilt); s = W.unit(np.cross(u, o)); g = np.cross(s, u)
        for q in (-1, 0, 1):
            w.plate(c + s * 46 * q, u, g, (41, 16, 122), t)
        for e in (-1, 1):
            w.rod([c + s * 58 * e + g * 54, c + s * 58 * e + g * 60 + u * 180], 19, 19, 44, t, normal=g)
            for f in (-1, 1):
                w.rod([c + s * 54 * e + g * 50 * f - u * 12, c + s * 60 * e + g * 56 * f - u * 116], 18, 18, 48, t, normal=g)
        for q in range(2):
            w.plate(c + g * 60 + u * (110 + 56 * q), g, s, (32, 14, 106), W.BLUE)
    w.part = "bedstead"
    o = on_(5.25, 0, 1); v = np.cross(UP, o); c = on_(5.25, -40, 790)
    for q in range(9):
        w.rod([c + v * (q - 4) * 40 - UP * 120, c + v * (q - 4) * 40 + UP * (100 + 50 * math.cos((q - 4) * 0.36))], 13, 13, 54, GOLD, normal=o)
    P = [c + v * x + UP * (112 + 58 * math.cos(x / 112)) for x in np.linspace(-176, 176, 11)]
    w.rod(P, 26, 24, 38, GOLD, normal=o)
    w.rod([c - v * 176 - UP * 130, c + v * 176 - UP * 130], 24, 22, 60, GOLD, normal=o)
    w.part = "man of trousers"
    c = np.array([0.0, 830.0, 60.0])
    person(w, c, UP, Z, RUBY, legs=JADE, k=1.6, arms=((0.0, 0.3), (0.0, 0.3)))
    w.part = "children"                                              # one each
    for i in range(4):
        c = on_(2.62 + 0.30 * i, -560, 690 + 20 * (i % 2)) if i < 2 else on_(0.52 - 0.30 * (i - 2), -560, 700)
        ball(w, c, 58, UP, GOLD, 28, 13, tall=0.85)
        for q in range(26):
            d = np.array(list(W.fibonacci(26))[q])
            if d[1] < -0.3:
                continue
            w.rod([c + d * 62, c + d * 108], 12, 11, 40, RUBY, normal=np.cross(d, X + 0.1 * UP), taper=lambda t: 1.1 - 0.6 * t)
    w.part = "torch"
    for i, a in enumerate((2.45, 0.70, 0.02, 3.25, 4.0, 5.55)):
        c = on_(a, -600, 900)
        g = -on_(a, 0, 1)
        person(w, c, W.unit(UP * 0.55 + g), W.unit(g - UP * 0.2), (JADE, RUBY, GOLD)[i % 3], legs=W.BLUE, k=2.0, arms=((0.8, 0.6), (0.8, 0.6)))
        p = c + g * 200 + UP * 130
        s = np.cross(UP, g)
        for q in range(5):
            h = math.tau * q / 5
            e = s * math.cos(h) + UP * math.sin(h)
            end = p + g * 150 + e * 64 + UP * 40
            if np.linalg.norm(end) > 640:
                w.rod([p + e * 14, end], 9, 9, 62, GOLD, normal=e)


def build(w):
    prickett(w)
    things_in_it(w)
    heap(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "fur", "spine", "eye", "snout", "quilt", "stick", "door", "chair", "bedstead", "man of trousers", "children", "torch", "floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Campfires", "membrane": "Starbursts", "cytoplasm": ("Kindling", "clumps"), "sky": "Bonfires"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Longhorn", "element": "Mass", "count": 4},
    {"species": "Earwig", "element": "Time", "count": 4},
    {"species": "Isopod", "element": "Charge", "count": 2},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
