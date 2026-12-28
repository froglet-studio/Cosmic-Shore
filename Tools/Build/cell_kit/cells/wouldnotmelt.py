"""A meat store five floors under a market in London, in the winter of 1942, and the door says keep out."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "wouldnotmelt"
SEED = 5159
NAME = "It Would Not Melt in the Bath"
DESCRIPTION = "There was not enough steel to go round. So a man called Pyke, who did not believe in socks, wrote a very long letter from his bed, and he said that they should make a ship out of ice. It would be half a mile long. You could land an aeroplane on it. If somebody made a hole in it then you could just fill it up with water and wait. They said that ice cracks. He said, put some sawdust in. And they did, and you could not break it. You could not break it with a hammer, and it would hardly melt. They had to have somewhere cold to try it, so they took this place, and they hung up a lot of frozen beef in a row at the front, so that nobody would see. They were all in there in electric trousers. A lord took a piece round to the prime minister, who was in the bath, and dropped it in at the other end, and they both looked at it for quite a long time. Then he took a piece to show to some generals, and he shot at it, to show them. It bounced. It went through a trouser leg and into the wall. They built a small one on a lake in Canada, and it was still there at the end of the summer. By then there was enough steel. The core is the lump that he shot at. You can see where it did not go in."
ORIGIN = {
    "maker": "a man who wrote a very long letter in bed",
    "today": "if it cracks then put some sawdust in",
    "needs": "a cold round brick cellar with a curtain of frozen sides of beef on hooks and rails all round it, a gap in the curtain, frost along the pipes and long icicles, men in thick electric suits with wires going to the wall, a saw and heaps of sawdust, slabs being stacked up on trays, a model of an enormous flat ship with tiny aeroplanes on it, a prime minister in a bath with a cigar and a duck, a lord with a smoking pistol, a general looking at the hole in his trousers, a cat in a jumper, and in the middle a huge glittering many-sided lump of ice with an axe stuck in the top and a dent that has cracks going out from it like a star",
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


def lump(w):
    """You can see where it did not go in."""
    r = np.random.default_rng(12); fac = np.array(list(W.fibonacci(46))) + r.normal(0, 0.09, (46, 3)); fac /= np.linalg.norm(fac, axis=1)[:, None]
    hit, hn = spot(FACE, -0.16, 0.06, 500)
    w.part = "lump of ice"
    for i, d in enumerate(W.fibonacci(1500)):
        q = np.sort(fac @ d)[::-1]; f = fac[int(np.argmax(fac @ d))]; e = q[0] - q[1]; R = min(596, 512 / max(0.80, float(f @ d))) ; near = W.unit(hit) @ d
        if near > 0.972:
            continue
        w.plate(d * R, f, np.cross(f, UP) if abs(f[1]) < 0.9 else X, (44, 20, 50), JADE if e < 0.026 else W.BLUE)
    w.part = "sawdust in it"
    for i, d in enumerate(W.fibonacci(230)):
        q = fac @ d; f = fac[int(np.argmax(q))]; R = min(596, 512 / max(0.80, float(f @ d))) + 17
        if W.unit(hit) @ d < 0.93 and np.sort(q)[-1] - np.sort(q)[-2] > 0.03:
            a = np.cross(f, W.unit(r.normal(0, 1, 3))); w.plate(d * R, f, a, (11, 11, 30), GOLD)
    w.part = "where it did not go in"
    d = W.unit(hit); s, v = W.tangent_pair(d)
    for R, h, t in ((104, 548, RUBY), (72, 524, RUBY), (42, 502, GOLD), (15, 490, GOLD)):
        w.ring(d * h, d, R, 32, 20, max(6, int(R / 4.6)), t)
    w.part = "crack"
    for k in range(9):
        g = math.tau * k / 9 + 0.2; P = []
        for q in range(7):
            b = 0.25 + (0.075 + 0.02 * (k % 3)) * q; gg = g + 0.10 * (-1) ** q; dd = W.unit(d * math.cos(b) + (s * math.cos(gg) + v * math.sin(gg)) * math.sin(b)); f = fac[int(np.argmax(fac @ dd))]; P.append(dd * (min(596, 512 / max(0.80, float(f @ dd))) + 25))
        w.rod(P, 17, 13, 40, RUBY, normal=lambda p: W.unit(p), taper=lambda t: 1.3 - 0.8 * t)
    w.part = "axe"
    c = np.array([150.0, 600.0, 90.0]); h = W.unit(np.array([0.75, 0.62, 0.15])); w.rod([c, c + h * 330], 36, 28, 46, GOLD, normal=Z)
    for j in range(4):
        w.plate(c + h * 60 + np.cross(Z, h) * (-46 + 0) * -1 * (j - 1.0) * 0.72, Z, np.cross(Z, h), (62 + 16 * j, 30, 31), RUBY)


def store(w):
    n = 46
    for j in range(13):
        y = -640 + 100 * j; R = min(1040, math.sqrt(1112 ** 2 - (abs(y) + 50) ** 2) - 12)
        for k in range(n):
            a = math.tau * (k + 0.5 * (j % 2)) / n
            if math.sin(a) < 0.74:
                w.part = "cold brick"; w.plate(on_(a, y, R), on_(a, 0, 1), UP, (math.tau * R / n * 0.95, 15, 95), W.BLUE)
    w.part = "rail"
    for y, R in ((470, 870),):
        for k in range(48):
            a = math.tau * k / 48
            if math.sin(a) < 0.70:
                w.plate(on_(a, y, R), UP, on_(a + math.pi / 2, 0, 1), (24, 30, 108), GOLD)
    for k in range(27):
        a = math.pi / 2 + 0.72 + (math.tau - 1.44) * k / 26; o = on_(a, 0, 1); t = on_(a + math.pi / 2, 0, 1); R = 870
        w.part = "hook"; w.rod([on_(a, 446, R), on_(a, 400, R), on_(a, 372, R - 18), on_(a, 384, R - 38)], 15, 15, 24, GOLD, normal=t)
        w.part = "side of beef"
        L = 520
        for j in range(8):
            u = j / 7; y = 350 - L * u; wd = 74 * (0.62 + 0.75 * math.sin(math.pi * (0.15 + 0.72 * u)) ** 1.2) * (0.72 if 0.36 < u < 0.5 else 1); w.plate(on_(a, y, R), o, UP, (wd * 1.55, 21, 62), RUBY); 
            if j % 2 == 0 or j > 4:
                w.plate(on_(a, y, R - 18), o, t, (13, 11, wd * 1.15), W.BLUE)
        w.rod([on_(a, 350 - L - 40, R), on_(a, 350 - L - 130, R - 8)], 34, 32, 44, RUBY, normal=o)
        if k % 3 == 0:
            w.part = "icicle"
            for e in (-1, 1):
                w.rod([on_(a, 452, R) + t * 50 * e, on_(a, 452 - 60 - 40 * ((k + e) % 3), R) + t * 50 * e], 15, 15, 34, JADE, normal=o, taper=lambda q: 1.2 - 0.8 * q)
    w.part = "floor"
    for q in range(60, 860, 88):
        m = max(5, int(math.tau * q / 104))
        for k in range(m):
            a = math.tau * (k + 0.5 * ((q // 88) % 2)) / m; w.plate(on_(a, FL - 12, q), UP, on_(a, 0, 1), (98, 14, 83), W.BLUE)


def things_(w):
    w.part = "prime minister in the bath"
    c = np.array([-440.0, FL, 500.0]); d = W.unit(X * 0.6 + Z * 0.8); s = np.cross(UP, d)
    for j in range(4):
        y = 40 + 40 * j; A, B = 150 + 14 * j, 74 + 9 * j; m = 24
        for k in range(m):
            g = math.tau * k / m; p = c + d * A * math.cos(g) + s * B * math.sin(g) + UP * y; o = W.unit(d * math.cos(g) / A + s * math.sin(g) / B); w.plate(p, o, np.cross(UP, o), (36, 13, 0.92 * math.tau / m * math.hypot(A * math.sin(g), B * math.cos(g))), JADE if j < 3 else GOLD)
    for i in range(-3, 4):
        for e in (-1, 1):
            w.plate(c + d * 40 * i + s * 28 * e + UP * 146, UP, d, (52, 9, 36), W.BLUE)
    q = c - d * 104; ball(w, q + UP * 226, 48, UP, RUBY, 25, 13); w.rod([q + UP * 160, q + UP * 176], 90, 80, 22, RUBY, normal=d); w.rod([q + d * 52 + UP * 212, q + d * 112 + UP * 220], 15, 15, 28, GOLD, normal=UP); ball(w, c + d * 60 + UP * 172, 21, UP, GOLD, 14, 11); w.plate(c + d * 76 + UP * 198, UP, d, (15, 14, 26), GOLD)
    w.part = "half of a mile of ship"
    c = np.array([430.0, FL + 130, 520.0]); d = W.unit(X * -0.45 + Z * 0.9); s = np.cross(UP, d)
    for j in range(3):
        for i in range(-4, 5):
            for e in (-1, 1):
                w.plate(c + d * 44 * i + s * (54 + 8 * j) * e + UP * (34 * j), W.unit(s * e - UP * 0.2), d, (32, 13, 41), JADE)
    for i in range(-5, 6):
        for e in (-1, 1):
            w.plate(c + d * 40 * i + s * 36 * e + UP * 92, UP, d, (68, 11, 37), W.BLUE)
    for i in (-3, 0, 3):
        p = c + d * 46 * i + UP * 112 + s * 14; w.plate(p, UP, d, (13, 15, 58), RUBY); w.plate(p + d * 8 + UP * 13, UP, s, (17, 9, 72), GOLD); w.plate(p - d * 24 + UP * 13, UP, s, (11, 9, 28), GOLD)
    for a_ in (-1, 1):
        for b_ in (-1, 1):
            w.rod([c + d * 130 * a_ + s * 40 * b_ - UP * 126, c + d * 130 * a_ + s * 40 * b_ - UP * 24], 17, 17, 50, GOLD, normal=d)
    w.part = "slabs on a tray"
    for q in range(4):
        w.plate(np.array([60.0 + 8 * q, FL + 14 + 34 * q, 730.0]), UP, on_(0.3 * q, 0, 1), (120, 28, 170), (JADE, W.BLUE)[q % 2])
    w.part = "sawdust"
    r = np.random.default_rng(3); c = np.array([-140.0, FL, 760.0])
    for d in W.fibonacci(90):
        if d[1] > 0.05:
            w.plate(c + d * np.array([96, 74, 66]), d, np.cross(d, W.unit(r.normal(0, 1, 3))), (15, 11, 30), GOLD)
    w.part = "lord with a pistol"
    p, f, u, s = man(w, np.array([-610.0, FL, 60.0]), W.unit(X * 0.9 + Z * 0.45), JADE, 1.3, W.BLUE, ((0.98, 0.15), (0.3, -0.8)), GOLD); w.rod([p(136, 226, 62), p(196, 236, 62)], 20, 20, 28, GOLD, normal=u); w.plate(p(132, 200, 62), f, u, (18, 20, 36), GOLD)
    w.part = "general with a hole in his trousers"
    p, f, u, s = man(w, np.array([610.0, FL, 40.0]), W.unit(-X * 0.9 + Z * 0.45), GOLD, 1.3, JADE, ((0.5, -0.6), (0.5, -0.6)), JADE)
    for e in (-1, 0, 1):
        w.plate(p(10 + 30 * (e == 0), 366, 40 * e), u, s, (60, 26, 46), RUBY)


def build(w):
    lump(w)
    things_(w)
    store(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "lump of ice", "sawdust in it", "where it did not go in", "crack", "axe", "cold brick", "rail", "hook", "side of beef", "icicle", "floor", "prime minister in the bath", "half of a mile of ship", "slabs on a tray", "sawdust", "lord with a pistol", "general with a hole in his trousers")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Druse", "membrane": "Icefishing", "cytoplasm": ("Snowflake", "whorl"), "sky": "Snowmen"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Penguin", "element": "Mass", "count": 3},
    {"species": "Seal", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "YetiCrab", "element": "Space", "count": 4},
]
HIVES = []
