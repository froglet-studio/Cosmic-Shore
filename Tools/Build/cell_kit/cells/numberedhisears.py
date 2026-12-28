"""The side of a hill in Egypt, in October 1965, with a king's face going up in the air."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "numberedhisears"
SEED = 5164
NAME = "They Put a Number on His Ear"
DESCRIPTION = "He had it cut out of a mountain, three thousand years ago, and he had himself put on the front of it four times, sixty-five feet high, sitting down, so that anybody coming up the river would have a think about it. Then they wanted to build a dam. The river was going to come up, and it was going to go over his head. People said that somebody ought to do something. Somebody said, put a glass wall round it, and people can go down in a lift and look at him with the fish. In the end they just cut it up. They had to do it with hand saws at the front, because a big saw makes a wide cut, and you would see it on his nose. They cut him into a thousand and thirty-six pieces, and they put a number on every one, on the back, where it does not show. They carried him up the hill and put him together again, exactly the same way round. It took four years. The old king had made it so that the sun comes in at the door two times a year, and goes all the way down to the end, and shines on him. They worked it out very carefully. It still does. It is one day late. The core is his face. It is on the way up. He has had his eyes open the whole time and he has not said anything, and there is a man underneath with a paintbrush who is hoping that he got the ears the right way round."
ORIGIN = {
    "maker": "fifty countries, and some men from a marble quarry in Italy",
    "today": "if the river comes up then you go up",
    "needs": "a sandstone cliff half taken apart into blocks with a number on each, three enormous kings sitting in a row with their hands on their knees and one of them with no head, a line of baboons along the top with their arms up, a crane with cables, rows of numbered blocks laid out on sand like a jigsaw, an ear, a hand as big as a car, men with long hand saws and buckets, a lorry with one block on it, the river coming up behind a low wall, and in the middle a huge calm stone face with a striped headcloth and a beard, hung in slings from a hook, with thin saw lines across it",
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



FL = -660.0
DIG = {"0": "1111011", "1": "0010010", "2": "1011101", "3": "1011011", "4": "0111010", "5": "1101011", "6": "1101111", "7": "1010010", "8": "1111111", "9": "1111011"}


def number(w, c, n, u, text, h, t, thick=11):
    """A number in seven strokes; c is the middle, n the way it looks, u its up."""
    s = np.cross(u, n) * -1.0                                         # to the right, as it is read
    for i, ch in enumerate(text):
        x = (i - (len(text) - 1) / 2) * h * 0.78; a = h * 0.25
        for on_it, (px, py, up_) in zip(DIG[ch], ((0, h / 2, 0), (-a, h / 4, 1), (a, h / 4, 1), (0, 0, 0), (-a, -h / 4, 1), (a, -h / 4, 1), (0, -h / 2, 0))):
            if on_it == "1":
                w.plate(c + s * (x + px) + u * py, n, u if up_ else s, (h * 0.13, thick, h * 0.36), t)


def king(w):
    """He has had his eyes open the whole time."""
    w.part = "king's face"
    def skin_(x, y, d):
        if d @ FACE < 0.10 or abs(x) > 0.74 or y > 0.62:
            return JADE if int(math.floor(d[1] * 9)) % 2 else W.BLUE
        if abs(math.fmod(abs(y - 0.02), 0.36) - 0.18) < 0.011 or abs(abs(x) - 0.40) < 0.010:
            return None                                              # a saw line
        return GOLD
    coat(w, skin_, 2500, 490)
    w.part = "eye that has been open the whole time"
    for e in (-1, 1):
        for s_, b in ((1, 0.085), (-1, 0.060)):
            w.rod([spot(FACE, e * (0.31 + 0.19 * t), 0.17 + s_ * b * math.cos(t * math.pi / 2) - 0.02 * t * e * e, 522)[0] for t in np.linspace(-1, 1, 9)], 20, 26, 24, RUBY, normal=FACE)
        c, n = spot(FACE, 0.31 * e, 0.175, 512)
        w.ring(c, n, 26, 17, 24, 9, W.BLUE); w.rod([spot(FACE, e * (0.10 + 0.44 * t), 0.335 + 0.045 * math.sin(math.pi * t), 526)[0] for t in np.linspace(0, 1, 9)], 26, 30, 28, GOLD, normal=FACE); w.rod([spot(FACE, e * (0.52 + 0.17 * t), 0.165 - 0.01 * t, 520)[0] for t in np.linspace(0, 1, 4)], 17, 22, 25, RUBY, normal=FACE)
    w.part = "nose"
    w.rod([spot(FACE, 0, 0.24, 520)[0], spot(FACE, 0, 0.06, 540)[0], spot(FACE, 0, -0.10, 566)[0]], 60, 50, 46, GOLD, normal=FACE, taper=lambda t: 0.75 + 0.7 * t)
    w.part = "mouth"
    for s_, y in ((1, -0.285), (-1, -0.355)):
        w.rod([spot(FACE, 0.20 * t, y + 0.032 * s_ * (1 - t * t) + 0.05 * t * t, 528)[0] for t in np.linspace(-1, 1, 9)], 25, 30, 25, RUBY if s_ > 0 else GOLD, normal=FACE)
    w.part = "headcloth"
    for row in range(15):
        y = 440 - 62 * row; wide = 90 + 11 * row if row < 11 else 210 - 34 * (row - 10); x0 = math.sqrt(max(250 ** 2, 505 ** 2 - y * y)) + 12
        for e in (-1, 1):
            m = max(1, int(round(wide / 62)))
            for q in range(m):
                x = x0 + wide * (q + 0.5) / m; w.plate(np.array([e * x, float(y), 190.0 - 0.30 * (x - x0)]), W.unit(Z + X * e * 0.30), UP, (wide / m * 0.94, 24, 57), JADE if row % 2 else W.BLUE)
            x = x0 + wide + 12; w.plate(np.array([e * x, float(y), 190.0 - 0.30 * (x - x0)]), W.unit(Z + X * e * 0.30), UP, (15, 28, 58), GOLD)
    w.part = "band on his forehead"
    w.rod([spot(FACE, 0.70 * t, 0.60 - 0.10 * t * t, 520)[0] for t in np.linspace(-1, 1, 15)], 44, 24, 50, RUBY, normal=FACE)
    w.part = "beard"
    for j in range(4):
        w.ring(spot(FACE, 0, -0.62, 500)[0] + FACE * 26 - UP * (40 * j), UP, 44 + 5 * j, 37, 24, 10, JADE if j % 2 else GOLD)
    w.part = "snake on his forehead"
    w.rod([spot(FACE, 0, 0.60, 540)[0], spot(FACE, 0, 0.68, 590)[0], spot(FACE, 0, 0.84, 610)[0]], 34, 22, 34, RUBY, normal=X)
    w.part = "sling"
    hook = UP * 860
    for a in (0.55, math.pi - 0.55, -0.55, math.pi + 0.55):
        w.rod([on_(a, 420, 380) + (hook - on_(a, 420, 380)) * t for t in np.linspace(0, 0.95, 9)], 17, 17, 52, RUBY, normal=on_(a, 0, 1))
    w.part = "hook"
    w.ring(hook, Z, 34, 24, 22, 11, GOLD)
    w.rod([UP * 900, UP * 1040], 46, 46, 44, GOLD, normal=Z)


def cliff(w):
    n = 34; r = np.random.default_rng(17)
    for j in range(12):
        y = -600 + 106 * j; R = min(1035, math.sqrt(1108 ** 2 - (abs(y) + 53) ** 2) - 18)
        for k in range(n):
            a = math.tau * (k + 0.5 * (j % 2)) / n
            if math.sin(a) > 0.72 or (j > 7 and math.sin(1.3 * k) + 0.5 * math.sin(2.9 * k) > 1.0 - 0.32 * (j - 7)):
                continue
            w.part = "block of the cliff"; o = on_(a, 0, 1); w.plate(on_(a, y, R), o, UP, (math.tau * R / n * 0.94, 24, 100), W.BLUE)
            if (k * 7 + j * 3) % 4 == 0 and abs(math.cos(a)) > 0.45:
                w.part = "number on the back"; number(w, on_(a, y, R - 21), -o, UP, str((k * 37 + j * 111) % 900 + 100)[:3], 56, (RUBY, GOLD, JADE)[(k + j) % 3])
    w.part = "sand"
    for R in range(90, 860, 88):
        m = int(math.tau * R / 106)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 88) % 2)) / m; w.plate(on_(a, FL - 14, R), UP, on_(a, 0, 1), (100, 16, 83), W.BLUE)


def kings(w):
    for q, a in enumerate((-0.02, -0.72, math.pi + 0.02, math.pi + 0.72)):
        c = on_(a, FL, 830); f = -on_(a, 0, 1); s = np.cross(UP, f); t = GOLD; w.part = "king who is waiting"
        for e in (-1, 1):
            for j in range(3):
                w.plate(c + f * 96 + s * 46 * e + UP * (40 + 76 * j), f, UP, (62, 46, 72), t)
            w.plate(c + f * 134 + s * 46 * e + UP * 14, UP, f, (62, 26, 60), t)
            for j in range(2):
                w.plate(c + f * (24 + 66 * j) + s * 46 * e + UP * 262, UP, f, (66, 48, 62), t)
            w.rod([c + s * 112 * e + UP * 500 - f * 6, c + s * 116 * e + UP * 390, c + s * 62 * e + UP * 304 + f * 50], 42, 44, 56, t, normal=f)
        for j in range(3):
            for e in (-1, 1):
                w.plate(c + UP * (330 + 74 * j) + s * 44 * e - f * 10, f, UP, (82, 62, 70), t if j < 2 else JADE)
        w.plate(c - f * 60 + UP * 160, f, UP, (180, 24, 300), W.BLUE)
        if q == 3:
            w.part = "number where his head goes"; number(w, c + UP * 566, f, UP, "214", 70, RUBY, 14); continue
        h = c + UP * 590; ball(w, h, 62, UP, t, 34, 14)
        for e in (-1, 1):
            for j in range(4):
                w.plate(h + s * (76 + 7 * j) * e + UP * (40 - 38 * j), f, UP, (34, 40, 34), JADE if j % 2 else W.BLUE)
            w.plate(h + f * 62 + s * 22 * e + UP * 10, f, s, (13, 13, 27), RUBY)
        for j in range(4):
            w.ring(h + UP * (66 + 34 * j), UP, (52, 60, 54, 34)[j], 31, 20, (12, 14, 12, 8)[j], RUBY)
    w.part = "baboon with its arms up"
    for k in range(15):
        a = math.pi / 2 + 0.95 + (math.tau - 1.9) * k / 14; c = on_(a, 560, 760); o = -on_(a, 0, 1); s = np.cross(UP, o)
        w.rod([c, c + UP * 58], 52, 46, 28, GOLD if k % 2 else RUBY, normal=o); ball(w, c + UP * 82, 24, UP, GOLD if k % 2 else RUBY, 16, 10)
        for e in (-1, 1):
            w.rod([c + UP * 50 + s * 28 * e, c + UP * 70 + s * 46 * e, c + UP * 112 + s * 48 * e], 14, 14, 30, GOLD if k % 2 else RUBY, normal=o)


def yard(w):
    r = np.random.default_rng(8)
    w.part = "piece laid out on the sand"
    m = 0
    for x in (-350, -200, 200, 350):
        for z in (470, 600, 730):
            if math.hypot(x, z) > 830:
                continue
            m += 1; c = np.array([float(x), FL + 34, float(z)]); up_ = W.unit(UP + Z * 0.35); w.part = "piece laid out on the sand"; w.plate(c, up_, X, (100, 44, 112), (W.BLUE, JADE)[m % 2]); w.part = "number on it"; number(w, c + up_ * 32, up_, W.unit(-Z + UP * 0.35), str(100 + 73 * m)[:3], 52, GOLD if m % 2 else RUBY)
    w.part = "his ear"
    c = np.array([40.0, FL + 74, 700.0]); w.rod([c + np.array([44 * math.cos(g) * (1 - 0.04 * g), 58 * math.sin(g), 0]) for g in np.linspace(-0.8, 3.9, 13)], 24, 30, 23, GOLD, normal=Z); w.rod([c + np.array([20 * math.cos(g) + 3, 26 * math.sin(g) + 6, 0]) for g in np.linspace(-0.4, 3.4, 6)], 14, 22, 18, RUBY, normal=Z)
    w.part = "man with a paintbrush"
    p, f, u, s = man(w, np.array([-90.0, FL, 760.0]), W.unit(X * 0.6 + Z * 0.7), JADE, 0.8, GOLD, ((0.8, 0.9), (0.4, -0.7)), W.BLUE); w.rod([p(110, 260, 50), p(150, 330, 50)], 11, 11, 40, RUBY, normal=u)
    w.part = "man with a long saw"
    for x, z, fx in ((-560, 300, 0.8), (570, 280, -0.8)):
        p, f, u, s = man(w, np.array([float(x), FL, float(z)]), W.unit(X * fx + Z * 0.5), RUBY, 1.05, GOLD, ((0.98, 0.2), (0.98, 0.0)), W.BLUE)
        for q in range(7):
            w.plate(p(120 + 24 * q, 196, 0), s, f, (26, 7, 22), JADE); w.plate(p(120 + 24 * q, 178, 0), s, u + f * 0.6, (10, 7, 15), JADE)
    w.part = "river coming up"
    for k in range(34):
        a = -0.45 - (math.pi - 0.9) * (k + 0.5) / 34
        for j in range(3):
            w.plate(on_(a, FL + 30 + 10 * math.sin(1.9 * k + 2 * j), 560 + 72 * j), W.unit(UP + on_(a, 0, 0.2 * math.sin(k + j))), on_(a + math.pi / 2, 0, 1), (66, 13, (560 + 72 * j) * (math.pi - 0.9) / 34 * 0.93), JADE)


def build(w):
    king(w)
    yard(w)
    kings(w)
    cliff(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "king's face", "eye that has been open the whole time", "nose", "mouth", "headcloth", "band on his forehead", "beard", "snake on his forehead", "sling", "hook", "block of the cliff", "number on the back", "sand", "king who is waiting", "number where his head goes", "baboon with its arms up", "piece laid out on the sand", "number on it", "his ear", "man with a paintbrush", "man with a long saw", "river coming up")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Roundtable", "membrane": "Nolongertired", "cytoplasm": ("Tomb", "streams"), "sky": "Pyramids"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Elephant", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Swallow", "element": "Charge", "count": 4},
    {"species": "StickInsect", "element": "Space", "count": 2},
]
HIVES = []
