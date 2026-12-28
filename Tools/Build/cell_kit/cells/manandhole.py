"""The first ninety feet of an ordinary street, going down."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "manandhole"
SEED = 4021
NAME = "There Is a Man in a Hole Outside the Bank"
DESCRIPTION = "You walk on it every day. You have got no idea. He has only come about the water. He has got a map, and it is wrong. There is the gas, and there is the telephone, and there is a wire that nobody will own up to, and under that there is a river. It is a real one, and it used to have ducks. Somebody put a brick lid on it and built a bank. Then there is a train, and all the people on the train are reading. Under the train there is a Roman, or at least there is his lunch. Then there are the legs of the bank, which go down a very long way, because it is standing on mud, and nobody has ever mentioned it to the people in the bank. The core is what they all stopped at. It is a stone. It is far too big to move. Every single one of them had a good look at it, and scratched his head, and went round."
ORIGIN = {
    "maker": "a street, a man in a hole, and a map that is wrong",
    "today": "if you dig a small hole then you had better have a chair",
    "needs": "everything there is underneath a street, one ring under another, with buses and lamp posts and feet on the top, a man standing in a hole with a map, tangled wires, pipes, a brick tunnel with a river and one duck in it, a train full of people reading, a Roman jar and a shoe, long concrete legs going down into the mud, roots, worms, a mole, and one very big stone in the middle",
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


STREET = 640.0


def on(a, r, y):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def street(w):
    """You walk on it every day."""
    w.part = "road"
    for r in range(3, 11):
        n = int(math.tau * r * 88 / 100)
        for k in range(n):
            a = math.tau * (k + 0.5 * (r % 2)) / n
            c = on(a, r * 88, STREET)
            if np.linalg.norm(c) < 1105 and math.hypot(c[0] + 430, c[2] - 330) > 105:
                w.plate(c, UP, on(a, 1, 0), (94, 22, 82), GOLD if r == 6 and k % 3 == 0 else W.BLUE)
    for i, (a, t) in enumerate(((0.35, RUBY), (3.35, RUBY), (4.6, JADE))):
        w.part = "bus"
        c = on(a, 560, STREET + 14)
        d = np.cross(UP, on(a, 1, 0))
        o = on(a, 1, 0)
        if i < 2:
            for q in range(5):
                for h in range(2):
                    for e in (-1, 1):
                        w.plate(c + d * (q - 2) * 54 + UP * (52 + 78 * h) + o * 46 * e, o, UP, (49, 13, 70), t if h == 0 or q % 2 else GOLD)
            for e in (-1, 1):
                w.plate(c + d * 140 * e + UP * 90, d, UP, (90, 13, 150), t)
            w.plate(c + UP * 172, UP, d, (100, 13, 280), t)
        else:
            w.plate(c + UP * 40, UP, d, (84, 40, 170), t)
            w.plate(c + UP * 78, UP, d, (72, 32, 90), GOLD)
        for q in (-1, 1):
            for e in (-1, 1):
                w.ring(c + d * 84 * q + o * 62 * e + UP * 14, o, 18, 18, 14, 8, W.BLUE)
    for i in range(9):
        a = 0.7 + 0.71 * i
        c = on(a, 730, STREET + 12)
        if i % 3 == 0:
            w.part = "lamp"
            w.rod([c, c + UP * 170, c + UP * 214 - on(a, 60, 0)], 15, 15, 58, GOLD, normal=np.cross(UP, on(a, 1, 0)))
        else:
            person(w, c, UP, np.cross(UP, on(a, 1, 0)) * (1 if i % 2 else -1), (JADE, RUBY, GOLD)[i % 3], k=1.3)


def digger(w):
    """He has only come about the water."""
    c = np.array([-430.0, 0.0, 330.0])
    w.part = "hole"
    for j in range(3):
        w.ring(np.array([c[0], STREET - 26 - 66 * j, c[2]]), UP, 122, 62, 14, 14, RUBY if j == 0 else W.BLUE)
    person(w, np.array([c[0], STREET - 215, c[2]]), UP, W.unit(np.array([0.1, 0, 1.0])), JADE, k=2.3, arms=((0.95, 0.4), (0.95, 0.4)))
    p, f, u, s = loose(np.array([c[0], STREET - 215, c[2]]), UP, W.unit(np.array([0.1, 0, 1.0])))
    w.part = "map"
    for q in range(4):
        w.plate(p(108, 178) + s * (q - 1.5) * 42, W.unit(-f + s * 0.35 * (1 if q % 2 else -1) + u * 0.3), u, (40, 9, 104), GOLD if q % 2 else RUBY)
    w.part = "hat"
    w.ring(p(4, 216), u, 27, 16, 13, 11, GOLD)
    w.ring(p(4, 230), u, 14, 14, 26, 7, GOLD, face="axis")
    w.part = "tent"
    for e in (-1, 1):
        for q in range(3):
            w.rod([np.array([c[0] + 150 * e, STREET + 26 + 40 * q, c[2] - 80]), np.array([c[0] + 150 * e, STREET + 26 + 40 * q, c[2] + 80])], 26, 12, 50, RUBY if q % 2 else W.BLUE, normal=X)


def wires(w):
    """There is a wire that nobody will own up to."""
    w.part = "wire"
    for i in range(11):
        t = (JADE, GOLD, RUBY, JADE, RUBY)[i % 5]
        y = 395 + 9.0 * i
        pts = []
        lo = 0.9 * i
        for q in np.linspace(0, 1, 46):
            a = lo + 3.9 * q
            pts.append(on(a, 905 + 45 * math.sin(5 * a + i), y + 32 * math.sin(3.2 * a + 1.7 * i)))
        w.rod([q for q in pts if q[2] < 800], 15, 15, 58, t, normal=lambda q: W.unit(q * np.array([1, 0.01, 1])))
    w.part = "gas"
    for y, r, big, t in ((300.0, 880, 44, GOLD),):
        for k in range(44):
            a = math.tau * k / 44
            if on(a, 1, 0) @ Z > 0.86:
                continue
            d = np.cross(UP, on(a, 1, 0))
            w.ring(on(a, r, y), d, big if k % 6 else big + 13, 112 if k % 6 else 40, 13, 9, t if k % 6 else RUBY)


def river(w):
    """It used to have ducks."""
    y0 = 70.0
    for k in range(46):
        a = math.tau * k / 46
        o = on(a, 1, 0)
        d = np.cross(UP, o)
        c = o * 885 + UP * y0
        front = o @ Z > 0.84
        if front:
            continue
        w.part = "brick"
        for q in range(12):                                          # cut open on the side that you see it from
            g = math.tau * q / 12
            v = o * math.cos(g) + UP * math.sin(g)
            if math.cos(g) < -0.45 and math.sin(g) > -0.45:
                continue
            w.plate(c + v * 122, v, d, (58, 24, 113), RUBY if (q + k) % 2 else GOLD)
        w.part = "river"
        w.plate(c - UP * (52 + 7 * math.sin(1.7 * k)), W.unit(UP + d * 0.15 * math.cos(1.7 * k)), d, (150, 16, 108), JADE)
    w.part = "duck"
    a = -0.92
    o, d = on(a, 1, 0), np.cross(UP, on(a, 1, 0))
    c = o * 850 + UP * (y0 - 14)
    w.rod([c - d * 52 + UP * 14, c - d * 14, c + d * 26], 52, 36, 34, GOLD, normal=UP, taper=lambda t: 0.6 + 0.6 * t)
    ball(w, c + d * 44 + UP * 44, 21, UP, GOLD, 18, 9)
    w.plate(c + d * 74 + UP * 40, UP, d, (18, 9, 26), RUBY)


def train(w):
    """All the people on the train are reading."""
    y0 = -270.0
    for i in range(20):
        a = 2.02 + 0.262 * i
        o = on(a, 1, 0)
        if o @ Z > 0.88:
            continue
        d = np.cross(UP, o)
        c = o * 850 + UP * y0
        w.part = "carriage"
        t = RUBY if (i // 5) % 2 == 0 else JADE
        w.plate(c + UP * 104, UP, d, (150, 18, 208), t)
        w.plate(c - UP * 92, UP, d, (150, 22, 208), t)
        w.plate(c - o * 78 - UP * 58, o, d, (52, 14, 208), t)
        w.plate(c + o * 78, o, d, (178, 14, 208), W.BLUE)
        for e in (-1, 1):
            w.plate(c - o * 78 + d * 96 * e + UP * 30, o, UP, (20, 14, 118), t)
        w.part = "reader"
        for e in (-1, 1):
            q = c + d * 48 * e - UP * 38 + o * 10
            tt = (GOLD, JADE, RUBY)[(i * 2 + (e > 0)) % 3]
            if tt == t:
                tt = GOLD
            limb(w, [q - UP * 26, q + UP * 24], 19, tt, 24)
            ball(w, q + UP * 48, 15, UP, tt, 16, 7)
            w.plate(q - o * 48 + UP * 20, W.unit(-o - UP * 0.4), UP, (46, 8, 36), W.BLUE)
        w.part = "tube"
        if i % 2:
            for q in range(14):
                g = -1.9 + 3.8 * q / 13
                v = o * math.cos(g) + UP * math.sin(g)
                w.plate(c + v * 176, v, d, (44, 22, 60), GOLD)


def deep(w):
    """Under the train there is a Roman, or at least there is his lunch."""
    w.part = "pile"
    for k in range(9):
        a = math.tau * (k + 0.25) / 9
        o = on(a, 1, 0)
        if o @ Z > 0.80:
            continue
        for q in range(8):
            y = -330 - 74 * q
            r = min(660.0, math.sqrt(max(1.0, 1085.0 ** 2 - y * y)))
            if math.hypot(r, y) > 560:
                w.ring(o * r + UP * y, UP, 34, 69, 18, 8, W.BLUE if q % 4 else GOLD)
    w.part = "jar"
    for x, y, z, k, t, tip in ((-500.0, -590.0, 460.0, 1.5, GOLD, 0.5), (640.0, -620.0, 250.0, 1.2, RUBY, -0.9), (-330.0, -800.0, -300.0, 1.2, JADE, 0.7)):
        u = W.unit(UP + X * tip)
        c = np.array([x, y, z])
        for h, big in ((-62, 12), (-40, 27), (-14, 41), (13, 43), (38, 30), (60, 15), (80, 19)):
            w.ring(c + u * h * k, u, big * k, 25 * k, 11, 11, t)
        s = W.unit(np.cross(u, Z))
        for e in (-1, 1):
            w.rod([c + u * 76 * k + s * 22 * e * k, c + u * 66 * k + s * 50 * e * k, c + u * 32 * k + s * 44 * e * k], 11, 11, 26, t, normal=Z)
    w.part = "worm"
    r = np.random.default_rng(8)
    for i in range(12):
        d = W.unit(np.array([math.cos(2.4 * i), r.uniform(-1.3, -0.35), math.sin(2.4 * i)]))
        if d @ Z > 0.74:
            continue
        s = W.unit(np.cross(d, UP))
        v = np.cross(s, d)
        w.rod([d * 1040 + s * (q * 24 - 100) + v * 26 * math.sin(1.1 * q + i) for q in range(9)], 23, 21, 29, RUBY if i % 2 else JADE, normal=d)
    w.part = "mole"
    c = np.array([500.0, -560.0, 520.0])
    f = W.unit(np.array([-0.7, 0.1, 0.5]))
    s = np.cross(UP, f)
    w.rod([c - f * 70, c - f * 24, c + f * 26, c + f * 62], 78, 62, 46, W.BLUE, normal=UP, taper=lambda t: 1.05 - 0.45 * t)
    w.rod([c + f * 66, c + f * 98], 24, 22, 32, RUBY, normal=UP)
    for e in (-1, 1):
        w.plate(c + f * 34 + s * 56 * e, UP, f, (46, 13, 36), GOLD)
        for q in range(4):
            w.rod([c + f * (50 - 11 * q) + s * 78 * e, c + f * (58 - 13 * q) + s * 104 * e], 9, 9, 26, GOLD, normal=UP)


def stone(w):
    """It is far too big to move."""
    s = np.cross(UP, FACE)
    r = np.random.default_rng(31)
    w.part = "stone"
    for d in W.fibonacci(230):
        n = W.unit(d + r.normal(0, 0.10, 3))
        w.plate(d * 492, n, W.unit(np.cross(n, r.normal(0, 1, 3))), (108, 34, 108), W.BLUE)
    w.part = "band"
    for j in range(4):
        n = W.unit(UP + X * 0.55 + Z * 0.15)
        off = -0.62 + 0.42 * j
        w.ring(n * 516 * math.sin(off), n, 516 * math.cos(off), 34, 22, 40, (GOLD, RUBY, JADE, GOLD)[j])
    w.part = "scratch"                                               # everybody who had a good look at it
    for i in range(7):
        p, o = spot(FACE, -0.48 + 0.16 * i, 0.16 * math.sin(2 * i) - 0.05, 530)
        w.rod([p - UP * 38, p + UP * 38], 14, 16, 72, JADE if i % 5 != 4 else RUBY, normal=o)


def build(w):
    stone(w)
    street(w)
    digger(w)
    wires(w)
    river(w)
    train(w)
    deep(w)
    w.part = "earth"
    skin(w, lambda d: W.BLUE, count=2100, size=(84, 20, 92), rough=0.13, base=1146)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "scratch", "band", "stone", "map", "hat", "duck", "river", "reader", "carriage", "tube", "bus", "lamp", "wire", "gas", "brick", "jar", "worm", "mole", "pile")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Basalt", "membrane": "Casements", "cytoplasm": ("Kerbside", "clumps"), "sky": "Downtown"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "StarMole", "element": "Charge", "count": 3},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
