"""A stony hillside in Italy, in May 1944, at night, and somebody very large is carrying boxes."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "corporalbear"
SEED = 5183
NAME = "He Had to Be a Soldier or He Could Not Get on the Boat"
DESCRIPTION = "They found him in Persia, when he was about the size of a cat. A boy had him in a sack. The soldiers were Polish, and a long way from home, and they gave the boy some chocolate and a tin of beef for him. He drank milk out of a bottle. Then he found out about beer. He slept in with them, and he liked to wrestle, and he always won, and he learned how to work the shower, and there was never any hot water after that. He used to ride in the front of the lorry with one arm out of the window. When they were sent to Italy the man at the dock said, no animals. So they went away and thought, and they came back, and he had a name, and a number, and a rank, and he was on the list. The man looked at the list. He looked at him. He let him on. They had to carry boxes up a mountain, in the dark, with four big shells in each one, and it takes two men to lift one, and it was very loud. He watched them do it for a while. Then he stood up, and held out his arms. He never dropped any. He went to live in a zoo in Edinburgh when it was over, and if anybody spoke Polish he would sit up. The core is him. He would like to know where you want this."
ORIGIN = {
    "maker": "some soldiers a long way from home",
    "today": "if there are no animals on the boat then he is not one",
    "needs": "a steep hillside with terraces of stones and broken olive trees and a zigzag road, lorries with their lights painted over and a bear painted on the doors, soldiers in round flat helmets passing boxes up in a line, a stack of boxes as high as a house, tents, a tin bath and a shower on a pole that has been left on, mugs, searchlights crossing in the sky over a broken monastery on top of the hill, and in the middle the round face of a brown bear in a soldier's cap, being careful, with a long box held in both of his arms",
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


def bear(w):
    """He would like to know where you want this."""
    def skin_(x, y, d):
        if d @ FACE < 0:
            return RUBY if int(math.floor(8 * d[1])) % 2 else None
        if (x / 0.36) ** 2 + ((y + 0.24) / 0.29) ** 2 < 1:
            return GOLD
        return RUBY
    w.part = "round face"
    coat(w, skin_, 2400, 490)
    w.part = "muzzle"
    M = np.array([0.0, -120.0, 470.0])
    ball(w, M, 150, UP, GOLD, 40, 18, skip=lambda o: o[2] < -0.05, tall=0.85)
    w.part = "nose"
    c = M + Z * 158 + UP * 58
    for i, m in enumerate((5, 4, 3)):
        for k in range(m):
            w.plate(c + X * 25 * (k - (m - 1) / 2) - UP * 19 * i - Z * 6 * abs(k - (m - 1) / 2), Z, X, (17, 24, 22), JADE)
    w.part = "mouth"
    for e in (-1, 1):
        for k in range(6):
            g = (k + 0.5) / 6; w.plate(M + X * e * 100 * g + UP * (-38 - 34 * math.sin(math.pi * g)) + Z * (166 - 52 * g * g), Z + X * 0.6 * e * g, X + UP * e * (-0.9 + 1.7 * g), (13, 18, 21), RUBY)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.34 * e, 0.20, ((48, 20, W.BLUE), (28, 22, JADE)), 514)
        for k in range(6):
            g = k / 5; p, n = spot(FACE, e * (0.20 + 0.28 * g), 0.37 + 0.03 * math.sin(math.pi * g) - 0.05 * g, 518); w.plate(p, n, X, (17, 24, 28), GOLD)
    w.part = "ear"
    for e in (-1, 1):
        c = np.array([410.0 * e, 420.0, -20.0]); n = W.unit(Z + X * 0.25 * e)
        for R, t in ((104, RUBY), (72, RUBY), (40, GOLD)):
            w.ring(c, n, R, 30, 29, int(math.tau * R / 40), t)
    w.part = "soldier's cap"
    for j in range(5):
        R = (270, 262, 240, 196, 130)[j]; w.ring(np.array([40.0 + 8 * j, 465.0 + 46 * j, 30.0]), W.unit(UP + X * 0.12), R, 44, 20, int(math.tau * R / 56), JADE if j else GOLD)
    c = np.array([40.0, 510.0, 312.0]); w.ring(c, Z, 34, 14, 22, 10, GOLD); w.plate(c + Z * 4, Z, UP, (20, 14, 34), W.BLUE)
    w.part = "arm"
    for e in (-1, 1):
        P = [np.array([(500 + 40 * math.sin(math.pi * t)) * e * (1 - 0.42 * t), -330 - 170 * t, 60 + 540 * t]) for t in np.linspace(0, 1, 8)]
        for q in range(7):
            a, b = P[q], P[q + 1]; ax = b - a; L = float(np.linalg.norm(ax)); R = 88 - 4 * q; w.ring((a + b) / 2, ax, R, L * 0.9, 24, 14, RUBY)
        for k in range(4):
            w.plate(P[-1] + X * (-40 + 27 * k) + Z * 62 + UP * 40, Z, UP, (15, 16, 52), GOLD)
    w.part = "long box"
    c = np.array([0.0, -430.0, 640.0])
    pan(w, c + UP * 62, UP, X, 560, 150, GOLD, 80, 14); pan(w, c + Z * 80, Z, X, 560, 112, GOLD, 80, 14)
    for x in (-210, 210):
        w.plate(c + X * x + Z * 94, Z, UP, (34, 14, 118), JADE)
    for q in range(4):
        w.ring(c + X * (-96 + 64 * q) + Z * 96, Z, 21, 12, 13, 8, W.BLUE)


def hill(w):
    n = 40
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1)
        if math.sin(a) > 0.74:
            continue
        for j in range(9):
            y = -640 + 100 * j; R = 700 + 42 * j + 14 * math.sin(3 * a + j)
            if math.hypot(R + 30, abs(y) + 55) > 1122:
                R = math.sqrt(1122 ** 2 - (abs(y) + 55) ** 2) - 30
            top_ = y > 60 + 170 * math.sin(2 * a + 0.6)
            if top_ and j > 6:
                continue
            w.part = "terrace"; w.plate(on_(a, y, R), o + UP * -0.1, UP, (math.tau * R / n * 0.94, 20, 72 if j % 2 else 88), W.BLUE)
            if j % 2 == 0:
                w.part = "path"; w.plate(on_(a, y + 52, R + 14), UP, o, (math.tau * R / n * 0.94, 13, 62), JADE if (j == 4) else W.BLUE)
    w.part = "broken olive tree"
    for q in range(8):
        a = 0.45 - q * (math.pi + 0.9) / 7; y = 60 + 100 * (q % 2); c = on_(a, y, 890); w.rod([c, c + UP * 90 - on_(a, 0, 20), c + UP * 170 + X * 24], 26, 24, 44, GOLD, normal=on_(a, 0, 1), taper=lambda t: 1.2 - 0.5 * t)
        for k in range(5):
            g = 1.3 * k + q; w.rod([c + UP * 150, c + UP * (220 + 14 * k) + on_(g, 0, 60)], 12, 11, 34, GOLD if k % 2 else JADE, normal=on_(g, 0, 1))
    w.part = "broken monastery"
    for i in range(-5, 6):
        h = (5, 3, 4, 2, 5, 6, 4, 2, 5, 3, 4)[i + 5]
        for j in range(h):
            if j == 2 and i % 2:
                continue
            w.plate(np.array([92.0 * i, 440 + 66 * j, -700 - 8 * abs(i) + 60 * (abs(i) / 5) ** 2 * 3]), Z, UP, (86, 20, 61), W.BLUE if (i + j) % 4 else GOLD)
    w.part = "searchlight"
    for x0, x1 in ((-560, 330), (560, -330), (-200, -640)):
        a, b = np.array([float(x0), 260.0, -760.0]), np.array([float(x1), 880.0, -420.0]); w.rod([a + (b - a) * t for t in np.linspace(0, 1, 14)], 30, 8, 54, JADE, normal=Z, taper=lambda t: 0.5 + 1.2 * t)
    w.part = "road"
    for R in range(80, 700, 84):
        m = int(math.tau * R / 98)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 84) % 2)) / m; w.plate(on_(a, FL - 13, R), UP, on_(a, 0, 1), (92, 15, 79), W.BLUE)


def camp(w):
    for x, z, fx, fz, h in ((-430, 660, -0.8, 0.2, ((0.9, 0.1), (0.9, 0.1))), (-620, 440, -0.3, 0.6, ((0.9, 0.3), (0.9, 0.3))), (430, 660, 0.8, 0.2, ((0.9, 0.1), (0.9, 0.1))), (610, 440, 0.2, 0.6, ((0.9, 0.5), (0.9, 0.5)))):
        w.part = "soldier passing a box"; p, f, u, s = man(w, np.array([float(x), FL, float(z)]), W.unit(X * fx + Z * fz), JADE, 0.95, GOLD, h, JADE)
        for R in (22, 58):
            w.ring(p(0, 322 + (8 if R == 22 else 0), 0), u, R, 9, 36, max(7, R // 5), JADE)
        w.part = "box"; b = p(128, 206 + 90 * h[0][1], 0); pan(w, b + u * 34, u, s, 170, 66, GOLD, 58, 11); pan(w, b + f * 36, f, s, 170, 58, GOLD, 58, 11)
    w.part = "stack of boxes"
    for i in range(3):
        for j in range(4 - i):
            c = np.array([700.0 - 30 * i, FL + 40 + 82 * i, -60.0 - 150 * j + 75 * -i + 90]); pan(w, c - X * 42, -X, Z, 138, 70, GOLD, 70, 12); w.plate(c + UP * 40, UP, Z, (78, 11, 138), GOLD); w.plate(c - X * 52, -X, UP, (17, 10, 72), RUBY)
    w.part = "lorry with a bear on the door"
    c = np.array([-690.0, FL, 10.0]); f = W.unit(Z); s = X
    pan(w, c + UP * 130 + s * 74, s, f, 300, 92, JADE, 75, 14); pan(w, c + UP * 180 , UP, f, 300, 140, JADE, 75, 12)
    pan(w, c + UP * 120 + f * 158, f, s, 150, 120, JADE, 60, 14)
    for z in (-100, 100):
        w.ring(c + UP * 50 + s * 78 + f * z, s, 46, 24, 20, 13, RUBY); w.ring(c + UP * 50 + s * 78 + f * z, s, 16, 24, 14, 6, GOLD)
    ball(w, c + UP * 136 + s * 92 + f * 60, 24, UP, GOLD, 14, 8)
    for e in (-1, 1):
        w.plate(c + UP * 164 + s * 92 + f * (60 + 20 * e), s, UP, (15, 9, 15), GOLD); w.ring(c + UP * 100 + f * 172 + s * 48 * e, f, 17, 12, 9, 8, GOLD)
    w.part = "shower that has been left on"
    c = np.array([170.0, FL, 770.0]); w.rod([c, c + UP * 190, c + UP * 208 + X * 40, c + UP * 190 + X * 66], 11, 11, 42, GOLD, normal=Z); w.ring(c + UP * 182 + X * 70, UP, 20, 10, 18, 8, GOLD)
    for q in range(9):
        w.rod([c + UP * 168 + X * (54 + 4 * (q % 9)) + Z * (8 * (q % 3) - 8), c + UP * 40 + X * (36 + 8 * q) + Z * (20 * (q % 3) - 20)], 5, 5, 27, JADE, normal=Z)
    w.ring(c + UP * 20 + X * 66, UP, 62, 38, 10, 16, W.BLUE)


def build(w):
    bear(w)
    camp(w)
    hill(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "round face", "muzzle", "nose", "mouth", "eye", "ear", "soldier's cap", "arm", "long box", "terrace", "path", "broken olive tree", "broken monastery", "searchlight", "road", "soldier passing a box", "box", "stack of boxes", "lorry with a bear on the door", "shower that has been left on")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Mountaintop", "membrane": "Oneofeach", "cytoplasm": ("Hibernation", "layers"), "sky": "Nearlygotone"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Bear", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Longhorn", "element": "Space", "count": 4},
]
HIVES = []
