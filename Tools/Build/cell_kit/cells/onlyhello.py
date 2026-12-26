"""The cave of a gorgon, who has had visitors, and has kept them all."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "onlyhello"
SEED = 1117
NAME = "She Only Said Hello"
DESCRIPTION = "A cave at the end of an island, with eleven people in it, standing very still. The core is the lady of the house. She heard somebody at the door, eleven times, and every time she put the kettle on and did what she could with her hair, and went out, and said hello. It is always the same. They look so surprised. She has moved them into the light where it is nicer for them, and she dusts them, and on Fridays she tells them the news. There is another one on the step this evening. He is coming in backwards, holding up a mirror. She thinks that it is the most thoughtful present that anybody has ever brought."
ORIGIN = {
    "maker": "a quarrel between two goddesses that was nothing to do with her",
    "today": "a cell's visitors come and go; these stayed",
    "needs": "a ring of people who will not move, and hair that will not keep still",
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
PAVE = -620.0
STEP = at(-0.10, 0.95)


def lady(w):
    """Hello."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        c = W.unit(FACE + side * e * 0.36 + UP * 0.14) * 482
        n = W.unit(c)
        for j, (r, team) in enumerate(((20, RUBY), (54, GOLD), (90, W.BLUE))):
            many = (5, 11, 16)[j]
            for k in range(many):
                g = math.tau * (k + 0.5 * (j % 2)) / many
                o = np.cross(UP, n) * math.cos(g) + UP * math.sin(g) * 0.72
                w.plate(c + n * (26 - 9 * j) + o * r, n, W.unit(o), (math.tau * r / many * 0.84, 20, 31), team)
        for k in range(4):                                      # she has made an effort
            q = c + n * 22 + UP * (84 - 7 * abs(k - 1.5) ** 2) + np.cross(UP, n) * 42 * (k - 1.5)
            w.plate(q, n, W.unit(UP + np.cross(UP, n) * 0.35 * (k - 1.5)), (14, 14, 46), RUBY)
    w.part = "nose"
    limb(w, [spot(FACE, 0, 0.06, 470)[0], spot(FACE, 0, -0.18, 516)[0]], 26, JADE, 24, lambda t: 0.8 + 0.4 * t)
    w.part = "mouth"
    for k in range(-3, 4):
        for j in range(2):
            q, m = spot(FACE, 0.062 * k, -0.42 - 0.060 * j + 0.0085 * k * k * (1 if j else 0.55), 478)
            w.plate(q, m, W.unit(np.cross(UP, m) + UP * -0.0), (24, 24, 28), RUBY)
    w.part = "hair"                                             # there is nothing to be done with it when it is damp
    n = 19
    for k in range(n):
        lo = math.tau * k / n + 0.16
        la = (0.62, 0.92, 1.22)[k % 3]
        d = at(la, lo)
        if d @ FACE > 0.80:
            continue
        out = W.unit(d * np.array([1, 0.25, 1]) + UP * 0.35)
        sway = W.unit(np.cross(UP, out))
        long = (430, 360, 470)[k % 3]
        pts = []
        for t in np.linspace(0, 1, 13):
            q = d * 468 + out * long * t + UP * (190 * math.sin(math.pi * t * 0.85) - 40 * t * t * (k % 2)) + sway * 78 * t ** 0.6 * math.sin(5.4 * t + k * 1.7)
            pts.append(q if np.linalg.norm(q) < 1060 else W.unit(q) * 1060)
        team = (JADE, GOLD)[k % 2]
        limb(w, pts, 25, lambda j, m, team=team: RUBY if j % 5 == 3 else team, 31, lambda t: 1.15 - 0.42 * t)
        go = W.unit(pts[-1] - pts[-2])
        c = pts[-1] + go * 26
        if np.linalg.norm(c) > 1090:
            continue
        ball(w, c, 36, go, team, 20, 11, tall=1.25)
        s2 = W.unit(np.cross(go, UP + X * 0.01))
        for e in (-1, 1):
            w.plate(c + s2 * e * 24 + UP * 20, W.unit(UP + s2 * e), go, (13, 13, 17), RUBY)
            w.rod([c + go * 46, c + go * 74 + s2 * e * 12], 6, 6, 26, RUBY, normal=UP, fill=0.92)


def person(w, c, look, pose, kit, size=2.15):
    """Oh!"""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    w.part = "statue"
    T = W.BLUE
    for e in (-1, 1):
        limb(b, [p(0, -4, e * 14), p(14 * e * (pose != "run"), -44, e * 16), p((34 * e) if pose == "run" else 4, -88, e * 17)], 11, T, 16)
        b.plate(p((34 * e if pose == "run" else 4) + 8, -92, e * 17), u, f, (18, 12, 34), T)
    turned(b, p(0, 0), u, [(-36, 40), (-6, 27), (20, 25), (52, 34), (66, 14)], lambda t, q: T, course=17, pane=17, thick=8)
    ball(b, p(4, 90), 21, u, T, 13, 10)
    arms = {"stop": ([(4, 54), (40, 66), (72, 84)],) * 2, "run": ([(0, 54), (30, 40), (56, 66)], [(0, 54), (-34, 40), (-60, 20)]), "eyes": ([(4, 54), (34, 58), (30, 92)],) * 2,
            "wave": ([(4, 54), (12, 92), (18, 134)], [(4, 54), (6, 20), (12, -10)]), "spear": ([(4, 54), (32, 38), (44, 62)], [(4, 54), (20, 20), (44, 14)])}[pose]
    for e, A in zip((-1, 1), arms):
        zz = (30, 38, 34) if pose != "eyes" else (30, 40, 10)
        limb(b, [p(x, y, e * z) for (x, y), z in zip(A, zz)], 8, T, 15)
    w.part = "kit"                                              # the metal does not turn
    if "helm" in kit:
        turned(b, p(4, 96), u, [(0, 25), (14, 23), (26, 10)], lambda t, q: GOLD, course=11, pane=13, thick=8)
        for k in range(5):
            g = -0.6 + 0.42 * k
            o = u * math.cos(g) - f * math.sin(g)
            b.plate(p(4, 96) + o * 37, W.unit(np.cross(s, o)), o, (9, 14, 19), RUBY)
    if "shield" in kit:
        q = p(34, 24, -44)
        for r, team in ((12, GOLD), (29, RUBY), (45, GOLD)):
            b.ring(q, W.unit(f - s * 0.6), r, 15, 8, max(5, int(r / 2.7)), team, fill=0.93)
    if "spear" in kit:
        b.rod([p(46, -88, 34), p(44, 150, 34)], 7, 7, 27, GOLD, normal=f, fill=0.95)
        b.plate(p(44, 164, 34), f, u, (13, 7, 26), JADE)
    if "basket" in kit:
        b.ring(p(16, -16, 40), u, 19, 19, 7, 8, GOLD, fill=0.94)
        for k in range(3):
            ball(b, p(16 + 8 * math.cos(k * 2.1), -2, 40 + 8 * math.sin(k * 2.1)), 8, u, RUBY if k % 2 else JADE, 8, 7)


def guests(w):
    K = [(0.25, "stop", "helm shield"), (2.12, "eyes", "helm"), (2.60, "spear", "helm spear"), (3.05, "run", "helm shield"), (3.45, "wave", "basket"), (3.95, "stop", "helm"), (4.45, "spear", "helm spear"), (4.95, "eyes", "basket"), (5.45, "run", "helm"), (5.90, "wave", "")]
    for k, (lo, pose, kit) in enumerate(K):
        r = 790 + 36 * math.sin(k * 2.2)
        o = X * math.cos(lo) + Z * math.sin(lo)
        person(w, o * r + UP * (PAVE + 262), W.unit(-o + np.cross(UP, o) * 0.35 * math.sin(k * 1.9)), pose, kit)


def hero(w):
    """He has brought a mirror."""
    o = W.unit(STEP * np.array([1, 0, 1]))
    c = o * 850 + UP * (PAVE + 230)
    p, f, u, s = loose(c, UP, o)                                # backwards
    b = Big(w, c, 2.0)
    w.part = "hero"
    for e in (-1, 1):
        limb(b, [p(0, -4, e * 14), p(8, -44, e * 17), p(-14 * e, -88, e * 17)], 11, GOLD, 16)
        for z in (-1, 1):                                       # borrowed sandals
            b.plate(p(-14 * e - 12, -84, e * 17 + z * 13), W.unit(s * z + u * 0.2), W.unit(u - f), (15, 6, 30), JADE)
    turned(b, p(0, 0), u, [(-36, 42), (-6, 27), (20, 25), (52, 34), (66, 14)], lambda t, q: RUBY, course=17, pane=17, thick=8)
    ball(b, p(4, 90), 21, u, GOLD, 13, 10)
    turned(b, p(4, 98), u, [(0, 26), (12, 24), (26, 6)], lambda t, q: JADE, course=11, pane=13, thick=8)
    limb(b, [p(4, 54, 32), p(38, 60, 44), p(56, 96, 40)], 9, GOLD, 15)
    limb(b, [p(4, 54, -32), p(14, 16, -42), p(40, 10, -38)], 9, GOLD, 15)
    w.part = "mirror"
    q = p(64, 122, 34)
    n = W.unit(-f + u * 0.15)
    for r, team in ((11, W.BLUE), (30, W.BLUE), (50, GOLD)):
        b.ring(q, n, r, 18, 9, max(6, int(r / 2.6)), team, fill=0.93)
    for e in (-1, 1):                                           # and what is in it
        b.plate(q + n * 8 + s * 14 * e + u * 8, n, u, (9, 8, 9), RUBY)
    b.rod([q + n * 8 - s * 13 - u * 13, q + n * 8 - u * 18, q + n * 8 + s * 13 - u * 13], 7, 7, 11, RUBY, normal=n, fill=0.9)


def house(w):
    w.part = "pave"
    for a in range(8):
        r = 250.0 + 84 * a
        n = int(round(math.tau * r / 92))
        for k in range(n):
            lo = math.tau * (k + 0.5 * (a % 2)) / n
            o = X * math.cos(lo) + Z * math.sin(lo)
            w.plate(o * r + UP * PAVE, UP, o, (math.tau * r / n * 0.93, 15, 78), JADE if a in (2, 6) and k % 2 else W.BLUE)
    w.part = "column"
    for lo in (0.62, 1.30):
        o = X * math.cos(lo) + Z * math.sin(lo)
        for j in range(12):
            w.ring(o * 985 + UP * (-420 + 74 * j), UP, 58 if j not in (0, 11) else 82, 66, 22, 10, GOLD if j in (0, 11) else W.BLUE, fill=0.94)
    w.part = "tea"                                              # the kettle, and twelve cups
    c = -X * 130 + Z * 730 + UP * (PAVE + 100)
    for j in range(2):
        w.ring(c - UP * (20 + 50 * j), UP, 130 - 60 * j, 60, 18, 14, RUBY, fill=0.94)
    turned(w, c + UP * 50, UP, [(-46, 40), (-20, 66), (24, 54), (44, 24), (62, 8)], lambda t, q: GOLD, course=24, pane=26, thick=12)
    limb(w, [c + UP * 50 + X * 60, c + UP * 74 + X * 104, c + UP * 116 + X * 118], 12, GOLD, 20)
    for k in range(5):
        g = 2.0 + k * 0.62
        w.ring(c + (X * math.cos(g) + Z * math.sin(g)) * 116 + UP * 22, UP, 19, 24, 9, 7, JADE, fill=0.93)


def skin(d):
    side = np.cross(UP, FACE)
    if d @ FACE > 0.15 and d[1] < 0.62:
        for e in (-1, 1):
            if d @ spot(FACE, e * 0.60, -0.22, 1)[1] > 0.980:
                return RUBY
        return JADE
    return JADE if d[1] > 0 else RUBY


def build(w):
    lady(w)
    hero(w)
    guests(w)
    house(w)
    wall(w, hole=lambda d: d @ STEP > 0.968 or d[1] < -0.72)
    w.part = "floor"
    floor(w, UP, FLOOR, skin)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.1 and d[1] < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.95, 0.30)[k % 2], math.tau * (k + 0.25) / 18)
        if d @ STEP < 0.8:
            w.sow(d * 1105, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "mouth", "hair", "mirror", "hero", "kit", "statue", "tea", "column", "pave")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 900 - X * 260 + UP * 120, UP * 60, UP, 112),
    "lady": eye(FACE * 1010 + UP * 60, UP * 60, UP, 94),
    "hero": eye(STEP * 420 * np.array([1, 0, 1]) + Z * 430 - UP * 260, W.unit(STEP * np.array([1, 0, 1])) * 850 - UP * 330, UP, 92),
    "guests": eye(at(-0.05, 3.62) * 560, at(-0.38, 4.25) * 900, UP, 108),
    "one": eye(at(-0.16, 2.45) * 530, at(-0.40, 2.62) * 900, UP, 96),
    "tea": eye(X * 60 + Z * 970 - UP * 250, -X * 130 + Z * 720 - UP * 510, UP, 88),
    "above": eye(UP * 900 + Z * 260, UP * 0, Z, 104),
}
PARTS = {"nucleus": "Rootball", "membrane": "Veins", "cytoplasm": ("Drop", "clumps"), "sky": "Starfield"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Earthstar", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Morel", "element": "Mass", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Olm", "Time"), ("Firefly", "Charge"), ("Silkmoth", "Space"), ("Isopod", "Mass"))]
HIVES = []
