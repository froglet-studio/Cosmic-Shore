"""A shed made of glass at the bottom of a kitchen garden near Paris, in the summer of 1902."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, picture, seen, turned, line

KEY = "moonwasplaster"
SEED = 5190
NAME = "The Moon Has Asked for Five Minutes"
DESCRIPTION = "He was a magician, and he had a theatre. One day the handle on his camera stuck, in the street, for about a minute, and he unstuck it, and went on. When he looked at the film a bus turned into a hearse. He sat very still for some time. After that he sold his shoes. He built a house all made of glass, for the light, at the end of the vegetables, and he painted everything in it grey, because colours came out wrong, grey trees, grey cakes, grey ladies. He did the trap doors himself. He was in it himself, he was the professor, and the king, and the devil, and quite often he was seven people at the same table, all with the same nose. This is the biggest one that he ever did. It is about some astronomers who go to the moon in a shell. They get there. It gets the moon in the eye. That took all morning. The moon is a man called Monsieur something with plaster on his face, and they put him in a chair on rails, and pushed the chair at the camera, because the camera would not move. Then they stopped the handle. Then they stuck the rocket on. The core is the moon. He has been told that he can blink when it is over. Everybody in the world has seen this picture. He was paid a franc, and his lunch."
ORIGIN = {
    "maker": "a magician whose handle got stuck",
    "today": "if you stop the handle then you can change anything",
    "needs": "a long glass house with iron ribs and blinds half down and a wooden stage with trap doors, painted flat mountains and a painted flat sky with paper stars on strings and a lady sitting in one of them, five professors in pointed hats with umbrellas, a man with a wide moustache cranking a wooden camera on a stand, pots of grey paint, a cannon as long as the room, and in the middle the enormous round lumpy face of the moon with its mouth open and a rocket stuck in its right eye",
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



FL = -670.0
FACE = Z


def moon(w):
    """He has been told that he can blink when it is over."""
    r = np.random.default_rng(16); pits = [d for d in W.fibonacci(46) if not (d[2] > 0.62 and abs(d[0]) < 0.66 and d[1] > -0.62)]
    def skin_(x, y, d):
        m = max(float(d @ q) for q in pits)
        if m > 0.9905:
            return None
        if m > 0.978:
            return JADE
        return GOLD if d @ FACE > 0.12 else W.BLUE
    w.part = "face of the moon"
    coat(w, skin_, 2450, 490)
    w.part = "bottom of a crater"
    for q in pits:
        m = max(float(q @ p) for p in pits if p is not q)
        w.plate(q * 484, q, np.cross(UP, q) if abs(q[1]) < 0.96 else X, (52, 10, 52), W.BLUE)
    w.part = "good eye"
    round_eye(w, 0.31, 0.17, ((66, 22, W.BLUE), (42, 24, JADE), (17, 26, RUBY)), 518)
    for k in range(9):
        g = -1 + 2 * (k + 0.5) / 9; p, n = spot(FACE, 0.31 + 0.19 * g, 0.36 + 0.05 * (1 - g * g) - 0.03 * g, 522); w.plate(p, n, X + UP * -0.5 * g, (24, 26, 25), RUBY)
    w.part = "poor eye"
    e, n = spot(FACE, -0.31, 0.15, 500); t, v = W.tangent_pair(n)
    for R, c in ((104, RUBY), (128, GOLD)):
        w.ring(e + n * 20, n, R, 22, 21, int(R / 6), c)
    for k in range(7):
        g = math.tau * k / 7 + 0.3; o = t * math.cos(g) + v * math.sin(g); w.rod([e + n * 26 + o * 136, e + n * 34 + o * 178 - UP * 14], 20, 16, 38, W.BLUE, normal=n)
    for k in range(4):
        p, m = spot(FACE, -0.36 - 0.02 * k, -0.10 - 0.09 * k, 516); w.plate(p, m, UP, (26 - 3 * k, 24, 40), JADE)
    w.part = "rocket"
    ax = W.unit(n * 0.90 + UP * 0.30 - X * 0.42)
    for j in range(7):
        w.ring(e + ax * (34 + 50 * j), ax, (84, 86, 86, 84, 80, 74, 66)[j], 47, 17, 14, RUBY if j in (1, 5) else JADE)
    for R in (18, 48):
        w.ring(e + ax * 368, ax, R, 12, 27, max(6, int(R / 4.5)), GOLD)
    for k in range(4):
        g = math.tau * k / 4 + 0.6; s, u = W.tangent_pair(ax); o = s * math.cos(g) + u * math.sin(g); w.plate(e + ax * 330 + o * 108, np.cross(ax, o), ax, (56, 11, 92), RUBY)
    w.part = "nose"
    for k in range(6):
        g = k / 5; p, n_ = spot(FACE, 0.0, 0.12 - 0.27 * g, 522 + 48 * g); w.plate(p, n_, UP, (52 + 40 * g, 40, 30), GOLD)
    w.part = "mouth wide open"
    for k in range(20):
        g = math.tau * k / 20; p, n_ = spot(FACE, 0.235 * math.cos(g), -0.40 + 0.125 * math.sin(g), 520); q, _ = spot(FACE, 0.235 * math.cos(g + 0.1), -0.40 + 0.125 * math.sin(g + 0.1), 520); w.plate(p, n_, q - p, (24, 28, 37), RUBY)
    for k in range(5):
        p, n_ = spot(FACE, -0.13 + 0.065 * k, -0.325, 512); w.plate(p, n_, UP, (24, 20, 28), W.BLUE)
    w.part = "cheek"
    for z in (-1, 1):
        for k in range(8):
            g = 0.5 + 1.9 * k / 7; p, n_ = spot(FACE, z * (0.40 + 0.15 * math.sin(g)), -0.12 - 0.17 * (1 - math.cos(g)), 516); w.plate(p, n_, UP + X * -z * 0.4 * math.cos(g), (15, 22, 36), RUBY)


def shed(w):
    w.part = "glass"
    n = 32
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1)
        if math.sin(a) > 0.74:
            continue
        for j in range(10):
            y = -600 + 122 * j; R = min(1030, math.sqrt(1112 ** 2 - (abs(y) + 62) ** 2) - 14)
            if (k * 5 + j * 3) % 11 == 0:
                continue
            w.plate(on_(a, y, R), o, UP, (math.tau * R / n * 0.86, 7, 108), JADE if (k + 3 * j) % 13 == 0 else W.BLUE)
    w.part = "iron rib"
    for k in range(0, 32, 2):
        a = math.tau * k / 32
        if math.sin(a) > 0.74:
            continue
        P = [on_(a, y, min(1020, math.sqrt(1112 ** 2 - y * y) - 46)) for y in np.linspace(-660, 640, 15)] + [on_(a, 700, 780), on_(a, 790, 660), on_(a, 860, 520)]; w.rod(P, 20, 22, 84, GOLD, normal=on_(a, 0, 1))
    w.part = "blind half down"
    for q, a in enumerate((-0.16, -0.72, math.pi + 0.16, math.pi + 0.72)):
        o = -on_(a, 0, 1); t = np.cross(UP, o)
        for j in range(6):
            w.plate(on_(a, 520 - 44 * j, 960), W.unit(o + UP * 0.3), t, (39, 9, 250), RUBY)
    w.part = "stage"
    for i in range(-8, 9):
        h = math.sqrt(max(0, 800 ** 2 - (94 * i) ** 2)); m = max(1, int(h / 128))
        for j in range(-m, m):
            trap = (i in (-3, 3)) and j in (3, 4)
            w.plate(np.array([94.0 * i, FL - 13 - (26 if trap else 0), 128.0 * (j + 0.5)]), UP, Z, (88, 14, 122), RUBY if trap else W.BLUE)


def scenery(w):
    w.part = "painted mountain"
    for e in (-1, 1):
        for q, (x, z, h) in enumerate(((620, -330, 560), (800, -120, 430), (430, -640, 640))):
            f = W.unit(Z + X * -0.5 * e); s = np.cross(UP, f)
            for j in range(int(h / 62)):
                y = FL + 31 + 62 * j; half = (1 - (62 * j) / h) * 210 * (1 + 0.2 * math.sin(3 * j + q)); m = max(1, round(2 * half / 66))
                for i in range(m):
                    p = np.array([x * e, y, z]) + s * (66 * (i - (m - 1) / 2) + 14 * math.sin(2 * j))
                    if float(np.linalg.norm(p)) < 1100:
                        w.plate(p, f, UP, (62, 10, 58), W.BLUE if j < h / 62 - 3 else JADE)
    w.part = "paper star on a string"
    for q in range(11):
        a = 0.45 - q * (math.pi + 0.9) / 10; y = 330 + 110 * (q % 3); c = on_(a, y, 730); f = W.unit(-on_(a, 0, 1) + Z * 0.5); s = np.cross(UP, f)
        for k in range(5):
            g = math.pi / 2 + math.tau * k / 5; o = s * math.cos(g) + UP * math.sin(g); w.rod([c + o * 16, c + o * 74], 32, 9, 30, GOLD, normal=f, taper=lambda t: 1.1 - 0.7 * t)
        w.rod([c + UP * 78, on_(a, 690, 700)], 5, 5, 56, W.BLUE, normal=f)
        if q in (2, 8):
            w.ring(c + UP * 74 + f * 24, UP, 24, 44, 12, 7, RUBY); ball(w, c + UP * 124 + f * 24, 22, UP, GOLD, 14, 9)
    w.part = "very long cannon"
    c, v = np.array([760.0, FL + 90, 250.0]), W.unit(np.array([-0.30, 0.52, -0.80])); c = np.array([740.0, FL + 100, 330.0])
    for j in range(9):
        w.ring(c + v * 58 * j, v, 80 - 3.4 * j, 54, 18, 14, JADE if j % 4 else GOLD)
    for e in (-1, 1):
        s = W.unit(np.cross(UP, v)); w.ring(c + s * 104 * e - UP * 10, s, 78, 18, 18, 18, RUBY); w.ring(c + s * 104 * e - UP * 10, s, 22, 18, 14, 7, GOLD)


def people(w):
    w.part = "man at the camera"
    p, f, u, s = man(w, np.array([-200.0, FL, 800.0]), W.unit(X * 0.75 - Z * 0.6), RUBY, 0.95, GOLD, ((0.9, 0.2), (0.7, 0.3)), W.BLUE)
    c = np.array([-20.0, FL, 760.0])
    for k in range(3):
        w.rod([c + on_(2.1 * k + 0.3, 4, 60), c + on_(2.1 * k + 0.3, 150, 14)], 12, 12, 50, GOLD, normal=X)
    b = c + UP * 196
    for d, a, L in ((X, Z, 90), (-X, Z, 90), (Z, X, 62), (UP, Z, 90)):
        w.plate(b + d * (36 if abs(d[0]) else 44), d, a, (80 if abs(d[1]) < 1 else 60, 10, L), GOLD)
    w.ring(b - Z * 58, Z, 20, 26, 9, 8, JADE)
    w.part = "professor in a pointed hat"
    for q, (x, z) in enumerate(((-440, 640), (-600, 480), (-720, 290), (430, 660), (590, 530))):
        t = (JADE, RUBY)[q % 2]; c = np.array([float(x), FL, float(z)]); f = W.unit(-c * np.array([1, 0, 1]) + Z * 700); s = np.cross(UP, f)
        for j in range(5):
            w.ring(c + UP * (22 + 40 * j), UP, (72, 64, 56, 50, 42)[j], 37, 14, (12, 11, 10, 9, 8)[j], t)
        ball(w, c + UP * 244, 33, UP, GOLD, 18, 11)
        for j in range(3):
            w.plate(c + UP * (222 - 26 * j) + f * (26 + 6 * j), f, UP, (38 - 9 * j, 12, 25), W.BLUE)
        w.ring(c + UP * 278, UP, 50, 9, 24, 11, t)
        for j in range(5):
            w.ring(c + UP * (296 + 31 * j), UP, 36 - 6.5 * j, 28, 11, max(5, 9 - j), t if j % 2 == 0 else GOLD)
        if q % 2 == 0:
            h = c + s * 78 + f * 30; w.rod([c + UP * 180 + s * 46, h + UP * 170], 18, 18, 36, t, normal=UP); w.rod([h + UP * 150, h + UP * 330], 8, 8, 56, W.BLUE, normal=f)
            for k in range(9):
                g = math.tau * k / 9; o = f * math.cos(g) + s * math.sin(g); w.plate(h + UP * 322 + o * 52, UP + o * 0.45, o, (36, 8, 78), RUBY if t == JADE else JADE)
    w.part = "pot of grey paint"
    for x, z in ((190, 800), (270, 760)):
        c = np.array([float(x), FL, float(z)]); w.ring(c + UP * 26, UP, 34, 50, 10, 11, W.BLUE); w.ring(c + UP * 48, UP, 15, 7, 24, 7, JADE)
    w.rod([np.array([190.0, FL + 50, 800.0]), np.array([240.0, FL + 150, 800.0])], 11, 11, 34, GOLD, normal=Z)


def build(w):
    moon(w)
    people(w)
    scenery(w)
    shed(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face of the moon", "bottom of a crater", "good eye", "poor eye", "rocket", "nose", "mouth wide open", "cheek", "glass", "iron rib", "blind half down", "stage", "painted mountain", "paper star on a string", "very long cannon", "man at the camera", "professor in a pointed hat", "pot of grey paint")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Hourglasses", "cytoplasm": ("Kitchengarden", "layers"), "sky": "Glasshouse"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Tardigrade", "element": "Charge", "count": 4},
    {"species": "Lacewing", "element": "Space", "count": 4},
]
HIVES = []
