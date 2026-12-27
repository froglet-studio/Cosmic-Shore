"""A dry place in Arizona, in the summer of 1971, with a bridge in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "onestoneleft"
SEED = 5197
NAME = "There Was One Stone Left Over"
DESCRIPTION = "The bridge was in London and it was sinking. It had been going down by about an inch every eight years, for a hundred and thirty years, and it was going down more on one side. So the city thought that they would sell it. People said, who is going to buy that. A man in America bought it. He had a new town, out in the desert, by a lake, and nobody was coming to it. They took the bridge down, and they painted a number on every stone, first the arch, and then the row, and then which one along, and there were ten thousand of them, and they went by ship, and then by lorry. And they put it all together again on the sand. There was not any water. It was a bridge over nothing. It is much easier to build a bridge over nothing. When it was done then they dug a river to go under it. People say that he thought he was getting the other one, with the towers. He always said that he did not. He said that he had counted. Anyway, it is there now, with the lamps, and people come, and in the evening the bats come out from the inside, because it is hollow. The core is a parcel. It came last. It is the right paper, and it has the right stamps, and there is a number on it. They have looked, and there is not a gap anywhere. They have put it under the middle arch for now."
ORIGIN = {
    "maker": "a man who had a town and nobody in it",
    "today": "if there is no river under the bridge then dig one",
    "needs": "a long old stone bridge with wide arches going right across a desert with no water under it, a big number on every so many stones, iron lamps on the top all lit, a red bus with two floors crossing over, a taxi, a policeman with a tall hat who has come with it, tall cactuses with their arms up, red flat hills a long way off, sand with ripples in it, a digger that has started on the river, men with plans who are counting again, a queue with umbrellas, a lizard, a cow's skull, and under the middle arch one enormous round parcel in brown paper, tied up with string, with a label and too many stamps",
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
FACE = Z


def parcel(w):
    """They have looked, and there is not a gap anywhere."""
    w.part = "brown paper"
    coat(w, lambda x, y, d: GOLD if (math.floor(5 * x + 0.7 * math.sin(3 * y)) + math.floor(3 * y)) % 7 else W.BLUE, 2300, 488)
    w.part = "string"
    for ax in (W.unit(X + Z * 0.05), W.unit(UP + Z * 0.06 + X * 0.05), W.unit(X * 0.72 - Z * 0.72)):
        w.ring(ax * 0, ax, 532, 84, 24, 46, RUBY)
    w.part = "bow"
    c, n = spot(FACE, 0.02, 0.03, 566); ball(w, c, 40, n, RUBY, 28, 26)
    for e in (-1, 1):
        for q, (h, L) in enumerate(((0.55, 190), (-0.75, 170))):
            v = W.unit(X * e + UP * h); s = np.cross(n, v)
            if q == 0:
                pts = [c + n * 20 + v * L * 0.5 * (1 - math.cos(g)) + s * 50 * math.sin(g) for g in np.linspace(0.25, math.tau - 0.25, 13)]; w.rod(pts, 30, 24, 42, RUBY, normal=n)
            else:
                w.rod([c + n * (12 - 26 * t) + v * (40 + L * t) + s * 14 * math.sin(5 * t) for t in np.linspace(0, 1, 6)], 28, 24, 42, RUBY, normal=n)
    w.part = "label with a number"
    c0 = W.unit(np.array([-0.40, -0.36, 0.84])); s = W.unit(np.cross(UP, c0)); u = np.cross(c0, s); c = c0 * 572
    for i in range(6):
        for j in range(4):
            w.plate(c + s * 47 * (i - 2.5) + u * 45 * (j - 1.5), c0, u, (45, 12, 43), W.BLUE)
    for q, D in enumerate((("111", "001", "010", "010"), ("0", "0", "1", "0"), ("111", "100", "011", "111"), ("010", "110", "010", "111"))):
        x0 = (-104, -52, -26, 52)[q]
        for j, row in enumerate(D):
            for i, ch in enumerate(row):
                if ch == "1":
                    w.plate(c + s * (x0 + 21 * i) + u * (42 - 27 * j) + c0 * 13, c0, u, (20, 10, 26), RUBY)
    w.part = "stamp"
    for q, (x, y) in enumerate(((0.40, 0.42), (0.60, 0.30), (0.42, 0.18), (0.62, 0.06))):
        p, n = spot(FACE, x, y, 540); s = W.unit(np.cross(UP, n)); u = np.cross(n, s); w.plate(p, n, u, (88, 14, 104), JADE); w.plate(p + n * 12, n, u, (54, 8, 66), (W.BLUE, GOLD)[q % 2]); w.plate(p + n * 19 + u * 8, n, u, (22, 6, 30), RUBY)


def bridge(w):
    cx = (-700.0, 0.0, 700.0); half = (128.0, 548.0, 128.0)
    top = 690.0
    w.part = "arch"
    for zz in (-110.0, -38.0, 38.0, 110.0):
        for i in range(38):
            g = math.pi * (i + 0.5) / 38; R = 596; p = np.array([R * math.cos(g), R * 1.02 * math.sin(g) * 1.0, zz]); o = W.unit(np.array([math.cos(g), math.sin(g), 0]))
            if abs(p[1]) < 700:
                w.plate(p, o, Z, (math.pi * R / 38 * 0.94, 60, 68), W.BLUE)
    w.part = "pier"
    for e in (-1, 1):
        for j in range(8):
            for i in range(2):
                for zz in (-74.0, 74.0):
                    w.plate(np.array([e * (606 + 82 * i), FL + 44 + 86 * j, zz]), Z, UP, (80, 142, 83), W.BLUE)
    w.part = "stone with a number on it"
    for j in range(8):
        for i in range(-13, 14):
            x = 76.0 * i + 38 * (j % 2); y = 40.0 + 84 * j
            if x * x + y * y < 660 ** 2 or math.hypot(abs(x) + 38, y + 44) > 1090:
                continue
            for zz in (-128.0, 128.0):
                w.plate(np.array([x, y, zz]), Z, UP, (73, 40, 81), W.BLUE)
            if (i * 3 + j * 5) % 4 == 0:
                for q in range(3):
                    for v in range(3):
                        if (i * 7 + j * 3 + q * 5 + v * 2) % 3:
                            w.plate(np.array([x + 17 * (q - 1), y + 19 * (v - 1), 153.0]), Z, UP, (15, 9, 17), RUBY)
    w.part = "top of the bridge"
    for i in range(-9, 10):
        x = 84.0 * i; y = 748.0
        if math.hypot(abs(x) + 42, y + 10) < 1130:
            for zz in (-90, 0, 90):
                w.plate(np.array([x, y, zz]), UP, X, (88, 18, 81), W.BLUE)
            for zz in (-142, 142):
                w.plate(np.array([x, y + 28, zz]), Z, X, (56, 16, 78), W.BLUE)
    w.part = "lamp"
    for x in (-560.0, -280.0, 280.0, 560.0):
        c = np.array([x, 806.0, 142.0]); w.rod([c, c + UP * 104], 17, 17, 50, JADE, normal=Z); w.rod([c + UP * 76 - X * 42, c + UP * 76 + X * 42], 12, 12, 40, JADE, normal=Z)
        for d in (-42, 0, 42):
            ball(w, c + X * d + UP * (104 if d else 134) , 17, UP, GOLD, 12, 8)
    w.part = "red bus"
    c = np.array([40.0, 822.0, 66.0])
    for i in range(5):
        for j in range(4):
            for zz in (-1, 1):
                w.plate(c + X * 46 * (i - 2) + UP * (24 + 40 * j) + Z * 42 * zz, Z, UP, (44, 12, 38), (RUBY if j in (0, 2) else W.BLUE))
        w.plate(c + X * 46 * (i - 2) + UP * 170, UP, X, (92, 12, 44), RUBY)
    for e in (-1, 1):
        for j in range(4):
            w.plate(c + X * 118 * e + UP * (24 + 40 * j), X, UP, (72, 12, 38), RUBY if j in (0, 2) else W.BLUE)
    for x in (-66, 66):
        w.ring(c + X * x + Z * 52, Z, 17, 14, 14, 9, W.BLUE)


def cactus(w, c, k, t, turn):
    s = on_(turn, 0, 1)
    for i in range(8):
        g = math.tau * i / 8; o = s * math.cos(g) + np.cross(UP, s) * math.sin(g)
        for j in range(5):
            w.plate(c + o * 40 * k + UP * (44 + 82 * j) * k, o, UP, (27 * k, 17 * k, 79 * k), t if i % 2 else W.BLUE)
    ball(w, c + UP * 420 * k, 40 * k, UP, t, 25 * k, 11 * k, skip=lambda o: o[1] < 0.1)
    for e, y0, y1 in ((-1, 170, 330), (1, 230, 400)):
        w.rod([c + s * e * 54 * k + UP * y0 * k, c + s * e * 116 * k + UP * (y0 + 6) * k, c + s * e * 142 * k + UP * (y0 + 50) * k, c + s * e * 142 * k + UP * y1 * k], 46 * k, 46 * k, 54 * k, t, normal=np.cross(UP, s))


def desert(w):
    w.part = "sand with ripples"
    for R in range(80, 900, 80):
        m = int(math.tau * R / 96)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 80) % 2)) / m; p = on_(a, 0, R); y = FL - 18 + 14 * math.sin(p[0] * 0.012 + 1.8 * math.sin(p[2] * 0.006))
            if math.hypot(R + 42, y - 12) < 1140:
                w.plate(np.array([p[0], y, p[2]]), W.unit(UP + X * -0.16 * math.cos(p[0] * 0.012)), on_(a, 0, 1), (88, 11, 75), W.BLUE)
    w.part = "cactus"
    for x, z, k, a in ((-640, 520, 1.0, 0.2), (690, 440, 1.1, -0.3), (-780, -330, 1.0, 0.7), (800, -260, 0.9, 2.2), (380, -720, 1.1, 0.0), (-330, -760, 0.95, 0.4)):
        cactus(w, np.array([float(x), FL, float(z)]), k, JADE, a)
    w.part = "flat red hill"
    for q in range(15):
        a = 0.55 - q * (math.pi + 1.10) / 14
        if abs(math.sin(a)) < 0.30:
            continue
        h = 3 + (q * 5) % 4
        for j in range(h):
            y = FL + 40 + 80 * j; R = min(1000, math.sqrt(1115 ** 2 - (abs(y) + 50) ** 2) - 20); n = 3 if j < h - 1 else 2
            for i in range(n):
                w.plate(on_(a + (i - (n - 1) / 2) * 0.070, y, R), -on_(a, 0, 1), UP, (66, 18, 76), RUBY if j % 2 or j == h - 1 else GOLD)
    w.part = "man who is counting again"
    for x, z, a, t in ((330, 740, 2.2, RUBY), (450, 660, 2.6, GOLD)):
        p, f, u, s = man(w, np.array([float(x), FL, float(z)]), W.unit(on_(a, 0, 1)), t, 0.8, W.BLUE, ((0.7, 1.4), (0.9, 0.5)), W.BLUE); w.ring(p(0, 384, 0), u, 42, 22, 14, 9, GOLD if t == RUBY else RUBY); w.plate(p(0, 398, 0), u, f, (64, 10, 64), GOLD if t == RUBY else RUBY); w.plate(p(0, 220, 116), W.unit(u + f * 0.3), s, (76, 7, 118), W.BLUE)
    w.part = "policeman who came with it"
    p, f, u, s = man(w, np.array([-360.0, FL, 760.0]), W.unit(Z + X * 0.3), JADE, 0.95, GOLD, ((0.2, 0.2), (1.3, 1.6)), JADE)
    for j in range(4):
        w.ring(p(0, 372 + 22 * j, 0), u, (46, 40, 34, 22)[j], 21, 14, (11, 10, 9, 7)[j], JADE)
    w.plate(p(0, 398, 46), f, u, (20, 8, 24), GOLD)
    w.part = "digger"
    c = np.array([-160.0, FL, -640.0]); f = X
    for e in (-1, 1):
        for i in range(12):
            g = math.tau * i / 12; w.plate(c + np.array([100 * math.cos(g), 34 + 30 * math.sin(g), 58.0 * e]), W.unit(np.array([math.cos(g) * 0.5, math.sin(g), 0])), Z, (46, 12, 34), W.BLUE)
    for i in range(3):
        for j in range(3):
            w.plate(c + np.array([56.0 * (i - 1), 92 + 48 * j, 0]), Z, UP, (54, 88, 46), GOLD if j < 1 or i else JADE)
    w.rod([c + np.array([70, 130, 0]), c + np.array([230, 300, 0]), c + np.array([380, 190, 0]), c + np.array([390, 60, 0])], 34, 34, 74, GOLD, normal=Z)
    for i in range(3):
        w.plate(c + np.array([360 + 34 * i, 28 + 8 * abs(i - 1), 0]), UP, Z, (32, 18, 100), RUBY)


def build(w):
    parcel(w)
    bridge(w)
    desert(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "brown paper", "string", "bow", "label with a number", "stamp", "arch", "pier", "stone with a number on it", "top of the bridge", "lamp", "red bus", "sand with ripples", "cactus", "flat red hill", "man who is counting again", "policeman who came with it", "digger")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Arches", "cytoplasm": ("Nohurry", "rays"), "sky": "Longbridge"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Camel", "element": "Mass", "count": 4},
    {"species": "Longhorn", "element": "Time", "count": 4},
    {"species": "Swallow", "element": "Charge", "count": 4},
    {"species": "Lacewing", "element": "Space", "count": 4},
]
HIVES = []
