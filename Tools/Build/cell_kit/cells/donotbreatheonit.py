"""A very clean room, with the roundest thing in the world in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "donotbreatheonit"
SEED = 5147
NAME = "Please Do Not Breathe on It"
DESCRIPTION = "There is a lump of metal in a cellar near Paris, and it is a kilogram. It is not about a kilogram. It is the kilogram. It lives under three glass bells, like a cheese that somebody is frightened of, and it takes three people with three keys to go and look at it. They got it out in 1989 to give it a wipe. They weighed it. It was a tiny bit wrong. But it cannot be wrong, because it is the kilogram, so everything else in the world had to be. You were a little bit heavier that day. It was not the biscuits. They said that this would not do. So some other people grew a crystal, and they gave it to a man called Achim, and he polished it with his hands for months. A machine cannot do it. He went by the feel. It is so round that if it was as big as the world then the highest mountain would come up to your chest. The core is that ball. You can see the whole of the room in it, and the window, and yourself, with a very big nose. They have counted what is in it. It is a two, and a one, and a five, and then twenty-three more. When you put it down it goes on turning for ages. Everybody has to hold their breath. It has got one mark on it. It is Achim's thumb. He has not said."
ORIGIN = {
    "maker": "a man called Achim, with his thumbs",
    "today": "if you breathe on it then you have to start again",
    "needs": "a bright bare round room with panelled walls and lamps in rings, people in long white coats and hairnets standing well back with their hands behind them, one man leaning in with a cloth, thin beams of light coming in from lenses all round, a great pair of scales with a feather on one side, a small lump of metal under three glass bells one inside another, three men with a key each, and in the middle an enormous perfectly round shining ball on three padded claws, with a bent window reflected in it and one thumbprint",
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



FL = -720.0


def ball_(w):
    """A machine cannot do it. He went by the feel."""
    w.part = "roundest thing in the world"
    def skin_(x, y, d):
        if y < -0.34 - 0.30 * math.cos(x) * 0.4:
            return W.BLUE                                            # the floor of the room, in it
        return JADE
    coat(w, skin_, 1700, 490)
    w.part = "window in it"
    for i in range(3):
        for j in range(3):
            if (i, j) in ((0, 2),):
                pass
            pts = [spot(FACE, 0.24 + 0.185 * i + 0.03 * (j - 1), 0.10 + 0.195 * j + 0.05 * (1 - i) * 0.6 + e, 514)[0] for e in (0.045, 0.125)]
            for q in pts:
                w.plate(q, W.unit(q), UP, (78, 13, 38), GOLD)
    w.part = "table in it"
    for k in range(27):
        x = -0.98 + 1.96 * k / 26; p, n = spot(FACE, x, -0.42 - 0.13 * math.cos(1.5 * x), 514); w.plate(p, n, X, (20, 14, 36), RUBY)
    w.part = "yourself in it"
    c = (-0.27, -0.02)
    for R, b, t in ((0.15, 20, RUBY),):
        for k in range(26):
            g = math.tau * k / 26; p, n = spot(FACE, c[0] + 0.80 * R * math.cos(g), c[1] + 1.30 * R * math.sin(g), 514); q = spot(FACE, c[0] + 0.80 * R * math.cos(g + 0.05), c[1] + 1.30 * R * math.sin(g + 0.05), 514)[0]; w.plate(p, n, q - p, (b, 14, 20), t)
    p, n = spot(FACE, c[0], c[1] - 0.03, 536); w.ring(p, n, 26, 30, 25, 11, RUBY)
    for e in (-1, 1):
        p, n = spot(FACE, c[0] + 0.062 * e, c[1] + 0.085, 516); w.plate(p, n, UP, (14, 13, 22), RUBY)
    w.rod([spot(FACE, c[0] + 0.05 * z, c[1] - 0.125, 516)[0] for z in (-1, 0, 1)], 10, 12, 22, RUBY, normal=FACE)
    for e in (-1, 1):
        w.rod([spot(FACE, c[0] + e * (0.05 + 0.16 * t), c[1] - 0.20 - 0.12 * t * t, 514)[0] for t in np.linspace(0, 1, 5)], 22, 14, 26, RUBY, normal=FACE)
    w.part = "thumbprint"
    p, n = spot(FACE, 0.62, -0.16, 514); s, v = W.tangent_pair(n)
    for R in (12, 25, 38):
        for k in range(int(R / 2.4)):
            g = math.tau * k / int(R / 2.4)
            if math.sin(g) > -0.75:
                w.plate(p + s * 0.78 * R * math.cos(g) + v * R * math.sin(g), n, -s * 0.78 * math.sin(g) + v * math.cos(g), (6, 12, 13), GOLD)
    w.part = "claw"
    for k in range(3):
        a = math.tau * k / 3 + math.pi / 2 + math.pi; o = on_(a, 0, 1); w.rod([o * 250 + UP * FL, o * 330 - UP * 620, o * 392 - UP * 470, o * 456 - UP * 330], 54, 44, 62, GOLD, normal=o); ball(w, o * 470 - UP * 290, 34, o, RUBY, 20, 12)
    w.ring(UP * (FL + 16), UP, 250, 34, 60, 26, GOLD)


def coat_person(w, c, f, k, hair, hands=((0.1, -0.9), (0.1, -0.9))):
    p, f, u, s = man(w, c, f, W.BLUE, k, GOLD, hands, W.BLUE)
    w.part = "hairnet"; w.ring(p(-2, 322 * k), UP, 44 * k, 22, 12, 12, hair); w.ring(p(-2, 342 * k), UP, 28 * k, 14, 22, 9, hair)
    w.part = "white coat"
    for e in (-1, 1):
        for g in (-1, 1):
            w.plate(p(30 * g * k, 92 * k, 30 * e * k), f, u, (56 * k, 12, 64 * k), W.BLUE)
    w.plate(p(50 * k, 190 * k, 26 * k), f, u, (24 * k, 8, 30 * k), hair)
    return p, f, u, s


def room_(w):
    w.part = "panel"
    for j in range(10):
        y = -620 + 128 * j; R = min(1045, math.sqrt(1112 ** 2 - (abs(y) + 64) ** 2) - 10); n = 36
        for k in range(n):
            a = math.tau * (k + 0.5) / n
            if math.sin(a) < 0.73:
                w.plate(on_(a, y, R), on_(a, 0, 1), UP, (math.tau * R / n * 0.955, 14, 122), JADE if j == 4 and k % 3 == 1 else W.BLUE)
    w.part = "lamp"
    for R, y in ((330, 985), (560, 860)):
        for k in range(int(R / 34)):
            a = math.tau * k / int(R / 34); w.ring(on_(a, y, R), W.unit(on_(a, y, R)), 36, 16, 20, 11, GOLD); w.plate(on_(a, y + 6, R), W.unit(on_(a, y, R)), X, (34, 9, 34), JADE)
    w.part = "floor"
    for r in range(330, 860, 88):
        n = int(math.tau * r / 110)
        for k in range(n):
            a = math.tau * (k + 0.5 * ((r // 88) % 2)) / n; w.plate(on_(a, FL - 12, r), UP, on_(a, 0, 1), (104, 14, 83), W.BLUE)
    w.part = "lens"
    for k in range(9):
        a = math.tau * k / 9 - math.pi / 2; y = 170 if k % 2 else -60; o = W.unit(on_(a, y, 900))
        if math.sin(a) > 0.6:
            continue
        for h, R, t in ((940, 62, RUBY), (900, 50, GOLD), (866, 58, RUBY)):
            w.ring(o * h, o, R, 30, 17, 15, t)
        w.ring(o * 856, o, 30, 10, 26, 10, JADE)
        w.part = "beam of light"; w.rod([o * 840, o * 540], 11, 11, 72, JADE, normal=UP); w.part = "lens"


def others(w):
    w.part = "Achim"
    p, f, u, s = coat_person(w, np.array([-600.0, FL, 330.0]), W.unit(X * 0.9 - Z * 0.35), 1.35, RUBY, ((1.0, 0.25), (0.6, -0.1)))
    w.plate(p(178, 372, -56), f, u, (74, 13, 74), JADE)
    w.part = "scientist who is standing well back"
    for k, a in enumerate((-0.35, -0.75, -1.25, -1.9, -2.4, -2.85)):
        coat_person(w, on_(a, FL, 780), -on_(a, 0, 1), 1.0 + 0.08 * (k % 3), (JADE, RUBY, GOLD)[k % 3])
    w.part = "kilogram"
    c = np.array([-330.0, FL, 690.0]); w.ring(c + UP * 20, UP, 128, 36, 40, 24, GOLD); w.ring(c + UP * 52, UP, 104, 24, 60, 20, W.BLUE); w.ring(c + UP * 84, UP, 22, 38, 20, 9, RUBY); w.ring(c + UP * 122, UP, 22, 34, 20, 9, RUBY)
    w.part = "glass bell"
    for R, H in ((46, 120), (76, 170), (108, 226)):
        for k in range(int(R / 7)):
            a = math.tau * k / int(R / 7); w.rod([c + on_(a, 66, R), c + on_(a, 66 + H * 0.62, R)] + [c + on_(a, 66 + H * (0.62 + 0.38 * math.sin(t)), R * math.cos(t)) for t in (0.5, 0.95)], 5, 5, 40, JADE, normal=on_(a, 0, 1))
        w.ring(c + UP * (74 + H), UP, 11, 18, 9, 6, JADE)
    w.part = "scales"
    c = np.array([420.0, FL, 640.0]); w.ring(c + UP * 14, UP, 84, 28, 50, 17, GOLD); w.rod([c + UP * 28, c + UP * 330], 30, 30, 52, GOLD, normal=Z); d = W.unit(X + UP * 0.13); w.rod([c + UP * 318 - d * 170, c + UP * 318 + d * 170], 26, 20, 44, GOLD, normal=Z)
    for e in (-1, 1):
        q = c + UP * 318 + d * 166 * e
        for k in range(3):
            g = math.tau * k / 3; w.rod([q, q - UP * 170 + on_(g, 0, 62)], 6, 6, 44, W.BLUE, normal=on_(g + 1.57, 0, 1))
        w.ring(q - UP * 176, UP, 68, 13, 14, 17, RUBY); w.ring(q - UP * 184, UP, 40, 9, 40, 11, RUBY)
    q = c + UP * 318 + d * 166 - UP * 150
    w.part = "feather"
    w.rod([q - X * 60, q + X * 70 + UP * 34], 7, 7, 34, JADE, normal=Z)
    for k in range(9):
        for e in (-1, 1):
            w.plate(q + X * (-40 + 13 * k) + UP * (4 + 3.4 * k + 13 * e), Z, W.unit(X * 0.7 + UP * e), (8, 6, 30), JADE)
    q = c + UP * 318 - d * 166 - UP * 150; w.part = "weight"
    w.ring(q, UP, 26, 40, 24, 10, W.BLUE); w.ring(q + UP * 32, UP, 13, 20, 12, 7, GOLD)
    w.part = "man with a key"
    for k, (x, z) in enumerate(((640, 330), (740, 150), (790, -40))):
        t = (RUBY, JADE, GOLD)[k]; p, f, u, s = man(w, np.array([float(x), FL, float(z)]), W.unit(-X * 0.7 + Z * 0.7), t, 1.05, W.BLUE, ((0.7, 0.5), (0.1, -0.9)), W.BLUE)
        q = p(140, 330, -48); w.ring(q + u * 40, s, 24, 11, 11, 10, GOLD); w.rod([q + u * 18, q - u * 60], 11, 11, 26, GOLD, normal=f); w.plate(q - u * 46 + f * 15, s, f, (12, 9, 24), GOLD); w.part = "man with a key"


def build(w):
    ball_(w)
    others(w)
    room_(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "roundest thing in the world", "window in it", "table in it", "yourself in it", "thumbprint", "claw", "panel", "lamp", "floor", "lens", "beam of light", "Achim", "hairnet", "white coat", "scientist who is standing well back", "kilogram", "glass bell", "scales", "feather", "weight", "man with a key")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Stitches", "cytoplasm": ("Bubbles", "layers"), "sky": "Leadlight"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Butterfly", "element": "Mass", "count": 4},
    {"species": "Lacewing", "element": "Time", "count": 4},
    {"species": "Silkmoth", "element": "Charge", "count": 4},
    {"species": "Shieldbug", "element": "Space", "count": 4},
]
HIVES = []
