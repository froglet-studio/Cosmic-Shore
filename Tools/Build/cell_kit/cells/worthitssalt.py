"""A cathedral at the bottom of a salt mine, cut by the men who worked there, in their dinner hour."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "worthitssalt"
SEED = 983
NAME = "Worth Their Salt"
DESCRIPTION = "A church at the bottom of a salt mine. Three brothers cut it out of the wall in their dinner hours, and it took them sixty-seven years, and the floor and the stairs and the chandeliers are all salt. They made statues of themselves, with lamps, and one of the horse. The core is what they had for dinner. It is a boiled egg. Every one of them had brought something to put on it, and not one of them had thought to bring any salt."
ORIGIN = {
    "maker": "three miners, with the same picks they were paid to use",
    "today": "a cell is built up out of prisms; this one looks like what was left when the rest was taken away",
    "needs": "one material for everything, and light that comes from the chandeliers and not from the sky",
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


PAVE = -690.0
COLUMNS = [math.tau * (k + 0.5) / 8 for k in range(8)]


def pave(w):
    """Eight sided, cut out of one piece, and polished by everybody's boots."""
    w.part = "pave"
    for i in range(-12, 13):
        for j in range(-12, 13):
            x, z = i * 70.0, j * 70.0
            if math.hypot(x, z) > 850:
                continue
            ring = int(max(abs(x), abs(z), (abs(x) + abs(z)) * 0.7071) // 105)
            w.plate(X * x + Z * z + UP * PAVE, UP, Z, (65, 14, 65), RUBY if ring % 3 == 1 else (JADE if ring % 3 == 2 and (i + j) % 2 else W.BLUE))


def columns(w):
    """Left standing on purpose."""
    for n, lo in enumerate(COLUMNS):
        o = X * math.cos(lo) + Z * math.sin(lo)
        c = o * 868
        w.part = "column"
        turned(w, c + UP * (PAVE + 12), UP, [(0, 74), (34, 74), (56, 45), (560, 38), (990, 42), (1050, 66), (1086, 80)],
               lambda t, q: GOLD if t < 0.075 or t > 0.90 else JADE, course=62, pane=38, thick=15)
        w.part = "arch"                                         # from the head of each to the head of the next
        b = X * math.cos(lo + math.tau / 8) + Z * math.sin(lo + math.tau / 8)
        for off in (0, 40):
            pts = [W.unit(o * (1 - t) + b * t) * (866 + off * 0.1) + UP * (414 + off + 196 * math.sin(math.pi * t) ** 0.62) for t in np.linspace(0.05, 0.95, 13)]
            w.rod(pts, 40, 30, 58, GOLD if off else RUBY, normal=lambda q: W.unit(q * np.array([1, 0, 1])), fill=0.94)
        w.part = "rib"
        pts = [o * r + UP * math.sqrt(1085.0 ** 2 - r * r) for r in np.linspace(850, 190, 10)]
        w.rod(pts, 32, 32, 66, RUBY, normal=lambda q: W.unit(q), fill=0.94)
    w.part = "boss"
    w.ring(UP * 1064, UP, 190, 40, 34, 22, GOLD, fill=0.94)


def crystal(w, c, r, team):
    """Salt breaks square, however it is asked."""
    for n in (X, -X, Z, -Z, UP, -UP):
        w.plate(c + n * (r - 6), n, UP if abs(n[1]) < 0.5 else X, (2 * r - 14, 11, 2 * r - 14), team)


def chandeliers(w):
    """Every drop of it salt, boiled down until it was as clear as glass."""
    for n, lo in enumerate((math.tau / 8, 3 * math.tau / 8, 5 * math.tau / 8, 7 * math.tau / 8)):
        o = X * math.cos(lo) + Z * math.sin(lo)
        c = o * 560 + UP * 560
        w.part = "chain"
        w.rod([c + UP * 104, c + UP * (math.sqrt(1085.0 ** 2 - 560 ** 2) - 560 - 14)], 13, 13, 46, RUBY, normal=o, fill=0.92)
        w.part = "chandelier"
        for r, y in ((176, 0), (112, 74), (54, 134)):
            w.ring(c + UP * (y - 60), UP, r, 22, 17, max(8, int(r / 6)), GOLD, fill=0.95)
            many = max(6, int(r / 13))
            for k in range(many):
                g = math.tau * k / many
                q = c + (X * math.cos(g) + Z * math.sin(g)) * r + UP * (y - 60)
                crystal(w, q - UP * 38, 17, JADE)
                if r > 60 and k % 2 == 0:
                    crystal(w, q - UP * 82, 15, JADE)
                if k % 2:
                    w.part = "light"
                    w.rod([q + UP * 14, q + UP * 56], 13, 13, 21, GOLD, normal=X, fill=0.9)
                    w.part = "chandelier"
        for k in range(4):
            crystal(w, c - UP * (78 + 58 * k), 25 - 4 * k, JADE)


def brothers(w):
    """A fair likeness. The one on the left did the noses."""
    for n, lo in enumerate((math.tau * 0.125, math.tau * 0.25, math.tau * 0.375)):
        o = X * math.cos(lo) + Z * math.sin(lo)
        c = o * 800 + UP * (-330 + (40 if n == 1 else 0))
        p, f, u, s = loose(c, UP, -o)
        b = Big(w, c, (2.1, 2.4, 1.95)[n])
        coat = (JADE, RUBY, JADE)[n]
        w.part = "brother"
        turned(b, p(0, -112), u, [(0, 52), (60, 46), (104, 34)], lambda t, q, coat=coat: coat, course=21, pane=25, thick=11)
        ball(b, p(4, 22), 30, u, GOLD, 17, 11)
        for e in (-1, 1):
            b.plate(p(33, 27, e * 11), f, u, (10, 9, 10), RUBY)
            for k in range(3):
                b.plate(p(33 - 3 * k, 8 - 3 * k, e * (6 + 9 * k)), W.unit(f + s * e * 0.3 * k), s, (12 - 2 * k, 10, 9), RUBY)
        ball(b, p(37, 16), 8 + 3 * (n == 0), u, GOLD, 8, 7)
        w.part = "helmet"
        turned(b, p(2, 38), u, [(0, 42), (3, 32), (24, 25), (32, 7)], lambda t, q: RUBY if coat == JADE else JADE, course=13, pane=19, thick=9)
        b.ring(p(33, 53), f, 10, 13, 8, 6, GOLD, fill=0.93)
        w.part = "arm"
        for e in (-1, 1):
            hand = p(52, -20 if e < 0 else -44, e * 40)
            limb(b, [p(2, -22, e * 34), p(20, -52, e * 50), hand], 12, coat, 18)
        w.part = "tool"
        q = p(52, -20, -40)
        if n == 1:                                              # one egg cup
            turned(b, p(58, -30, 40), u, [(0, 17), (12, 6), (22, 18), (36, 20)], lambda t, q: GOLD, course=11, pane=13, thick=8)
        b.rod([q - u * 84, q + u * 70], 10, 10, 24, GOLD, normal=f, fill=0.95)
        b.rod([q + u * 64 + s * 52 - u * 16, q + u * 74, q + u * 64 - s * 52 - u * 16], 13, 13, 21, JADE if n != 1 else RUBY, normal=f, fill=0.94)
        w.part = "plinth"
        for y, r in ((-128, 66), (-152, 80)):
            b.ring(p(0, y), u, r, 21, 14, 13, GOLD if y > -140 else W.BLUE, fill=0.94)


def horse(w):
    """Came down in 1851 and would not get back in the lift."""
    c = -Z * 770 - UP * 330
    p, f, u, s = loose(c, UP, X * 1 + Z * 0.25)
    b = Big(w, c, 1.95)
    w.part = "horse"
    ball(b, p(0, 0), 46, f, JADE, 21, 12, tall=1.55)
    limb(b, [p(62, 24), p(92, 66), p(104, 104)], 25, JADE, 19, lambda t: 1.15 - 0.3 * t)
    limb(b, [p(94, 118), p(126, 104), p(156, 82)], 21, JADE, 17, lambda t: 1.15 - 0.4 * t)
    for e in (-1, 1):
        b.plate(p(92, 142, e * 12), W.unit(f + s * e * 0.4), u, (11, 9, 24), GOLD)
        b.plate(p(114, 116, e * 24), W.unit(s * e), u, (10, 9, 11), RUBY)
        for x, bend in ((46, 1), (-50, -1)):
            limb(b, [p(x, -28, e * 25), p(x + 9 * bend, -76, e * 26), p(x, -124, e * 26)], 12, JADE, 18, lambda t: 1.35 - 0.5 * t)
            b.ring(p(x, -136, e * 26), u, 15, 15, 9, 7, RUBY, fill=0.93)
    w.part = "mane"
    for k in range(7):
        t = k / 6
        b.plate(p(40 + 56 * t, 62 + 74 * t), W.unit(-f + u * 0.5), W.unit(f * 0.55 + u), (13, 20, 17), RUBY)
    limb(b, [p(-70, 12), p(-98, -14), p(-104, -74)], 12, RUBY, 17, lambda t: 1.2 - 0.6 * t)
    w.part = "plinth"
    for x in (-60, -20, 20, 60):
        for z in (-26, 26):
            b.plate(p(x, -154, z), u, f, (48, 14, 37), GOLD)


def stairs(w):
    """Three hundred and seventy-eight. Everybody counts them going up."""
    n = 62
    for k in range(n):
        t = (k + 0.5) / n
        lo = -0.35 - 4.4 * t
        y = PAVE + 40 + 1310 * t
        r = min(985.0, math.sqrt(1085.0 ** 2 - y * y) - 66)
        o = X * math.cos(lo) + Z * math.sin(lo)
        if r < 300:
            break
        go = np.cross(UP, o)
        w.part = "stair"
        for j in (-1, 1):
            w.plate(o * (r + 29 * j) + UP * y, UP, o, (52, 17, 54), GOLD if k % 2 else W.BLUE)
        if k % 2:
            w.part = "rail"
            w.rod([o * (r - 62) + UP * (y + 4), o * (r - 62) + UP * (y + 74)], 13, 13, 33, RUBY, normal=o, fill=0.93)


def altar(w):
    """Facing the way out, which is up."""
    d = W.unit(X + UP * 0.06)
    w.part = "window"
    mosaic(w, on_wall(d, 1080, UP), ("....G....", "...GGG...", "..GJGJG..", ".GJJGJJG.", ".GRRGRRG.", ".GGGGGGG.", ".GJJGJJG.", ".GRRGRRG.", ".GJJGJJG.", ".GGGGGGG.", ".GRRGRRG."), 48, TEAM, thick=20, fill=0.94)
    w.part = "altar"
    for a in range(5):
        for b in range(2):
            w.plate(X * 800 + Z * (a - 2) * 66 + UP * (-560 + 62 * b), X, UP, (60, 16, 57), RUBY if a % 2 else GOLD)
        for b in range(2):
            w.plate(X * (816 + 60 * b) + Z * (a - 2) * 70 + UP * -462, UP, Z, (56, 16, 66), JADE)
    for e in (-1, 1):
        w.part = "candle"
        c = X * 840 + Z * e * 120 - UP * 448
        turned(w, c, UP, [(0, 17), (110, 17), (112, 5)], lambda t, q: W.BLUE, course=28, pane=17, thick=10)
        turned(w, c + UP * 120, UP, [(0, 5), (18, 15), (54, 3)], lambda t, q: GOLD, course=16, pane=13, thick=9)


def egg(w):
    """Four minutes. It would have been perfect."""
    w.part = "spoon"
    c = W.unit(UP * 0.86 + X * 0.12 + Z * 0.50)
    u = W.unit(Z * 0.75 + UP * 0.45 + X * 0.55)
    foot = c * 500
    w.rod([foot + u * 60, foot + u * 260, foot + u * 400 + UP * 24], 34, 17, 46, RUBY, normal=UP, fill=0.95)
    for r in (24, 54):
        w.ring(foot + u * -10, W.unit(UP - u * float(u @ UP)), r, 28, 15, int(r / 4.4), RUBY, fill=0.94)
    w.part = "soldier"
    for e in (-1, 1):
        g = W.unit(UP * 0.80 + X * 0.52 * e - Z * 0.30)
        for k in range(4):
            q = g * (486 + 46 * k)
            a, b = W.tangent_pair(g)
            for n in (a, -a, b, -b):
                w.plate(q + n * 23, n, g, (44, 12, 41), GOLD if k else JADE)


def cup(w):
    """Salt, like everything else down here. They did wonder."""
    w.part = "cup"
    turned(w, UP * 0, UP, [(-664, 270), (-640, 240), (-590, 84), (-505, 74), (-474, 190), (-385, 330), (-240, 440), (-96, 492)],
           lambda t, q: GOLD if t > 0.91 or t < 0.10 else (RUBY if 0.60 < t < 0.72 else JADE), course=50, pane=58, thick=17)


def yolk(d):
    """The top is off."""
    a = math.atan2(d[2], d[0])
    edge = 0.72 + 0.045 * math.sin(7 * a) + 0.03 * math.sin(16 * a + 1)
    if d[1] > 0.90:
        return GOLD
    if d[1] > edge:
        return JADE
    return None


def build(w):
    egg(w)
    cup(w)
    chandeliers(w)
    brothers(w)
    horse(w)
    altar(w)
    columns(w)
    stairs(w)
    pave(w)
    wall(w, hole=lambda d: d[1] < -0.62 or d[1] > 0.975)
    w.part = "floor"
    floor(w, UP, FLOOR, yolk)
    for n, d in enumerate(W.fibonacci(60)):
        if yolk(d) is None and d[1] > -0.1:
            w.sow(d * (FLOOR - 8), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((-0.12, 0.40)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1110, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "spoon", "soldier", "cup", "light", "chandelier", "chain", "brother", "helmet", "arm", "tool", "horse", "mane", "plinth", "window", "candle", "altar", "column", "arch", "stair", "rail", "rib", "boss", "pave")
    room.open_starts(w)


SHOTS = {
    "whole": eye(-X * 870 + UP * 330, X * 200 - UP * 90, UP, 104),
    "brothers": eye(Z * 470 - UP * 260 - X * 470, Z * 760 - UP * 270 + X * 130, UP, 100),
    "horse": eye(-Z * 420 - UP * 230 + X * 520, -Z * 780 - UP * 260, UP, 100),
    "chandelier": eye(X * 120 + UP * 470 + Z * 130, X * 396 + Z * 396 + UP * 560, UP, 104),
    "egg": eye(UP * 760 + Z * 640, UP * 200, UP, 88),
    "altar": eye(X * 470 - UP * 130, X * 1050 - UP * 50, UP, 104),
    "floor": eye(UP * -500 - X * 620, X * 300 - UP * 560, UP, 104),
    "up": eye(-UP * 560 + Z * 520, UP * 900 - X * 100, X, 100),
}
PARTS = {"nucleus": "Bismuth", "membrane": "Spillikins", "cytoplasm": ("Salt", "clumps"), "sky": "Skylights"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Earthstar", "element": "Space", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Morel", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Firefly", "Charge"), ("Olm", "Space"), ("Isopod", "Mass"), ("Harvestman", "Time"))]
HIVES = []
