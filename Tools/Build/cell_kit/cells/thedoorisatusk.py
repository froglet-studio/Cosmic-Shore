"""A round house on the snow, a long time ago, made out of elephants with hair on."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, line

KEY = "thedoorisatusk"
SEED = 5081
NAME = "The Door Is a Tusk and So Is the Other Side of the Door"
DESCRIPTION = "There are no trees. That is the first thing that anybody would tell you. There is grass, and there is snow on it, and there is wind, and the wind has come a very long way and it would like to come in. So they used what there was. It took ninety-five jaws, all stacked with their chins down like egg boxes, and forty tusks for the roof, and then skins, and then somebody sat on it to see. It is the warmest place in the world. There is a hole at the top for the smoke, and there are eleven people in here, and a pup who is going to be the first dog. He has not told them yet. He is waiting for the right moment, which will be sausages. Outside there is a very large, very hairy person going slowly past, and she stops, and she looks at the house for some time. She thinks that she knows that chin. The core is the old lady. She has got a needle made of bone and she is sewing the first pair of trousers. She has told them that story before. They would like the bit with the bear again."
ORIGIN = {
    "maker": "people with cold ears and no trees",
    "today": "if there is a sausage then say that you are a dog",
    "needs": "a round room with walls made of hundreds of big curved jawbones locked together in rings, a roof of long tusks that all lean in and cross over at a smoke hole, spotted skins tied on with cords, a fire in a ring of stones with sparks going up, people sitting round in furs with their hands out, a flute made of a bone, necklaces of shells and teeth, a small sharp pup, fish drying on a line, the front half of a great hairy beast going past outside with its tusks, and in the middle an old face in a big fur hood with a needle and a long thread",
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


def old_lady(w):
    """They would like the bit with the bear again."""
    w.part = "face"
    def skin_(x, y, d):
        if d @ FACE > 0 and math.hypot(x, y * 0.94) < 0.76:
            if any(math.hypot((x - 0.30 * e) / 0.17, (y - 0.16) / 0.12) < 1 for e in (-1, 1)):
                return None
            if any(math.hypot(x - 0.47 * e, y + 0.13) < 0.12 for e in (-1, 1)):
                return RUBY
            return W.BLUE
        v = math.sin(14 * d[1] + 3 * math.sin(6 * d[0]))
        return RUBY if v > 0.72 else GOLD if v < -0.35 or d @ FACE > 0.3 else W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "fur hood"
    n = 44
    for q in range(3):
        for k in range(n):
            g = math.tau * (k + 0.5 * (q % 2)) / n
            R = 0.80 + 0.075 * q
            p, m = spot(FACE, R * math.cos(g), R * math.sin(g) / 0.96, 520)
            out = W.unit(X * math.cos(g) + UP * math.sin(g))
            f = W.unit(m * (0.9 - 0.3 * q) + out * (0.5 + 0.35 * q) + 0.35 * math.sin(5 * k + q) * np.cross(m, out))
            L = 112 + 34 * math.sin(3.7 * k + 2 * q)
            w.rod([p, p + f * L], 38, 22, 60, (GOLD, W.BLUE, GOLD)[q], normal=np.cross(f, np.cross(m, out)), taper=lambda t: 1.15 - 0.6 * t)
    w.part = "eye"                                                   # screwed up, for sewing
    for e in (-1, 1):
        for s, t in ((1, JADE), (-1, JADE)):
            P = [spot(FACE, 0.30 * e + 0.17 * math.cos(g), 0.16 + s * 0.085 * math.sin(g), 516)[0] for g in np.linspace(0, math.pi, 7)]
            w.rod(P, 24, 24, 32, t, normal=FACE)
        p, m = spot(FACE, 0.30 * e, 0.155, 514)
        w.ring(p, m, 20, 30, 22, 7, RUBY)
        for j in range(3):
            w.rod([spot(FACE, e * 0.52, 0.17 + 0.05 * (j - 1), 512)[0], spot(FACE, e * 0.64, 0.19 + 0.10 * (j - 1), 512)[0]], 14, 18, 30, JADE, normal=FACE)
    w.part = "nose"
    w.rod([spot(FACE, 0, 0.14, 506)[0], spot(FACE, 0, 0.0, 542)[0], spot(FACE, 0, -0.12, 560)[0], spot(FACE, 0, -0.17, 520)[0]], 70, 48, 36, GOLD, normal=FACE, taper=lambda t: 0.6 + 0.7 * t)
    P = [spot(FACE, 0.30 * (t - 0.5) * 2, -0.36 - 0.10 * math.sin(math.pi * t) + 0.02, 516)[0] for t in np.linspace(0, 1, 9)]
    w.part = "smile"
    w.rod(P, 32, 28, 36, RUBY, normal=FACE)
    for j in range(4):
        P = [spot(FACE, 0.24 * (t - 0.5) * 2, 0.44 + 0.055 * j + 0.03 * math.sin(math.pi * t), 514)[0] for t in np.linspace(0, 1, 6)]
        if j < 3:
            w.rod(P, 13, 18, 38, JADE, normal=FACE)
    w.part = "needle"
    a, b = np.array([-430.0, -330.0, 620.0]), np.array([-80.0, -520.0, 700.0])
    w.rod([a, b], 32, 24, 48, W.BLUE, normal=Z, taper=lambda t: 1.3 - 1.0 * t)
    P = [a, a + np.array([-90.0, 90.0, 20.0]), a + np.array([-190.0, -20.0, 0.0]), a + np.array([-260.0, -190.0, -60.0]), np.array([-560.0, -600.0, 420.0]), np.array([-150.0, -640.0, 560.0]), np.array([250.0, -610.0, 590.0])]
    w.rod(P, 13, 12, 44, RUBY, normal=Z)


def jaw(w, c, o, k, t):
    """Chin down, like an egg box."""
    v = np.cross(UP, o)
    P = [c + v * 76 * k * s + UP * (74 * k * abs(s) ** 2.2 - 24 * k) + o * 34 * k * (1 - abs(s)) for s in (-1, -0.62, 0, 0.62, 1)]
    w.rod(P, 46 * k, 40 * k, 58 * k, t, normal=o, taper=lambda s: 0.85 + 0.4 * math.sin(math.pi * s))


def house(w):
    w.part = "jaw"
    A0, A1 = math.pi / 2 + 0.62, math.pi / 2 + math.tau - 0.62
    for q in range(9):
        y = -590 + 92 * q
        r = 930 - 9 * max(0, q - 3) ** 1.5
        n = 27
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.25 + 0.5 * (q % 2)) / n
            jaw(w, on_(a, y, r), -on_(a, 0, 1), 1.12, GOLD if (k * 5 + q * 3) % 17 == 0 else JADE if (k * 3 + q * 7) % 9 == 0 else W.BLUE)
    w.part = "tusk"                                                  # forty of them, for the roof
    m = 22
    for k in range(m):
        a = math.tau * (k + 0.5) / m
        s = 0.30 * (-1) ** k
        if math.sin(a) > 0.80:
            P = [on_(a, 330, 950), on_(a, 600, 850), on_(a + s * 0.5, 800, 600), on_(a + s, 930, 280), on_(a + s * 1.8, 1010, 60)]
        else:
            P = [on_(a, 190, 900), on_(a, 520, 840), on_(a + s * 0.5, 770, 600), on_(a + s, 920, 290), on_(a + s * 1.8, 1010, 60)]
        w.rod(P, 62, 54, 62, W.BLUE if k % 4 else GOLD, normal=on_(a + math.pi / 2, 0, 1), taper=lambda t: 1.2 - 0.7 * t)
    w.part = "hide"
    for i in range(7):
        a0 = 2.60 + 0.70 * i
        for x in range(4):
            for y in range(4):
                if (x in (0, 3)) and y in (0, 3) and i % 2:
                    continue
                a = a0 + 0.105 * (x - 1.5)
                R = 905 - 62 * y
                c = on_(a, 470 + 92 * y, R)
                w.plate(c, W.unit(on_(a, 0.75, 1)), W.unit(UP - on_(a, 0, 0.7)), (84, 13, 100), RUBY if (x * 3 + y * 5 + i) % 4 else W.BLUE)
    w.part = "great hairy"                                           # she thinks that she knows that chin
    c = np.array([-790.0, 330.0, 330.0]); f = W.unit(np.array([0.50, -0.10, 0.80])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for q in range(8):
        for k in range(9):
            g = math.tau * k / 9
            R = 112 * math.sin(math.pi * (q + 0.8) / 9.0) + 12
            p = c + f * (-110 + 27 * q) + (s * math.cos(g) + u * 1.15 * math.sin(g)) * R
            if np.linalg.norm(p) > 1120:
                continue
            w.plate(p, W.unit(s * math.cos(g) + u * math.sin(g)), W.unit(-u + f * 0.3 * math.sin(3 * k)), (R * 0.66 + 8, 16, 46), RUBY)
    w.rod([c + f * 120 - u * 20, c + f * 190 - u * 110, c + f * 180 - u * 260, c + f * 240 - u * 330], 62, 54, 40, RUBY, normal=s, taper=lambda t: 1.15 - 0.6 * t)
    for e in (-1, 1):
        w.rod([c + f * 100 + s * 60 * e - u * 50, c + f * 200 + s * 130 * e - u * 180, c + f * 340 + s * 130 * e - u * 170, c + f * 380 + s * 60 * e - u * 60], 42, 38, 44, W.BLUE, normal=u, taper=lambda t: 1.2 - 0.75 * t)
        w.ring(c + f * 104 + s * 54 * e + u * 34, W.unit(f + s * e * 0.5), 17, 15, 14, 6, GOLD)


def supper(w):
    w.part = "fire"
    c = np.array([330.0, -610.0, 560.0])
    for k in range(11):
        g = math.tau * k / 11
        w.plate(c + np.array([104 * math.cos(g), 0, 104 * math.sin(g)]), W.unit(np.array([math.cos(g), 0.5, math.sin(g)])), UP, (48, 30, 42), W.BLUE)
    for k in range(10):
        g = 2.399 * k
        r = 58 * ((k + 0.5) / 10) ** 0.5
        p = c + np.array([r * math.cos(g), 0, r * math.sin(g)])
        H = 230 - 2.6 * r + 24 * math.sin(3 * k)
        w.rod([p, p + UP * H * 0.5 + X * 16 * math.sin(k), p + UP * H - X * 10 * math.sin(k)], 38, 32, 40, GOLD if k % 3 else RUBY, normal=np.array([math.cos(g), 0, math.sin(g)]), taper=lambda t: 1.25 - 1.0 * t)
    for k in range(18):
        p = c + UP * (290 + 38 * k) + on_(2.4 * k, 0, 24 + 5 * k) - X * 14 * k
        w.plate(p, W.unit(np.array([math.sin(k), 1, math.cos(k)])), W.unit(np.array([math.cos(k), 0, -math.sin(k)])), (15, 10, 17), GOLD)
    w.part = "family"
    for i in range(9):
        a = 2.35 + 0.545 * i
        r = 700
        c = on_(a, -585, r); f = W.unit(-on_(a, 0, 1) + (Z * 0.4)); s = np.cross(UP, f)
        t = (RUBY, GOLD, JADE)[i % 3]
        k = 1.0 if i % 4 != 3 else 0.62
        for q in range(4):
            w.ring(c + UP * (18 + 40 * q) * k, UP, (84 - 13 * q) * k, 44 * k, 17 * k, 12 - q, t)
        ball(w, c + UP * 206 * k, 40 * k, UP, W.BLUE, 23 * k, 12 * k)
        w.ring(c + UP * 206 * k + f * 22 * k, f, 52 * k, 26 * k, 20 * k, 12, GOLD if t != GOLD else RUBY)
        for e in (-1, 1):
            w.rod([c + UP * 130 * k + s * 50 * e * k, c + UP * 112 * k + s * 56 * e * k + f * 66 * k, c + UP * 134 * k + s * 34 * e * k + f * 126 * k], 27 * k, 24 * k, 38 * k, t, normal=UP)
    w.part = "pup"                                                   # he has not told them yet
    c = np.array([-330.0, -640.0, 660.0]); f = W.unit(np.array([0.9, 0.0, 0.2])); s = np.cross(UP, f)
    w.rod([c - f * 50 + UP * 20, c + UP * 76, c + f * 24 + UP * 110], 64, 50, 34, GOLD, normal=s, taper=lambda t: 1.15 - 0.3 * t)
    h = c + f * 44 + UP * 156
    ball(w, h, 34, UP, GOLD, 21, 12); w.rod([h + f * 38 - UP * 8, h + f * 78 - UP * 14], 28, 26, 24, W.BLUE, normal=UP)
    for e in (-1, 1):
        w.rod([h + UP * 34 + s * 20 * e, h + UP * 74 + s * 28 * e], 27, 14, 26, RUBY, normal=f, taper=lambda t: 1.2 - 0.8 * t)
        w.rod([c + f * 40 + UP * 70 + s * 18 * e, c + f * 48 + s * 20 * e], 20, 19, 32, GOLD, normal=s)
    w.rod([c - f * 60 + UP * 24, c - f * 110 + UP * 60, c - f * 104 + UP * 116], 28, 26, 30, W.BLUE, normal=s)
    w.part = "drying fish"
    P = [on_(3.0 + 0.62 * t, 150 - 60 * math.sin(math.pi * t), 790) for t in np.linspace(0, 1, 11)]
    w.rod(P, 11, 11, 48, JADE, normal=UP)
    for i in range(1, 10):
        p = P[i]; o = W.unit(-p * np.array([1, 0, 1]))
        w.rod([p - UP * 14, p - UP * 74, p - UP * 104], 34, 14, 30, JADE if i % 2 else GOLD, normal=o, taper=lambda t: 0.6 + 0.9 * math.sin(math.pi * (0.15 + 0.7 * t)))
        w.plate(p - UP * 122, o, UP, (36, 11, 18), JADE if i % 2 else GOLD)


def build(w):
    old_lady(w)
    supper(w)
    house(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "fur hood", "eye", "nose", "smile", "needle", "jaw", "tusk", "hide", "great hairy", "fire", "family", "pup", "drying fish")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Snowpeople", "membrane": "Palacebyelephant", "cytoplasm": ("Downhill", "streams"), "sky": "Warmerbynow"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
