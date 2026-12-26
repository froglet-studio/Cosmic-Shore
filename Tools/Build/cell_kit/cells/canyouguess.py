"""The inside of a very large sack, on its last roof of the night, with one present that is obviously a football."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, box, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "canyouguess"
SEED = 1033
NAME = "Can You Guess"
DESCRIPTION = "The inside of a sack, a long way above a town, at twenty to six in the morning. It was full when they set out. The core is a football. It has been wrapped, by somebody who started well, and it has fooled nobody in the history of the world. There is an elf asleep in the bottom who should have been off at ten. There is a face at the top, against the stars, and it is counting. It has a list which says one bicycle, and there is something in the corner that is, now that you look at it, not wrapped at all."
ORIGIN = {
    "maker": "a great many hands, all year, for one night",
    "today": "a cell keeps what is in it; this one is for giving it away",
    "needs": "a hole at the top with the sky in it, and somebody large looking down",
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

LACE = W.unit(Z + UP * 0.28)


def sack(w):
    """Twelve stitches to the inch. She did it in an afternoon."""
    w.part = "neck"
    for a in range(5):
        la = 0.86 + 0.055 * a
        n = 46
        for k in range(n):
            lo = math.tau * (k + 0.5) / n
            d = at(la, lo)
            fold = 24 * math.cos(11 * lo)
            r = 1062 - 0.35 * fold + (0 if a < 3 else 14)
            w.plate(d * r, W.unit(d + np.cross(UP, d) * 0.55 * math.sin(11 * lo)), W.unit(UP - d * d[1]), (math.tau * math.cos(la) * r / n * 0.90, 18, 54), GOLD if a == 2 else RUBY)
    w.part = "seam"
    for lo in (0.5, 0.5 + math.tau / 3, 0.5 + 2 * math.tau / 3):
        for k in range(38):
            la = -1.25 + 2.0 * k / 38
            d = at(la, lo)
            t = np.cross(UP, d)
            v = W.unit(np.cross(d, t))
            w.plate(d * 1096, d, W.unit(t * (1 if k % 2 else -1) + v * 0.8), (15, 17, 62), JADE)
    w.part = "patch"
    d = at(-0.10, 0.5 + math.tau / 6)
    mosaic(w, on_wall(d, 1092, UP + X * 0.2), ("GGGGGGG", "GRRJRRG", "GRJJJRG", "GJJJJJG", "GRJJJRG", "GRRJRRG", "GGGGGGG"), 58, TEAM, thick=17, fill=0.95)


def face(w):
    """One, two, no."""
    c = UP * 1010 - Z * 50
    p, f, u, s = loose(c, W.unit(Z * 0.99 + UP * 0.02), -UP)      # looks straight down; his hat is toward the front
    b = Big(w, c, 1.0)
    w.part = "face"
    for a in range(-5, 6):
        for k in range(-5, 6):
            if a * a + k * k > 27:
                continue
            x, y = 74.0 * k, 74.0 * a
            z = -0.0007 * (x * x + y * y)
            team = None
            if a >= 4 or (a == 3 and abs(k) > 1):
                team = RUBY if a > 3 else W.BLUE                 # the hat, and its fur
            elif a <= -1 and (abs(k) > 1 or a < -2) or abs(k) > 3:
                team = W.BLUE                                   # beard
            elif a == -2 and abs(k) <= 1:
                team = RUBY                                     # the mouth, moving
            elif a == 1 and abs(k) == 2:
                team = JADE
            else:
                team = GOLD
            b.plate(p(z, y, x), W.unit(f - (u * y + s * x) * 0.0014), u, (70, 20, 70), team)
    ball(b, p(48, 14), 58, f, RUBY, 32, 16)
    for e in (-1, 1):
        for k in range(3):
            b.plate(p(34, 124 + 7 * (k == 1), e * (106 + 54 * k)), W.unit(f + u * 0.2), s, (28, 26, 51), W.BLUE)
            b.plate(p(36, -92 - 21 * k, e * (48 + 51 * k)), f, W.unit(s * e - u * 0.35), (40, 25, 54), W.BLUE)
        w.part = "glove"
        g = X * e * 560 + UP * 780 + Z * 30
        ball(w, g, 66, UP, RUBY, 32, 14)
        for k in range(4):
            limb(w, [g + Z * (k - 1.5) * 34 + UP * 30, g + Z * (k - 1.5) * 38 - X * e * 50 - UP * 60, g + Z * (k - 1.5) * 38 - X * e * 40 - UP * 130], 17, RUBY, 28)
        w.part = "face"


def parcel(w, c, look, size, paper, tape, up=UP):
    """Six sides and a bow. Easy, compared with some."""
    f = W.unit(look)
    u = W.unit(np.asarray(up) - f * float(np.asarray(up) @ f))
    s = np.cross(u, f)
    a, b, h = size
    w.part = "gift"
    for n, p, q, sn, sp, sq in ((f, s, u, a, b, h), (-f, s, u, a, b, h), (s, f, u, b, a, h), (-s, f, u, b, a, h), (u, f, s, h, a, b), (-u, f, s, h, a, b)):
        many, more = max(3, 2 * int(round(sp / 116)) + 1), max(3, 2 * int(round(sq / 116)) + 1)
        for i in range(many):
            for j in range(more):
                x, y = ((i + 0.5) / many - 0.5) * (sp - 16), ((j + 0.5) / more - 0.5) * (sq - 16)
                w.plate(c + n * (sn / 2 - 7) + p * x + q * y, n, q, ((sp - 16) / many * 0.94, 13, (sq - 16) / more * 0.94), tape if i == many // 2 or j == more // 2 else paper)
    w.part = "bow"
    top = c + u * (h / 2 + 10)
    for e in (-1, 1):
        o = W.unit(s * e + f * 0.4 * e)
        pts = [top + u * (62 * math.sin(2 * g) + 18) + o * 118 * math.sin(g) for g in np.linspace(0.15, math.pi - 0.1, 8)]
        w.rod(pts, 34, 13, 36, tape, normal=lambda q, o=o: W.unit(q - top - o * 60 + u * 5), fill=0.93)


def gifts(w):
    """Labelled, mostly."""
    for k, (la, lo, size, paper, tape) in enumerate((
            (-0.62, 0.30, (250, 250, 200), RUBY, GOLD), (-0.50, 1.20, (200, 270, 270), JADE, RUBY), (-0.74, 2.10, (290, 220, 190), GOLD, JADE),
            (-0.40, 2.95, (220, 220, 300), RUBY, JADE), (-0.70, 3.80, (260, 260, 220), JADE, GOLD), (-0.42, 4.62, (230, 280, 230), GOLD, RUBY),
            (-0.78, 5.40, (240, 240, 200), JADE, RUBY), (-0.02, 0.10, (190, 190, 230), GOLD, RUBY), (0.02, 3.42, (210, 210, 180), JADE, GOLD))):
        d = at(la, lo)
        c = d * (870 if la < -0.1 else 850)
        parcel(w, c, W.unit(-c * np.array([1, 0, 1]) + np.cross(UP, d) * 300 * math.sin(k * 2.3)), size, paper, tape, UP + 0.35 * np.array([math.sin(k * 1.9), 0, math.cos(k * 2.7)]))


def bicycle(w):
    """How is anybody supposed to."""
    c = -Z * 800 + UP * 130
    p, f, u, s = loose(c, UP + X * 0.12, X)
    w.part = "bicycle"
    for x in (-215, 215):
        w.ring(p(x, -70), s, 150, 20, 21, 26, JADE, fill=0.95)
        for k in range(8):
            g = math.tau * k / 8
            o = f * math.cos(g) + u * math.sin(g)
            w.rod([p(x, -70) + o * 24, p(x, -70) + o * 134], 7, 7, 58, GOLD, normal=s, fill=0.95)
    A, B, C, D, E = p(-215, -70), p(-20, -80), p(-80, 90), p(165, 100), p(215, -70)
    for a, b in ((A, B), (A, C), (B, C), (C, D), (B, D), (D, E)):
        go = W.unit(b - a)
        w.rod([a + go * 26, b - go * 26], 22, 22, 46, RUBY, normal=s, fill=0.95)
    w.rod([C, p(-94, 142)], 17, 17, 28, GOLD, normal=s, fill=0.9)
    w.rod([p(-140, 152), p(-50, 152)], 50, 19, 42, GOLD, normal=u, fill=0.95)
    w.rod([D, p(150, 160), p(190, 184)], 17, 17, 30, GOLD, normal=s, fill=0.9)
    w.rod([p(180, 186, -104), p(192, 190), p(180, 186, 104)], 18, 18, 36, GOLD, normal=u, fill=0.94)
    for e in (-1, 1):
        w.rod([B + s * e * 26, B + s * e * 26 + (f * 60 - u * 50) * e, B + s * e * 74 + (f * 60 - u * 50) * e], 15, 15, 32, JADE, normal=u, fill=0.93)
    w.part = "tag"
    mosaic(w, lambda x, y: (p(-40, -20, -60) + f * x + u * y, s, u), ("GGGGG", "GJGJG", "GGRGG", "GGGGG"), 27, TEAM, thick=11, fill=0.94)


def bear(w, c, look, size=1.7):
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    w.part = "bear"
    ball(b, p(0, 0), 54, u, GOLD, 24, 12, tall=1.15)
    ball(b, p(6, 92), 42, u, GOLD, 21, 12)
    ball(b, p(46, 82), 19, u, JADE, 14, 10)
    for e in (-1, 1):
        ball(b, p(2, 130, e * 36), 17, u, GOLD, 13, 10)
        b.plate(p(42, 104, e * 16), f, u, (10, 11, 11), RUBY)
        limb(b, [p(14, 36, e * 50), p(46, 24, e * 84), p(84, 46, e * 84)], 16, GOLD, 20)
        limb(b, [p(14, -46, e * 30), p(64, -54, e * 48), p(104, -44, e * 54)], 20, GOLD, 22)
        b.ring(p(116, -42, e * 55), f, 15, 15, 9, 7, JADE, fill=0.92)
    w.part = "ribbon"
    for e in (-1, 1):
        b.plate(p(46, 46, e * 21), W.unit(f + s * e * 0.2), s, (25, 11, 30), RUBY)


def elf(w):
    """Ten more minutes."""
    c = X * 60 - UP * 850 + Z * 220
    p, f, u, s = loose(c, UP, X * 1 - Z * 0.4)
    b = Big(w, c, 1.8)
    w.part = "elf"
    limb(b, [p(-80, 6), p(-10, 16), p(30, 14)], 30, JADE, 21, lambda t: 1.05 - 0.2 * t)
    ball(b, p(72, 20), 29, u, GOLD, 17, 11)
    for k in range(5):                                          # the hat, which has a bell on it
        b.ring(p(94 + 17 * k, 26 + 5 * k - 2.2 * k * k), W.unit(f + u * 0.1 - u * 0.12 * k), 29 - 5.4 * k, 18, 9, max(5, 10 - k), RUBY if k % 2 else JADE, fill=0.93)
    ball(b, p(182, 2), 12, u, GOLD, 10, 8)
    for e in (-1, 1):
        b.rod([p(70, 22, e * 28), p(64, 34, e * 52)], 15, 8, 25, GOLD, normal=u, fill=0.94)
        limb(b, [p(-82, 2, e * 16), p(-128, 26, e * 22), p(-168, -8, e * 26)], 11, RUBY, 18)
        limb(b, [p(-172, -6, e * 26), p(-178, 24, e * 26), p(-166, 44, e * 26)], 11, JADE, 16, lambda t: 1.3 - 0.8 * t)
    for k in range(3):
        g = 15 + 6 * k
        q = p(80 + 26 * k, 92 + 46 * k, 0)
        b.rod([q + u * g - f * g, q + u * g + f * g, q - u * g - f * g, q - u * g + f * g], 8, 8, 16, GOLD, normal=s, fill=0.94)


def ends(w):
    """You could always just put it in a box."""
    w.part = "paper"
    for e in (-1, 1):
        o = W.unit(X * e + UP * 0.34)
        a, b = W.tangent_pair(o)
        for k in range(13):
            g = math.tau * k / 13
            t = a * math.cos(g) + b * math.sin(g)
            for j in range(3):
                r = (92, 50, 96)[j]
                h = (462, 530, 610)[j]
                w.plate(o * h + t * r, W.unit(t + o * (0.8, 0.0, -0.45)[j] + np.cross(o, t) * 0.4 * (-1) ** k), W.unit(o + t * (-0.55, 0.0, 0.6)[j]), (math.tau * r / 13 * 0.90, 13, 72), GOLD if k % 2 else JADE)
        w.ring(o * 530, o, 62, 34, 17, 12, RUBY, fill=0.95)
    w.part = "label"
    side = -np.cross(UP, LACE)                                  # as it is read from outside
    v = W.unit(np.cross(LACE, side))
    mosaic(w, lambda x, y: (W.unit(LACE * 470 + side * x + v * y) * 478, W.unit(LACE * 470 + side * x + v * y), v), ("JJJJJJJJ", "JRRRJJRJ", "JJRJJRJJ", "JJRJJRRJ", "JJJJJJJJ"), 40, TEAM, thick=22, fill=0.95)


def paper(d):
    """Stars. And a bit where it did not reach."""
    gap = d @ W.unit(-Z * 0.9 - X * 0.5 + UP * 0.2)
    if gap > 0.80:                                              # it is a football
        n = [W.unit(np.array(q, float)) for q in ((0, 1, 1.618), (0, -1, 1.618), (0, 1, -1.618), (0, -1, -1.618), (1, 1.618, 0), (-1, 1.618, 0), (1, -1.618, 0), (-1, -1.618, 0), (1.618, 0, 1), (1.618, 0, -1), (-1.618, 0, 1), (-1.618, 0, -1))]
        return RUBY if max(float(d @ q) for q in n) > 0.93 else None
    if gap > 0.74:
        return JADE
    a = math.atan2(d[2], d[0])
    return GOLD if int(math.floor(a / 0.42)) % 2 == int(math.floor(math.asin(np.clip(d[1], -1, 1)) / 0.36)) % 2 else RUBY


def build(w):
    ends(w)
    face(w)
    elf(w)
    bicycle(w)
    bear(w, X * 780 + Z * 330 + UP * 190, -X * 1 - Z * 0.3)
    gifts(w)
    sack(w)
    wall(w, hole=lambda d: d[1] > 0.74)
    w.part = "floor"
    floor(w, UP, FLOOR, paper)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ LACE < 0.6 and abs(d[0]) < 0.8 and d[1] < 0.8:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.42, 0.10)[k % 2], math.tau * (k + 0.5) / 18)
        w.sow(d * 1100, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "label", "paper", "face", "glove", "elf", "tag", "bicycle", "ribbon", "bear", "bow", "gift", "neck", "seam", "patch")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 900 + X * 200 + UP * 230, UP * 30, UP, 104),
    "face": eye(UP * 500 + Z * 60, UP * 1000 - Z * 40, Z, 108),
    "bicycle": eye(-Z * 470 + UP * 230 + X * 80, -Z * 860 + UP * 110, UP, 112),
    "bear": eye(X * 330 + Z * 470 + UP * 260, X * 800 + Z * 330 + UP * 210, UP, 92),
    "elf": eye(-UP * 500 + Z * 420 - X * 60, X * 90 - UP * 900 + Z * 190, X * -0.3 + UP, 108),
    "football": eye((-Z * 0.9 - X * 0.5 + UP * 0.2) * 900, UP * 0, UP, 88),
    "gifts": eye(-X * 560 + UP * 330 + Z * 200, -X * 560 - UP * 640 - Z * 100, UP, 112),
}
PARTS = {"nucleus": "Meander", "membrane": "Pawprints", "cytoplasm": ("Dart", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Mass"), ("Firefly", "Charge"), ("Swift", "Space"), ("Isopod", "Time"))]
HIVES = []
