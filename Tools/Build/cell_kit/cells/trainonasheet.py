"""The cellar of a cafe in Paris, in the winter of 1895, about a third of the way through."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "trainonasheet"
SEED = 5172
NAME = "It Was Only a Train on a Sheet"
DESCRIPTION = "It cost one franc. There were a hundred chairs, and thirty-three people came on the first night, and one of them only came in because it was raining. It was a billiard room, really. Somebody had hung up a bed sheet. There was a wooden box on a stool, with a handle, and a man was turning it, and he had to turn it two times a second, by hand, and hum, so as to get it even. First it was some people coming out of a factory. They walked out of the wall. There was a dog. Nobody in the room breathed. Then there was a baby having its breakfast, and what everybody talked about afterwards was the leaves, behind it, they were moving. Then they put on the one with the train. It was a long way away. Then it was not. They say that everybody screamed and ran to the back and got under the tables, and that a lady fainted. It is not in any of the papers. It may be that they only leaned over a bit. But after a week there was a queue all the way down the street, and policemen. The two brothers who had made the box said that it was a nice toy, and that there was no future in it. The core is the train. It is not going to stop at the sheet."
ORIGIN = {
    "maker": "two brothers who thought that there was no future in it",
    "today": "if it gets bigger then get under the table",
    "needs": "a low cellar with arches and pillars, rows of small gold chairs with half of them knocked over, people in top hats and big sleeves running to the sides and one of them under a table, a man turning the handle of a wooden box on a stool with a lamp behind it, a wide beam of light with dust in it, a white sheet with a torn hole and its edges flapping, railway lines coming out of it over the floor, a piano with nobody at it, posters, film in loops, a small dog who is delighted, and in the middle, coming out of the sheet, the front of an enormous steam engine, round, with rivets, a lamp, two buffers, a chimney and clouds of steam",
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


def engine(w):
    """It is not going to stop at the sheet."""
    n = Z
    w.part = "front of the engine"
    def skin_(x, y, d):
        rr = math.hypot(d[0], d[1])
        if d[2] < 0:
            return W.BLUE
        return JADE if rr < 0.80 else W.BLUE
    coat(w, skin_, 1700, 490)
    w.part = "ring on the front"
    for rr, t, b, m in ((0.83, GOLD, 40, 76), (0.55, RUBY, 24, 56), (0.17, GOLD, 26, 18)):
        for k in range(m):
            f = lambda g: W.unit(np.array([rr * math.cos(g), rr * math.sin(g), math.sqrt(1 - rr * rr)])) * 516; a, b_ = f(math.tau * k / m), f(math.tau * (k + 1) / m); w.plate((a + b_) / 2, W.unit(a + b_), b_ - a, (b, 28, 0.92 * float(np.linalg.norm(b_ - a))), t)
    w.part = "rivet"
    for rr, m in ((0.69, 30), (0.945, 44)):
        for k in range(m):
            g = math.tau * k / m; d = np.array([rr * math.cos(g), rr * math.sin(g), math.sqrt(1 - rr * rr)]); w.plate(d * 512, d, UP, (18, 20, 18), GOLD)
    w.part = "handle"
    for g in (0.7, 0.7 + math.pi / 2):
        o = np.array([math.cos(g), math.sin(g), 0.0]); w.rod([W.unit(Z + o * t) * (536 if abs(t) > 0.1 else 548) + Z * (10 if g > 1 else 0) for t in np.linspace(-0.38, 0.38, 8)], 20, 17, 44, RUBY, normal=Z)
    w.part = "number"
    s_ = 1
    for i, ch in enumerate("1895"):
        x = 0.24 - 0.16 * i; h = 0.17; DIG = {"1": "0010010", "8": "1111111", "9": "1111011", "5": "1101011"}[ch]
        for on_it, (px, py, up_) in zip(DIG, ((0, h / 2, 0), (0.05, h / 4, 1), (-0.05, h / 4, 1), (0, 0, 0), (0.05, -h / 4, 1), (-0.05, -h / 4, 1), (0, -h / 2, 0))):
            if on_it == "1":
                p = W.unit(np.array([x + px, -0.37 + py, 1.0])) * 522; w.plate(p, W.unit(p), UP if up_ else X, (13, 20, 36 if up_ else 44), GOLD)
    w.part = "lamp"
    c = np.array([0.0, 430.0, 380.0])
    for j in range(3):
        w.ring(c + Z * (24 + 34 * j), Z, 62 + 6 * j, 32, 18, 16, RUBY if j < 2 else GOLD)
    for R in (14, 40):
        w.ring(c + Z * 100, Z, R, 13, 20, max(6, int(R / 3)), GOLD)
    w.part = "chimney"
    for j in range(6):
        w.ring(np.array([0.0, 520.0 + 44 * j, 120.0]), UP, (112, 96, 92, 92, 108, 128)[j], 41, 22, (16, 14, 14, 14, 15, 18)[j], RUBY if j in (0, 5) else W.BLUE)
    w.part = "steam"
    r = np.random.default_rng(5)
    for q in range(11):
        c = np.array([-30.0 * q * 0.6 + 60 * math.sin(1.7 * q), 830 + 14 * q, 120 - 62.0 * q]); R = 54 + 8 * q
        if float(np.linalg.norm(c)) + R < 1120:
            ball(w, c, R, UP, W.BLUE, 34, 11, skip=0) if False else [w.plate(c + d * R, d, np.cross(d, X) if abs(d[0]) < 0.9 else UP, (R * 0.5, 13, R * 0.5), W.BLUE if z % 4 else JADE) for z, d in enumerate(W.fibonacci(26))]
    for e in (-1, 1):
        for q in range(4):
            c = np.array([e * (560 + 62 * q), -430.0 + 24 * q, 330 + 24.0 * q]); R = 40 + 11 * q; [w.plate(c + d * R, d, np.cross(d, X) if abs(d[0]) < 0.9 else UP, (R * 0.55, 12, R * 0.55), W.BLUE) for d in W.fibonacci(20)]
    w.part = "buffer"
    w.plate(np.array([0.0, -452.0, 420.0]), Z, X, (90, 40, 400), RUBY)
    for e in (-1, 1):
        w.plate(np.array([300.0 * e, -452.0, 400.0]), Z, X, (90, 40, 180), RUBY); c = np.array([290.0 * e, -452.0, 430.0])
        for j in range(3):
            w.ring(c + Z * (22 + 34 * j), Z, 30, 31, 15, 9, W.BLUE)
        for R in (22, 60):
            w.ring(c + Z * 132, Z, R, 20, 34, int(R / 4.4) + 3, GOLD)
    w.part = "wheel"
    for e in (-1, 1):
        for z in (250, -60, -370):
            c = np.array([360.0 * e, -500.0, float(z)])
            if math.hypot(360, 500) > 500:
                w.ring(c, X, 118, 40, 22, 22, RUBY)
                for k in range(6):
                    g = math.tau * k / 6; o = UP * math.cos(g) + Z * math.sin(g); w.rod([c + o * 24, c + o * 100], 16, 16, 60, GOLD, normal=X)


def sheet(w):
    w.part = "bed sheet"
    z0 = -60.0; s = 76.0
    for i in range(-12, 13):
        for j in range(-7, 11):
            x, y = s * i, s * j; rr = math.hypot(x, y); edge = 590 + 60 * math.sin(5 * math.atan2(y, x)) + 34 * math.sin(11 * math.atan2(y, x))
            if rr < edge or rr > 1040 or (y < -470):
                continue
            near = max(0, 1 - (rr - edge) / 130); z = z0 + 120 * near + 12 * math.sin(0.9 * i); w.plate(np.array([x, y, z]), W.unit(Z + np.array([x, y, 0]) / rr * 0.9 * near), UP, (s * 0.96, 10, s * 0.96), W.BLUE if near < 0.05 else JADE)
    w.part = "railway line"
    for e in (-1, 1):
        w.rod([np.array([220.0 * e, FL + 12, float(z)]) for z in range(300, 880, 72)], 24, 24, 68, GOLD, normal=UP)
    for q in range(6):
        w.plate(np.array([0.0, FL - 6, 330.0 + 92 * q]), UP, X, (44, 16, 600 if q < 4 else 520), RUBY) if False else [w.plate(np.array([x, FL - 6, 330.0 + 92 * q]), UP, X, (44, 16, 180), RUBY) for x in (-190, 0, 190)]


def cellar(w):
    n = 40
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1)
        if math.sin(a) > 0.74:
            continue
        for j in range(10):
            y = -590 + 116 * j; R = min(1040, math.sqrt(1110 ** 2 - (abs(y) + 58) ** 2) - 12); w.part = "brick"
            for e in (-1, 1):
                w.plate(on_(a + e * math.pi / n / 2 + (math.pi / n / 2 if j % 2 else 0), y, R), o, UP, (math.pi * R / n * 0.94, 14, 110), W.BLUE)
    w.part = "arch"
    for a in (0.12, -0.52, -1.16, math.pi - 0.12, math.pi + 0.52, math.pi + 1.16):
        P = [on_(a, y, 940) for y in np.linspace(-640, 300, 9)] + [on_(a, 300 + 430 * math.sin(g), 940 - 420 * (1 - math.cos(g))) for g in np.linspace(0.2, 1.15, 6)]; w.rod(P, 66, 44, 100, GOLD, normal=on_(a, 0, 1))
    w.part = "poster"
    for q, a in enumerate((-0.20, math.pi + 0.20)):
        c = on_(a, 40, 990); o = -on_(a, 0, 1); t = np.cross(UP, o); pan(w, c, o, t, 170, 240, (RUBY, JADE)[q], 80, 11); w.ring(c + o * 14 + UP * 30, o, 44, 10, 24, 12, GOLD)
        for z in range(3):
            w.plate(c + o * 14 - UP * (56 + 24 * z), o, t, (11, 9, 120 - 30 * z), GOLD)
    w.part = "floor"
    for i in range(-9, 10):
        h = math.sqrt(max(0, 860 ** 2 - (92 * i) ** 2)); m = max(1, int(h / 92))
        for j in range(-m, m):
            w.plate(np.array([92.0 * i, FL - 26, 92.0 * (j + 0.5)]), UP, X, (87, 14, 87), W.BLUE)


def people(w):
    r = np.random.default_rng(3)
    w.part = "small gold chair"
    for q in range(20):
        e = -1 if q % 2 else 1; x = e * (370 + 95 * ((q // 2) % 4)); z = 690 - 112 * (q // 8) - 20 * ((q // 2) % 4); c = np.array([float(x), FL, float(z)]); over = r.random() < 0.5; u = UP if not over else W.unit(X * e + UP * 0.12); f = W.unit(Z * -1 + X * 0.4 * r.normal()); f = W.unit(f - u * float(f @ u)); s = np.cross(u, f); c = c + (UP * 34 if over else 0)
        if float(np.linalg.norm(c)) > 1040:
            continue
        w.plate(c + u * 62, u, f, (56, 11, 56), GOLD)
        for a_ in (-1, 1):
            for b_ in (-1, 1):
                w.rod([c + f * 23 * a_ + s * 23 * b_ + u * 5, c + f * 23 * a_ + s * 23 * b_ + u * 54], 8, 8, 24, GOLD, normal=f)
            w.rod([c - f * 26 + s * 23 * a_ + u * 70, c - f * 30 + s * 23 * a_ + u * 142], 8, 8, 24, GOLD, normal=s)
        w.plate(c - f * 29 + u * 124, f, s, (22, 7, 38), RUBY)
    w.part = "somebody running"
    for x, z, fx, fz, t, k in ((-600, 470, -0.7, 0.7, RUBY, 1.25), (600, 470, 0.7, 0.7, JADE, 1.25), (-740, 180, -0.4, 0.9, JADE, 1.2), (740, 180, 0.4, 0.9, RUBY, 1.2)):
        p, f, u, s = man(w, np.array([float(x), FL, float(z)]), W.unit(X * fx + Z * fz), t, k, GOLD, ((0.4, 1.0), (0.5, 0.95)), W.BLUE)
        w.ring(p(-10, 340, 0), u, 46 * k, 11, 15, 11, W.BLUE); w.ring(p(-10, 372, 0), u, 30 * k, 50, 14, 9, W.BLUE)
    w.part = "small dog who is delighted"
    c = np.array([0.0, FL + 8, 770.0]); f = W.unit(-Z * 0.2 + X); s = np.cross(UP, f); w.rod([c - f * 40 + UP * 50, c + f * 36 + UP * 62], 40, 38, 36, GOLD, normal=UP); ball(w, c + f * 62 + UP * 96, 27, UP, GOLD, 16, 10); w.plate(c + f * 92 + UP * 90, UP, f, (17, 15, 26), W.BLUE); w.rod([c - f * 48 + UP * 66, c - f * 74 + UP * 110], 10, 10, 28, GOLD, normal=s)
    for a_ in (-1, 1):
        for b_ in (-1, 1):
            w.rod([c + f * 32 * a_ + s * 13 * b_ + UP * 3, c + f * 30 * a_ + s * 12 * b_ + UP * 34], 10, 10, 30, GOLD, normal=f)
        w.plate(c + f * 54 + s * 25 * a_ + UP * 112, s, UP, (17, 7, 30), RUBY)
    w.part = "wooden box with a handle"
    c = np.array([330.0, FL, 760.0])
    for k in range(3):
        g = math.tau * k / 3; w.rod([c + on_(g, 6, 50), c + on_(g, 118, 16)], 13, 13, 56, GOLD, normal=on_(g + 1.5, 0, 1))
    b = c + UP * 172
    for d, a, L, h in ((X, Z, 70, 84), (-X, Z, 70, 84), (Z, X, 84, 84), (-Z, X, 84, 84), (UP, X, 84, 62)):
        w.plate(b + d * 40, d, a, (h, 11, L), RUBY)
    w.ring(b - X * 62, X, 22, 32, 11, 8, GOLD); w.rod([b + X * 56, b + X * 84, b + X * 84 + UP * 40], 10, 10, 24, JADE, normal=Z)


def build(w):
    engine(w)
    people(w)
    sheet(w)
    cellar(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "front of the engine", "ring on the front", "rivet", "handle", "number", "lamp", "chimney", "steam", "buffer", "wheel", "bed sheet", "railway line", "brick", "arch", "poster", "floor", "small gold chair", "somebody running", "small dog who is delighted", "wooden box with a handle")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Turbine", "membrane": "Grapes", "cytoplasm": ("Matinee", "streams"), "sky": "Smoke"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Fulgora", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
