"""The inside of a very big dome, with the painters still up in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "oneisthebrother"
SEED = 5125
NAME = "One of the Angels Owes Him Money"
DESCRIPTION = "It is wet plaster. You have until lunch, and then it is a wall. So they come up in the dark with a candle, eleven ladders, and they lie down on the planks, and they paint what is over their noses. It runs up your sleeves. You cannot see what you have done, because you are too close. You have to go down eleven ladders and have a look, and then it is, oh dear, and up you go. There are four hundred angels. They are holding up all of the clouds, and one of them has got tired of it. There is a man falling out of a chariot, and there is a horse that has seen him go. The angel with the donkey's ears is his brother. It is a very good likeness. His brother has written to say that he will pay. He has written back that it is dry now. There is somebody down there, very small, in a red hat, and he shouts up. He shouts, when will it be finished. The core is the sun. It is the middle of the whole thing, and all of the angels are pointing at it. It still wants a face, and nobody has been able to agree about the expression."
ORIGIN = {
    "maker": "eleven ladders and a very sore neck",
    "today": "if it is dry then it is finished, whatever you think of it",
    "needs": "the inside of a great dome with painted clouds in rings and rows of angels with spread wings holding them up, all flying round, trumpets, a chariot with a wheel off and a horse with its legs out and a man upside down, one angel with long donkey's ears, gold ribs going up to the top, wooden scaffolding poles tied with rope with planks on, painters lying flat on their backs with brushes up, buckets hanging from ropes, a ladder, a tiny man in a red hat a long way down, and in the middle an enormous golden sun with wavy rays and a face half sketched in dotted lines",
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


def sun(w):
    """Nobody has been able to agree about the expression."""
    w.part = "sun"
    def skin_(x, y, d):
        if d @ FACE > 0 and x > 0.02 and math.hypot(x - 0.32, y - 0.10) < 0.13:
            return None
        if d @ FACE > 0.2 and x < 0:
            return W.BLUE                                            # this half is only drawn on
        return GOLD
    coat(w, skin_, 1300, 490)
    w.part = "half of a face"
    round_eye(w, 0.32, 0.10, [(82, 24, W.BLUE), (54, 26, JADE)], 512)
    w.rod([spot(FACE, x, 0.36 + 0.05 * math.cos(6 * (x - 0.32)), 522)[0] for x in np.linspace(0.14, 0.52, 6)], 28, 26, 36, RUBY, normal=FACE)
    w.rod([spot(FACE, 0.50 * t, -0.42 + 0.20 * t * t, 520)[0] for t in np.linspace(0.05, 1, 9)], 34, 28, 34, RUBY, normal=FACE); ball(w, spot(FACE, 0.52, -0.14, 500)[0], 50, UP, RUBY, 26, 14)
    w.part = "other half, dotted"
    for j in range(12):
        g = math.tau * j / 12; p, m = spot(FACE, -0.32 + 0.16 * math.cos(g), 0.10 + 0.16 * math.sin(g), 520); w.plate(p, m, W.unit(np.cross(m, X * math.cos(g) + UP * math.sin(g))), (12, 14, 28), JADE)
    for j in range(7):
        t = j / 6; p, m = spot(FACE, -0.50 * t - 0.04, -0.42 - 0.12 * t * t, 520); w.plate(p, m, X, (12, 14, 26), JADE)
        if j < 5:
            p, m = spot(FACE, -0.16 - 0.08 * j, 0.36 - 0.05 * j / 4, 520); w.plate(p, m, X, (12, 14, 26), JADE)
    w.part = "nose"
    w.rod([spot(FACE, 0.0, 0.14, 520)[0], spot(FACE, 0.05, -0.06, 530)[0], spot(FACE, 0.0, -0.18, 530)[0]], 30, 34, 40, GOLD, normal=FACE)
    w.part = "ray"
    for j in range(18):
        g = math.tau * j / 18; d = X * math.cos(g) + UP * math.sin(g); s = np.cross(FACE, d); L = 230 if j % 2 else 150
        wav = 26 if j % 2 else 0
        w.rod([d * (508 + L * t) + s * wav * math.sin(math.tau * t) for t in np.linspace(0, 1, 7)], 66, 26, 44, GOLD if j % 2 else RUBY, normal=FACE, taper=lambda t: 1.15 - 0.95 * t)


def angel(w, p, o, u, k, t, ears=False):
    s = np.cross(u, o)
    w.part = "angel"
    w.rod([p - u * 80 * k - s * 50 * k, p - u * 30 * k - s * 14 * k, p + u * 16 * k], 40 * k, 24 * k, 42 * k, t, normal=o, taper=lambda q: 1.4 - 0.5 * q)
    w.plate(p + u * 46 * k + o * 8, o, u, (28 * k, 24 * k, 30 * k), W.BLUE); w.ring(p + u * 76 * k, W.unit(u + o * 0.7), 20 * k, 7, 7, 8, GOLD)
    for e in (-1, 1):
        for j in range(3):
            g = 0.15 + 0.42 * j; d = s * e * math.cos(g) + u * math.sin(g)
            w.plate(p + u * 8 * k + d * (62 - 6 * j) * k - o * 10, o, d, (24 * k, 9, 92 * k), W.BLUE)
        w.rod([p + u * 16 * k + s * 16 * e * k + o * 10, p + u * 60 * k + s * 40 * e * k + o * 20], 11 * k, 11 * k, 50 * k, t, normal=o)
        if ears:
            w.rod([p + u * 58 * k + s * 12 * e * k, p + u * 110 * k + s * 30 * e * k + o * 6], 20 * k, 11, 36 * k, RUBY, normal=o)


def dome(w):
    def P(a, th, r=935):
        """th from the way in's own floor up over the top, 0 is level"""
        return np.array([math.cos(th) * math.cos(a), math.sin(th), math.cos(th) * math.sin(a)]) * r
    def open_(p):
        return W.unit(p) @ FACE > 0.80
    w.part = "gold rib"
    for i in range(12):
        a = math.tau * (i + 0.5) / 12
        Q = [P(a, th, 965) for th in np.linspace(-0.62, 1.38, 26)]; Q = [p for p in Q if not (math.sin(a) > 0.9 and W.unit(p)[1] < 0.80)]
        if len(Q) > 1:
            w.rod(Q, 46, 34, 76, GOLD if i % 2 else RUBY, normal=on_(a + math.pi / 2, 0, 1))
    w.part = "plaster"
    for q in range(15):
        th = -0.62 + 0.142 * q; n = max(6, int(48 * math.cos(th)))
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n; p = P(a, th, 1010)
            if open_(p):
                continue
            up_ = W.unit(np.array([-math.sin(th) * math.cos(a), math.cos(th), -math.sin(th) * math.sin(a)]))
            cloud = math.sin(3 * a + 2.4 * q) + math.sin(7 * a - 1.3 * q)
            w.plate(p, W.unit(p), up_, (math.tau * 1010 * math.cos(th) / n * 0.92, 13, 132), W.BLUE if -0.8 < cloud < 0.6 else (JADE if cloud > 0 else (RUBY if q % 2 else W.BLUE)))
    m = 0
    for (th, n, k) in ((-0.40, 13, 1.0), (0.02, 13, 1.05), (0.44, 11, 1.0), (0.86, 7, 0.95)):
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n + 0.1 * th; p = P(a, th, 905)
            if W.unit(p) @ FACE > 0.72:
                continue
            m += 1; o = -W.unit(p); u = W.unit(np.array([-math.sin(th) * math.cos(a), math.cos(th), -math.sin(th) * math.sin(a)]) + 0.35 * on_(a + math.pi / 2, 0, 1) * math.sin(2.1 * m))
            angel(w, p, o, u, k * 1.5, (RUBY, JADE, GOLD, RUBY, JADE)[m % 5], ears=(m == 9))
            if m % 3 == 0:
                w.part = "trumpet"
                s = np.cross(u, o); w.rod([p + u * 50 * k + o * 26, p + u * 60 * k + o * 30 + s * 90], 13, 13, 44, GOLD, normal=o); w.ring(p + u * 62 * k + o * 31 + s * 104, W.unit(s), 20, 22, 9, 8, GOLD)


def planks(w):
    def stage(c, along, n):
        o = np.cross(UP, along)
        w.part = "scaffolding"
        for e in (-1, 1):
            for f in (-1, 1):
                b = c + along * 130 * e + o * 52 * f
                Q = [b + UP * y for y in (-250, -160, -70, 20)]; Q = [q for q in Q if 580 < np.linalg.norm(q) < 1080]
                if len(Q) > 1:
                    w.rod(Q, 16, 16, 84, GOLD, normal=o)
            w.rod([c + along * 130 * e - o * 70 - UP * 30, c + along * 130 * e + o * 70 - UP * 30], 15, 15, 68, GOLD, normal=UP)
        w.rod([c - along * 120 + o * 52 - UP * 230, c + along * 120 + o * 52 - UP * 50], 12, 12, 70, GOLD, normal=o)
        w.part = "plank"
        for j in (-1, 0, 1):
            w.rod([c - along * 160 + o * 38 * j, c + along * 160 + o * 38 * j], 35, 13, 104, W.BLUE, normal=UP)
        w.part = "painter on his back"
        b = c + UP * 34
        w.rod([b - along * 100, b - along * 24, b + along * 44], 44, 32, 46, (JADE, RUBY)[n % 2], normal=UP); w.plate(b + along * 72, UP, along, (32, 34, 32), W.BLUE)
        w.rod([b + along * 30 + o * 20, b + along * 46 + o * 24 + UP * 60, b + along * 50 + o * 20 + UP * 110], 14, 14, 44, (JADE, RUBY)[n % 2], normal=o); w.rod([b + along * 50 + o * 20 + UP * 116, b + along * 54 + o * 20 + UP * 170], 9, 9, 40, GOLD, normal=o); w.plate(b + along * 55 + o * 20 + UP * 182, o, UP, (15, 13, 24), RUBY)
        w.part = "bucket"
        q = c - along * 90 + o * 70 - UP * 90; w.ring(q, UP, 26, 40, 9, 8, W.BLUE); w.ring(q + UP * 14, UP, 11, 9, 16, 5, (RUBY, GOLD, JADE)[n % 3]); w.rod([q + UP * 24, c - along * 90 + o * 60 - UP * 14], 5, 5, 40, GOLD, normal=o)
    stage(np.array([-520.0, 420.0, 470.0]), W.unit(np.array([0.7, 0, 0.7])), 0)
    stage(np.array([560.0, 330.0, 440.0]), W.unit(np.array([0.7, 0, -0.7])), 1)
    stage(np.array([-690.0, -60.0, -200.0]), W.unit(np.array([0.3, 0, -1.0])), 2)
    stage(np.array([610.0, 60.0, -420.0]), W.unit(np.array([0.6, 0, 0.7])), 3)
    stage(np.array([80.0, 760.0, -180.0]), X, 4)
    w.part = "ladder"
    a, b = np.array([600.0, -720.0, 430.0]), np.array([640.0, 260.0, 420.0]); d = W.unit(b - a); s = W.unit(np.cross(d, Z)); o = np.cross(s, d)
    for e in (-1, 1):
        w.rod([a + s * 44 * e, b + s * 40 * e], 15, 15, 80, GOLD, normal=o)
    for q in range(15):
        w.plate(a + (b - a) * (q + 0.5) / 15, o, s, (12, 13, 78), GOLD)
    w.part = "somebody down there"
    c = np.array([-110.0, -940.0, 330.0]); person(w, c, UP, W.unit(Z - X * 0.1), RUBY, legs=RUBY, k=0.75, arms=((2.4, 0.4), (2.4, 0.4))); w.ring(c + UP * 116, UP, 24, 9, 20, 9, RUBY)
    w.part = "floor a long way down"
    for i in range(-5, 6):
        for j in range(-5, 6):
            x, z = 108.0 * i, 108.0 * j
            if math.hypot(x, z) < 540:
                y = -960 + 0.00018 * (x * x + z * z) * 0; p = np.array([x, -965.0, z]); 
                if np.linalg.norm(p) < 1115:
                    w.plate(p, UP, X, (100, 14, 100), W.BLUE if (i + j) % 2 else JADE)
    w.part = "horse and chariot"
    c = np.array([-470.0, 640.0, -430.0]); f = W.unit(np.array([0.8, 0.3, -0.5])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    w.rod([c - f * 80, c, c + f * 70], 72, 60, 48, W.BLUE, normal=u); w.rod([c + f * 76 + u * 20, c + f * 120 + u * 100], 44, 34, 50, W.BLUE, normal=s); w.rod([c + f * 116 + u * 110, c + f * 186 + u * 84], 38, 30, 38, W.BLUE, normal=u)
    for x in (-70, 56):
        for e in (-1, 1):
            w.rod([c + f * x + s * 26 * e - u * 20, c + f * (x * 1.8 + 10 * e) + s * 30 * e - u * 80], 20, 18, 50, W.BLUE, normal=s)
    q = c - f * 230; w.ring(q - u * 30, s, 62, 20, 15, 15, GOLD); w.rod([q - f * 60 + u * 40, q + f * 50 + u * 30], 90, 24, 56, RUBY, normal=u); w.rod([q + f * 60, c - f * 90], 12, 12, 50, GOLD, normal=u)


def build(w):
    sun(w)
    planks(w)
    dome(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "sun", "half of a face", "other half, dotted", "nose", "ray", "angel", "trumpet", "gold rib", "plaster", "scaffolding", "plank", "painter on his back", "bucket", "ladder", "somebody down there", "floor a long way down", "horse and chariot")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Chandeliers", "cytoplasm": ("Petal", "rings"), "sky": "Dawn"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Flittermouse", "element": "Space", "count": 4},
]
HIVES = []
