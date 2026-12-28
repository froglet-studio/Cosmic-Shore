"""There is only room for you and one of them.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "notthosetwotogether"
SEED = 2834
NAME = "Do Not Leave Him with the Goat"
DESCRIPTION = "You have got to get over the river, and there is a very small boat. You have got a wolf and a goat and a cabbage. You may well ask. There is only room for you and one of them. If you leave the wolf with the goat then there will not be a goat, and if you leave the goat with the cabbage there will be a goat and it will look at you. So you take the goat. That is easy. You go back. You take the cabbage, and now you have got the goat and the cabbage together, and nobody has thought what to do. This is the part where you have to think. You bring the goat back. It feels all wrong, and the goat is not pleased, and that is why nobody gets it. You leave him there and take the wolf. Then you go back again, all by yourself, for the goat. It is seven times over the river. A monk wrote it down for a king twelve hundred years ago, and he said it was to make young people sharp. The wolf has been very good."
SUBJECT = "The wolf, goat and cabbage river crossing puzzle, Alcuin of York, Propositiones ad Acuendos Juvenes, Charlemagne, ferryman, seven crossings, small boat, state space search"
ORIGIN = {
    "maker": "a monk who thought that it would make young people sharp",
    "today": "it is the fourth time over, and the goat is not pleased",
    "needs": "seven crossings and a good deal of patience",
}
WOLF, GOAT, LEAF = W.TEAMS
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


def beast(w, c, u, f, dom, k=1.0, legs=84, neck=(62, 74), ears=34, nose=40, tail=((-20, -10), (-26, -58)), horns=None, trim=None, part="beast", head_turn=0.0):
    """Something on four legs. c is the ground under its middle; neck is how far on and how far up its head is from its shoulders."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    trim = W.BLUE if trim is None else trim
    top = legs + 34
    w.part = part
    T.limb(w, [h(-84, top), h(-30, top - 6), h(26, top - 4), h(72, top + 6)], 36 * k, dom, 23 * k)
    a = (72 + neck[0], top + neck[1])
    T.limb(w, [h(76, top + 14), h((76 + a[0]) / 2 + 4, (top + a[1]) / 2 + 6), h(a[0] - 8, a[1] - 14)], 23 * k, dom, 20 * k)
    g = W.unit(f * math.cos(head_turn) + s * math.sin(head_turn))
    t = np.cross(u, g)
    o = h(*a)
    for q in W.fibonacci(30):
        w.plate(o + (g * (q @ X) * 38 + u * (q @ UP) * 31 + t * (q @ Z) * 28) * k, g * (q @ X) + u * (q @ UP) + t * (q @ Z), W.tangent_pair(g * (q @ X) + u * (q @ UP) + t * (q @ Z))[0], (18 * k, 10 * k, 18 * k), dom)
    T.limb(w, [o + (g * 30 - u * 7) * k, o + (g * (30 + nose * 0.6) - u * 15) * k, o + (g * (30 + nose) - u * 20) * k], 17 * k, trim, 17 * k)
    for e in (-1, 1):
        w.plate(o + (g * 26 + t * 25 * e + u * 10) * k, g * 0.5 + t * e, u, (11 * k, 11 * k, 11 * k), trim)
        m = max(1, round(ears / 22))
        for i in range(m):
            w.plate(o + (-g * 10 + t * (17 + 5 * i) * e + u * (34 + 22 * i)) * k, g, u + 0.25 * t * e, ((19 - 6 * i / m) * k, 10 * k, 21 * k), dom if i < m - 1 or m == 1 else trim)
        if horns is not None:
            for i in range(5):
                b = 0.45 * i
                w.plate(o + (-g * (6 + 44 * math.sin(b)) + t * 12 * e + u * (34 + 40 * (1 - math.cos(b)) + 22 * math.sin(b))) * k, t, u * math.cos(b) - g * math.sin(b), ((14 - 2 * i) * k, 12 * k, 19 * k), horns)
        for x, bend in ((-74, -13), (62, 5)):
            T.limb(w, [h(x, legs + 14, 21 * e), h(x + bend, legs * 0.5, 23 * e), h(x, 5, 23 * e)], 11 * k, dom, 18 * k)
            w.plate(h(x + 4, 1, 23 * e), u, f, (17 * k, 10 * k, 24 * k), trim)
    b = (-96, top + 6)
    p = [h(*b)] + [h(b[0] + x, b[1] + y) for x, y in tail]
    T.limb(w, p, 9 * k, dom, 17 * k)


FLOOR = -430.0


def river(z):
    """Where the middle of it is, as it goes away from you."""
    return 90 * math.sin(z / 330.0 + 0.6)


def build(w):
    k = 1.75
    c = np.array([-690.0, FLOOR + 34, -330.0])                               # the wolf, who has been very good
    beast(w, c, UP, np.array([0.86, 0, -0.5]), WOLF, 2.15, legs=66, neck=(48, 46), ears=40, nose=52, tail=((-34, -4), (-58, -34), (-66, -66)), part="wolf")
    d = np.array([690.0, FLOOR + 34, -380.0])                                # the cabbage, as big as it seems to the goat
    for ring, (r, n, open_) in enumerate(((92, 40, 0.0), (134, 9, 0.35), (172, 10, 0.75), (214, 11, 1.1))):
        if not ring:
            for q in W.fibonacci(n):
                w.part = "cabbage"
                w.plate(d + UP * 118 + q * r, q, W.tangent_pair(q)[0], (43, 12, 43), LEAF if (q[1] * 9) % 1 < 0.7 else W.BLUE)
            continue
        for i in range(n):
            g = math.tau * (i + 0.5 * (ring % 2)) / n
            o = np.array([math.cos(g), 0, math.sin(g)])
            t = np.cross(UP, o)
            for m in range(4):
                b = -1.0 + 0.55 * m
                up = UP * (110 + r * 0.92 * math.sin(b + 0.18 - 0.28 * open_)) + o * (r * math.cos(b) * (1 + 0.16 * open_ * m))
                for j in (-1, 0, 1):
                    p = d + up + t * 34 * j * (1.0 if m in (1, 2) else 0.7)
                    if fits(p, 455, 1165):
                        w.part = "leaf"
                        w.plate(p, W.unit(o * math.cos(b) + UP * math.sin(b)), UP * math.cos(b) - o * math.sin(b), (31, 10, 52), LEAF if j else W.BLUE)
    b = np.array([river(-690.0) - 10, FLOOR - 6, -690.0])                    # the boat, with room for you and one of them
    f = W.unit(np.array([1.0, 0, -0.16]))
    s = np.cross(UP, f)
    n = 13
    for i in range(n):
        t = 2 * (i + 0.5) / n - 1
        for j in range(-3, 4):
            a = j / 3 * 1.35
            wide = 92 * (1 - abs(t) ** 2.4) + 8
            p = b + f * 285 * t + s * wide * math.sin(a) - UP * (62 * math.cos(a) * (1 - 0.6 * t * t) - 46 * t * t - 20)
            if fits(p, 455, 1165):
                w.part = "boat"
                w.plate(p, s * math.sin(a) - UP * math.cos(a), f + UP * 0.32 * t, (39, 12, 41), WOLF if j % 3 else W.BLUE)
    beast(w, b + f * 66 - UP * 22, UP, W.unit(f * 0.8 - Z * 0.6), GOAT, 1.5, legs=62, neck=(26, 62), ears=20, nose=34, tail=((-14, 12), (-18, 30)), horns=LEAF, part="goat", head_turn=0.5)
    man(w, b - f * 150 - UP * 22, UP, W.unit(f - Z * 0.4), LEAF, 1.45, ((0.7, 0.5), (0.8, 0.0)), part="man")
    q = b - f * 96 - Z * 70                                                  # and a pole
    for m in range(13):
        p = q + UP * (-190 + 42 * m) + f * (3.0 * m)
        if fits(p, 455, 1165):
            w.part = "pole"
            w.plate(p, Z, UP + f * 0.07, (11, 11, 39), LEAF)
    for i in range(43):                                                      # the river, all lines that go the way it goes
        z = -1050 + 50 * i
        for j in range(-5, 6):
            x = river(z) + 62 * j + 9 * math.sin(z / 60 + j * 1.7)
            p = np.array([x, FLOOR - 54 + 7 * math.sin(z / 50 + j), z])
            if fits(p, 470, 1150) and (i + 2 * j) % 5:
                w.part = "river"
                w.plate(p, UP, np.array([90 / 330 * math.cos(z / 330 + 0.6), 0, 1.0]), (17, 9, 44), W.BLUE)
    for e in (-1, 1):                                                        # and the two banks
        for i in range(24):
            z = -1050 + 90 * i
            for m in range(5):
                x = river(z) + e * (372 + 74 * m)
                p = np.array([x, FLOOR + (0, 20, 26, 22, 12)[m] + 9 * math.sin(i * 1.3 + m), z])
                if fits(p, 470, 1160) and z > -760:
                    w.part = "bank"
                    w.plate(p, UP - X * e * (0.55 if m == 0 else 0.0), Z, (69, 13, 84), (WOLF if e < 0 else LEAF) if (i + m) % 3 else W.BLUE)
            if i % 2 == 0 and z > -900:                                      # reeds
                for r in range(4):
                    p = np.array([river(z) + e * (322 + 9 * r), FLOOR + 6 + 22 * (r % 3), z + 26 * (r - 1.5)])
                    if fits(p, 470, 1150):
                        w.part = "reed"
                        w.plate(p, Z, UP + X * 0.1 * (r - 1.5), (9, 10, 74 + 15 * (r % 3)), LEAF)
    for j in range(7):                                                       # seven times over, and what was in the boat each time
        z = -430.0 + 190 * j if j < 0 else -150.0 + 60 * j
        y = 470 + 52 * j
        for m in range(15):
            t = (m + 0.5) / 15
            g = math.pi * (0.24 + 0.52 * t)
            p = np.array([math.cos(g), math.sin(g), 0]) * (560 + 74 * j) + Z * -60
            dom = (GOAT, None, LEAF, GOAT, WOLF, None, GOAT)[j]
            if fits(p, 470, 1150) and (dom is not None or m % 2):
                w.part = "crossing"
                w.plate(p, W.unit(p), [-math.sin(g), math.cos(g), 0], (26 if dom is not None else 13, 11, (560 + 74 * j) * math.pi * 0.52 / 15 * 0.8), W.BLUE if dom is None else dom)
        g = math.pi * (0.24 + 0.52 * (1.03 if j % 2 == 0 else -0.03))        # which way it went
        p = np.array([math.cos(g), math.sin(g), 0]) * (560 + 74 * j) + Z * -60
        v = np.array([-math.sin(g), math.cos(g), 0]) * (1 if j % 2 == 0 else -1)
        for e in (-1, 1):
            q = p + np.array([math.cos(g), math.sin(g), 0]) * 15 * e - v * 12
            if fits(q, 470, 1160):
                w.part = "crossing"
                w.plate(q, Z, v - 1.0 * e * np.array([math.cos(g), math.sin(g), 0]), (12, 12, 44), (GOAT, W.BLUE, LEAF, GOAT, WOLF, W.BLUE, GOAT)[j])
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "wolf", "goat", "man", "cabbage", "boat", "pole", "leaf", "crossing", "bank", "reed", "river")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 80, -1172], [0, -20, 0], 118),
    "boat": eye([-60, -160, -1140], [0, -330, -560], 96),
    "wolf": eye([-300, -60, -1110], [-660, -240, -330], 88),
    "above": eye([0, 980, -640], [0, -100, 0], 108),
}
PARTS = {"nucleus": "Goodboys", "membrane": "Hehasgotthebottom", "cytoplasm": ("Boat", "even"), "sky": "Undercroft"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
