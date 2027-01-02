"""A small town called Yoro, in Honduras, at about five in the afternoon, in the rainy season."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "fishonfriday"
SEED = 5202
NAME = "It Always Rains Fish in June"
DESCRIPTION = "It happens every year. There is a day in May, or in June, when the sky goes black, much too black, and everybody goes indoors and shuts the windows, and there is thunder, and it rains harder than you would think there was room for. Nobody goes out. You do not go out in it, that is the rule. And then it stops, and they open the doors, and the streets are full of fish. Small silver ones, still jumping. There is not a river there. The sea is a hundred miles away. They get the buckets. Everybody goes, and the children go under the cars for them, and nobody sells any, because you can not sell a thing that fell out of the sky, you have to give it to whoever has not got enough. Some people say that a priest asked for it, a long time ago, when everybody was hungry. Some men came from a magazine, and they looked at the fish, and all of the fish were blind. So it may be that they come up, and not down. It may be that there is a river underneath, in the dark, and the rain fills it, and out they come. Nobody has seen it from outside, because of the rule. They have a party for it now, with a band. The core is the cloud. It has been told about the river. It would rather not say, but look at its mouth."
ORIGIN = {
    "maker": "a cloud, or a river that nobody has seen",
    "today": "if it fell out of the sky then you can not sell it",
    "needs": "a small hot town with one long street going round it, low houses with tiled roofs and shutters shut, palm trees all bent over the same way, sheets of rain, lightning, puddles everywhere with small fish jumping in them, fish on the roofs, a fish on the step of the church, people coming out with buckets and basins and one umbrella inside out, children under a lorry, a cat who can not believe it, a hole in the road with something shining in it, and above it all one enormous puffed up black cloud with its cheeks full, and a tail sticking out of its mouth",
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



FL = -690.0
FACE = Z


def fish(w, c, f, k, t, up=UP):
    s = W.unit(np.cross(up, f)); u = np.cross(f, s)
    for i, (x, h) in enumerate(((34, 15), (17, 27), (-2, 30), (-21, 22), (-37, 11))):
        w.plate(c + f * x * k, s, u, (17 * k, 15 * k, h * k * 1.25), t)
    for e in (-1, 1):
        w.plate(c - f * 56 * k + u * 12 * e * k, s, W.unit(u * e - f * 0.7), (13 * k, 9 * k, 26 * k), t)


def cloud(w):
    """It would rather not say, but look at its mouth."""
    r = np.random.default_rng(12); C = []
    w.part = "cloud"
    puffs = [(-430, 250, 60, 210), (430, 250, 60, 210), (-200, 430, 40, 230), (200, 440, 20, 235), (0, 520, -80, 230), (-560, -20, 40, 200), (560, -20, 40, 200), (-440, -260, 60, 190), (440, -260, 60, 190), (-190, -400, 60, 190), (190, -400, 60, 190), (-330, 120, -400, 260), (330, 120, -400, 260), (0, -160, -470, 260), (0, 330, -380, 260)]
    for q, (x, y, z, R) in enumerate(puffs):
        c = np.array([x, y, z], float)
        for o in W.fibonacci(int(R * R / 420)):
            p = c + o * R
            if np.linalg.norm(p) < 500 or any(np.linalg.norm(p - np.array(b[:3], float)) < b[3] * 0.97 for i, b in enumerate(puffs) if i != q):
                continue
            w.plate(p, o, W.unit(np.cross(o, X + UP * 0.3)), (64, 7, 64), JADE if o[1] > -0.30 and c[2] > -200 else W.BLUE)
    w.part = "face of the cloud"
    coat(w, lambda x, y, d: JADE if d @ FACE > 0.42 and x * x + (y + 0.30) ** 2 > 0.030 else None, 2300, 500)
    w.part = "cheek that is full"
    for e in (-1, 1):
        c = np.array([275.0 * e, -120.0, 420.0])
        for o in W.fibonacci(90):
            p = c + o * 150
            if o @ W.unit(np.array([0.35 * e, -0.05, 1])) > 0.12 and np.linalg.norm(p) > 535:
                w.plate(p, o, W.unit(np.cross(o, X)), (43, 14, 43), RUBY if o @ W.unit(np.array([0.25 * e, 0.0, 1])) > 0.62 else JADE)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.30 * e, 0.27, ((86, 24, W.BLUE), (48, 22, RUBY)), 532)
        for k in range(6):
            g = -1 + 2 * (k + 0.5) / 6; p, n = spot(FACE, 0.30 * e + 0.17 * g, 0.50 - 0.05 * g * e, 545); w.plate(p, n, X, (32, 26, 30), RUBY)
    w.part = "mouth"
    for k in range(16):
        g = math.tau * k / 16; p, n = spot(FACE, 0.15 * math.cos(g), -0.30 + 0.12 * math.sin(g), 540); w.plate(p, n, X * -0.15 * math.sin(g) + UP * 0.12 * math.cos(g), (28, 40, 26), RUBY)
    w.part = "tail sticking out"
    p, n = spot(FACE, 0.0, -0.30, 540); v = W.unit(n - UP * 0.35); s = X; u = np.cross(v, s)
    for i in range(4):
        w.ring(p + v * (14 + 34 * i), v, 46 - 8 * i, 32, 14, 9, GOLD)
    for e in (-1, 1):
        for i in range(3):
            w.plate(p + v * (150 + 26 * i) + s * e * (16 + 22 * i), W.unit(UP + Z * 0.5), W.unit(v + s * e * 0.8), (36, 15, 40), GOLD)


def rain(w):
    r = np.random.default_rng(4)
    w.part = "rain"
    for q in range(230):
        g = 2.39996 * q; R = 500 + 440 * math.sqrt((q + 0.5) / 230); y = r.uniform(-560, 60); p = on_(g, y, R)
        if (p[2] > 420 and abs(p[0]) < 330) or np.linalg.norm(p) < 640:
            continue
        w.plate(p, on_(g, 0, 1), W.unit(UP + X * 0.16), (7, 7, 66), W.BLUE)
    w.part = "fish coming down"
    for q in range(44):
        g = 2.39996 * q + 0.7; y = -540 + 17 * q; R = 640 + 190 * ((q * 0.618) % 1); p = on_(g, y, R)
        if (p[2] > 500 and abs(p[0]) < 300) or np.linalg.norm(p) < 720:
            continue
        fish(w, p, W.unit(np.array([0.5 * math.sin(3 * q), -1.0, 0.5 * math.cos(2 * q)])), 0.9, GOLD, up=W.unit(np.array([math.cos(q), 0.2, math.sin(q)])))
    w.part = "lightning"
    for a, y in ((0.30, 0), (-1.0, 0), (2.75, 0), (-2.4, 0)):
        pts = [on_(a + da, yy, 860) for da, yy in ((0.0, 420), (0.07, 260), (0.01, 235), (0.10, 40), (0.03, 15), (0.12, -210))]
        for i in range(5):
            d = pts[i + 1] - pts[i]; L = float(np.linalg.norm(d)); m = max(1, round(L / 70))
            for j in range(m):
                w.plate(pts[i] + d * (j + 0.5) / m, on_(a, 0, 1), d / L, (26 - 3 * i, 12, L / m * 0.94), GOLD)


def town(w):
    r = np.random.default_rng(8)
    n = 15
    for k in range(n):
        a = 0.70 - k * (math.pi + 1.40) / (n - 1); f = -on_(a, 0, 1); s = np.cross(UP, f); R0 = 860; b = on_(a, FL, R0); H = 3 if k != 7 else 5
        w.part = "low house"
        for j in range(H):
            for i in (-1, 0, 1):
                if j == 0 and i == 0:
                    continue
                w.plate(b + UP * (34 + 68 * j) + s * 76 * i, f, UP, (73, 14, 65), W.BLUE)
        w.part = "shutter"
        for e in (-1, 1):
            for i in (-1, 1):
                w.plate(b + UP * 104 + s * (76 * e + 17 * i) + f * 14, f, UP, (30, 9, 48), RUBY if k % 2 else JADE)
        w.part = "tiled roof"
        for j in range(3):
            for i in range(5):
                w.plate(b + UP * (68 * H + 12 + 26 * j) + s * 52 * (i - 2) + f * (64 - 52 * j), W.unit(UP + f * 0.45), W.unit(f - UP * 0.45), (47, 14, 52), RUBY)
        if k % 3 == 1:
            w.part = "fish on the roof"; fish(w, b + UP * (68 * H + 62) + f * 40, W.unit(s + f * 0.4), 0.9, GOLD)
    w.part = "bell on the church"
    b = on_(-math.pi / 2, FL, 850); w.plate(b + UP * 440, Z, UP, (20, 14, 70), GOLD); w.plate(b + UP * 446, Z, X, (20, 16, 50), GOLD)
    w.part = "street with puddles"
    for R in range(80, 850, 78):
        m = int(math.tau * R / 92)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 78) % 2)) / m; wet = math.sin(0.013 * R * math.cos(a) + 1) * math.sin(0.012 * R * math.sin(a) + 2) > 0.42
            if math.hypot(R + 40, FL - 20) < 1118:
                w.plate(on_(a, FL - 14 - (4 if wet else 0), R), UP, on_(a, 0, 1), (86, 12, 73), JADE if wet else W.BLUE)
    w.part = "fish in the street"
    for q in range(52):
        g = 2.39996 * q; R = 330 + 460 * math.sqrt((q + 0.5) / 52); y = FL + 16 + (44 * abs(math.sin(2.1 * q)) if q % 2 else 0); fish(w, on_(g, y, R), W.unit(on_(5 * g, 0, 1) + UP * (0.9 * math.sin(3 * q) if q % 2 else 0)), 0.72 + 0.2 * (q % 3), GOLD)
    w.part = "cat who can not believe it"
    c = np.array([230.0, FL + 4, 690.0]); f = W.unit(Z - X * 0.3); s = np.cross(UP, f)
    for j in range(3):
        w.ring(c + UP * (20 + 30 * j) + f * 5 * j, UP, 36 - 6 * j, 28, 14, 9, RUBY)
    ball(w, c + UP * 116 + f * 16, 30, UP, RUBY, 17, 10); w.rod([c - f * 38 + UP * 8, c - f * 70 + UP * 30, c - f * 74 + UP * 80], 12, 12, 30, RUBY, normal=s)
    for e in (-1, 1):
        w.plate(c + UP * 152 + f * 14 + s * 17 * e, f, UP, (14, 9, 24), RUBY); w.plate(c + UP * 120 + f * 50 + s * 13 * e, f, UP, (14, 9, 18), W.BLUE); w.plate(c + UP * 120 + f * 57 + s * 13 * e, f, UP, (5, 5, 8), GOLD)
    w.part = "palm tree"
    for x, z in ((-690, 440), (650, 420), (-760, -200), (720, -230)):
        c = np.array([float(x), FL, float(z)]); top = c + UP * 420 + X * 70; w.rod([c, c + UP * 140 + X * 6, c + UP * 290 + X * 30, top], 34, 34, 46, RUBY, normal=Z, taper=lambda t: 1.2 - 0.5 * t)
        for i in range(8):
            g = math.tau * i / 8; o = on_(g, 0, 1) + X * 0.7; w.rod([top + o * 16, top + o * 70 + UP * 26, top + o * 124 + UP * 6, top + o * 160 - UP * 44], 30, 9, 44, JADE, normal=UP, taper=lambda t: 1.2 - 0.9 * t)
    w.part = "somebody with a bucket"
    for x, z, t, a in ((-450, 660, RUBY, 0.9), (440, 670, JADE, 2.3), (-560, 130, JADE, 1.0), (580, 120, RUBY, 2.0), (330, -600, RUBY, -1.0), (-300, -620, JADE, -2.0)):
        p, f, u, s = man(w, np.array([float(x), FL, float(z)]), on_(a, 0, 1), t, 0.85, GOLD, ((0.5, 0.9), (0.5, 0.9)), W.BLUE); b = p(0, 160, 110); w.ring(b, UP, 42, 58, 11, 10, W.BLUE)
        fish(w, b + UP * 42, W.unit(UP + s * 0.3), 0.8, GOLD, up=f)


def build(w):
    cloud(w)
    town(w)
    rain(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cloud", "face of the cloud", "cheek that is full", "eye", "mouth", "tail sticking out", "low house", "shutter", "tiled roof", "fish on the roof", "bell on the church", "street with puddles", "fish in the street", "palm tree", "cat who can not believe it", "somebody with a bucket", "rain", "fish coming down", "lightning")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Flock", "membrane": "Windmill", "cytoplasm": ("Drop", "rays"), "sky": "Inorderoftail"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Pike", "element": "Mass", "count": 4},
    {"species": "Swallow", "element": "Time", "count": 4},
    {"species": "Pelican", "element": "Charge", "count": 3},
    {"species": "Minnow", "element": "Space", "count": 4},
]
HIVES = []
