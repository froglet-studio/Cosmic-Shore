"""The town of Strasbourg, in the hot part of July, in 1518."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "hiredaband"
SEED = 5198
NAME = "Then They Hired a Band"
DESCRIPTION = "It began with one woman. She came out of her house and she started to dance, in the street, with no music, and she did not look as if she was enjoying it. Her husband asked her to stop. She danced all that day, and she fell asleep, and the next morning she got up and did it again. By the end of the week there were thirty-four of them. So the town had a meeting. They asked the doctors, and the doctors said that it was not a curse and it was not the stars, it was hot blood, and there was only one thing for hot blood, and that was to dance it out. They should dance more. They should do it all day and all night. So the town cleared out the corn market, and they had a stage built, a big one, and they hired a band. They hired strong men, to hold people up. It was very well organised. By the end of August there were four hundred. Then somebody said, has anybody thought of not having a band. So they sent the band home, and took the stage down, and they made a rule about drums, and gave everybody some red shoes and a sit down. It stopped in September. Nobody knows why it did, and nobody knows why it began. The core is the drum. It would like to say that it was only doing as it was told."
ORIGIN = {
    "maker": "a council that asked the doctors",
    "today": "if they can not stop dancing then they need more music",
    "needs": "a town square with tall thin houses going all round it, pointed roofs with little windows in rows, a great wooden stage in rings with steps, people dancing all over it in every direction with their arms in the air and some of them right off the ground, one asleep in the middle of it, strong men holding people up, a man with a pipe, a man with a bagpipe, a fiddler, a doctor in a long gown who is nodding, a councillor with a list, red shoes in a heap, a dog, washing out on lines between the houses, a cathedral with one tower, and in the middle of everything an enormous drum with ropes in zigzags and two sticks that will not lie down",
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


def drum(w):
    """It would like to say that it was only doing as it was told."""
    R = 540.0
    w.part = "side of the drum"
    n = 40
    for k in range(n):
        a = math.tau * k / n
        for j in range(8):
            w.plate(on_(a, -350 + 100 * j, R), on_(a, 0, 1), UP, (math.tau * R / n * 0.94, 14, 95), RUBY)
    w.part = "hoop"
    for y in (-418, 418):
        for k in range(48):
            a = math.tau * k / 48
            for z in (-1, 1):
                w.plate(on_(a, y + 23 * z, R + 20), on_(a, 0, 1), on_(a + math.pi / 2, 0, 1), (43, 24, math.tau * (R + 20) / 48 * 0.95), JADE if z * y > 0 else W.BLUE)
    w.part = "rope"
    m = 14
    for k in range(m):
        for e in (0, 1):
            a0 = math.tau * (k + 0.5 * e) / m; a1 = a0 + math.pi / m
            y0, y1 = (384, -384) if e == 0 else (-384, 384)
            w.rod([on_(a0 + (a1 - a0) * t, y0 + (y1 - y0) * t, R + 27) for t in np.linspace(0, 1, 6)], 24, 20, 62, GOLD, normal=on_((a0 + a1) / 2, 0, 1))
    w.part = "leather on the rope"
    for k in range(m):
        a = math.tau * (k + 0.5) / m; w.plate(on_(a, -300, R + 46), on_(a, 0, 1), UP, (52, 15, 62), JADE)
    w.part = "skin of the drum"
    for y in (-428, 440):
        for q, RR in enumerate((40, 120, 205, 290, 375, 460)):
            mm = max(5, int(math.tau * RR / 92))
            for k in range(mm):
                a = math.tau * (k + 0.5 * (q % 2)) / mm; w.plate(on_(a, y, RR), UP, on_(a, 0, 1), (math.tau * RR / mm * 0.93, 13, 79), W.BLUE)
    w.part = "drumstick"
    for e in (-1, 1):
        p = np.array([120.0 * e, 520.0 if e < 0 else 660.0, 200.0]); v = W.unit(np.array([0.86 * e, 0.40, 0.18])); w.rod([p, p + v * 460], 32, 32, 74, GOLD, normal=Z, taper=lambda t: 0.75 + 0.5 * t); ball(w, p - v * 26, 44, UP, GOLD, 24, 14)
    w.part = "how loud it is"
    for q in range(3):
        for k in range(18):
            g = (k + 0.5) / 18 * math.pi
            if (k + q) % 3:
                RR = 640 + 88 * q; c = np.array([RR * math.cos(g), 330 + RR * 0.72 * math.sin(g), -120.0]); w.plate(c, Z, W.unit(np.array([-math.sin(g), 0.72 * math.cos(g), 0])), (17, 17, 82), JADE)


def people(w):
    r = np.random.default_rng(6)
    w.part = "stage"
    for R in range(80, 800, 80):
        y = FL + (52 if R < 720 else 0); m = int(math.tau * R / 84)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 80) % 2)) / m; w.plate(on_(a, y - 12, R), UP, on_(a, 0, 1), (78, 15, 75), W.BLUE)
    for k in range(52):
        w.plate(on_(math.tau * k / 52, FL + 24, 686), on_(math.tau * k / 52, 0, 1), UP, (76, 11, 46), JADE if k % 2 else W.BLUE)
    w.part = "somebody who can not stop"
    q = 0
    for R, m in ((606, 16), (760, 22)):
        for k in range(m):
            a = math.tau * (k + 0.5 * (R > 700)) / m
            if math.sin(a) > 0.86:
                continue
            q += 1; y = FL + (46 if R < 700 else 0) + (0, 34, 8, 58)[(q * 3) % 4]; f = W.unit(on_(a + r.uniform(-1.4, 1.4), 0, 1)); t = (GOLD, JADE, RUBY)[q % 3]
            h = [(r.uniform(0.3, 1.0), r.uniform(0.9, 2.4)) for _ in (0, 1)]; h[q % 2] = (0.95, 2.4)
            man(w, on_(a, y, R), f, t, 0.62 if R < 700 else 0.72, (RUBY, GOLD, W.BLUE)[q % 3], tuple(h), (JADE, RUBY, GOLD)[q % 3])


def town(w):
    n = 17
    for k in range(n):
        a = 0.70 - k * (math.pi + 1.40) / (n - 1); f = -on_(a, 0, 1); s = np.cross(UP, f); H = (6, 7, 5, 8)[(k * 3) % 4]; R0 = 930
        c = lambda i, y, d=0: on_(a, y, R0) + s * i - f * (0 if abs(y) < 480 else (abs(y) - 480) * -0.32) + f * d
        w.part = "tall thin house"
        for j in range(H):
            y = FL + 50 + 96 * j
            for i in (-1, 0, 1):
                w.plate(c(74 * i, y), f, UP, (72, 14, 92), W.BLUE)
            if j:
                for i in (-1, 1):
                    w.part = "window"; w.plate(c(46 * i, y, 14), f, UP, (30, 11, 48), GOLD if (k + j + i) % 5 == 0 else JADE); w.part = "tall thin house"
                w.part = "beam"; w.plate(c(0, y - 47, 14), f, s, (13, 12, 214), RUBY); w.part = "tall thin house"
        w.part = "pointed roof"
        for j in range(4):
            y = FL + 96 * H + 34 + 62 * j; wd = 222 * (1 - j / 4.2)
            w.plate(c(0, y), W.unit(f + UP * 0.12), UP, (wd, 16, 59), RUBY if k % 2 else GOLD)
            if j == 1:
                w.plate(c(0, y, 18), f, UP, (34, 14, 36), W.BLUE)
    w.part = "washing"
    for q in range(5):
        a = -0.3 - 0.62 * q; c0 = on_(a, 60 + 60 * (q % 2), 800); c1 = on_(a - 0.40, 60 + 60 * (q % 2), 800); d = c1 - c0; L = float(np.linalg.norm(d)); v = d / L; w.rod([c0 + d * t - UP * 60 * t * (1 - t) for t in np.linspace(0, 1, 6)], 6, 6, 58, W.BLUE, normal=UP)
        for i in range(4):
            t = (i + 0.7) / 4.4; p = c0 + d * t - UP * (60 * t * (1 - t) + 44); w.plate(p, np.cross(UP, v), UP, (44, 7, 70 - 14 * (i % 2)), (RUBY, GOLD, JADE, W.BLUE)[(i + q) % 4])


def build(w):
    drum(w)
    people(w)
    town(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "side of the drum", "hoop", "rope", "leather on the rope", "skin of the drum", "drumstick", "how loud it is", "stage", "somebody who can not stop", "tall thin house", "window", "beam", "pointed roof", "washing")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Band", "membrane": "Musicfestival", "cytoplasm": ("Fairground", "rings"), "sky": "Toedancers"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Bison", "element": "Mass", "count": 4},
    {"species": "Grasshopper", "element": "Time", "count": 4},
    {"species": "Swallow", "element": "Charge", "count": 4},
    {"species": "Horsefly", "element": "Space", "count": 4},
]
HIVES = []
