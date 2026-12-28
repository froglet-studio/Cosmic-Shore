"""The front room of a downstairs flat, on a Sunday, with the people upstairs away until Tuesday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, picture, line

KEY = "leaveanythingrunning"
SEED = 5102
NAME = "Did You Leave Anything Running"
DESCRIPTION = "It was a small brown mark, and it looked a bit like Portugal. That was at two o'clock. By three it was all of Spain. Then it began to hang down. There is a great soft bulge up there with wallpaper on it, and it is getting rounder, and it has got a duck in it, because you can hear the duck. He has put out the saucepan and the other saucepan. He has put out the teapot, and a vase, and a hat, and a boot, and they are all on slightly different notes. It is coming down the light. There is a goldfish in the lampshade, going round, and it is not his goldfish. The sofa has started to move about. One foot of a bath has come through, very slowly, like somebody trying the water. The core is Mr Bannister. He has got a colander on his head, and that is not going to work. He has rung the people upstairs. He can hear it ringing. He can hear the machine come on, and a lady's voice, and it is a very nice voice, and she says that they cannot come to the phone just now, because they have gone to the seaside."
ORIGIN = {
    "maker": "a tap that was only going to be left on for a minute",
    "today": "if it looks like Portugal then ring somebody",
    "needs": "a square sort of a room gone round at the corners with striped wallpaper coming off in long curls, a ceiling hanging down in one huge wet bulge with cracks going out from it, the brass foot of a bath poking through, strings of drips each falling into a pan or a teapot or a hat, water half way up the wall with a sofa and a standard lamp and a clock floating in it, rubber ducks, a lampshade full of water with a goldfish in it, pictures hanging crooked, a telephone, a cat on top of the bookcase, and in the middle a wet man with a colander on his head looking up",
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


def bannister(w):
    """He can hear it ringing."""
    w.part = "mr bannister"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.34 * e, y - 0.14) < 0.17 for e in (-1, 1)):
                return None
            if any(math.hypot(x - 0.60 * e, y + 0.18) < 0.13 for e in (-1, 1)):
                return RUBY
            if y > 0.36 and int((x + 2) * 12) % 3 and abs(x) < 0.72:
                return RUBY                                          # it has all come down at the front
        return W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.34 * e, 0.14, [(104, 24, W.BLUE), (76, 22, JADE)], 512)
        p, m = spot(FACE, 0.34 * e, 0.24, 528); w.ring(p, m, 28, 28, 26, 9, RUBY)
    w.part = "nose"
    ball(w, spot(FACE, 0, -0.10, 535)[0], 60, UP, RUBY, 26, 18, tall=1.2)
    w.part = "mouth"
    w.rod([spot(FACE, 0.60 * (t - 0.5), -0.50 + 0.13 * math.sin(math.pi * t) + 0.02 * math.sin(6 * math.pi * t), 518)[0] for t in np.linspace(0, 1, 12)], 34, 30, 34, RUBY, normal=FACE)
    w.part = "colander"                                              # that is not going to work
    for q in range(6):
        th = 0.13 + 0.15 * q
        n = max(6, int(math.tau * 545 * math.sin(th) / 78))
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n
            d = np.array([math.sin(th) * math.cos(a), math.cos(th), math.sin(th) * math.sin(a)])
            w.plate(d * 545, d, np.cross(d, UP), (56, 22, math.tau * 545 * math.sin(th) / n * 0.70), GOLD)
    w.ring(UP * 300, UP, 480, 34, 40, 44, GOLD)
    for e in (-1, 1):
        w.rod([UP * 320 + X * 500 * e + Z * 80 * math.cos(g) + X * e * 76 * math.sin(g) for g in np.linspace(0, math.pi, 8)], 26, 26, 34, GOLD, normal=UP)


def duck(w, c, f, k, t):
    s = np.cross(UP, f)
    w.rod([c - f * 70 * k + UP * 24 * k, c - f * 20 * k, c + f * 50 * k], 84 * k, 60 * k, 44 * k, t, normal=UP, taper=lambda x: 0.6 + 0.7 * math.sin(math.pi * (0.15 + 0.7 * x)))
    ball(w, c + f * 48 * k + UP * 76 * k, 44 * k, UP, t, 24, 15 * k)
    w.plate(c + f * 104 * k + UP * 70 * k, UP, f, (36 * k, 15 * k, 36 * k), RUBY)
    for e in (-1, 1):
        w.plate(c + f * 74 * k + UP * 90 * k + s * 34 * k * e, W.unit(s * e + f), UP, (12 * k, 10, 14 * k), JADE)


def ceiling(w):
    """It was a small brown mark, and it looked a bit like Portugal."""
    w.part = "ceiling"
    def H(r):
        return 850 - 250 * math.exp(-(r / 330) ** 2)
    for q in range(13):
        r = 34 + 66 * q
        n = max(5, int(math.tau * r / 74))
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n
            y = H(r)
            if math.hypot(r, y) > 1090:
                continue
            sl = (H(r + 5) - H(r - 5)) / 10
            nn = W.unit(UP - on_(a, 0, sl))
            wet = r < 210 + 60 * math.sin(3 * a + 1)
            w.part = "ceiling"
            w.plate(on_(a, y, r), nn, W.unit(on_(a, sl, 1)), (math.tau * r / n * 0.94, 16, 62), JADE if wet else W.BLUE)
    w.part = "crack"
    for i in range(9):
        a = math.tau * i / 9 + 0.2
        P = [on_(a + 0.09 * math.sin(2.4 * j + i), H(200 + 62 * j) - 18, 200 + 62 * j) for j in range(8)]
        w.rod([p for p in P if np.linalg.norm(p) < 1060], 12, 12, 40, RUBY, normal=UP)
    w.part = "foot of the bath"                                      # like somebody trying the water
    c = np.array([330.0, 700.0, 330.0])
    w.rod([c + UP * 60, c - UP * 20 + Z * 20, c - UP * 90 + Z * 50, c - UP * 130 + Z * 40], 62, 58, 40, GOLD, normal=X, taper=lambda t: 1.3 - 0.6 * t)
    ball(w, c - UP * 176 + Z * 40, 48, UP, GOLD, 24, 15)
    for j in range(4):
        d = W.unit(np.array([math.cos(0.7 + 0.55 * j), -0.25, math.sin(0.7 + 0.55 * j)])); w.rod([c - UP * 170 + Z * 40 + d * 40, c - UP * 200 + Z * 40 + d * 84], 20, 18, 28, GOLD, normal=UP)
    w.part = "lampshade"
    c = np.array([-430.0, 520.0, 470.0])
    w.rod([c + UP * 270, c + UP * 110], 9, 9, 44, RUBY, normal=Z)
    for q in range(4):
        w.ring(c + UP * (90 - 44 * q), UP, 58 + 26 * q, 42, 11, 11 + 2 * q, RUBY if q % 2 else W.BLUE)
    w.ring(c - UP * 62, UP, 70, 14, 56, 13, JADE)
    w.part = "goldfish"
    w.rod([c - UP * 96 - X * 40, c - UP * 92, c - UP * 98 + X * 44], 40, 30, 32, GOLD, normal=Z, taper=lambda t: 0.6 + 0.7 * math.sin(math.pi * (0.2 + 0.6 * t)))
    for e in (-1, 1):
        w.plate(c - UP * 96 - X * 72 + UP * 16 * e, Z, W.unit(-X + UP * e * 0.7), (22, 9, 40), GOLD)


def flat(w):
    A0, A1 = math.pi / 2 + 0.62, math.pi / 2 + math.tau - 0.62
    def Q(a):                                                        # a square room gone round at the corners
        return 760 / max(abs(math.cos(a - math.pi / 4)) ** 5 + abs(math.sin(a - math.pi / 4)) ** 5, 1e-6) ** 0.2 * 1.0
    n = 56
    w.part = "wallpaper"
    for k in range(n):
        a = A0 + (A1 - A0) * (k + 0.5) / n
        r = min(1000, Q(a) * 1.06)
        st = k % 4 == 1
        for q in range(9):
            y = -400 + 112 * q
            if math.hypot(r, abs(y) + 50) > 1125:
                continue
            peel = k % 9 == 4 and q > 5
            w.part = "wallpaper"
            if not peel:
                w.plate(on_(a, y, r), on_(a, 0, 1), UP, ((A1 - A0) * r / n * 0.92, 15, 106), RUBY if st and q % 2 else W.BLUE)
        if k % 9 == 4:                                               # coming off, in long curls
            w.part = "peeling paper"
            P = [on_(a, 230 - 30 * s, r - 20 - 11 * s * s ** 0.5) + 0 * UP for s in np.linspace(0, 5, 7)] + [on_(a, 80 + 60 * math.sin(g) - 40, r - 150 + 60 * math.cos(g)) for g in np.linspace(0, 5, 11)]
            w.rod(P, 84, 9, 38, GOLD, normal=on_(a + math.pi / 2, 0, 1) * 0 + UP)
    w.part = "water"                                                 # half way up the wall
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, z = 92 * i, 92 * j
            r = math.hypot(x, z)
            if r > 860 or r < 330 or (z > 420 and abs(x) < 260):
                continue
            y = -440 + 14 * math.sin(0.013 * x + 1) * math.cos(0.011 * z)
            w.plate(np.array([x, y, z]), W.unit(np.array([0.14 * math.sin(0.02 * z), 1, 0.14 * math.cos(0.02 * x)])), X, (84, 12, 84), JADE if (i + j) % 2 else W.BLUE)
    w.part = "rubber duck"
    for i, (x, z, k) in enumerate(((470, 610, 1.15), (-620, 330, 0.9), (640, -240, 1.0), (-330, -640, 1.0), (120, -760, 0.8))):
        duck(w, np.array([x, -390.0, z], float), W.unit(np.array([math.cos(2.2 * i + 2.2), 0, math.sin(2.2 * i + 1.6)])), k, GOLD)
    w.part = "sofa"
    c = np.array([-520.0, -400.0, 560.0]); f = W.unit(np.array([0.5, 0.05, 0.7])); s = W.unit(np.cross(UP, f)); u = W.unit(UP + s * 0.12)
    for j in range(3):
        w.plate(c + s * (j - 1) * 92, u, f, (86, 46, 110), RUBY); w.plate(c + s * (j - 1) * 92 - f * 66 + u * 76, f, u, (86, 36, 116), RUBY)
    for e in (-1, 1):
        w.plate(c + s * 160 * e + u * 34, s, f, (84, 34, 124), RUBY)
    w.part = "clock"
    c = np.array([700.0, -330.0, 330.0]); o = W.unit(np.array([-0.7, 0, 0.5])); v = np.cross(UP, o)
    for q in range(4):
        w.plate(c + UP * 92 * q + v * 14 * q, o, UP, (94 if q == 3 else 66, 50, 86), GOLD if q == 3 else W.BLUE)
    w.ring(c + UP * 276 + v * 42 + o * 32, o, 32, 14, 14, 12, W.BLUE); w.rod([c + UP * 276 + v * 42 + o * 34, c + UP * 296 + v * 50 + o * 34], 8, 8, 22, RUBY, normal=o)
    w.part = "picture"
    for i, a in enumerate((2.62, 3.30, 4.20, 5.20, 6.10, 6.75)):
        r = min(1000, Q(a) * 1.06) - 30
        c, o, v = on_(a, 60 + 60 * (i % 2), r), -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        tl = 0.24 * (-1) ** i; u = UP * math.cos(tl) + v * math.sin(tl); vv = np.cross(o, u)
        for e in (-1, 1):
            w.plate(c + vv * 74 * e, o, u, (17, 18, 130), GOLD); w.plate(c + u * 58 * e, o, vv, (17, 18, 150), GOLD)
        w.plate(c, o, u, (128, 9, 98), (JADE, RUBY, W.BLUE)[i % 3])


def drips(w):
    """They are all on slightly different notes."""
    S = [(2.45, 660), (2.86, 800), (3.30, 700), (3.75, 820), (4.22, 700), (4.70, 800), (5.15, 700), (5.62, 820), (6.05, 700), (6.52, 800)]
    for i, (a, r) in enumerate(S):
        c = on_(a, -400, r)
        t = (GOLD, W.BLUE, RUBY)[i % 3]
        w.part = "pan"
        for q in range(2):
            w.ring(c + UP * 34 * q, UP, 48 + 8 * q, 33, 14, 11, t)
        if i % 3 == 0:
            w.rod([c + UP * 40 + on_(a + math.pi / 2, 0, 58), c + UP * 52 + on_(a + math.pi / 2, 0, 160)], 22, 13, 50, t, normal=UP)
        elif i % 3 == 1:                                             # the teapot
            w.rod([c + UP * 10 + on_(a + math.pi / 2, 0, 56), c + UP * 40 + on_(a + math.pi / 2, 0, 90), c + UP * 80 + on_(a + math.pi / 2, 0, 104)], 20, 18, 30, t, normal=on_(a, 0, 1)); w.ring(c + UP * 62, UP, 26, 18, 22, 7, t)
        else:                                                        # and a hat
            w.ring(c + UP * 4, UP, 84, 10, 34, 15, t)
        w.part = "drip"
        y = 560 - 40 * (i % 3)
        k = 0
        while y > -310:
            if np.linalg.norm(on_(a, y, r)) < 1050:
                w.plate(on_(a, y, r), on_(a, 0, 1), UP, (15, 14, 34 + 2.4 * k), JADE)
            k += 1; y -= 52 + 7 * k


def build(w):
    bannister(w)
    ceiling(w)
    drips(w)
    flat(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "mr bannister", "eye", "nose", "mouth", "colander", "ceiling", "crack", "foot of the bath", "lampshade", "goldfish", "wallpaper", "peeling paper", "water", "rubber duck", "sofa", "clock", "picture", "pan", "drip")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Suds", "membrane": "Washing", "cytoplasm": ("Drop", "rays"), "sky": "Nothingelseon"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "CaveFish", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Ladybird", "element": "Space", "count": 2},
]
HIVES = []
