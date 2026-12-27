"""Under a town in Pennsylvania that used to have a thousand people in it and has five."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "firesince1962"
SEED = 5271
NAME = "The Road Is Warm in Winter"
DESCRIPTION = "They were tidying up. It was May, and there was going to be a parade, so the firemen went and burned the rubbish in the pit next to the churchyard, the way they did every year, and put it out. That was in 1962. It was not out. There was a hole at the bottom of the pit that nobody had filled in, and on the other side of the hole was all the coal there is. For years nobody minded much. Tomatoes came up in December. The snow would not lie on some of the streets. Then a man who had a petrol station put a stick down into his tank to see how much was left, and the stick came up hot. Then the road cracked, and there was smoke coming out of the crack, very neatly, all along the middle. They gave everybody some money to move, and they took the houses away, and they took the number off the post. Five people said no thank you. They still cut the grass. There is enough down there for another two hundred and fifty years. The core is where it has got to. It is only about the size of a town. It is in no hurry at all, it has got a whole mountain to eat."
ORIGIN = {
    "maker": "some firemen who were being tidy",
    "today": "if you put out a fire then go back on Tuesday and look again",
    "needs": "streets with no houses in them and the kerbs still there, a long road with a crack down the middle of it and smoke coming out, one last house with propped up walls and a man cutting the grass, a church on a hill, a bench with nobody on it, tomatoes in the snow, and under all that the coal, in thick black bands, and the edges of the bands are burning, old tunnels held up with wooden props, little trucks on rails that nobody came back for, pipes that were put down to let the smoke out, a pick, a mole with a suitcase, and in the middle a very big red coal with gold in the cracks",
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



GR = 330.0
FL = -590.0


def coal(w):
    r = np.random.default_rng(1962); K = list(W.fibonacci(74)); K = [W.unit(k + 0.10 * r.normal(size=3)) for k in K]; w.part = "very big coal"
    for d in W.fibonacci(1250):
        q = sorted((float(d @ k) for k in K), reverse=True); i = int(np.argmax([float(d @ k) for k in K])); gap = q[0] - q[1]; k = K[i]
        if gap < 0.028:
            w.part = "gold in the cracks"; w.plate(d * 482, d, W.unit(np.cross(UP, d) + 1e-3 * X), (46, 14, 60), GOLD)
        else:
            w.part = "very big coal"; w.plate(d * (500 + 16 * (i % 3) + 20 * float(d @ k) ** 8), W.unit(d + 0.7 * k), W.unit(np.cross(k, d) + 1e-3 * X), (40, 26, 52), RUBY)
    w.part = "flame"
    for i in range(30):
        a = 2.39996 * i; y = 0.15 + 0.80 * i / 30; d = W.unit(on_(a, y, math.sqrt(1 - y * y)))
        if d[2] > 0.72 and y < 0.6:
            continue
        L = r.uniform(80, 150); t = W.unit(d + UP * 0.9); P = [d * 520, d * 540 + t * L * 0.5 + X * 12, d * 545 + t * L]; w.rod(P, 34, 16, 34, GOLD if i % 3 else RUBY, normal=W.unit(np.cross(t, X) + 0.01 * Z), taper=lambda q: 1.05 - 0.9 * q)


def seams(w):
    n = 32; r = np.random.default_rng(250); B = ((250, "s"), (165, "c"), (88, "c"), (5, "s"), (-75, "s"), (-155, "c"), (-235, "c"), (-315, "s"), (-395, "s"), (-475, "c"), (-548, "s"))
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        if math.sin(a) > 0.76:
            continue
        for j, (y, T) in enumerate(B):
            y = y + 16 * math.sin(2 * a + 1); R = min(960 - (34 if T == "c" else 0), math.sqrt(1150 ** 2 - (abs(y) + 45) ** 2)); hot = T == "c" and math.sin(3.1 * a + j) > 0.1; w.part = "coal that is burning" if hot else "coal" if T == "c" else "rock"
            tunnel = T == "s" and j in (4, 8) and i % 4 == 1
            if tunnel:
                continue
            w.plate(on_(a, y, R), on_(a + r.uniform(-0.12, 0.12) * (T == "c"), r.uniform(-0.1, 0.1), 1), on_(a + 1.5708, 0, 1), (77, 26, math.tau * R / n * 0.96), (RUBY if (i + j) % 3 else GOLD) if hot else W.BLUE if T == "s" else JADE if (i * 3 + j) % 11 == 0 else W.BLUE)
            if hot and i % 2 == 0:
                w.part = "flame"; p = on_(a, y - 26, R - 24); w.rod([p, p + UP * 42 - on_(a, 0, 8), p + UP * 84 - on_(a, 0, 2)], 40, 14, 30, GOLD, normal=on_(a, 0, 1), taper=lambda q: 1.05 - 0.9 * q)
    w.part = "wooden prop"
    for j, y in ((4, -75), (8, -395)):
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            if i % 4 != 1 or math.sin(a) > 0.76:
                continue
            c = on_(a, y + 16 * math.sin(2 * a + 1), 925); s = on_(a + 1.5708, 0, 1)
            for e in (-1, 1):
                w.rod([c + s * 74 * e - UP * 44, c + s * 66 * e + UP * 44], 17, 17, 44, GOLD, normal=on_(a, 0, 1))
            w.plate(c + UP * 52, UP, s, (24, 17, 186), GOLD)


def bottom(w):
    w.part = "floor of the mine"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 105.0 * i + 52 * (j % 2), 105.0 * j
            if x * x + z * z < 860 ** 2:
                w.plate(np.array([x, FL - 10, z]), UP, Z, (100, 18, 100), W.BLUE)
    w.part = "rail"
    for i in range(17):
        t = i / 16; p = lambda t: np.array([-520 + 1000 * t, FL + 8, 760 - 260 * (2 * t - 1) ** 2 + 0.0]); c = p(t); d = W.unit(p(t + 0.01) - p(t - 0.01)); s = np.cross(UP, d)
        for e in (-1, 1):
            w.plate(c + s * 26 * e + UP * 7, UP, d, (10, 12, 66), JADE)
        w.plate(c - UP * 4, UP, s, (17, 9, 92), GOLD)
    w.part = "truck that nobody came back for"
    for t in (0.22, 0.35, 0.80):
        c = p(t) + UP * 14; d = W.unit(p(t + 0.01) - p(t - 0.01)); s = np.cross(UP, d)
        for e in (-1, 1):
            w.plate(c + s * 34 * e + UP * 46, W.unit(s * e - UP * 0.25), d, (56, 11, 92), JADE); w.plate(c + d * 44 * e + UP * 46, W.unit(d * e - UP * 0.25), s, (56, 11, 60), JADE)
            for q in (-1, 1):
                w.ring(c + d * 28 * q + s * 27 * e + UP * 9, s, 12, 10, 8, 8, GOLD)
        for q in range(5):
            w.plate(c + UP * (72 + 5 * (q % 2)) + d * (-30 + 15 * q) + s * 12 * (-1) ** q, W.unit(UP + 0.5 * on_(q, 0, 1)), d, (32, 24, 32), W.BLUE if q % 2 else RUBY)
    w.part = "pick leaning on a wall"; c = np.array([250.0, FL + 4, 840.0]); w.rod([c, c + np.array([38.0, 138, -20])], 11, 11, 48, GOLD, normal=Z); w.rod([c + np.array([-28.0, 118, -12]), c + np.array([37.0, 142, -20]), c + np.array([100.0, 126, -28])], 15, 12, 34, W.BLUE, normal=Z)
    w.part = "mole with a suitcase"; c = np.array([-130.0, FL + 36, 860.0]); f = W.unit(np.array([-0.8, 0, 0.6])); s = np.cross(UP, f); ball(w, c + UP * 22, 40, UP, JADE, 26, 16); ball(w, c + UP * 78 + f * 12, 27, UP, JADE, 19, 13); w.plate(c + UP * 74 + f * 46, f, UP, (15, 24, 15), RUBY)
    for e in (-1, 1):
        w.ring(c + UP * 84 + f * 34 + s * 12 * e, f, 9, 8, 7, 7, W.BLUE); w.rod([c + UP * 44 + s * 34 * e, c + UP * 12 + s * 58 * e + f * 10], 13, 13, 24, JADE, normal=f)
    w.plate(c + s * 64 - UP * 14 + f * 8, s, f, (46, 20, 66), GOLD); w.ring(c + s * 64 + UP * 15 + f * 8, s, 11, 9, 7, 7, RUBY)


def town(w):
    w.part = "street with no houses"; n = 40
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        if math.sin(a) > 0.86:
            continue
        for q in range(3):
            R = 800 + 82 * q; mid = q == 1
            if mid:
                w.part = "road with a crack in it"
                for e in (-1, 1):
                    w.plate(on_(a, GR + (8 if (i + (e > 0)) % 3 else 16), R + 24 * e + 5 * math.sin(i * 2.1)), W.unit(UP + on_(a, 0, 0.10 * e)), on_(a + 1.5708 + 0.05 * (-1) ** i, 0, 1), (36, 17, math.tau * R / n * 0.95), W.BLUE)
                w.plate(on_(a, GR - 4, R + 5 * math.sin(i * 2.1)), UP, on_(a + 1.5708, 0, 1), (12, 12, math.tau * R / n * 0.9), GOLD); w.part = "street with no houses"
            else:
                w.plate(on_(a, GR + 10, R), UP, on_(a + 1.5708, 0, 1), (72, 18, math.tau * R / n * 0.96), JADE if i % 5 else W.BLUE)
        if i % 2 == 0:
            w.part = "smoke"
            for k in range(6):
                p = on_(a + 0.02 * math.sin(k), GR + 40 + 40 * k, 882 - 7 * k + 14 * math.sin(k * 1.4 + i)); w.plate(p, on_(a + k, 0.3, 1), on_(a + k + 1.5708, 0.4, 1), (20 + 5 * k, 11, 28 + 5 * k), W.BLUE)
            w.part = "street with no houses"
    w.part = "last house"; c = on_(0.50, GR + 20, 800); o = -on_(0.50, 0, 1); o = W.unit(o + 0.8 * Z); s = np.cross(UP, o)
    for e in (-1, 1):
        for j in range(3):
            w.plate(c + s * 46 * e + UP * (28 + 54 * j), s, o, (52, 11, 86), RUBY); w.plate(c + o * 46 * e + UP * (28 + 54 * j), o, s, (52, 11, 82), RUBY if j != 1 else GOLD)
        w.plate(c + s * 27 * e + UP * 198, W.unit(UP + s * 0.8 * e), o, (72, 12, 112), W.BLUE)
        for j in range(3):
            w.plate(c + s * 76 * e + UP * (30 + 50 * j), s, UP, (24 , 40 - 9 * j, 46), GOLD)
    w.part = "man cutting the grass"; p = on_(0.86, GR + 22, 815); f = W.unit(on_(0.86 + 1.5708, 0, 1)); man(w, p, f, JADE, 0.56, GOLD, ((0.8, -0.1), (0.8, -0.1)), RUBY); w.plate(p + f * 78 + UP * 12, UP, f, (44, 22, 46), RUBY); w.rod([p + f * 58 + UP * 20, p + f * 34 + UP * 66], 9, 9, 28, GOLD, normal=np.cross(UP, f))
    w.part = "church on a hill"; a = math.pi - 0.50; c = on_(a, GR + 20, 800); o = W.unit(-on_(a, 0, 1) + 0.8 * Z); s = np.cross(UP, o)
    for j in range(3):
        for e in (-1, 1):
            w.plate(c + s * 40 * e + UP * (28 + 54 * j), s, o, (52, 11, 100), W.BLUE); w.plate(c + o * 52 * e + UP * (28 + 54 * j), o, s, (52, 11, 70), W.BLUE)
    for j in range(4):
        w.ring(c + o * 26 + UP * (196 + 34 * j), UP, 36 - 9 * j, 33, 11, 8, JADE if j < 3 else GOLD)
    w.plate(c + o * 60 + UP * 40, o, UP, (30, 10, 62), GOLD)
    w.part = "bench with nobody on it"; a = math.pi - 0.90; c = on_(a, GR + 22, 810); o = W.unit(-on_(a, 0, 1) + Z * 1.6); s = np.cross(UP, o); w.plate(c + UP * 30, UP, s, (34, 10, 120), GOLD); w.plate(c - o * 20 + UP * 58, o, s, (34, 9, 120), GOLD)
    for e in (-1, 1):
        w.plate(c + s * 46 * e + UP * 13, s, UP, (30, 9, 26), W.BLUE)
    w.part = "tomato in the snow"; r = np.random.default_rng(12)
    for i in range(26):
        a = r.choice([r.uniform(-0.3, 0.75), r.uniform(2.4, 3.4)]); p = on_(a, GR + 26, r.uniform(780, 830)); w.plate(p + UP * 7, UP, X, (8, 8, 22), JADE); w.plate(p + UP * 28, W.unit(r.normal(size=3)), X, (18, 18, 18), RUBY)
    w.part = "pipe to let the smoke out"
    for a in (0.12, -0.55, -1.25, -1.95, -2.65, math.pi - 0.10):
        w.ring(on_(a, GR + 70, 760), UP, 12, 120, 9, 7, GOLD); w.ring(on_(a, GR + 134, 760), UP, 19, 13, 9, 8, RUBY); w.ring(on_(a, 120, 760), UP, 12, 330, 9, 7, GOLD)


def build(w):
    coal(w)
    bottom(w)
    town(w)
    seams(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "very big coal", "gold in the cracks", "flame", "coal", "coal that is burning", "rock", "wooden prop", "floor of the mine", "rail", "truck that nobody came back for", "pick leaning on a wall", "mole with a suitcase", "street with no houses", "road with a crack in it", "smoke", "last house", "man cutting the grass", "church on a hill", "bench with nobody on it", "tomato in the snow", "pipe to let the smoke out")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Deeptime", "cytoplasm": ("Kindling", "streams"), "sky": "Callboxes"}
FLORA = [
    {"species": "InkCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.49},
    {"species": "Birch", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Cinder", "element": "Mass", "count": 3},
    {"species": "Firefly", "element": "Time", "count": 4},
    {"species": "Salamander", "element": "Charge", "count": 4},
    {"species": "Stag", "element": "Space", "count": 4},
]
HIVES = []
