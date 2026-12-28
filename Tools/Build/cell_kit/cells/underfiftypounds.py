"""The post carriage of a train in Idaho, in February 1914, going over the mountains in the snow."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "underfiftypounds"
SEED = 5185
NAME = "She Weighed Less Than Fifty Pounds, So That Was All Right"
DESCRIPTION = "You could send a parcel by post, that was new, and it was very cheap. You could not send anything that would bite, or smell. You could send chicks. They had to be alive, and under fifty pounds. Her mother and father looked at the price of a ticket on the train, and then they looked at the rules, and then they looked at her. She was going to be six. She weighed forty-eight and a half. So they took her to the post office, and the man weighed her, and he thought about it for some time, and he put her down as a chick. It was fifty-three cents. They stuck the stamps on the back of her coat. She went in the carriage with the letters, with a man from the post, who was a sort of cousin, and he sorted, and she sat on a sack. It is seventy-three miles. The train stopped at every place that there was, and they put off a sack and took on a sack, and at each one he looked to see that he had not put her off. When they got there it was late, and there is a rule, that parcels wait at the office until the morning. He looked at her. He took her round himself. Her grandmother signed for her. They changed the rules after that. The core is her. She has been told not to touch anything, and she is not going to."
ORIGIN = {
    "maker": "a man in a post office who read the rules twice",
    "today": "if it is alive and under fifty pounds then it is a chick",
    "needs": "the inside of a long round railway carriage with hundreds of small square holes for letters down both sides, brass rails, lamps swinging, sacks hanging open on hooks with names on, windows with snow and fir trees and a very long drop outside, a table with letters in heaps, a man in a cap sorting very fast, boxes with holes in and chicks looking out, a pair of scales, a rubber stamp, a lunch in a paper bag, and in the middle a small girl's round face in a wool hat with a label tied to her and stamps stuck on her, trying to look like a parcel",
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



FACE = Z
RT = 800.0


def tube(g, z, r=RT):
    """A place on the carriage, g round it from the floor, z along it."""
    return np.array([r * math.sin(g), -r * math.cos(g), z])


def girl(w):
    """She has been told not to touch anything, and she is not going to."""
    def skin_(x, y, d):
        if y > 0.50 - 0.05 * math.cos(2 * x):
            return RUBY if int(math.floor((y - 0.5) * 9)) % 3 else JADE
        if y < -0.56:
            return JADE
        if d @ FACE < 0.45 and abs(x) > 0.86:
            return JADE if y < -0.30 else RUBY
        return GOLD
    w.part = "small round face"
    coat(w, skin_, 2450, 490)
    w.part = "edge of the wool hat"
    for k in range(52):
        g = math.tau * k / 52; y = 0.50 - 0.05 * math.cos(2 * g); d = np.array([math.sin(g) * math.cos(y), math.sin(y), math.cos(g) * math.cos(y)]); w.plate(d * 522, d, UP, (math.tau * 522 * math.cos(y) / 52 * 0.86, 38, 66), W.BLUE if k % 2 else JADE)
    w.part = "bobble"
    ball(w, UP * 590, 84, UP, lambda o: JADE if int(math.floor(5 * math.atan2(o[2], o[0]))) % 2 else W.BLUE, 30, 20)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.30 * e, 0.10, ((66, 22, W.BLUE), (42, 24, JADE), (18, 24, RUBY)), 516)
        for k in range(6):
            g = k / 5; p, n = spot(FACE, e * (0.17 + 0.26 * g), 0.315 + 0.045 * math.sin(math.pi * g) + 0.02 * (1 - g), 516); w.plate(p, n, X + UP * e * (0.4 - 0.8 * g), (13, 20, 27), RUBY)
    w.part = "nose"
    p, n = spot(FACE, 0, -0.055, 520); ball(w, p, 30, UP, GOLD, 17, 12)
    w.part = "mouth"
    for k in range(7):
        g = -1 + 2 * (k + 0.5) / 7; p, n = spot(FACE, 0.115 * g, -0.255 - 0.012 * g * g, 516); w.plate(p, n, X, (13, 20, 17), RUBY)
    w.part = "red cheek"
    for e in (-1, 1):
        p, n = spot(FACE, 0.52 * e, -0.14, 508)
        for R in (12, 34, 56):
            w.ring(p, n, R, 14, 17, max(6, int(R / 4)), RUBY)
    w.part = "plait"
    for e in (-1, 1):
        for j in range(8):
            c = np.array([(505 + 22 * math.sin(1.2 * j)) * e, -110.0 - 52 * j, 130.0 + 4 * j])
            if float(np.linalg.norm(c)) > 512:
                for z in (-1, 1):
                    w.plate(c + X * 21 * z, Z + X * 0.4 * z, UP + X * 0.6 * z, (40, 34, 56), RUBY if j < 7 else JADE)
    w.part = "stamp stuck on her"
    for x, y, a in ((-0.36, -0.72, 0.1), (-0.02, -0.76, -0.12), (0.34, -0.72, 0.15), (0.74, -0.56, 0.3), (-0.76, -0.54, -0.2)):
        p, n = spot(FACE, x, y, 518); s = W.unit(np.cross(UP, n)); u = np.cross(n, s); s, u = s * math.cos(a) + u * math.sin(a), u * math.cos(a) - s * math.sin(a); w.plate(p, n, u, (100, 14, 122), W.BLUE); w.plate(p + n * 14, n, u, (66, 12, 86), GOLD); w.ring(p + n * 26, n, 17, 9, 13, 8, RUBY)
    w.part = "label tied to her"
    c = np.array([330.0, -430.0, 400.0]); f = W.unit(Z + X * 0.5); s = np.cross(UP, f); pan(w, c, f, s, 190, 100, GOLD, 64, 11)
    for q in range(3):
        w.plate(c + f * 12 + UP * (26 - 24 * q), f, s, (9, 9, 130 - 24 * q), RUBY)
    w.rod([c - s * 92, c - s * 130 + UP * 40, c - s * 178 + UP * 60], 8, 8, 36, JADE, normal=f)


def carriage(w):
    n = 44; Zs = np.arange(-830, 700, 102)
    for i, z in enumerate(Zs):
        r_ = min(RT, math.sqrt(1122 ** 2 - (abs(z) + 50) ** 2) - 14)
        for k in range(n):
            g = math.tau * (k + 0.5) / n; g = g - math.tau if g > math.pi else g; ag = abs(g); p = tube(g, z, r_)
            if ag < 0.62:
                continue
            o = tube(g, 0, 1)
            if 1.72 < ag < 2.14 and i % 3 == 1:
                w.part = "window"
                if 1.72 < ag < 1.86 or 2.0 < ag < 2.14:
                    w.plate(p + o * -8, o, Z, (math.tau * r_ / n * 0.5, 22, 104), GOLD)
                continue
            w.part = "side of the carriage"; w.plate(p, o, Z, (math.tau * r_ / n * 0.94, 13, 97), W.BLUE)
        if i % 3 == 0:
            w.part = "rib"
            for k in range(46):
                g = -2.55 + 5.1 * k / 45
                if abs(abs(g) - 0) > 0.66 or True:
                    if abs(g) > 0.66:
                        w.plate(tube(g, z + 51, r_ - 22), tube(g, 0, 1), tube(g + math.pi / 2, 0, 1), (30, 28, 5.1 * r_ / 45 * 0.92), RUBY)
    w.part = "hole for letters"
    r = np.random.default_rng(31)
    for e in (-1, 1):
        for i in range(17):
            z = -720 + 84 * i; r_ = min(RT, math.sqrt(1122 ** 2 - (abs(z) + 50) ** 2) - 14) - 34
            for j in range(6):
                g = e * (0.86 + 0.112 * j); o = -tube(g, 0, 1); c = tube(g, z, r_); u = W.unit(tube(g + e * 0.01, 0, 1) - tube(g, 0, 1))
                w.plate(c - u * r_ * 0.056, u, o, (80, 7, 62), GOLD)
                w.plate(c + Z * 42, Z, u, (56, 7, r_ * 0.112 * 0.84), GOLD) if j < 5 else None
                if r.random() < 0.72:
                    for z_ in range(int(r.integers(1, 4))):
                        w.plate(c - u * (26 - 13 * z_) + o * 6 + Z * r.normal() * 5, W.unit(u + o * 0.08), Z, (50, 7, 62), (W.BLUE, JADE, W.BLUE)[z_])
    w.part = "board floor"
    for x in range(-5, 6):
        for z in range(-7, 7):
            c = np.array([88.0 * x, -690.0, 112.0 * z + 56 * (x % 2)])
            if float(np.linalg.norm(c)) < 1080:
                w.plate(c, UP, Z, (82, 14, 107), W.BLUE)
    w.part = "lamp"
    for z in (-560, -200, 420):
        for e in (-1, 1):
            c = np.array([330.0 * e, 600.0, float(z)]); w.rod([c + UP * 90, c + UP * 34 + X * 10], 9, 9, 30, GOLD, normal=Z); w.ring(c + UP * 24, UP, 40, 13, 22, 11, RUBY); ball(w, c - UP * 8, 26, UP, GOLD, 16, 10)
    w.part = "fir tree going past"
    for z, e in ((-420, 1), (-110, -1), (200, 1), (-420, -1), (200, -1), (-110, 1)):
        c = tube(e * 1.93, float(z), 1000)
        for j in range(4):
            if float(np.linalg.norm(c)) < 1080:
                w.plate(c + UP * (-46 + 30 * j), X, Z, (30, 10, 104 - 25 * j), JADE)


def post(w):
    w.part = "sack on a hook"
    for q, (x, z) in enumerate(((-520, 520), (530, 500), (-560, -430), (560, -430))):
        c = np.array([float(x), -650.0, float(z)])
        for j in range(5):
            w.ring(c + UP * (30 + 44 * j), UP, (70, 84, 82, 72, 78)[j], 42, 15, 15, JADE if j == 2 else W.BLUE)
        for e in range(5):
            g = 1.25 * e; w.plate(c + on_(g, 254, 34), W.unit(on_(g, 0.4, 1)), UP, (46, 7, 60), GOLD if e % 2 else W.BLUE)
    w.part = "cousin who is sorting"
    p, f, u, s = man(w, np.array([-330.0, -680.0, 690.0]), W.unit(-X * 0.9 + Z * 0.2), JADE, 1.0, GOLD, ((0.9, 0.9), (0.9, 0.3)), W.BLUE)
    w.ring(p(0, 336, 0), u, 42, 22, 15, 11, RUBY); w.plate(p(48, 330, 0), W.unit(u + f * 0.2), s, (34, 9, 66), RUBY)
    w.plate(p(136, 352, -44), s, f, (40, 6, 58), W.BLUE); w.plate(p(136, 286, 44), s, f, (40, 6, 58), W.BLUE)
    w.part = "box of chicks"
    for x, z in ((330, 720), (110, 830)):
        c = np.array([float(x), -680.0, float(z)]); f = W.unit(Z + X * -0.2); s = np.cross(UP, f)
        for d, a, L, M in ((f, s, 150, 46), (-f, s, 150, 46), (s, f, 100, 46), (-s, f, 100, 46)):
            for y in (16, 66):
                w.plate(c + d * (M + 6 if d is f or d @ f < -0.5 else 78) + UP * y, d, a, (34, 10, L), RUBY)
        for q in range(4):
            b = c + s * (-52 + 35 * q) + UP * (88 + 8 * (q % 2)); ball(w, b, 21, UP, GOLD, 12, 9); w.plate(b + f * 26, f, s, (8, 13, 10), RUBY)
            for e in (-1, 1):
                w.plate(b + f * 19 + UP * 10 + s * 9 * e, f, s, (6, 6, 6), JADE)
    w.part = "scales"
    c = np.array([520.0, -680.0, 660.0]); w.rod([c, c + UP * 150], 20, 20, 46, GOLD, normal=X); w.ring(c + UP * 196, W.unit(Z - X * 0.4), 48, 14, 16, 15, GOLD); w.rod([c + UP * 196 + Z * 10, c + UP * 232 + Z * 10 + X * 18], 7, 7, 19, RUBY, normal=Z); w.plate(c + UP * 262, UP, X, (92, 12, 130), JADE)


def build(w):
    girl(w)
    post(w)
    carriage(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "small round face", "edge of the wool hat", "bobble", "eye", "nose", "mouth", "red cheek", "plait", "stamp stuck on her", "label tied to her", "window", "side of the carriage", "rib", "hole for letters", "board floor", "lamp", "fir tree going past", "sack on a hook", "cousin who is sorting", "box of chicks", "scales")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Satellites", "membrane": "Arches", "cytoplasm": ("Downhill", "streams"), "sky": "Knewhewouldcome"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Firefly", "element": "Time", "count": 4},
    {"species": "Koala", "element": "Charge", "count": 4},
    {"species": "Lacewing", "element": "Space", "count": 4},
]
HIVES = []
