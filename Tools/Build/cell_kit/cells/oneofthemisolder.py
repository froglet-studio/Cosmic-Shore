"""Two of them are the same person, but one of them went to the shops very fast.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "oneofthemisolder"
SEED = 2726
NAME = "One of Them Went Out and Came Back Younger Than the Other"
DESCRIPTION = "They had the same birthday. One stayed at home with the dog. One went out to a star and back, nearly as fast as there is, and there was a clock in the kitchen and a clock in the ship and there was nothing wrong with either. The one in the ship ticked just as it always had. It was only that there were fewer of them. When the door opened there was a person of thirty with a bag, and a person of sixty with a stick, and a very old dog, no, that was another dog. They have both had all of the time that there was."
SUBJECT = "The twin paradox of relativity, one twin travels near the speed of light in a rocket and comes back younger."
ORIGIN = {
    "maker": "going very nearly as fast as there is",
    "today": "the door has just opened",
    "needs": "two good clocks",
}
STAYED, WENT, TICK = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
FLOOR = -600.0


def grown(w, c, look, stoop, dom, part, stick):
    """The same person, twice."""
    f = W.unit(look)
    s = np.cross(UP, f)
    c = np.asarray(c, float)
    lean = W.unit(UP + stoop * f)
    hip = c + UP * 190
    neck = hip + lean * 200
    w.part = part
    T.limb(w, [hip, neck], 70, dom, 34, lambda t: 0.86 + 0.24 * t)
    T.ball(w, neck + lean * 78 + f * 40 * stoop, 62, UP, lambda o: dom, 27, 12)
    for e in (-1, 1):
        T.limb(w, [hip + s * 36 * e, c + UP * 96 + s * 42 * e + f * 26 * (e if not stoop else 1), c + s * 42 * e + f * 34 * e], 31, dom, 32, lambda t: 1.1 - 0.35 * t)
        T.limb(w, [neck - lean * 14 + s * 76 * e, neck - lean * 100 + s * 104 * e + f * 40, neck - lean * 130 + s * 78 * e + f * 128], 21, dom, 29)
    hand = neck - lean * 130 + s * 78 + f * 128
    if stick:
        for i in range(9):
            y = hand[1] - (hand[1] - c[1]) * (i + 0.5) / 9
            w.part = "stick"
            w.plate([hand[0], y, hand[2]], f, UP, (14, 14, (hand[1] - c[1]) / 9 - 3), W.BLUE)
    else:
        for i in (-1, 0, 1):
            for k in range(2):
                w.part = "bag"
                w.plate(hand - UP * (50 + 50 * k) + s * 0 + f * 48 * i, s, f, (46, 34, 44), W.BLUE)


def dog(w):
    """That was another dog."""
    c = np.array([-560.0, FLOOR + 14, -470.0])
    w.part = "dog"
    T.limb(w, [c + np.array([-90.0, 74, 0]), c + np.array([50.0, 78, 0])], 38, STAYED, 28)
    T.ball(w, c + np.array([96.0, 118, 0]), 35, UP, lambda o: STAYED, 21, 10)
    for x in (-72, 36):
        for z in (-22, 22):
            w.plate(c + np.array([x, 22.0, z]), [1, 0, 0], UP, (15, 15, 42), STAYED)
    for e in (-1, 1):
        w.plate(c + np.array([92.0, 124, 40.0 * e]), [0, 0, e], UP, (20, 8, 36), W.BLUE)
    w.plate(c + np.array([-134.0, 108, 0]), [0, 0, 1], W.unit([-0.8, 1, 0]), (12, 12, 50), STAYED)


def clock(w, c, r, dom, hour):
    c = np.asarray(c, float)
    n = W.unit(-c * [1, 0.3, 1] + np.array([0, 0, -900.0]))
    x = W.unit(np.cross(UP, n))
    y = np.cross(n, x)
    for m in range(4):
        q = r * (0.16 + 0.25 * m)
        k = max(6, int(math.tau * q / 44))
        for i in range(k):
            f = math.tau * i / k
            o = x * math.cos(f) + y * math.sin(f)
            w.part = "clock"
            w.plate(c + o * q + n * 14 * (m == 3), n, o, (math.tau * q / k - 5, 12, r * 0.22), dom if m == 3 else W.BLUE)
    for i in range(12):
        f = math.tau * i / 12
        o = x * math.cos(f) + y * math.sin(f)
        w.part = "hands"
        w.plate(c + o * r * 0.70 + n * 20, n, o, (10 if i % 3 else 18, 10, r * 0.15), TICK)
    for a, k, s in ((hour, 4, 0.17), (hour * 5 + 1, 3, 0.15)):
        o = x * math.cos(a) + y * math.sin(a)
        for i in range(k):
            w.part = "hands"
            w.plate(c + o * r * (0.10 + s * i) + n * 26, n, o, (15, 11, r * s * 0.88), TICK)


def ticks(w):
    """Every tick there was: along the way that stayed, and along the way that went."""
    for i in range(210):                                                     # at home: a great many, close together, round and round a kitchen
        f = 0.19 * i
        y = FLOOR + 90 + 5.4 * i
        r = 116 + 24 * math.sin(0.35 * i)
        p = np.array([-700.0 + r * math.cos(f), y, 130.0 + r * math.sin(f)])
        p = p * min(1, 1090 / np.linalg.norm(p))
        w.part = "tick"
        w.plate(p, [math.cos(f), 0, math.sin(f)], UP, (17, 10, 27), TICK if i % 12 else W.BLUE)
    for i in range(62):                                                      # out to a star and back
        t = i / 61
        f = 2.55 - 0.3 + 0 * t
        a = math.tau * t
        p = np.array([690 - 330 * math.cos(a) * 0.5 - 40, -330 + 1130 * math.sin(math.pi * t) ** 0.85, 90 + 520 * math.sin(a)])
        p = p * min(1, 1070 / np.linalg.norm(p))
        t2 = (i + 0.2) / 61
        a2 = math.tau * t2
        q = np.array([690 - 330 * math.cos(a2) * 0.5 - 40, -330 + 1130 * max(0, math.sin(math.pi * min(1, t2))) ** 0.85, 90 + 520 * math.sin(a2)])
        q = q * min(1, 1070 / np.linalg.norm(q))
        d = W.unit(q - p) if np.linalg.norm(q - p) > 0.1 else UP
        if fits(p, 470, 1120):
            w.part = "road"
            w.plate(p, W.tangent_pair(d)[0], d, (12, 12, 36), WENT)
            if i % 5 == 0:
                u, v = W.tangent_pair(d)
                for e in range(10):
                    g = math.tau * e / 10
                    w.part = "tick"
                    if fits(p + u * 44 * math.cos(g) + v * 44 * math.sin(g), 470, 1130):
                        w.plate(p + u * 44 * math.cos(g) + v * 44 * math.sin(g), u * math.cos(g) + v * math.sin(g), -u * math.sin(g) + v * math.cos(g), (22, 11, 24), TICK)


def star(w):
    c = np.array([420.0, 840.0, 260.0])
    for i, q in enumerate(W.fibonacci(90)):
        w.part = "star"
        w.plate(c + q * 104, q, W.tangent_pair(q)[0], (33, 13, 33), TICK)
        if i % 3 == 0 and fits(c + q * 172, far=1135):
            w.plate(c + q * 172, W.tangent_pair(q)[0], q, (9, 9, 62), W.BLUE)


def ship(w):
    """The ship, with the door open."""
    c = np.array([720.0, FLOOR + 250, -160.0])
    for a in range(11):
        t = a / 10
        r = 122 * math.sin(math.pi * (0.20 + 0.80 * (1 - t))) ** 0.7 if a < 10 else 22
        n = max(6, int(math.tau * r / 42))
        for i in range(n):
            f = math.tau * (i + 0.5 * (a % 2)) / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            if o @ W.unit([-0.55, 0, -0.83]) > 0.70 and a in (1, 2, 3, 4):
                continue
            p = c + o * r + UP * (48 * a - 170)
            if fits(p, far=1140):
                w.part = "ship"
                w.plate(p, o, UP, (math.tau * r / n - 5, 13, 43), WENT if a % 4 else W.BLUE)
    for e in range(3):
        f = math.tau * e / 3 + 0.9
        o = np.array([math.cos(f), 0, math.sin(f)])
        for i in range(4):
            p = c + o * (120 + 22 * i) - UP * (120 + 34 * i)
            if fits(p, far=1140):
                w.part = "ship"
                w.plate(p, np.cross(UP, o), W.unit(UP - 0.6 * o), (44 - 5 * i, 13, 38), WENT)


def kitchen(w):
    for i in range(-16, 17):
        for j in range(-14, 13):
            x, z = 62.0 * i, 62.0 * j
            p = np.array([x, FLOOR - 0.00010 * (x * x + z * z), z])
            if fits(p, 480, 1130):
                w.part = "floor"
                w.plate(p, UP, [0, 0, 1], (56, 11, 56), W.BLUE if (i + j) % 2 else STAYED if x < 0 else WENT)
    for i in range(6):                                                       # a table, and one cup
        for j in range(4):
            p = np.array([-900.0 + 46 * i, FLOOR + 176, -190.0 + 46 * j])
            if fits(p, far=1130):
                w.part = "table"
                w.plate(p, UP, [1, 0, 0], (42, 13, 42), STAYED)


def build(w):
    grown(w, [-235, FLOOR + 12, -640], [1, 0, -0.10], 0.42, STAYED, "older", True)
    grown(w, [265, FLOOR + 12, -640], [-1, 0, -0.10], 0.0, WENT, "younger", False)
    dog(w)
    clock(w, [-560, 400, 520], 190, STAYED, 0.7)
    clock(w, [760, 330, 420], 140, WENT, 2.2)
    star(w)
    ship(w)
    ticks(w)
    kitchen(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "older", "younger", "stick", "bag", "dog", "hands", "clock", "star", "ship", "table", "tick", "road", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, -40, -1130], [0, -110, 0], 112),
    "two": eye([30, -300, -1080], [10, -390, -600], 92),
    "home": eye([-330, 330, -640], [-660, 60, 160], 104),
    "away": eye([330, 160, -860], [620, 260, 60], 106),
}
PARTS = {"nucleus": "Nestingdolls", "membrane": "Planets", "cytoplasm": ("Star", "layers"), "sky": "Neighbour"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Kitten", "Time", 3), ("Hare", "Mass", 3), ("Moth", "Space", 3), ("Lantern", "Charge", 3))]
HIVES = []
