"""A blister pack of tablets, bent round the core: rows of clear domes with a tablet in each, and some already pushed out through the foil.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "taketwo"
SEED = 2099
NAME = "Take Two and Lie Down"
DESCRIPTION = "Take two, with water, and lie down. It says so on the box, and then it says a great many other things in very small writing, folded sixteen times, that nobody will ever fold up again. The core is the headache. It is all right. They are on their way. Fly along the row, from bubble to bubble. Every tablet has got a room of its own with a round glass roof, and a line down the middle in case you only want half. Some of the rooms are empty, and the silver is torn, with the edges all pointing out, and somebody left in a hurry. It is Tuesday on the back. It ought to be Thursday. They do not know where you hurt. They never do. They just go everywhere, and one of them is bound to find it."
ORIGIN = {
    "maker": "a chemist who said not to have any cheese",
    "today": "the people next door have bought a drum kit",
    "needs": "a street of round glass rooms, some with the door burst open",
}
FOIL, PILL, WATER = W.TEAMS
AX = W.unit([0.30, 0.90, -0.32])
S = W.unit(np.cross(AX, [0.0, 0.0, 1.0]))
T = np.cross(S, AX)
if T[2] < 0:
    T = -T
UP = np.array([0.0, 1.0, 0.0])
R = 700.0
GAP = 0.60
PITCH, ROW = 0.485, 330.0


def at(a, r, h=0.0):
    return (S * math.sin(a) + T * math.cos(a)) * r + AX * h


def ok(p, lo=446, hi=1150):
    return lo < np.linalg.norm(p) < hi


def rooms():
    """(angle, height, state) of every room: 0 shut with a tablet, 1 burst and empty, 2 just going."""
    out = []
    for c in range(11):
        a = GAP + 0.24 + PITCH * c
        for r in range(3):
            k = (c * 5 + r * 3) % 7
            out.append((a, (r - 1) * ROW, 1 if k in (0, 3) else 2 if k == 5 else 0))
    return out


HOMES = rooms()


def sheet(w):
    """The foil, with a round hole at each empty room and its torn points standing out, inwards to the core."""
    n, m = 84, 14
    span = math.tau - 2 * GAP
    for j in range(n):
        a = GAP + span * (j + 0.5) / n
        for i in range(m):
            h = -500 + 1000 * (i + 0.5) / m
            near = min(((math.hypot((a - b) * R, h - y), s) for b, y, s in HOMES))
            if near[0] < 118 and near[1]:
                continue
            p = at(a, R, h)
            if ok(p):
                line = i in (4, 9)
                w.part = "foil"
                w.plate(p, at(a, 1.0), AX, (R * span / n * 0.94, 8, 1000 / m * 0.93), W.BLUE if line else FOIL)
    for a, y, s in HOMES:
        if not s:
            continue
        u, v = np.cross(AX, at(a, 1.0)), AX
        for k in range(9):
            f = math.tau * k / 9
            d = u * math.cos(f) + v * math.sin(f)
            p = at(a, R, y) + d * 112 - at(a, 1.0) * 40
            if ok(p):
                w.part = "torn"
                w.plate(p, d, at(a, 1.0) + d * 0.35, (62, 8, 74), FOIL)


def domes(w):
    """The clear bubbles: thin hoops and ribs of pale light, so that you can see in."""
    for a, y, s in HOMES:
        o = at(a, 1.0)
        u, v = np.cross(AX, o), AX
        for i in range(1, 3):
            t = math.pi / 2 * i / 3.4
            r, up = 132 * math.cos(t), 122 * math.sin(t)
            n = max(6, int(math.tau * r / 52))
            for j in range(n):
                f = math.tau * (j + 0.5 * (i % 2)) / n
                d = u * math.cos(f) + v * math.sin(f)
                p = at(a, R + 14, y) + d * r + o * up
                if ok(p) and not (s == 1 and i == 2):
                    w.part = "dome"
                    w.plate(p, d * math.cos(t) + o * math.sin(t), np.cross(o, d), (22, 10, math.tau * r / n * 0.86), W.BLUE)


def pill(w, c, n, u, part):
    """A tablet: a thick round with a groove across it."""
    v = np.cross(n, u)
    for s in (-1, 1):
        for i in range(-2, 3):
            for j in (0, 1, 2):
                x, y = i * 36, (j * 34 + 24)
                if math.hypot(x, y) > 96:
                    continue
                for z in (-1, 1):
                    p = c + u * x + v * y * s + n * 22 * z
                    if ok(p):
                        w.part = part
                        w.plate(p, n * z, u, (32, 22, 34), W.BLUE if j == 0 and z > 0 else PILL)


def loose(w):
    """The two that have been taken, on their way, the water with them, and the note that will not fold."""
    rng = np.random.default_rng(SEED)
    for a, y, s in HOMES:
        o = at(a, 1.0)
        if s == 0:
            pill(w, at(a, R + 52, y), o, W.unit(AX + np.cross(AX, o) * rng.normal() * 0.5), "tablet")
        elif s == 2:
            pill(w, at(a, R - 95, y), W.unit(o + AX * 0.55), W.unit(np.cross(AX, o)), "going")
    for k in range(34):                                                      # a swallow of water, coming in at the open side and round
        t = k / 34
        a = -0.45 + 0.9 * rng.random()
        c = at(a, rng.uniform(480, 1040), 640 - 1250 * t + rng.normal() * 40)
        z = rng.uniform(20, 44)
        if ok(c, 520):
            for d in W.fibonacci(8):
                w.part = "water"
                w.plate(c + d * z, d, W.tangent_pair(d)[0], (z * 1.05, 30, z * 1.05), WATER if k % 5 else W.BLUE)
    n = 10
    for i in range(n * 3):                                                   # the leaflet, in folds, with its lines of small print
        for j in range(5):
            f = i / (n * 3)
            zig = abs((i / 3.0) % 2 - 1)
            p = at(2.6 + 1.3 * f, 890 + 90 * zig, -560 - 20 + 44 * j - 120 * f * 0)
            g = at(2.6 + 1.3 * f + 0.01, 890 + 90 * abs(((i + 0.3) / 3.0) % 2 - 1), 0) - at(2.6 + 1.3 * f, 890 + 90 * zig, 0)
            if ok(p):
                w.part = "leaflet"
                w.plate(p, np.cross(g, AX), AX, (44, 26, 41), WATER if j % 2 else W.BLUE)


def build(w):
    loose(w)
    sheet(w)
    domes(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "tablet", "going", "torn", "dome", "foil", "water", "leaflet")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "outside": eye(at(2.2, 1130, 120), at(2.2, 500, 0), 108),
    "whole": eye(at(0.12, 1080, 200), [0, 0, 0], 112),
    "row": eye(at(0.95, 560, 190), at(2.3, 640, -60), 104, AX),
    "above": eye(AX * 1000 + T * 330, [0, 0, 0], 108),
}
PARTS = {"nucleus": "Neutralexpression", "membrane": "Hospital", "cytoplasm": ("Bubbles", "streams"), "sky": "Murk"}
FLORA = [
    {"species": "Banksia", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mistletoe", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Isopod", "Mass", 4), ("Kitten", "Time", 2), ("Moth", "Space", 4), ("Cicada", "Charge", 3))]
HIVES = []
