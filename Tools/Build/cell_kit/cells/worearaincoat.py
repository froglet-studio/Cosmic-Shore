"""A glasshouse in a garden in Paris, in July 1827, and everybody has come."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "worearaincoat"
SEED = 5173
NAME = "She Had a Raincoat Made"
DESCRIPTION = "The ruler of Egypt wanted to be friends with the king of France, so he sent him a giraffe. She came down the Nile, and she came over the sea in a ship with a hole cut in the deck for her neck. There had not been one in France before. Nobody knew how you got a giraffe to Paris. In the end she walked. It is five hundred and fifty miles. A professor went with her, and he was not very well, and he walked all of the way too. She had three cows, because she only drank milk. She had a raincoat made, in two parts, with the king's flowers on, and she had some boots. In Lyon there were thirty thousand people in the square, and she looked at every one of them, and then she licked a horse. It took forty-one days. The king fed her rose petals out of his hand. After that everybody went mad. There was giraffe wallpaper, and giraffe soap, and giraffe gingerbread, and the ladies had their hair done so high, like a giraffe, that they had to sit on the floor of the carriage. She lived there for eighteen years. A man called Atir slept up a ladder by her head, and brushed her every night. The core is the giraffe. She is having a look at you. She has just thought of something, but she is not going to say."
ORIGIN = {
    "maker": "somebody who wanted to be friends",
    "today": "if it is too tall then cut a hole in the deck",
    "needs": "a round glasshouse with thin iron ribs and panes and palm trees, a giraffe whose neck goes up past the lamps, with patches and small horns and long eyelashes and a raincoat with gold flowers on and a collar, a bed up a ladder with a man in a turban holding a brush, three cows, a king with rose petals in his hand, ladies with hair piled up as high as chimneys, a professor with his boots off, a ship with a hole in the deck, balloons and plates and fans with giraffes on them for sale, and in the middle her enormous spotted side",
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



FL = -720.0


def giraffe(w):
    """She has just thought of something, but she is not going to say."""
    r = np.random.default_rng(19); cen = np.array(list(W.fibonacci(30))) + r.normal(0, 0.085, (30, 3)); cen /= np.linalg.norm(cen, axis=1)[:, None]
    w.part = "spotted side"
    coated = lambda d: d[0] < -0.28 + 0.05 * math.sin(6 * d[1])
    for d in W.fibonacci(2300):
        q = np.sort(cen @ d)[::-1]
        if coated(d):
            continue
        line_ = q[0] - q[1] < 0.052
        w.plate(d * (488 if line_ else 502), d, np.cross(UP, d) if abs(d[1]) < 0.96 else X, (38, 12 if line_ else 17, 42), W.BLUE if line_ else GOLD)
    w.part = "raincoat"
    for d in W.fibonacci(1100):
        if coated(d):
            w.plate(d * 512, d, np.cross(UP, d) if abs(d[1]) < 0.96 else X, (58, 13, 60), JADE)
    for k in range(40):
        g = math.tau * k / 40; x = -0.27; R = math.sqrt(1 - x * x); d = np.array([x + 0.05 * math.sin(6 * R * math.sin(g)), R * math.sin(g), R * math.cos(g)]); d = W.unit(d); w.plate(d * 530, d, np.cross(X, d), (34, 24, 74), RUBY)
    w.part = "king's flower on the raincoat"
    for q in range(26):
        d = W.unit(np.array([-0.62 - 0.0 * q, 0.85 * math.sin(2.39996 * q) * math.sqrt((q + 0.5) / 26), 0.85 * math.cos(2.39996 * q) * math.sqrt((q + 0.5) / 26) + 0.25]))
        if not coated(d) or d[0] > -0.36:
            continue
        s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 526; w.plate(c + u * 14, d, u, (13, 13, 44), GOLD); w.plate(c - u * 16, d, s, (10, 13, 40), GOLD)
        for e in (-1, 1):
            w.plate(c + s * 21 * e + u * 8, d, u - s * e * 0.55, (11, 13, 32), GOLD)
    w.part = "leg"
    for x, z in ((-250, 180), (270, 200), (-230, -220), (260, -200)):
        P = [np.array([x * (1 + 0.0 * t), -470 - 235 * t, float(z)]) for t in np.linspace(0, 1, 5)]
        for q in range(4):
            c = (P[q] + P[q + 1]) / 2
            if float(np.linalg.norm(c)) > 500:
                w.ring(c, UP, 40 - 3 * q, 54, 22, 10, GOLD if q < 2 else W.BLUE)
    w.part = "neck"
    P = [np.array([330 + 150 * t + 20 * math.sin(3 * t), 380 + 470 * t, 90.0 + 60 * t]) for t in np.linspace(0, 1, 9)]
    for q in range(8):
        a, b = P[q], P[q + 1]; ax = W.unit(b - a); s, v = W.tangent_pair(ax); R = 118 - 8.5 * q; m = 12; L = float(np.linalg.norm(b - a))
        for k in range(m):
            g = math.tau * (k + 0.5 * (q % 2)) / m; o = s * math.cos(g) + v * math.sin(g); w.plate((a + b) / 2 + o * R, o, ax, (math.tau * R / m * 0.92, 20, L * 0.93), W.BLUE if (k + 2 * q) % 4 == 0 else GOLD)
        w.plate((a + b) / 2 + W.unit(X - Z * 0.4 + UP * 0.1) * (R + 24), np.cross(ax, Z), ax, (13, 34, L * 0.9), RUBY)
    w.part = "head"
    c = P[-1] + UP * 30; f = W.unit(Z * 0.8 - X * 0.42 - UP * 0.10); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for q in range(5):
        R = (70, 68, 56, 48, 46)[q]; w.ring(c + f * (-30 + 38 * q) - u * 5 * q, f, R, 35, 20, 13, GOLD if q < 3 else W.BLUE)
    for R in (14, 38):
        w.ring(c + f * 148 - u * 20, f, R, 13, 22, max(6, int(R / 4)), W.BLUE)
    for e in (-1, 1):
        w.rod([c + u * 72 + s * 24 * e - f * 20, c + u * 126 + s * 30 * e - f * 26], 17, 17, 32, GOLD, normal=f); ball(w, c + u * 146 + s * 32 * e - f * 28, 17, u, RUBY, 13, 9)
        w.rod([c + u * 50 + s * 70 * e - f * 20, c + u * 66 + s * 128 * e - f * 30], 40, 13, 34, GOLD, normal=f, taper=lambda t: 1.1 - 0.5 * t)
        d = W.unit(s * e + f * 0.5 + u * 0.25); q = c + d * 82 + f * 6; w.ring(q, d, 19, 13, 14, 9, RUBY); w.plate(q + d * 2, d, u, (15, 12, 15), W.BLUE)
        for z in (-1, 0, 1):
            w.plate(q + u * 32 + f * 13 * z + d * 14, f, u + d * 0.8, (5, 6, 24), RUBY)
        w.ring(c + f * 158 + s * 17 * e - u * 6, f, 8, 13, 7, 6, RUBY)


def house(w):
    n = 32
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1)
        if math.sin(a) > 0.76:
            continue
        for j in range(11):
            y = -640 + 122 * j; R = min(1010, math.sqrt(1100 ** 2 - (abs(y) + 60) ** 2) - 16); R2 = min(1010, math.sqrt(max(1, 1100 ** 2 - (abs(y + 122) + 60) ** 2)) - 16); w.part = "pane of glass"
            if (k * 3 + j * 5) % 7 != 0:
                w.plate(on_(a, y, R), o, UP, (math.tau * R / n * 0.84, 7, 104), JADE if (k + 2 * j) % 9 == 0 else W.BLUE)
            w.part = "iron rib"; a2 = math.tau * k / n
            if k % 2 == 0:
                w.rod([on_(a2, y - 58, R - 4), on_(a2, y + 58, (R + R2) / 2 - 4)], 15, 30, 110, GOLD, normal=o)
            if j % 3 == 1:
                w.plate(on_(a, y - 61, R - 6), o, UP, (math.tau * R / n * 0.82, 20, 13), GOLD)
    w.part = "palm"
    for a, h in ((-0.42, 420), (math.pi + 0.42, 480), (-1.2, 380), (math.pi + 1.2, 440)):
        c = on_(a, FL, 860); w.rod([c + UP * h * t - on_(a, 0, 40 * t * t) for t in np.linspace(0, 1, 8)], 34, 34, 56, RUBY, normal=on_(a, 0, 1), taper=lambda t: 1.2 - 0.4 * t); top = c + UP * h - on_(a, 0, 40)
        for q in range(8):
            g = math.tau * q / 8; d = on_(g, 0, 1); w.rod([top + d * 190 * t + UP * (70 * t - 170 * t * t) for t in np.linspace(0.1, 1, 6)], 40, 9, 36, JADE, normal=UP, taper=lambda t: 1.2 - 0.8 * t)
    w.part = "floor"
    for R in range(80, 800, 86):
        m = int(math.tau * R / 100)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 86) % 2)) / m; w.plate(on_(a, FL - 13, R), UP, on_(a, 0, 1), (94, 15, 81), W.BLUE)


def people(w):
    w.part = "king with rose petals"
    p, f, u, s = man(w, np.array([-400.0, FL, 560.0]), W.unit(X * 0.7 + Z * 0.5), RUBY, 1.3, GOLD, ((0.95, 0.3), (0.4, -0.7)), W.BLUE)
    for q in range(8):
        g = math.tau * q / 8; w.plate(p(56 * math.cos(g), 372, 56 * math.sin(g)), f * math.cos(g) + s * math.sin(g), u, (34, 13, 34 if q % 2 else 60), GOLD)
    for q in range(6):
        w.plate(p(150 + 14 * (q % 3), 240 + 12 * q, 50 + 14 * (q % 2)), W.unit(u + f * 0.4 * (q % 3 - 1)), f, (15, 7, 19), RUBY)
    for x, z, t, h in ((440, 560, JADE, 5), (660, 260, RUBY, 6), (-660, 200, JADE, 6)):
        w.part = "lady with tall hair"; c = np.array([float(x), FL, float(z)]); f = W.unit(-c * np.array([1, 0, 1]) + Z * 500); s = np.cross(UP, f)
        for j in range(5):
            w.ring(c + UP * (22 + 42 * j), UP, (112, 98, 78, 54, 36)[j], 39, 15, (19, 17, 14, 11, 9)[j], t if j % 2 == 0 else W.BLUE)
        w.ring(c + UP * 238, UP, 42, 44, 28, 10, t); ball(w, c + UP * 292, 33, UP, GOLD, 20, 11)
        for j in range(h):
            w.ring(c + UP * (330 + 30 * j) + s * 6 * math.sin(j), UP, 38 - 3 * j, 28, 15, max(6, 10 - j // 2), RUBY if t == JADE else JADE)
        for e in (-1, 1):
            w.rod([c + UP * 252 + s * 46 * e, c + UP * 196 + s * 74 * e + f * 24, c + UP * 206 + s * 40 * e + f * 74], 22, 22, 42, t, normal=UP)
    w.part = "cow"
    for x, z, a in ((190, 720, 2.6), (-150, 760, 0.4), (30, 690, 1.6)):
        c = np.array([float(x), FL, float(z)]); f = on_(a, 0, 1); s = np.cross(UP, f)
        for a_ in (-1, 1):
            for b_ in (-1, 1):
                w.rod([c + f * 44 * a_ + s * 20 * b_ + UP * 4, c + f * 42 * a_ + s * 20 * b_ + UP * 56], 17, 17, 25, W.BLUE, normal=f)
        for q in range(4):
            w.ring(c + f * (-48 + 32 * q) + UP * 90, f, 38, 29, 16, 9, RUBY if q % 2 else W.BLUE)
        w.rod([c + f * 74 + UP * 104, c + f * 116 + UP * 90], 38, 36, 22, RUBY, normal=UP)
        for e in (-1, 1):
            w.plate(c + f * 80 + UP * 130 + s * 26 * e, f, s, (9, 9, 28), GOLD)
    w.part = "bed up a ladder"
    c = np.array([720.0, 330.0, 120.0]); w.plate(c, UP, Z, (120, 17, 210), GOLD); w.plate(c + UP * 22, UP, Z, (108, 24, 196), RUBY)
    for e in (-1, 1):
        w.rod([np.array([690.0 + 26 * e, FL + 1040 * t * 0.97, 240.0 - 6 * t]) for t in np.linspace(0, 1, 17)], 14, 14, 58, GOLD, normal=Z)
    for q in range(13):
        w.rod([np.array([690.0 - 24, FL + 50 + 74 * q, 238.0]), np.array([690.0 + 24, FL + 50 + 74 * q, 238.0])], 10, 10, 44, GOLD, normal=UP)
    man(w, c + UP * 36 - Z * 20, W.unit(-X + Z * 0.2), JADE, 0.72, GOLD, ((0.95, 0.6), (0.4, 0.2)), W.BLUE)


def build(w):
    giraffe(w)
    people(w)
    house(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "spotted side", "raincoat", "king's flower on the raincoat", "leg", "neck", "head", "pane of glass", "iron rib", "palm", "floor", "king with rose petals", "lady with tall hair", "cow", "bed up a ladder")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Twobytwo", "cytoplasm": ("Barrowload", "whorl"), "sky": "Glasshouse"}
FLORA = [
    {"species": "Heliconia", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "BirdOfParadise", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "TravellersPalm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [
    {"species": "Rhino", "element": "Mass", "count": 4},
    {"species": "Hippo", "element": "Time", "count": 4},
    {"species": "Ladybird", "element": "Charge", "count": 2},
    {"species": "Macaw", "element": "Space", "count": 4},
]
HIVES = []
