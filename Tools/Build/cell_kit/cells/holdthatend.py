"""The inside of a tape measure with the side off: a spring steel ribbon wound round the core, marked all along, and the end of it out across the room.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "holdthatend"
SEED = 2003
NAME = "Hold That End, and Do Not Let Go"
DESCRIPTION = "It says five metres on the side. There are two people. One of them has got the clever end, with the numbers on, and the other has got the end with the hook, and has been told one thing. The core is the drum, and everything else is wound round it, under the edge of a very strong spring that wants to go home. Fly out along the tape. It is a little bit curved, or it would never stand up on its own, and there is a mark for every single thing it goes past. It gets as far as the wall. It droops. Somebody says what does it say. Somebody says hang on. And then a hand is very slightly not where it was. Mind your fingers."
ORIGIN = {
    "maker": "somebody who wants to know if the sofa will go through the door",
    "today": "it will not go through the door",
    "needs": "a road wound round and round, that goes off straight and then comes back all at once",
}
CASE, TAPE, MARK = W.TEAMS
AX = W.unit([0.52, 0.22, 0.83])
T = W.unit(np.cross([0.0, 1.0, 0.0], AX))
if T[0] < 0:
    T = -T
S = np.cross(AX, T)
if S[1] < 0:
    S = -S
UP = np.array([0.0, 1.0, 0.0])


def at(a, r, h=0.0):
    return (T * math.cos(a) + S * math.sin(a)) * r + AX * h


def ok(p, lo=446, hi=1150):
    return lo < np.linalg.norm(p) < hi


def ribbon(w, q, g, n, s, wide=300.0, step=60.0):
    """One slice across the tape at arc length s: five plates over its width, slightly dished, with the marks along one edge."""
    side = np.cross(g, n)
    k = int(round(s / step))
    for j in range(-2, 3):
        v = j * wide / 5
        p = q + side * v - n * 0.0011 * v * v
        if not ok(p):
            continue
        colour = TAPE
        if j == 2 or j == -2 and k % 2 == 0:
            colour = W.BLUE
        w.part = "tape"
        w.plate(p, W.unit(n + side * 0.0022 * v), g, (wide / 5 * 0.94, 10, step * 0.93), colour)
    tall = 3 if k % 10 == 0 else 2 if k % 5 == 0 else 1
    for m in range(tall):                                                    # a mark for everything it goes past
        p = q + side * (-130 + 58 * m) + n * 20
        if ok(p):
            w.part = "mark"
            w.plate(p, n, g, (54, 20, 24 if k % 5 else 40), MARK)


def tape(w):
    """Two and a half turns wound on the drum with air between, then off along a straight line and drooping to the hook."""
    a, r, s = -3.5 * math.pi + 0.5 * math.pi, 500.0, 0.0
    end = 0.5 * math.pi + 1.2 * math.pi
    while a < end:
        q = at(a, r)
        n = at(a, 1.0)
        g = np.cross(AX, n) if float(np.cross(AX, n) @ (at(a + 0.01, 1) - at(a, 1))) > 0 else -np.cross(AX, n)
        ribbon(w, q, g, n, s)
        a += 60 / r
        r += 60 / r * 96 / math.tau
        s += 60
    q, n = at(a, r), at(a, 1.0)
    g = W.unit(at(a + 0.01, 1) - at(a, 1))
    for i in range(24):
        q = q + g * 60
        ribbon(w, q, g, n, s)
        s += 60
        side = np.cross(g, n)
        d = W.unit(g - UP * 0.0009 * i * 1.8)
        n = W.unit(np.cross(side, d)) * (1 if float(np.cross(side, d) @ n) > 0 else -1)
        g = d
    for j in range(-2, 3):                                                   # the hook on the end
        for m in range(3):
            p = q + g * 40 + np.cross(g, n) * j * 60 + n * (30 - 52 * m)
            if ok(p):
                w.part = "hook"
                w.plate(p, g, n, (56, 34, 48), MARK)


def case(w):
    """The case with the near side off: the far side, a rounded square wall, four screw posts, the brake and the belt clip."""
    half = 830.0
    n = 72
    for j in range(n):
        f = math.tau * (j + 0.5) / n
        c, s = math.cos(f), math.sin(f)
        k = (abs(c) ** 5 + abs(s) ** 5) ** (-1 / 5)
        if s < -0.55 and c > 0.10:                                           # the mouth, where the tape comes out
            continue
        x, y = half * c * k, half * s * k
        m = W.unit(T * c * abs(c) ** 3 + S * s * abs(s) ** 3)
        for h in range(-3, 3):
            p = T * x + S * y + AX * (h * 74 + 10)
            if ok(p):
                w.part = "case"
                w.plate(p, m, AX, (74, 8, 70), W.BLUE if h == 2 else CASE)
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, y = i * 78.0, j * 78.0
            if (abs(x) / half) ** 5 + (abs(y) / half) ** 5 > 0.96:
                continue
            rr = math.hypot(x, y)
            p = T * x + S * y - AX * 262
            if ok(p) and int(rr / 120) % 2:                                  # moulded in rings, with gaps you can see out of
                w.part = "back"
                w.plate(p, AX, T, (73, 6, 73), CASE)
    for a in (0.785, 2.356, 3.927):
        for i in range(6):
            for e in range(6):
                f = math.tau * e / 6
                p = at(a, 850, -215 + 74 * i) + at(f, 34)
                if ok(p):
                    w.part = "post"
                    w.plate(p, at(f, 1.0), AX, (36, 12, 69), MARK if i == 5 else CASE)


def build(w):
    tape(w)
    case(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hook", "mark", "tape", "post", "case", "back")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(AX * 860 - T * 520 + UP * 260, -T * 90 - UP * 60, 108),
    "wound": eye(AX * 640 + S * 640, [0, 0, 0], 100),
    "along": eye(at(2.4, 900, 420), at(-0.6, 500, 0), 104),
    "back": eye(-AX * 900 + T * 500, [0, 0, 0], 108),
}
PARTS = {"nucleus": "Maypole", "membrane": "Cathedralworks", "cytoplasm": ("Splinter", "layers"), "sky": "Tallclocks"}
FLORA = [
    {"species": "Hibiscus", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "PricklyPear", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Gecko", "Time", 3), ("Silverfish", "Space", 5), ("Kitten", "Charge", 2), ("Beetle", "Mass", 4))]
HIVES = []
