"""The room where they make the noises for the wireless, during the storm."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "celeryforbones"
SEED = 5135
NAME = "The Horse Is Two Halves of a Coconut"
DESCRIPTION = "There is no storm. There is a sheet of tin on a string and a man called Dennis. There is no horse. If you want an army to go by in the snow then you want a stocking with some flour in, and two people who can keep time. Fire is a sweet paper. A broken leg is a stick of celery, and they have it for lunch afterwards. There is a door in the middle of the room that does not go anywhere, and it has got nine locks on it, and they are all different, and somebody has come in by it every Thursday for thirty years. They have to do it in their socks. They have all got the same piece of paper. On page eleven the ship goes down, and it takes four people and a bath. At home it is dark, and they have put the light out so as to hear it better, and nobody is breathing. The core is what they do it to. It is round, and it hangs in a ring on springs so that it cannot feel the floor, and it hears everything. It heard a man swallow once in the middle of a funeral. It does not know that it is coconuts. It has never been told. It thinks that there has been a storm in here since 1931, and a great many horses, and it is ever so worried about the lady on the boat."
ORIGIN = {
    "maker": "four people in their socks, and Dennis",
    "today": "if you want rain then you want dried peas",
    "needs": "a round padded room with quilted walls in squares, a big tin sheet hanging on ropes and shaking, a canvas drum with a handle for the wind, a tin bath full of water with somebody's arms in it, trays of gravel and sand and straw to walk on, a row of shoes in pairs, a door standing by itself in a frame with nine locks, a wall of bells and hooters and rattles on hooks, a pair of coconut halves in two hands, a bunch of celery, a sieve of peas, a music stand with pages falling, a red light, a clock, curly wires, and in the middle a gigantic old round microphone with a mesh front hanging in a metal ring on springs",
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


def microphone(w):
    """It does not know that it is coconuts."""
    w.part = "mesh"
    def skin_(x, y, d):
        if d @ FACE > 0.30:
            return GOLD if (int((x + 3) * 11) + int((y + 3) * 11)) % 2 else None
        return W.BLUE if (int((d @ FACE + 1) * 9) % 3) else JADE
    coat(w, skin_, 1500, 486)
    w.part = "band of the microphone"
    a = 0.30; r = math.sqrt(1 - a * a) * 520; w.ring(FACE * a * 520, FACE, r, 60, 28, 58, JADE); w.ring(FACE * 0.08 * 520, FACE, 524, 44, 22, 60, RUBY)
    w.part = "bars across the front"
    for i in range(-3, 4):
        x = 0.22 * i; h = math.sqrt(max(0, 0.86 - x * x)); w.rod([spot(FACE, x, y, 522)[0] for y in np.linspace(-h, h, 13)], 17, 22, 60, JADE, normal=FACE)
    w.part = "name on the front"
    p, m = spot(FACE, 0, -0.08, 548)
    for e in (-1, 0, 1):
        w.plate(p + X * 74 * e, m, X, (92, 14, 70), RUBY)
    for e in (-1, 0, 1):
        w.ring(p + X * 66 * e + m * 14, m, 22, 12, 12, 9, GOLD)
    w.part = "ring that it hangs in"
    R = 740
    for t in np.linspace(0, math.tau, 65)[:-1]:
        d = X * math.cos(t) + UP * math.sin(t); w.plate(d * R - Z * 60, d, np.cross(Z, d), (70, 26, 66), W.BLUE if int(t * 10.2) % 4 else RUBY)
    w.part = "spring"
    for k in range(8):
        g = math.tau * (k + 0.5) / 8; d = X * math.cos(g) + UP * math.sin(g); s = np.cross(Z, d)
        w.rod([d * (540 + 175 * t) - Z * 60 + s * 25 * math.cos(30 * t) + Z * 25 * math.sin(30 * t) for t in np.linspace(0, 1, 46)], 11, 11, 25, GOLD, normal=d)


def somebody(w, c, o, t, hands, k=1.0, sit=0):
    """Stout, in socks. hands = (out to the side, up, forward) from each shoulder."""
    s = np.cross(UP, o)
    for e in (-1, 1):
        w.rod([c + s * 24 * e * k, c + s * 20 * e * k + UP * 96 * k], 30 * k, 30 * k, 36, W.BLUE, normal=o); w.plate(c + s * 26 * e * k + o * 20 * k - UP * 8, UP, o, (32 * k, 18, 62 * k), GOLD if t != GOLD else RUBY)
    w.rod([c + UP * 102 * k, c + UP * 214 * k], 86 * k, 62 * k, 40, t, normal=o); h = c + UP * 264 * k; ball(w, h, 42 * k, UP, W.BLUE, 27, 15)
    ball(w, h + UP * 6 - o * 5, 50 * k, UP, t, 28, 13, skip=lambda d: d[1] < 0.15 or d @ o > 0.55)
    for e in (-1, 1):
        w.plate(h + o * 45 * k + s * 15 * e * k + UP * 4, o, UP, (10, 9, 13), t)
    out = []
    for e, (x, y, z) in zip((-1, 1), hands):
        b = c + UP * 200 * k + s * 50 * e * k; q = c + UP * (200 + y) * k + s * x * k + o * z * k; w.rod([b, (b + q) / 2 - UP * 22 * k, q], 23 * k, 21 * k, 36, t, normal=o); out.append(q)
    return out


def noises(w):
    F = -640.0
    w.part = "somebody in socks"
    c = on_(math.pi / 2 - 0.66, F, 800); o = W.unit(np.array([-c[0] * 0.6, 0, 300.0])); q = somebody(w, c, o, RUBY, ((-40, 40, 70), (60, 40, 70)), k=1.45)
    w.part = "half a coconut"
    for p, e in zip(q, (-1, 1)):
        ball(w, p + o * 30, 62, UP, GOLD, 32, 18, skip=lambda d, e=e, s=np.cross(UP, o): (d @ s) * e > 0.2)
    w.part = "somebody in socks"
    c = on_(math.pi / 2 + 0.66, F, 800); o = W.unit(np.array([-c[0] * 0.4, 0, 400.0])); q = somebody(w, c, o, JADE, ((-90, 96, 20), (90, 96, 20)), k=1.45)
    w.part = "tin sheet"
    s = np.cross(UP, o); b = c + UP * 620 + o * 30 
    for i in range(-3, 4):
        for j in range(6):
            w.plate(b + s * 58 * i + UP * (-52 * j + 60) + o * 26 * math.sin(1.1 * j + 0.7 * i), W.unit(o + UP * 0.5 * math.cos(1.1 * j + 0.7 * i)), UP, (55, 9, 50), W.BLUE if (i + j) % 4 else JADE)
    for e in (-1, 1):
        w.rod([b + s * 150 * e + UP * 90, b + s * 150 * e + UP * 230], 9, 9, 46, GOLD, normal=o)
    w.part = "wind machine"
    c = np.array([-690.0, -520.0, -250.0]); o = W.unit(np.array([0.9, 0, 0.4])); s = np.cross(UP, o)
    for k in range(20):
        g = math.tau * k / 20; d = o * math.cos(g) + UP * math.sin(g); w.plate(c + d * 128 + UP * 20, d, s, (32, 14, 190), GOLD if k % 2 else W.BLUE)
    w.rod([c + s * 110 + UP * 20, c + s * 160 + UP * 20, c + s * 165 + UP * 80, c + s * 210 + UP * 84], 16, 16, 38, RUBY, normal=o)
    for e in (-1, 1):
        for f in (-1, 1):
            w.rod([c + s * 110 * e + UP * 20, c + s * 116 * e + o * 100 * f - UP * 150], 22, 22, 50, W.BLUE, normal=s)
    w.part = "somebody in socks"
    somebody(w, c + s * 270 - UP * 130, W.unit(o - s * 0.6), GOLD, ((-90, -70, 30), (50, -20, 50)))
    w.part = "tin bath"
    c = np.array([640.0, -590.0, -330.0]); o = W.unit(np.array([-0.9, 0, 0.45])); s = np.cross(UP, o)
    for q_ in range(3):
        for k in range(22):
            g = math.tau * k / 22; d = s * math.cos(g) * 1.45 + o * math.sin(g); w.plate(c + d * (92 + 13 * q_) + UP * (-40 + 40 * q_), W.unit(s * math.cos(g) / 1.45 + o * math.sin(g)), UP, (36, 11, 37), W.BLUE if q_ < 2 else RUBY)
    for i in range(-2, 3):
        for j in (-1, 0, 1):
            w.plate(c + s * 48 * i + o * 48 * j + UP * (18 + 9 * math.sin(2 * i + j)), W.unit(UP + s * 0.3 * math.cos(2 * i + j)), s, (44, 9, 44), JADE)
    w.part = "splash"
    for j in range(12):
        g = 2.4 * j; w.plate(c + UP * (66 + 13 * j) + on_(g, 0, 24 + 7 * j), on_(g, 0, 1), UP, (11, 9, 25), JADE)
    w.part = "somebody in socks"
    somebody(w, c - o * 190 - UP * 60, o, RUBY, ((-40, -60, 130), (40, -60, 130)))
    w.part = "door by itself"
    c = np.array([0.0, -640.0, -760.0]); o = Z
    for e in (-1, 1):
        w.rod([c + X * 130 * e, c + X * 130 * e + UP * 420], 34, 40, 70, GOLD, normal=o)
    w.rod([c - X * 146 + UP * 436, c + X * 146 + UP * 436], 34, 40, 70, GOLD, normal=o)
    for i in (-1, 0, 1):
        for j in range(5):
            w.plate(c + X * 72 * i + UP * (44 + 80 * j), o, UP, (68, 20, 75), RUBY if (i + j) % 2 else W.BLUE)
    for j in range(9):
        p = c + X * 96 + UP * (40 + 42 * j) + o * 24; w.plate(p, o, X, (24, 14, 44), GOLD if j % 2 else JADE); w.ring(p + o * 14 - X * 30, o, 11, 9, 7, 7, GOLD)
    w.part = "tray to walk on"
    for i, (x, z) in enumerate(((-300, 600), (-110, 660), (80, 670), (270, 610))):
        c = np.array([float(x), F - 26, float(z)]); t = (GOLD, JADE, RUBY, GOLD)[i]
        for e in (-1, 1):
            w.plate(c + X * 80 * e, X, Z, (34, 12, 150), t); w.plate(c + Z * 74 * e, Z, X, (34, 12, 150), t)
        for j in range(14):
            h = 2.4 * j; r = 15 * math.sqrt(j + 0.5); p = c + on_(h, 0, r)
            if i % 2:
                w.plate(p, W.unit(UP + on_(h, 0, 0.4)), on_(h, 0, 1), (18, 15, 21), W.BLUE)
            else:
                w.rod([p - X * 18, p + X * 18 + UP * 8], 8, 8, 34, W.BLUE, normal=UP)
    w.part = "shoes in pairs"
    for i in range(9):
        a = math.pi / 2 + 1.0 + (math.tau - 2.0) * i / 8; b = on_(a, F + 6, 640); o = -on_(a, 0, 1); s = np.cross(UP, o)
        for e in (-1, 1):
            w.plate(b + s * 22 * e, UP, o, (30, 16, 84), (RUBY, JADE, GOLD)[i % 3]); w.plate(b + s * 22 * e - o * 24 + UP * 22, UP, o, (30, 24, 34), (RUBY, JADE, GOLD)[i % 3])
    w.part = "celery"
    c = np.array([420.0, F + 40, 560.0])
    for j in range(6):
        d = W.unit(UP + X * (j - 2.5) * 0.10 + Z * 0.12 * math.sin(2 * j)); w.rod([c + X * 7 * (j - 2.5), c + X * 7 * (j - 2.5) + d * 130], 16, 14, 42, JADE, normal=Z); w.plate(c + X * 7 * (j - 2.5) + d * 152, Z, d, (30, 9, 34), JADE)
    w.part = "page"
    for j in range(9):
        p = np.array([-380 + 24 * j, -480 + 92 * j, 590 - 40 * math.sin(j)]); 
        if np.linalg.norm(p) < 1080:
            w.plate(p, W.unit(Z + UP * math.sin(2 * j) + X * math.cos(3 * j)), W.unit(UP + X * math.sin(j)), (50, 6, 66), W.BLUE)


def padded(w):
    w.part = "quilted wall"
    A0, A1 = math.pi / 2 + 0.58, math.pi / 2 + math.tau - 0.58; n = 40
    for q in range(12):
        y = -560 + 112 * q; R = min(980, math.sqrt(1095 ** 2 - (abs(y) + 56) ** 2))
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n; o = -on_(a, 0, 1); f = (k + q) % 2
            w.plate(on_(a, y, R), W.unit(o + UP * (-0.0012 * y if y > 300 else 0)), UP, ((A1 - A0) * R / n * 0.90, 30 if f else 15, 103), W.BLUE if f or (k // 2 + q // 2) % 4 else RUBY)
            if f and q % 2 and k % 4 == 1:
                w.plate(on_(a, y, R - 24), o, UP, (13, 9, 13), GOLD)
    w.part = "bell on a hook"
    for i in range(22):
        a = math.pi / 2 + 0.80 + (math.tau - 1.6) * i / 21; y = 215 - 34 * (i % 2); c = on_(a, y, 890); o = -on_(a, 0, 1); s = np.cross(UP, o); t = (GOLD, RUBY, JADE)[i % 3]; w.rod([c + UP * 44, c + UP * 90], 7, 7, 40, W.BLUE, normal=o)
        if i % 4 == 0:
            for j in range(4):
                w.ring(c + UP * (30 - 22 * j), UP, 15 + 11 * j, 20, 8, 8 + j, t)
        elif i % 4 == 1:
            w.ring(c, o, 40, 14, 12, 13, t); w.plate(c, o, UP, (56, 8, 56), W.BLUE)
        elif i % 4 == 2:
            for j in range(4):
                w.ring(c + s * (-50 + 30 * j), s, 11 + 9 * j, 27, 8, 8, t)
        else:
            w.rod([c + UP * 40, c - UP * 20], 13, 13, 30, t, normal=o); w.plate(c - UP * 40, o, UP, (54, 30, 36), t)
    w.part = "red light"
    c = np.array([0.0, 700.0, 640.0]); w.ring(c, W.unit(Z - UP * 0.4), 46, 30, 16, 12, GOLD); ball(w, c + Z * 10, 32, UP, RUBY, 20, 14)
    w.part = "floor"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 100.0 * i, 100.0 * j
            if 330 < math.hypot(x, z) < 850:
                w.plate(np.array([x, -696.0, z]), UP, X, (95, 14, 95), W.BLUE)
    w.part = "curly wire"
    for x, z in ((-250, -500), (300, -480), (0, 560)):
        P = [np.array([x * (0.7 + 0.3 * t) + 26 * math.cos(40 * t), -560 - 116 * t, z * (0.85 + 0.25 * t) + 26 * math.sin(40 * t)]) for t in np.linspace(0, 1, 40)]; w.rod(P, 9, 9, 24, RUBY, normal=UP)


def build(w):
    microphone(w)
    noises(w)
    padded(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "mesh", "band of the microphone", "bars across the front", "name on the front", "ring that it hangs in", "spring", "somebody in socks", "half a coconut", "tin sheet", "wind machine", "tin bath", "splash", "door by itself", "tray to walk on", "shoes in pairs", "celery", "page", "quilted wall", "bell on a hook", "red light", "floor", "curly wire")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Horseshoes", "cytoplasm": ("Farriery", "whorl"), "sky": "Hecameoverfaint"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
