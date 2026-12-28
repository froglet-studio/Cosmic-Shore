"""It came down the chimney, went once round the table and left by the keyhole.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "roundthetable"
SEED = 2691
NAME = "It Came Down the Chimney and Went Round the Table"
DESCRIPTION = "There was a storm, and they had just sat down. Something the size of a football and the colour of a lamp came down the chimney. It did not hurry. It went once round the table at the height of the plates, hissing a little, and everybody leaned back as it passed. It looked at the clock. It put out the candle, went over the dog, made itself thin and left by the keyhole, and then there was a bang. Nobody knows what ball lightning is. The soup was still hot."
SUBJECT = "Ball lightning, a glowing ball that comes down the chimney and goes round a room."
ORIGIN = {
    "maker": "a storm, and a chimney that nobody had swept",
    "today": "the soup, and one candle",
    "needs": "for everybody to lean back",
}
ROOM, FOLK, FIRE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
TABLE = -545.0


def tube(w, pts, r, n, dom, part, thick=13, long=0.84):
    """A round thing along a line of points."""
    for a, b in zip(pts[:-1], pts[1:]):
        d = b - a
        p, q = W.tangent_pair(W.unit(d))
        for i in range(n):
            f = math.tau * i / n
            o = p * math.cos(f) + q * math.sin(f)
            w.part = part
            w.plate((a + b) / 2 + o * r, o, d, (math.tau * r / n * 0.80, thick, np.linalg.norm(d) * long), dom)


def table(w):
    for a, r in enumerate(np.arange(60, 640, 58)):                           # the cloth, in rings
        n = max(6, int(math.tau * r / 60))
        for i in range(n):
            f = math.tau * (i + 0.5 * (a % 2)) / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            w.part = "table"
            w.plate(o * r + UP * TABLE, UP, np.cross(UP, o), (48, 11, math.tau * r / n * 0.84), W.BLUE if a == 9 else ROOM)
    for i in range(44):                                                      # its edge hangs down
        f = math.tau * i / 44
        o = np.array([math.cos(f), 0, math.sin(f)])
        w.part = "cloth"
        w.plate(o * 652 + UP * (TABLE - 52 - 14 * (i % 2)), o, UP, (74, 9, 74), ROOM)
    for i in range(7):                                                       # a bowl of soup each, and a spoon
        f = math.tau * i / 7 + 0.22
        c = np.array([math.cos(f), 0, math.sin(f)]) * 500 + UP * (TABLE + 26)
        for j in range(10):
            g = math.tau * j / 10
            o = np.array([math.cos(g), 0, math.sin(g)])
            w.part = "bowl"
            w.plate(c + o * 52, W.unit(o + UP * -0.7), np.cross(UP, o), (30, 10, 28), W.BLUE)
        w.part = "soup"
        w.plate(c + UP * 6, UP, [1, 0, 0], (58, 9, 58), FIRE)
        for m in range(4):                                                   # still hot
            w.part = "steam"
            w.plate(c + UP * (46 + 32 * m) + np.array([13 * math.sin(m * 1.7), 0, 0]), [0, 0, 1], UP, (12, 9, 24), W.BLUE)


def person(w, f, tall, k):
    """One of the family, leaning back as it passes, with both hands off the table."""
    o = np.array([math.cos(f), 0, math.sin(f)])
    s = np.cross(UP, o)
    lean = W.unit(UP + o * 0.36)
    seat = o * 742 + UP * (TABLE - 40)
    tube(w, [seat + lean * 50 * j * tall for j in range(5)], 58 * tall, 12, FOLK, "person")
    neck = seat + lean * 216 * tall
    if np.linalg.norm(neck + lean * 80) < 1160:
        ball(w, neck + lean * 52 * tall, 50 * tall, FOLK, "face", 18, 14, 6)
        look = W.unit(-o + UP * 0.1)
        for e in (-1, 1):                                                    # eyes, wide
            w.part = "eyes"
            w.plate(neck + lean * 62 * tall + look * 60 * tall + s * e * 20 * tall, look, UP, (15, 13, 21), W.BLUE)
        w.part = "eyes"
        w.plate(neck + lean * 34 * tall + look * 59 * tall, look, UP, (15, 13, 20), FIRE)
        for i in range(7):                                                   # hair, on end
            g = math.pi * i / 6
            h = W.unit(lean + s * math.cos(g) * 0.9)
            w.part = "hair"
            w.plate(neck + lean * 52 * tall + h * 86 * tall, s, h, (13, 13, 40), FOLK)
    for e in (-1, 1):
        a = seat + lean * 170 * tall + s * e * 70 * tall
        w.part = "arms"
        w.rod([a, a + s * e * 58 + UP * 40, a + s * e * 70 + UP * 128 - o * 20], 25, 22, 44, FOLK)
    for i in range(6):                                                       # the chair
        w.part = "chair"
        w.plate(seat + o * (96 + 25 * i) + UP * (-20 + 60 * i), o, UP + o * 0.42, (100, 12, 36), ROOM)


def hearth(w):
    """The fireplace and its chimney, which is how it came in."""
    for j in range(23):
        y = -560 + 66 * j
        half = 230 if j < 7 else max(92, 230 - 46 * (j - 7))
        z = 860 if abs(y) < 640 else 700
        for i in range(-4, 5):
            x = i * 58 + (29 if j % 2 else 0)
            if abs(x) > half or (j < 5 and abs(x) < 130):
                continue
            c = np.array([x, y, z])
            if fits(c):
                w.part = "bricks"
                w.plate(c, [0, 0, -1], [1, 0, 0], (56, 26, 49), ROOM if (i + j) % 6 else W.BLUE)
    for i in range(12):                                                      # what was the fire
        f = math.pi * i / 11
        for m in range(3):
            c = np.array([math.cos(f) * 100, -545 + 40 * m * math.sin(f), 850.0])
            w.part = "embers"
            w.plate(c, [0, 0, -1], UP, (18, 14, 32), FIRE)


def door(w):
    """The door, and its keyhole, which is how it went."""
    x = -930.0
    for j in range(13):
        for i in range(6):
            c = np.array([x, -560 + 74 * j, -330 + 74 * i])
            if fits(c) and not (j in (5, 6) and i == 1):
                w.part = "door"
                w.plate(c, [1, 0, 0], UP, (66, 14, 64), ROOM if i % 5 and j % 6 else W.BLUE)
    hole = np.array([x + 10, -150, -256.0])
    for i in range(12):
        f = math.tau * i / 12
        o = np.array([0, math.sin(f), math.cos(f)])
        w.part = "keyhole"
        w.plate(hole + o * 36 + UP * 26, [1, 0, 0], np.cross([1, 0, 0], o), (13, 26, 17), FIRE)
    for e in (-1, 1):
        w.plate(hole + np.array([0, -46, 17.0 * e]), [1, 0, 0], UP + np.array([0, 0, -0.3 * e]), (13, 26, 66), FIRE)


def flight(w):
    """Where it went: down the chimney, once round the table at the height of the plates, and out."""
    pts = [np.array([0, 1010, 330.0]), np.array([0, 850, 640.0]), np.array([20, 300, 880.0]), np.array([40, -330, 790.0])]
    for i in range(60):
        f = math.pi / 2 - math.tau * i / 59 * 0.96
        pts.append(np.array([math.cos(f) * 590, TABLE + 132 + 16 * math.sin(5 * f), math.sin(f) * 590]))
    pts += [np.array([-330, -330, 620.0]), np.array([-690, -240, 260.0]), np.array([-850, -160, -120.0]), np.array([-905, -140, -250.0])]
    pts = [q for q in pts if fits(q)]
    line = W.resample(np.array(pts), 15.0)
    for s in range(3):
        strand = []
        for i in range(1, len(line) - 1):
            d = W.unit(line[i + 1] - line[i - 1])
            p, q = W.tangent_pair(d)
            r = 30 * min(1.0, (len(line) - i) / 26)                          # it made itself thin
            f = i * 0.30 + math.tau * s / 3
            strand.append(line[i] + (p * math.cos(f) + q * math.sin(f)) * r)
        w.part = "where it went"
        w.rod([x for x in strand if fits(x)], 14, 13, 34, FIRE)


def clock(w):
    c = np.array([700.0, 520.0, 520.0])
    n = W.unit(-c * [1, 0.4, 1])
    p = W.unit(np.cross(UP, n))
    q = np.cross(n, p)
    for r, m in ((150, 26), (120, 12)):
        for i in range(m):
            f = math.tau * i / m
            o = p * math.cos(f) + q * math.sin(f)
            w.part = "clock"
            w.plate(c + o * r, n, np.cross(n, o) if m > 12 else o, (22, 17, 30 if m > 12 else 24), FOLK if m > 12 else W.BLUE)
    for f, m in ((1.9, 3), (0.5, 2)):
        for i in range(m):
            o = p * math.cos(f) + q * math.sin(f)
            w.part = "clock hands"
            w.plate(c + n * 20 + o * (20 + 34 * i), n, o, (13, 13, 30), FOLK)
    for i in range(7):                                                       # its tail
        w.part = "clock"
        w.plate(c - q * (180 + 34 * i) + p * 9 * i, n, q, (13, 13, 30), FOLK)


def dog(w):
    c = np.array([420.0, -800.0, -480.0])
    d = W.unit([1, 0, 0.6])
    for i in range(6):
        w.part = "dog"
        ball(w, c + d * (i * 38 - 100), 38 + 10 * math.sin(i), FOLK, "dog", 11, 13)
    ball(w, c + d * -160 + UP * 40, 42, FOLK, "dog", 13, 14)
    for e in (-1, 1):
        w.plate(c + d * -160 + UP * 92 + np.cross(d, UP) * 28 * e, d, UP, (22, 13, 44), FOLK)


def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def build(w):
    table(w)
    for k, tall in enumerate((1.36, 1.05, 1.30, 0.92, 1.38, 1.12, 1.24)):
        person(w, math.tau * k / 7 + 0.22, tall, k)
    hearth(w)
    door(w)
    flight(w)
    clock(w)
    dog(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "where it went", "keyhole", "eyes", "face", "clock hands", "clock", "bowl", "soup", "arms", "hair", "person", "dog", "embers", "chair", "bricks", "door", "table", "cloth")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([120, 160, -1120], [0, -170, 60], 106),
    "table": eye([-760, 300, -520], [60, -420, 120], 104),
    "door": eye([420, 60, -960], [-640, -160, -120], 104),
    "chimney": eye([620, 760, -330], [-40, -60, 520], 108),
}
PARTS = {"nucleus": "Pleasedonotgetup", "membrane": "Chaseindoors", "cytoplasm": ("Snowday", "streams"), "sky": "Streetlamps"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Hops", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Fox", "Time", 2), ("Moth", "Charge", 4), ("Hopper", "Mass", 3), ("Squirrel", "Space", 2))]
HIVES = []
