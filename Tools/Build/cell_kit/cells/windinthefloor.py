"""A long way under a dry canyon in New Mexico, in a room that nobody had seen, in 1986."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "windinthefloor"
SEED = 5212
NAME = "The Floor Was Roaring"
DESCRIPTION = "It was not much of a cave. It was a hole in a dry canyon, ninety feet deep, and at the bottom there was some rubble, and a hundred years ago some men had taken all of the bat droppings out of it for the garden, and gone away. But when the weather was about to change, the floor roared. You could put your ear to it. There was wind coming up between the stones. So some people from Colorado asked if they could dig, and they were told that they could not, and they asked again for about ten years. Then they dug. It took them three weekends in two years, and on the third one the stones fell in, and the wind blew the dust up over their heads. That was a Monday. They have found a hundred and fifty miles of it since. It is still going. There is a room with chandeliers in it. They are made of something like salt, as white as a sheet, and they hang down from the roof, eighteen feet long, all antlers and claws and feathers. They have been growing with nobody there since before there were people. You have got to take off your boots to go past them. If you want to go now you can not. They have put a door on it, and when the weather is about to change, the door whistles. The core is where they all start from."
ORIGIN = {
    "maker": "wind that wanted to get out",
    "today": "if the floor is roaring then there is something under it",
    "needs": "a great black room of rock with no way in but one small ragged hole, white crystal chandeliers hanging down everywhere, each one a bunch of branches that fork and fork again and curl up at the ends like antlers, crystal bushes growing up out of the floor to meet them, long hairs of crystal so thin that they move if you breathe, a lake as clear as nothing at all, yellow and red crusts round the edge of it, three very small people with lamps on their heads and no boots on, a row of boots, a rope, and in the middle, hanging in the dark, the biggest one of all, with branches going out of it in every direction",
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



FL = -700.0


def antler(w, r, p, d, L, wd, depth, tip, team, droop):
    """a branch that forks, and forks again, and curls up at the end"""
    n = max(2, int(round(L / 62))); q = p.copy()
    for i in range(n):
        d = W.unit(d + UP * droop * (-0.10 if depth > 1 else 0.24) + r.normal(size=3) * 0.07); s = L / n; c = q + d * s / 2; rr = float(np.linalg.norm(c))
        if rr > 1115 or rr < 470 or (c[2] > 560 and abs(c[0]) < 300 and abs(c[1]) < 300):
            return
        wdi = wd * (1 - 0.28 * i / n); w.plate(c, W.unit(np.cross(d, UP + X * 0.21)), d, (wdi, wdi * 0.42, s * 0.95), team if depth or i < n - 1 else tip); q = q + d * s
    if depth:
        e1 = W.unit(np.cross(d, W.unit(r.normal(size=3)))); k = 3 if depth > 1 else 2
        for j in range(k):
            g = math.tau * j / k + r.uniform(-0.4, 0.4); o = e1 * math.cos(g) + np.cross(d, e1) * math.sin(g); antler(w, r, q + o * wd * 0.4, W.unit(d + o * r.uniform(0.55, 0.95)), L * r.uniform(0.62, 0.80), wd * 0.66, depth - 1, tip, team, droop)


def biggest(w):
    r = np.random.default_rng(31)
    w.part = "heart of the biggest one"
    for i, d in enumerate(W.fibonacci(700)):
        h = 26 + 50 * r.random() ** 2; w.plate(d * (478 + h / 2), W.unit(np.cross(d, r.normal(size=3))), d, (34, 34, h), RUBY if i % 4 else GOLD)
    w.part = "great branch"
    for i, d in enumerate(W.fibonacci(38)):
        if d[2] > 0.80:
            continue
        antler(w, r, d * 540, W.unit(d + UP * (-0.25 if d[1] < 0.5 else 0.0)), 190, 40, 2 if i % 2 else 1, GOLD, JADE, 1.0)
    for d in ((0.45, 0.35, 0.82), (-0.5, 0.2, 0.84), (0.5, -0.32, 0.80), (-0.42, -0.42, 0.80), (0.02, 0.60, 0.80), (0.05, -0.62, 0.78)):
        d = W.unit(np.array(d)); s = W.unit(d - Z * d[2]); antler(w, r, d * 535, W.unit(s + d * 0.25), 150, 38, 1, GOLD, JADE, 0.6)


def room_(w):
    r = np.random.default_rng(8)
    w.part = "black rock"
    for i, d in enumerate(W.fibonacci(900)):
        if d[2] > 0.70 or d[1] < -0.60:
            continue
        R = 1080 + 26 * math.sin(6 * d[0] + 2) * math.sin(5 * d[1]) + 14 * r.random(); w.plate(d * R, W.unit(d + r.normal(size=3) * 0.12), W.unit(np.cross(d, UP + X * 0.1)), (104, 12, 74), W.BLUE)
    w.part = "chandelier"
    for q in range(13):
        a = 0.62 - q * (math.pi + 1.24) / 12; R = 800 - 130 * (q % 3); y = math.sqrt(1060 ** 2 - R * R) - 6
        for j in range(4):
            g = math.tau * j / 4 + q; antler(w, r, on_(a, y, R) + on_(g, 0, 24), W.unit(-UP + on_(g, 0, 0.42)), 180 + 60 * (q % 2), 40, 2, (GOLD if q % 2 else RUBY), W.BLUE if q % 3 == 1 else JADE, 1.0)
    w.part = "floor of the room"
    for R in range(80, 900, 86):
        m = int(math.tau * R / 98)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 86) % 2)) / m; p = on_(a, 0, R); lake = (p[0] + 420) ** 2 / 330 ** 2 + (p[2] - 380) ** 2 / 300 ** 2
            if lake < 1 or math.hypot(R + 42, abs(FL) + 34) > 1130:
                continue
            w.plate(on_(a, FL - 18 + 16 * r.random(), R), W.unit(UP + r.normal(size=3) * 0.10), on_(a, 0, 1), (88, 20, 80), RUBY if lake < 1.5 else W.BLUE)
    w.part = "lake as clear as nothing"
    for i in range(-4, 5):
        for j in range(-4, 5):
            if (i / 4.3) ** 2 + (j / 4.0) ** 2 < 1:
                w.plate(np.array([-420.0 + 74 * i, FL - 12, 380.0 + 74 * j]), UP, X, (70, 7, 70), JADE)
    w.part = "yellow crust"
    for q in range(38):
        g = math.tau * q / 38; c = np.array([-420 + 345 * math.cos(g), FL + 6, 380 + 315 * math.sin(g)])
        if float(np.linalg.norm(c)) < 1090:
            for j in range(2):
                w.plate(c + UP * 15 * j - on_(g, 0, 14 * j), W.unit(UP + on_(g, 0, -0.3)), on_(g + math.pi / 2, 0, 1), (34 - 10 * j, 11, 50), GOLD if (q + j) % 3 else RUBY)
    w.part = "crystal bush"
    for q in range(17):
        g = 2.39996 * q + 0.3; R = 600 + 250 * ((q * 0.618) % 1); p = on_(g, FL + 6, R)
        if math.sin(g) > 0.86 or (p[0] + 420) ** 2 / 360 ** 2 + (p[2] - 380) ** 2 / 330 ** 2 < 1:
            continue
        for j in range(3):
            h = math.tau * j / 3 + q; antler(w, r, p + on_(h, 0, 14), W.unit(UP + on_(h, 0, 0.55)), 92 + 36 * (q % 3), 26, 1, GOLD, (JADE, RUBY, W.BLUE)[q % 3], 0.2)
    w.part = "somebody with no boots on"
    for x, z, a, t in ((430, 640, 2.3, RUBY), (560, 520, 2.8, GOLD), (-690, -120, 0.6, RUBY)):
        p, f, u, s = man(w, np.array([float(x), FL + 8, float(z)]), on_(a, 0, 1), t, 0.72, W.BLUE, ((0.5, 0.7), (0.9, 2.0)), W.BLUE); w.ring(p(0, 366, 0), u, 46, 24, 14, 10, GOLD if t == RUBY else RUBY); w.plate(p(0, 372, 54), f, u, (26, 20, 26), GOLD)
        for g in range(6):
            o = s * math.cos(math.tau * g / 6) + u * math.sin(math.tau * g / 6); w.plate(p(0, 372, 0) + f * 170 + o * 32, W.unit(o - f * 0.2), W.unit(f + o * 0.2), (8, 6, 170), GOLD)
    w.part = "row of boots"
    for q in range(6):
        c = np.array([250.0 + 46 * q, FL + 8, 790.0 - 26 * q]); w.plate(c + UP * 14 + Z * 14, UP, Z, (28, 22, 66), RUBY); w.ring(c + UP * 46 - Z * 8, UP, 15, 42, 9, 7, RUBY)


def build(w):
    biggest(w)
    room_(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "heart of the biggest one", "great branch", "black rock", "chandelier", "floor of the room", "lake as clear as nothing", "yellow crust", "crystal bush", "somebody with no boots on", "row of boots")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Batroost", "membrane": "Goldmine", "cytoplasm": ("Offthecliff", "clumps"), "sky": "Sentries"}
FLORA = [
    {"species": "Heliconia", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "BirdOfParadise", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "TravellersPalm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "Harvestman", "element": "Time", "count": 4},
    {"species": "Swift", "element": "Charge", "count": 4},
    {"species": "FlyingFrog", "element": "Space", "count": 4},
]
HIVES = []
