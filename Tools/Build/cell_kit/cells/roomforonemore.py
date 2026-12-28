"""The top half of a sailor's arm, where everybody that he ever loved is written down."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, eye, floor, limb, loose, picture, seen, stare, turned

KEY = "roomforonemore"
SEED = 2591
NAME = "There Is Room for One More Name"
DESCRIPTION = "He was nineteen, and it was Sue, and it was for ever. That is Sue, over there. You can still see it if you know. Then it was Jo, and it was for ever with Jo as well, for the best part of a summer. There is an anchor, because everybody has one. There is a swallow for the first five thousand miles. The core is the heart. It was the first one that he had done, and it is the best, and it has an arrow in it. It has been out in all weathers. It used to be higher up. It does not mind about the names. It says that he meant it every time. There is a ribbon at the bottom, and it is the only one that has never had a line put through it, and he goes to see her on Sundays, and she says, what have you done to your lovely arms. She has not seen that it is her. She has not got her glasses on."
ORIGIN = {
    "maker": "a needle, a needle and a half of rum, and a rainy afternoon in port",
    "today": "he meant it every time",
    "needs": "a wall of skin with ink on it: an anchor, a swallow, a ship and two ribbons with a name crossed out on each, a ribbon that says MUM, and the core for the heart with an arrow through it",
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

ZOOM = 0.70

FONT = {"M": ("10001", "11011", "10101", "10001", "10001"), "U": ("1001", "1001", "1001", "1001", "0110"), "S": ("0111", "1000", "0110", "0001", "1110"),
        "E": ("1111", "1000", "1110", "1000", "1111"), "P": ("1110", "1001", "1110", "1000", "1000"), "A": ("0110", "1001", "1111", "1001", "1001"),
        "T": ("11111", "00100", "00100", "00100", "00100"), "J": ("0011", "0001", "0001", "1001", "0110"), "O": ("0110", "1001", "1001", "1001", "0110"),
        "N": ("10001", "11001", "10101", "10011", "10001")}


def letter(word, x, y, size):
    """Is there ink here? Counted from the middle of the word."""
    rows = [".".join(FONT[c][r] for c in word).replace(".", "0") for r in range(5)]
    i, j = math.floor(x / size + len(rows[0]) / 2), math.floor(2.5 - y / size)
    return 0 <= j < 5 and 0 <= i < len(rows[0]) and rows[j][i] == "1"


def ribbon(x, y, cx, cy, half, word, bend, struck):
    """One with a name on it. Answers what is there, or None."""
    x, y = x - cx, y - cy
    y -= bend * (x / half) ** 2
    if abs(x) < half and abs(y) < 0.165:
        if struck and abs(y - 0.24 * x) < 0.030 and abs(x) < half * 0.85:
            return "struck", GOLD
        if letter(word, x, y, 0.050):
            return "name", RUBY
        return "edge" if abs(y) > 0.13 else "ribbon", JADE if abs(y) > 0.13 else W.BLUE
    for e in (-1, 1):                                           # and its two tails
        t = x * e - half
        if 0 <= t < 0.17 and abs(y + 0.10) < 0.12 and not (t > 0.09 and abs(y + 0.10) < (t - 0.09) * 0.9):
            return "edge", JADE
    return None


def anchor(x, y):
    """Because everybody has one."""
    x, y = (x + 1.32) / 0.92, (y - 0.42) / 0.92
    if abs(math.hypot(x, y - 0.44) - 0.085) < 0.036:
        return "anchor", JADE
    if abs(x) < 0.042 and -0.40 < y < 0.36 or abs(y - 0.25) < 0.036 and abs(x) < 0.21:
        return "anchor", JADE
    r = math.hypot(x, y + 0.02)
    if abs(r - 0.38) < 0.045 and y < -0.12:
        return "anchor", JADE, math.atan2(y + 0.02, x) + math.pi / 2
    for e in (-1, 1):
        if abs(x * e - 0.36) + abs(y + 0.10) < 0.11:
            return "anchor", JADE
    if abs(x - 0.10 * math.sin(9 * y)) < 0.032 and abs(y) < 0.5:   # with the rope
        return "rope", GOLD
    return None


def swallow(x, y):
    """For the first five thousand miles."""
    x, y = x - 1.26, y - 0.62
    c, s = math.cos(0.5), math.sin(0.5)
    a, b = x * c + y * s, -x * s + y * c
    if math.hypot(a / 0.24, b / 0.075) < 1:
        return "bird", RUBY if b > -0.02 else GOLD, 0.5
    for e in (-1, 1):
        t = (b * e) / 0.42
        if 0.08 < t < 1 and abs(a - 0.06 + 0.30 * t * t) < 0.085 * (1.15 - t):
            return "bird", RUBY if t < 0.75 else JADE, 0.5 + e * (math.pi / 2 + 0.7 * t)
        if -0.52 < a < -0.18 and abs(b - e * (-a - 0.18) * 0.42) < 0.028:
            return "bird", RUBY, 0.5 - 0.4 * e
    return None


def ship(x, y):
    x, y = x - 1.30, y + 0.60
    if -0.19 < y < -0.05 and abs(x) < 0.40 + 0.9 * y + 0.08:
        return "ship", GOLD
    if abs(x) < 0.024 and -0.05 < y < 0.42:
        return "ship", GOLD
    for e, h, wide in ((1, 0.40, 0.34), (-1, 0.34, 0.27)):      # two sails with the wind in them
        t = (y - 0.0) / h
        if 0 < t < 1 and 0.045 < x * e < wide * (1 - t) ** 0.8:
            return "ship", JADE if e > 0 or t > 0.4 else RUBY
    if -0.30 < y + 0.03 * math.sin(16 * x) < -0.22 and abs(x) < 0.50:
        return "sea", RUBY
    return None


def arm(x, y):
    """Everybody that he ever loved."""
    for got in (ribbon(x, y, 0.0, -0.885, 0.50, "MUM", 0.10, False), ribbon(x, y, -1.34, -0.36, 0.36, "SUE", 0.05, True), ribbon(x, y, 1.30, 0.10, 0.30, "JO", 0.05, True),
                anchor(x, y), swallow(x, y), ship(x, y)):
        if got:
            return got
    for k, (a, b) in enumerate(((-0.72, 0.86), (0.72, 0.92), (-1.74, 0.0), (1.80, 0.36), (-1.62, -0.78), (0.86, -0.90), (-0.96, -0.86))):
        g, r = math.atan2(y - b, x - a), math.hypot(x - a, y - b)
        if r < 0.075 + 0.085 * max(0, math.cos(5 * g - math.pi / 2)):
            return "star", (RUBY, GOLD, JADE)[k % 3]
    return "skin", W.BLUE, 0.0, (0.66, 0.66)


def heart(w):
    """It has been out in all weathers."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, Z, UP, 0.25 * e, 0.14, ((18, RUBY, 34), (50, W.BLUE, 30), (72, JADE, 16)))
    arc(w, Z, UP, [(-0.20, -0.17), (-0.07, -0.25), (0.07, -0.25), (0.20, -0.17)], 24, 18, JADE)
    w.part = "heart"
    line = []
    for i in range(53):
        t = math.tau * i / 52
        line.append((0.047 * 16 * math.sin(t) ** 3, 0.044 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) + 0.05))
    arc(w, Z, UP, line, 40, 20, JADE)
    w.part = "arrow"                                            # and an arrow in it
    way = W.unit(-X * 0.93 + UP * 0.30 + Z * 0.05)              # up to the right, from the way in
    for a, b in ((455, 660), (-660, -455)):
        limb(w, [way * a + Z * 120, way * b + Z * 120], 15, GOLD, 34)
    head = way * 660 + Z * 120
    side = np.cross(Z, way)
    for i in range(5):
        for j in range(-(4 - i), 5 - i):
            w.plate(head + way * (22 * i) + side * 21 * j, Z, way, (19, 16, 20), RUBY)
    for i in range(5):
        for e in (-1, 1):
            w.plate(-way * (560 + 30 * i) + Z * 120 + side * e * 48, Z, W.unit(side * e - way * 0.8), (17, 12, 72), RUBY)


def needle(w):
    """And a rainy afternoon in port."""
    p, f, u, s = loose(np.array([-300.0, 600.0, 330.0]), W.unit(np.array([-0.45, 1.0, 0.35])), Z)
    w.part = "needle"
    turned(w, p(0, 0), u, [(-150, 5), (-60, 11), (-56, 26), (0, 32), (110, 34), (120, 48), (190, 48), (200, 20)], lambda t, a: GOLD if t < 0.35 else JADE if t < 0.62 else RUBY, 26, 20, 9)
    limb(w, [p(0, 200), p(30, 280), p(-60, 340), p(-20, 430)], 8, RUBY, 26)


def build(w):
    heart(w)
    needle(w)
    picture(w, arm, 0.050, zoom=ZOOM, far=1.95)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d @ Z > -0.2 else JADE if d[1] > 0 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "heart", "arrow", "needle", "name", "struck", "ribbon", "edge", "anchor", "rope", "bird", "ship", "sea", "star")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Knot", "membrane": "Oneofyoumustgetout", "cytoplasm": ("Moorings", "layers"), "sky": "Mostofhim"}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "Rosette", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "Allium", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Morel", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Koi", "element": "Time", "count": 2},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Rootvole", "element": "Space", "count": 4},
    {"species": "Cobra", "element": "Mass", "count": 2},
]
HIVES = []
