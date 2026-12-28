"""A waffle iron, open on its hinge with the core between: two round plates of deep studs, the batter spreading into the squares of the lower one, steam, the handles, and a finished waffle lifted on a fork.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "firstonesticks"
SEED = 2339
NAME = "The First One Always Sticks"
DESCRIPTION = "Nobody eats the first one. The first one is for the iron. The core is between two plates that have got about eighty little square towers each, and when they shut, every tower on the top looks down into a hole on the bottom, and there is just enough room in between for breakfast. It is open. Go along the streets, it is hot, keep your elbows in. The batter is coming the other way, slow, and it always fills up the corners last. It is going to hiss. When it stops hissing it is done, do not open it, everybody opens it. There is one over there on a fork with all its squares full. Somebody small has put one blueberry in every single one and she is not going to let anyone talk to her until it is finished. The first one always sticks."
ORIGIN = {
    "maker": "a monk with two hot plates and a sense of humour about honeycombs",
    "today": "Sunday, pyjamas, a queue",
    "needs": "two halves that fit into one another without ever quite touching, and something wet that gets in between",
}
IRON, BATTER, GOLD = (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2])
UP = np.array([0.0, 1.0, 0.0])
H = W.unit([0.95, 0.0, 0.30])                                                # along the hinge
B = np.cross(H, UP)                                                          # from the front to the hinge
if B[2] > 0:
    B = -B
HINGE = B * 800 - UP * 130


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def plate(w, a, top):
    """One plate, turned a about the hinge from flat: a round floor, square studs in rows, and a thick rim."""
    g = -B * math.cos(a) + UP * math.sin(a)                                  # from the hinge towards the front
    n = np.cross(H, g)
    if float(n @ (np.zeros(3) - (HINGE + g * 800))) < 0:
        n = -n                                                               # n looks in at the core
    c = HINGE + g * 830
    R, S = 720.0, 124.0
    for i in range(-6, 7):
        for j in range(-6, 7):
            x, y = i * S, j * S
            if math.hypot(x, y) > R - 60:
                continue
            q = c + H * x + g * y
            street = not top and math.hypot(x + 60, y + 90) < 420 + 60 * math.sin(3 * math.atan2(y, x))
            for e in ((0.0, 0.0), (0.5, 0.0), (0.0, 0.5), (0.5, 0.5)):
                p = q + H * e[0] * S + g * e[1] * S
                if e == (0.0, 0.0):                                          # a stud: four sides and a lid
                    for d in (H, -H, g, -g):
                        s = p + d * 27 + n * 40
                        if ok(s):
                            w.part = "stud"
                            w.plate(s, d, n, (44, 7, 58), IRON)
                    if ok(p + n * 76):
                        w.part = "stud"
                        w.plate(p + n * 76, n, H, (50, 13, 50), W.BLUE)
                else:
                    wet = street and (i * 7 + j * 3) % 11
                    if ok(p):
                        w.part = "batter" if wet else "street"
                        w.plate(p + n * (17 if wet else 0), n, H, (58, 22 if wet else 7, 58), BATTER if wet else IRON)
    m = 54
    for j in range(m):
        f = math.tau * j / m
        d = H * math.cos(f) + g * math.sin(f)
        for k in range(2):
            p = c + d * (R + 8) + n * (18 - 62 * k)
            if ok(p, 446, 1165):
                w.part = "rim"
                w.plate(p, d, n, (math.tau * R / m * 0.92, 17, 57), W.BLUE if k == 0 else IRON)
    for s in (-1, 1):                                                        # the handle, two wires with a wooden grip across
        for i in range(4):
            p = c + g * (R + 30 + 44 * i) + H * s * (70 - 6 * i) - n * 20
            if ok(p, 446, 1165):
                w.part = "handle"
                w.plate(p, n, g, (20, 20, 41), GOLD)
    return c, g, n


def waffle(w):
    """One that is done: a round grid of walls, a berry in every square so far, held up on a fork."""
    c = np.array([-790.0, 90.0, 430.0])
    n = W.unit([0.42, 0.42, 0.80])
    u, v = W.tangent_pair(n)
    S, R = 72.0, 238.0
    for i in range(-3, 4):
        for j in range(-3, 4):
            x, y = i * S, j * S
            if math.hypot(x, y) < R - 14:
                p = c + u * x + v * y
                if ok(p):
                    w.part = "waffle"
                    w.plate(p - n * 24, n, u, (66, 12, 66), GOLD)
                if (i + 3) * 7 + j + 3 < 27 and ok(p + n * 6):
                    for d in W.fibonacci(7):
                        w.part = "berry"
                        w.plate(p + n * 8 + d * 17, d, W.tangent_pair(d)[0], (19, 12, 19), BATTER)
            for d, a, b in ((u, x + S / 2, y), (v, x, y + S / 2)):
                if math.hypot(a, b) < R:
                    p = c + u * a + v * b + n * 6
                    if ok(p):
                        w.part = "waffle"
                        w.plate(p, d, n, (60, 15, 44), GOLD)
    f = W.unit(-u * 0.5 - v * 0.86)
    s = np.cross(n, f)
    for t in (-1.5, -0.5, 0.5, 1.5):
        for i in range(4):
            p = c + f * (150 + 48 * i) + s * t * 30 - n * 62
            if ok(p):
                w.part = "fork"
                w.plate(p, n, f, (13, 14, 45), W.BLUE)
    for i in range(6):
        p = c + f * (356 + 52 * i) - n * 62
        if ok(p):
            w.part = "fork"
            w.plate(p, n, f, (130 if i == 0 else 34, 16, 48), W.BLUE)


def steam(w):
    rng = np.random.default_rng(SEED)
    for k in range(9):
        f = 0.7 * k
        q = H * 560 * math.cos(f) - B * 240 + B * 330 * math.sin(f) - UP * 330
        pts = [q + UP * 1150 * t + (H * math.sin(6 * t + k) + B * math.cos(5 * t + 2 * k)) * (30 + 120 * t) for t in np.linspace(0, 1, 26)]
        run = [p for p in pts if ok(p, 500, 1120)]
        if len(run) > 6:
            w.part = "steam"
            w.rod(run, 26 - 1.5 * (k % 4), 10, 46, W.BLUE if k % 2 else BATTER)


def build(w):
    plate(w, -0.42, False)
    plate(w, 1.18, True)
    for i in range(-9, 10):                                                  # the hinge
        for j in range(5):
            f = math.tau * j / 5
            d = UP * math.cos(f) + B * math.sin(f)
            p = HINGE + H * i * 66 + d * 40
            if ok(p):
                w.part = "hinge"
                w.plate(p, d, H, (44, 15, 60), W.BLUE if i % 3 == 0 else GOLD)
    waffle(w)
    steam(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "berry", "waffle", "fork", "hinge", "stud", "batter", "street", "rim", "handle", "steam")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(-B * 1100 + UP * 90 + H * 160, UP * 40, 116),
    "street": eye(-B * 620 - UP * 330 + H * 520, B * 200 - UP * 420 - H * 100, 106),
    "waffle": eye([-420, 420, 960], [-760, 60, 400], 100),
    "side": eye(H * 1100 + UP * 160, [0, 60, 0], 112),
}
PARTS = {"nucleus": "Threeyearsrunning", "membrane": "Flames", "cytoplasm": ("Rod", "layers"), "sky": "Allinone"}
FLORA = [
    {"species": "Hibiscus", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Raccoon", "Mass", 3), ("Moth", "Space", 4), ("Beetle", "Charge", 4), ("Hare", "Time", 3))]
HIVES = []
