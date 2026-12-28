"""Under Broadway, in New York, in February 1870, twenty feet below the shoes."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "itwasforthepost"
SEED = 5218
NAME = "He Told Them That It Was for the Post"
DESCRIPTION = "You could not get anywhere in New York. It was all horses. So a man who had a newspaper about inventions thought of a railway that went under the ground, and he knew that the man in charge of the city would say no, because the man in charge of the city owned the horses. So he asked if he could dig two very small pipes to send letters down. They said yes to that. Then he hired the basement of a clothes shop and dug one enormous pipe, at night, and took the mud out in carts with cloth on the wheels. It took fifty-eight nights. Up above, a bit of the road sagged, and somebody from a newspaper got in dressed as a workman, so then he had to have a party. There was one carriage, and it was as round as a pea, and it had soft seats and a lamp. There was no engine. There was a fan at the end the size of a house, and it blew you to the next street, and then it went backwards and sucked you home. Four hundred thousand people paid to do it. It only had the one stop. The waiting room had a fountain in it, and a grand piano, and a tank of goldfish, because he thought that people might be nervous. Then everybody ran out of money, and it was bricked up and forgotten. Some men who were digging found it again forty-two years afterwards. The core is the carriage. Hold on to your hat."
ORIGIN = {
    "maker": "a man who did not ask",
    "today": "if they will only let you have a small one then do not say how small",
    "needs": "a round brick tunnel, very clean and white, going off to the left and the right, a carriage as round as a pea that just fits, with windows all along it and lamps, and people in hats in the windows, a fan at one end that is bigger than the carriage, with gold blades, letters blowing about, a waiting room with a carpet, a fountain with a fat stone fish, a grand piano with nobody at it, a tank of goldfish on legs, a lady holding on to her hat, and above it all, through the roof, the bottom of the road, with cobbles, cart wheels, and a great many hooves",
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



FL = -640.0


def carriage(w):
    """round like a pea: the way it goes is along x"""
    def skin_(x, y, d):
        th = math.atan2(float(d[1]), float(d[2]))
        if abs(d[0]) > 0.90:
            return GOLD
        if abs(d[1]) < 0.30 and abs(d[0]) < 0.80:
            return None if (d[0] * 5.0 + 0.5) % 1 < 0.72 else RUBY
        if 0.30 <= abs(d[1]) < 0.39:
            return GOLD
        return RUBY
    w.part = "carriage as round as a pea"
    coat(w, skin_, 2450, 490, along=lambda d: X - d * d[0] + 1e-3 * UP)
    w.part = "window with somebody in it"
    for i in range(-3, 4):
        for sgn in (1, -1):
            x = (i + 0.14) / 5.0; n = np.array([x, 0.0, sgn * math.sqrt(1 - x * x)]); s = np.cross(UP, n); c = n * 500
            for j in (-1, 1):
                w.plate(c + UP * 150 * j + n * 10, n, s, (18, 22, 82), GOLD)
            if sgn > 0:
                t = (JADE, GOLD, W.BLUE)[i % 3]; q = c - UP * 30 + n * 6
                for o in W.fibonacci(12):
                    w.plate(q + UP * 26 + o * 27, o, UP - o * o[1] + X * 0.01, (24, 11, 24), GOLD)
                w.plate(q - UP * 48, n, UP, (76, 30, 74), t if t != GOLD else JADE)
                if i % 2:
                    w.plate(q + UP * 62, UP, s, (56, 12, 86), JADE); w.plate(q + UP * 88, n, UP, (54, 44, 44), JADE)
                else:
                    w.plate(q + UP * 58, UP, s, (70, 14, 98), JADE); w.plate(q + UP * 78 + s * 20, n, W.unit(UP + s * 0.6), (18, 8, 54), RUBY)
            else:
                w.plate(c, n, UP, (76, 10, 280), W.BLUE)
    w.part = "golden band"
    for x in (-430.0, 430.0):
        w.ring(np.array([x, 0, 0]), X, math.sqrt(512 ** 2 - x * x), 34, 24, 38, GOLD)
    w.part = "lamp on the carriage"
    for e in (-1, 1):
        n = W.unit(np.array([0.80 * e, 0.50, 0.42])); c = n * 545; w.ring(c, n, 30, 40, 11, 9, GOLD); w.plate(c + n * 8, n, UP, (34, 30, 34), JADE)
    w.part = "small wheel"
    for x in (-300.0, -110.0, 110.0, 300.0):
        for z in (-210.0, 210.0):
            w.ring(np.array([x, -548.0, z]), Z, 50, 26, 18, 11, JADE); w.plate(np.array([x, -548.0, z]), Z, X, (22, 24, 22), GOLD)


def tunnel(w):
    w.part = "white brick"
    R = 712.0; m = 46
    for i in range(-9, 10):
        x = 92.0 * i
        for k in range(m):
            g = math.tau * (k + 0.5 * (i % 2)) / m; o = np.array([0.0, math.sin(g), math.cos(g)]); y = R * o[1]
            if y < FL + 20 or (o[2] > 0.10 and y < 560) or (o[2] > 0.55):
                continue
            w.plate(np.array([x, y, R * o[2]]), o, X, (math.tau * R / m * 0.93, 15, 87), W.BLUE)
    w.part = "arch at the front"
    for i in range(23):
        g = 0.22 + (math.pi - 0.44) * i / 22; c = np.array([800 * math.cos(g), -140 + 830 * math.sin(g), 130.0]); o = np.array([math.cos(g), math.sin(g), 0]); w.plate(c, o, W.unit(np.cross(o, Z)), (130, 30, 100), GOLD if i % 2 else JADE)
    w.part = "rail"
    for z in (-210.0, 210.0):
        for i in range(-9, 10):
            w.plate(np.array([92.0 * i, FL + 24, z]), UP, X, (26, 28, 89), JADE)
    for i in range(-12, 13):
        w.plate(np.array([70.0 * i, FL - 6, 0.0]), UP, Z, (32, 22, 540), W.BLUE)
    w.part = "fan the size of a house"
    c = np.array([890.0, 20.0, -40.0]); w.ring(c, X, 545, 60, 30, 52, JADE); w.ring(c, X, 74, 90, 34, 12, RUBY)
    for k in range(9):
        g = math.tau * k / 9; o = UP * math.sin(g) + Z * math.cos(g); s = np.cross(X, o)
        for j in range(6):
            w.plate(c + o * (130 + 70 * j) + s * 8 * j, W.unit(X + s * (0.75 - 0.07 * j)), o, (74 + 15 * j, 15, 67), GOLD)
    w.part = "letter blowing about"
    r = np.random.default_rng(6)
    for q in range(30):
        g = r.uniform(0.2, 2.9); x = 760 - 1560 * (q + r.random()) / 30; p = np.array([x, 640 * math.sin(g) * r.uniform(0.75, 0.95), -300 + 620 * r.random()])
        if 545 < float(np.linalg.norm(p)) < 1000:
            n = W.unit(r.normal(size=3)); a = W.unit(np.cross(n, r.normal(size=3))); w.plate(p, n, a, (46, 7, 68), W.BLUE); w.plate(p + n * 9, n, a, (11, 6, 12), RUBY)


def waiting_room(w):
    w.part = "carpet"
    for i in range(-9, 10):
        for j in range(8):
            c = np.array([88.0 * i, FL - 10, 300.0 + 76 * j]); edge = j in (0, 7) or abs(i) == 9
            if float(np.linalg.norm(c)) < 1080:
                w.plate(c, UP, X, (72, 16, 84), GOLD if edge else (W.BLUE if (i + j) % 2 else JADE))
    w.part = "fountain"
    c = np.array([330.0, FL, 660.0])
    for y, R, h in ((30, 120, 52), (150, 58, 24), (222, 26, 16)):
        w.ring(c + UP * y, UP, R, h, 18, max(8, int(math.tau * R / 42)), W.BLUE)
    w.plate(c + UP * 88, X, UP, (30, 30, 104), W.BLUE); w.plate(c + UP * 188, X, UP, (18, 18, 60), W.BLUE)
    for k in range(10):
        g = math.tau * k / 10
        for i in range(5):
            t = (i + 0.5) / 5; v = on_(g, 0, 1); w.plate(c + UP * (236 + 130 * t - 230 * t * t) + v * (20 + 74 * t), np.cross(UP, v), W.unit(UP * (130 - 460 * t) + v * 74), (9, 9, 31), JADE)
    w.part = "grand piano with nobody at it"
    c = np.array([-370.0, FL, 640.0])
    for i in range(6):
        t = i / 5; dep = 200 - 110 * t ** 1.6; w.plate(c + np.array([-150 + 54.0 * i, 128, -dep / 2]), UP, X, (dep, 48, 52), RUBY); w.plate(c + np.array([-150 + 54.0 * i, 240 - 0 * i, -dep / 2 - 60]), W.unit(UP + Z * 0.9), X, (dep, 12, 52), RUBY)
    for i in range(13):
        w.plate(c + np.array([-172.0 + 0 * i, 138, -186 + 15.0 * i]), UP, X, (13, 12, 44), W.BLUE if i % 3 else GOLD)
    for x, z in ((-120, -20), (-120, -160), (110, -50)):
        w.plate(c + np.array([float(x), 52, float(z)]), X, UP, (22, 22, 100), RUBY)
    w.plate(c + np.array([-250.0, 60, -90.0]), UP, X, (120, 20, 64), GOLD); w.plate(c + np.array([-250.0, 26, -90.0]), X, UP, (90, 40, 46), RUBY)
    w.part = "tank of goldfish"
    c = np.array([-700.0, FL, 430.0])
    for e in (-1, 1):
        for f in (-1, 1):
            w.plate(c + np.array([84.0 * e, 118, 54.0 * f]), X, UP, (16, 16, 236), JADE)
    for y in (106, 236):
        for f in (-1, 1):
            w.plate(c + np.array([0, float(y), 54.0 * f]), UP, X, (14, 14, 150), JADE)
    w.plate(c + UP * 92, UP, X, (92, 12, 150), W.BLUE)
    for q in range(4):
        p = c + np.array([-46.0 + 32 * q, 140 + 26 * (q % 3), -14.0 + 24 * (q % 2)]); w.plate(p, Z, X, (17, 12, 28), GOLD); w.plate(p - X * 22, Z, W.unit(X + UP * 0.4), (18, 6, 13), RUBY)
    w.part = "lady holding on to her hat"
    p, f, u, s = man(w, np.array([600.0, FL, 470.0]), W.unit(np.array([-0.6, 0, 0.7])), JADE, 0.86, GOLD, ((0.12, 0.72), (0.12, 0.72)), JADE); w.ring(p(0, 60, 0), u, 74, 104, 14, 12, JADE); w.plate(p(0, 338, 0), u, f, (122, 11, 122), RUBY); w.ring(p(0, 356, 0), u, 34, 24, 12, 8, GOLD); w.plate(p(-20, 372, 40), s, W.unit(u - f), (22, 9, 86), GOLD)
    w.part = "bottom of the road"
    for i in range(-6, 7):
        for j in range(-5, 5):
            c = np.array([82.0 * i + 41 * (j % 2), 868.0, 76.0 * j])
            if math.hypot(c[0], c[2]) < 520 and not (abs(i) < 2 and -1 < j < 2):
                w.plate(c, UP, X, (68, 26, 74), W.BLUE)
    w.part = "hoof"
    for q in range(12):
        g = math.tau * q / 12 + 0.2; c = on_(g, 890, 330 + 90 * (q % 2))
        if float(np.linalg.norm(c + UP * 140)) < 1130:
            w.plate(c + UP * 14, UP, on_(g, 0, 1), (40, 26, 44), GOLD); w.plate(c + UP * 74, on_(g, 0, 1), UP, (24, 24, 90), RUBY)


def build(w):
    carriage(w)
    tunnel(w)
    waiting_room(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "carriage as round as a pea", "window with somebody in it", "golden band", "lamp on the carriage", "small wheel", "white brick", "arch at the front", "rail", "fan the size of a house", "letter blowing about", "carpet", "fountain", "grand piano with nobody at it", "tank of goldfish", "lady holding on to her hat", "bottom of the road", "hoof")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Turbine", "membrane": "Masonry", "cytoplasm": ("Splinter", "streams"), "sky": "Lastcollection"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Isopod", "element": "Space", "count": 2},
]
HIVES = []
