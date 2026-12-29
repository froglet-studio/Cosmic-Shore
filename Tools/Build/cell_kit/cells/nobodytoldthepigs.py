"""A tunnel under the corner of a castle, which the people outside have been digging since August."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "nobodytoldthepigs"
SEED = 4787
NAME = "Nobody Has Told the Pigs"
DESCRIPTION = "This is how you take a castle. You start a long way back, behind a hedge, and you dig. When you are under the corner tower you stop, and you put in a lot of wood to hold it up, and you tiptoe, because there are people upstairs. They know. They have put a bowl of water on the floor, and they sit and look at it all night to see if it shakes. Then you need something that burns really hot. The king has written a letter about it. It is a real letter. Send us, it says, with all speed, by day and by night, forty of the fattest pigs, the sort that are no good for eating. So here they are. They have come sixty miles. They have been given apples, and scratched behind the ears, and they think that it is a holiday. The core is the fattest of them all. She has looked at the wood. She has looked at the man with the torch. She has looked at all the others, and she has gone round behind a post, where nobody is watching, and she has started on a tunnel of her own."
ORIGIN = {
    "maker": "a king who was in a hurry",
    "today": "if the wood goes then the tower goes",
    "needs": "a low wide tunnel full of thick wooden props and beams with bundles of sticks piled round them, the great blocks of a castle's corner showing through the roof and a crack running up it, a round tower with a guard at the top looking at a bowl of water, diggers with picks and barrows, a man with a torch, a letter with a seal, a great many fat pigs lying about, sitting and eating apples, a small round tunnel with three pigs going out of it one behind another, and in the middle the fattest pig in the kingdom",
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


def fattest(w):
    """She has looked at the wood."""
    w.part = "pig"
    def hide(x, y, d):
        if d @ FACE > 0.3:
            for e in (-1, 1):
                if math.hypot(x - 0.34 * e, y - 0.26) < 0.12:
                    return None
        if math.hypot((x - 0.55) / 0.34, (y - 0.42) / 0.30) < 1 or math.hypot((x + 1.5) / 0.6, (y + 0.1) / 0.5) < 1:
            return RUBY
        return W.BLUE
    coat(w, hide, 1150, 492)
    w.part = "snout"
    p, n = spot(FACE, 0, -0.10, 512)
    for q, (R, b) in enumerate(((150, 30), (146, 34), (140, 34))):
        m = 24
        for k in range(m):
            g = math.tau * k / m
            c, s = math.cos(g), math.sin(g)
            v = W.unit(np.cross(n, X))
            o = X * c * 1.18 + v * s * 0.86
            w.plate(p + n * 34 * q + o * R, W.unit(o), np.cross(n, o), (33, 20, math.tau * R / m * 0.92), RUBY if q < 2 else GOLD)
    v = W.unit(np.cross(n, X))
    for i in range(-3, 4):
        for j in range(-2, 3):
            if math.hypot(i / 3.6, j / 2.7) < 1 and not (abs(abs(i) - 1.5) < 0.6 and abs(j) < 2):
                w.plate(p + n * 70 + X * 42 * i + v * 40 * j, n, v, (38, 15, 36), RUBY)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.34 * e, 0.26, [(66, 20, GOLD), (44, 18, JADE)], 508)
        p, n = spot(FACE, 0.34 * e, 0.26, 516)
        w.plate(p + X * 14, n, UP, (34, 24, 34), GOLD)
    w.part = "ear"
    for e in (-1, 1):
        a, _ = spot(FACE, 0.46 * e, 0.70, 510)
        for q in range(5):
            w.plate(a + UP * (26 + 30 * q) + X * -(e * (10 + 6 * q)) + FACE * (12 * q - 3 * q * q + 10), W.unit(FACE + UP * 0.25), X, (32, 15, 158 - 30 * q), RUBY if q else GOLD)
    w.part = "mouth"
    for x0 in np.linspace(-0.40, 0.40, 9):
        p, n = spot(FACE, x0, -0.60 + 0.55 * x0 * x0, 510)
        p2, _ = spot(FACE, x0 + 0.05, -0.60 + 0.55 * (x0 + 0.05) ** 2, 510)
        w.plate(p, n, p2 - p, (24, 26, 48), GOLD)


def pig(w, c, up, fwd, k, t, sit=False):
    p, f, u, s = loose(c, up, fwd)
    P = lambda a, b, z=0.0: p(a * k, b * k, z * k)
    if sit:
        limb(w, [P(-34, 26), P(-6, 58), P(10, 92)], 38 * k, t, 27 * k, lambda q: 1.15 - 0.3 * q)
        h = (26, 116)
    else:
        limb(w, [P(-54, 40), P(0, 46), P(46, 44)], 36 * k, t, 27 * k, lambda q: 0.8 + 0.4 * math.sin(math.pi * q))
        h = (76, 58)
        for x in (-42, 34):
            for e in (-1, 1):
                w.plate(P(x, 8, 20 * e), u, f, (15 * k, 20 * k, 17 * k), t)
    ball(w, P(*h), 27 * k, u, t, 18 * k, 8 * k)
    w.rod([P(h[0] + 24, h[1] - 6), P(h[0] + 46, h[1] - 8)], 21 * k, 19 * k, 20 * k, GOLD, normal=u)
    for e in (-1, 1):
        w.rod([P(h[0] - 2, h[1] + 22, 17 * e), P(h[0] + 14, h[1] + 40, 21 * e)], 20 * k, 7 * k, 22 * k, GOLD, normal=f)
        ball(w, P(h[0] + 22, h[1] + 8, 12 * e), 4.5 * k, u, W.BLUE, 6 * k, 3 * k)
    a = (-62, 46) if not sit else (-60, 20)
    w.rod([P(a[0], a[1]), P(a[0] - 16, a[1] + 12), P(a[0] - 10, a[1] + 24), P(a[0] - 24, a[1] + 26)], 7 * k, 7 * k, 14 * k, GOLD, normal=s)


def herd(w):
    """They think that it is a holiday."""
    w.part = "swine"
    r = np.random.default_rng(15)
    for i in range(17):
        a = 1.12 - 0.300 * i
        R = 800 + 60 * (i % 2)
        y = -600 - 70 * ((i * 7) % 3)
        if math.hypot(R, y) > 1090:
            R = math.sqrt(1090 ** 2 - y * y)
        t = (RUBY, W.BLUE, JADE, RUBY)[i % 4]
        pig(w, on_(a, y, R), UP, W.unit(on_(a + math.pi / 2 * (1 if i % 3 else -1), 0, 1) - on_(a, 0, 1) * (0.5 + 0.5 * (i % 2))), 1.05 + 0.25 * (i % 3 == 0), t, sit=i % 4 == 1)
    w.part = "apple"
    for i in range(18):
        a = 1.3 - 0.29 * i
        ball(w, on_(a, -770 + 20 * (i % 3), 690), 17, UP, JADE if i % 3 else GOLD, 15, 7)
    w.part = "hole"                                                  # a tunnel of her own
    d = W.unit(np.array([0.80, -0.16, 0.58]))
    a, b = W.tangent_pair(d)
    for q, (r_, R) in enumerate(((1010, 172), (1050, 166), (1090, 160))):
        w.ring(d * r_, d, R, 36, 24, 22, GOLD if q == 0 else JADE)
    s = W.unit(np.cross(UP, d))
    for i, x in enumerate((0, -1.15)):
        pig(w, d * (985 if i == 0 else 830) - UP * (74 if i == 0 else 200) + s * (0 if i == 0 else 60), UP, d, 1.0, RUBY if i else JADE)


def mine(w):
    w.part = "prop"
    for i in range(16):
        a = math.tau * (i + 0.5) / 16
        if math.sin(a) > 0.72:
            continue
        lean = 0.05 * math.sin(3 * i)
        P = [on_(a + lean * t, -560 + 900 * t, 905 + 60 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 8)]
        w.rod(P, 54, 54, 104, GOLD if i % 2 else RUBY, normal=on_(a, 0, 1))
        g = on_(a + math.pi / 2, 0, 1)
        w.rod([on_(a, 366, 930) - g * 150, on_(a, 366, 930) + g * 150], 58, 50, 76, JADE, normal=UP)
        w.part = "sticks"
        for q in range(5):
            b = a + 0.11 * (q - 2)
            w.rod([on_(b, -600 + 14 * (q % 2), 870 - 24 * (q % 2)), on_(a + 0.045 * (q - 2), -420, 900 - 14 * (q % 2))], 20, 20, 64, W.BLUE if q % 2 else GOLD, normal=on_(a, 0, 1))
        w.part = "prop"
    w.part = "beam"
    for i in range(6):
        z = -560 + 190 * i
        if z > 520:
            continue
        L = math.sqrt(max(0, 1010 ** 2 - 520 ** 2 - z * z)) * 0.92
        w.rod([np.array([-L, 470.0, z]), np.array([0, 520.0 + 40, z]), np.array([L, 470.0, z])], 50, 44, 92, RUBY if i % 2 else GOLD, normal=UP)


def castle(w):
    w.part = "block"
    for i in range(6):
        y = 560 + 92 * i
        R = math.sqrt(max(0, 1130 ** 2 - y * y))
        m = max(4, int(math.tau * R / 132))
        for k in range(m):
            a = math.tau * (k + 0.5 * (i % 2)) / m
            if math.sin(a) > 0.80 and i < 2:
                continue
            w.plate(on_(a, y, R), on_(a, y * 1.0, R), on_(a + math.pi / 2, 0, 1), (88, 30, 124), JADE if (3 * i + 2 * k) % 7 == 0 else W.BLUE)
    w.part = "crack"
    d0 = W.unit(np.array([-0.62, 0.42, -0.66]))
    P = []
    g = W.unit(np.cross(UP, d0))
    for q in range(9):
        d = W.unit(d0 + UP * (0.10 * q) + g * 0.07 * (-1) ** q)
        P.append(d * 1075)
    w.rod(P, 30, 15, 50, GOLD, normal=d0, taper=lambda t: 1.3 - 0.9 * t)
    w.part = "tower"                                                 # they sit and look at it all night
    c = np.array([-520.0, 470.0, 560.0])
    for q in range(3):
        w.ring(c + UP * (44 * q), UP, 176, 40, 28, 16, W.BLUE if q % 2 else JADE)
    for k in range(8):
        a = math.tau * k / 8
        w.plate(c + UP * 142 + on_(a, 0, 176), on_(a, 0, 1), UP, (72, 30, 48), RUBY)
    w.part = "guard"
    person(w, c + X * -50 + UP * 60, UP, X, RUBY, k=1.6, arms=((0.7, -0.3), (0.7, -0.3)))
    for y, R, t in ((90, 26, GOLD), (112, 44, GOLD), (126, 52, GOLD)):
        w.ring(c + X * 62 + UP * y, UP, R, 18, 11, 12, t)


def folk(w):
    w.part = "digger"
    for i, (x, z, f, t) in enumerate(((-420, 660, (0.6, 0, -0.8), JADE), (480, 600, (-0.8, 0, 0.3), RUBY))):
        c = np.array([x * 1.0, -500.0, z * 1.0])
        g = W.unit(np.array(f, float))
        person(w, c, UP, g, t, k=2.2, arms=((0.8, 1.3), (0.8, 1.2)))
        w.rod([c + UP * 190 + g * 30, c + UP * 330 + g * 70], 13, 13, 50, GOLD, normal=X)
        if i == 0:                                                   # a pick, and a torch
            s = np.cross(UP, g)
            w.rod([c + UP * 320 + g * -10, c + UP * 344 + g * 70, c + UP * 316 + g * 150], 20, 15, 44, W.BLUE, normal=s, taper=lambda t: 0.5 + 0.8 * math.sin(math.pi * t))
        else:
            for q in range(5):
                a = math.tau * q / 5
                w.rod([c + UP * 336 + g * 70, c + UP * 380 + g * 72 + on_(a, 0, 26), c + UP * 440 + g * 74 + on_(a + 0.7, 0, 8)], 30, 12, 36, GOLD if q % 2 else RUBY, normal=on_(a, 0, 1), taper=lambda t: 1.1 - 0.8 * t)
    w.part = "letter"                                                # it is a real letter
    p, f, u, s = loose(np.array([140.0, -770.0, 640.0]), W.unit(np.array([-0.1, 0.72, 0.6])), W.unit(np.array([0, 0.6, -0.8])))
    w.plate(p(0, 0), u, s, (150, 9, 200), W.BLUE)
    for q in range(5):
        w.plate(p(50 - 22 * q, 12, -8), u, s, (8, 7, 158 - 40 * (q == 4)), GOLD)
    ball(w, p(-62, 14, 62), 20, u, RUBY, 15, 8)


def build(w):
    fattest(w)
    folk(w)
    herd(w)
    castle(w)
    mine(w)
    w.part = "earth"
    courses(w, lambda d, i, k: W.BLUE, lo=-1.35, hi=0.46, base=1140, tall=92, wide=94, hole=lambda d: d @ W.unit(np.array([0.80, -0.16, 0.58])) > 0.986, bump=lambda d: 22 + 22 * math.sin(8 * d[0] + 5 * d[1] + 6 * d[2]))
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "pig", "snout", "eye", "ear", "mouth", "swine", "apple", "hole", "prop", "sticks", "beam", "block", "crack", "tower", "guard", "digger", "letter", "earth")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Hands", "cytoplasm": ("Volley", "clumps"), "sky": "Notoverinthestalls"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Earwig", "element": "Time", "count": 4},
    {"species": "Centipede", "element": "Charge", "count": 2},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
