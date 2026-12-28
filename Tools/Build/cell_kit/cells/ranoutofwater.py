"""About five feet above the English Channel, at half past eight in the morning, in June 1979."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "ranoutofwater"
SEED = 5201
NAME = "He Ran Out of Water over the Sea"
DESCRIPTION = "It has wings as wide as an airliner has, and it weighs about as much as a big dog. It is made of tubes, and foam, and piano wire, and the sort of film that you wrap round a sandwich. It has not got an engine. It has got him. There was a prize for anybody who could get across the Channel by pedalling. He was good on a bicycle. They told him two hours. They gave him water for two hours. It took nearly three. The wind got up. It was in his face. The radio stopped, so he had to nod for yes and shake his head for no, and there were people in the boats doing the same thing back. The film all steamed up, inside. He could not see how high he was. It was sometimes six inches. After two hours the water had gone, and he had a cramp in one leg, and then he got one in the other one, and he made the sign that they had agreed for, I am giving up. So a boat came in under him with a rod to hook on. He had to go up a bit to let them. And up there, it was calmer. So he shook his head. He pedalled it for another fifty minutes. He says that he was only doing the next one. He came down on the beach and he could not get out, he had forgotten how to stop his legs. The core is him."
ORIGIN = {
    "maker": "a man who was only doing the next one",
    "today": "if you are going to give up then go a bit higher first",
    "needs": "a flat grey sea in the morning with small waves in rows, white cliffs going away behind, an enormous thin wing going right across from one side to the other with all of its ribs showing, a big slow propeller at the back, small rubber boats keeping up underneath with people in them all shouting and nodding, a tanker that has been asked to wait, a ferry with everybody on one side of it, seagulls who have come to see what it is, a jellyfish, a very long shadow, and in the middle under the wing, close up, the face of a man in a crash hat with his teeth together and drops flying off him",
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



FL = -640.0
FACE = Z


def him(w):
    """He is only doing the next one."""
    def skin_(x, y, d):
        if d @ FACE > 0.1 and (x / 0.30) ** 2 + ((y + 0.42) / 0.155) ** 2 < 1:
            return None
        if y > 0.40 - 0.10 * abs(x) or (d @ FACE < 0.10 and y > -0.45):
            return RUBY if abs((abs(x) * 6.0) % 2 - 1) > 0.42 else W.BLUE
        return GOLD
    w.part = "face"
    coat(w, skin_, 2450, 490)
    w.part = "crash hat"
    for k in range(38):
        g = (k + 0.5) / 38 * math.tau; d = W.unit(np.array([math.cos(g) * 0.93, 0.36, math.sin(g) * 0.93])); w.plate(d * 545, W.unit(d + UP * -0.3), np.cross(UP, d), (54, 40, 80), RUBY)
    for e in (-1, 1):
        w.part = "strap"; w.rod([spot(FACE, 0.80 * e * (1 - 0.42 * t * t), 0.22 - 1.02 * t, 516)[0] for t in np.linspace(0, 1, 9)], 34, 14, 72, JADE, normal=W.unit(X * e + Z * 0.6))
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.31 * e, 0.10, ((104, 26, W.BLUE), (62, 22, JADE), (30, 20, RUBY)), 514)
        for k in range(7):
            g = -1 + 2 * (k + 0.5) / 7; p, n = spot(FACE, 0.31 * e + 0.21 * g, 0.315 - 0.055 * e * g - 0.03 * g * g, 548); w.plate(p, n, X, (40, 30, 34), RUBY)
    w.part = "nose"
    for j in range(5):
        p, n = spot(FACE, 0.0, 0.05 - 0.052 * j, 540 + 13 * j); w.plate(p, n, UP, (54 + 13 * j, 44 + 10 * j, 29), GOLD)
    w.part = "teeth"
    for j in range(2):
        for i in range(9):
            x = 0.063 * (i - 4); y = -0.355 - 0.125 * j
            if (x / 0.30) ** 2 + ((y + 0.42) / 0.155) ** 2 < 1.0:
                p, n = spot(FACE, x, y, 500); w.plate(p, n, UP, (29, 26, 56), W.BLUE)
    w.part = "lip"
    for k in range(30):
        g = math.tau * k / 30; p, n = spot(FACE, 0.33 * math.cos(g), -0.42 + 0.180 * math.sin(g), 520); w.plate(p, n, X * -0.33 * math.sin(g) + UP * 0.18 * math.cos(g), (28, 30, 30), RUBY)
    w.part = "drop flying off"
    r = np.random.default_rng(5)
    for q in range(30):
        g = math.tau * q / 30 + r.uniform(-0.1, 0.1); R = 590 + 110 * r.random(); d = W.unit(np.array([math.cos(g), math.sin(g) * 0.9, 0.25])); p = d * R
        if abs(p[1]) < 480:
            for j in range(3):
                w.plate(p + d * (0, 26, 46)[j], Z, d, ((22, 15, 7)[j], 16, 24), JADE)


def plane(w):
    def wy(x):
        return 610 - 70 * (abs(x) / 1000) ** 2
    w.part = "wing"
    N = 25
    for i in range(N):
        x = (i - (N - 1) / 2) * 77.0; ch = 440 * (1 - 0.45 * abs(x) / 1000)
        for q in range(4):
            t = (q + 0.5) / 4; y = wy(x) + 34 * math.sin(math.pi * t) ** 0.7; z = 60 + ch * (0.4 - t)
            if math.sqrt((abs(x) + 38) ** 2 + (y + 20) ** 2 + z * z) < 1168:
                w.plate(np.array([x, y, z]), W.unit(UP + Z * 0.22 * math.cos(math.pi * t)), Z, (70, 9, ch / 4 * 0.93), W.BLUE)
        w.part = "rib"; xx = x + 38.5
        if abs(xx) < 960:
            for q in range(4):
                t = (q + 0.5) / 4; w.plate(np.array([xx, wy(xx) - 10, 60 + ch * (0.4 - t)]), X, Z, (30, 7, ch / 4 * 0.95), JADE if i % 2 else RUBY)
        w.part = "wing"
    w.part = "tube along the wing"
    w.rod([np.array([x, wy(x) - 36, 100.0]) for x in np.linspace(-960, 960, 19)], 15, 15, 92, GOLD, normal=Z)
    w.part = "wire"
    for e in (-1, 1):
        for x1 in (430, 820):
            p0 = np.array([e * 545.0, 60.0, 60.0]); p1 = np.array([e * x1 if x1 > 600 else e * 600.0, wy(x1) - 44, 100.0]); w.rod([p0 + (p1 - p0) * t for t in np.linspace(0, 1, 6)], 9, 9, 88, JADE, normal=Z)
    w.part = "small wing in front"
    for i in range(-4, 5):
        for q in range(2):
            w.plate(np.array([48.0 * i, 545.0, 640.0 - 46 * q]), W.unit(UP + Z * (0.12 if q == 0 else -0.05)), Z, (45, 9, 43), W.BLUE if i % 2 else JADE)
    for e in (-1, 1):
        w.rod([np.array([70.0 * e, 590.0, 180.0]), np.array([70.0 * e, 570.0, 400.0]), np.array([70.0 * e, 552.0, 575.0])], 13, 13, 78, GOLD, normal=X)
    w.part = "propeller"
    for q in range(2):
        g0 = 0.70 + math.pi * q
        for i in range(12):
            R = 90 + 62 * i; tw = 1.1 - 0.075 * i; v = X * math.cos(g0) + UP * math.sin(g0); s = np.cross(Z, v); w.plate(np.array([0, 0, -690.0]) + v * R, W.unit(Z * math.cos(tw) + s * math.sin(tw)), v, (96 * (0.55 + 0.45 * math.sin(math.pi * (i + 1.5) / 13)), 13, 58), JADE)
    w.ring(np.array([0.0, 0.0, -690.0]), Z, 52, 60, 24, 11, GOLD)


def sea(w):
    r = np.random.default_rng(2)
    w.part = "sea"
    for R in range(80, 880, 76):
        m = int(math.tau * R / 92)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 76) % 2)) / m; p = on_(a, 0, R); u_ = 0.021 * p[2] + 0.5 * math.sin(0.008 * p[0]); y = FL - 26 + 22 * math.sin(u_)
            w.plate(np.array([p[0], y, p[2]]), W.unit(UP - Z * 0.46 * math.cos(u_)), on_(a, 0, 1), (86, 12, 71), W.BLUE)
    w.part = "top of a wave"
    for q in range(70):
        a = 2.39996 * q; R = 330 + 580 * math.sqrt((q + 0.5) / 70); p = on_(a, 0, R); zz = (math.floor((0.021 * p[2]) / math.tau) + 0.25) * math.tau / 0.021
        if math.hypot(p[0], zz) < 870:
            w.plate(np.array([p[0], FL + 14, zz]), W.unit(UP + Z * 0.3), X, (12, 9, 40 + 40 * r.random()), JADE)
    w.part = "rubber boat"
    for x, z, a, t in ((-520, 590, 1.3, GOLD), (560, 560, 1.8, RUBY), (-790, 80, 1.4, RUBY), (800, 60, 1.7, GOLD)):
        c = np.array([float(x), FL + 34, float(z)]); f = on_(a, 0, 1); s = np.cross(UP, f)
        for e in (-1, 1):
            w.rod([c + s * 58 * e - f * 120, c + s * 60 * e + f * 40, c + s * 36 * e + f * 112 + UP * 14, c + f * 146 + UP * 22], 44, 44, 52, t, normal=UP)
        w.plate(c - UP * 8, UP, f, (76, 9, 196), W.BLUE); w.plate(c - f * 136 + UP * 22, f, UP, (44, 34, 74), JADE)
        for i, d in enumerate((-60, 40)):
            q = c + f * d + s * (16 if i else -14); w.ring(q + UP * 36, UP, 29, 60, 14, 8, JADE if i else W.BLUE); ball(w, q + UP * 92, 25, UP, GOLD if t == RUBY else RUBY, 16, 9)
            for e in (-1, 1):
                w.rod([q + UP * 58 + s * 32 * e, q + UP * 90 + s * 62 * e, q + UP * 134 + s * 48 * e], 13, 13, 34, JADE if i else W.BLUE, normal=f)
    w.part = "white cliff"
    for k in range(26):
        a = -0.45 - k * (math.pi - 0.9) / 25; H = 4 + int(1.6 + 1.6 * math.sin(1.7 * k))
        for j in range(H):
            y = FL + 40 + 82 * j; w.plate(on_(a, y, min(940, math.sqrt(1115 ** 2 - (abs(y) + 40) ** 2) - 20) + 8 * math.sin(3 * k + j)), W.unit(on_(a, 0, 1) + np.cross(UP, on_(a, 0, 1)) * 0.3 * (-1) ** k), UP, (84, 16, 78), W.BLUE)
        w.plate(on_(a, FL + 40 + 82 * H - 34, 930), UP, on_(a, 0, 1), (88, 15, 84), JADE)
    w.part = "tanker that is waiting"
    c = np.array([850.0, FL + 40, 260.0]); f = W.unit(Z * 1.0 - X * 0.45)
    for i in range(6):
        w.plate(c + f * 62 * (i - 2.5), np.cross(UP, f), UP, (59, 40, 66), RUBY if i else GOLD)
    for j in range(3):
        w.plate(c - f * 124 + UP * (62 + 36 * j), np.cross(UP, f), UP, (62 - 8 * j, 34, 33), W.BLUE if j < 2 else GOLD)
    w.part = "seagull that came to look"
    for x, y, z, k in ((-560, 300, 560, 1.0), (600, 360, 470, 0.9), (-760, 380, 150, 0.9), (690, 160, 560, 0.8), (-420, 440, -640, 1.0), (420, 330, -760, 1.0)):
        c = np.array([float(x), float(y), float(z)]); f = W.unit(Z * 0.8 - X * 0.3 * np.sign(x)); s = np.cross(UP, f); w.rod([c - f * 40 * k, c, c + f * 36 * k + UP * 6 * k], 20 * k, 18 * k, 26 * k, W.BLUE, normal=UP); w.plate(c + f * 56 * k + UP * 6 * k, UP, f, (8 * k, 8 * k, 18 * k), GOLD)
        for e in (-1, 1):
            w.rod([c + s * 14 * e * k, c + (s * 60 * e + UP * 34) * k, c + (s * 120 * e + UP * 16 - f * 22) * k], 26 * k, 7 * k, 36 * k, W.BLUE, normal=UP, taper=lambda t: 1.2 - 0.7 * t)


def build(w):
    him(w)
    plane(w)
    sea(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "crash hat", "strap", "eye", "nose", "teeth", "lip", "drop flying off", "wing", "rib", "tube along the wing", "wire", "small wing in front", "propeller", "sea", "top of a wave", "rubber boat", "white cliff", "tanker that is waiting", "seagull that came to look")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Turbine", "membrane": "Shoal", "cytoplasm": ("Overboard", "streams"), "sky": "Hasallday"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "CaveFish", "element": "Mass", "count": 4},
    {"species": "Catfish", "element": "Time", "count": 4},
    {"species": "Heron", "element": "Charge", "count": 4},
    {"species": "Crayfish", "element": "Space", "count": 4},
]
HIVES = []
