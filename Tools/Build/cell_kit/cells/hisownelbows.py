"""The quietest room in the world, which is lined all over with spikes of foam."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "hisownelbows"
SEED = 5075
NAME = "He Can Hear His Own Elbows"
DESCRIPTION = "There is nothing in here to hear, and it is very loud. The walls are spikes, and the ceiling is spikes, and under the wire net that you stand on there are more spikes going down into the dark. Whatever noise you make goes in between them and does not come out. They shut a man in here at ten o'clock to see how long he could stand it. At one minute past ten he heard his heart. At four minutes past he heard his eyelids. Now he can hear his own elbows, and he does not like what they are saying. On Tuesday somebody dropped a pin, for science, and two people had to go home. There is a spider up in the corner who used to live in a railway station. She has never slept so well. She walks about on the tips of all eight feet so as not to spoil it. The core is the silence. It has been in here since they shut the door in 1971, and it is very shy, and it has one finger up. It only wants to say one thing. It is working out how to say it."
ORIGIN = {
    "maker": "a man who sold foam, and a man who had a noisy neighbour",
    "today": "if you can hear your eyelids then come out",
    "needs": "a round room with every bit of the wall and the ceiling covered in long pointed wedges, three one way and then three the other way like a basket, a floor of thin wires with more wedges below, one man on a wooden chair with his hands over his ears, a microphone on three legs pointing at him, a pin on a cushion under a glass dome, a loudspeaker with a sock in it, a tuning fork, a very thick door standing open a crack, a spider on tiptoe, and in the middle a big shy face with enormous ears, one finger up in front of its mouth",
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


def silence(w):
    """It is working out how to say it."""
    w.part = "silence"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.34 * e, y - 0.20) < 0.17 for e in (-1, 1)):
                return None
            if math.hypot((x) / 0.17, (y + 0.40) / 0.11) < 1:
                return None
            if any(math.hypot(x - 0.62 * e, y + 0.16) < 0.15 for e in (-1, 1)):
                return RUBY
        return W.BLUE if (int((d[1] + 2) * 9)) % 4 else JADE
    coat(w, skin_, 1300, 490)
    w.part = "big ear"
    for e in (-1, 1):
        o = X * 560 * e + UP * 60 + Z * 40
        n = W.unit(Z + X * 0.30 * e)
        u = W.unit(X * e - Z * 0.30)
        for q, (R, t, wd) in enumerate(((250, GOLD, 54), (188, RUBY, 46), (128, GOLD, 40), (70, JADE, 36))):
            m = max(8, int(math.tau * R / 58))
            for k in range(m):
                g = math.tau * (k + 0.5) / m
                if math.cos(g) < -0.62:
                    continue
                c = o + u * (R * 0.80 * math.cos(g)) + UP * (R * 1.12 * math.sin(g)) - n * (14 * q)
                if np.linalg.norm(c) < 505:
                    continue
                w.plate(c, n, W.unit(-u * 0.8 * math.sin(g) + UP * 1.12 * math.cos(g)), (wd, 26, math.tau * R / m * 0.90), t)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.34 * e, 0.20, [(88, 22, GOLD), (60, 24, W.BLUE), (30, 26, JADE)], 512)
        P = [spot(FACE, 0.34 * e + 0.19 * math.cos(g), 0.47 + 0.05 * math.sin(g) + 0.05 * e * math.cos(g), 520)[0] for g in np.linspace(0.15, math.pi - 0.15, 6)]
        w.rod(P, 30, 26, 36, RUBY, normal=FACE)
    w.part = "mouth"
    for q in range(12):
        g = math.tau * q / 12
        p, m = spot(FACE, 0.15 * math.cos(g), -0.40 + 0.09 * math.sin(g), 512)
        w.plate(p, m, X * -math.sin(g) + UP * math.cos(g) * 0.6, (24, 28, 34), RUBY)
    w.part = "finger"
    c = FACE * 640 - UP * 10
    w.rod([FACE * 690 - UP * 560 + X * 120, FACE * 690 - UP * 420 + X * 60, c - UP * 270 + X * 6, c - UP * 60], 92, 66, 50, GOLD, normal=FACE, taper=lambda t: 1.5 - 0.72 * t)
    w.plate(c - UP * 74 + FACE * 40, FACE, UP, (46, 14, 60), W.BLUE)
    for q in range(3):
        w.rod([FACE * 700 - UP * (400 + 62 * q) + X * 30, FACE * 748 - UP * (404 + 62 * q) - X * 50, FACE * 700 - UP * (410 + 62 * q) - X * 110], 54, 52, 44, GOLD, normal=UP)


def wedge(w, c, o, v, L, wd, h, t):
    """One spike: o points into the room, v lies along its edge."""
    s = np.cross(v, o)
    sl = math.hypot(h, wd / 2)
    for e in (-1, 1):
        f = W.unit(o * h - s * e * wd / 2)
        n = W.unit(o * wd / 2 + s * e * h)
        w.plate(c + o * h / 2 + s * e * wd / 4, n, v, (sl * 0.92, 11, L), t)


def foam(w):
    w.part = "wedge"
    A0, A1 = math.pi / 2 + 0.62, math.pi / 2 + math.tau - 0.62
    cols, rows = 23, 8
    for q in range(rows):
        y = -560 + 1120 * (q + 0.5) / rows
        r = min(1040, math.sqrt(1125 ** 2 - (abs(y) + 60) ** 2))
        for k in range(cols):
            a = A0 + (A1 - A0) * (k + 0.5) / cols
            o, v = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
            wd = (A1 - A0) * r / cols
            c = on_(a, y, r)
            flip = (k + q) % 2
            t = W.BLUE if (k * 5 + q * 3) % 11 else JADE
            for j in range(3):
                if flip:
                    wedge(w, c + UP * (j - 1) * 46, o, v, wd * 0.88, 44, 172, t)
                else:
                    wedge(w, c + v * (j - 1) * wd / 3, o, UP, 126, wd / 3.2, 172, t)
    w.part = "roof wedge"
    for s, y in ((1, 800), (-1, -930)):
        for i in range(-4, 5):
            for j in range(-4, 5):
                p = np.array([i * 172.0, 0.0, j * 172.0])
                R = math.hypot(p[0], p[2])
                H = math.sqrt(max(0, 1120 ** 2 - (R + 80) ** 2))
                if H < 640:
                    continue
                c = p + UP * s * min(H, 960)
                flip = (i + j) % 2
                v, u = (X, Z) if flip else (Z, X)
                t = (W.BLUE if (i * 3 + j * 7) % 9 else RUBY)
                for m in range(3):
                    wedge(w, c + u * (m - 1) * 54, -UP * s, v, 156, 50, 160, t)


def visitor(w):
    w.part = "net"                                                   # that you stand on
    for i in range(-11, 12):
        for ax, bx in ((X, Z), (Z, X)):
            s = i * 84.0
            m = math.sqrt(max(0, 930 ** 2 - s * s))
            for j in range(int(2 * m / 120)):
                p = ax * s + bx * (-m + 120 * (j + 0.5)) - UP * (600 if ax is X else 609)
                w.plate(p, UP, bx, (7, 7, 108), GOLD if ax is X else JADE)
    w.part = "man"
    c = np.array([-560.0, -590.0, 420.0])
    f = W.unit(np.array([0.5, 0, 0.7])); s = np.cross(UP, f)
    w.plate(c + UP * 104, UP, f, (104, 14, 96), GOLD)
    w.plate(c + UP * 200 - f * 54, f, UP, (100, 13, 60), GOLD)
    for e in (-1, 1):
        for g in (-1, 1):
            w.rod([c + UP * 96 + s * 44 * e + f * 40 * g, c + s * 50 * e + f * 46 * g], 15, 15, 44, GOLD, normal=f)
        w.rod([c + s * 22 * e + UP * 122, c + s * 28 * e + UP * 118 + f * 96, c + s * 30 * e + UP * 14 + f * 104], 36, 34, 44, RUBY, normal=s)
        w.rod([c + UP * 250 + s * 44 * e, c + UP * 262 + s * 100 * e + f * 20, c + UP * 326 + s * 48 * e], 28, 26, 38, JADE, normal=f)
    w.rod([c + UP * 122, c + UP * 262], 92, 58, 46, JADE, normal=f)
    ball(w, c + UP * 326, 44, UP, W.BLUE, 24, 12)
    w.part = "microphone"
    c = np.array([-330.0, -590.0, 720.0])
    for j in range(3):
        w.rod([c + UP * 150, c + on_(math.tau * j / 3, 0, 76)], 13, 13, 44, JADE, normal=UP)
    w.rod([c + UP * 150, c + UP * 280], 15, 15, 44, JADE, normal=X)
    ball(w, c + UP * 310, 36, UP, RUBY, 21, 11)
    w.part = "pin"                                                   # for science
    c = np.array([560.0, -590.0, 500.0])
    w.rod([c, c + UP * 130], 130, 130, 44, W.BLUE, normal=X)
    for q in range(3):
        w.ring(c + UP * (146 + 10 * q), UP, 70 - 20 * q, 38, 20, max(6, 13 - 3 * q), RUBY)
    w.rod([c + UP * 180, c + UP * 330], 13, 13, 36, W.BLUE, normal=X)
    ball(w, c + UP * 344, 19, UP, GOLD, 15, 9)
    for k in range(10):
        g = math.tau * k / 10
        w.rod([c + UP * 160 + on_(g, 0, 118), c + UP * 330 + on_(g, 0, 112), c + UP * 430 + on_(g, 0, 60), c + UP * 456 + on_(g, 0, 14)], 10, 8, 56, JADE, normal=on_(g, 0, 1))
    w.part = "fork"
    c = np.array([700.0, -590.0, 80.0])
    w.rod([c, c + UP * 170], 24, 24, 56, GOLD, normal=X)
    w.rod([c + UP * 420 - Z * 54, c + UP * 230 - Z * 54, c + UP * 176, c + UP * 230 + Z * 54, c + UP * 420 + Z * 54], 28, 24, 46, GOLD, normal=X)
    w.part = "spider"                                                # on the tips of all eight feet
    c = np.array([640.0, 330.0, 330.0])
    w.rod([c + UP * 260, c + UP * 40], 7, 7, 54, W.BLUE, normal=X)
    ball(w, c, 50, UP, RUBY, 24, 13)
    ball(w, c - UP * 70, 32, UP, RUBY, 20, 12)
    for e in (-1, 1):
        for j in range(4):
            d = W.unit(X * e + Z * (j - 1.5) * 0.55)
            w.rod([c - UP * 50 + d * 40, c + UP * 34 + d * 116, c - UP * 130 + d * 176], 13, 12, 42, GOLD, normal=W.unit(np.cross(d, UP)))


def build(w):
    silence(w)
    visitor(w)
    foam(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "silence", "big ear", "eye", "mouth", "finger", "wedge", "roof wedge", "net", "man", "microphone", "pin", "fork", "spider")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bud", "membrane": "Scales", "cytoplasm": ("Dust", "layers"), "sky": "Hush"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Silverfish", "element": "Mass", "count": 4},
    {"species": "Harvestman", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
