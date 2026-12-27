"""A road of sand between a quarry and a town in Egypt, one hot morning about four thousand years ago."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "pouredwater"
SEED = 5300
NAME = "One Man Is Only There to Pour the Water"
DESCRIPTION = "He was a governor, and he wanted a statue of himself, and he wanted it as high as four men, and the stone for it was ten miles away. It weighed as much as eight elephants. So they put it on a sledge and tied it down with rope, with bits of leather under the rope so that it would not rub the corners. A hundred and seventy-two men pulled, in four rows. There was a man standing on its knee who clapped so that they would all pull together. There was a man burning something nice in front of its face. And there was one man standing on the front of the sledge with a jug, who was pouring water on the ground. It is all in a painting in the governor's tomb. For a very long time people who knew about these things said that it was some kind of a ceremony. Then in 2014 somebody got a tray of sand and a little sledge and a weight, and tried it. If the sand is dry it heaps up in front, and if it is too wet it is mud. But if it is just a bit wet then the grains hold on to each other, and it takes half as many men. He had been standing there the whole time, showing everybody. The core is his jug."
ORIGIN = {
    "maker": "somebody who had tried it both ways",
    "today": "if it will not move then find out what it is standing on",
    "needs": "a great round jug with painted bands on it and a neck and two handles, water that falls out of it in a long bent stream and goes dark on the sand, a huge stone king sitting on a sledge with long runners and ropes over him, a man clapping on his knee, four long ropes with rows of men who are all leaning the same way, a man pouring from a small jug at the front of the sledge, women with more jugs on a pole, soldiers with green branches, sand in ripples and a dark wet road through it, a heap of sand that has piled up in front of a second sledge which nobody could move, palm trees, a river with a reed boat, a man asleep in the shade of a block, and a painting on a wall that shows the whole thing",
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


def jug(w):
    """bands of plates round a ball, a neck, a lip and two handles"""
    w.part = "round jug"

    def skin(x, y, d):
        t = d[1] + 0.02 * math.sin(16 * math.atan2(d[2], d[0]))
        if 0.36 < t < 0.44 or -0.44 < t < -0.36:
            return RUBY
        if -0.30 < d[1] < 0.30:
            z = abs(((math.atan2(d[2], d[0]) / math.tau * 14) % 1) - 0.5) * 2 * 0.28
            return GOLD if d[1] + 0.14 < z else W.BLUE
        return W.BLUE
    coat(w, skin, 1700, 486, size=(40, 22, 40)); w.part = "neck of the jug"
    for q in range(4):
        w.ring(UP * (512 + 34 * q), UP, 150 - 6 * q, 32, 20, 26, W.BLUE if q % 2 else GOLD)
    w.part = "lip of the jug"; w.ring(UP * 654, UP, 168, 24, 40, 28, RUBY); w.part = "handle of the jug"
    for e in (-1, 1):
        w.rod([np.array([150.0 * e, 610, 0]), np.array([330.0 * e, 640, 0]), np.array([440.0 * e, 520, 0]), np.array([452.0 * e, 340, 0])], 46, 30, 62, JADE, normal=Z)
    w.part = "water out of the jug"
    P = [np.array([-90.0, 660, 130]), np.array([-140.0, 690, 260]), np.array([-190.0, 610, 420]), np.array([-225.0, 400, 520]), np.array([-250.0, 120, 585]), np.array([-265.0, -200, 625]), np.array([-270.0, FL + 20, 650])]
    for k in range(5):
        o = np.array([13.0 * (k - 2), 0, 9.0 * (k % 2)]); w.rod([p + o * (1 + 0.25 * i) for i, p in enumerate(P)], 11, 9, 58, JADE if k % 2 else W.BLUE, normal=X)
    r = np.random.default_rng(2)
    for i in range(46):
        a = 2.4 * i; d = 16 + 22 * math.sqrt(i); w.plate(P[-1] + on_(a, r.uniform(-8, 70) * math.exp(-i / 24), d), W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (13, 7, 18), JADE)


def statue(w, c, f, k, T, tied=True):
    f = W.unit(f); s = np.cross(UP, f); B = lambda x, y, z: c + (s * x + UP * y + f * z) * k; w.part = "sledge with long runners"
    for e in (-1, 1):
        w.rod([B(62 * e, 10, -170), B(62 * e, 10, 150), B(62 * e, 34, 206)], 20 * k, 20 * k, 62 * k, RUBY, normal=s)
    for q in range(6):
        w.plate(B(0, 28, -140 + 54 * q), UP, s, (26 * k, 14 * k, 150 * k), RUBY)
    w.part = "stone king on the sledge"
    for q in range(3):
        for e in (-1, 1):
            w.plate(B(31 * e, 62 + 56 * q, -56), f, UP, (59 * k, 108 * k, 53 * k), T)
    for e in (-1, 1):
        w.plate(B(30 * e, 74, 60), f, UP, (46 * k, 42 * k, 76 * k), T); w.plate(B(30 * e, 132, 38), UP, f, (48 * k, 36 * k, 82 * k), T); w.plate(B(30 * e, 50, 100), UP, f, (42 * k, 18 * k, 52 * k), T); w.rod([B(76 * e, 292, -34), B(82 * e, 220, -28), B(48 * e, 164, 34)], 26 * k, 26 * k, 44 * k, T, normal=s)
    for q in range(3):
        w.plate(B(0, 226 + 34 * q, -40), f, s, (32 * k, 56 * k, (96 + 18 * q) * k), T)
    w.plate(B(0, 344, -30), f, UP, (52 * k, 50 * k, 56 * k), T); w.part = "striped cloth on his head"
    for e in (-1, 1):
        for q in range(4):
            w.plate(B(42 * e, 372 - 27 * q, -34), W.unit(f + s * 0.5 * e), s, (24 * k, 24 * k, (32 + 7 * q) * k), RUBY if q % 2 else JADE)
    w.plate(B(0, 384, -32), UP, s, (58 * k, 26 * k, 84 * k), RUBY); w.part = "his beard"; w.plate(B(0, 304, 6), f, UP, (16 * k, 14 * k, 36 * k), JADE)
    if tied:
        w.part = "rope over him"
        for z, y in ((92, 176), (-20, 262)):
            for e in (-1, 1):
                w.rod([B(20 * e, y, z + 8), B(104 * e, y - 30, z - 10), B(92 * e, 30, z - 16)], 9 * k, 9 * k, 46 * k, GOLD, normal=f)


def pullers(w):
    c0 = np.array([330.0, FL + 6, 590.0]); f = W.unit(np.array([-1.0, 0, 0.18])); s = np.cross(UP, f); statue(w, c0, f, 1.0, GOLD); w.part = "man clapping on his knee"; b = c0 + (UP * 156 + f * 34 - s * 26); w.plate(b + UP * 26, f, UP, (24, 16, 48), RUBY); w.plate(b + UP * 60, f, UP, (17, 17, 18), JADE)
    for e in (-1, 1):
        w.plate(b + UP * 42 + f * 20 + s * 8 * e, W.unit(s + f * 0.4 * e), f, (8, 8, 34), RUBY)
    w.part = "man pouring water in front of the sledge"; b = c0 + (f * 218 + UP * 50); w.plate(b + UP * 24, f, UP, (22, 16, 50), JADE); w.plate(b + UP * 60, f, UP, (17, 17, 18), GOLD); w.plate(b + UP * 40 + f * 22, UP, f, (10, 10, 30), JADE); w.plate(b + UP * 40 + f * 44, W.unit(UP + f), s, (20, 22, 20), GOLD); w.part = "wet from the small jug"
    for q in range(4):
        w.plate(b + f * (58 + 3 * q) + UP * (26 - 20 * q), s, UP, (6, 6, 18), JADE)
    w.part = "man pulling"; r = np.random.default_rng(172)
    for e in range(4):
        z0 = -66 + 44 * e; P = [c0 + f * (190 + 60 * q) + s * z0 * (1 + 0.05 * q) + UP * 56 for q in range(11)]
        for i in range(10):
            p = P[i] * 1.0; p = p + f * 30
            if p[0] * p[0] + p[2] * p[2] > 880 ** 2:
                break
            w.part = "rope to pull on"; w.plate(p, s, f, (6, 6, 58), GOLD); w.part = "man pulling"; b = p - UP * 50 + s * 15; lean = W.unit(UP + f * 0.62); T = RUBY if (i + e) % 2 else JADE; w.plate(b + lean * 58, W.unit(f - UP * 0.62), lean, (20, 14, 42), T); w.plate(b + lean * 91, W.unit(f - UP * 0.62), lean, (15, 15, 17), GOLD if T == JADE else W.BLUE)
            for v in (-1, 1):
                w.plate(b + UP * 20 + f * (9 * v + 4), W.unit(np.cross(s, UP + f * 0.4 * v)), W.unit(UP + f * 0.42 * v), (9, 9, 38), T)


def desert(w):
    r = np.random.default_rng(2014); w.part = "dry sand in ripples"
    f = W.unit(np.array([-1.0, 0, 0.18])); s = np.cross(UP, f); c0 = np.array([330.0, FL, 590.0])
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 88.0 * i, 88.0 * j + 44 * (i % 2)
            if x * x + z * z > 890 ** 2:
                continue
            p = np.array([x, FL - 14, z]); v = p - c0; wet = abs(v @ s) < 100 and v @ f > 130; t = 0.03 * z + 0.006 * x; w.part = "wet road" if wet else "dry sand in ripples"; w.plate(p + UP * (0 if wet else 7 * math.sin(t)), UP if wet else W.unit(np.array([0, 1, -0.20 * math.cos(t)])), X, (87, 16, 87), JADE if wet else (GOLD if (i + 3 * j) % 7 == 0 else W.BLUE))
    w.part = "stuck sledge"; c = np.array([-520.0, FL + 6, -420.0]); g = W.unit(np.array([0.9, 0, 0.5])); statue(w, c, g, 0.86, W.BLUE, False); w.part = "sand heaped up in front"
    for q in range(26):
        a = r.uniform(-1.2, 1.2); d = r.uniform(0, 120); p = c + g * (196 + d * math.cos(a)) + np.cross(UP, g) * 96 * math.sin(a) + UP * (70 - 0.7 * d) * r.random(); w.plate(p, W.unit(UP + 0.7 * r.normal(size=3)), W.unit(r.normal(size=3)), (34, 13, 34), GOLD)


def others(w):
    ff = lambda p: W.unit(np.array([-p[0], 0, -p[2]])); w.part = "woman with jugs on a pole"
    for x, z in ((-440.0, 640.0), (-520.0, 540.0)):
        c = np.array([x, FL + 2, z]); man(w, c, -X, RUBY, 0.80, GOLD, ((0.2, 1.2), (0.2, 1.2)), W.BLUE); w.plate(c + UP * 122, UP, X, (8, 8, 140), GOLD)
        for e in (-1, 1):
            p = c + X * 62 * e + UP * 84; w.plate(p + UP * 20, X, UP, (4, 4, 34), W.BLUE); w.ring(p - UP * 12, UP, 14, 26, 8, 8, JADE)
    w.part = "soldier with a green branch"
    for i in range(7):
        a = 0.55 - 0.16 * i; c = on_(a, FL + 2, 770); man(w, c, ff(c), W.BLUE, 0.80, GOLD, ((0.3, 0.9), (0.1, 0.0)), RUBY); g = ff(c); h = np.cross(UP, g)
        for q in range(4):
            w.plate(c + g * 40 + UP * (120 + 22 * q) + h * 12 * (-1) ** q, g, W.unit(UP + h * 0.7 * (-1) ** q), (13, 5, 34), JADE)
    w.part = "palm tree"
    for a, R in ((-0.35, 880.0), (-0.75, 860.0), (3.4, 880.0), (3.75, 900.0), (2.75, 900.0)):
        b = on_(a, FL, R); P = [b + np.array([24 * math.sin(0.7 * q + a), 58.0 * q, 0]) for q in range(8)]; w.rod(P, 28, 26, 54, RUBY, normal=Z); t = P[-1]
        for q in range(9):
            g = math.tau * q / 9; w.rod([t + UP * 8, t + on_(g, 46, 76), t + on_(g, 8, 148)], 32, 9, 48, JADE, normal=UP)
    w.part = "river"
    for i in range(24):
        a = math.pi + 0.55 + (math.pi - 1.1) * i / 23
        for q in range(2):
            w.plate(on_(a, FL - 6 + 6 * math.sin(i + q), 860 + 84 * q), W.unit(UP + 0.12 * on_(a + 1.57, 0, 1) * math.cos(i)), on_(a + 1.5708, 0, 1), (80, 14, 100), W.BLUE if (i + q) % 3 else JADE)
    w.part = "reed boat"; c = on_(-1.35, FL + 26, 905); g = on_(-1.35 + 1.5708, 0, 1); w.rod([c - g * 120 + UP * 70, c - g * 66 + UP * 8, c + g * 66 + UP * 8, c + g * 120 + UP * 70], 44, 26, 56, GOLD, normal=UP); w.plate(c + UP * 92, on_(-1.35, 0, 1), UP, (10, 10, 150), RUBY); w.plate(c + UP * 110, on_(-1.35, 0, 1), UP, (84, 7, 100), W.BLUE)
    w.part = "block with some shade"; c = np.array([500.0, FL + 40, -60.0]); w.plate(c + X * 170, UP, Z, (90, 84, 130), W.BLUE); w.part = "man asleep in the shade"; p = c + X * 84 - UP * 24; w.plate(p, UP, Z, (32, 22, 62), RUBY); w.plate(p + Z * 48, UP, Z, (20, 19, 21), GOLD); w.plate(p - Z * 64, UP, Z, (24, 16, 60), W.BLUE)
    w.part = "wall with the painting on it"; c = np.array([-600.0, FL + 130, 380.0]); o = W.unit(np.array([0.80, 0, 0.60])); s = np.cross(UP, o)
    for q in range(3):
        for v in range(4):
            w.plate(c + s * (-126 + 84 * v) + UP * (-84 + 84 * q), o, s, (82, 24, 82), W.BLUE)
    w.part = "painting of the whole thing"; h = c + o * 17; w.plate(h + s * -96 + UP * 6, o, UP, (56, 8, 96), GOLD); w.plate(h + s * -96 + UP * 72, o, UP, (30, 8, 28), GOLD); w.plate(h + s * -80 - UP * 56, o, s, (12, 8, 130), RUBY)
    for q in range(4):
        w.plate(h + s * 62 + UP * (64 - 38 * q), o, s, (5, 7, 168), JADE)
        for v in range(6):
            w.plate(h + s * (-10 + 28 * v) + UP * (80 - 38 * q), o, W.unit(UP + s * 0.35), (9, 7, 24), RUBY)


def build(w):
    jug(w)
    pullers(w)
    others(w)
    desert(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "round jug", "neck of the jug", "lip of the jug", "handle of the jug", "water out of the jug", "sledge with long runners", "stone king on the sledge", "striped cloth on his head", "his beard", "rope over him", "man clapping on his knee", "man pouring water in front of the sledge", "wet from the small jug", "rope to pull on", "man pulling", "wet road", "dry sand in ripples", "sand heaped up in front", "woman with jugs on a pole", "soldier with a green branch", "palm tree", "river", "reed boat", "block with some shade", "man asleep in the shade", "wall with the painting on it", "painting of the whole thing")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Cranes", "membrane": "Glyphs", "cytoplasm": ("Decrees", "streams"), "sky": "Oasis"}
FLORA = [
    {"species": "Papyrus", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.55},
    {"species": "Palm", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Hoodia", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Cholla", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Egret", "element": "Mass", "count": 4},
    {"species": "Deathstalker", "element": "Time", "count": 4},
    {"species": "Scarab", "element": "Charge", "count": 2},
    {"species": "Jerboa", "element": "Space", "count": 4},
]
HIVES = []
