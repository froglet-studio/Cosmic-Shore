"""The hold of an ark on the first night of the rain: fourteen pairs in fourteen stalls, and one pair still outside."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, angle, ball, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "twoofeverything"
SEED = 941
NAME = "Two of Everything"
DESCRIPTION = "The hold of a very large boat, on the first evening of the rain. Fourteen pairs are in, and in the right order, and all of them are looking at the core, because the core is the hay. There is a man on top of it with the list. He has ticked the lions and the rabbits and has begun to think about where he has put them. The door is still down at the far end. The unicorns said that they would be along in a minute."
ORIGIN = {
    "maker": "built out of gopher wood by one family, to measurements they had been given",
    "today": "a cell holds eight of a creature at most and lets them roam; this one holds two, and has their names on the door",
    "needs": "a wall of stalls, a face in every one, and no more than a pair of anything",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
FLOOR = 440.0
UP = np.array([0.0, 1.0, 0.0])
X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
HULL = 1120.0


def at(la, lo):
    return UP * math.sin(la) + (X * math.cos(lo) + Z * math.sin(lo)) * math.cos(la)


FACES = {
    "elephant": ("JJ.JJJ.JJ", "JJJJJJJJJ", "JJJGJGJJJ", "JJJJJJJJJ", "JJ.JJJ.JJ", "...JJJ...", "..RJJJR..", "...JJ....", "....JJJ.."),
    "lion": ("..RRRRR..", ".RRRRRRR.", "RRGGGGGRR", "RRGJGJGRR", "RRGGGGGRR", "RRGGRGGRR", ".RRGGGRR.", "..RRRRR.."),
    "giraffe": ("..R...R..", "..G...G..", "GGGGGGGGG", "..GJGJG..", "..RGGGR..", "..GGRGG..", "..GRGGG..", "..RRRRR..", "..RJRJR.."),
    "zebra": (".RR...RR.", "..JRRRJ..", "..RJJJR..", "..JRRRJ..", "..GJJJG..", "..JRRRJ..", "..RJJJR..", "..RRRRR..", "...RRR..."),
    "panda": ("RR.....RR", "RRJJJJJRR", ".JJJJJJJ.", ".JRRJRRJ.", ".JRGJGRJ.", ".JJJJJJJ.", ".JJJRJJJ.", "..JJJJJ.."),
    "pig": ("RR.....RR", ".RRRRRRR.", "RRRRRRRRR", "RRJRRRJRR", "RRRGGGRRR", "RRRGRGRRR", "RRRGGGRRR", ".RRRRRRR."),
    "frog": (".JJ...JJ.", "JGGJ.JGGJ", "JGRJJJRGJ", "JJJJJJJJJ", "JJJJJJJJJ", "JRRRRRRRJ", ".JJJJJJJ."),
    "owl": ("G.......G", "GGGGGGGGG", "GJJJGJJJG", "GJRJGJRJG", "GJJJRJJJG", "GGGGRGGGG", "GRGRGRGRG", ".GGGGGGG."),
    "rabbit": ("..JJ.JJ..", "..JR.RJ..", "..JR.RJ..", "..JJJJJ..", ".JGJJJGJ.", ".JJJRJJJ.", ".JJJJJJJ.", "...JGJ..."),
    "fox": ("GG.....GG", "GGG...GGG", "GGGGGGGGG", "GGRGGGRGG", ".JJGGGJJ.", "..JJGJJ..", "...JRJ..."),
    "penguin": ("..RRRRR..", ".RRRRRRR.", ".RJJRJJR.", ".RJGJGJR.", ".RJJGJJR.", ".RJGGGJR.", ".RJJJJJR.", "..JJJJJ.."),
    "cow": ("G.......G", "GG.....GG", "RRRJJJJJJ", ".RRJJJJ..", ".RGJJJGJ.", "..JJJJJ..", "..GGGGG..", "..GRGRG..", "..GGGGG.."),
    "sheep": (".JJJJJJJ.", "JJJJJJJJJ", "JJRRRRRJJ", "RRRGRGRRR", "JJRRRRRJJ", ".JRRRRRJ.", "..RRJRR..", "...RRR..."),
    "tiger": (".GG...GG.", ".GGGRGGG.", "GRGGRGGRG", "GGJGGGJGG", "RRGGGGGRR", "GGJJRJJGG", "RGJJJJJGR", "..GJJJG.."),
    "unicorn": ("....G....", "....G....", ".J.GGG.J.", ".JJJJJJJ.", "..JRJRJ..", "..JJJJJ..", "..JJJJJ..", "..RRRRR..", "...RRR..."),
}
STEP = math.tau / 8
TIERS = (("lion", "rabbit", "elephant", "pig", "owl", "giraffe", "frog"), ("cow", "fox", "sheep", "penguin", "tiger", "zebra", "panda"))
STALLS = [(who, (0.36, -0.30)[t], STEP * (k + 1), t) for t, row in enumerate(TIERS) for k, who in enumerate(row)]
TEAM = {"J": JADE, "R": RUBY, "G": GOLD}


def pairs(w):
    """In, and in the right order."""
    for n, (who, la, lo, _t) in enumerate(STALLS):
        w.part = "face"
        for e in (-1, 1):
            tilt = 0.016 * e * (1 if n % 2 else -1)
            d = at(la + tilt, lo + e * 0.170 / math.cos(la))
            mosaic(w, on_wall(d, 1010, UP, 105, 190), FACES[who], 34, TEAM, thick=24, fill=0.97)


def stalls(w):
    """One plank between the lions and the rabbits."""
    for t, la in enumerate((0.36, -0.30)):
        for k in range(8):
            lo = STEP * (k + 0.5)
            w.part = "post"
            w.rod([at(la + s, lo) * 960 for s in np.linspace(-0.215, 0.235, 8)], 34, 30, 60, GOLD, normal=lambda q: W.unit(q), fill=0.95)
        for lift, wide in ((-0.225, 50), (0.245, 30)):
            w.part = "rail"
            r = 950
            n = int(round(math.tau * math.cos(la + lift) * r / 84))
            for b in range(n):
                lo = math.tau * (b + 0.5) / n
                if abs((lo + math.pi) % math.tau - math.pi) < STEP * 0.46:
                    continue
                d = at(la + lift, lo)
                w.plate(d * r, d, W.unit(np.cross(UP, d)), (wide, 24, math.tau * math.cos(la + lift) * r / n * 0.93), GOLD if wide > 40 else W.BLUE)
        w.part = "straw"
        for k in range(1, 8):
            for j in range(11):
                lo = STEP * k + (j - 5) * 0.062
                d = at(la - 0.180 + 0.012 * math.sin(j * 2.4), lo)
                w.plate(d * 925, W.unit(d + UP * 0.6), W.unit(np.cross(UP, d) + UP * 0.6 * math.sin(j * 3.1 + k)), (11, 10, 62), GOLD)


def door(w):
    """Down. It has let a good deal in already."""
    w.part = "plank"
    for a in range(9):
        for b in range(5):
            w.plate(X * (760 + 42 * a) - UP * (392 + 8 * a) + Z * (b - 2) * 74, UP, Z, (38, 17, 70), RUBY if a % 2 else W.BLUE)
    w.part = "jamb"
    for e in (-1, 1):
        w.rod([X * 1010 + Z * 262 * e - UP * 350, X * 1010 + Z * 262 * e + UP * 350], 42, 34, 66, RUBY, normal=X, fill=0.95)
        w.rod([X * 780 + Z * 196 * e - UP * 372, X * 1010 + Z * 250 * e + UP * 330], 13, 13, 56, JADE, normal=UP, fill=0.94)
    w.rod([X * 1010 + UP * 384 - Z * 250, X * 1010 + UP * 384 + Z * 250], 46, 36, 70, RUBY, normal=X, fill=0.95)
    w.part = "late"
    for e, up in ((-1, -40), (1, 20)):
        mosaic(w, on_wall(X * 1100 + Z * e * 126 + UP * up, 1105, UP + Z * 0.10 * e, 60, 170), FACES["unicorn"], 28, TEAM, thick=20, fill=0.97)


def ribs(w):
    """Whoever drew this had only ever built a barn."""
    w.part = "rib"
    for x in (-760, -430, 0, 430, 760):
        r = math.sqrt(1096.0 ** 2 - x * x)
        n = int(round(math.tau * r / 90))
        for k in range(n):
            f = math.tau * k / n
            o = UP * math.cos(f) + Z * math.sin(f)
            w.plate(X * x + o * r, W.unit(X * x + o * r), np.cross(X, o), (44, 30, math.tau * r / n * 0.93), RUBY)
    w.part = "hull"
    rows = 38
    for a in range(rows):
        la = -1.42 + 2.72 * (a + 0.5) / rows
        n = max(4, int(round(math.tau * math.cos(la) * HULL / 118)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.37 * (a % 3)) / n)
            if d[0] > 0.885 and abs(d[1]) < 0.36 or d[1] > 0.93:
                continue
            w.plate(d * (HULL + 14), d, W.unit(np.cross(UP, d)), (2.72 / rows * HULL * 0.90, 14, math.tau * math.cos(la) * HULL / n * 0.95), W.BLUE)


def gallery(w):
    """To walk along with a bucket. There is only one bucket."""
    for k in range(66):
        lo = math.tau * (k + 0.5) / 66
        if abs((lo + math.pi) % math.tau - math.pi) < 0.46:
            continue
        d = at(0, lo)
        w.part = "gallery"
        for j in range(3):
            w.plate(d * (748 + 47 * j) + UP * 26, UP, d, (math.tau * (748 + 47 * j) / 66 * 0.90, 15, 44), W.BLUE if j else GOLD)
        if k % 3 == 0:
            w.part = "baluster"
            w.rod([d * 734 + UP * 38, d * 734 + UP * 104], 13, 13, 33, JADE, normal=d, fill=0.94)
        w.part = "handrail"
        w.plate(d * 734 + UP * 116, UP, np.cross(UP, d), (17, 13, math.tau * 734 / 66 * 0.94), JADE)
    for lo in (STEP * 1.5, STEP * 3.5, STEP * 6.5):             # ladders, down to the cows and up to the lions
        d, s = at(0, lo), np.cross(UP, at(0, lo))
        for a, b in ((d * 700 + UP * 20, d * 836 - UP * 420), (d * 700 + UP * 40, d * 836 + UP * 400)):
            w.part = "ladder"
            for e in (-1, 1):
                w.rod([a + s * e * 42, b + s * e * 42], 15, 15, 56, RUBY, normal=d, fill=0.94)
            for j in range(9):
                w.plate(a + (b - a) * (j + 0.5) / 9, d, s, (11, 11, 62), GOLD)
    for k in range(8):
        d = at(0.62 if k % 2 else 0.42, STEP * (k + 0.5))
        c = d * 720
        w.part = "lantern"
        w.rod([c + UP * 44, c + UP * (math.sqrt(1080.0 ** 2 - (d[0] ** 2 + d[2] ** 2) * 720 ** 2) - c[1] - 16)], 9, 9, 60, JADE, normal=X, fill=0.94)
        turned(w, c - UP * 40, UP, [(0, 22), (10, 34), (60, 34), (76, 14)], lambda t, q: GOLD if 0.2 < t < 0.75 else RUBY, course=22, pane=26, thick=10)


def noah(w):
    """Has thought of the woodworm."""
    c = UP * 452
    b = Big(w, c, 1.75)
    p, f, u, s = loose(c, UP, X * 0.9 + Z * 0.35)
    w.part = "beard"
    b.plate(p(39, 118), W.unit(f + u * 0.15), u, (38, 13, 26), W.BLUE)
    for k in range(4):
        b.plate(p(44 + 1.5 * k, 98 - 19 * k), W.unit(f + u * 0.1), u, (46 - 9 * k, 12, 17), W.BLUE)
    w.part = "man"
    for e in (-1, 1):
        b.ring(p(36, 143, e * 14), W.unit(f + s * e * 0.3), 8, 10, 7, 6, RUBY, fill=0.95)
    ball(b, p(0, 138), 30, u, GOLD, 18, 11)
    turned(b, p(0, 2), u, [(0, 56), (56, 44), (104, 28)], lambda t, q: JADE if int(t * 5) != 3 else GOLD, course=21, pane=26, thick=11)
    limb(b, [p(4, 92, -30), p(40, 78, -46), p(70, 100, -30)], 11, JADE, 21)
    limb(b, [p(4, 92, 30), p(28, 74, 54), p(50, 98, 62)], 11, JADE, 21)
    w.part = "list"                                             # it goes on
    q0 = p(78, 128, -8)
    q0 = c + (q0 - c) * 1.75
    side = s
    pts = [q0 + u * 60, q0, q0 - u * 90 + f * 26]
    d0 = W.unit(X * 0.9 + Z * 0.35)
    for x in np.linspace(0, 1, 26):
        g = 0.62 + 1.55 * x
        o = UP * math.cos(g) + d0 * math.sin(g)
        o = W.unit(o + np.cross(UP, d0) * 0.55 * math.sin(2.6 * x) * x)
        pts.append(o * (520 + 28 * math.sin(9 * x)))
    path = W.resample(pts, 36)
    for a, b_ in zip(path, path[1:]):
        m, go = (a + b_) / 2, W.unit(b_ - a)
        n = W.unit(np.cross(go, side))
        t = np.cross(n, go)
        for e in (-1, 0, 1):
            w.plate(m + t * e * 44, n, go, (40, 11, 32), RUBY if e else JADE)


def dove(w):
    """Early, but keen."""
    c = UP * 880 - X * 210 + Z * 60
    p, f, u, s = loose(c, UP, X)
    b = Big(w, c, 1.5)
    w.part = "dove"
    for e in (-1, 1):
        for k in range(5):
            b.plate(p(-4 - 9 * k, 14 + 15 * k, e * (30 + 24 * k)), W.unit(u - s * e * 0.55), f, (22, 10, 66 - 7 * k), JADE)
    ball(b, p(0, 0), 26, u, JADE, 17, 10)
    ball(b, p(36, 20), 15, u, JADE, 12, 9)
    b.rod([p(52, 19), p(70, 16)], 9, 9, 18, GOLD, normal=u, fill=0.95)
    for k in range(-2, 3):
        b.plate(p(-52, 2, 13 * k), u, W.unit(-f + s * 0.18 * k), (11, 9, 50), JADE)


def stores(w):
    """Below the water line: water, which he had not thought through."""
    for k in range(9):
        lo = math.tau * k / 9 + 0.3
        d = at(-1.02 + 0.10 * (k % 2), lo)
        w.part = "barrel"
        turned(w, d * 1070, -d, [(0, 62), (70, 84), (140, 84), (210, 62)], lambda t, q, k=k: RUBY if 0.16 < t < 0.30 or 0.70 < t < 0.84 else (GOLD, JADE)[k % 2], course=30, pane=44, thick=13)


def hay(d):
    a = math.atan2(d[2], d[0])
    return GOLD if math.sin(5 * a + 7 * d[1]) + math.sin(9 * d[1] - 4 * a) > 0.55 else None


def straws(w):
    w.part = "straws"
    for k, d in enumerate(W.fibonacci(150)):
        if d[1] > 0.80:
            continue
        t = W.unit(np.cross(d, UP * math.sin(k) + X * math.cos(k * 1.7)))
        w.rod([d * 446, d * 476 + t * 22, d * 488 + t * 66], 10, 10, 34, GOLD, normal=d, fill=0.94)


def build(w):
    noah(w)
    dove(w)
    pairs(w)
    door(w)
    gallery(w)
    stalls(w)
    stores(w)
    ribs(w)
    straws(w)
    w.part = "floor"
    floor(w, UP, FLOOR, hay)
    for n, d in enumerate(W.fibonacci(56)):
        if d[1] < 0.75:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(16):
        d = at((0.03, 0.64)[k % 2], STEP * (k // 2 + 0.5))
        w.sow(d * 1075, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "beard", "man", "list", "dove", "late", "face", "post", "jamb", "plank", "baluster", "handrail", "ladder", "lantern", "gallery", "barrel", "rib")
    room.open_starts(w)


def pair(t, k, back=390):
    d = at((0.36, -0.30)[t], STEP * (k + 1))
    return eye(d * (985 - back), d * 985, UP, 92)


SHOTS = {
    "whole": eye(at(0.10, math.pi) * 880 + UP * 120, at(0.0, 0.0) * 300, UP, 108),
    "late": eye(X * 640 + UP * 60, X * 1100 - UP * 10, UP, 92),
    "lions": eye(at(0.12, STEP * 1.5) * 560, at(0.08, STEP * 1.5) * 985, UP, 116),
    "elephants": pair(0, 2),
    "penguins": pair(1, 3),
    "list": eye(at(0.86, 0.95) * 900, UP * 600, UP, 88),
    "far": eye(at(0.05, STEP * 5.5) * 470 + UP * 40, at(0.03, STEP * 5.5) * 985, UP, 118),
}
PARTS = {"nucleus": "Cone", "membrane": "Twobytwo", "cytoplasm": ("Boat", "clumps"), "sky": "Murk"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Elephant", "element": "Mass", "count": 4},
    {"species": "Giraffe", "element": "Time", "count": 3},
    {"species": "Zebra", "element": "Charge", "count": 4},
    {"species": "Swallow", "element": "Space", "count": 4},
    {"species": "Penguin", "element": "Mass", "count": 3},
]
HIVES = []
