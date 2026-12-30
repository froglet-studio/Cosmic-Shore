"""The inside of a plaster elephant, in a square in Paris, on a wet night."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, turned, line

KEY = "livesintheleftleg"
SEED = 5143
NAME = "He Lives in the Left Leg"
DESCRIPTION = "There was going to be an elephant. It was going to be made out of bronze, from the cannons, and it was going to have water coming out of its nose. They did a big one in plaster first to see what it would look like, and then there was a battle, and somebody else was in charge, and he did not like elephants. So this is the one that you get. It is forty feet high. It has been out in the rain for thirty years, and one of its tusks has come off, and nobody can say whose job it is. There is a door in the back of the leg. There is a stair that goes round and round, and it comes out up here, in the tummy, where it is all beams, like a ship the wrong way up. The moon comes in at the holes. When there is a wind it hums. A boy lives here. He is eleven. He says that it is the best address in Paris, because you never have to ask anybody where the elephant is. He has let two smaller ones stay. He found them outside a barber's. There are a great many rats, and they ate his cat. So he went to the zoo and he borrowed the wire off the monkeys, and he put it over the bed. The core is the bed. It is a mattress of straw and a blanket that belonged to a giraffe, and three boys, and a wire over the top. The rats sit round the outside and look in. It is quite dry. It is the only room in the whole of Paris that has an elephant all the way round it."
ORIGIN = {
    "maker": "an emperor who ran out of bronze, and a boy who did not",
    "today": "if you stand still for long enough then somebody will move in",
    "needs": "the hollow belly of a colossal plaster elephant seen from the inside, with curved wooden ribs and a long backbone beam overhead like an upturned ship, cracked plaster with holes where the moon and the rain come in, a spiral stair coming up out of one leg, the dark way up into the head with the light coming through the two eyes, buckets under the drips, a ladder, a stolen lantern, bread, a barber's sign, rats sitting in a ring, one broken tusk, and in the middle a huge round patchwork bed with a cage of wire over it and three faces at the top end",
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



FL = -690.0


def bed(w):
    """It is the only room in Paris that has an elephant all the way round it."""
    w.part = "patchwork"
    def cell_(d):
        y = math.asin(max(-1, min(1, d[1]))); a = math.atan2(d[0], d[2]); v = (0.30 - y) / 0.42; j = int(math.floor(v)); n = max(3, int(round(math.tau * math.cos(0.30 - (j + 0.5) * 0.42) / 0.44))); q = ((a + math.pi) / math.tau * n + 0.5) % n; return j, int(q), v - j, q - int(q)
    def skin_(x, y, d):
        if y > 0.28:
            return W.BLUE                                            # the pillow
        j, i, v, q = cell_(d)
        return W.BLUE if min(v, 1 - v) < 0.10 or min(q, 1 - q) < 0.09 else (RUBY, GOLD, JADE)[(j + i) % 3]
    coat(w, skin_, 1650, 490)
    w.part = "sheet turned down"
    for i in range(-9, 10):
        w.rod([spot(FACE, 0.085 * i, 0.30 + 0.05 * math.cos(0.17 * i) + 0.10 * t, 522)[0] for t in (0, 1)], 42, 28, 40, W.BLUE, normal=FACE)
    w.part = "boy in the bed"
    for x, k, t in ((-0.40, 0.90, JADE), (0.02, 1.15, RUBY), (0.42, 0.82, JADE)):
        c, n = spot(FACE, x, 0.58, 520); ball(w, c, 88 * k, UP, GOLD, 27, 14)
        for e in (-1, 1):
            q = c + n * 78 * k + X * 30 * k * e + UP * 10 * k; w.ring(q, n, 17 * k, 13, 11, 9, GOLD if x < 0.4 and x > -0.1 else W.BLUE) if False else w.rod([q - X * 15 * k, q - UP * 8 * k, q + X * 15 * k], 9, 12, 17, RUBY, normal=n)
        w.plate(c + n * 92 * k - UP * 12 * k, n, UP, (17, 20, 20), RUBY); w.rod([c + n * 80 * k + X * 20 * k * z - UP * (40 - 8 * z * z) * k for z in (-1, 0, 1)], 9, 12, 19, RUBY, normal=n)
        for j in range(5):                                           # a nightcap
            w.ring(c + UP * (52 + 26 * j) * k + X * 5 * j * j * k, UP, (88 - 16 * j) * k, 26 * k, 15, max(6, 16 - 2 * j), t)
        ball(w, c + UP * 172 * k + X * 96 * k, 17 * k, UP, t, 12, 8)
    w.part = "wire off the monkeys"
    for k in range(12):
        a = math.tau * (k + 0.5) / 12
        w.rod([at(y, a) * (560 + 60 * max(0.0, math.sin(2 * max(0.0, y))) + 60 * (y > 0.3)) for y in np.linspace(-1.1, 1.40, 34)], 7, 7, 40, GOLD, normal=on_(a, 0, 1))
    for y in (-0.62, 1.10):
        R = 564 + 60 * max(0.0, math.sin(2 * max(0.0, y))); w.ring(UP * math.sin(y) * R, UP, math.cos(y) * R, 7, 7, int(math.tau * math.cos(y) * R / 44), GOLD)
    w.part = "straw"
    for k in range(70):
        a = 2.39996 * k; d = at(-1.05 + 0.18 * math.sin(3 * k), a); w.plate(d * 522, d, W.unit(np.cross(UP, d) + UP * math.sin(5 * k) * 0.6), (9, 11, 88), GOLD)


def elephant(w):
    """Like a ship, the wrong way up."""
    r = np.random.default_rng(5)
    holes = [W.unit(np.array(h)) for h in ((-0.75, 0.52, -0.40), (0.62, 0.66, -0.42), (0.90, 0.10, -0.42), (-0.30, 0.86, -0.42), (0.18, 0.42, -0.89))]
    def shape(d):
        return 1095 - 60 * d[1] ** 2
    w.part = "plaster"
    rows = 24
    for i in range(rows):
        la = -0.72 + (1.50 + 0.72) * (i + 0.5) / rows; n = int(math.tau * math.cos(la) * 1090 / 100)
        for k in range(max(4, n)):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / max(4, n))
            if d @ Z > 0.74 or any(math.acos(min(1, float(d @ h))) < 0.13 + 0.02 * math.sin(7 * k) for h in holes):
                continue
            w.plate(d * shape(d), W.unit(d + 0.05 * r.normal(0, 1, 3)), np.cross(UP, d), (92, 14, 94), W.BLUE)
    w.part = "edge of a hole"
    for h in holes:
        a, b = W.tangent_pair(h)
        for k in range(13):
            g = math.tau * k / 13; t = 0.155 + 0.02 * math.sin(5 * k); d = W.unit(h * math.cos(t) + (a * math.cos(g) + b * math.sin(g)) * math.sin(t)); w.plate(d * 1066, d, -a * math.sin(g) + b * math.cos(g), (26, 22, 66), JADE)
        w.part = "moonlight"
        for k in range(5):
            g = math.tau * k / 5; o = (a * math.cos(g) + b * math.sin(g)) * 60; w.rod([h * 1000 + o, h * 640 + o * 0.8 - UP * 40], 15, 8, 80, JADE, normal=a)
        w.part = "edge of a hole"
    w.part = "backbone"
    w.rod([np.array([0.0, 1020 * math.cos(t), -1020 * math.sin(t)]) for t in np.linspace(-0.62, 1.95, 32)], 74, 46, 82, GOLD, normal=lambda p: W.unit(p))
    w.part = "rib"
    for q in range(8):
        z = 560 - 190 * q; R = math.sqrt(1012 ** 2 - z ** 2)
        for e in (-1, 1):
            pts = [np.array([e * R * math.sin(t), R * math.cos(t), float(z)]) for t in np.linspace(0.07, 2.12, 26)]; pts = [p for p in pts if p[1] > -640]
            w.rod(pts, 44, 40, 84, (GOLD, RUBY, JADE)[q % 3], normal=lambda p: W.unit(p))
    w.part = "eye of the elephant"
    for e in (-1, 1):
        d = W.unit(np.array([0.36 * e, 0.40, -0.84])); a, b = W.tangent_pair(d); c = d * 1000
        for R, t in ((86, GOLD), (60, JADE), (34, JADE)):
            w.ring(c, d, R, 22, 22, int(math.tau * R / 32), t)


def inside(w):
    w.part = "floor board"
    for i in range(-8, 9):
        h = math.sqrt(max(0, 860 ** 2 - (100 * i) ** 2)); n = max(1, int(h / 210))
        for j in range(-n, n):
            c = np.array([100.0 * i, FL - 12, 210.0 * (j + 0.5)])
            if (c[0] - 560) ** 2 + (c[2] + 60) ** 2 > 200 ** 2:
                w.plate(c, UP, Z, (92, 16, 202), W.BLUE if (i * 3 + j) % 7 else GOLD)
    w.part = "stair out of the leg"
    for k in range(24):
        a = 0.52 * k; c = np.array([590.0, FL - 260 + 17.0 * k, -60.0]); d = on_(a, 0, 1); w.plate(c + d * 88, UP, d, (50, 14, 130), JADE if k % 2 else W.BLUE)
        if k % 3 == 0:
            w.plate(c + d * 146 + UP * 48, d, UP, (12, 12, 88), GOLD)
    w.part = "rat"
    for k in range(15):
        a = math.pi / 2 + 0.36 * (k - 7) + 0.03 * math.sin(5 * k); R = 640 + 40 * math.sin(3 * k)
        if abs(k - 7) < 1:
            continue
        c = on_(a, FL, R); f = W.unit(-on_(a, 0, 1)); s = np.cross(UP, f); w.rod([c + UP * 24 - f * 20, c + UP * 62 + f * 6], 48, 44, 26, RUBY, normal=f, taper=lambda t: 1.15 - 0.4 * t); w.rod([c + UP * 78 + f * 10, c + UP * 74 + f * 52], 30, 28, 24, RUBY, normal=UP, taper=lambda t: 1.1 - 0.5 * t)
        for e in (-1, 1):
            w.plate(c + UP * 100 + s * 17 * e + f * 6, f, UP, (20, 8, 22), GOLD); w.plate(c + UP * 84 + s * 15 * e + f * 30, s, UP, (8, 7, 9), JADE)
        w.rod([c - f * 40 + UP * 10, c - f * 80 + s * 24 + UP * 8, c - f * 116 - s * 14 + UP * 8], 9, 9, 24, GOLD, normal=UP)
    w.part = "bucket"
    for x, z in ((-560, 300), (420, 470), (-420, -520)):
        c = np.array([float(x), FL, float(z)])
        for j in range(3):
            w.ring(c + UP * (18 + 32 * j), UP, 46 + 7 * j, 30, 11, 12 + j, JADE if j != 1 else GOLD)
        for j in range(8):
            w.plate(c + UP * (190 + 120 * j) + X * 3 * math.sin(j), X, UP, (9, 9, 40), JADE) if np.linalg.norm(c + UP * (190 + 120 * j)) > 520 else None
    w.part = "broken tusk"
    w.rod([np.array([-200.0, FL + 22, 760.0]) + X * (-330 * t) + UP * 120 * t * t for t in np.linspace(0, 1, 9)], 66, 60, 44, W.BLUE, normal=UP, taper=lambda t: 1.25 - 1.0 * t)
    w.part = "stolen lantern"
    c = np.array([200.0, FL, 720.0])
    for j, (R, h, t) in enumerate(((40, 12, GOLD), (32, 38, JADE), (32, 78, JADE), (42, 108, GOLD), (24, 128, GOLD))):
        w.ring(c + UP * h, UP, R, (14, 36, 36, 14, 22)[j], 11, 10, t)
    w.ring(c + UP * 164, Z, 24, 9, 8, 9, GOLD)
    w.part = "bread"
    c = np.array([60.0, FL + 22, 740.0]); w.rod([c - X * 70, c, c + X * 64 + Z * 10], 42, 36, 32, GOLD, normal=UP)
    w.part = "barber's sign"
    c = np.array([-640.0, FL, 80.0])
    for j in range(9):
        w.ring(c + UP * (30 + 48 * j), UP, 26, 45, 11, 9, (RUBY, W.BLUE, JADE)[j % 3])
    ball(w, c + UP * 470, 34, UP, GOLD, 20, 11)
    w.part = "rat who is thinking about it"
    c = np.array([330.0, FL + 6, 600.0]); f = W.unit(-Z * 0.7 - X * 0.5); s = np.cross(UP, f); w.rod([c, c + UP * 90 + f * 10], 96, 88, 40, RUBY, normal=f, taper=lambda t: 1.1 - 0.3 * t); ball(w, c + UP * 134 + f * 22, 42, UP, RUBY, 22, 12)
    for e in (-1, 1):
        w.ring(c + UP * 176 + s * 34 * e + f * 14, f, 20, 12, 13, 9, GOLD); w.rod([c + UP * 74 + s * 40 * e + f * 28, c + UP * 100 + s * 12 * e + f * 60], 15, 15, 30, RUBY, normal=UP)
    w.rod([c - f * 50 + UP * 8, c - f * 120 + s * 60 + UP * 8, c - f * 190 + s * 10 + UP * 8, c - f * 230 - s * 60 + UP * 10], 17, 15, 34, GOLD, normal=UP, taper=lambda t: 1.1 - 0.6 * t)


def build(w):
    bed(w)
    inside(w)
    elephant(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "patchwork", "sheet turned down", "boy in the bed", "wire off the monkeys", "straw", "plaster", "edge of a hole", "moonlight", "backbone", "rib", "eye of the elephant", "floor board", "stair out of the leg", "rat", "bucket", "broken tusk", "stolen lantern", "bread", "barber's sign", "rat who is thinking about it")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bigparade", "membrane": "Elephantwalk", "cytoplasm": ("Trunkcall", "layers"), "sky": "Murk"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Weevil", "element": "Charge", "count": 4},
    {"species": "Tarsier", "element": "Space", "count": 3},
]
HIVES = []
