"""Under a hedge in a front garden in south London, on a Sunday evening in March 1966."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, line

KEY = "dogfoundit"
SEED = 5206
NAME = "The Dog Found It"
DESCRIPTION = "The best football cup in the world was in a glass case, at a stamp show, with six guards round it. On the Sunday the guards had a cup of tea, and when they came back they had still got the case. It was on every front page. There were police at the airports. They looked in lorries, and they dug up a garden, and somebody was sent a bit of the lid in the post. It was no good, the football was in the summer, and there were fifteen countries coming to win a cup, and there was not one. They had a man make another, in secret, to be going on with. Then a week later a man called David went out to the telephone in his slippers, and he took the dog. The dog was called Pickles. Pickles went under the hedge by the car next door and he would not come out. There was something in there done up in newspaper, with a lot of string. David thought that it was a bomb. He put it down. Then he picked it up. He went in and he said to his wife, I have found it, and she was not all that interested in football. Then the police thought that it was him. But they let him go, and England won it. So Pickles went to the dinner. He was in a film. He had his own medal, and they let him lick the plates. The core is the cup. It could hear somebody sniffing."
ORIGIN = {
    "maker": "a dog who would not come out from under a hedge",
    "today": "if all of the police are looking then take the dog for a walk",
    "needs": "the inside of a big garden hedge at dusk, as if you were as small as a beetle, with leaves and twigs going up all round and over the top, street lamps shining in through the gaps, a parked car, a garden gate, two milk bottles, a gnome, a pair of tartan slippers with a man in them holding on to a lead, two policemen with torches looking in quite the wrong place, a red telephone box, a lost ball, and in the middle, half out of its newspaper with the string chewed through, one enormous gold cup with two handles, and a black and white dog with his nose right up to it",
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


def wide(y):
    return float(np.interp(y, (-660, -610, -575, -520, -470, -430, -330, -200, 0, 220, 380, 440), (330, 320, 200, 170, 200, 300, 440, 510, 545, 548, 560, 600)))


def cup(w):
    """It could hear somebody sniffing."""
    ys = (-660, -615, -575, -520, -470, -420, -345, -265, -180, -90, 0, 90, 180, 270, 360, 440)
    w.part = "gold cup"
    for q, (y0, y1) in enumerate(zip(ys[:-1], ys[1:])):
        r0, r1 = wide(y0), wide(y1); y = (y0 + y1) / 2; R = (r0 + r1) / 2; L = math.hypot(r1 - r0, y1 - y0); m = max(10, int(math.tau * R / 88)); m += m % 2
        for k in range(m):
            a = math.tau * (k + 0.5 * (q % 2)) / m; o = on_(a, 0, 1); al = W.unit(UP * (y1 - y0) + o * (r1 - r0)); nn = W.unit(o * (y1 - y0) - UP * (r1 - r0)); w.plate(on_(a, y, R), nn, al, (math.tau * R / m * 0.94, 9, L * 0.95), GOLD if q not in (8, 1) else (RUBY if k % 2 or q == 1 else GOLD))
    w.part = "rim"
    for k in range(44):
        a = math.tau * k / 44; w.plate(on_(a, 456, 606), UP, on_(a + math.pi / 2, 0, 1), (46, 34, math.tau * 606 / 44 * 0.95), RUBY)
    w.part = "inside of the cup"
    for R in (60, 150, 240, 330, 420, 510):
        m = max(6, int(math.tau * R / 88))
        for k in range(m):
            w.plate(on_(math.tau * k / m, 430, R), UP, on_(math.tau * k / m, 0, 1), (math.tau * R / m * 0.92, 11, 82), W.BLUE)
    w.part = "handle"
    for e in (-1, 1):
        w.rod([np.array([x * e, y, 0.0]) for x, y in ((590, 330), (680, 390), (790, 360), (840, 250), (815, 110), (730, -20), (630, -110), (548, -150))], 72, 50, 62, GOLD, normal=Z)
    w.part = "small winged person holding it up"
    for q in range(3):
        a = math.pi / 2 + math.tau * q / 3
        if q == 0:
            a = math.pi / 2
        c = on_(a, 0, 590); f = on_(a, 0, 1); s = np.cross(UP, f); ball(w, c + UP * 120, 30, UP, RUBY, 18, 10)
        for j in range(4):
            w.ring(c + UP * (70 - 38 * j), UP, (34, 26, 34, 46)[j], 36, 15, (9, 8, 9, 11)[j], RUBY)
        for e in (-1, 1):
            w.rod([c + UP * 78 + s * 30 * e, c + UP * 130 + s * 66 * e, c + UP * 200 + s * 60 * e], 18, 16, 44, RUBY, normal=f)
            for i in range(4):
                w.plate(c + UP * (60 - 26 * i) + s * e * (74 + 22 * (3 - i) * 0.6) - f * 8, f, W.unit(s * e + UP * (0.7 - 0.25 * i)), (20, 9, 78 - 8 * i), JADE)


def paper(w):
    w.part = "newspaper"
    r = np.random.default_rng(3)
    for q in range(26):
        a = math.pi / 2 + (0.55 + 0.115 * q)
        for j in range(4):
            y = -600 + 88 * j; R = max(wide(y), wide(y + 60)) + 64 + 46 * math.sin(1.7 * q + 0.8 * j) + 26 * (3 - j) * 0 + 12 * j; o = on_(a, 0, 1)
            if j == 3 and q % 3 == 1:
                continue
            nn = W.unit(o + on_(a + math.pi / 2, 0, 1) * 0.5 * math.cos(1.7 * q + 0.8 * j) - UP * 0.12); c = on_(a, y, R); w.plate(c, nn, UP, (math.tau * R / 54 * 0.98, 7, 84), W.BLUE)
            for i in range(3):
                w.plate(c + nn * 7 + UP * (24 - 24 * i), nn, np.cross(UP, nn), (7, 4, math.tau * R / 54 * (0.66 if i != 2 else 0.4)), RUBY)
    w.part = "string that has been chewed"
    for y, a0, a1 in ((-330, 2.0, 5.2), (-520, 2.2, 5.0)):
        w.rod([on_(a, y + 8 * math.sin(3 * a), max(wide(y), 380) + 128) for a in np.linspace(a0, a1, 30)], 13, 13, 62, JADE, normal=UP)


def dog(w):
    w.part = "Pickles"
    c = np.array([-400.0, FL + 6, 590.0]); f = W.unit(np.array([0.95, 0.0, 0.10])); s = np.cross(UP, f)
    D = np.array([1.0, 1.0, 1.0])
    for i, o in enumerate(W.fibonacci(96)):
        p = f * o[0] * 138 + UP * o[1] * 74 + s * o[2] * 70; w.plate(c + UP * 170 - f * 40 + p, W.unit(f * o[0] / 138 + UP * o[1] / 74 + s * o[2] / 70), f + UP * 0.01, (36, 12, 36), RUBY if o[0] < -0.35 or (abs(o[0] - 0.35) < 0.18 and o[1] > 0) else JADE)
    for a_ in (-1, 1):
        for b in (-1, 1):
            q = c - f * 40 + f * 94 * a_ + s * 40 * b; w.rod([q + UP * 122, q + UP * 60 + f * 8, q + UP * 8 + f * 6], 32, 32, 50, JADE, normal=f)
    w.rod([c + f * 70 + UP * 200, c + f * 128 + UP * 262], 66, 62, 40, JADE, normal=s)
    h = c + f * 156 + UP * 296
    for o in W.fibonacci(54):
        w.plate(h + o * 60, o, UP - o * o[1] + X * 0.01, (29, 13, 29), RUBY if o @ s > 0.35 or o @ s < -0.35 else JADE)
    w.rod([h + f * 52 - UP * 10, h + f * 120 - UP * 16], 50, 44, 34, JADE, normal=UP); w.plate(h + f * 142 - UP * 2, f, s, (28, 20, 36), W.BLUE)
    for e in (-1, 1):
        w.rod([h + s * 54 * e + UP * 34, h + s * 80 * e + UP * 8, h + s * 80 * e - UP * 50], 15, 42, 38, RUBY, normal=s); w.plate(h + f * 54 + s * 27 * e + UP * 20, W.unit(f + s * 0.4 * e), UP, (16, 10, 18), GOLD)
    w.rod([c - f * 172 + UP * 200, c - f * 212 + UP * 262, c - f * 208 + UP * 330], 22, 22, 42, JADE, normal=s)
    w.part = "medal"; w.ring(c + f * 104 + UP * 196, f, 20, 8, 18, 9, GOLD)


def hedge(w):
    r = np.random.default_rng(21)
    w.part = "leaf"
    for lay in range(2):
        for i in range(44):
            for j in range(14):
                g = math.tau * (i + 0.5 * (j % 2) + 0.5 * lay + r.uniform(-0.2, 0.2)) / 44; y = -590 + 108 * j + 54 * lay + r.uniform(-16, 16); R = (940 if lay else 820) + r.uniform(-24, 24)
                if abs(y) > 1000:
                    continue
                R = min(R, math.sqrt(1118 ** 2 - y * y) - 30 - 90 * (1 - lay))
                if (math.sin(g) > 0.70 and y < 640) or R < 200 or math.hypot(R, y) < 640 or math.sin(3 * g + 1) * math.sin(0.008 * y + g) > 0.52:
                    continue
                o = on_(g, 0, 1); p = on_(g, y, R); w.plate(p, W.unit(-o - UP * y / 1500 + r.normal(size=3) * 0.28), W.unit(UP + np.cross(UP, o) * r.uniform(-1.2, 1.2)), (52, 8, 88), JADE if (i * 3 + j) % 5 else W.BLUE)
    w.part = "twig"
    for q in range(22):
        a = 0.66 - q * (math.pi + 1.32) / 21; pts = [on_(a, FL + 10, 860)]
        for i in range(8):
            pts.append(on_(a + 0.09 * math.sin(1.9 * i + q), FL + 10 + 130 * (i + 1), min(880 + 30 * math.sin(i + q), math.sqrt(max(1, 1100 ** 2 - (FL + 10 + 130 * (i + 1)) ** 2)))))
        w.rod(pts, 30, 30, 66, RUBY, normal=on_(a, 0, 1), taper=lambda t: 1.35 - 0.9 * t)
    w.part = "earth with leaves on it"
    for R in range(80, 850, 82):
        m = int(math.tau * R / 96)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 82) % 2)) / m
            if math.hypot(R + 40, FL - 26) < 1118:
                w.plate(on_(a, FL - 18 + 8 * math.sin(4 * a + R), R), W.unit(UP + r.normal(size=3) * 0.09), on_(a, 0, 1), (90, 13, 77), W.BLUE)
    w.part = "policeman looking in the wrong place"
    for x, z, a in ((680, 400, 0.4), (780, 110, -0.7)):
        p, f, u, s = man(w, np.array([float(x), FL, float(z)]), on_(a, 0, 1), RUBY, 0.86, GOLD, ((0.4, 0.4), (1.0, 1.3)), RUBY)
        for j in range(4):
            w.ring(p(0, 372 + 22 * j, 0), u, (46, 40, 33, 20)[j], 21, 14, (11, 10, 9, 7)[j], RUBY)
        q = p(70, 250, 116); w.rod([q, q + f * 50], 20, 20, 44, JADE, normal=u); w.ring(q + f * 62, f, 24, 18, 9, 9, GOLD)
    w.part = "man in his slippers"
    p, f, u, s = man(w, np.array([-790.0, FL, 260.0]), W.unit(X + Z * 0.4), GOLD, 0.95, W.BLUE, ((0.9, 1.0), (0.3, 0.4)), JADE)
    for e in (-1, 1):
        w.plate(p(32 * e, 12, 26), u, f, (46, 26, 92), RUBY)
    a_ = p(-60, 214, 110); b_ = np.array([-400.0, FL + 262, 590.0]) + W.unit(np.array([0.95, 0.0, 0.10])) * 60; w.rod([a_ + (b_ - a_) * t - UP * 70 * 4 * t * (1 - t) for t in np.linspace(0, 1, 9)], 8, 8, 60, RUBY, normal=UP)
    w.part = "gnome"
    c = np.array([420.0, FL, 700.0])
    for j in range(3):
        w.ring(c + UP * (22 + 34 * j), UP, 42 - 5 * j, 32, 14, 9, RUBY)
    ball(w, c + UP * 124, 30, UP, GOLD, 17, 10)
    for j in range(4):
        w.ring(c + UP * (150 + 24 * j), UP, 30 - 7 * j, 23, 11, 8 - j, JADE)
    for j in range(3):
        w.plate(c + UP * (104 - 18 * j) + Z * 34, Z, UP, (40 - 11 * j, 12, 17), W.BLUE)
    w.part = "milk bottle"
    for x in (560, 610):
        c = np.array([float(x), FL, 620.0]); w.ring(c + UP * 30, UP, 20, 54, 9, 8, W.BLUE); w.ring(c + UP * 74, UP, 12, 30, 8, 7, W.BLUE); w.plate(c + UP * 94, UP, X, (22, 7, 22), GOLD)


def build(w):
    cup(w)
    dog(w)
    paper(w)
    hedge(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "gold cup", "rim", "inside of the cup", "handle", "small winged person holding it up", "newspaper", "string that has been chewed", "Pickles", "medal", "leaf", "twig", "earth with leaves on it", "policeman looking in the wrong place", "man in his slippers", "gnome", "milk bottle")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Canopy", "cytoplasm": ("Afterrain", "clumps"), "sky": "Lamplighters"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Hedgehog", "element": "Mass", "count": 4},
    {"species": "Bison", "element": "Time", "count": 4},
    {"species": "Stag", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
