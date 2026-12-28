"""The bottom of a very deep lake, looking up, on a fine Sunday in the season."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, box, eye, floor, limb, seen, stare

KEY = "neverseenone"
SEED = 2753
NAME = "She Has Never Seen One Herself"
DESCRIPTION = "There are nine boats. There are always more when it is sunny. She can see the undersides of all of them, and a good many lines coming down, and a thing on a wire that goes ping. The core is the monster. She has lived in this lake for one thousand five hundred years, and in all that time she has never once seen anybody. She has heard about them. Her aunt saw one. It was a long way off, in bad light, and it was standing up on its hind legs. Her aunt was never quite the same. There are people who say that it was only a log. She does not say that she believes in them. She does not say that she does not. She keeps an open mind. But every now and then, on a still evening, she puts her head up, just for a moment, to look. And every time there is the most terrible screaming, and a splash, and when she has got the water out of her eyes there is nothing there."
ORIGIN = {
    "maker": "a deep lake, and a photograph out of focus",
    "today": "there are two sides to every sighting",
    "needs": "dark green water with the round bottoms of nine little boats on the bright skin overhead, lines and hooks and a camera hanging down, three humps, and a long shy neck with the core for a face",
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


def surface(w):
    """She can see the undersides of all of them."""
    w.part = "skin"
    y = 700
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 84 * (i + 0.5 * (j % 2)), 84 * j
            h = y + 20 * math.sin(i * 0.9) + 20 * math.cos(j * 0.8 + i * 0.3)
            if x * x + z * z + h * h > 1150 ** 2:
                continue
            if any(math.hypot((x - a) / 110, (z - b) / 62) < 1.0 for a, b, _ in BOATS):
                continue
            w.plate(np.array([x, h, z]), W.unit(np.array([-0.2 * math.cos(i * 0.9), 1, 0.2 * math.sin(j * 0.8)])), X, (76, 10, 76), JADE if (i * 2 + j * 3) % 7 == 0 else W.BLUE)


BOATS = [(-560, 300, 0.3), (-300, -120, -0.4), (120, 420, 0.1), (520, 200, 0.8), (380, -330, -0.2), (-130, -560, 0.5), (-700, -240, 1.1), (720, -230, 0.0), (0, 60, -0.9)]


def boats(w):
    """There are always more when it is sunny."""
    for k, (x, z, turn) in enumerate(BOATS):
        c = np.array([x, 700.0, z])
        f = X * math.cos(turn) + Z * math.sin(turn)
        s = np.cross(UP, f)
        team = (RUBY, GOLD, RUBY, GOLD)[k % 4]
        w.part = "boat"
        for i in range(-4, 5):
            half = 62 * math.sqrt(max(0.03, 1 - (i / 4.6) ** 2))
            for j in range(-2, 3):
                a = j * 0.52
                q = c + f * 30 * i + s * half * math.sin(a) * 1.05 - UP * half * 0.80 * math.cos(a)
                if np.linalg.norm(q) < 1165:
                    w.plate(q, W.unit(s * math.sin(a) - UP * math.cos(a) + f * 0.15 * i / 4), f, (half * 0.47, 10, 28), team if j else JADE)
        w.part = "line"                                         # and a good many lines coming down
        for e in (-1, 1):
            if (k + e) % 3 == 0:
                continue
            top = c + f * 90 * e + s * 70
            long = 260 + 120 * ((k * 3 + e) % 4)
            pts = [top - UP * (40 + long * t) + X * 16 * math.sin(4 * t + k) for t in np.linspace(0, 1, 7)]
            if min(np.linalg.norm(p) for p in pts) < 520 or max(np.linalg.norm(p) for p in pts) > 1150:
                continue
            w.rod(pts, 9, 9, 42, W.BLUE, normal=Z)
            b = pts[-1]
            w.part = "hook"
            if (k + e) % 2:
                w.ring(b - UP * 26 + X * 18, Z, 20, 10, 9, 10, GOLD, fill=0.7)
            else:                                               # a thing on a wire that goes ping
                box(w, b - UP * 40, X, UP, Z, (74, 52, 48), RUBY)
                w.ring(b - UP * 40 + W.unit(-b) * 38, W.unit(-b), 17, 10, 12, 10, GOLD, fill=0.95)
            w.part = "line"


def body(w):
    """She keeps an open mind."""
    w.part = "neck"
    way = [np.array(p, float) for p in ((0, -400, -210), (60, -560, -330), (250, -640, -380), (430, -560, -330))]
    limb(w, way, 132, JADE, 46, lambda t: 0.80 + 0.45 * t)
    for k, (x, z, r) in enumerate(((560, -200, 190), (640, 120, 150), (560, 400, 110))):
        c = np.array([x, -660.0 - 26 * k, z])
        if np.linalg.norm(c) + 60 < 1165:
            w.part = "hump"
            ball(w, c, r, UP, JADE, 46, 13, tall=1.25, skip=lambda o, c=c, r=r: o[1] < -0.35 or np.linalg.norm(c + o * r * 1.2) > 1155)
            w.part = "fin"
            for i in range(4):
                w.plate(c + UP * (r * 1.25 + 12 + 24 * i), Z, X, (22, 16, 104 - 25 * i), GOLD)
    w.part = "bed"
    for i in range(26):
        g = 2.4 * i
        d = at(-0.98 - 0.35 * ((i * 7) % 10) / 10, g)
        ball(w, d * 1070, 54 + 12 * (i % 4), UP, W.BLUE if i % 4 else RUBY, 34, 10, tall=0.7)
    w.part = "weed"
    for i in range(15):
        d = at(-0.86, math.tau * (i + 0.3) / 15)
        if d @ Z > 0.55:
            continue
        b = d * 1080
        pts = [b + UP * 62 * k + np.cross(UP, W.unit(d)) * 30 * math.sin(1.1 * k + i) for k in range(7 + i % 3)]
        for a, c in zip(pts, pts[1:]):
            w.plate((a + c) / 2, W.unit(d), W.unit(c - a), (26, 9, 58), JADE if i % 2 else RUBY)


def ping(w):
    """That goes ping."""
    w.part = "ping"
    c = np.array([-560.0, 330.0, 200.0])
    for k in range(4):
        r = 90 + 74 * k
        for i in range(-5, 6):
            g = -0.95 + 0.14 * i
            d = np.array([math.cos(g), math.sin(g), 0.25])
            q = c + W.unit(d) * r
            if np.linalg.norm(q) > 520:
                w.plate(q, W.unit(d), W.unit(np.cross(Z, d)), (13, 9, 0.14 * r * 0.93), GOLD)


def monster(w):
    """She has heard about them."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, Z, UP, 0.38 * e, 0.20, ((22, RUBY, 38), (60, W.BLUE, 34), (84, GOLD, 16)))
        for k in range(3):
            p, d = spot(Z, (0.28 + 0.10 * k) * e, 0.43 - 0.02 * abs(k - 1), 498)
            w.plate(p, Z, W.unit(UP - X * 0.32 * (k - 1) * e), (10, 10, 44), RUBY)
        limb(w, [W.unit(UP * 0.84 - X * 0.42 * e) * 440, W.unit(UP * 0.84 - X * 0.46 * e) * 540], 19, JADE, 27)
        ball(w, W.unit(UP * 0.84 - X * 0.46 * e) * 562, 32, UP, GOLD, 19, 9)
        p, d = spot(Z, 0.10 * e, -0.13, 480)
        w.plate(p, d, UP, (20, 16, 26), RUBY)
    arc(w, Z, UP, [(-0.34, -0.30), (-0.17, -0.37), (0.0, -0.39), (0.17, -0.37), (0.34, -0.30)], 24, 18, RUBY)
    w.part = "spot"
    for i, d in enumerate(W.fibonacci(34)):
        if d @ Z < 0.55:
            a, b = W.tangent_pair(d)
            w.plate(d * 470, d, a, (62, 14, 62), GOLD if i % 2 else RUBY)


def build(w):
    monster(w)
    body(w)
    boats(w)
    ping(w)
    surface(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ Z > -0.1 else GOLD if d[1] > 0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "spot", "boat", "hook", "line", "neck", "fin", "hump", "ping", "weed", "skin", "bed")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Divingbell", "membrane": "Submarinecut", "cytoplasm": ("Downscope", "layers"), "sky": "Harbour"}
FLORA = [
    {"species": "Cattail", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.55},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Reed", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Pike", "element": "Mass", "count": 4},
    {"species": "Plesiosaur", "element": "Time", "count": 2},
    {"species": "Swan", "element": "Charge", "count": 4},
    {"species": "Salamander", "element": "Space", "count": 4},
    {"species": "Backswimmer", "element": "Mass", "count": 3},
]
HIVES = []
