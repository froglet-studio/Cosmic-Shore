"""The den of a hyena, who is only four months old, and has got a trombone."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, line

KEY = "shecollectsthings"
SEED = 4423
NAME = "She Collects Things"
DESCRIPTION = "Everybody else brings home bones. Her mother brings bones, and her aunts bring bones, and there are a great many bones. She likes bones. But there is a camp on the other side of the river, and there are some people in it who go to bed early, and leave their things about. She has got eleven boots. None of them match. She has got half a tent, and a road sign, and the front wheel of a bicycle, and a trombone. She does not know what the trombone is for. She blew down the wrong end of it once, and the whole family got up and moved to another den, and came back in the morning. The core is her. She is ever so pleased to see you. She has got a boot in her mouth, and she is going to put it down in a minute and laugh, and then you will see that the other one is on your foot. She has been looking at it."
ORIGIN = {
    "maker": "a clan of bone collectors and a camp with no lock on it",
    "today": "if you leave a boot outside then you had better leave both",
    "needs": "a low round earth den with tunnels going off it and roots coming through the roof, a hoard heaped up on both sides with boots of every sort and a trombone and a bicycle wheel and a road sign and half a striped tent and a frying pan, an elephant's rib or two standing up like arches, big knobbly bones, two more cubs looking out of their holes, paw prints up the walls, and a spotted cub's face as big as a house with round ears and a boot in its mouth",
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


def her(w):
    """She is ever so pleased to see you."""
    s = np.cross(UP, FACE)
    SPOT = [W.unit(d) for d in W.fibonacci(70)]
    w.part = "fur"
    rows = 27
    for i in range(rows):
        la = -math.pi / 2 + math.pi * (i + 0.5) / rows
        n = max(3, int(math.tau * math.cos(la) * 497 / 60))
        for k in range(n):
            d = at(la, math.pi / 2 + math.tau * (k + 0.5 * (i % 2)) / n)
            x, y = d @ s, d @ UP
            if d @ FACE > 0.4:
                if min(math.hypot(x - 0.31 * e, (y - 0.17) * 1.1) for e in (-1, 1)) < 0.155:
                    continue
                if math.hypot(x * 0.92, (y + 0.25) * 1.05) < 0.30:
                    continue
            near = max(float(d @ q) for q in SPOT)
            t = RUBY if near > 0.990 and not (d @ FACE > 0.75 and abs(x) < 0.4) else GOLD
            w.plate(d * 498, d, W.unit(np.cross(UP, d)), (54, 16, 55), t)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.32 * e, 0.17, ((64, 22, RUBY), (40, 26, JADE), (13, 20, RUBY)), lift=504)
        arc(w, FACE, UP, [(0.16 * e, 0.36), (0.28 * e, 0.42), (0.41 * e, 0.39)], 24, 22, RUBY, lift=512)
    w.part = "snout"
    c, n = spot(FACE, 0, -0.22, 505)
    ball(w, c, 138, n, RUBY, 37, 15, skip=lambda o: o @ n < 0.0 or (o @ UP < -0.25 and o @ n > 0.35))
    for q, wide in enumerate((104, 76, 34)):
        w.plate(c + n * (150 - 4 * q) + UP * (58 - 24 * q), W.unit(n + UP * 0.35), s, (22, 24, wide), JADE)
    w.part = "ear"
    for e in (-1, 1):
        o = W.unit(UP * 0.80 + s * 0.60 * e + FACE * 0.08)
        nn = W.unit(FACE + s * 0.25 * e)
        for R, t in ((112, GOLD), (76, RUBY), (38, RUBY)):
            w.ring(o * 590, nn, R, 26, 32, max(8, int(R / 6)), t)
    boot(w, c + n * 120 - UP * 104, s, UP * 1.0, 2.5, JADE, W.BLUE, GOLD)   # and the other one
    w.part = "tooth"
    for e in (-1, 1):
        for q, L in ((0.45, 62), (0.85, 40)):
            p = c + n * 118 * math.cos(q) + s * 122 * math.sin(q) * e - UP * 34
            w.rod([p, p - UP * L], 24, 18, 32, W.BLUE, normal=n, taper=lambda t: 1.15 - 0.8 * t)


def boot(w, c, f, u, k, t, sole, lace):
    """None of them match."""
    p, f, u, s = loose(c, u, f)
    w.part = "boot"
    for q in range(4):
        w.ring(p(-20 * k, (18 + 21 * q) * k), u, (20 + 1.6 * q) * k, 20 * k, 7 * k, 8, t if q != 3 else lace)
    for q, (x, R) in enumerate(((8, 19), (28, 18), (46, 13))):
        w.ring(p(x * k, (6 - q) * k), f, R * k, 19 * k, 7 * k, 7, t)
    w.part = "sole"
    for q in range(3):
        w.plate(p((-26 + 32 * q) * k, -16 * k), u, f, (38 * k, 9 * k, 30 * k), sole)
    w.part = "lace"
    for q in range(3):
        w.plate(p((1 - 3 * q) * k, (22 + 17 * q) * k), W.unit(f + u * 0.3), s, (6 * k, 9 * k, 30 * k), lace)


def trombone(w, c, f, u, k):
    p, f, u, s = loose(c, u, f)
    w.part = "trombone"
    a = [p(-60 * k, 0), p(190 * k, 0), p(214 * k, -10 * k), p(214 * k, -30 * k), p(190 * k, -40 * k), p(-60 * k, -40 * k)]
    w.rod(a, 13 * k, 13 * k, 46, GOLD, normal=s)
    b = [p(-60 * k, 0), p(-130 * k, 0), p(-160 * k, 14 * k), p(-160 * k, 42 * k), p(-130 * k, 56 * k), p(-20 * k, 56 * k)]
    w.rod(b, 14 * k, 14 * k, 42, GOLD, normal=s)
    for q, R in enumerate((14, 20, 30, 48)):
        w.ring(p((-4 + 26 * q) * k, 56 * k), f, R * k, 25 * k, 7 * k, 8 + 2 * q, GOLD if q < 3 else RUBY)
    for x in (-40, 40, 180):
        w.plate(p(x * k, -20 * k), s, u, (9 * k, 9 * k, 34 * k), RUBY)
    w.ring(p(-76 * k, -40 * k), f, 13 * k, 22 * k, 7 * k, 7, JADE)


def bicycle(w, c, n, R):
    a, b = W.tangent_pair(n)
    w.part = "bicycle"
    w.ring(c, n, R, 22, 17, int(R / 5), RUBY)
    w.ring(c, n, R - 26, 12, 11, int(R / 6), GOLD)
    for k in range(16):
        g = math.tau * k / 16
        o = a * math.cos(g) + b * math.sin(g)
        w.rod([c + o * 16, c + o * (R - 38)], 6, 6, 46, W.BLUE, normal=n)
    w.ring(c, n, 13, 34, 8, 6, GOLD)


def bone(w, a, b, k, t):
    f = W.unit(b - a)
    n = W.tangent_pair(f)[0]
    s = np.cross(n, f)
    w.part = "bone"
    w.rod([a + f * 9 * k, b - f * 9 * k], 17 * k, 15 * k, max(30, np.linalg.norm(b - a) / 3), t, normal=n)
    for c in (a, b):
        for e in (-1, 1):
            w.plate(c + s * 11 * k * e, n, f, (20 * k, 20 * k, 23 * k), t)


def ground(x, z):
    return -720 + 0.0009 * x * x + 0.16 * max(0, -z)


def hoard(w):
    r = np.random.default_rng(21)
    G = lambda x, z, h=0: np.array([x, ground(x, z) + h, z])
    done = []
    def free(c, gap):
        L = np.linalg.norm(c)
        if L > 1030 or L < 660 or any(np.linalg.norm(c - q) < gap for q in done):
            return False
        done.append(c)
        return True
    for c in (G(520, 520, 90), G(-560, 480, 90), G(-300, 720, 40), G(300, 700, 60)):
        done.append(c)
    trombone(w, G(520, 500, 130), np.array([0.80, 0.42, -0.35]), np.array([-0.3, 0.9, 0.3]), 1.25)
    bicycle(w, G(-590, 470, 150), W.unit(np.array([0.35, 0.15, 0.9])), 140)
    c = G(-250, 700, 150)                                            # a road sign, with hyenas on it
    n = W.unit(np.array([0.15, 0.2, 1]))
    x = W.unit(np.cross(UP, n))
    y = np.cross(n, x)
    w.part = "sign"
    P = [c + y * 100, c - y * 62 - x * 98, c - y * 62 + x * 98]
    for a, b in zip(P, P[1:] + P[:1]):
        w.rod([a, b], 26, 14, 40, RUBY, normal=n)
    w.plate(c - y * 6, n, x, (28, 10, 52), GOLD)
    w.plate(c + y * 16 + x * 28, n, x, (20, 10, 24), GOLD)
    for q in (-1, 1):
        w.plate(c - y * 32 + x * 17 * q, n, y, (9, 10, 28), GOLD)
    w.rod([c - y * 80, c - y * 230 + x * 20], 15, 15, 40, W.BLUE, normal=n)
    A = G(720, -60, 0)                                               # half a tent
    w.part = "tent"
    for i in range(7):
        for e in (-1, 1):
            for q in range(3):
                h = 1 - (q + 0.5) / 3
                v = W.unit(np.array([0.5, 0, 0.86]))
                o = np.cross(UP, v)
                w.plate(A + v * (i - 3) * 50 + o * 130 * (1 - h) * e + UP * 215 * h, W.unit(o * e * 215 + UP * 130), v, (74, 9, 46), (JADE, W.BLUE)[i % 2] if i < 6 or q else RUBY)
    c = G(-700, -120, 60)
    w.part = "pan"
    for R in (76, 46, 16):
        w.ring(c, W.unit(np.array([0.6, 0.5, 0.5])), R, 12 if R < 70 else 26, 30, max(6, int(R / 5)), JADE)
    w.rod([c + UP * 74, c + UP * 190 - Z * 20], 22, 12, 40, GOLD, normal=X)
    k = 0
    for i in range(900):
        x, z = r.uniform(-900, 900), r.uniform(-850, 800)
        c = G(x, z, 26)
        if abs(x) < 170 and z > 200 or not free(c, 128):
            continue
        k += 1
        n = W.unit(UP + r.normal(0, 0.4, 3))
        f = on_(r.uniform(0, math.tau), 0, 1)
        if k % 3 == 0:
            t = (RUBY, JADE, GOLD)[k // 3 % 3]
            boot(w, c, f, n, r.uniform(1.05, 1.35), t, (GOLD, RUBY, JADE)[k // 3 % 3], (JADE, GOLD, RUBY)[k // 3 % 3])
        else:
            L = r.uniform(90, 160)
            o = W.unit(f + UP * r.uniform(-0.1, 0.5))
            bone(w, c - o * L / 2, c + o * L / 2, r.uniform(1.1, 1.7), (W.BLUE, GOLD, W.BLUE, RUBY)[k % 4])
    w.part = "rib"                                                   # an elephant's, or two
    for i, a in enumerate((0.12, 3.05, 3.85, 4.55, 5.35)):
        for e in (-1, 1):
            b = on_(a + 0.15 * e, 0, 800)
            b[1] = ground(b[0], b[2]) - 10
            o = np.cross(UP, on_(a, 0, 1)) * e
            w.rod([b, b + UP * 190 - o * 60, b + UP * 370 - o * 20, b + UP * 500 + o * 90], 44, 26, 58, W.BLUE if e > 0 else GOLD, normal=on_(a, 0, 1), taper=lambda t: 1.2 - 0.75 * t)


def den(w):
    r = np.random.default_rng(8)
    HOLES = [(0.38, 300), (2.80, 330), (3.95, 200), (5.05, 260)]
    for i, (a, y) in enumerate(HOLES):
        d = W.unit(on_(a, y, math.sqrt(1080 ** 2 - y * y)))
        u, v = W.tangent_pair(d)
        w.part = "hole"
        for q in range(3):
            m = 19 - 2 * q
            for k in range(m):
                g = math.tau * (k + 0.5 * (q % 2)) / m
                o = u * math.cos(g) + v * math.sin(g)
                w.plate(d * (1068 + 30 * q) + o * (150 - 16 * q), W.unit(-d + o * -0.6), np.cross(d, o), (34, 22, math.tau * 150 / m * 0.9), RUBY if q else GOLD)
        if i in (0, 1, 2):
            c = d * 1030 - UP * 10
            f = W.unit(-d + Z * 0.4)
            s = np.cross(UP, f)
            w.part = "cub"
            ball(w, c, 72, UP, lambda o: RUBY if math.sin(5 * o[0] + 2) * math.sin(6 * o[1]) * math.sin(5 * o[2] + 1) > 0.28 else GOLD, 30, 11)
            ball(w, c + f * 72 - UP * 20, 34, UP, RUBY, 24, 10)
            w.plate(c + f * 110 - UP * 8, f, s, (14, 11, 24), JADE)
            for e in (-1, 1):
                w.ring(c + UP * 74 + s * 54 * e, f, 28, 13, 13, 9, RUBY)
                w.ring(c + W.unit(f + s * 0.5 * e + UP * 0.28) * 80, W.unit(f + s * 0.5 * e + UP * 0.28), 14, 12, 9, 7, JADE)
    w.part = "paw"
    for i in range(46):
        a = 2.39996 * i
        d = at(-0.35 + 1.1 * ((i * 0.618) % 1), a)
        if d @ Z > 0.84 or any(np.linalg.norm(d * 1080 - on_(p, q, math.sqrt(1080 ** 2 - q * q))) < 230 for p, q in HOLES):
            continue
        x = np.cross(UP, d)
        g = r.uniform(-0.8, 0.8)
        v = np.cross(d, x) * math.cos(g) + x * math.sin(g)
        x = np.cross(v, d)
        w.plate(d * 1108, d, x, (34, 12, 42), JADE)
        for q in range(4):
            w.plate(d * 1108 + v * (38 - 7 * abs(q - 1.5)) + x * (q - 1.5) * 21, d, v, (15, 12, 20), JADE)
    w.part = "root"
    for i in range(30):
        a, R = 2.39996 * i, 220 + 600 * math.sqrt((i + 0.5) / 30)
        top = on_(a, math.sqrt(1092 ** 2 - R * R) - 4, R)
        L = r.uniform(110, 260) * (0.5 if top @ Z > 600 else 1)
        w.rod([top, top - UP * L * 0.4 + X * r.normal(0, 30), top - UP * L * 0.75 + Z * r.normal(0, 40), top - UP * L + X * r.normal(0, 60)], 32, 26, 46, (JADE, W.BLUE, JADE)[i % 3], normal=Z, taper=lambda t: 1.2 - 0.95 * t)


def build(w):
    her(w)
    hoard(w)
    den(w)
    w.part = "earth"
    courses(w, lambda d, i, k: W.BLUE, base=1156, tall=102, wide=138)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "fur", "eye", "snout", "ear", "tooth", "boot", "sole", "lace", "trombone", "bicycle", "sign", "tent", "pan", "bone", "rib", "hole", "cub", "paw", "root")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Ribcage", "membrane": "Webs", "cytoplasm": ("Burr", "layers"), "sky": "Tyrants"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Warthog", "element": "Mass", "count": 4},
    {"species": "Dungbeetle", "element": "Time", "count": 4},
    {"species": "Jerboa", "element": "Charge", "count": 4},
    {"species": "Gecko", "element": "Space", "count": 4},
]
HIVES = []
