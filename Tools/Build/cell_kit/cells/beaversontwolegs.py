"""The moon, in August 1835, as it was in a newspaper in New York for a week."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "beaversontwolegs"
SEED = 5170
NAME = "The Beavers Carry Their Babies in Their Arms"
DESCRIPTION = "It said that a very famous astronomer had gone to Africa with a very big telescope, and he had looked at the moon, and there were people on it. It cost a penny. On the Tuesday there was a beach, and some goats that were blue, with one horn. On the Wednesday there were beavers who walked about on two legs, and they lived in huts, and there was smoke, so they had got fire. On the Thursday there were the people. They were four feet high, and they had copper hair, and wings like a bat, and they were talking to each other, and waving their hands about. They seemed to be having a nice time. There was a lake, and there were amethysts as high as a church, and there was a temple made of sapphire with a gold roof, and nobody knew what it was for. Everybody in New York read it. Some ladies had a collection to send them some Bibles. Two professors came on the train to see the rest of the notes, and they were sent from one office to another one all day. Then on the last day it said that somebody had left the telescope facing the sun, and it had burned a hole in the wall. The astronomer thought that it was very funny. After a bit he got rather tired of it. The core is the copper globe on the roof of the temple. It is in the paper. The bat people would like to say that they never saw a reporter."
ORIGIN = {
    "maker": "a newspaper that wanted to sell some more newspapers",
    "today": "if it is in the paper then it has got a picture",
    "needs": "a valley on the moon with violet crystals as tall as churches growing out of the walls, a lake with a beach, people with bat wings sitting about in groups and one flying over with its arms out, beavers walking on their hind legs with babies in their arms, a round hut with smoke, small goats with one horn, a round blue temple with pillars all open at the sides and a roof like flames made of gold, the earth hanging in the sky with a telescope looking at them, and in the middle, on the temple, an enormous copper globe wrapped in golden flames",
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



FL = -690.0


def globe(w):
    """It is in the paper."""
    w.part = "copper globe"
    rows = 20
    for i in range(rows):
        la = -1.45 + 2.9 * (i + 0.5) / rows; m = max(6, int(math.tau * 494 * math.cos(la) / 72))
        for k in range(m):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / m); w.plate(d * 494, d, np.cross(UP, d), (68, 15, math.tau * 494 * math.cos(la) / m * 0.94), RUBY if (i % 5) else W.BLUE)
    w.part = "gold flame"
    for ring_, (la0, m, L, off) in enumerate(((-0.62, 14, 0.95, 0.0), (-0.05, 14, 0.95, 0.5), (0.55, 11, 0.85, 0.0))):
        for k in range(m):
            a0 = math.tau * (k + off) / m; P = []
            for t in np.linspace(0, 1, 9):
                la = la0 + L * t; a = a0 + 0.17 * math.sin(4.2 * t + k) * (0.4 + t); P.append(at(la, a) * (516 + 100 * t ** 1.6))
            w.rod(P, 74, 17, 54, GOLD if (k + ring_) % 3 else JADE, normal=lambda p: W.unit(p), taper=lambda t: 1.2 * math.sin(math.pi * (0.16 + 0.80 * t)) ** 0.8 + 0.08)
    w.part = "tip of the flames"
    for k in range(5):
        a = math.tau * k / 5; w.rod([on_(a, 560, 70), on_(a + 0.5, 640, 50), on_(a + 1.0, 730, 12)], 40, 17, 46, GOLD, normal=on_(a, 0, 1), taper=lambda t: 1.2 - 0.8 * t)


def temple(w):
    w.part = "sapphire pillar"
    for k in range(12):
        a = math.tau * (k + 0.5) / 12
        for j in range(3):
            c = on_(a, -628 + 66 * j, 500); w.ring(c, UP, 34, 60, 17, 8, JADE)
    w.part = "roof of the temple"
    for R, y in ((330, -500), (420, -480), (510, -456), (585, -438)):
        m = int(math.tau * R / 84)
        for k in range(m):
            a = math.tau * k / m
            if math.hypot(R - 40, y) < 498:
                continue
            w.plate(on_(a, y, R), W.unit(UP + on_(a, 0, 0.25)), on_(a + math.pi / 2, 0, 1), (76, 17, math.tau * R / m * 0.93), GOLD if R > 580 else JADE if k % 2 else W.BLUE)
    w.part = "step"
    for R, y in ((590, FL + 12),):
        for k in range(40):
            a = math.tau * k / 40; w.plate(on_(a, y, R), UP, on_(a + math.pi / 2, 0, 1), (76, 24, 88), W.BLUE)


def valley(w):
    r = np.random.default_rng(14)
    w.part = "rock of the moon"
    cr = [W.unit(r.normal(0, 1, 3)) for _ in range(26)]
    for d in W.fibonacci(1500):
        if d @ Z > 0.76 or d[1] < -0.62 or d[1] > 0.52 + 0.14 * math.sin(5 * math.atan2(d[2], d[0])):
            continue
        near = max(float(d @ c) for c in cr); R = 1060 - 70 * abs(math.sin(4 * d[0] + 3 * d[1]) * math.sin(5 * d[2])) + (28 if near > 0.985 else 0); w.plate(d * R, W.unit(d + 0.2 * r.normal(0, 1, 3)), np.cross(d, UP), (84, 20, 86), JADE if 0.975 < near < 0.985 else W.BLUE)
    w.part = "amethyst as high as a church"
    for q in range(34):
        a = math.pi / 2 + 0.80 + (math.tau - 1.6) * (q + 0.5) / 34 + 0.05 * math.sin(7 * q); big = q % 3 == 0; L = (560 if big else 250) + 150 * r.random(); c = on_(a, FL + 10, 900 if big else 800 + 50 * math.sin(3 * q)); d = W.unit(UP + on_(a, 0, -0.13 - 0.16 * r.random()) + on_(a + math.pi / 2, 0, 0.4 * (r.random() - 0.5))); R = 52 if big else 30
        m = 6; s, v = W.tangent_pair(d); nseg = max(2, int(L / 110))
        for k in range(m):
            g = math.tau * k / m; o = s * math.cos(g) + v * math.sin(g)
            for z in range(nseg):
                w.plate(c + d * L * (z + 0.5) / nseg + o * R, o, d, (R * 1.02, 13, L / nseg * 0.95), RUBY if (k + q) % 3 else JADE)
            w.plate(c + d * (L + R * 0.8) + o * R * 0.5, W.unit(o + d * 0.55), d - o * 0.55, (R * 0.72, 11, R * 1.5), RUBY)
    w.part = "beach and lake"
    for R in range(660, 860, 66):
        m = int(math.tau * R / 88)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 66) % 2)) / m; wet = math.sin(a) > 0.1 + 0.2 * math.sin(3 * a); w.plate(on_(a, FL - 14 - (9 if wet else 0) + 6 * math.sin(3 * k), R), W.unit(UP + 0.05 * r.normal(0, 1, 3)), on_(a, 0, 1), (82, 14, 62), JADE if wet and (k + R // 66) % 2 else W.BLUE)


def folk(w):
    def bat(c, f, up, k, t, spread=1.0, sit=True):
        f = W.unit(f); up = W.unit(up - f * float(up @ f)); s = np.cross(up, f)
        w.part = "bat person"
        for j in range(2):
            w.plate(c + up * (54 + 44 * j) * k, f, up, (54 * k, 40 * k, 42 * k), t)
        ball(w, c + up * 142 * k, 32 * k, up, t, 20 * k, 11)
        for e in (-1, 1):
            w.plate(c + up * 146 * k + f * 34 * k + s * 12 * k * e, f, up, (9, 9, 12), W.BLUE); w.plate(c + up * 176 * k + s * 24 * k * e, f, up + s * 0.4 * e, (18 * k, 11, 30 * k), GOLD)
            if sit:
                w.rod([c + s * 20 * k * e + up * 26 * k, c + s * 24 * k * e + f * 70 * k + up * 24 * k, c + s * 24 * k * e + f * 84 * k - up * 14 * k], 22 * k, 22 * k, 34 * k, t, normal=s)
            else:
                w.rod([c + s * 18 * k * e + up * 24 * k, c + s * 26 * k * e - up * 60 * k - f * 20 * k], 22 * k, 22 * k, 36 * k, t, normal=f)
            w.rod([c + up * 100 * k + s * 34 * k * e, c + up * 104 * k + s * 62 * k * e + f * 40 * k, c + up * (150 if e > 0 else 120) * k + s * 70 * k * e + f * 74 * k], 15 * k, 15 * k, 32 * k, t, normal=up)
            w.part = "wing"
            root = c + up * 112 * k + s * 26 * k * e - f * 26 * k
            for q in range(4):
                g = (0.95 - 0.52 * q) * (1 if spread > 0.6 else 1); d = W.unit(s * e * math.cos(g) * spread + up * math.sin(g) - f * 0.25); L = (190 - 16 * q) * k; w.rod([root + d * 14, root + d * L * 0.5, root + d * L], 9, 9, 52 * k, GOLD, normal=f)
                if q < 3:
                    g2 = g - 0.26; d2 = W.unit(s * e * math.cos(g2) * spread + up * math.sin(g2) - f * 0.25)
                    for z in range(3):
                        w.plate(root + d2 * L * (0.34 + 0.24 * z), f, d2, (L * 0.44 * (0.34 + 0.24 * z), 7, L * 0.22), JADE)
            w.part = "bat person"
    bat(np.array([-430.0, FL + 6, 560.0]), X * 0.7 + Z * 0.7, UP, 1.45, RUBY, 1.0); bat(np.array([440.0, FL + 6, 560.0]), -X * 0.7 + Z * 0.7, UP, 1.45, RUBY, 1.0)
    bat(np.array([-690.0, FL + 6, 210.0]), X * 0.9 + Z * 0.4, UP, 1.3, RUBY, 0.9); bat(np.array([700.0, FL + 6, 190.0]), -X * 0.9 + Z * 0.4, UP, 1.3, RUBY, 0.9)
    bat(np.array([-560.0, 420.0, 330.0]), X * 0.5 + Z * 0.8, UP + X * 0.35, 1.5, RUBY, 1.1, False); bat(np.array([600.0, 520.0, 60.0]), -X * 0.4 + Z * 0.9, UP - X * 0.3, 1.4, RUBY, 1.1, False)
    for x, z, a in ((-120, 780, 0.9), (130, 790, 2.1)):
        w.part = "beaver on two legs"; c = np.array([float(x), FL, float(z)]); f = on_(a, 0, 1); s = np.cross(UP, f); w.rod([c + UP * 18, c + UP * 110], 74, 66, 32, GOLD, normal=f, taper=lambda t: 1.1 - 0.3 * t); ball(w, c + UP * 146 + f * 8, 38, UP, GOLD, 22, 12); w.plate(c + UP * 132 + f * 50, f, UP, (24, 13, 20), RUBY); w.plate(c + UP * 112 + f * 50, f, UP, (15, 9, 17), W.BLUE); w.rod([c - f * 50 + UP * 14, c - f * 130 + UP * 10], 54, 11, 36, RUBY, normal=UP)
        for e in (-1, 1):
            w.plate(c + UP * 156 + f * 44 + s * 15 * e, f, UP, (9, 9, 11), W.BLUE); w.rod([c + UP * 100 + s * 36 * e, c + UP * 78 + s * 40 * e + f * 34, c + UP * 74 + s * 16 * e + f * 60], 16, 16, 28, GOLD, normal=UP)
        w.part = "baby in its arms"; ball(w, c + UP * 92 + f * 74 + s * 16, 19, UP, JADE, 12, 9); w.rod([c + UP * 84 + f * 72 + s * 4, c + UP * 80 + f * 70 - s * 34], 26, 24, 22, JADE, normal=UP)
    w.part = "goat with one horn"
    for x, z, a in ((-260, 700, 0.3), (290, 700, 2.9), (0, 720, 1.2)):
        c = np.array([float(x), FL, float(z)]); f = on_(a, 0, 1); s = np.cross(UP, f)
        for a_ in (-1, 1):
            for b_ in (-1, 1):
                w.rod([c + f * 30 * a_ + s * 13 * b_ + UP * 4, c + f * 30 * a_ + s * 13 * b_ + UP * 50], 11, 11, 22, JADE, normal=f)
        w.rod([c - f * 38 + UP * 66, c + f * 36 + UP * 70], 36, 34, 36, JADE, normal=UP); w.rod([c + f * 42 + UP * 82, c + f * 60 + UP * 112], 22, 22, 26, JADE, normal=s); w.plate(c + f * 78 + UP * 116, UP, f, (21, 21, 32), JADE); w.rod([c + f * 66 + UP * 132, c + f * 76 + UP * 186], 11, 11, 27, GOLD, normal=s, taper=lambda t: 1.2 - 0.6 * t)
    w.part = "earth in the sky"
    c = np.array([-330.0, 840.0, -260.0]); ball(w, c, 104, UP, JADE, 32, 13); w.ring(c, W.unit(X * 0.4 + UP), 128, 9, 11, 30, GOLD)


def build(w):
    globe(w)
    temple(w)
    folk(w)
    valley(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "copper globe", "gold flame", "tip of the flames", "sapphire pillar", "roof of the temple", "step", "rock of the moon", "amethyst as high as a church", "beach and lake", "bat person", "wing", "beaver on two legs", "baby in its arms", "goat with one horn", "earth in the sky")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Constellation", "cytoplasm": ("Spaceflight", "streams"), "sky": "Donotlookround"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Beaver", "element": "Mass", "count": 4},
    {"species": "Flittermouse", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Bison", "element": "Space", "count": 4},
]
HIVES = []
