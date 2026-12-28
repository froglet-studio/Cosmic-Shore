"""They all started at different times, and nobody has told them anything.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "nobodytoldthemanything"
SEED = 2882
NAME = "It Is Because the Table Is Wobbly"
DESCRIPTION = "There are a lot of them, and they are going tick. They have been set to the same, but they were all let go whenever, so it is a dreadful noise, it is like rain. They are on a board, and the board is on two tins. And you wait. You will think that you are imagining it. It gets a bit less like rain. It is lumpy, and then there are only about five of them. And then it is marching. Tick, it goes, and tick, and every one of them is over to the left, and then every one of them is over to the right. Nobody did it. They have not got ears. It is only that when one goes that way then it gives the board a very little push the other way. And so all of them are pushing all of them, just a bit, and the ones who are early get held back, and the ones who are late get hurried on, until there is nobody left who minds. There was a man ill in bed, with two clocks on the wall, and he noticed it first. He was most put out. They called it an odd sort of sympathy. If you put them on the floor then they will never do it at all. It has got to be something that gives."
SUBJECT = "Synchronisation of metronomes on a moving platform, Huygens' odd sympathy of pendulum clocks 1665, coupled oscillators, Kuramoto model, two drinks cans, phase locking"
ORIGIN = {
    "maker": "a board, two tins, and a good many metronomes",
    "today": "it has stopped sounding like rain",
    "needs": "a table that gives a little",
}
WOOD, ARM, WEIGHT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
LOW = -560.0


def ticker(w, c, f, k, lean, dom):
    """One of them: a wooden steeple with its front off, a rod, and a weight on the rod."""
    f = W.unit(f)
    s = np.cross(UP, f)
    rows = 8
    for m in range(rows):
        t = m / (rows - 1)
        half, deep = 62 - 34 * t, 46 - 22 * t
        y = 18 + 36 * m
        for e in (-1, 1):
            w.part = "case"
            w.plate(c + (s * half * e + UP * y) * k, s * e + UP * 0.13, UP, (2 * deep * 0.92 * k, 10 * k, 33 * k), dom if m % 3 == 0 else W.BLUE)
            if half > 40:
                w.plate(c + (s * half * 0.48 * e - f * deep + UP * y) * k, -f, UP, (half * 0.86 * k, 9 * k, 33 * k), W.BLUE)
        if half <= 40:
            w.plate(c + (-f * deep + UP * y) * k, -f, UP, (half * 1.7 * k, 9 * k, 33 * k), W.BLUE)
        if m < 2:
            for e in (-1, 1):
                w.plate(c + (s * half * 0.48 * e + f * deep + UP * y) * k, f, UP, (half * 0.86 * k, 9 * k, 33 * k), dom if m else W.BLUE)
    d = UP * math.cos(lean) + s * math.sin(lean)
    piv = c + (f * 38 + UP * 62) * k
    for m in range(9):
        w.part = "rod"
        w.plate(piv + d * (24 + 33 * m) * k, f, d, (11 * k, 9 * k, 31 * k), ARM)
    q = piv + d * 218 * k + f * 15 * k
    for e in (-1, 1):
        w.part = "weight"
        w.plate(q + np.cross(f, d) * 17 * e * k, f, d, (31 * k, 21 * k, 47 * k), WEIGHT)


def build(w):
    n = 0
    for ring, (r, count, k, a0) in enumerate(((560.0, 9, 1.0, 0.62), (850.0, 15, 1.12, 0.50))):
        for i in range(count):
            g = -math.pi + math.tau * (i + 0.5) / count
            if abs(g) < 0.30 and ring:
                continue
            o = np.array([math.sin(g), 0, -math.cos(g)])
            c = o * r + UP * (LOW + 24)
            late = max(0.0, abs(g) / math.pi - 0.42)                         # the ones at the back have not got the idea yet
            lean = 0.50 * math.cos(late * 9.0 * math.sin(7.1 * i + ring)) if late else 0.50
            f = W.unit(np.array([0.35 * o[0], 0, -1.0])) if abs(g) < 1.9 else o
            if f[2] > 0:
                lean = -lean
            if fits(c + UP * 330 * k, 440, 1165) and fits(c, 440, 1165):
                ticker(w, c, f, k, lean, WOOD)
    ticker(w, np.array([-250.0, LOW + 24, -770.0]), np.array([-0.1, 0, -1.0]), 1.45, 0.50, WOOD)     # and it is marching
    ticker(w, np.array([250.0, LOW + 24, -770.0]), np.array([0.1, 0, -1.0]), 1.45, 0.50, WOOD)
    for x in range(-15, 16):                                                 # the board
        for z in range(-15, 16):
            p = np.array([62.0 * x, LOW, 62.0 * z])
            if math.hypot(x, z) < 15.6 and fits(p, 440, 1160):
                w.part = "board"
                w.plate(p, UP, X, (58, 22, 58), W.BLUE if (x * 2 + z) % 9 else WOOD)
    for z in (-330.0, 330.0):                                                # on two tins
        for m in range(-6, 7):
            for i in range(20):
                g = math.tau * i / 20
                o = np.array([0.0, math.sin(g), math.cos(g)])
                p = np.array([68.0 * m, LOW - 150, z]) + o * 128
                if fits(p, 440, 1172):
                    w.part = "tin"
                    stripe = math.sin(0.9 * m + 0.62 * i) > 0.35
                    w.plate(p, o, X, (math.tau * 128 / 20 * 0.92, 13, 63), WEIGHT if stripe and abs(m) < 6 else (ARM if abs(m) == 6 else W.BLUE))
    for e in (-1, 1):                                                        # it gives, a very little, this way and that way
        for m in range(5):
            for j in (-1, 1):
                p = np.array([e * (560.0 + 52 * m), LOW - 150, 0.0]) + UP * 40 * j
                if fits(p, 440, 1172):
                    w.part = "arrow"
                    w.plate(p + UP * j * 24 - X * e * 16, Z, X * e - UP * j * 1.3, (15, 15, 62), ARM if m % 2 == 0 else W.BLUE)
    c = np.array([0.0, 700.0, 330.0])                                        # there was a man, ill in bed, with two clocks on the wall
    for e in (-1, 1):
        q = c + X * 210 * e
        for r, dom in ((104, WOOD), (76, W.BLUE)):
            k = round(math.tau * r / 34)
            for i in range(k):
                g = math.tau * i / k
                o = X * math.cos(g) + UP * math.sin(g)
                w.part = "clock"
                w.plate(q + o * r, Z, o, (math.tau * r / k * 0.9, 17, 25), dom)
        for m in range(3):
            w.part = "clock"
            w.plate(q + UP * (16 + 22 * m) - Z * 14, Z, UP, (11, 11, 20), ARM)
            if m < 2:
                w.plate(q + X * (18 + 22 * m) - Z * 14, Z, X, (11, 11, 20), ARM)
        d = W.unit(np.array([0.42 * e, -1.0, 0]))                            # one goes this way and the other one goes that way. He was most put out
        for m in range(8):
            p = q + d * (122 + 31 * m)
            if fits(p, 440, 1172):
                w.part = "swing"
                w.plate(p, Z, d, (12, 12, 28), ARM)
        for i in range(8):
            g = math.tau * i / 8
            p = q + d * 392 + (X * math.cos(g) + UP * math.sin(g)) * 26
            if fits(p, 440, 1172):
                w.part = "swing"
                w.plate(p, Z, X * math.cos(g) + UP * math.sin(g), (26, 16, 36), WEIGHT)
    for x in range(-7, 8):
        p = c + np.array([52.0 * x, 132, 0])
        if fits(p, 440, 1172):
            w.part = "clock"
            w.plate(p, UP, X, (46, 28, 49), WOOD if x % 2 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "weight", "rod", "swing", "clock", "case", "arrow", "tin", "board")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 100, -1172], [0, -110, 0], 120),
    "march": eye([-420, -260, -1080], [0, -380, -500], 92),
    "tins": eye([960, -700, -340], [0, -640, 0], 100),
    "back": eye([-260, 260, 1120], [0, -260, 0], 108),
}
PARTS = {"nucleus": "Onehumportwo", "membrane": "Pinwheels", "cytoplasm": ("Button", "even"), "sky": "Hearth"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
