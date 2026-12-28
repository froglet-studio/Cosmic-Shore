"""A road through a forest east of Moscow, in January 1593, in the snow."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "bellwentto"
SEED = 5192
NAME = "They Sent the Bell to Siberia"
DESCRIPTION = "Something had happened to the prince, he was eight, and somebody ran up the tower and rang the bell. It was a very good bell. Everybody came. They were so angry about it that a lot of things got broken, and some people. When the soldiers had finished with the town they went up the tower as well. They threw the bell down in front of the church. They gave it twelve lashes. They took out its tongue. They cut one of its ears off, that is the loop on the top that you hang it by, because that was what they did to people. Then they sent it to Siberia for ever. The town had to pull it. There was no road, for a lot of it. It took them a year, and it weighs as much as four horses. When they got there the man at the gate had a book, and he had to write down everybody who came in, and what for. He looked at it for a bit. He wrote it down. It was the first one in the book. It was there for three hundred years, and it got a small tower, and it rang the hours, they said that it did not sound sorry. In the end the town asked if it could come home, and it did, on a steam boat, with flowers on, and the whole town was on the bank, and when they rang it nobody could say anything. The core is the bell. It would do it again."
ORIGIN = {
    "maker": "some people who had to blame somebody",
    "today": "if it rings when it should not then it goes on the list",
    "needs": "a white forest of tall thin birch trees with black marks and snow on everything, a round clearing with a road of trodden snow going right round it, long ropes with people in fur hats leaning on them with their breath coming out, a sledge with runners as long as a ship, a fire, wolves sitting in a row and looking interested, and in the middle an enormous bronze bell with rows of letters round it, one ear gone, and nothing inside",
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



FL = -680.0


def bell(w):
    """It would do it again."""
    def bell_r(y):
        """How far out the side of the bell is, at a height."""
        return float(np.interp(y, (-470, -430, -330, -160, 60, 260, 400, 480, 530), (640, 625, 560, 520, 508, 492, 420, 300, 120)))
    w.part = "bronze bell"
    ys = np.arange(-452, 520, 46.0)
    for q, y in enumerate(ys):
        R = bell_r(y); R = max(R, math.sqrt(max(0.0, 508 ** 2 - y * y))); m = int(math.tau * R / 62); dr = (bell_r(y + 20) - bell_r(y - 20)) / 40
        for k in range(m):
            g = math.tau * (k + 0.5 * (q % 2)) / m; o = on_(g, 0, 1); n = W.unit(o - UP * dr); w.plate(on_(g, y, R), n, UP + o * dr, (math.tau * R / m * 0.94, 9, 43), GOLD)
    w.part = "raised ring"
    for y in (-392, -345, 150, 330, 366):
        R = max(bell_r(y), math.sqrt(508 ** 2 - y * y)) + 20; m = int(math.tau * R / 66)
        for k in range(m):
            g = math.tau * k / m; w.plate(on_(g, y, R), on_(g, 0, 1), on_(g + math.pi / 2, 0, 1), (17, 22, math.tau * R / m * 0.94), RUBY)
    w.part = "letter on the bell"
    r = np.random.default_rng(29)
    for y0 in (240,):
        for k in range(30):
            g0 = math.tau * k / 30; R = bell_r(y0) + 24; kind = r.integers(0, 6)
            up_ = [(-13, 0, 1, 54)]; bars = {0: [(13, 0, 1, 54), (0, 20, 0, 30)], 1: [(4, 20, 0, 30), (4, -20, 0, 30)], 2: [(13, 0, 1, 54), (0, 0, 0, 30)], 3: [(4, 20, 0, 30), (4, 0, 0, 22)], 4: [(13, 12, 1, 30), (4, 24, 0, 26), (4, 0, 0, 26)], 5: [(13, 0, 1, 54), (0, -20, 0, 30)]}[int(kind)]
            for x, y, up__, L in up_ + bars:
                g = g0 - x / R; o = on_(g, 0, 1); w.plate(on_(g, y0 + y, R), o, UP if up__ else on_(g + math.pi / 2, 0, 1), (9, 15, L), JADE)
    w.part = "saint on the side"
    c = np.array([0.0, -120.0, 545.0])
    for j in range(5):
        w.plate(c + UP * (-90 + 40 * j), Z, UP, (92 - 13 * j, 22, 37), RUBY)
    for R, t in ((20, GOLD), (52, JADE)):
        w.ring(c + UP * 126, Z, R, 18, 22, max(6, int(R / 4.5)), t)
    w.part = "ear that is left"
    for g0 in (0.3, 2.4):
        o = on_(g0, 0, 1); P = [UP * 540 + o * (40 + 70 * math.sin(g)) + UP * 130 * (1 - math.cos(g)) * 0.55 for g in np.linspace(0, math.pi, 9)]; w.rod(P, 44, 40, 38, RUBY, normal=np.cross(UP, o))
    w.part = "ear that was cut off"
    o = on_(4.4, 0, 1); w.rod([UP * 540 + o * 40, UP * 566 + o * 92], 44, 40, 34, W.BLUE, normal=np.cross(UP, o))
    w.part = "inside"
    for R in (120, 230, 340, 450, 560):
        m = int(math.tau * R / 96)
        for k in range(m):
            g = math.tau * (k + 0.5 * ((R // 110) % 2)) / m; y = -math.sqrt(max(0.0, 506 ** 2 - R * R)) - 14 if R < 480 else -484; w.plate(on_(g, y, R), W.unit(UP * -1 - on_(g, 0, 0.1)), on_(g, 0, 1), (math.tau * R / m * 0.92, 14, 98), W.BLUE)


def pullers(w):
    w.part = "sledge"
    for e in (-1, 1):
        P = [np.array([330.0 * e, FL + 34, z]) for z in np.linspace(-720, 620, 20)] + [np.array([330.0 * e, FL + 60, 690.0]), np.array([330.0 * e, FL + 130, 740.0]), np.array([330.0 * e, FL + 200, 730.0])]; w.rod(P, 46, 42, 72, JADE, normal=UP)
    for z in range(-600, 601, 150):
        w.rod([np.array([x, FL + 84, float(z)]) for x in np.linspace(-380, 380, 11)], 44, 40, 72, JADE, normal=UP)
    for q, (x, z, fx, fz, t) in enumerate(((-560, 640, -0.55, 0.6, RUBY), (-700, 420, -0.5, 0.7, W.BLUE), (560, 640, 0.55, 0.6, W.BLUE), (700, 420, 0.5, 0.7, RUBY), (-790, 180, -0.3, 0.9, RUBY), (790, 180, 0.3, 0.9, W.BLUE))):
        w.part = "somebody pulling"; f0 = W.unit(X * fx + Z * fz); c = np.array([float(x), FL, float(z)]); u = W.unit(UP + f0 * 0.42); s = W.unit(np.cross(u, f0)); f = np.cross(s, u)
        for e in (-1, 1):
            w.rod([c + s * 24 * e - f0 * (40 if e > 0 else -20), c + s * 24 * e + u * 104], 34, 34, 34, JADE, normal=f)
        for j in range(4):
            w.ring(c + u * (120 + 37 * j), u, (62, 58, 56, 46)[j], 35, 17, 11, t)
        ball(w, c + u * 276, 34, u, GOLD, 19, 11)
        for R, h in ((44, 296), (38, 322)):
            w.ring(c + u * h, u, R, 27, 21, 10, RUBY if t != RUBY else JADE)
        for z_ in range(4):
            v = c + u * 268 + f * (56 + 26 * z_) + UP * 7 * z_; w.plate(v, f, UP, (15 + 9 * z_, 8, 15 + 9 * z_), W.BLUE)
        w.part = "rope"; h = c + u * 214 + s * 40; w.rod([h + (np.array([330.0 * math.copysign(1, x), FL + 150, 640.0 if abs(x) < 750 else 100.0]) - h) * t_ for t_ in np.linspace(0, 1, 9)], 13, 13, 40, GOLD, normal=UP); w.rod([h, h + f * 70 - s * 30], 14, 14, 36, GOLD, normal=UP)


def forest(w):
    r = np.random.default_rng(12)
    for q in range(34):
        a = 0.66 - q * (math.pi + 1.32) / 33; R0 = (930, 850, 990)[q % 3]; w.part = "birch tree"; c = on_(a, FL, R0); lean = 0.04 * math.sin(3 * q); n = 0
        for j in range(17):
            y = FL + 30 + 78 * j; p = on_(a + lean * j / 17, y, R0)
            if float(np.linalg.norm(p)) + 40 > 1122:
                if math.hypot(R0, y) > 1080:
                    p = on_(a + lean * j / 17, y, math.sqrt(max(1, 1082 ** 2 - y * y))); 
                    if y > 760:
                        break
            w.ring(p, UP, 27 - 0.8 * j, 73, 14, 7, W.BLUE); n = j
            if (j * 7 + q * 3) % 4 == 0:
                g = 1.7 * j + q; w.plate(p + on_(g, 0, 36 - 0.8 * j), on_(g, 0, 1), np.cross(UP, on_(g, 0, 1)), (11, 9, 30), RUBY)
            if j > 6 and j % 2 == q % 2:
                w.part = "branch with snow on"; g = 2.4 * j + q; v = W.unit(on_(g, 0.7, 1)); P = [p + v * 34, p + v * 96 + UP * 6, p + v * 150 - UP * 8]
                if float(np.linalg.norm(P[-1])) < 1105:
                    w.rod(P, 13, 11, 40, RUBY, normal=UP); w.plate(p + v * 98 + UP * 17, W.unit(UP - v * 0.4), v, (26, 10, 88), W.BLUE)
                w.part = "birch tree"
    w.part = "snow"
    for R in range(80, 900, 84):
        m = int(math.tau * R / 98)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 84) % 2)) / m; h = 12 * math.sin(3 * a + 0.01 * R)
            if math.hypot(R + 40, FL) < 1105:
                w.plate(on_(a, FL - 20 + h, R), UP + on_(a + 1.5, 0, 0.1 * math.cos(3 * a)), on_(a, 0, 1), (92, 14, 79), W.BLUE)
    w.part = "falling snow"
    for q in range(110):
        a = r.random() * math.tau; R = 590 + 380 * r.random(); y = -560 + 1300 * r.random(); c = on_(a, y, R)
        if math.sin(a) < 0.7 and float(np.linalg.norm(c)) < 1080:
            w.plate(c, W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (13, 6, 13), JADE)
    w.part = "wolf sitting"
    for q, a in enumerate((-1.18, -1.40, -1.62, -1.84)):
        c = on_(a, FL, 760); f = -on_(a, 0, 1); f = Z; s = np.cross(UP, f)
        for j in range(4):
            w.ring(c + UP * (24 + 34 * j) + f * 7 * j, UP, 46 - 7 * j, 32, 15, 9, JADE)
        ball(w, c + UP * 168 + f * 34, 32, UP, JADE, 18, 11); w.rod([c + UP * 160 + f * 60, c + UP * 154 + f * 98], 20, 18, 22, JADE, normal=UP)
        for e in (-1, 1):
            w.plate(c + UP * 206 + f * 28 + s * 19 * e, f, UP, (17, 9, 32), JADE); w.plate(c + UP * 176 + f * 66 + s * 13 * e, f, s, (9, 8, 11), GOLD)
    w.part = "fire"
    c = np.array([190.0, FL, 790.0])
    for k in range(5):
        w.rod([c + on_(1.26 * k, 8, 50), c + on_(1.26 * k, 34, 8)], 15, 15, 36, RUBY, normal=UP)
    for k in range(6):
        w.rod([c + on_(1.05 * k, 40, 18), c + on_(1.05 * k + 0.4, 78, 20), c + on_(1.05 * k + 0.9, 120 + 24 * (k % 2), 6)], 22, 9, 32, GOLD if k % 2 else RUBY, normal=on_(1.05 * k, 0, 1), taper=lambda t: 1.1 - 0.7 * t)


def build(w):
    bell(w)
    pullers(w)
    forest(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bronze bell", "raised ring", "letter on the bell", "saint on the side", "ear that is left", "ear that was cut off", "inside", "sledge", "somebody pulling", "rope", "birch tree", "branch with snow on", "snow", "falling snow", "wolf sitting", "fire")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Weatherworks", "cytoplasm": ("Ringing", "streams"), "sky": "Snowfirs"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Fox", "element": "Mass", "count": 4},
    {"species": "Flittermouse", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Stag", "element": "Space", "count": 4},
]
HIVES = []
