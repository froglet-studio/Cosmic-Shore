"""A mermaid's cave, at the bottom of the sea, with everything in it that people have dropped."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "keepingdry"
SEED = 1129
NAME = "For Keeping Dry"
DESCRIPTION = "A cave at the bottom of the sea, where a mermaid keeps what people drop. The core is the mermaid. She has worked most of it out. The boots are for anemones. The bicycle goes on the ceiling, because it is a lamp, and the little fish have shown her how it lights. The bath is a boat for when there is too much water. She has had the umbrella for a week. She has had it open and she has had it shut, and she has sat under it for a whole tide, and she asked a sailor once, through a porthole, and he said that it is for keeping dry. She has been very polite about it. She does not think he was well."
ORIGIN = {
    "maker": "four hundred years of people leaning over the side",
    "today": "a cell's things grow there; these all fell in",
    "needs": "everything familiar and everything in the wrong place, with hair like weed",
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

FACE = W.unit(Z + UP * 0.10)
MOUTH = W.unit(-X * 0.80 + UP * 0.36 + Z * 0.30)


def maid(w):
    """She does like to know."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        c = W.unit(FACE + side * e * 0.33 + UP * 0.10) * 480
        n = W.unit(c)
        for j, (r, team) in enumerate(((22, RUBY), (56, JADE), (88, W.BLUE))):
            many = (5, 11, 16)[j]
            for k in range(many):
                g = math.tau * (k + 0.5 * (j % 2)) / many
                o = np.cross(UP, n) * math.cos(g) + UP * math.sin(g)
                w.plate(c + n * (24 - 8 * j) + o * r, n, o, (math.tau * r / many * 0.9, 20, 30), team)
        for k in range(4):                                      # one up, because of the umbrella
            q = c + n * 26 + UP * (136 + 30 * (e > 0) - 7 * (k - 1.5) ** 2) + np.cross(UP, n) * 40 * (k - 1.5)
            w.plate(q, n, W.unit(np.cross(UP, n)), (24, 20, 37), RUBY)
    w.part = "nose"
    ball(w, spot(FACE, 0, -0.10, 492)[0], 34, UP, GOLD, 21, 12)
    w.part = "mouth"
    for k in range(-2, 3):
        q, m = spot(FACE, 0.072 * k + 0.05, -0.36 + 0.020 * k, 478)
        w.plate(q, m, W.unit(np.cross(UP, m) - UP * 0.25), (24, 22, 33), RUBY)
    w.part = "hair"
    n = 26
    for k in range(n):
        lo = math.pi / 2 + 0.92 + (math.tau - 1.84) * k / (n - 1)
        d = at(0.78 + 0.12 * (k % 2), lo)
        out = W.unit(d * np.array([1, 0, 1]))
        sway = np.cross(UP, out)
        long = 420 + 120 * math.sin(k * 2.3)
        pts = []
        for t in np.linspace(0, 1, 11):
            y = 330 + 200 * math.sin(math.pi * t * 0.9) - 420 * t * t
            r = 300 + long * t ** 0.8
            q = out * r + UP * y + sway * 86 * t * math.sin(4.2 * t + k * 0.9)
            ln = np.linalg.norm(q)
            pts.append(q if 485 < ln < 1050 else W.unit(q) * min(max(ln, 485), 1050))
        w.rod(pts, 54, 15, 50, RUBY if k % 5 else GOLD, normal=lambda q: W.unit(q * 1.0 + UP * 60), fill=0.94)
    for k in range(9):                                          # a fringe, and a starfish in it
        q, m = spot(FACE, 0.11 * (k - 4), 0.72 - 0.010 * (k - 4) ** 2, 490)
        w.plate(q, W.unit(m + UP * 0.2), W.unit(UP + np.cross(UP, m) * 0.10 * (k - 4)), (52, 24, 120), RUBY)
    w.part = "star"
    c, m = spot(FACE, -0.42, 0.72, 530)
    a, b = W.tangent_pair(m)
    for k in range(5):
        o = a * math.cos(math.tau * k / 5) + b * math.sin(math.tau * k / 5)
        limb(w, [c, c + o * 52, c + o * 100], 22, GOLD, 22, lambda t: 1.1 - 0.7 * t)
    w.part = "arm"
    for e in (-1, 1):
        a = W.unit(X * e * 0.95 + Z * 0.36 - UP * 0.26) * 500
        b = X * e * (640 if e > 0 else 610) + Z * 330 - UP * (110 if e > 0 else 230)
        h = (X * 420 + Z * 640 + UP * 60) if e > 0 else (-X * 330 + Z * 560 - UP * 160)
        limb(w, [a, b, h], 40, GOLD, 40, lambda t: 1.12 - 0.35 * t)
        ball(w, h, 42, UP, GOLD, 24, 13)
    w.part = "tail"
    pts = [-UP * 490 - Z * 40, -UP * 620 + Z * 40, -UP * 760 + Z * 200, -UP * 800 + Z * 420, -UP * 690 + Z * 610, -UP * 540 + Z * 700]
    limb(w, pts, 150, lambda k, n: JADE if k % 4 else GOLD, 46, lambda t: 1.12 - 0.86 * t)
    c = pts[-1]
    up = W.unit(pts[-1] - pts[-2])
    for e in (-1, 1):
        for j in range(5):
            o = W.unit(up * (1.0 - 0.10 * j) + X * e * (0.30 + 0.26 * j))
            for r in range(3):
                w.plate(c + o * (62 + 70 * r) * (1 - 0.07 * j), W.unit(np.cross(o, X * e)), o, (40 + 13 * r, 12, 66), JADE if (j + r) % 2 else GOLD)


def umbrella(w):
    """Perhaps it is a hat."""
    c = X * 420 + Z * 640 + UP * 60
    up = W.unit(UP * 0.92 + X * 0.30 + Z * 0.05)
    w.part = "umbrella"
    w.rod([c - up * 150, c + up * 440], 15, 15, 50, GOLD, normal=Z, fill=0.95)
    a = W.unit(X - up * float(X @ up))
    w.rod([c - up * 150 - up * 40 * math.sin(g) + a * 34 * (1 - math.cos(g)) for g in np.linspace(0, math.pi, 7)], 15, 15, 24, GOLD, normal=Z, fill=0.94)
    top = c + up * 440
    b = np.cross(up, a)
    n = 8
    for k in range(n * 4):
        g = math.tau * (k + 0.5) / (n * 4)
        o = a * math.cos(g) + b * math.sin(g)
        for j in range(5):
            th = 0.16 + 0.23 * j
            q = top - up * 300 + (up * math.cos(th) + o * math.sin(th)) * 300 - up * 16 * abs(math.sin(g * n / 2)) * 0
            if np.linalg.norm(q) > 1095:
                continue
            w.plate(q, W.unit(up * math.cos(th) + o * math.sin(th)), W.unit(o * math.cos(th) - up * math.sin(th)), (math.tau * 300 * math.sin(th) / (n * 4) * 0.95, 13, 63), RUBY if (k // 4) % 2 else JADE)


def ceiling(w):
    """It lights when you go round it."""
    c = -X * 330 + UP * 800 + Z * 200
    p, f, u, s = loose(c, X * 0.3 - UP * 0.8 + Z * 0.7, X * 0.9 + UP * 0.35)
    w.part = "bicycle"
    for x in (-190, 190):
        w.ring(p(x, -40), s, 128, 20, 20, 23, JADE, fill=0.95)
        for k in range(8):
            g = math.tau * k / 8
            o = f * math.cos(g) + u * math.sin(g)
            w.rod([p(x, -40) + o * 20, p(x, -40) + o * 114], 7, 7, 48, GOLD, normal=s, fill=0.95)
    A, B, C, D, E = p(-190, -40), p(-16, -48), p(-70, 104), p(146, 112), p(190, -40)
    for a, b in ((A, B), (A, C), (B, C), (C, D), (B, D), (D, E)):
        go = W.unit(b - a)
        w.rod([a + go * 24, b - go * 24], 20, 20, 42, RUBY, normal=s, fill=0.95)
    w.rod([p(-120, 124), p(-40, 124)], 44, 17, 38, GOLD, normal=u, fill=0.95)
    w.rod([p(160, 134, -90), p(170, 140), p(160, 134, 90)], 17, 17, 34, GOLD, normal=u, fill=0.94)
    w.part = "fish"
    for k in range(26):
        g = math.tau * k / 26 * 2
        q = c + (X * math.cos(g) + (Z * 0.8 + UP * 0.5) * math.sin(g)) * (330 + 30 * math.sin(k * 1.7)) - UP * (60 + 26 * math.sin(k * 2.2))
        if np.linalg.norm(q) > 1085:
            continue
        go = W.unit(-X * math.sin(g) + (Z * 0.8 + UP * 0.5) * math.cos(g))
        w.plate(q, W.unit(np.cross(go, UP)), go, (22, 13, 38), GOLD if k % 3 else JADE)
        w.plate(q - go * 32, W.unit(np.cross(go, UP)), W.unit(go + UP), (18, 8, 18), JADE if k % 3 else GOLD)


def boot(w, c, look, team, flower):
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, 1.55)
    w.part = "boot"
    turned(b, p(0, 0), u, [(-10, 30), (30, 30), (84, 35), (96, 38)], lambda t, q: team if t < 0.86 else GOLD, course=17, pane=17, thick=9)
    limb(b, [p(-20, -22), p(20, -24), p(68, -28)], 28, team, 17, lambda t: 1.05 - 0.12 * t)
    for k in range(7):
        b.plate(p(-40 + 19 * k, -56), u, s, (17, 9, 46), GOLD)
    w.part = "anemone"
    for k in range(9):
        g = k * 2.4
        o = f * math.cos(g) + s * math.sin(g)
        r = 24 * math.sqrt(k / 9)
        limb(b, [p(0, 92) + o * r, p(0, 124) + o * (r + 8), p(0, 150) + o * (r + 24 + 5 * math.sin(k * 2))], 6, flower, 15)


def shelves(w):
    boot(w, X * 640 - UP * 560 + Z * 330, W.unit(-X * 0.5 + Z), RUBY, JADE)
    boot(w, X * 800 - UP * 440 + Z * 60, W.unit(-X * 0.8 + Z * 0.8), RUBY, GOLD)
    w.part = "bath"                                             # a boat, for when there is too much water
    c = -X * 640 - UP * 560 - Z * 210
    p, f, u, s = loose(c, UP, Z * 0.9 + X * 0.35)
    n = 26
    for a in range(4):
        r = (0.72, 0.90, 1.0, 1.08)[a]
        for k in range(n):
            g = math.tau * (k + 0.5 * (a % 2)) / n
            o = W.unit(f * math.cos(g) / 205 + s * math.sin(g) / 118)
            tang = -f * math.sin(g) * 205 + s * math.cos(g) * 118
            w.plate(p(205 * r * math.cos(g), -70 + 46 * a, 118 * r * math.sin(g)), W.unit(o - u * 0.35), W.unit(tang), (43, 15, float(np.linalg.norm(tang)) * r * math.tau / n * 0.92), GOLD if a == 3 else W.BLUE)
    w.rod([p(0, -50), p(0, 330)], 17, 17, 48, RUBY, normal=f, fill=0.95)        # a mast. It is a mop
    for k in range(9):
        g = math.tau * k / 9
        o = f * math.cos(g) + s * math.sin(g)
        w.rod([p(0, 338), p(0, 330) + o * 52, p(0, 262) + o * 74], 15, 11, 38, JADE, normal=o, fill=0.94)
    w.part = "phone"                                            # it rang, once
    c = X * 300 - UP * 420 - Z * 760
    p, f, u, s = loose(c, UP, W.unit(-c * np.array([1, 0, 1])) + X * 0.4)
    turned(w, c, u, [(-80, 118), (-30, 104), (30, 62), (64, 48)], lambda t, q: RUBY, course=32, pane=34, thick=14)
    for k in range(10):
        g = math.tau * k / 10
        o = W.unit(s * math.cos(g) + W.unit(u * 0.75 - f * 0.65) * math.sin(g))
        w.plate(p(86, 8) + o * 46, W.unit(f * 0.75 + u * 0.65), o, (21, 16, 21), GOLD)
    limb(w, [p(0, 76, -112), p(0, 116, -70), p(0, 124, 0), p(0, 116, 70), p(0, 76, 112)], 23, JADE, 27, lambda t: 1.3 - 0.75 * math.sin(math.pi * t))
    w.part = "clock"
    d = at(0.16, -0.75)
    q, m, v = on_wall(d, 1072, UP)(0, 0)
    side = np.cross(v, m)
    w.ring(q, m, 118, 42, 26, 20, GOLD, fill=0.95)
    for r, many in ((28, 6), (74, 13)):
        for k in range(many):
            g = math.tau * k / many
            o = side * math.cos(g) + v * math.sin(g)
            w.plate(q + o * r, m, o, (math.tau * r / many * 0.9, 13, 42), W.BLUE)
    w.rod([q + m * 24, q + m * 24 + W.unit(v * 0.8 + side) * 82], 15, 12, 40, RUBY, normal=m, fill=0.94)
    w.rod([q + m * 24, q + m * 24 + W.unit(v * -0.3 - side) * 54], 18, 12, 27, RUBY, normal=m, fill=0.94)


def reef(w):
    w.part = "coral"
    for k in range(22):
        lo = math.tau * k / 22 + 0.1
        d = at(-0.72 + 0.10 * math.sin(k * 2.7), lo)
        a = d * 1085
        up = W.unit(UP * 0.9 - d * 0.45)
        team = (RUBY, GOLD, JADE)[k % 3]
        t = np.cross(up, d)
        if d @ Z > 0.45:
            continue
        for e in (-1, 0, 1):
            h = 150 + 50 * math.sin(k * 1.9 + e)
            q = a + up * 60 + t * 26 * e
            limb(w, [a, q, q + W.unit(up + t * 0.55 * e) * h * 0.55, q + W.unit(up + t * 0.40 * e) * h], 17, team, 28, lambda x: 1.2 - 0.55 * x)
    w.part = "weed"
    for k in range(10):
        lo = math.tau * k / 10 + 0.42
        d = at(-0.40, lo)
        if d @ Z > 0.62 or d @ MOUTH > 0.75:
            continue
        pts = [at(-0.62 + 0.115 * j, lo + 0.06 * math.sin(1.1 * j + k)) * (1070 - 12 * j) for j in range(11)]
        w.rod(pts, 46, 13, 62, JADE, normal=lambda q: W.unit(q), fill=0.90)


def skin(d):
    if d @ FACE > 0.10 and d[1] > -0.80:
        side = np.cross(UP, FACE)
        for e in (-1, 1):
            if d @ spot(FACE, e * 0.58, -0.22, 1)[1] > 0.980:
                return RUBY
        return GOLD
    return RUBY if d[1] > -0.55 else JADE


def build(w):
    maid(w)
    umbrella(w)
    ceiling(w)
    shelves(w)
    reef(w)
    wall(w, hole=lambda d: d @ MOUTH > 0.945)
    w.part = "floor"
    floor(w, UP, FLOOR, skin)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.1 and d[1] < 0.3:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.70, 0.16)[k % 2], math.tau * (k + 0.25) / 18)
        if d @ MOUTH < 0.85:
            w.sow(d * 1105, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "mouth", "star", "umbrella", "arm", "tail", "hair", "bicycle", "fish", "phone", "clock", "boot", "anemone", "bath", "coral", "weed")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 930 - X * 250 + UP * 130, UP * 40, UP, 110),
    "maid": eye(FACE * 1020 - X * 60, UP * 40, UP, 92),
    "umbrella": eye(-X * 60 + Z * 800 - UP * 60, X * 520 + Z * 620 + UP * 300, UP, 100),
    "bicycle": eye(-X * 420 + UP * 420 + Z * 640, -X * 330 + UP * 800 + Z * 180, UP, 104),
    "boots": eye(X * 330 + Z * 760 - UP * 260, X * 720 - UP * 480 + Z * 180, UP, 88),
    "bath": eye(-X * 860 + Z * 300 - UP * 60, -X * 620 - UP * 480 - Z * 210, UP, 100),
    "phone": eye(-X * 60 - Z * 640 - UP * 90, X * 330 - UP * 420 - Z * 760, UP, 100),
}
PARTS = {"nucleus": "Treasurechest", "membrane": "Kelp", "cytoplasm": ("Roost", "layers"), "sky": "Cavemouth"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Olm", "Space"), ("Isopod", "Mass"), ("Firefly", "Charge"), ("Harvestman", "Time"))]
HIVES = []
