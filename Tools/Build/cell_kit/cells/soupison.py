"""Two hundred feet down, sitting on the bottom, with everybody in their socks."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, hull, line

KEY = "soupison"
SEED = 4019
NAME = "The Soup Is On and We Are Not Here"
DESCRIPTION = "There are forty-eight of us and we are not here. There is somebody up there with a very good ear. So nobody is to drop a spoon, or shut a door, or cough. If you have to cough then you do it into Gerald. It is about as wide as a bus. You sleep in a bed that is still warm from the last one, over the torpedo, and the torpedo has got a name. There is a ham hanging in the wheel and there are onions in the periscope. The cook has made soup. He has made it in the middle of all this, very quietly, in a pan as big as a hat, and every man has had a cup of it passed along to him from hand to hand, in the dark, and it was hot. The core is the ear. It has got the headphones on. It can hear them up there, and they have got a gramophone."
ORIGIN = {
    "maker": "a long steel tin with forty-eight people in it",
    "today": "if nobody makes a noise then we were never here",
    "needs": "the inside of an old submarine, ribbed like a whale, with round doors one behind the other, pipes and pipes and pipes, big red wheels, dials with shaking needles, bunks with people lying in them, long torpedoes, hams and onions hung wherever there is room, a cook with a pan of soup, a periscope with a sailor at it, fishes looking in, and a round face with headphones on",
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


R = 830.0


def ring_at(a, z, r=R):
    return np.array([r * math.cos(a), r * math.sin(a), z])


def hull(w):
    """It is about as wide as a bus."""
    w.part = "rib"
    for i, z in enumerate((-640, -430, -215, 0, 215, 430)):
        n = 52
        for k in range(n):
            a = math.tau * (k + 0.5) / n
            w.plate(ring_at(a, z, R - 26), ring_at(a, 0, 1), Z, (math.tau * R / n * 0.90, 62, 44), RUBY if i % 2 == 0 else GOLD)
    w.part = "plating"
    n = 46
    for i in range(12):
        z = -650 + 108 * i
        for k in range(n):
            a = math.tau * (k + 0.5 * (i % 2)) / n
            if abs(z) > 545:
                pass
            c = ring_at(a, z, R + 34)
            if np.linalg.norm(c) < 1130:
                w.plate(c, ring_at(a, 0, 1), Z, (math.tau * R / n * 0.96, 16, 100), W.BLUE)
    w.part = "bulkhead"                                              # a round door in it, and another one behind
    for r in range(4, 10):
        m = int(math.tau * r * 88 / 96)
        for k in range(m):
            a = math.tau * (k + 0.5 * (r % 2)) / m
            c = np.array([r * 88 * math.cos(a), r * 88 * math.sin(a), -725.0])
            w.plate(c, Z, W.unit(c * np.array([1, 1, 0])), (90, 18, 82), W.BLUE if (k + r) % 11 else JADE)
    for z, big, t in ((-700, 292, GOLD), (-815, 230, RUBY), (-920, 178, GOLD), (-1010, 134, RUBY)):
        m = int(math.tau * big / 52)
        for k in range(m):
            a = math.tau * k / m
            c = np.array([big * math.cos(a), big * math.sin(a), z])
            w.plate(c, Z, W.unit(c * np.array([1, 1, 0])), (48, 34, 50), t)


def pipes(w):
    """And pipes and pipes."""
    w.part = "pipe"
    r = np.random.default_rng(3)
    for i, a0 in enumerate((0.42, 0.55, 0.68, 0.95, 1.14, 1.95, 2.10, 2.42, 2.55, 2.70)):
        rad = 742 - 16 * (i % 3)
        z, a = -640.0, a0
        pts = [ring_at(a, z, rad)]
        while z < 470:
            step = r.uniform(130, 330)
            z = min(480.0, z + step)
            pts.append(ring_at(a, z, rad))
            if z < 440:
                a2 = a0 + r.uniform(-0.05, 0.05)
                pts.append(ring_at(a2, z + 1, rad))
                a = a2
        w.rod(pts, 26, 26, 66, (JADE, W.BLUE, GOLD, JADE, W.BLUE)[i % 5], normal=lambda q: W.unit(q * np.array([1, 1, 0.01])))
    w.part = "valve"
    for i, (a, z) in enumerate(((0.62, 300), (0.52, -120), (0.75, -400), (2.50, 330), (2.62, -60), (2.45, -380), (1.05, 120), (2.02, 90), (3.0, 180), (0.12, 130), (3.02, -330), (0.10, -340))):
        o = ring_at(a, 0, 1)
        c = ring_at(a, z, 676)
        big = 54 if i % 3 else 70
        w.ring(c, o, big, 18, 18, 15, RUBY)
        for q in range(3):
            g = math.tau * q / 6
            v = Z * math.cos(g) + np.cross(o, Z) * math.sin(g)
            w.rod([c - v * (big - 10), c + v * (big - 10)], 13, 13, 40, RUBY, normal=o)
        w.rod([c + o * 12, c + o * 62], 17, 17, 40, W.BLUE, normal=Z)
    w.part = "dial"
    for i, (a, z) in enumerate(((0.80, 190), (0.86, 20), (0.84, -200), (2.28, 200), (2.30, -30), (2.26, -230), (1.30, 330), (1.82, 330))):
        o = -ring_at(a, 0, 1)
        c = ring_at(a, z, 690)
        n = W.unit(o + Z * 0.6)
        v = W.unit(UP - n * float(UP @ n))
        s = np.cross(v, n)
        w.ring(c, n, 45, 17, 18, 14, GOLD)
        w.plate(c - n * 5, n, v, (52, 9, 52), W.BLUE)
        g = -0.8 + 1.7 * ((i * 0.37) % 1)
        w.rod([c + n * 9, c + n * 9 + (v * math.cos(g) + s * math.sin(g)) * 36], 9, 8, 32, RUBY, normal=n)


def sleepers(w):
    """A bed that is still warm from the last one."""
    for e in (-1, 1):
        for i, (y, z) in enumerate(((-120, 150), (-120, -230), (80, 150), (80, -230))):
            c = np.array([e * 700.0, y, z], float)
            w.part = "bunk"
            w.plate(c, UP, Z, (150, 16, 320), GOLD)
            for q in (-1, 1):
                w.rod([c - X * e * 70 + Z * 150 * q, c - X * e * 70 + Z * 150 * q + UP * 180], 11, 11, 55, W.BLUE, normal=Z)
            if (i + (e > 0)) % 4 != 3:
                w.part = "sleeper"
                t = (JADE, RUBY, JADE, GOLD)[(i + (e > 0) * 2) % 4]
                ball(w, c + UP * 38 + Z * 112, 28, UP, GOLD if t != GOLD else RUBY, 18, 10)
                for q in range(5):
                    w.plate(c + UP * (34 + 9 * math.sin(math.pi * (q + 0.5) / 5)) + Z * (52 - 42 * q), UP, Z, (96, 40, 39), t if q % 2 else W.BLUE)
        w.part = "torpedo"
        for y, zz in ((-330, -60),):
            c = np.array([e * 610.0, y, zz], float)
            for q in range(10):
                t = (q - 4.5) / 5
                big = 56 * (1 - max(0, abs(t) - 0.62) * 1.6)
                w.ring(c + Z * (q - 4.5) * 66, Z, big, 60, 18, 11, RUBY if q > 7 else (GOLD if q in (2, 7) else JADE))
            for g in range(4):
                b = math.tau * g / 4 + 0.785
                v = X * math.cos(b) + UP * math.sin(b)
                w.plate(c - Z * 330 + v * 54, np.cross(Z, v), Z, (52, 10, 58), GOLD)


def dinner(w):
    """Hams, wherever there is room."""
    w.part = "ham"
    for x, z in ((-330, 380), (-190, 130), (240, 260), (360, -60), (-370, -260), (150, -380), (320, 470)):
        a = math.acos(x / 760.0)
        top = np.array([x, 760 * math.sin(a) - 20, z])
        w.rod([top, top - UP * 66], 8, 8, 30, JADE, normal=Z)
        c = top - UP * 112
        for q, big in ((-38, 22), (-12, 38), (16, 34), (38, 17)):
            w.ring(c - UP * q * -1, UP, big, 24, 15, 9, RUBY if (x + z) % 4 else GOLD)
    w.part = "onion"
    for x, z in ((-60, 420), (80, -170), (-420, 60), (430, 190)):
        a = math.acos(x / 760.0)
        top = np.array([x, 760 * math.sin(a) - 30, z])
        for q in range(6):
            ball(w, top - UP * (30 + 42 * q) + X * 17 * (1 if q % 2 else -1), 19, UP, GOLD, 20, 7)
    k = 2.2
    foot = np.array([-450.0, -590.0, 330.0])
    person(w, foot, UP, W.unit(np.array([0.8, 0, 0.4])), W.BLUE, legs=RUBY, k=k, arms=((0.9, -0.1), (0.9, 0.1)))
    p, f, u, s = loose(foot, UP, W.unit(np.array([0.8, 0, 0.4])))
    w.part = "pan"
    for h, big in ((56, 26), (68, 29)):
        w.ring(p(50 * k, h * k), u, big * k, 13 * k, 5 * k, 13, RUBY)
    w.ring(p(50 * k, 66 * k), u, 14 * k, 20 * k, 4 * k, 9, GOLD, face="axis")
    w.ring(p(2 * k, 100 * k), u, 12 * k, 15 * k, 5 * k, 9, JADE)
    for q in range(4):
        w.plate(p((50 + 7 * math.sin(2 * q)) * k, (92 + 17 * q) * k), f, u, (9 * k, 6, 14 * k), W.BLUE)


def scope(w):
    w.part = "periscope"
    b = np.array([395.0, 0.0, 330.0])
    for q in range(11):
        y = -330 + 88 * q
        if y < 690:
            w.ring(b + UP * y, UP, 40, 82, 14, 9, GOLD if q % 3 == 0 else W.BLUE)
    w.rod([b + UP * -190 - X * 96, b + UP * -190 + X * 96], 24, 24, 48, RUBY, normal=UP)
    person(w, np.array([470.0, -590.0, 430.0]), UP, W.unit(np.array([-0.6, 0, -0.8])), JADE, k=2.5, arms=((0.7, 0.8), (0.7, 0.8)))
    w.part = "deck"
    for ix in range(-9, 10):
        for iz in range(-7, 6):
            c = np.array([ix * 62.0, -604.0, iz * 94.0 - 20])
            if math.hypot(c[0], c[1]) < R - 30:
                w.plate(c, UP, Z, (56, 15, 88), W.BLUE if (ix + iz) % 2 else JADE)


def ear(w):
    """They have got a gramophone."""
    s = np.cross(UP, FACE)
    for e in (-1, 1):
        stare(w, FACE, UP, 0.26 * e, 0.10, [(16, RUBY, 30), (44, GOLD, 24)])
        w.part = "phones"
        d = W.unit(s * e + FACE * 0.18)
        for r, h, t in ((34, 44, RUBY), (84, 26, JADE), (118, 8, GOLD)):
            w.ring(d * (498 + h), d, r, 46, 26, max(6, int(math.tau * r / 46)), t, face="axis")
    w.part = "phones"
    a = W.unit(FACE - UP * 0.0)
    w.rod([(s * math.cos(g) + UP * math.sin(g)) * 512 + FACE * 90 for g in np.linspace(0.30, math.pi - 0.30, 22)], 62, 24, 60, JADE, normal=lambda q: W.unit(q))
    w.part = "face"
    arc(w, FACE, UP, [(-0.05, -0.17), (0.0, -0.14), (0.05, -0.17), (0.05, -0.23), (0.0, -0.26), (-0.05, -0.23), (-0.05, -0.17)], 17, 18, RUBY, lift=488)
    for e in (-1, 1):
        arc(w, FACE, UP, [(0.14 * e, 0.30), (0.26 * e, 0.34), (0.37 * e, 0.30)], 20, 18, RUBY, lift=488)


def build(w):
    ear(w)
    dinner(w)
    scope(w)
    sleepers(w)
    pipes(w)
    hull(w)
    w.part = "fish"
    for q in range(16):
        a = math.tau * q / 16
        c = ring_at(a, -480 + 60 * (q % 5) * 3, 990)
        d = np.cross(W.unit(c * np.array([1, 1, 0])), Z)
        w.rod([c - d * 50, c, c + d * 46], 40, 22, 46, (GOLD, JADE, RUBY)[q % 3], normal=Z, taper=lambda t: 0.4 + 0.9 * math.sin(math.pi * min(0.92, t + 0.1)))
        w.plate(c - d * 70, Z, d, (44, 10, 26), (GOLD, JADE, RUBY)[q % 3])
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "face", "phones", "pan", "ham", "onion", "periscope", "sleeper", "bunk", "torpedo", "valve", "dial", "pipe", "bulkhead", "rib", "fish")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Washing", "cytoplasm": ("Spice", "streams"), "sky": "Notontheboilnow"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Minnow", "element": "Mass", "count": 4},
    {"species": "Squid", "element": "Time", "count": 4},
    {"species": "Crab", "element": "Charge", "count": 4},
    {"species": "Eel", "element": "Space", "count": 3},
]
HIVES = []
