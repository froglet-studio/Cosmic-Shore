"""A very flat place on Mars, in 2004, and also in 2011 and 2018."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "moonbroom"
SEED = 5346
NAME = "It Was Only Supposed to Last Ninety Days"
DESCRIPTION = "It came down in a lot of air bags, and bounced twenty-six times, and rolled, and stopped in the only hole for miles, and the people at home said that it was a hole in one. It was about as big as a golf buggy, and it had six wheels, and it was supposed to last for ninety days. After that there would be too much dust on it. When it opened its eyes the ground was covered with small round stones, millions of them, and somebody said that they looked like blueberries in a muffin. They meant that there had been water. So that was what it had been sent for, and it had done it, and it was only the first week. After ninety days the dust was just as thick as they had said. Then a wind came by, and wiped it off. This kept on happening. It got stuck in the sand for five weeks, and one wheel would not turn, so it went backwards. It went on for fourteen years, and it did a whole marathon, and it is still the furthest that anybody has driven anywhere else. The core is one of the blueberries. The rover is having a look at it, to see if it is any different."
ORIGIN = {
    "maker": "a rover that nobody had told",
    "today": "do ninety days, and then see",
    "needs": "a great round smooth stone half out of the red ground, cut open at one place where something has been grinding it, thousands of small round stones all over the sand, a rover with six wheels and flat wings and a neck with two eyes on it, its arm out to the big stone, the wheel tracks going all the way back round the edge of the world, the heap of air bags and the empty shell that it came in, a parachute, a tall thin whirl of dust coming to clean it, ripples of sand, thin flat layers of rock along the edge of a hole, two very small moons, a sun that is smaller than ours with a pale ring round it, a line of birthday candles in the sand, fourteen of them, and the Earth, which is only a dot",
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



FL = -590.0


def folk(w, c, fwd, coat_, k=1.0, *a, **b):
    """Somebody of ordinary height, a hundred and thirty tall, beside the things of these scenes."""
    return man(w, c, fwd, coat_, 0.44 * k, *a, **b)
def blueberry(w):
    r = np.random.default_rng(75); n = 700; hole = W.unit(np.array([0.30, -0.12, 1.0]))
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); g = math.degrees(math.acos(max(-1.0, min(1.0, float(d @ hole)))))
        if g < 24:
            continue
        band = 0.16 < y < 0.24; w.part = "line round the stone" if band else "skin of the stone"; w.plate(d * (480 + 8 * r.random()), W.unit(d + 0.05 * r.normal(size=3)), W.unit(np.cross(d, UP) + 0.01 * X), (42, 15, 42), GOLD if band else JADE if (i * 7) % 5 < 4 else W.BLUE)
    w.part = "ground place"; s, u = W.tangent_pair(hole)
    for R, T in ((190, RUBY), (156, GOLD), (122, RUBY), (88, GOLD), (54, RUBY)):
        w.ring(hole * (440 + (190 - R) * 0.12), hole, R, 26, 31, int(R / 5), T)
    w.plate(hole * 458, hole, u, (52, 22, 52), GOLD)


def rover(w):
    """It stands in front on the reader's left hand, looking at the big stone."""
    c = np.array([290.0, FL + 34, 640.0]); f = W.unit(np.array([-0.60, 0, -0.80])); s = np.cross(UP, f); w.part = "body of the rover"; w.plate(c + UP * 62, UP, f, (92, 44, 120), GOLD); w.plate(c + UP * 34, UP, f, (78, 9, 100), RUBY)
    w.part = "wing of the rover"
    for i in range(-2, 3):
        for j in range(-2, 3):
            if abs(i) + abs(j) > 3:
                continue
            w.plate(c + UP * (92 + 5 * abs(i)) + s * 47 * i + f * (44 * j - 14), UP, f, (44, 8, 41), JADE if (i + j) % 2 else W.BLUE)
    w.part = "wheel of the rover"
    for e in (-1, 1):
        for x in (-92, -6, 86):
            p = c + s * 82 * e + f * x - UP * 8; w.ring(p, s, 24, 30, 11, 11, W.BLUE); w.ring(p, s, 9, 32, 8, 7, RUBY); w.rod([p - s * 20 * e + UP * 4, p - s * 26 * e + UP * 30, c + s * 50 * e + UP * 52 + f * x * 0.4], 9, 9, 30, RUBY, normal=s)
    w.part = "neck with two eyes"; b = c + f * 62 + UP * 86; w.rod([b, b + UP * 60, b + UP * 124], 17, 17, 40, W.BLUE, normal=f); w.plate(b + UP * 142, UP, s, (30, 32, 88), GOLD)
    for e in (-1, 1):
        w.ring(b + UP * 142 + f * 22 + s * 26 * e, f, 13, 16, 8, 9, RUBY); w.plate(b + UP * 142 + f * 24 + s * 26 * e, f, UP, (11, 11, 11), JADE)
    w.part = "arm of the rover"; g = np.array([110.0, -130.0, 520.0]); m = c + f * 126 + UP * 116; w.rod([c + f * 66 + UP * 56, m], 15, 15, 40, RUBY, normal=s); w.rod([m, (m + g) / 2 + UP * 26, g + Z * 22], 13, 13, 44, RUBY, normal=s); w.ring(m, s, 13, 24, 9, 8, GOLD); w.ring(g + Z * 24, Z, 21, 26, 11, 9, GOLD)
    w.part = "aerial of the rover"; a = c - f * 48 + s * 50 + UP * 128; w.rod([a - UP * 32, a], 9, 9, 30, RUBY, normal=f); w.ring(a + UP * 16, W.unit(UP + s * 0.4), 25, 7, 26, 10, W.BLUE)


def plain(w):
    r = np.random.default_rng(76)
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 78.0 * i + 39 * (j % 2), 78.0 * j; R = math.hypot(x, z)
            if R > 880:
                continue
            w.part = "red ground"; h = 11 * math.sin(z / 62 + 0.5 * math.sin(x / 150)); w.plate(np.array([x, FL - 20 + h, z]), W.unit(UP - Z * 0.17 * math.cos(z / 62)), X, (75, 14, 73), RUBY if (i + 2 * j) % 3 else W.BLUE)
    w.part = "small round stone"
    for q in range(420):
        a = 2.399963 * q; R = 250 + 600 * math.sqrt((q + 0.5) / 420)
        if math.sin(a) > 0.6 and R > 850:
            continue
        k = 9 + 9 * ((q * 0.618) % 1); c = on_(a, FL + k * 0.7 + 6, R); w.plate(c, UP, on_(a, 0, 1), (k * 1.5, k * 1.4, k * 1.5), JADE); w.plate(c + UP * k * 0.75, UP, on_(a, 0, 1), (k * 0.9, k * 0.5, k * 0.9), JADE)
    w.part = "wheel track"
    for q in range(74):
        t = q / 73; a = 1.10 - 5.0 * t; R = 775 - 60 * math.sin(9 * t); p, e = on_(a, FL + 1, R), on_(a - 0.05, FL + 1, 775 - 60 * math.sin(9 * t + 0.12)); g = W.unit(e - p); s = np.cross(UP, g)
        for k in (-1, 1):
            w.plate(p + s * 46 * k, UP, s, (17, 9, 34), W.BLUE)
    w.part = "thin flat layer of rock"
    for q in range(40):
        a = 2.34 + 4.75 * q / 39; m = 3 + (q * 5) % 4
        if math.sin(a) > 0.72:
            continue
        for y in range(m):
            w.plate(on_(a, FL + 16 + 27 * y, 985 - 9 * ((q + y) % 3)), UP, on_(a + 1.57, 0, 1), (96, 22, 118), (GOLD, RUBY, W.BLUE)[(y + q // 6) % 3])


def everybody(w):
    r = np.random.default_rng(77); w.part = "heap of air bags"; c = np.array([-470.0, FL, 560.0])
    for x, y, z, R in ((-60, 34, 0, 58), (50, 36, 30, 62), (10, 30, -70, 54), (-20, 44, 84, 52), (0, 112, 10, 50)):
        for i in range(34):
            v = 1 - 2 * (i + 0.5) / 34; q = math.sqrt(1 - v * v); t = 2.399963 * i; d = np.array([q * math.cos(t), v, q * math.sin(t)]); p = c + np.array([x, y + 14, z]) + d * np.array([R, R * 0.8, R])
            if p[1] > FL:
                w.plate(p, d, W.unit(np.cross(d, UP) + 0.01 * X), (R * 0.56, 9, R * 0.56), W.BLUE if (i + x) % 6 else GOLD)
    w.part = "empty shell that it came in"; c = np.array([-300.0, FL, 730.0]); w.plate(c + UP * 12, UP, X, (96, 11, 96), GOLD)
    for q in range(3):
        a = 0.5 + math.tau * q / 3; o = on_(a, 0, 1); w.plate(c + o * 84 + UP * 30, W.unit(UP - o * 0.45), W.unit(o + UP * 0.45), (92, 10, 84), GOLD if q else JADE); w.plate(c + o * 84 + UP * 40, W.unit(UP - o * 0.45), W.unit(o + UP * 0.45), (60, 6, 52), JADE if q else W.BLUE)
    w.part = "parachute"; c = np.array([-640.0, FL + 20, 260.0])
    for q in range(14):
        a = math.tau * q / 14; w.plate(c + on_(a, 17 + 12 * math.sin(3 * a), 74), W.unit(UP + on_(a, 0, 0.5)), on_(a, -0.4, 1), (32, 7, 110), GOLD if q % 2 else W.BLUE)
    w.part = "whirl of dust"
    for a0, R0, H, k in ((0.36, 800, 900, 1.0), (2.80, 830, 640, 0.8)):
        b = on_(a0, FL + 10, R0)
        for q in range(int(110 * k)):
            t = q / (110 * k); h = H * t; a = 1.0 * q; rr = (30 + 70 * t ** 1.4) * k; p = b + UP * h + X * 34 * math.sin(3 * t) + on_(a, 0, rr)
            if np.linalg.norm(p) < 1120:
                w.plate(p, on_(a, 0.2, 1), on_(a + 1.57, 0.3, 1), (13 + 12 * t, 7, 28 + 40 * t), RUBY if q % 3 else GOLD)
    w.part = "small moon"
    for a, y, R in ((0.95, 640, 26), (2.35, 560, 17)):
        c = on_(a, y, 700)
        for i in range(24):
            v = 1 - 2 * (i + 0.5) / 24; q = math.sqrt(1 - v * v); t = 2.399963 * i; d = np.array([q * math.cos(t), v, q * math.sin(t)]); w.plate(c + d * np.array([R * 1.3, R, R]), d, W.unit(np.cross(d, UP) + 0.01 * X), (R * 0.7, 6, R * 0.7), W.BLUE)
    w.part = "small sun with a ring"; c = on_(2.62, 330, 960); o = W.unit(-c); s = W.unit(np.cross(UP, o)); u = np.cross(o, s)
    for i in range(24):
        t = math.sqrt((i + 0.5) / 24); b = 2.399963 * i; w.plate(c + (s * math.cos(b) + u * math.sin(b)) * 40 * t, o, u, (15, 9, 15), GOLD)
    w.ring(c, o, 84, 7, 9, 34, W.BLUE); w.part = "Earth"; w.plate(on_(2.30, 300, 1010), W.unit(-on_(2.30, 300, 1010)), UP, (13, 9, 13), JADE)
    w.part = "birthday candle"
    for q in range(14):
        c = np.array([-150.0 + 23 * q, FL, 880.0 - 1.2 * (q - 6.5) ** 2]); w.plate(c + UP * 26, Z, UP, (9, 9, 46), (W.BLUE, JADE, GOLD)[q % 3]); w.plate(c + UP * 58, Z, UP, (8, 8, 15), GOLD)


def build(w):
    blueberry(w)
    rover(w)
    everybody(w)
    plain(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "skin of the stone", "line round the stone", "ground place", "body of the rover", "wing of the rover", "wheel of the rover", "neck with two eyes", "arm of the rover", "aerial of the rover", "red ground", "small round stone", "wheel track", "thin flat layer of rock", "heap of air bags", "empty shell that it came in", "parachute", "whirl of dust", "small moon", "small sun with a ring", "Earth", "birthday candle")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Countdown", "membrane": "Planets", "cytoplasm": ("Grain", "streams"), "sky": "Launchpads"}
FLORA = [
    {"species": "Lithops", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.55},
    {"species": "Boojum", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "DesertRose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.54},
]
FAUNA = [
    {"species": "Tomopteris", "element": "Mass", "count": 3},
    {"species": "Caprella", "element": "Time", "count": 2},
    {"species": "Solifuge", "element": "Charge", "count": 3},
    {"species": "Zeus", "element": "Space", "count": 3},
]
HIVES = []
