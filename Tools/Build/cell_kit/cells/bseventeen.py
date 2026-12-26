"""The inside of a jukebox: forty records on edge in a ring, one of them out and playing on the core."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, turned

KEY = "bseventeen"
SEED = 919
NAME = "B Seventeen"
DESCRIPTION = "The inside of a jukebox, two seconds after the coin. Forty records stand on edge in a ring, and every one of them has a hole in the middle that you can fly through. The core is the turntable. B Seventeen is already on it, going round, and the arm has gone back for nothing in particular. The mouse has lived in here since 1961. The mouse likes B Seventeen very much, and there is some feeling in the bar about how often it comes on."
ORIGIN = {
    "maker": "made by a firm in Chicago, and kept going since by a man with a small screwdriver",
    "today": "things in a cell go round the core; here they wait their turn to",
    "needs": "forty hoops in a ring with one gap in it, and something on the core that turns",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
FLOOR = 440.0
UP = np.array([0.0, 1.0, 0.0])
X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
MANY, OUT, HOLE = 40, 806.0, 92.0                                # records, how far out they stand, and the hole
GONE = 7                                                        # B seventeen


def round_(f):
    o = X * math.cos(f) + Z * math.sin(f)
    return o, np.cross(UP, o)


def record(w, c, n, label, big=1.0, rows=2):
    """A label, a plain band, and the groove."""
    w.part = "label"
    w.ring(c, n, 113 * big, 13, 40 * big, 13, label, fill=0.94)
    w.part = "vinyl"
    w.ring(c, n, 163 * big, 9, 47 * big, 18, W.BLUE, fill=0.95)
    w.part = "groove"
    w.ring(c, n, 212 * big, 9, 38 * big, 24, W.BLUE, fill=0.95)
    w.part = "rim"
    w.ring(c, n, 245 * big, 12, 16, 26, label, fill=0.95)


def rack(w):
    for k in range(MANY):
        if k == GONE:
            continue
        o, t = round_(math.tau * k / MANY)
        record(w, o * OUT, t, (RUBY, GOLD, JADE)[(k // 5) % 3] if k // 5 < 6 else (GOLD, JADE)[k // 5 - 6])
    w.part = "comb"                                             # what holds them apart
    for k in range(MANY):
        o, t = round_(math.tau * (k + 0.5) / MANY)
        for y in (-1, 1):
            w.plate(o * OUT + UP * y * 276, UP, o, (20, 17, 118), GOLD if y < 0 else JADE)
    for r in (735, 877):
        w.ring(UP * -300, UP, r, 22, 18, int(math.tau * r / 74), RUBY, fill=0.95)
        w.ring(UP * 300, UP, r, 22, 18, int(math.tau * r / 74), RUBY, fill=0.95)


def deck(w):
    """The good one."""
    c = UP * 468
    w.part = "rim"
    w.ring(c, UP, 250, 16, 17, 27, GOLD, fill=0.95)
    w.part = "label"
    w.ring(c, UP, 113, 15, 46, 13, GOLD, fill=0.94)
    w.part = "vinyl"
    for r, n in ((158, 18), (204, 24)):
        w.ring(c, UP, r, 13, 38, n, W.BLUE, fill=0.95)
    w.part = "spindle"
    turned(w, UP * 468, UP, [(0, 40), (26, 40), (74, 14)], lambda t, f: JADE, course=24, pane=24, thick=11)
    w.part = "arm"                                              # over from the side, with the needle down
    o, t = round_(2.2)
    p0 = o * 385 + UP * 340
    pts = [p0, o * 392 + UP * 560, o * 350 + t * 30 + UP * 600, o * 224 + t * 74 + UP * 546]
    w.rod(pts, 26, 22, 44, JADE, normal=t, fill=0.94)
    e = pts[-1]
    w.plate(e - o * 20 - UP * 12, UP, o, (46, 26, 66), RUBY)
    w.rod([e - o * 34 - UP * 28, e - o * 34 - UP * 60], 12, 12, 32, GOLD, normal=t, fill=0.96)


def picker(w):
    """The arm that fetches. It rides a rail inside the ring, and has got as far as the gap."""
    w.part = "rail"
    w.ring(UP * -330, UP, 500, 24, 20, 42, JADE, fill=0.94)
    o, t = round_(math.tau * (GONE - 3) / MANY)
    w.part = "picker"
    w.rod([o * 500 - UP * 306, o * 500 + UP * 330], 38, 30, 50, JADE, normal=o, fill=0.95)
    for e in (-1, 1):
        w.rod([o * 500 + UP * 352 + t * 8 * e, o * 530 + UP * 384 + t * 58 * e, o * 640 + UP * 388 + t * 56 * e, o * 700 + UP * 372 + t * 22 * e], 24, 20, 42, GOLD, normal=UP, taper=lambda x: 1.2 - 0.4 * x, fill=0.95)


def mouse(world):
    """Has heard it."""
    o, t = round_(math.tau * GONE / MANY)
    c = o * 806 - UP * 262
    w = Big(world, c, 1.75)
    p, f, u, s = loose(c, UP, -o)
    w.part = "mouse"
    turned(w, p(-8, 4), u, [(0, 40), (34, 46), (74, 24)], lambda x, q: GOLD, course=22, pane=23, thick=10)
    h = p(4, 104)
    w.part = "eye"
    for e in (-1, 1):
        n = W.unit(f + s * e * 0.56 + u * 0.30)
        w.ring(h + n * 40, n, 9, 11, 9, 6, JADE, fill=0.95)
    w.part = "mouse"
    ball(w, h, 31, u, GOLD, 18, 10)
    w.rod([h + f * 38 - u * 6, h + f * 60 - u * 9], 17, 16, 21, RUBY, normal=u, fill=0.95)
    for e in (-1, 1):
        w.ring(h + u * 34 + s * e * 38, W.unit(f + s * e * 0.2), 22, 11, 16, 9, RUBY, fill=0.95)
        limb(w, [p(6, 62, e * 38), p(18, 84, e * 66), p(10, 128, e * 78)], 10, GOLD, 20)      # both arms up
        w.plate(p(30, 2, e * 24), u, f, (22, 13, 40), RUBY)
    limb(w, [p(-46, 6), p(-70, 2, 30), p(-74, 6, 84), p(-48, 20, 120)], 7, RUBY, 20)


BASE = -Z                                                       # the front of the machine: the glass, the arch, the bar outside


def front(w):
    """Three tubes of coloured light bent over the top, with bubbles going up them."""
    for m, (r, team) in enumerate(((1010, GOLD), (948, RUBY), (886, JADE))):
        w.part = "tube"
        z = 1.0 * (460 - 78 * m) - 40
        lim = math.sqrt(1120.0 ** 2 - z * z)
        r = min(r, lim)
        n = 44
        for k in range(n):
            f = -0.42 + (math.pi + 0.84) * (k + 0.5) / n
            o = X * math.cos(f) + UP * math.sin(f)
            go = -X * math.sin(f) + UP * math.cos(f)
            c = BASE * z + o * r
            for a in range(5):                                  # half a pipe, open to the inside
                g = math.pi * (a + 0.5) / 5 - math.pi / 2
                q = o * math.cos(g) + BASE * math.sin(g)
                w.plate(c + q * 32, q, go, (18, 9, (math.pi + 0.84) * r / n * 0.90), team if a % 2 == 0 else W.BLUE)
            if k % 5 == 2:
                w.part = "bubble"
                w.plate(c, o, go, (24, 24, 24), W.BLUE)
                w.part = "tube"


FONT = {"B": ("###.", "#..#", "###.", "#..#", "###."), "1": (".#..", "##..", ".#..", ".#..", "###."), "7": ("####", "...#", "..#.", ".#..", ".#..")}


def sign(w):
    """In lights."""
    c = UP * 0 + BASE * 1078
    w.part = "sign"
    x0 = -5.5
    for ch in "B17":
        for a, row in enumerate(FONT[ch]):
            for b, v in enumerate(row):
                if v == "#":
                    x, y = (x0 + b) * 37, -322 - a * 37
                    d = W.unit(BASE * 1050 - X * x + UP * y)
                    w.plate(d * 1090, d, UP, (33, 20, 33), GOLD)
        x0 += 4.6 if ch == "B" else 3.6


def keys(w):
    """Ten letters, ten numbers, and the two that are down."""
    w.part = "key"
    for a in range(3):
        for b in range(9):
            la, lo = -0.54 - 0.105 * a, (b - 4) * 0.115
            d = W.unit(BASE * math.cos(la) * math.cos(lo) - X * math.cos(la) * math.sin(lo) + UP * math.sin(la))
            down = (a, b) in ((0, 1), (2, 6))
            r = 1100 if down else 1066
            for e in range(2):
                t = 0.785 * e
                s = np.cross(UP, d)
                w.plate(d * (r - 20 * e), d, s * math.cos(t) + np.cross(d, s) * math.sin(t), (72 - 18 * e, 17, 72 - 18 * e), GOLD if down else (JADE, RUBY)[a % 2])


def speaker(w):
    """Below everything, and mostly felt."""
    w.part = "speaker"
    turned(w, UP * -520, -UP, [(0, 128), (60, 170), (250, 400), (330, 520)], lambda t, f: RUBY if int(t * 7) % 3 == 1 else W.BLUE, course=50, pane=72, thick=14)
    w.ring(UP * -862, UP, 560, 40, 22, 40, GOLD, fill=0.95)
    w.part = "dome"
    turned(w, UP * -470, -UP, [(0, 98), (40, 88), (74, 50)], lambda t, f: GOLD, course=30, pane=34, thick=13)


def coins(w):
    """One still on its way down."""
    w.part = "coin"
    o0 = W.unit(X * 0.90 + BASE * 0.43)
    path = [(o0, 520, 1010, 0.0), (o0, 330, 960, 0.7), (o0, 150, 930, 1.5)]
    for d, y, r, turn in path:
        c = d * math.sqrt(max(0, r * r - y * y)) + UP * y
        t = np.cross(UP, d)
        n = W.unit(t * math.cos(turn) + d * math.sin(turn))
        w.ring(c, n, 52, 22, 13, 13, GOLD, fill=0.95)
        for a in (-1, 0, 1):
            w.plate(c + UP * a * 29, n, np.cross(UP, n), (25, 14, 72 if a == 0 else 50), RUBY)


def case(w):
    """Walnut, behind. Lamps, all round."""
    w.part = "case"
    rows = 30
    for a in range(rows):
        la = -1.05 + 2.25 * (a + 0.5) / rows
        n = int(round(math.tau * math.cos(la) * 1120 / 96))
        for b in range(n):
            lo = math.tau * (b + 0.5 * (a % 2)) / n
            d = UP * math.sin(la) + (X * math.cos(lo) + Z * math.sin(lo)) * math.cos(la)
            if d @ BASE > 0.20 or (a % 6) == 5:
                continue
            w.plate(d * (1118 - 26 * (a % 6 == 2)), d, W.unit(np.cross(UP, d)), (2.25 / rows * 1120 * 0.92, 14, math.tau * math.cos(la) * 1120 / n * 0.93), W.BLUE)
    w.part = "lamp"
    for k in range(22):
        lo = math.tau * k / 22
        d = W.unit(X * math.cos(lo) + Z * math.sin(lo) + UP * 0.71)
        if d @ BASE > 0.15:
            continue
        turned(w, d * 1078, -d, [(0, 40), (26, 46), (70, 22)], lambda t, f, k=k: (JADE, GOLD)[k % 2], course=26, pane=30, thick=11)


def regulars(world):
    """There is some feeling about it."""
    for m, (x, y, skin, hair, lean) in enumerate(((-390, 470, RUBY, GOLD, 0.16), (0, 580, GOLD, JADE, 0.0), (395, 455, JADE, RUBY, -0.2))):
        c = BASE * 800 + X * x + UP * y
        w = Big(world, c, 1.42)
        p, f, u, s = loose(c, UP + X * lean, UP * 430 - c)
        w.part = "eye"
        for e in (-1, 1):
            n = W.unit(f + s * e * 0.46 + u * 0.10)
            w.ring(c + n * 115, n, 26, 13, 13, 9, W.BLUE if skin != W.BLUE else JADE, fill=0.95)
            w.plate(c + n * 116 - u * 6, n, u, (17, 13, 17), hair)
            w.rod([c + n * 112 + u * 48 - s * e * 30 * 1.0, c + n * 112 + u * 36 + s * e * 0, c + n * 106 + u * 50 + s * e * 24], 14, 13, 30, hair, normal=f, fill=0.95)
        w.part = "frown"
        w.rod([c + f * 92 - u * 62 - s * 36, c + f * 104 - u * 46, c + f * 92 - u * 62 + s * 36], 13, 13, 26, hair, normal=f, fill=0.95)
        w.part = "regular"
        ball(w, c, 92, u, skin, 34, 13, skip=lambda o: o @ u > 0.86)
        w.part = "hair"
        for k in range(9):
            g = math.tau * k / 9
            o = s * math.cos(g) + f * math.sin(g)
            w.rod([c + u * 86 + o * 30, c + u * 104 + o * 74, c + u * 70 + o * 108], 30, 14, 36, hair, normal=u, fill=0.94)


def mat(d):
    """The turntable's rubber, in rings."""
    g = math.acos(np.clip(d[1], -1, 1))
    return RUBY if int(g / 0.15) % 4 == 3 else None


def build(w):
    mouse(w)
    regulars(w)
    picker(w)
    deck(w)
    sign(w)
    keys(w)
    coins(w)
    rack(w)
    front(w)
    speaker(w)
    case(w)
    w.part = "floor"
    floor(w, UP, FLOOR, mat)
    for n, d in enumerate(W.fibonacci(50)):
        if d[1] < 0.70 and d[1] > -0.86:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(20):
        o, t = round_(math.tau * (k + 0.25) / 20)
        w.sow(o * 700 - UP * 318, -UP, W.WATER)
        w.sow(o * 700 + UP * 326, UP, W.LEDGE)
    Q.first(w, "eye", "frown", "mouse", "hair", "regular", "arm", "spindle", "picker", "label", "rim", "sign", "coin", "bubble", "tube", "key", "lamp")
    room.open_starts(w)


def ringed(k, r=OUT, y=0.0):
    return round_(math.tau * k / MANY)[0] * r + UP * y


SHOTS = {
    "whole": eye(BASE * -870 + UP * 690, BASE * 500 - UP * 120, UP, 100),
    "through": eye(ringed(GONE + 5.5), ringed(GONE + 1.2, 780), UP, 100),
    "playing": eye(ringed(1.0, 640, 700), UP * 450, UP, 84),
    "mouse": eye(ringed(GONE, 505, 60) + round_(math.tau * GONE / MANY)[1] * 30, ringed(GONE, 806, -110), UP, 92),
    "front": eye(-BASE * 40 + UP * 690, BASE * 900 + UP * 330, UP, 104),
    "seventeen": eye(BASE * 520 - UP * 420 + X * 60, BASE * 1040 - UP * 510, UP, 100),
    "below": eye(ringed(24, 760, -480), UP * -640, UP, 100),
    "ring": eye(ringed(22, 1010, 560), ringed(35, 700, -60), UP, 96),
}
PARTS = {"nucleus": "Orrery", "membrane": "Geese", "cytoplasm": ("Dust", "streams"), "sky": "Afterglow"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "PeacockSpider", "element": "Mass", "count": 4},
    {"species": "Waxwing", "element": "Time", "count": 4},
    {"species": "Gecko", "element": "Charge", "count": 4},
    {"species": "LeafInsect", "element": "Space", "count": 4},
    {"species": "Hornet", "element": "Mass", "count": 3},
]
HIVES = []
