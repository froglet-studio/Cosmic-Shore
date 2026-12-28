"""A cave with a painter in it, and a bison who was told that it would take ten minutes."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, mosaic, on_wall, stare, turned

KEY = "sixlegs"
SEED = 1319
NAME = "It Has Got Six Legs"
DESCRIPTION = "A deep cave, a very long time ago, with a good fire in it. There is a painter. The core is a bison. He was asked if he would mind, and told that it would take ten minutes, and that was in the spring. He has held his chin up the whole time. He has been shown the first few. He did not like to say. This one has got six legs. The painter says that is because he is running. He was not running. He has not moved since April. In twenty thousand years people will come down here with lamps, and stand in front of it with their hats off, and none of them will be able to speak. The hands were done by the children. He thinks that the hands are rather good."
ORIGIN = {
    "maker": "red earth, a burnt stick, and time to spare",
    "today": "a cell keeps a picture of what it once met, and it is never quite like",
    "needs": "a rough round wall with the same beast on it five times over, by firelight",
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


def rock(w, open_, rows=28, wide=164):
    """The cave itself: big plates, none of them quite straight."""
    w.part = "rock"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if open_(d):
                continue
            j = math.sin(a * 3.1 + b * 1.7)
            t = W.unit(np.cross(UP, d) + UP * 0.10 * j)
            w.plate(d * (WALL + 6 + 16 * j), W.unit(d + t * 0.20 * j + UP * 0.12 * math.cos(b * 2.3 + a)), t, (math.pi * WALL / rows * 0.88, 24, math.tau * math.cos(la) * WALL / n * 0.90), W.BLUE)

TRIES = (("the first", 2.55, 0.06, ("..R......R......", "..RR....RR......", "...RRRRRR.......", "..RGRRGRR....R..", "..RRRRRRRRRRRR..", "...RRRRRRRRRRR..", "....RRRRRRRRR...", "....R.R...R.R...", "....R.R...R.R...")),
         ("too thin", 3.55, 0.12, ("..J...J.........", "...J.J..........", "...JJJ..........", "..JGJGJJJJJJJJ..", "...JJJ.J......J.", "....J..J......J.", ".......J......J.", ".......J......J.", "......JJ.....JJ.")),
         ("a horse", 4.55, 0.02, ("...G............", "..GGG...........", ".GRGGG.......G..", "GGGGGGGGGGGGGGG.", "....GGGGGGGGG.G.", ".....GGGGGGG....", ".....G.G..G.G...", ".....G.G..G.G...", "....GG.GG.GGGG..")),
         ("six legs", 0.60, 0.10, ("..W.....W.......", "..WWRRRWW.......", "...RRRRRRRR.....", "..RWRRWRRRRRRR..", "..RRRRRRRRRRRRR.", "...RRRRRRRRRRR.R", "..RRRRRRRRRRR...", ".R.R.R...R.R.R..", "R.R.R...R.R.R...")))


def bison(w):
    """He has held his chin up the whole time."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.36 * e, 0.08, [(20, RUBY, 34), (54, W.BLUE, 30), (82, JADE, 24)], lid=0.15, colour=GOLD)
        arc(w, FACE, UP, [(e * 0.16, 0.36), (e * 0.36, 0.38), (e * 0.54, 0.26)], 34, 30, RUBY, lift=502)
    w.part = "muzzle"
    c = FACE * 520 - UP * 190
    for e in (-1, 1):
        q = c + FACE * 160 + side * 56 * e + UP * 30
        w.ring(q, W.unit(FACE + side * 0.4 * e), 22, 18, 22, 8, RUBY, fill=0.92)
    for k in range(-3, 4):
        o = W.unit(FACE + side * 0.17 * k - UP * (0.55 - 0.02 * k * k))
        w.plate(c + o * 172, o, W.unit(np.cross(UP, o)), (18, 16, 27), RUBY)
    ball(w, c, 158, UP, GOLD, 42, 17, skip=lambda o: o @ FACE < -0.2)
    w.part = "horn"
    for e in (-1, 1):
        a = W.unit(side * e * 0.72 + UP * 0.62 + FACE * 0.18) * 480
        limb(w, [a, a + side * e * 150 + UP * 20, a + side * e * 240 + UP * 130, a + side * e * 200 + UP * 270], 60, JADE, 40, lambda t: 1.15 - 0.95 * t)
        limb(w, [side * e * 480 + UP * 60, side * e * 600 + UP * 40, side * e * 690 - UP * 20], 44, RUBY, 36, lambda t: 1.1 - 0.7 * t)
    w.part = "wool"
    for a in range(5):
        many = 11 + 3 * a
        for k in range(many):
            x = (k - (many - 1) / 2) * (2.2 / many)
            o = W.unit(UP * math.cos(x) * (1 - 0.05 * a) + side * math.sin(x) * 0.8 + FACE * (0.62 - 0.40 * a))
            down = W.unit(FACE * (0.8 - 0.5 * a) + side * x * 0.8 - UP * 0.25)
            down = W.unit(down - o * float(down @ o) * 0.85)
            limb(w, [o * 484, o * 534 + down * 40, o * 528 + down * 128], 33, RUBY, 36, lambda t: 1.15 - 0.7 * t)
    for k in range(-3, 4):                                      # the beard
        a = FACE * (440 - 14 * k * k) - UP * 370 + side * 62 * k
        limb(w, [a, a - UP * 120 + FACE * 30, a - UP * (230 - 24 * abs(k)) + FACE * 10], 32, RUBY, 40, lambda t: 1.15 - 0.75 * t)


def painter(w):
    """He says that it is because he is running."""
    o = at(0, 1.02)
    t = np.cross(UP, o)
    c = o * 850 - UP * 110
    look = W.unit(-o * 0.6 - t * 0.9)
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, 2.0)
    w.part = "painter"
    limb(b, [p(0, -40), p(0, 0), p(2, 44)], 31, JADE, 16, lambda q: 1.25 - 0.4 * q)
    ball(b, p(6, 74), 25, u, GOLD, 13, 10)
    for k in range(13):
        g = math.pi * (k / 12 * 1.3 - 0.15)
        d = u * math.sin(g) + s * math.cos(g)
        limb(b, [p(-4, 76) + d * 22, p(-12, 74) + d * 46], 9, RUBY, 12, lambda q: 1.1 - 0.5 * q)
    for k in range(-2, 3):
        limb(b, [p(28, 60, 9 * k), p(34, 34 + 3 * abs(k), 9 * k)], 7, RUBY, 12)
    for e in (-1, 1):
        ball(b, p(29, 82, 9 * e), 6, u, W.BLUE, 5, 5)
        limb(b, [p(0, -54, 14 * e), p(4, -90, 16 * e)], 12, GOLD, 15)
    limb(b, [p(2, 36, 28), p(30, 40, 46), p(58, 66, 40)], 10, GOLD, 14)
    b.rod([p(48, 60, 40), p(100, 88, 34)], 7, 7, 20, JADE, normal=u, fill=0.95)
    ball(b, p(108, 92, 33), 12, u, RUBY, 8, 6)
    limb(b, [p(2, 36, -28), p(26, 12, -48), p(52, 20, -44)], 10, GOLD, 14)
    turned(b, p(58, 22, -44), u, [(0, 6), (4, 20), (12, 26)], lambda q, g: W.BLUE, course=8, pane=11, thick=6)
    w.part = "ledge"
    for i in range(-2, 3):
        for j in range(-1, 3):
            w.plate(c - UP * 206 + t * 88 * i + o * 76 * j, UP, o, (82, 28, 70), W.BLUE)


def gallery(w):
    w.part = "picture"
    paint = {"R": RUBY, "J": JADE, "G": GOLD, "W": JADE}
    for name, lo, la, rows in TRIES:
        mosaic(w, on_wall(at(la, lo), 1096, UP), rows, 46, paint, thick=16)
    w.part = "handprint"                                        # done by the children
    A = (".X.X.X.", ".X.X.X.", ".X.X.X.", ".XXXXXX", ".XXXXX.", "XXXXXX.", ".XXXX..")
    for k in range(16):
        d = at(0.62 * math.sin(k * 2.3) + (0.30 if k % 2 else -0.36), math.tau * k * 0.5698)
        if any(d @ at(la, lo) > 0.88 for _, lo, la, _ in TRIES) or d[1] < -0.55:
            continue
        team = (GOLD, JADE, RUBY)[k % 3]
        mosaic(w, on_wall(d, 1096, W.unit(UP + X * 0.4 * math.sin(k * 1.3))), A, 21, {"X": team}, thick=15)
    w.part = "fire"
    c = -X * 330 - UP * 740 + Z * 500
    for k in range(7):
        g = math.tau * k / 7
        o = X * math.cos(g) + Z * math.sin(g)
        limb(w, [c + o * 130 - UP * 20, c + UP * 50 - o * 10], 24, W.BLUE, 34)
    for k in range(9):
        g = math.tau * k / 9
        o = X * math.cos(g) + Z * math.sin(g)
        r = 70 if k % 2 else 30
        limb(w, [c + o * r + UP * 60, c + o * (r + 26) + UP * 130, c + o * r * 0.6 + UP * (230 + 40 * (k % 3))], 36, GOLD if k % 2 else RUBY, 34, lambda t: 1.1 - 0.85 * t)
    for k in range(9):                                          # stones round it
        g = math.tau * (k + 0.5) / 9
        ball(w, c + (X * math.cos(g) + Z * math.sin(g)) * 210 - UP * 20, 46, UP, W.BLUE, 32, 14)


def build(w):
    bison(w)
    painter(w)
    gallery(w)
    way = W.unit(-X * 0.55 + Z * 0.62 + UP * 0.45)
    rock(w, lambda d: d @ way > math.cos(0.30 + 0.05 * math.sin(5 * math.atan2(d[1], d[0]))))
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > -0.1 else (JADE if d[1] > 0 else GOLD))
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.68, -0.52)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "muzzle", "horn", "wool", "painter", "ledge", "picture", "handprint", "fire", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 - X * 60 + UP * 40, -UP * 20, UP, 120),
    "bison": eye(FACE * 1010 + UP * 30, UP * 0, UP, 92),
    "painter": eye(-X * 160 + Z * 960, at(0.02, 0.86) * 900, UP, 84),
    "first": eye(X * 200 + Z * 760 + UP * 60, at(0.06, 2.55) * 1096, UP, 96),
    "horse": eye(X * 560 - Z * 420 + UP * 120, at(0.05, 4.1) * 1096, UP, 104),
    "back": eye(-Z * 760 - X * 60 + UP * 200, UP * 0, UP, 118),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Cavehunt", "cytoplasm": ("Studio", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Harvestman", "Time"), ("Isopod", "Mass"), ("Olm", "Space"), ("Firefly", "Charge"))]
HIVES = []
