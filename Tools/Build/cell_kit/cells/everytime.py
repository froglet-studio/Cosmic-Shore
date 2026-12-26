"""A cave under a cliff, with the sea coming in at one end and a hole in the top."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, angle, line

KEY = "everytime"
SEED = 3761
NAME = "It Does It Every Time"
DESCRIPTION = "The sea comes in at the bottom. It has nowhere to go. It has got all the rest of the sea pushing from behind, and it looks left, and it looks right, and then it finds the hole. There is a thump, and up it goes, as high as a house. There is a small railing. There is a sign. It says that you will get wet. And every day in the summer somebody reads the sign, and says that it does not look as if it is doing anything, and goes and has a look down the hole. The core is the wave. It has been doing this for eleven thousand years and it still thinks that it is the funniest thing in the world. It goes back out, and it gets a good run up, and it waits. There is a man in a white suit. He is just getting his camera out."
ORIGIN = {
    "maker": "a soft place in a hard cliff, and a lot of sea",
    "today": "if you push a thing into a corner then it will go up",
    "needs": "a sea cave with great curling waves coming in on both sides round one round wave with a wide grin, a jet of water going straight up through a hole in the roof, and up at the rim people leaning over a railing with umbrellas and hats flying and a man in white with a camera",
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


MOUTH = W.unit(np.array([0.0, 1.0, -0.10]))


def breaker(w, lo, k, h, team):
    """It gets a good run up."""
    o = X * math.cos(lo) + Z * math.sin(lo)
    s = np.cross(UP, o)
    foot = o * 1010 - UP * 470
    for i in range(-5, 6):
        size = (1.0 - 0.055 * abs(i)) * h
        base = foot + s * i * 62 * k - o * 14 * abs(i) * 0.6
        for q in range(13):
            t = q / 12
            a = -0.2 + 4.3 * t
            r = size * (0.62 - 0.40 * t)
            c = base + UP * (size * 0.62 + r * -math.cos(a) * 1.0) + o * (r * -math.sin(a) + 30)
            n = W.unit(UP * -math.cos(a) - o * math.sin(a))
            t_ = W.unit(UP * math.sin(a) - o * math.cos(a))
            if np.linalg.norm(c) > 1110 or np.linalg.norm(c) < 560:
                continue
            w.part = "foam" if q > 9 else "wave"
            w.plate(c, n, t_, (58 * k, 15, 4.3 * r / 12 * 0.92 + 8), W.BLUE if q > 9 else (team if (q // 2) % 2 else JADE))


def jet(w):
    """Up it goes, as high as a house."""
    w.part = "jet"
    for k in range(16):
        g = math.tau * k / 16
        o = X * math.cos(g) + Z * math.sin(g)
        pts = [np.array([0, 480.0 + 600 * t, -40.0 - 60 * t]) + o * (78 + 40 * (1 - t) ** 3 + 34 * t * t) + np.cross(UP, o) * 46 * t for t in np.linspace(0, 1, 10)]
        w.rod([p for p in pts if np.linalg.norm(p) < 1112], 27, 14, 62, JADE if k % 2 else W.BLUE, normal=o)
    w.part = "drop"
    r = np.random.default_rng(5)
    for k in range(170):
        g = math.tau * r.random()
        t = r.random()
        q = 150 + 520 * t
        c = np.array([q * math.cos(g), 1010 - 80 * t - 620 * t * t * r.random(), q * math.sin(g) - 40])
        if 620 < np.linalg.norm(c) < 1080:
            m = W.unit(np.array([math.cos(g), -1.2 * t, math.sin(g)]))
            w.plate(c, W.tangent_pair(m)[0], m, (13, 11, 31), JADE if k % 3 else W.BLUE)


def rim(w):
    """There is a small railing. There is a sign."""
    R = 330.0
    y = math.sqrt(1060.0 ** 2 - R * R)
    w.part = "rail"
    for k in range(24):
        g = math.tau * k / 24
        o = X * math.cos(g) + Z * math.sin(g)
        c = o * R + UP * y - Z * 60
        w.rod([c, c - UP * 74], 12, 12, 37, GOLD, normal=o)
        g2 = math.tau * (k + 1) / 24
        c2 = (X * math.cos(g2) + Z * math.sin(g2)) * R + UP * y - Z * 60
        w.rod([c - UP * 74, c2 - UP * 74], 13, 13, 90, GOLD, normal=UP)
    w.part = "sign"
    c = np.array([-430.0, 700.0, 420.0])
    w.rod([c - UP * 150, c + UP * 10], 17, 15, 54, GOLD, normal=Z)
    for i in range(3):
        for j in range(2):
            w.plate(c + X * 52 * (i - 1) + UP * (36 + 46 * j), W.unit(Z - UP * 0.35), UP, (50, 12, 44), RUBY)
    for q in range(3):                                           # three wavy lines and an arrow is all it says
        w.plate(c + X * 40 * (q - 1) + UP * 60 + Z * 14, W.unit(Z - UP * 0.35), W.unit(X + UP * (0.5 if q % 2 else -0.5)), (11, 8, 40), W.BLUE)


def ledge(w):
    """And every day in the summer somebody reads the sign."""
    r = np.random.default_rng(8)
    coats = ((RUBY, GOLD), (GOLD, RUBY), (RUBY, JADE), (GOLD, JADE))
    w.part = "ledge"
    y = 180.0
    for lo in np.linspace(0, math.tau, 74, endpoint=False):
        o = X * math.cos(lo) + Z * math.sin(lo)
        if o @ Z > 0.80:
            continue
        for q in (985, 1066):
            w.plate(o * q + UP * (y - (q < 1000) * 6), UP, o, (q * math.tau / 74 * 0.93, 20, 76), W.BLUE if q > 1000 else GOLD)
    n = 0
    for lo in (0.10, 0.42, -0.24, -0.62, math.pi - 0.10, math.pi - 0.45, math.pi + 0.26, math.pi + 0.66, -1.2, -1.75):
        o = X * math.cos(lo) + Z * math.sin(lo)
        c = o * 1000 + UP * (y + 12)
        w.part = "people"
        coat, legs = coats[n % 4]
        up_hand = n % 2 == 0
        person(w, c, UP, -o, coat, legs, 1.7, ((0.9, 1.2), (0.8, 1.0)) if up_hand else ((0.4, 1.7), (0.7, 0.2)))
        s = np.cross(UP, -o)
        if up_hand:                                              # an umbrella, blown inside out
            w.part = "umbrella"
            h = c - o * 60 + UP * 150
            w.rod([h, h + UP * 130], 10, 10, 44, W.BLUE, normal=o)
            for q in range(9):
                g = math.tau * q / 9
                v = -o * math.cos(g) + s * math.sin(g)
                for t, (a, b) in enumerate(((30, 128), (74, 146), (112, 180))):
                    w.plate(h + UP * b + v * a, W.unit(UP - v * (0.25 + 0.32 * t)), v, (22 + 27 * t, 9, 42), RUBY if q % 2 else GOLD)
        else:                                                    # a hat, on its way
            w.part = "hat"
            h = c - o * 110 + UP * 290 + s * 60
            u = W.unit(UP + s * 0.7 - o * 0.3)
            w.ring(h, u, 46, 26, 11, 11, GOLD, face="axis")
            w.ring(h + u * 24, u, 25, 40, 11, 8, RUBY)
            w.plate(h + u * 46, u, W.tangent_pair(u)[0], (40, 10, 40), GOLD)
        n += 1


def wave(w):
    """It still thinks that it is the funniest thing in the world."""
    s = np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        arc(w, FACE, UP, [(0.12 * e, 0.18), (0.24 * e, 0.30), (0.38 * e, 0.20)], 36, 22, GOLD, lift=488)
    for row in range(4):
        half = (0.46, 0.42, 0.33, 0.18)[row]
        m = (9, 8, 6, 4)[row]
        for q in range(m):
            x = -half + 2 * half * (q + 0.5) / m
            c, n = spot(FACE, x, -0.10 - 0.125 * row + 0.16 * x * x, 486)
            w.plate(c, n, UP, (2 * half / m * 440, 24, 54), W.BLUE if row == 0 else (RUBY if row < 3 else GOLD))
    w.part = "curl"
    for k in range(11):                                          # white horses on its head
        a = math.tau * k / 11
        d = at(0.78 + 0.10 * (k % 2), a)
        t = np.cross(UP, d)
        pts = [d * 462 + (t * (62 * g - 52 * math.sin(2.6 * g)) + d * 96 * math.sin(2.2 * g)) for g in np.linspace(0, 1.55, 9)]
        w.rod(pts, 54, 17, 27, W.BLUE if k % 2 else JADE, normal=lambda q, t=t, d=d: W.unit(d + t * 0.6), taper=lambda g: 1.15 - 0.6 * g)


def build(w):
    wave(w)
    jet(w)
    rim(w)
    ledge(w)
    for lo, k, h, team in ((0.02, 1.25, 390, RUBY), (math.pi - 0.02, 1.25, 390, RUBY), (-0.95, 1.1, 340, RUBY), (math.pi + 0.95, 1.1, 340, RUBY), (-math.pi / 2, 1.2, 360, RUBY)):
        breaker(w, lo, k, h, team)
    w.part = "sea"
    for j in range(8):
        R = 330 + 92.0 * j
        n = int(math.tau * R / 86)
        for k in range(n):
            f = math.tau * (k + 0.5 * (j % 2)) / n
            c = (X * math.cos(f) + Z * math.sin(f)) * R - UP * (560 + 16 * math.sin(5 * f + j))
            if 520 < np.linalg.norm(c) < 1112:
                w.plate(c, W.unit(UP + (X * math.cos(f) + Z * math.sin(f)) * 0.22 * math.sin(1.7 * j)), X * math.cos(f) + Z * math.sin(f), (math.tau * R / n * 0.93, 13, 84), JADE if j % 3 == 0 else W.BLUE)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1138, tall=92, wide=104, hole=lambda d: angle(d, MOUTH) < 0.27, bump=lambda d: 18 * (math.sin(8 * d[0] - 5 * d[1]) > 0.35))
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: JADE if d[1] < -0.42 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "curl", "people", "umbrella", "hat", "sign", "rail", "foam", "wave", "jet", "ledge", "drop")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windings", "membrane": "Ripples", "cytoplasm": ("Minnow", "streams"), "sky": "River"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Gull", "element": "Mass", "count": 4},
    {"species": "Crab", "element": "Time", "count": 4},
    {"species": "Seal", "element": "Charge", "count": 4},
    {"species": "Starfish", "element": "Space", "count": 3},
]
HIVES = []
