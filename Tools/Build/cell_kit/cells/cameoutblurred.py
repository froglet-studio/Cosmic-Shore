"""A yeti at home in a snow cave, trying to have one nice photograph taken."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, box, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "cameoutblurred"
SEED = 1217
NAME = "It Came Out Blurred"
DESCRIPTION = "A cave in the snow, eleven thousand feet up. The core is the yeti. There are fourteen photographs of him in the world, and he has got them all, in frames, and every one of them came out blurred. It is very disappointing. He does not know what he does. He thinks that he stands perfectly still. So this year he has bought a camera, and put it on its legs, and brushed himself all over, which took from Tuesday to Friday, and he has got a bow. He has read the instructions. You press it, and then there are ten seconds, and you run round to the front. It has started to tick. He is going to need to sneeze."
ORIGIN = {
    "maker": "a hillside, one bad winter, and a great deal of digging with the hands",
    "today": "a cell keeps its own shape by never being quite still; he has found this",
    "needs": "white walls, long ice, a frame wherever you look, and a very big person trying hard",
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

FACE = W.unit(Z + UP * 0.08)
DOOR = W.unit(-X * 0.86 - Z * 0.46 + UP * 0.12)


def yeti(w):
    """Cheese."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        n = W.unit(FACE + side * e * 0.27 + UP * 0.20)
        c = n * 486
        for j, (r, team) in enumerate(((24, RUBY), (58, W.BLUE), (88, RUBY))):
            many = (5, 12, 18)[j]
            for k in range(many):
                g = math.tau * (k + 0.5 * (j % 2)) / many
                o = np.cross(UP, n) * math.cos(g) + UP * math.sin(g)
                w.plate(c + n * (22 - 7 * j) + o * r, n, o, (math.tau * r / many * 0.9, 20, 28), team)
    w.part = "nose"
    ball(w, spot(FACE, 0, 0.01, 505)[0], 44, UP, RUBY, 24, 14, tall=0.8)
    w.part = "smile"                                            # rather too much of one
    for k in range(-5, 6):
        for j in range(2):
            q, m = spot(FACE, 0.068 * k, -0.27 - 0.085 * j + 0.0068 * k * k, 484)
            w.plate(q, m, UP, (31, 24, 37), W.BLUE)
    for k in range(-6, 7):
        for j in (-1, 1):
            q, m = spot(FACE, 0.068 * k, -0.31 + 0.10 * j + 0.0068 * k * k, 486)
            w.plate(q, m, UP, (32, 26, 12), RUBY)
    w.part = "fur"                                              # Tuesday to Friday
    for a in range(18):
        la = 1.45 - 0.165 * a
        many = max(6, int(round(math.tau * 486 * math.cos(la) / 74)))
        for k in range(many):
            d = at(la, math.tau * (k + 0.5 * (a % 2)) / many)
            f, x, y = float(d @ FACE), float(d @ side), float(d @ np.cross(FACE, side))
            if f > 0 and (x / 0.62) ** 2 + ((y + 0.02) / 0.60) ** 2 < 1:
                continue
            down = W.unit(d * d[1] - UP)
            w.plate(d * 506 + down * 10, W.unit(d + down * -0.30), down, (46, 20, 104), JADE)
    w.part = "bow"
    q, m = spot(FACE, 0.0, 0.80, 545)
    for e in (-1, 1):
        for j in range(4):
            h = 40 + 26 * j
            for x in (-1, 1):
                w.plate(q + side * e * (34 + 38 * j) + UP * (h * 0.5 * x + 8 * j), W.unit(FACE + side * e * 0.3), UP, (35, 20, h * 0.94), RUBY)
    ball(w, q, 30, m, GOLD, 22, 14)
    w.part = "arm"
    for e in (-1, 1):
        s = W.unit(X * e * 0.95 + Z * 0.20 - UP * 0.30) * 520
        p1 = X * e * 720 + Z * 190 - UP * (330 if e > 0 else 60)
        h = X * 690 + Z * 520 - UP * 60 if e > 0 else -X * 660 + Z * 330 + UP * 330
        limb(w, [s, p1, h], 78, JADE, 48, lambda t: 1.1 - 0.35 * t)
        go = W.unit(h - p1)
        ball(w, h + go * 40, 62, go, GOLD, 32, 15)
        t = W.unit(np.cross(go, Z))
        for k in range(4):                                      # a wave. That may be it
            v = W.unit(go + t * 0.34 * (k - 1.5))
            limb(w, [h + go * 60 + t * 34 * (k - 1.5), h + go * 60 + t * 34 * (k - 1.5) + v * 84], 17, GOLD, 28)
    w.part = "foot"                                             # people have come a long way about these
    for e in (-1, 1):
        a = -UP * 500 + X * e * 170
        limb(w, [a, -UP * 660 + X * e * 190 + Z * 30], 84, JADE, 48)
        for j in range(5):
            for i in range(-1, 2):
                w.plate(-UP * 742 + X * (e * 200 + 62 * i * (1 + 0.08 * j)) + Z * (-40 + 66 * j), UP, Z, (58, 36, 62), GOLD)
        for i in range(4):
            ball(w, -UP * 726 + X * (e * 200 + 60 * (i - 1.5)) + Z * 330, 30, UP, GOLD, 22, 13)


def camera(w):
    """Ten. Nine."""
    w.part = "camera"
    c = X * 290 + Z * 830 - UP * 330
    p, f, u, s = loose(c, UP, W.unit(-X * 0.30 - Z * 0.9 + UP * 0.25))
    box(w, c, f, s, u, (96, 170, 130), RUBY)
    for j in range(3):
        w.ring(p(66 + 30 * j, 0), f, 54 - 5 * j, 28, 16, 13, GOLD, fill=0.94)
    for k in range(7):
        g = math.tau * k / 7
        w.plate(p(118, 0) + (u * math.cos(g) + s * math.sin(g)) * 22, f, u, (22, 10, 22), W.BLUE)
    box(w, p(0, 92, 46), f, s, u, (54, 54, 44), JADE)
    w.plate(p(0, 78, -50), u, f, (34, 20, 34), GOLD)
    for k in range(3):
        g = math.tau * (k + 0.25) / 3
        o = f * math.cos(g) + s * math.sin(g)
        w.rod([p(0, -72) + o * 22, p(0, -210) + o * 100, p(0, -350) + o * 170], 20, 20, 46, GOLD, normal=o, fill=0.95)


def frames(w):
    """Fourteen."""
    looks = (
        ("..JJJ...", ".JJJJJ..", "JJGGJJ..", ".JJJJJJ.", "..JJJJJJ", "...JJ.JJ", "...J...J"),
        ("........", "JJJ.....", ".JJJJ...", "..JJJJJ.", "...JJGJJ", "....JJJJ", "......J."),
        ("...J....", "..JJJ...", "..JGJ.J.", ".JJJJJJ.", ".J.JJJ..", "...JJJJ.", "..JJ..JJ"),
        ("JJJJJJJJ", "........", ".JJJJJJJ", "JJJJJJ..", "........", "..JJJJJJ", "JJJJ...."),
    )
    w.part = "frame"
    n = 0
    for la, many, off in ((0.34, 7, 0.10), (-0.12, 7, 0.55)):
        for k in range(many):
            lo = math.tau * (k + off) / many
            d = at(la, lo)
            if d @ DOOR > 0.80 or d @ Z > 0.93:
                continue
            A = looks[n % 4]
            n += 1
            rows = ["R" * 10] + ["R" + r.replace(".", "B") + "R" for r in A] + ["R" * 10]
            mosaic(w, on_wall(d, 1072, W.unit(UP + np.cross(UP, d) * 0.12 * math.sin(n * 2.2))), tuple(rows), 26, dict(TEAM, R=GOLD), thick=16, fill=0.94)


def snow(w):
    w.part = "ice"
    for k in range(50):
        la = 1.10 - 0.62 * ((k * 0.7549) % 1)
        d = at(la, math.tau * k * 0.5698)
        if d @ DOOR > 0.84 or d @ Z > 0.90:
            continue
        a = d * 1100
        long = 110 + 200 * ((k * 0.377) % 1)
        n = int(long / 56)
        for j in range(n):
            r = 32 * (1 - (j + 0.4) / n)
            for i in range(3):
                g = math.tau * i / 3 + 0.4 * k
                o = X * math.cos(g) + Z * math.sin(g)
                w.plate(a - UP * (30 + 56 * j) + o * r * 0.5, o, UP, (r * 1.6 + 6, 8, 53), JADE if j > n - 2 else W.BLUE)
    w.part = "drift"
    for k in range(9):
        lo = math.tau * (k + 0.4) / 9
        ball(w, at(-0.86, lo) * 1060, 130 + 30 * math.sin(k * 2.1), UP, W.BLUE, 54, 18, tall=0.7, skip=lambda q: q[1] < -0.2)
    w.part = "door"
    a, b = W.tangent_pair(DOOR)
    for k in range(34):
        g = math.tau * k / 34
        for ring in range(2):
            th = 0.46 + 0.07 * ring
            d = W.unit(DOOR * math.cos(th) + (a * math.cos(g) + b * math.sin(g)) * math.sin(th))
            w.plate(d * (1080 - 40 * ring), W.unit(d + DOOR * 0.6), W.unit(np.cross(DOOR, d)), (76, 46, 82), RUBY if ring == 0 and k % 2 else W.BLUE)
    w.part = "climber"                                          # she would have taken it for him. She has a good one
    c = DOOR * 1010 - UP * 150
    p, f, u, s = loose(c, UP, -DOOR)
    b = Big(w, c, 1.8)
    limb(b, [p(0, 0), p(0, 32), p(0, 58)], 26, RUBY, 15, lambda t: 1.1 - 0.15 * t)
    ball(b, p(4, 86), 20, u, GOLD, 12, 9)
    turned(b, p(2, 92), u, [(0, 24), (12, 22), (24, 6)], lambda t, q: JADE, course=12, pane=14, thick=8)
    ball(b, p(2, 122), 8, u, RUBY, 9, 6)
    for e in (-1, 1):
        limb(b, [p(0, -20, 12 * e), p(10 * e, -52, 14 * e), p(16 * e, -84, 14 * e)], 11, JADE, 16)
        limb(b, [p(4, 48, 27 * e), p(24, 62 if e > 0 else 24, 42 * e), p(34, 104 if e > 0 else 6, 44 * e)], 9, RUBY, 15)
    b.rod([p(30, -84, -52), p(30, 30, -46)], 7, 7, 26, GOLD, normal=f, fill=0.95)
    for t in range(3):
        w.ring(p(-20, 0) - UP * 20 + f * -30 * t, W.unit(s + u * 0.2 * t), 62, 16, 12, 16, GOLD, fill=0.94)


def build(w):
    yeti(w)
    camera(w)
    frames(w)
    snow(w)
    wall(w, hole=lambda d: d @ DOOR > 0.885)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > 0.2 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < -0.1:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.62, -0.42)[k % 2], math.tau * (k + 0.25) / 18)
        if d @ DOOR < 0.8:
            w.sow(d * 1090, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "smile", "bow", "arm", "foot", "camera", "climber", "door", "frame", "fur", "ice", "drift")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 920 - X * 260 + UP * 130, UP * 10, UP, 112),
    "yeti": eye(FACE * 960 - X * 40 + UP * 60, UP * 20, UP, 98),
    "camera": eye(-X * 170 + Z * 820 - UP * 130, X * 290 + Z * 830 - UP * 330, UP, 92),
    "door": eye(-X * 130 - Z * 760 + UP * 60, DOOR * 1040, UP, 100),
    "frames": eye(X * 560 - Z * 420 + UP * 60, X * 760 + Z * 660 + UP * 200, UP, 108),
    "feet": eye(Z * 900 - UP * 520 - X * 120, -UP * 620, UP, 96),
}
PARTS = {"nucleus": "Shattered", "membrane": "Fangs", "cytoplasm": ("Snowflake", "even"), "sky": "Lattice"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Olm", "Space"), ("Isopod", "Mass"), ("Firefly", "Charge"), ("Silkmoth", "Time"))]
HIVES = []
