"""Inside a ghost train, between rides, where the ghost is having a cup of tea."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, box, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "fiveminutes"
SEED = 1069
NAME = "He Does the Half Past As Well"
DESCRIPTION = "Inside a ghost train, on a pier, in the five minutes between rides. The core is the ghost. There is only one. He does the moan and the chains and the cold hand on the back of the neck, and on Saturdays he does the tickets. He is having his tea. The skeleton is on a hook until quarter past and the spider needs oil. There is a car coming round now with a boy in it who did not want to come, and his sister, who did, and has her eyes shut. The ghost can hear them. He puts the cup down where he will remember it. He always lets the small ones see him first, a little way off, so that they can say that they were not scared."
ORIGIN = {
    "maker": "a man called Len, in the winter of 1961, with a lot of black paint",
    "today": "a cell has something living in it; this one has a job",
    "needs": "a railway all the way round, with everything in the dark waiting its turn",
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

FACE = W.unit(Z + UP * 0.12)


def way(t):
    """Two shillings, all the way round."""
    a = math.tau * t
    return at(-0.34 + 0.17 * math.sin(2 * a + 0.6), a) * 850


def frame(t):
    c = way(t)
    go = W.unit(way(t + 0.004) - way(t - 0.004))
    side = W.unit(np.cross(go, UP))
    return c, go, W.unit(np.cross(side, go)), side


def rails(w):
    n = 90
    for k in range(n):
        c, go, up, side = frame(k / n)
        w.part = "rail"
        for e in (-1, 1):
            q = frame((k + 1) / n)
            w.rod([c + side * e * 52, q[0] + q[3] * e * 52], 15, 17, 200, JADE, normal=up, fill=0.95)
        w.part = "sleeper"
        w.plate(c - up * 22, up, side, (30, 16, 156), RUBY if k % 6 == 0 else W.BLUE)
        if k % 10 == 5:
            w.part = "post"
            q = c - up * 40
            while np.linalg.norm(q - UP * 62) < 1080:
                w.plate(q - UP * 32, side, UP, (28, 28, 58), RUBY)
                q = q - UP * 62


def car(w, t, team, trim, who):
    """Keep your arms inside. Everybody says that."""
    c, go, up, side = frame(t)
    c = c + up * 54
    p, f, u, s = loose(c, up, go)
    w.part = "car"
    for e in (-1, 1):
        for a in range(4):
            for j in range(2):
                w.plate(p(-66 + 44 * a, 6 + 40 * j, e * 66), s, u, (41, 14, 38), team if j else trim)
        for a in (-1, 1):
            w.ring(p(52 * a, -26, e * 68), s, 18, 14, 14, 9, GOLD if team != GOLD else JADE, fill=0.94)
    for a in (-2, -1, 0, 1, 2):
        w.plate(p(94 - 6 * abs(a), 26, a * 27), W.unit(f + s * a * 0.25), u, (25, 14, 78), trim)
        w.plate(p(-92, 46, a * 27), f, u, (25, 14, 118), team)
        w.plate(p(0, -12, a * 26), u, f, (24, 12, 170), team)
    for n, (e, kid, hair, how) in enumerate(who):
        w.part = "rider"
        limb(w, [p(-30, 24, e), p(-28, 78, e)], 22, kid, 21)
        ball(w, p(-24, 112, e), 27, u, GOLD if kid != GOLD else JADE, 15, 11)
        for a in range(3):
            w.plate(p(-28 - 10 * (a == 1), 142, e + (a - 1) * 18), u, f, (17, 11, 44), hair)
        for z in (-1, 1):
            if how == "up":
                limb(w, [p(-28, 72, e + z * 22), p(-22, 112, e + z * 42), p(-14, 172, e + z * 44)], 8, kid, 17)
            else:                                               # hands over eyes
                limb(w, [p(-28, 68, e + z * 22), p(8, 72, e + z * 28), p(6, 112, e + z * 10)], 8, kid, 16)


def ghost(w):
    """He is quite a small man, under it."""
    side = np.cross(UP, FACE)
    w.part = "sheet"
    n = 34
    for a in range(5):
        for k in range(n):
            g = math.tau * (k + 0.5 * (a % 2)) / n
            o = X * math.cos(g) + Z * math.sin(g)
            r = 462 + 9 * a + (6 + 9 * a) * math.cos(8 * g)
            y = -120 - 80 * a - (26 * math.cos(8 * g) if a == 4 else 0)
            w.plate(o * r + UP * y, W.unit(o + UP * 0.12), UP, (math.tau * r / n * 0.92, 15, 76), GOLD if a == 4 else W.BLUE)
    w.part = "eye"
    for e in (-1, 1):
        for a in range(-2, 3):
            for b in range(-1, 2):
                if abs(a) == 2 and b:
                    continue
                q, m = spot(FACE, e * 0.27 + 0.092 * b, 0.24 + 0.092 * a, 474)
                w.plate(q, m, UP, (42, 24, 42), RUBY)
    w.part = "mouth"
    for k in range(-3, 4):
        q, m = spot(FACE, 0.075 * k, -0.13 - 0.045 * math.cos(k * 0.5), 474)
        w.plate(q, m, UP, (35, 22, 30), RUBY)
    w.part = "arm"
    for e in (-1, 1):
        a = side * e * 430 + UP * 60 + FACE * 120
        b = side * e * 600 - UP * 60 + FACE * 300
        c = side * e * (250 if e > 0 else 330) - UP * (100 if e > 0 else -10) + FACE * 590
        limb(w, [a, b, c], 52, W.BLUE, 44, lambda t: 1.2 - 0.45 * t)
        ball(w, c, 34, UP, GOLD, 22, 12)
    w.part = "cup"
    c = side * 215 - UP * 20 + FACE * 640
    turned(w, c, UP, [(-52, 30), (-44, 48), (30, 66), (52, 70)], lambda t, q: JADE, course=25, pane=26, thick=12)
    w.ring(c + side * 88, FACE, 30, 20, 13, 9, JADE, fill=0.94)
    w.ring(c - UP * 62, UP, 76, 38, 11, 14, GOLD, fill=0.94)
    for k in range(3):
        w.plate(c + UP * (92 + 38 * k) + side * 17 * math.sin(k * 1.5), FACE, W.unit(UP + side * 0.5 * math.cos(k * 1.5)), (13, 9, 34), GOLD)


def skeleton(w):
    """Off until quarter past."""
    d = at(0.24, 2.55)
    c = d * 880
    p, f, u, s = loose(c, UP, -d)
    b = Big(w, c, 2.0)
    w.part = "skeleton"
    ball(b, p(0, 88), 32, u, GOLD, 16, 11)
    for e in (-1, 1):
        b.plate(p(30, 92, e * 13), f, u, (13, 10, 14), RUBY)
        limb(b, [p(0, 40, e * 40), p(6, -12, e * 62), p(34, -38 + 70 * (e > 0), e * 74)], 7, GOLD, 17)
        limb(b, [p(0, -62, e * 18), p(12, -112, e * 24), p(-6, -160, e * 26), p(18, -166, e * 30)], 8, GOLD, 18)
    b.rod([p(24, 64, x) for x in (-13, 0, 13)], 9, 8, 12, JADE, normal=f, fill=0.8)
    b.rod([p(-4, 58), p(-4, -56)], 11, 11, 16, GOLD, normal=f, fill=0.86)
    for j in range(4):
        b.ring(p(0, 34 - 21 * j), u, 34 - 3 * j, 9, 9, 10, GOLD, fill=0.94)
    b.ring(p(0, -58), u, 24, 13, 13, 9, JADE, fill=0.94)
    w.part = "hook"
    top = p(0, 88) + UP * 90
    while np.linalg.norm(top) < 1085:
        w.plate(top, f, UP, (13, 13, 36), RUBY)
        top = top + UP * 40


def spider(w):
    """One of the legs is a coat hanger."""
    d = at(0.52, 0.02)
    c = d * 850
    p, f, u, s = loose(c, UP, -d)
    w.part = "spider"
    ball(w, p(-50, 14), 80, u, RUBY, 32, 14)
    ball(w, p(50, 0), 50, u, RUBY, 25, 13)
    for a in range(4):
        w.plate(p(96, 12 + 16 * (a % 2), (a - 1.5) * 22), f, u, (15, 12, 16), GOLD)
    for e in (-1, 1):
        for a in range(4):
            x = 60 - 36 * a
            limb(w, [p(x, 10, e * 48), p(x * 1.8, 112, e * 142), p(x * 2.4, -70, e * 226)], 11, GOLD if (e, a) == (1, 2) else RUBY, 30)
    w.part = "spring"
    pts = [c + UP * (92 + 4.6 * k) + (X * math.cos(k * 0.62) + Z * math.sin(k * 0.62)) * 34 for k in range(60)]
    w.rod([q for q in pts if np.linalg.norm(q) < 1092], 10, 10, 26, JADE, normal=UP, fill=0.94)


def coffin(w):
    """Somebody keeps sandwiches in it."""
    d = at(0.10, 3.95)
    c = d * 930
    p, f, u, s = loose(c, UP, -d)
    w.part = "coffin"
    half = ((-170, 58), (-60, 78), (70, 110), (170, 70))
    for (y0, h0), (y1, h1) in zip(half, half[1:]):
        m = max(2, int(round((y1 - y0) / 52)))
        for j in range(m):
            t = (j + 0.5) / m
            y, h = y0 + (y1 - y0) * t, h0 + (h1 - h0) * t
            for e in (-1, 1):
                w.plate(p(0, y, e * h), W.unit(s * e - u * (h1 - h0) / (y1 - y0)), u, (92, 15, (y1 - y0) / m * 0.95), GOLD)
                w.plate(p(-52, y, e * h * 0.5), f, u, (h * 0.94, 14, (y1 - y0) / m * 0.95), RUBY)
                w.plate(p(66 + h * 0.5 * (e + 1) * 0.75, y, 128 + h * 0.5 * (e + 1) * 0.6), W.unit(f * 0.62 - s * 0.78), u, (h * 0.92, 14, (y1 - y0) / m * 0.95), GOLD)
    w.part = "hand"
    limb(w, [p(-10, -20, 20), p(70, 10, 30), p(120, 70, 10)], 17, JADE, 26)
    for k in range(4):
        w.rod([p(122, 84, 10 + (k - 1.5) * 13), p(140 - 8 * abs(k - 1.5), 134, 10 + (k - 1.5) * 24)], 10, 10, 24, JADE, normal=f, fill=0.94)


def bats(w):
    w.part = "bat"
    for k in range(9):
        if k == 2:
            continue                                            # that one is at the menders, and he likes to see out
        d = at(0.42 + 0.30 * math.sin(k * 2.2), math.tau * k / 9 + 0.12)
        c = d * (900 + 60 * math.sin(k * 3.1))
        p, f, u, s = loose(c, UP + d * 0.2, np.cross(UP, d) + UP * 0.2 * math.sin(k))
        team = JADE if k % 2 else GOLD
        ball(w, c, 21, u, team, 14, 10, tall=1.2)
        for e in (-1, 1):
            w.plate(p(14, 30, e * 11), f, u, (9, 9, 20), team)
            for j in range(3):
                w.plate(p(-6 - 7 * j, 10 + 16 * (1 - abs(j - 0.7)), e * (40 + 37 * j)), W.unit(u + s * e * (0.4 - 0.45 * j)), W.unit(s * e + f * 0.1), (54 - 11 * j, 9, 34), team)


def way_out(w):
    """Through his mouth. The council has written twice."""
    d = at(-0.10, 5.35)
    p = on_wall(d, 1086, UP)
    w.part = "gate"
    for k in range(30):
        g = math.tau * k / 30
        for j in range(2):
            q, n, v = p((216 + 44 * j) * math.cos(g), (206 + 44 * j) * math.sin(g))
            q0 = p(0, 0)[0]
            w.plate(q, n, W.unit(q - q0), (math.tau * (212 + 44 * j) / 30 * 0.92, 30, 41), RUBY if j == 0 else GOLD)
    for k in range(-2, 3):
        q, n, v = p(k * 62, 174 - 9 * k * k)
        w.plate(q, n, v, (52, 26, 78), JADE)
    for e in (-1, 1):
        q, n, v = p(e * 128, 350)
        ball(w, q + n * 20, 66, n, GOLD, 30, 14)
        w.plate(q + n * 94, n, v, (30, 16, 40), RUBY)
    w.part = "sign"
    L = {"B": ("XX.", "X.X", "XX.", "X.X", "XX."), "O": ("XXX", "X.X", "X.X", "X.X", "XXX")}
    for word, la, lo, team in (("BOO", 0.02, 1.57, GOLD), ("BOO", 0.02, -1.45, JADE)):
        rows = tuple(".".join(L[ch][q] for ch in word) for q in range(5))
        mosaic(w, on_wall(at(la + 0.2, lo), 1092, UP), rows, 52, {"X": team}, thick=20, fill=0.95)


def build(w):
    ghost(w)
    skeleton(w)
    spider(w)
    coffin(w)
    car(w, 0.135, RUBY, GOLD, ((-26, JADE, RUBY, "shut"), (26, GOLD, JADE, "up")))
    car(w, 0.095, JADE, GOLD, ((0, RUBY, JADE, "up"),))
    car(w, 0.055, GOLD, RUBY, ())
    rails(w)
    way_out(w)
    bats(w)
    out = at(-0.10, 5.35)
    wall(w, hole=lambda d: d @ out > 0.984, team=lambda d: W.BLUE)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.1 and d[1] > 0.0:
            w.sow(d * (FLOOR - 8), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.80, -0.85)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1105, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "cup", "arm", "sheet", "rider", "car", "skeleton", "spider", "coffin", "hand", "gate", "sign", "rail", "sleeper", "bat", "spring", "hook", "post")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 830 + X * 150 + UP * 360, UP * -40, UP, 110),
    "ghost": eye(FACE * 1000 + UP * 210, UP * -20, UP, 88),
    "car": eye(at(0.06, math.tau * 0.185) * 800, way(0.12) + UP * 60, UP, 92),
    "skeleton": eye(at(0.42, 2.30) * 600, at(0.20, 2.55) * 900, UP, 104),
    "spider": eye(at(0.36, 0.25) * 580, at(0.50, 0.02) * 870, UP, 100),
    "coffin": eye(at(0.20, 3.72) * 580, at(0.08, 3.95) * 930, UP, 100),
    "out": eye(at(0.04, 5.0) * 640, at(0.0, 5.35) * 1086, UP, 108),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Gaslights", "cytoplasm": ("Broomcupboard", "streams"), "sky": "Jackolanterns"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "Panda", "element": "Time", "count": 4},
    {"species": "Weaver", "element": "Charge", "count": 4},
    {"species": "Raccoon", "element": "Space", "count": 4},
    {"species": "Skunk", "element": "Mass", "count": 3},
]
HIVES = []
