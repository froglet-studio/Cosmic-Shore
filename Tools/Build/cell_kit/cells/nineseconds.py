"""A hole in a jungle that you could stand a skyscraper in, at seven in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "nineseconds"
SEED = 4597
NAME = "It Is Nine Seconds to the Bottom"
DESCRIPTION = "It goes down so far that it has got its own fog. The parrots live in the wall, a long way down, and there are thirty thousand of them, and every morning they all have to get out by the same hole. You cannot fly straight up. It is too steep. So they go round, and round, and round, and it takes them twenty minutes, and they shout the whole way. In the evening they do not bother with any of that. They come over the edge and shut their wings and drop. Some people came to see it and they thought that it looked like fun. They have brought their own wings, in a bag. One of them has jumped, and he has just remembered that there were two strings and that it does matter which. The core is a parrot who has not left yet. She has had a look over the side. She thinks that somebody ought to stay behind and mind the eggs."
ORIGIN = {
    "maker": "rain, limestone and a roof that fell in",
    "today": "if you cannot go straight up then you may go round",
    "needs": "the inside of an enormously deep round hole with ledges and ferns hanging off them, and two long ribbons of green parrots winding up the wall and out at the top, parrots dropping past with their wings shut, two people under striped parachutes, one person falling with arms and legs out, ropes with a climber on, holes in the wall with eggs in, fog in the bottom, trees leaning over the edge at the top, and one large parrot with a hooked beak in the middle with her eyes half shut",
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


def hen(w):
    """Somebody ought to stay behind and mind the eggs."""
    w.part = "hen"
    def feathers(x, y, d):
        if d @ FACE > 0.2 and (math.hypot((abs(x) - 0.46) * 1.0, y - 0.24) < 0.34 or (abs(x) < 0.27 and -0.55 < y < 0.12)):
            return None
        if y > 0.72 and d @ FACE > -0.3:
            return RUBY
        return JADE if (math.sin(9 * y + 1.6 * math.cos(6 * x)) > -0.55) else W.BLUE
    coat(w, feathers, 1050)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.46 * e, 0.24, ((150, 30, W.BLUE), (108, 34, GOLD), (62, 40, RUBY)))
        for q in range(7):                                           # half shut
            p, n = spot(FACE, 0.46 * e + 0.082 * (q - 3), 0.36, 536)
            w.plate(p, n, UP, (39, 16, 74), JADE)
    w.part = "beak"
    side = np.cross(UP, FACE)
    for i in range(11):
        t = i / 10
        z = 505 + 150 * math.sin(math.pi * min(1, 0.12 + 0.62 * t))
        y = 90 - 330 * t
        wide = 128 * (1 - 0.86 * t ** 1.7)
        for e in (-1, 1):
            for q in (0, 1):
                w.plate(FACE * (z - 44 * q) + UP * y + side * e * wide * (0.30 + 0.62 * q), W.unit(FACE + side * e * (0.25 + 1.0 * q)), W.unit(UP - FACE * 0.5 * (0.5 - t)), (wide * 0.52, 18, 35), GOLD if i else RUBY)


def parrot(w, c, f, up, t, k=1.0, open_=1.0):
    s = np.cross(up, f)
    w.plate(c, up, f, (17 * k, 14 * k, 58 * k), t)
    w.plate(c + f * 40 * k, up, f, (15 * k, 13 * k, 18 * k), GOLD)
    w.plate(c - f * 58 * k, up, f, (12 * k, 7 * k, 52 * k), t)
    for e in (-1, 1):
        o = W.unit(s * e + up * 0.45 * open_ - f * (1.6 - 1.4 * open_))
        w.plate(c + o * 36 * k + f * 8 * k, W.unit(np.cross(o, f)), o, (30 * k, 7 * k, 58 * k), t)


def flock(w):
    """You go round."""
    w.part = "flock"
    for h in range(2):
        for i in range(66):
            t = i / 65
            a = math.tau * (2.35 * t + 0.5 * h) + 0.6
            y = -560 + 1180 * t
            R = 850 - 60 * math.sin(2.39996 * i) - 130 * max(0, t - 0.8) * 5 * 0.6
            c = on_(a, y + 34 * math.cos(2.39996 * i), R)
            if c @ Z > 640 and abs(c[0]) < 330 and abs(c[1]) < 300 or np.linalg.norm(c) > 1080:
                continue
            f = W.unit(np.array([-math.sin(a), 0.22, math.cos(a)]))
            up = W.unit(UP - on_(a, 0, 1) * 0.6)
            parrot(w, c, f, W.unit(up - f * (up @ f)), JADE if i % 9 else RUBY, 1.75, (1.0, 0.2, -0.6)[i % 3])
    w.part = "drop"                                                  # wings shut
    for i in range(15):
        a = 0.2 + 2.39996 * i
        c = on_(a, 420 - 62 * i, 650 + 30 * (i % 3))
        if abs(c[0]) < 330 and c[2] > 0 or np.linalg.norm(c) < 620:
            continue
        o = on_(a, 0, 1)
        parrot(w, c, -UP, o, RUBY, 1.7, 0.0)


def jumpers(w):
    w.part = "canopy"
    for c, t2 in ((np.array([-590.0, 330.0, 420.0]), GOLD), (np.array([610.0, 40.0, -330.0]), RUBY)):
        for r in range(5):
            la = 0.30 + 0.28 * r
            m = int(math.tau * 170 * math.cos(la) / 58)
            m = max(6, m)
            for q in range(m):
                g = math.tau * (q + 0.5 * (r % 2)) / m
                d = np.array([math.cos(la) * math.cos(g), math.sin(la) * 0.8, math.cos(la) * math.sin(g)])
                w.plate(c + d * 170, W.unit(d), np.array([-math.sin(g), 0, math.cos(g)]), (45, 8, math.tau * 170 * math.cos(la) / m * 0.92), t2 if int(g / math.tau * 8) % 2 else W.BLUE)
        foot = c - UP * 235
        for q in range(8):
            g = math.tau * q / 8
            w.rod([c + np.array([158 * math.cos(g), 48, 158 * math.sin(g)]), foot + UP * 84], 5, 5, 74, W.BLUE, normal=UP)
        person(w, foot, UP, W.unit(-foot * np.array([1, 0, 1])), RUBY if t2 == GOLD else JADE, k=1.0, arms=((0.3, 1.4), (0.3, 1.4)))
    w.part = "faller"                                                # which string?
    p, f, u, s = loose(np.array([430.0, 420.0, 560.0]), W.unit(np.array([0.1, 0.94, -0.3])), W.unit(np.array([-0.8, 0, 0.5])))
    limb(w, [p(-52, 0), p(0, -8), p(46, 0)], 27, GOLD, 26)
    ball(w, p(88, 12), 27, u, RUBY, 20, 9)
    for e in (-1, 1):
        w.rod([p(40, 2, 24 * e), p(66, 30, 74 * e), p(116, 62, 82 * e)], 15, 15, 32, GOLD, normal=u)
        w.rod([p(-54, 0, 16 * e), p(-96, 22, 58 * e), p(-122, 70, 62 * e)], 17, 17, 34, JADE, normal=u)


def wall_(w):
    """It is too steep."""
    w.part = "stone"
    holes = [at(-0.42 + 0.22 * (i % 4), math.tau * (i + 0.3) / 17) for i in range(17)]
    courses(w, lambda d, i, k: JADE if (i * 5 + k * 3) % 31 == 0 else W.BLUE, lo=-0.95, hi=0.98, base=1140, tall=96, wide=140, hole=lambda d: any(d @ h > 0.9955 for h in holes))
    w.part = "nest"
    for j, h in enumerate(holes):
        if h @ Z > 0.72:
            continue
        w.ring(h * 1096, h, 76, 40, 24, 13, (RUBY, GOLD)[j % 2])
        a, b = W.tangent_pair(h)
        for q in range(3):
            g = math.tau * q / 3
            ball(w, h * 1090 + (a * math.cos(g) + b * math.sin(g)) * 25, 17, UP, W.BLUE if j % 2 else JADE, 17, 7)
    w.part = "ledge"
    for j, y in enumerate((-610, -250, 330)):
        R = math.sqrt(1130 ** 2 - y * y)
        m = int(math.tau * R / 130)
        for k in range(m):
            a = math.tau * k / m
            if math.sin(a) > 0.72 or math.sin(3 * a + j * 2.1) < -0.25:
                continue
            w.plate(on_(a, y, R - 62), UP, on_(a, 0, 1), (118, 26, 104), W.BLUE)
            if k % 2 == 0:                                           # ferns over the edge
                for q in range(3):
                    b = a + 0.05 * (q - 1)
                    pts = [on_(b, y + 14, R - 100), on_(b, y + 10, R - 152), on_(b, y - 60, R - 178), on_(b, y - 128, R - 170)]
                    w.rod(pts, 20, 7, 42, JADE if q != 1 else GOLD, normal=on_(a + math.pi / 2, 0, 1), taper=lambda t: 1.2 - 0.9 * t)


def edge(w):
    w.part = "tree"                                                  # leaning over
    for i in range(9):
        a = math.tau * (i + 0.2) / 9
        if math.sin(a) > 0.80:
            continue
        P = [on_(a, 700, 860), on_(a, 760, 740), on_(a + 0.05, 830, 600), on_(a + 0.1, 850, 470)]
        limb(w, P, 24, GOLD, 40, taper=lambda t: 1.15 - 0.6 * t)
        for q in range(10):
            g = 2.39996 * q
            c = P[1 + q % 3] + np.array([math.cos(g), 0.35 * math.sin(3 * g), math.sin(g)]) * 74
            w.plate(c, W.unit(UP + X * 0.3 * math.cos(g)), np.array([math.cos(g), 0, math.sin(g)]), (48, 9, 72), JADE if q % 3 else W.BLUE)
    w.part = "fog"
    for i in range(70):
        r_ = 70 + 720 * math.sqrt(((i * 0.618) % 1))
        c = on_(2.39996 * i, -800 + 0.00022 * r_ * r_ + 26 * math.sin(1.7 * i), r_)
        w.plate(c, UP, X, (52, 20, 120), W.BLUE)
    w.part = "rope"
    for a in (2.95, 5.2):
        pts = [on_(a, 640, 760), on_(a, 200, 780), on_(a, -300, 780), on_(a, -620, 700)]
        w.rod(pts, 8, 8, 70, GOLD, normal=on_(a, 0, 1))
        person(w, on_(a, -60, 742), UP, on_(a, 0, 1), RUBY, k=1.35, arms=((0.9, 1.2), (0.9, 0.2)))


def build(w):
    hen(w)
    jumpers(w)
    flock(w)
    edge(w)
    wall_(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hen", "eye", "beak", "flock", "drop", "canopy", "faller", "stone", "nest", "ledge", "tree", "fog", "rope")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Flock", "membrane": "Webs", "cytoplasm": ("Tropics", "whorl"), "sky": "Upforamoment"}
FLORA = [
    {"species": "Heliconia", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "BirdOfParadise", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "TravellersPalm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Ladybird", "element": "Charge", "count": 2},
    {"species": "Lacewing", "element": "Space", "count": 4},
]
HIVES = []
