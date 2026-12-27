"""The inside of a hop kiln, a round tower with a white hat on, at four in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "restinghiseyes"
SEED = 5092
NAME = "He Is Only Resting His Eyes"
DESCRIPTION = "It takes ten hours to dry a floor of hops and somebody has got to sit with them. If it is too hot they go brown, and if it is too cold they go off, and there is about as much between the two as there is in a cup of tea. So he has a stool, and he has a thermometer, and he has sat up with them every night in September for forty-one years. The trouble is the smell. It is a lovely smell. It is so lovely that people put it in pillows. It comes up off the floor like a warm green cat and it gets on your lap. The owl has gone. The boy went at nine o'clock, standing up, holding a shovel. There is a man in the big sack who is meant to be treading it down, and he has not moved for some time. Up at the top the white hat goes round to put its back to the wind, and it creaks, and that is all that anybody can hear. The core is the one who is in charge. He is not asleep. He would like that to be quite clear. He has got one of them open. He is only resting the other one, and then he is going to swap."
ORIGIN = {
    "maker": "a round tower that turns its back on the wind",
    "today": "if it smells lovely then stand up and walk about",
    "needs": "a round kiln with a slatted floor high over a glowing fire and a deep heap of hop cones like small green pine cones, brick walls that close in and in to a point, a tall white cowl on the top with a tail that points away from the wind, long bines twisting up strings with cones hanging on them, a sack as long as a man hanging down through a hole with somebody in it, a wooden shovel, a boy asleep standing up, an owl asleep on a beam, thermometers, letters going by, and in the middle a big sleepy face with one eye open and one eye shut and a cap on",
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


def in_charge(w):
    """He would like that to be quite clear."""
    w.part = "face"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if math.hypot(x - 0.36, y - 0.14) < 0.17:
                return None
            if any(math.hypot(x - 0.62 * e, y + 0.22) < 0.13 for e in (-1, 1)):
                return RUBY
        if d[1] < -0.42 and d @ FACE > -0.3 or (abs(x) > 0.74 and y < 0.2 and d @ FACE > -0.3):
            return W.BLUE if int((x + 3) * 11) % 2 else JADE         # it was a chin this morning
        return W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "eye"
    round_eye(w, 0.36, 0.14, [(88, 24, GOLD), (60, 24, W.BLUE), (30, 26, JADE)], 512)
    for q in range(3):                                               # one of them open, about half
        w.rod([spot(FACE, 0.36 + 0.21 * math.cos(g), 0.20 + 0.035 * q + 0.09 * math.sin(g), 528 + 5 * q)[0] for g in np.linspace(0.05, math.pi - 0.05, 9)], 24, 20, 34, RUBY, normal=FACE)
    w.rod([spot(FACE, -0.36 + 0.20 * math.cos(g), 0.16 - 0.11 * math.sin(g), 520)[0] for g in np.linspace(0, math.pi, 9)], 34, 28, 34, RUBY, normal=FACE)
    for k in range(5):
        g = math.pi * (k + 0.7) / 5.4
        w.rod([spot(FACE, -0.36 + 0.21 * math.cos(g), 0.14 - 0.12 * math.sin(g), 522)[0], spot(FACE, -0.36 + 0.27 * math.cos(g), 0.11 - 0.20 * math.sin(g), 526)[0]], 16, 16, 38, RUBY, normal=FACE)
    w.rod([spot(FACE, 0.36 + (t - 0.5) * 0.44, 0.50 + 0.07 * math.sin(math.pi * t), 522)[0] for t in np.linspace(0, 1, 6)], 38, 30, 36, JADE, normal=FACE)
    w.rod([spot(FACE, -0.36 + (t - 0.5) * 0.44, 0.38 + 0.04 * math.sin(math.pi * t), 522)[0] for t in np.linspace(0, 1, 6)], 38, 30, 36, JADE, normal=FACE)
    w.part = "nose"
    ball(w, spot(FACE, 0, -0.10, 540)[0], 62, UP, RUBY, 24, 18)
    w.part = "mouth"
    w.rod([spot(FACE, (t - 0.5) * 0.52, -0.44 + 0.03 * math.sin(math.tau * t), 520)[0] for t in np.linspace(0, 1, 9)], 34, 28, 34, RUBY, normal=FACE)
    w.part = "cap"
    for q in range(6):
        th = 0.10 + 0.135 * q
        n = max(5, int(math.tau * 536 * math.sin(th) / 72))
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n
            d = np.array([math.sin(th) * math.cos(a), math.cos(th), math.sin(th) * math.sin(a)])
            w.plate(d * 536, d, np.cross(d, UP), (66, 22, math.tau * 536 * math.sin(th) / n * 0.92), GOLD if (k + q) % 2 else RUBY)
    for k in range(-5, 6):
        a = math.pi / 2 + 0.10 * k
        c = on_(a, 372, 450 + 8 * math.cos(0.3 * k) * 10)
        w.plate(c, W.unit(UP + on_(a, 0, 0.35)), on_(a, 0, 1), (44, 20, 150), GOLD)


def hop(w, c, k, t, ax=None):
    """Like a small green pine cone, and it smells of going to bed."""
    ax = -UP if ax is None else W.unit(ax)
    u = W.unit(np.cross(ax, np.array([0.31, 0.2, 0.93]))); v = np.cross(ax, u)
    for q in range(5):
        R = (20, 34, 38, 31, 17)[q] * k
        n = (5, 6, 7, 6, 4)[q]
        for j in range(n):
            g = math.tau * (j + 0.5 * (q % 2)) / n
            d = u * math.cos(g) + v * math.sin(g)
            w.plate(c + ax * (q - 2) * 28 * k + d * R, W.unit(d - ax * 0.35), W.unit(ax + d * 0.35), (math.tau * R / n * 0.94, 10 * k, 38 * k), t if q % 4 else W.BLUE)


def kiln(w):
    A0, A1 = math.pi / 2 + 0.58, math.pi / 2 + math.tau - 0.58
    def R(y):
        return min(960, 960 - (y - 60) * 0.80) if y > 60 else min(960, math.sqrt(1100 ** 2 - (abs(y) + 46) ** 2))
    w.part = "brick"
    for q in range(16):
        y = -640 + 92 * q
        r = R(y)
        whole = y > 640
        lo, hi = (0, math.tau) if whole else (A0, A1)
        n = max(9, int((hi - lo) * r / 116))
        for k in range(n):
            a = lo + (hi - lo) * (k + 0.5 * (q % 2)) / n
            h = math.sin(12.9898 * k + 78.233 * q) * 43758.5453; h -= math.floor(h)
            nn = W.unit(on_(a, 0.80 if y > 60 else 0, 1))
            c = on_(a, y, r - 10 * h)
            if np.linalg.norm(c) > 1120:
                continue
            w.plate(c, nn, on_(a + math.pi / 2, 0, 1), ((108 if y > 60 else 84), 24, (hi - lo) * r / n * 0.91), RUBY if h > 0.80 else W.BLUE)
    w.part = "cowl"                                                  # it puts its back to the wind
    for q in range(5):
        w.ring(UP * (800 + 58 * q) + Z * 5 * q * q, W.unit(UP + Z * 0.05 * q), 172 - 25 * q, 52, 18, 13 - 2 * q, W.BLUE if q % 2 else GOLD)
    w.rod([UP * 1010 + Z * 40, UP * 1010 - Z * 100, UP * 1000 - Z * 250], 30, 26, 62, GOLD, normal=UP)
    w.plate(UP * 990 - Z * 330, X, UP, (100, 16, 110), GOLD)
    w.part = "slats"
    for k in range(-14, 15):
        x = 62 * k
        for z in range(-9, 10):
            zz = 94 * z
            r = math.hypot(x, zz)
            if r > 850 or r < 150 or (k + z * 3) % 9 == 0:
                continue
            y = -600 if r > 330 else -640
            w.plate(np.array([x, y, zz]), UP, Z, (34, 18, 88), W.BLUE)
    w.part = "fire"
    for i in range(24):
        g = 2.39996 * i; r = 26 * math.sqrt(i) * 1.6
        c = np.array([r * math.cos(g), -960 + 0.25 * r, r * math.sin(g)])
        H = 230 - 0.9 * r
        w.rod([c, c + UP * H * 0.4 + X * 16 * math.sin(i), c + UP * H * 0.75 - X * 18 * math.sin(2 * i), c + UP * H], 50, 24, 44, GOLD if i % 3 else RUBY, normal=np.array([math.cos(g), 0, math.sin(g)]), taper=lambda t: 1.2 - 0.95 * t)


def green(w):
    w.part = "hop heap"
    for i in range(62):
        g = 2.39996 * i
        r = 330 + 500 * math.sqrt((i + 0.5) / 62)
        a = g % math.tau
        if abs(a - math.pi / 2) < 0.42 and r > 500:
            continue
        hop(w, on_(a, -520 + 26 * (i % 4) + 0.10 * (r - 330), r), 0.98 + 0.25 * math.sin(3 * i), JADE, np.array([math.sin(5 * i), -0.3, math.cos(3 * i)]))
    w.part = "bine"
    for i in range(9):
        a = math.pi / 2 + 0.72 + (math.tau - 1.44) * i / 8
        def R(y):
            return min(850, 850 - (y - 60) * 0.80) if y > 60 else 850
        ys = np.linspace(-430, 470, 34)
        w.part = "bine"
        w.rod([on_(a + 0.035 * math.cos(1.1 * j), y, R(y) + 30 * math.sin(1.1 * j)) for j, y in enumerate(ys)], 15, 15, 42, JADE, normal=on_(a, 0, 1))
        for j in range(3, 33, 5):
            y = ys[j]; e = (-1) ** j
            c = on_(a + 0.085 * e, y - 46, R(y) - 34)
            w.part = "hop"
            hop(w, c, 0.86, (JADE, JADE, GOLD)[(i + j) % 3] if i % 4 == 0 else JADE)
            w.part = "hop leaf"
            o = -on_(a, -0.3, 1); v = on_(a + math.pi / 2, 0, -e)
            for b in (-0.7, 0, 0.7):
                d = W.unit(v * math.cos(b) + UP * math.sin(b))
                w.plate(on_(a, y, R(y) - 10) + d * 58, o, d, (30, 9, 74), JADE if b else W.BLUE)


def asleep(w):
    w.part = "sack"                                                  # he has not moved for some time
    c = np.array([-610.0, 60.0, 520.0])
    for q in range(8):
        w.ring(c - UP * 58 * q, UP, (96, 88, 92, 96, 98, 96, 86, 60)[q], 54, 17, 13, GOLD if q in (1, 6) else W.BLUE)
    for e in (-1, 1):
        w.rod([c + X * 96 * e, c + UP * 130 + X * 110 * e], 14, 14, 60, W.BLUE, normal=Z)
    w.part = "sleeper"
    person(w, c + UP * 4, UP, W.unit(-c * np.array([1, 0, 1])), RUBY, k=1.5, arms=((0.5, 0.4), (0.5, 0.4)))
    f = W.unit(np.array([-0.6, 0, 0.5]))
    b = np.array([690.0, -560.0, 330.0])
    person(w, b, UP, f, GOLD, legs=W.BLUE, k=1.75, arms=((0.7, 0.4), (0.7, 0.4)))
    w.part = "shovel"
    s = b + f * 90
    w.rod([s, s + UP * 330], 24, 22, 60, RUBY, normal=f)
    for k in (-1, 0, 1):
        w.plate(s - UP * 70 + np.cross(UP, f) * 44 * k, f, UP, (40, 18, 140), RUBY)
    w.part = "beam"
    w.rod([np.array([-790.0, 330.0, -120.0]), np.array([-300.0, 330.0, 690.0])], 50, 44, 94, W.BLUE, normal=UP); w.rod([np.array([790.0, 330.0, -120.0]), np.array([330.0, 330.0, 690.0])], 50, 44, 94, W.BLUE, normal=UP)
    w.part = "owl"
    o = np.array([420.0, 440.0, 530.0]); f = W.unit(np.array([-0.45, -0.05, 0.85])); s = np.cross(UP, f)
    ball(w, o, 82, UP, GOLD, 32, 16, tall=1.3)
    for e in (-1, 1):
        p = o + UP * 50 + f * 92 + s * 36 * e
        w.ring(p, f, 27, 18, 15, 9, W.BLUE); w.rod([p - s * 18 + f * 8, p - UP * 8 + f * 10, p + s * 18 + f * 8], 11, 11, 18, JADE, normal=f)
        w.rod([o + UP * 104 + s * 40 * e, o + UP * 150 + s * 58 * e], 24, 14, 34, GOLD, normal=f)
        w.rod([o + s * 88 * e + UP * 40, o + s * 96 * e - UP * 40, o + s * 60 * e - UP * 110], 46, 16, 42, RUBY, normal=s * e)
    w.plate(o + UP * 20 + f * 100, f, UP, (18, 20, 34), RUBY)
    w.part = "snore"                                                 # and that is all that anybody can hear
    for i, (x, y, z, k) in enumerate(((-420, 330, 700, 0.8), (-520, 460, 640, 1.1), (-560, 620, 520, 1.4), (560, 640, 440, 0.8), (520, 760, 300, 1.05))):
        c = np.array([x, y, z], float); f = W.unit(c * np.array([0.3, 0, 1]))
        s = W.unit(np.cross(UP, f)); q = 50 * k
        w.rod([c + UP * q - s * q, c + UP * q + s * q], 20 * k, 16, 34 * k, RUBY, normal=f); w.rod([c - UP * q - s * q, c - UP * q + s * q], 20 * k, 16, 34 * k, RUBY, normal=f)
        w.rod([c + UP * q * 0.7 - s * q * 0.7 * (1 if True else -1), c - UP * q * 0.7 + s * q * 0.7], 20 * k, 16, 34 * k, RUBY, normal=f)
    w.part = "thermometer"
    c = np.array([-330.0, -470.0, 700.0])
    w.rod([c - UP * 20, c + UP * 190], 44, 14, 52, W.BLUE, normal=Z); w.rod([c - UP * 20 + Z * 14, c + UP * 110 + Z * 14], 15, 12, 40, RUBY, normal=Z); ball(w, c - UP * 58, 27, UP, RUBY, 17, 11)


def build(w):
    in_charge(w)
    kiln(w)
    asleep(w)
    green(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "eye", "nose", "mouth", "cap", "brick", "cowl", "slats", "fire", "hop heap", "bine", "hop", "hop leaf", "sack", "sleeper", "shovel", "beam", "owl", "snore", "thermometer")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Cone", "membrane": "Bakehouse", "cytoplasm": ("Threshing", "whorl"), "sky": "Wizards"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Flittermouse", "element": "Time", "count": 4},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Ladybird", "element": "Space", "count": 2},
]
HIVES = []
