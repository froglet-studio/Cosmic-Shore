"""An igloo, furnished, with a family of seals in it and a very large settee."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, on_wall, stare, turned

KEY = "camewiththehouse"
SEED = 1297
NAME = "It Came with the House"
DESCRIPTION = "An igloo, with all the furniture. The seals moved in on Saturday and they cannot believe their luck. It has a lamp, and a rug, and a view, and the settee came with the house. It is the biggest settee that any of them has ever seen. It is warm, too. The core is the settee. It is a polar bear. He was asleep when they put the first cushion on him, and there did not seem to be a good moment after that. Now there is a blanket, that the grandmother made. He had meant to eat them. But they have asked some people round for this evening, and somebody has said that he really makes the room."
ORIGIN = {
    "maker": "snow, cut into blocks, and good manners",
    "today": "one creature often lives upon another, and now and then neither of them minds",
    "needs": "walls of cut snow with the daylight in the joints, and one thing in the room that is breathing",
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
DOOR = W.unit(X * 0.80 - Z * 0.58 - UP * 0.12)


def bear(w):
    """There did not seem to be a good moment."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.30 * e, 0.10, [(24, RUBY, 40), (62, JADE, 32), (92, GOLD, 26)], lid=0.12, colour=GOLD)
        arc(w, FACE, UP, [(e * 0.12, 0.40), (e * 0.30, 0.37), (e * 0.48, 0.28)], 24, 26, RUBY, lift=500)
    w.part = "muzzle"
    c = spot(FACE, 0, -0.24, 500)[0]
    ball(w, c, 150, UP, W.BLUE, 42, 16, skip=lambda o: o @ FACE < -0.2)
    ball(w, c + FACE * 140 + UP * 50, 48, UP, RUBY, 27, 14)
    for k in range(-4, 5):
        x = 0.16 * k
        o = W.unit(FACE + side * x - UP * (0.42 - 0.9 * x * x))
        w.plate(c + o * 162, o, W.unit(np.cross(UP, o)), (22, 18, 27), RUBY)
    w.part = "ear"
    for e in (-1, 1):
        q = W.unit(side * e * 0.74 + UP * 0.68 + FACE * 0.10) * 520
        for r, team, wide in ((16, RUBY, 40), (52, W.BLUE, 32), (84, W.BLUE, 30)):
            many = max(5, int(math.tau * r / 34))
            for k in range(many):
                g = math.tau * k / many
                o = side * math.cos(g) + UP * math.sin(g)
                w.plate(q + o * r + FACE * (0 if r < 60 else 8), FACE, o, (math.tau * r / many * 0.9, 24, wide), team)
    w.part = "blanket"                                          # that the grandmother made
    for a in range(13):
        la = math.pi / 2 - 0.135 * (a + 0.5)
        n = max(4, int(round(math.tau * math.cos(la) * 470 / 64)))
        for b in range(n):
            g = math.tau * (b + 0.5) / n
            d = at(la, g)
            if d @ FACE > 0.30 - 0.0 * a or (a > 10 and d @ FACE > 0.1):
                continue
            sq = (a // 2 + int(g / math.tau * 16)) % 3
            w.plate(d * 474, d, UP - d * d[1], (math.tau * math.cos(la) * 470 / n * 0.95, 18, 60), (JADE, RUBY, GOLD)[sq])
    for k in range(22):                                         # with a fringe
        d = at(-0.22, math.pi / 2 + 1.3 + (math.tau - 2.6) * k / 21)
        w.rod([d * 480, d * 500 - UP * 90], 17, 12, 40, GOLD, normal=d, fill=0.94)
    w.part = "paw"
    for e in (-1, 1):
        s = W.unit(X * e * 0.88 - UP * 0.45 + Z * 0.15) * 490
        h = X * e * 560 - UP * 500 + Z * 470
        limb(w, [s, X * e * 690 - UP * 400 + Z * 170, h], 92, W.BLUE, 46, lambda t: 1.1 - 0.1 * t)
        ball(w, h + Z * 40, 104, UP, W.BLUE, 38, 16)
        for j in range(-1, 2):
            w.plate(h + Z * 150 + X * 44 * j - UP * 10, W.unit(Z + UP * 0.2), UP, (26, 16, 40), RUBY)
    w.part = "cushion"
    for e, team in ((-1, RUBY), (1, JADE)):
        c = X * e * 520 - UP * 290 + Z * 420
        n = W.unit(Z * 0.8 + X * e * 0.5 + UP * 0.35)
        v = W.unit(UP - n * float(UP @ n))
        h = np.cross(v, n)
        for i in range(-2, 3):
            for j in range(-2, 3):
                puff = 34 * math.cos(i * 0.55) * math.cos(j * 0.55)
                w.plate(c + h * 44 * i + v * 44 * j + n * puff, W.unit(n + h * 0.2 * i + v * 0.2 * j), v, (42, 18, 42), GOLD if i == j or i == -j else team)


def seal(w, c, look, team, trim, act, size=1.9):
    """They cannot believe their luck."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    w.part = "seal"
    limb(b, [p(-96, -52), p(-52, -50), p(-10, -28), p(4, 14), p(6, 58)], 40, team, 16, lambda t: 0.28 + 0.95 * math.sin(math.pi * (0.10 + 0.62 * t)))
    ball(b, p(12, 84), 30, u, team, 14, 10)
    ball(b, p(38, 76), 15, u, W.BLUE, 9, 7)
    ball(b, p(53, 82), 6, u, trim, 5, 5)
    for e in (-1, 1):
        ball(b, p(35, 95, 13 * e), 6, u, trim, 5, 5)
        for j in range(2):
            b.rod([p(46, 74 - 5 * j, 8 * e), p(52, 72 - 12 * j, 36 * e)], 3, 3, 15, trim, normal=u, fill=0.95)
        q = p(20, 6, 38 * e)
        tip = p(56, 22, 46 * e) if act and e > 0 else p(40, -36, 62 * e)
        limb(b, [q, (q + tip) / 2 + s * 8 * e, tip], 13, team, 14, lambda t: 1.1 - 0.35 * t)
        b.plate(p(-116, -52, 22 * e), u, W.unit(-f + s * 0.8 * e), (26, 9, 44), trim)
    if act == "cup":
        turned(b, p(62, 24, 46), u, [(0, 6), (3, 13), (24, 17), (26, 15)], lambda t, q: trim, course=9, pane=11, thick=6)
        b.ring(p(62, 38, 66), f, 8, 5, 5, 7, trim, fill=0.93)
    elif act == "fish":                                         # for the visitors
        for i in range(4):
            b.plate(p(66, 32, 14 + 17 * i), u, s, (22 - abs(2 * i - 3) * 3, 9, 16), trim)
        b.plate(p(66, 32, 86), u, s, (30, 8, 10), trim)
    elif act == "hat":
        turned(b, p(10, 108), u, [(0, 44), (3, 42), (6, 26), (24, 24), (30, 8)], lambda t, q: trim, course=10, pane=13, thick=7)
        ball(b, p(26, 126, 14), 10, u, GOLD, 8, 6)
    elif act == "knit":                                         # she has started another
        for e in (-1, 1):
            b.rod([p(50, 8, 34 * e), p(72, 50, -14 * e)], 4, 4, 17, GOLD, normal=f, fill=0.95)
        for i in range(-1, 2):
            for j in range(3):
                b.plate(p(66 + 2 * j, 16 - 15 * j, 15 * i), W.unit(f + u * 0.2), u, (13, 6, 13), (JADE, RUBY, GOLD)[(i + j) % 3])


def house(w):
    w.part = "seat"
    for k, (lo, la, team, trim, act) in enumerate(((0.55, -0.22, JADE, RUBY, "cup"), (2.55, -0.20, RUBY, JADE, "knit"), (3.65, -0.12, GOLD, RUBY, "hat"), (5.05, -0.16, JADE, RUBY, "fish"))):
        o = at(0, lo)
        t = np.cross(UP, o)
        c = o * 850 + UP * 850 * math.sin(la)
        w.part = "seat"
        for i in range(-2, 3):
            for j in range(-2, 3):
                w.plate(c + t * 88 * i + o * 74 * j - UP * 178, UP, o, (82, 30, 68), W.BLUE if (i + j) % 2 else trim)
        seal(w, c, -o + t * (0.45 if k % 2 else -0.45), team, trim, act)
    w.part = "pup"                                              # on the settee
    seal(w, UP * 600 - Z * 60 + X * 150, Z + X * 0.4, GOLD, RUBY, None, 1.15)
    w.part = "lamp"
    c = -X * 800 - UP * 430 + Z * 40
    turned(w, c, UP, [(0, 90), (12, 84), (18, 16), (380, 14)], lambda t, q: GOLD, course=34, pane=30, thick=12)
    turned(w, c + UP * 370, UP, [(0, 128), (60, 104), (130, 70), (150, 62)], lambda t, q: RUBY if int(q / math.tau * 16) % 2 else GOLD, course=38, pane=40, thick=13)
    w.part = "picture"                                          # a view, of outside
    place = on_wall(at(0.20, 1.35 + math.pi), 1080, UP)
    A = ("GGGGGGGGGGG", "GBBBBBBBBBG", "GBBRRBBBBBG", "GBBRRBBJBBG", "GBBBBBJJJBG", "GBJJJJJJJJG", "GJJJJJJJJJG", "GGGGGGGGGGG")
    for y, row in enumerate(A):
        for x, ch in enumerate(row):
            q, n, v = place((x - 5) * 46, (3.5 - y) * 46)
            w.plate(q, n, v, (43, 16, 43), TEAM[ch])
    w.part = "rug"
    for r in range(5):
        rad = 60 + 74 * r
        many = max(6, int(math.tau * rad / 80))
        for k in range(many):
            g = math.tau * (k + 0.5 * (r % 2)) / many
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(o * rad - UP * (980 - 0.0002 * rad * rad), UP, o, (math.tau * rad / many * 0.93, 16, 68), (GOLD, RUBY, JADE)[r % 3])
    w.part = "way in"
    for a in range(3):
        R, n = 214, 14
        u, v = W.tangent_pair(DOOR)
        for k in range(n):
            o = u * math.cos(math.tau * (k + 0.5 * (a % 2)) / n) + v * math.sin(math.tau * (k + 0.5 * (a % 2)) / n)
            w.plate(DOOR * (880 + 84 * a) + o * R, o, DOOR, (math.tau * R / n * 0.90, 34, 76), JADE if (a + k) % 4 == 0 else W.BLUE)


def snow(w):
    """Cut into blocks, with the daylight in the joints, going up in one long turn."""
    w.part = "block"
    turns, y = 17, 0
    for a in range(turns):
        la0 = -1.35 + 2.75 * a / turns
        n = max(4, int(round(math.tau * math.cos(la0 + 0.08) * WALL / 250)))
        for b in range(n):
            la = la0 + 0.08 + 2.75 / turns * (b / n)
            d = at(min(1.50, la), math.tau * (b + 0.37 * a) / n)
            if d @ DOOR > math.cos(0.21):
                continue
            t = W.unit(np.cross(UP, d))
            w.plate(d * (WALL - 6), d, W.unit(t + (UP - d * d[1]) * 0.03), (WALL * 2.75 / turns * 0.84, 40, math.tau * math.cos(la) * WALL / n * 0.89), W.BLUE)


def build(w):
    bear(w)
    house(w)
    snow(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.52, 0.10)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1075, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "muzzle", "ear", "cushion", "seal", "blanket", "paw", "lamp", "picture", "seat", "rug", "way in", "block")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1010 + X * 60 + UP * 60, -UP * 40, UP, 120),
    "bear": eye(FACE * 990, UP * 10, UP, 92),
    "cup": eye(X * 330 + Z * 930 + UP * 60, at(-0.12, 0.55) * 850, UP, 86),
    "grandmother": eye(-X * 260 + Z * 930 + UP * 100, at(-0.10, 2.55) * 850, UP, 86),
    "round": eye(-X * 640 - Z * 360 + UP * 200, X * 300 - Z * 900 - UP * 60, UP, 110),
    "back": eye(-Z * 840 - X * 160 + UP * 200, UP * 0, UP, 116),
}
PARTS = {"nucleus": "Druse", "membrane": "Suits", "cytoplasm": ("Coastguard", "layers"), "sky": "Aurora"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Seal", "element": "Mass", "count": 4},
    {"species": "Fox", "element": "Time", "count": 4},
    {"species": "Hare", "element": "Charge", "count": 4},
    {"species": "Narwhal", "element": "Space", "count": 4},
    {"species": "Skua", "element": "Mass", "count": 3},
]
HIVES = []
