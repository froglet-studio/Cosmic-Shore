"""The far end of a tube of old lava, on a hot island, about an hour's walk underground."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "onlyaninchdeep"
SEED = 5213
NAME = "Please Do Not Tell the Ones Who Are Still Outside"
DESCRIPTION = "The volcano finished about four thousand years ago, and when the lava had run out of the middle it left a tunnel behind, going all the way down to the sea. People used to hide in it from pirates. Now you pay and you go down with a guide, forty at a time, and it is all red and black and very well lit. The last bit is the best bit. The guide puts up a hand and everybody stops. You are standing at the edge of the biggest hole that you have ever seen. It goes down as far as the roof goes up. There are people who sit down. There are people who say that they are quite all right where they are, thank you. The guide says to keep hold of the children. And then the guide says, does anybody want to throw a stone. A small one. And there is always one person who does. And nobody is ready for it. It goes plip. And the whole of the hole wobbles. It is a pool, and it is about an inch deep. You were looking at the roof. Then you all laugh, much too loudly, and the guide waits, and then they ask you to do one thing for them, and it is the name of this cell. The core is the bit of the roof that hangs down in the middle. So is the other half of it."
ORIGIN = {
    "maker": "a guide who says it nine times a day",
    "today": "if it goes down exactly as far as it goes up then throw a stone in",
    "needs": "a round tunnel of black and red lava with ledges running along the sides like the marks round a bath, the roof all drips and ribs, lamps hidden in the cracks, a line of people along the edge holding on to each other, one sitting down, a guide with one hand up, a very small stone in the air, rings going out across the water, and underneath all of it, upside down and just as good, the same tunnel and the same ledges and the same lamps, and the same people, holding on to each other by the feet",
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



WL = -70.0


class Twice:
    """whatever is put above the water is put under it as well, upside down"""
    def __init__(self, w):
        object.__setattr__(self, "w", w)

    def __setattr__(self, k, v):
        setattr(self.w, k, v)

    def __getattr__(self, k):
        return getattr(self.w, k)

    def plate(self, c, n, a, s, t):
        c = np.array(c, float); m = np.array([1.0, -1.0, 1.0]); self.w.plate(c, n, a, s, t); d = c * m + UP * 2 * WL
        if float(np.linalg.norm(d)) < 1130:
            self.w.plate(d, np.array(n, float) * m, np.array(a, float) * m, s, t)


def rock(w):
    r = np.random.default_rng(5); T = Twice(w)
    T.part = "rock that hangs down"
    n = 40
    for j in range(13):
        th = 0.10 + j * 0.128; y0 = 540 * math.cos(th); rr = 540 * math.sin(th) * 1.06; m = max(6, int(math.tau * rr / 84))
        for k in range(m):
            a = math.tau * (k + 0.5 * (j % 2)) / m; o = on_(a, 0, 1); R = rr + 14 * math.sin(5 * a + j) ; c = on_(a, y0, R)
            if c[1] < WL + 40:
                continue
            crack = abs(math.sin(3.0 * a + 0.9 * math.sin(0.02 * y0) + 0.004 * y0)) < 0.17
            T.plate(c * (0.965 if crack else 1.0), W.unit(o * math.sin(th) + UP * math.cos(th) + r.normal(size=3) * 0.06), W.unit(np.cross(UP, o)), (84 * 0.95 if j else 60, 18, math.tau * rr / m * 0.93), GOLD if crack else (RUBY if (j // 3) % 2 else W.BLUE))
    T.part = "drip of lava"
    for q in range(46):
        g = 2.39996 * q; R = 575 + 330 * math.sqrt((q + 0.5) / 46); top = math.sqrt(max(0, 1060 ** 2 - R * R)); L = 70 + 230 * r.random() ** 1.6
        if math.sin(g) > 0.70 and R > 700:
            continue
        T.rod([on_(g, top - L * t, R) for t in np.linspace(0, 1, max(3, int(L / 40)))], 44, 44, 44, RUBY if q % 3 else W.BLUE, normal=on_(g, 0, 1), taper=lambda t: 1.3 - 1.0 * t) if False else [T.plate(on_(g, top - L * (i + 0.5) / max(2, int(L / 46)), R), on_(g, 0, 1), UP, ((46 - 30 * i / max(2, int(L / 46))), (46 - 30 * i / max(2, int(L / 46))), L / max(2, int(L / 46)) * 0.95), RUBY if q % 3 else JADE) for i in range(max(2, int(L / 46)))]


def tube(w):
    r = np.random.default_rng(9); T = Twice(w); n = 38
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1)
        if math.sin(a) > 0.76:
            continue
        for j in range(9):
            th = 0.02 + j * 0.107; R = 1072 * math.cos(th); y = 1072 * math.sin(th) + 20; ledge = j in (1, 3, 5)
            T.part = "ledge like the mark round a bath" if ledge else "wall of the tube"
            if ledge:
                T.plate(on_(a, y, R - 46), W.unit(UP + o * 0.10), o, (math.tau * R / n * 0.98, 24, 104), RUBY if j != 3 else GOLD)
            else:
                T.plate(on_(a, y, R + 6 * math.sin(3 * a + j)), W.unit(o * math.cos(th) + UP * math.sin(th) + r.normal(size=3) * 0.05), W.unit(UP * math.cos(th) - o * math.sin(th)), (math.tau * R / n * 0.95, 16, 104), W.BLUE)
    T.part = "rib of the roof"
    for q in range(9):
        z = -760 + 180 * q
        for i in range(20):
            g = 0.92 + (math.pi - 1.84) * i / 19; RR = math.sqrt(max(0, 1085 ** 2 - z * z)) - 20
            if RR * math.sin(g) > 430 and RR > 450:
                T.plate(np.array([RR * math.cos(g), RR * math.sin(g), z]), W.unit(np.array([math.cos(g), math.sin(g), 0])), Z, (72, 20, 44), W.BLUE if q % 2 else RUBY)
    T.part = "lamp in a crack"
    for q in range(12):
        a = 0.60 - q * (math.pi + 1.20) / 11; c = on_(a, 92, 985); T.ring if 0 else None; T.plate(c, on_(a, 0, 1), UP, (44, 22, 34), JADE); T.plate(c + UP * 34, on_(a, 0, 1), UP, (26, 14, 22), GOLD)
    w.part = "edge that you stand on"
    for k in range(46):
        a = math.tau * k / 46
        if math.sin(a) > 0.80:
            continue
        w.plate(on_(a, WL + 0.0, 1010), UP, on_(a, 0, 1), (math.tau * 1010 / 46 * 0.96, 26, 150), W.BLUE)
    w.part = "ring going out across the water"
    for q, R in enumerate((640, 700, 770, 850)):
        m = int(math.tau * R / 74)
        for k in range(m):
            a = math.tau * k / m
            if math.sin(a) > 0.93 or (k + q) % 6 == 0:
                continue
            w.plate(on_(a, WL, R), UP, on_(a + math.pi / 2, 0, 1), (15 + 5 * q, 8, 69), JADE)


def visitors(w):
    T = Twice(w); q = 0
    for k in range(18):
        a = 0.66 - k * (math.pi + 1.32) / 17; c = on_(a, WL + 20, 975); f = -on_(a, 0, 1); s = np.cross(UP, f); t = (JADE, RUBY, GOLD)[k % 3]; k_ = 0.50 + 0.05 * (k % 3)
        T.part = "guide with one hand up" if k == 3 else "somebody holding on"
        sit = k == 12
        for j in range(2 if sit else 4):
            T.w.part = T.w.part; h = 46 * k_ * 1.9
            for i in range(6):
                g = math.tau * i / 6; o = f * math.cos(g) + s * math.sin(g); T.plate(c + UP * (h * (j + 0.5)) + o * (40 - 5 * j) * k_ * 1.3, o, UP, (42 * k_ * 1.2, 14, h * 0.93), t if j else W.BLUE)
        top = c + UP * h * (2 if sit else 4)
        for o in W.fibonacci(11):
            T.plate(top + UP * 22 + o * 23, o, UP - o * o[1] + X * 0.01, (21, 12, 21), GOLD if t != GOLD else JADE)
        for e in (-1, 1):
            if k == 3 and e > 0:
                pts = (top - UP * 14 + s * 26, top + UP * 40 + s * 40, top + UP * 92 + s * 40)
            else:
                pts = (top - UP * 14 + s * 26 * e, top - UP * 44 + s * 62 * e, top - UP * 50 + s * 100 * e)
            for i in range(2):
                d = pts[i + 1] - pts[i]; L = float(np.linalg.norm(d)); T.plate((pts[i] + pts[i + 1]) / 2, f, d / L, (13, 13, L * 0.95), t)
    T.part = "very small stone"
    T.plate(np.array([-300.0, 150.0, 760.0]), UP, X, (26, 26, 26), GOLD)


def build(w):
    rock(w)
    visitors(w)
    tube(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "rock that hangs down", "drip of lava", "wall of the tube", "ledge like the mark round a bath", "rib of the roof", "lamp in a crack", "edge that you stand on", "ring going out across the water", "somebody holding on", "guide with one hand up", "very small stone")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Pterosaurs", "membrane": "Welldeep", "cytoplasm": ("Desertisland", "whorl"), "sky": "Eggtimers"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Olm", "element": "Mass", "count": 3},
    {"species": "CaveFish", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Isopod", "element": "Space", "count": 2},
]
HIVES = []
