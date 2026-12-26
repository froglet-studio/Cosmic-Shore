"""A secret base in a volcano, on the morning of the plan."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, hull, line, turned

KEY = "masterplan"
SEED = 457
NAME = "Master Plan"
DESCRIPTION = "A secret base inside a volcano, on the morning of the plan. The rocket is ready and the roof is open. Everyone has a helmet and nobody has been told what the button does. There are sharks. There did not need to be sharks, but it came up in a meeting and no one wanted to be the one to say so."
ORIGIN = {
    "maker": "hollowed out in secret by a very large number of people who all told somebody",
    "today": "cells grow; this one was fitted out, over budget, inside something that might go off",
    "needs": "a cell that counts down to something, and shows it",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.0, 1.0, 0.0]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def rocket(w):
    """It stands on the core and its nose is out of the roof. The door in its side is open, and so is the bottom."""
    foot = AXIS * (FLOOR + 74)
    a, b = _x, _y
    w.part = "rocket"
    door = lambda q: 150 < float((q - foot) @ AXIS) < 268 and float(W.unit(q - foot - AXIS * float((q - foot) @ AXIS)) @ a) > 0.50
    band = lambda t: RUBY if t > 0.80 or 0.30 < t < 0.40 else JADE
    turned(w, foot, AXIS, [(0, 78), (60, 116), (360, 116), (470, 82), (545, 34), (580, 6)], lambda t, g: band(t), course=46, pane=52, thick=12, skip=door)
    for y in (12, 330):
        w.ring(foot + AXIS * y, AXIS, 104 if y < 100 else 126, 20, 16, 22, GOLD, fill=0.95)
    w.part = "fin"
    for k in range(4):
        o = a * math.cos(math.tau * k / 4 + 0.785) + b * math.sin(math.tau * k / 4 + 0.785)
        n = np.cross(o, AXIS)
        for j in range(5):                                     # swept back, a course at a time
            y = 172 - 40 * j
            w.rod([foot + AXIS * y + o * 128, foot + AXIS * y + o * (168 + 20 * j)], 37, 14, 42, RUBY, normal=n, fill=0.95)
    w.part = "port"
    for k in range(3):
        o = a * math.cos(2.1 * k + 2.0) + b * math.sin(2.1 * k + 2.0)
        w.ring(foot + AXIS * 300 + o * 124, o, 28, 17, 14, 11, GOLD, fill=0.95)


def gantry(w):
    """The tower beside it, with an arm across to the door."""
    base = _x * 268
    w.part = "gantry"
    legs = [base + _x * p + _y * q for p, q in ((-38, -38), (38, -38), (38, 38), (-38, 38))]
    for q in legs:
        w.rod([q + AXIS * y for y in np.linspace(math.sqrt(FLOOR ** 2 - 268 ** 2) + 20, 1010, 14)], 16, 16, 48, GOLD, normal=_x, fill=0.95)
    for j, y in enumerate(range(430, 1000, 76)):
        for p, q in zip(legs, legs[1:] + legs[:1]):
            a, b = p + AXIS * y, q + AXIS * (y + 70)
            w.rod([a + (b - a) * 0.17, a + (b - a) * 0.83], 12, 12, 60, GOLD, normal=W.unit(p + q - 2 * base), fill=0.90)
    for e in (-1, 1):
        w.rod([base - _x * 38 + _y * 30 * e + AXIS * 640, _x * 132 + _y * 30 * e + AXIS * 640], 14, 40, 40, GOLD, normal=_y, fill=0.95)


def helper(w, foot, d, face, i, S=1.0):
    """One of the staff. The helmet comes with the job."""
    s = np.cross(d, face)
    p = lambda x, y, z=0.0: foot + (d * y + face * x + s * z) * S
    w.part = "staff"
    for y, r in ((56, 24), (80, 29), (104, 26)):
        w.ring(p(0, y), d, r * S, 23 * S, 11, 8, JADE, fill=0.93)
    for e in (-1, 1):
        w.rod([p(0, 48, 14 * e), p(3, 4, 17 * e)], 19 * S, 19 * S, 24 * S, JADE, normal=face, fill=0.94)
        up = (118, 154) if (i + (e > 0)) % 3 == 0 else (84, 60)
        w.rod([p(0, 108, 32 * e), p(14, up[0], 50 * e), p(26, up[1], 54 * e)], 14 * S, 14 * S, 24 * S, JADE, normal=face, fill=0.94)
    w.part = "helmet"
    c = p(0, 144)
    for o in W.fibonacci(26):
        if not (angle(o, face) < 0.75 and float(o @ d) < 0.45):
            w.plate(c + o * 29 * S, o, W.unit(np.cross(o, d) + 1e-6), (18 * S, 9, 18 * S), RUBY)
    w.part = "visor"
    w.rod([c + (face * math.cos(a) + s * math.sin(a)) * 31 * S for a in np.linspace(-0.8, 0.8, 5)], 17 * S, 8, 14 * S, GOLD, normal=face, fill=0.95)


def lava(w, d, i):
    """Lava down the wall and across the floor. The middle of it is a danger prism."""
    s = line(d, i * 1.6)
    w.part = "lava"
    for e in (-1, 0, 1):
        pts = [d * (WALL - 20 - (WALL - FLOOR - 40) * t) + s * (e * (30 + 16 * t) + 26 * math.sin(4 * t + i)) for t in np.linspace(0, 1, 16)]
        w.rod(pts, 26 if e else 20, 14, 40, GOLD, W.DANGER if e == 0 else W.PLAIN, normal=np.cross(d, s), fill=0.92)
    w.ring(d * (WALL - 24), d, 74, 34, 30, 14, RUBY, fill=0.95)
    for k, r in enumerate((62, 100)):
        w.ring(W.unit(d) * (FLOOR + 14), d, r, 30, 12, int(r / 5), (GOLD, RUBY)[k], face="axis", fill=0.90)


def boss(w, d, face):
    """The chair turns round. There is a cat."""
    s = np.cross(d, face)
    p = lambda x, y, z=0.0: d * (FLOOR + 6 + y) + face * x + s * z
    w.part = "dais"
    for r, y in ((150, 14), (112, 38)):
        w.ring(p(0, y), d, r, 46, 20, int(r / 7), RUBY, face="axis", fill=0.94)
    w.part = "chair"
    for a in np.linspace(-1.25, 1.25, 7):                      # a high round back
        o = -face * math.cos(a) + s * math.sin(a)
        for y in range(5):
            w.plate(p(0, 104 + 46 * y) + o * (74 - 3 * y), o, d, (33, 13, 43), RUBY)
    w.rod([p(0, 50), p(0, 84)], 36, 36, 32, GOLD, normal=face)
    for z in (-1, 0, 1):
        w.plate(p(0, 92, z * 36), d, face, (33, 16, 100), RUBY)
    w.part = "boss"
    for y, r in ((122, 36), (148, 40), (174, 34)):
        w.ring(p(-10, y), d, r, 24, 12, 10, JADE, fill=0.94)
    c = p(-6, 238)
    for o in W.fibonacci(44):
        if angle(o, face) > 0.5:
            w.plate(c + o * 42, o, W.unit(np.cross(o, d) + 1e-6), (22, 10, 22), JADE)
    for e in (-1, 1):
        w.ring(c + W.unit(face + s * 0.40 * e) * 42, W.unit(face + s * 0.40 * e), 12, 12, 9, 7, GOLD, fill=0.94)
        w.rod([p(-8, 180, 42 * e), p(26, 138, 58 * e), p(64, 128, 26 * e)], 19, 19, 27, JADE, normal=d, fill=0.94)
    w.part = "cat"
    w.rod([p(42, 112, -34), p(46, 118, 26)], 36, 34, 30, GOLD, normal=d, fill=0.95)
    q = p(52, 140, 44)
    w.ring(q, face, 16, 26, 13, 8, GOLD, fill=0.94)
    for e in (-1, 1):
        w.add(q + d * 24 + s * e * 11, W.frame(d, face), (10, 9, 17), GOLD)


def button(w, d):
    """THE button. It is under a glass lid and the lid is up."""
    foot = d * (FLOOR + 6)
    a = line(d, 0.3)
    w.part = "button"
    turned(w, foot, d, [(0, 92), (84, 74)], lambda t, g: JADE, course=42, pane=48)
    w.ring(foot + d * 90, d, 74, 20, 26, 18, GOLD, face="axis", fill=0.95)
    for r, y in ((48, 104), (26, 118), (8, 124)):
        w.ring(foot + d * y, d, r, 24, 18, max(5, int(r / 4)), RUBY, face="axis", fill=0.95)
    for x in range(3):
        for y in range(3):
            w.plate(foot + d * (120 + 40 * y) - a * (84 + 14 * y) + np.cross(d, a) * (x - 1) * 44, a, d, (39, 7, 36), W.BLUE)


def shark(w, c, go, up, S):
    up = W.unit(up - go * float(up @ go))
    s = np.cross(up, go)
    w.part = "shark"
    hull(w, c, go, up, [(-120 * S, 12 * S, 8 * S, 0), (-50 * S, 34 * S, 26 * S, 0), (30 * S, 42 * S, 36 * S, 2), (90 * S, 28 * S, 28 * S, 6), (124 * S, 9 * S, 12 * S, 12)], JADE, pane=36 * S, thick=10)
    w.rod([c + up * 38 * S + go * 12 * S, c + up * 88 * S - go * 26 * S], 44 * S, 10, 26 * S, JADE, normal=s, taper=lambda t: 1 - 0.6 * t, fill=0.95)
    for e in (-1, 1):
        w.rod([c - go * 116 * S, c - go * 158 * S + up * e * 48 * S], 26 * S, 9, 32 * S, JADE, normal=s, fill=0.95)
        w.rod([c + s * e * 32 * S, c + s * e * 84 * S - go * 32 * S - up * 14 * S], 32 * S, 9, 30 * S, JADE, normal=up, taper=lambda t: 1 - 0.5 * t, fill=0.95)
        w.add(c + go * 84 * S + s * e * 28 * S + up * 14 * S, W.frame(s, up), (10, 10, 9), GOLD)
    for k in range(5):
        w.add(c + go * 98 * S + s * (k - 2) * 8 * S - up * 20 * S, W.frame(up), (6, 6, 13), GOLD)


def tank(w, d):
    """The sharks."""
    foot = d * (FLOOR + 4)
    w.part = "tank"
    turned(w, foot, d, [(0, 214), (150, 214)], lambda t, g: W.BLUE, course=50, pane=62, skip=lambda q: int(math.atan2(float((q - foot) @ line(d, math.pi / 2)), float((q - foot) @ line(d, 0))) * 3.2 + 20) % 4 == 0)
    w.ring(foot + d * 160, d, 214, 26, 22, 36, GOLD, fill=0.95)
    for k in range(3):
        a = math.tau * k / 3
        o = line(d, a)
        shark(w, foot + o * 122 + d * (74 + 22 * k), W.unit(np.cross(d, o)), d, 0.72)


def ray(w, d, aim):
    """The big one. It is pointed at the moon."""
    s = np.cross(d, W.unit(aim - d * float(aim @ d)))
    c = d * (FLOOR + 190)
    go = W.unit(aim)
    w.part = "ray"
    for k, (x, r) in enumerate(((-120, 62), (-76, 78), (-30, 78), (20, 60), (70, 46), (120, 34), (170, 24), (214, 44))):
        w.ring(c + go * x, go, r, 34 if k < 7 else 14, 15, max(8, int(r / 4.4)), (GOLD, RUBY)[k % 2], fill=0.95)
    w.rod([c - go * 90, c + go * 230], 13, 13, 44, GOLD, normal=s, fill=0.92)
    for e in (-1, 1):
        w.rod([c + s * e * 92, d * (FLOOR + 10) + s * e * 120], 30, 26, 44, JADE, normal=s, fill=0.95)
        w.ring(c + s * e * 92, s, 34, 18, 16, 10, JADE, fill=0.95)
    w.ring(d * (FLOOR + 18), d, 128, 38, 20, 20, JADE, face="axis", fill=0.95)


def screen(w, m):
    """The map, with the plan on it. Most of the arrows go to the same place."""
    up = W.unit(AXIS - m * float(AXIS @ m))
    s = np.cross(up, m)
    p = lambda x, y, r=WALL - 30: W.unit(m + s * x + up * y) * r
    w.part = "screen"
    box_ = [(-0.46, -0.24), (0.46, -0.24), (0.46, 0.26), (-0.46, 0.26)]
    for a, b in zip(box_, box_[1:] + box_[:1]):
        w.rod([p(a[0] * (1 - t) + b[0] * t, a[1] * (1 - t) + b[1] * t) for t in np.linspace(0, 1, 9)], 40, 34, 58, GOLD, normal=lambda q: q, fill=0.95)
    w.part = "map"
    lands = ["..XX......XXX....", ".XXXX...XXXXXXX..", "..XXX..XX.XXXXXX.", "...XX..XXX..XXX..", "...XXX.XXXX..X...", "....XX..XX....XX.", "....X...X.....X.."]
    for j, row in enumerate(lands):
        for i, ch in enumerate(row):
            if ch == "X":
                w.plate(p((i - 8) * 0.052, (3 - j) * 0.060, WALL - 12), m, up, (52, 12, 58), JADE)
    w.part = "arrow"
    for x0, y0, x1, y1 in ((-0.34, 0.17, 0.10, -0.06), (0.36, -0.17, 0.12, -0.04), (0.30, 0.18, 0.10, 0.02)):
        w.rod([p(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + 0.07 * math.sin(math.pi * t), WALL - 44) for t in np.linspace(0, 1, 9)], 17, 13, 36, RUBY, normal=lambda q: q, fill=0.88)
    w.ring(p(0.11, -0.03, WALL - 46), m, 34, 16, 13, 12, RUBY, fill=0.95)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)
SCREEN = at(0.12, 2.2)
BOSS = at(0.02, 2.2)
TANK = at(-0.50, 0.55)
RAY = at(-0.15, 3.95)
BUTTON = at(-0.62, 2.55)
CAVES = [at(-0.25, 5.45), at(0.05, 0.9)]
THINGS = [BOSS, TANK, RAY, BUTTON]
LAVA = choose(5, 0.72, lambda d: rest(d, 0.62, [BOSS, TANK, RAY]) and rest(d, 0.46, [BUTTON]) and rest(d, 0.78, [AXIS]) and rest(d, 0.72, [SCREEN]) and rest(d, 0.52, CAVES), 1300)
STAFF = choose(17, 0.33, lambda d: rest(d, 0.52, [TANK]) and rest(d, 0.40, [BOSS, RAY]) and rest(d, 0.29, [BUTTON]) and rest(d, 0.32, LAVA) and rest(d, 0.72, [AXIS]), 1900)
WALK = 0.52                                                     # how high up the gallery runs


def cut(d, more=0.0):
    return angle(d, AXIS) < 0.40 + more or any(angle(d, m) < 0.25 + 0.03 * math.sin(5 * math.atan2(float(d @ _y), float(d @ _x))) + more for m in CAVES)


def build(w):
    rocket(w)
    gantry(w)
    boss(w, BOSS, W.unit(-AXIS + BOSS * float(AXIS @ BOSS)))
    screen(w, SCREEN)
    button(w, BUTTON)
    tank(w, TANK)
    ray(w, RAY, W.unit(CAVES[0] * 1.0 + RAY * 0.5 + AXIS * 0.55))
    for i, d in enumerate(LAVA):
        lava(w, d, i)
    for i, d in enumerate(STAFF):
        helper(w, d * (FLOOR + 6), d, line(d, i * 1.7), i, 1.12)
    w.part = "gallery"                                         # a walk right round, with a rail, and more of the staff on it
    n = 74
    for k in range(n):
        lon = math.tau * k / n
        d = at(WALK, lon)
        if rest(d, 0.60, [SCREEN]) and rest(d, 0.17, LAVA):
            go = W.unit(np.cross(AXIS, d))
            up = W.unit(-np.cross(d, go)) if float(np.cross(d, go) @ AXIS) < 0 else W.unit(np.cross(d, go))
            w.plate(d * 1010, up, go, (92, 12, 71), JADE)
            w.add(d * 964 + up * 48, W.frame(go, d), (12, 12, 70), GOLD)
            if k % 2 == 0:
                w.add(d * 964 + up * 24, W.frame(up, d), (11, 11, 34), GOLD)
            if k % 8 == 3:
                helper(w, d * 1012 + up * 8, up, -d, k // 8, 1.0)
            w.part = "gallery"
    w.part = "hatch"
    for k in range(16):                                        # the roof, slid back
        a = math.tau * k / 16
        w.plate(at(math.pi / 2 - 0.47, a) * (WALL - 26), at(math.pi / 2 - 0.47, a), W.unit(np.cross(AXIS, at(0, a))), (150, 26, 176), GOLD if k % 2 else RUBY)
    w.part = "mouth"
    for m in CAVES:
        u, v = W.tangent_pair(m)
        w.rod([W.unit(m + (u * math.cos(a) + v * math.sin(a)) * math.tan(0.30)) * (WALL - 18) for a in np.linspace(0, math.tau, 29)[:-1]], 56, 46, 66, JADE, normal=lambda q: q, closed=True, fill=0.92)
    w.part = "rock"
    rows = 26
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 134)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not cut(d, 0.06):
                j = 0.16 * math.sin(3.1 * a + 5.3 * b)
                w.plate(d * (WALL + 4), W.unit(d + j * W.unit(np.cross(AXIS, d))), W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.90, 16, math.tau * math.cos(la) * WALL / n * 0.92), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.52, [TANK, BOSS]) and rest(d, 0.40, [RAY, BUTTON]) and rest(d, 0.44, [AXIS]) and rest(d, 0.26, LAVA) and rest(d, 0.14, STAFF)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.14) and rest(x, 0.58, [SCREEN]) and abs(math.asin(float(np.clip(x @ AXIS, -1, 1))) - WALK) > 0.16][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "visor", "cat", "arrow", "port")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


def look(p, q, fov=84, up=None):
    return eye(p, q, AXIS if up is None else up, fov)


SHOTS = {
    "whole": look(-_x * 560 - _y * 420 + AXIS * 560, AXIS * 720 + _x * 60, 92),
    "boss": front(BOSS, 0.0, 700, 420, 600, 0),
    "map": look(SCREEN * 300 + AXIS * 620, SCREEN * 1000 + AXIS * 60, 92),
    "sharks": front(TANK, 0.8, 800, 330, 540, 0),
    "ray": front(RAY, 0.8, 700, 460, 620, 0),
    "button": front(BUTTON, 0.3, 680, 330, 540, 0),
}
PARTS = {"membrane": "Circuit", "nucleus": "Windings", "cytoplasm": ("Splinter", "clumps"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Hopper", "element": "Time", "count": 4},
    {"species": "Shark", "element": "Charge", "count": 4},
    {"species": "Monitor", "element": "Space", "count": 4},
    {"species": "Hornet", "element": "Mass", "count": 3},
]
HIVES = []
