"""A lake inside a cave, with the lights turned off, and somebody coming round the corner very slowly."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "celloinaboat"
SEED = 4649
NAME = "The Cello Has Its Own Boat"
DESCRIPTION = "You sit on a cold bench and they turn off the light, and it is as dark as the inside of a boot. Nobody says anything. Then there is a very small light, a long way off, and it is on the water, and there is some music with it. It is a boat. It has got a row of lamps along both sides and three people playing. It comes round the pillar and all the stone teeth in the roof light up one after another and go dark again behind it. The cello comes next, in a boat of its own, because of what happened last time. There is a man at the back of each one with an oar and he puts it in without a sound. He practised that for two years. The core is the bit at the end, when they have stopped, and it has not quite stopped, and nobody wants to be the first one to clap. It is written down like that, too. It is a dot with a roof on. It means as long as you like. Somebody at the back has got a cough. He is being ever so brave."
ORIGIN = {
    "maker": "water, a very quiet oar and three people who knew the tune",
    "today": "if it has stopped then wait a bit before you clap",
    "needs": "a cave hung all over with thousands of thin stone straws and spikes in bands of colour, a flat lake with rings going out on it and the lights upside down in it, two long boats with lamps along the sides, a violin and a viola and a horn in one and a cello standing up in the other, a man with an oar at the back of each, rows of people on curved benches holding their breath, notes going up in a line, and in the middle a very large dot with an arch over it",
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


def hold(w):
    """It means as long as you like."""
    w.part = "still"
    coat(w, lambda x, y, d: None if d @ FACE > 0.30 and math.hypot(x, y + 0.10) < 0.98 else W.BLUE, 800, 488)
    w.part = "dot"
    p, n = spot(FACE, 0, -0.24, 512)
    for R, b in ((88, 32), (54, 32), (20, 30)):
        w.ring(p, n, R, 28, b, max(5, int(math.tau * R / 34)), GOLD)
    w.part = "roof"
    N = 25
    for i in range(N):
        g = math.pi * (i + 0.5) / N
        thick = 34 + 62 * math.sin(g) ** 1.5
        for q in (0, 1):
            R = 0.80 - 0.105 * q * math.sin(g) ** 0.7
            if q and math.sin(g) < 0.35:
                continue
            p, n = spot(FACE, R * math.cos(g), -0.22 + (R + 0.02) * math.sin(g) * 0.92, 516)
            p2, _ = spot(FACE, R * math.cos(g + 0.06), -0.22 + (R + 0.02) * math.sin(g + 0.06) * 0.92, 516)
            w.plate(p, n, p2 - p, (thick * 0.5, 30, 516 * R * math.pi / N * 0.94), GOLD)


LAKE = -430


def boat(w, c, f, t, lamps):
    p, fo, u, s = loose(c, UP, f)
    w.part = "boat"
    for e in (-1, 1):
        pts = [p(x, 14 + 0.0011 * x * x, e * 62 * (1 - (abs(x) / 205) ** 2.4)) for x in np.linspace(-200, 200, 12)]
        w.rod(pts, 40, 14, 44, t, normal=s)
    for i in range(-3, 4):
        w.plate(p(48 * i, -2), u, s, (44, 12, 78 * (1 - (abs(i) / 4.6) ** 2)), W.BLUE)
    w.part = "lamp"
    for e in (-1, 1):
        for i in range(lamps):
            x = -150 + 300 * i / (lamps - 1)
            q = p(x, 62 + 0.0011 * x * x, e * 72 * (1 - (abs(x) / 215) ** 2.4))
            w.plate(q, s, u, (20, 20, 25), GOLD)
            w.plate(np.array([q[0], 2 * LAKE - q[1] + 14, q[2]]), s, u, (20, 8, 54), GOLD)
    w.part = "rower"
    person(w, p(-158, 40), UP, fo, W.BLUE, k=1.75, arms=((0.9, 0.2), (0.9, -0.3)))
    w.rod([p(-100, 156, 22), p(-150, 60, 96), p(-190, -40, 150)], 11, 11, 52, JADE, normal=fo)
    w.plate(p(-203, -64, 164), fo, u, (34, 9, 54), JADE)
    return p, fo, u, s


def fiddle(w, c, n, up, k, t):
    """Anything with a waist and strings."""
    s = np.cross(up, n)
    for y, r_ in ((-46, 50), (34, 38)):
        w.ring(c + up * y * k, n, r_ * k, 30 * k, 17 * k, 13, t)
        w.plate(c + up * y * k, n, up, (r_ * 1.2 * k, 12 * k, r_ * 1.2 * k), W.BLUE)
    w.plate(c + up * 122 * k, n, up, (17 * k, 14 * k, 104 * k), RUBY if t != RUBY else JADE)
    w.ring(c + up * 184 * k, np.cross(up, n), 11 * k, 13 * k, 8 * k, 7, t)
    for e in (-1, 1):
        w.plate(c + n * 14 * k + s * 8 * e * k + up * 12 * k, n, up, (4 * k, 5, 150 * k), GOLD if t != GOLD else W.BLUE)


def music(w):
    a = 2.72                                                         # to the right, as you come in
    p, f, u, s = boat(w, np.array([-440.0, LAKE + 26, 560.0]), W.unit(np.array([0.93, 0, -0.25])), RUBY, 7)
    w.part = "player"
    for i, x in enumerate((-66, 26, 112)):
        t = (JADE, GOLD, JADE)[i]
        c = p(x, 40)
        person(w, c, UP, s, t, k=1.7, arms=((1.0, 0.7), (1.1, 0.2)))
        if i < 2:
            fiddle(w, c + UP * 118 + s * 44, W.unit(UP + s * 0.5), W.unit(s + f * 0.7 - UP * 0.3), 0.42 + 0.1 * i, GOLD if t != GOLD else RUBY)
        else:
            for r_, z in ((14, 0), (22, 18), (34, 34), (50, 48)):
                w.ring(c + UP * 124 + s * (50 + z), s, r_, 15, 9, 10, GOLD)
    p, f, u, s = boat(w, np.array([520.0, LAKE + 26, 430.0]), W.unit(np.array([0.85, 0, -0.5])), JADE, 7)
    w.part = "cello"
    c = p(50, 118)
    fiddle(w, c, s, W.unit(UP + f * 0.16), 1.0, GOLD)
    w.rod([c - UP * 98, c - UP * 128], 7, 7, 26, W.BLUE, normal=s)
    w.part = "player"
    person(w, p(18, 40, -48), UP, W.unit(f * 0.4 + s), RUBY, k=1.8, arms=((1.2, 0.2), (1.2, 0.9)))
    w.rod([p(-60, 128, 30), p(150, 140, 34)], 7, 7, 54, JADE, normal=UP)
    w.part = "note"                                                  # going up in a line
    for i in range(15):
        t = i / 14
        g = 2.9 - 4.2 * t
        c = np.array([720 * math.cos(g), -190 + 720 * t, 720 * math.sin(g)])
        if c[2] > 560 and abs(c[0]) < 330:
            continue
        o = W.unit(c * np.array([1, 0, 1]))
        q = np.cross(UP, o)
        col = (GOLD, JADE, RUBY)[i % 3]
        w.plate(c, o, W.unit(q + UP * 0.35), (30, 16, 42), col)
        w.plate(c + q * 21 + UP * 52, o, UP, (8, 9, 84), col)
        if i % 2:
            w.plate(c + q * 36 + UP * 82, o, W.unit(q - UP * 0.8), (13, 9, 42), col)


def lake(w):
    w.part = "lake"                                                  # rings going out
    mids = [np.array([-440.0, LAKE, 560.0]), np.array([520.0, LAKE, 430.0]), np.array([-150.0, LAKE, -640.0]), np.array([640.0, LAKE, -420.0])]
    for j, c in enumerate(mids):
        for i in range(4):
            R = 236 + 66 * i
            m = int(math.tau * R / 78)
            for k in range(m):
                g = math.tau * (k + 0.5 * (i % 2)) / m
                p = c + np.array([math.cos(g), 0, math.sin(g)]) * R
                if np.linalg.norm(p) > 1090 or np.linalg.norm(p) < 500 or any(np.linalg.norm(p - o) < 236 + 66 * 3.6 for o in mids[:j]):
                    continue
                w.plate(p, UP, np.array([-math.sin(g), 0, math.cos(g)]), (20, 9, 70), JADE if i % 2 else W.BLUE)
    w.part = "bench"                                                 # nobody wants to be the first
    n = 0
    for j in range(2):
        for k in range(19):
            a = math.pi + 0.38 + (math.pi - 0.76) * (k + 0.5 * j) / 18
            c = on_(a, LAKE + 20 + 92 * j, 830 + 96 * j)
            if np.linalg.norm(c) > 1080:
                continue
            n += 1
            o = -on_(a, 0, 1)
            w.part = "bench"
            w.plate(c + UP * 30, UP, np.cross(UP, o), (56, 14, 126), W.BLUE)
            w.part = "crowd"
            t = (RUBY, W.BLUE, JADE, W.BLUE, GOLD)[n % 5]
            w.plate(c + UP * 74, o, UP, (54, 32, 66), t)
            w.ring(c + UP * 130, o, 14, 26, 18, 7, GOLD if t != GOLD else RUBY)


def straws(w):
    """They light up one after another."""
    w.part = "straw"
    for i, d in enumerate(W.fibonacci(760)):
        if d[1] < 0.06 or d @ Z > 0.80:
            continue
        a = math.atan2(d[2], d[0])
        band = math.sin(3 * a + 5.0 * d[1])
        L = (70 + 150 * (0.5 + 0.5 * math.sin(4.1 * a) * math.sin(6 * d[1])) + 50 * ((i * 0.618) % 1)) * (0.55 + 0.6 * d[1])
        top = d * 1132
        n = on_(a, 0, 1)
        t = GOLD if band > 0.72 else RUBY if band > 0.30 else JADE if band < -0.72 else W.BLUE
        w.plate(top - UP * L * 0.30, n, UP, (27, 25, L * 0.58), t)
        w.plate(top - UP * L * 0.80, n, UP, (14, 13, L * 0.38), t)
    w.part = "pillar"
    for a, r_ in ((0.55, 940), (2.62, 960), (4.05, 930), (5.35, 940)):
        c = on_(a, 0, r_)
        for q in range(9):
            y = -400 + 96 * q
            if math.hypot(r_, y) > 1090:
                continue
            R = 44 + 34 * ((q - 4) / 4) ** 2
            w.ring(c + UP * y, UP, R, 84, 20, max(8, int(math.tau * R / 40)), W.BLUE if q % 3 else JADE)


def build(w):
    hold(w)
    music(w)
    lake(w)
    straws(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "still", "dot", "roof", "boat", "lamp", "rower", "player", "cello", "note", "lake", "bench", "crowd", "straw", "pillar")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Constellation", "cytoplasm": ("Vespers", "streams"), "sky": "Undercroft"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "CaveFish", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Firefly", "element": "Space", "count": 4},
]
HIVES = []
