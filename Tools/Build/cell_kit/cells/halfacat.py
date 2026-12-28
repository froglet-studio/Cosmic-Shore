"""There is nobody there, and they are looking at you anyway.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "halfacat"
SEED = 2891
NAME = "It Was Only Half a Cat"
DESCRIPTION = "He was driving home from the pub, in the fog, along the top of a hill, and there is a very big drop on one side. And he could not see the road. He could not see his own bonnet. And there in front of him were two little green lights. It was a cat, on a fence, and it was looking at him. So he knew where the fence was, and he did not go over it. And he went home and he thought, there ought to be one of those every few yards. So he made them. It is two bits of glass, in a rubber shoe, in an iron box, and it lives in the middle of the road. It has not got a light in. It is only giving you your own one back. And when a lorry goes over it then it blinks. It goes down in the shoe, and there is a bit of rain kept at the bottom, and the rubber wipes its eyes for it. Nobody ever has to go round and clean them. He got very rich, and he had four televisions, and he took the carpets up. And they asked a boy, what if the cat had been going the other way. And he said, then he would have invented the pencil sharpener."
SUBJECT = "Cat's eye road stud, Catseye, Percy Shaw 1934, retroreflective glass beads, self-wiping rubber housing"
ORIGIN = {
    "maker": "a cat on a fence, and a man who was looking where he was going",
    "today": "there is a lorry coming, and it is just going to blink",
    "needs": "somebody else's headlamps",
}
IRON, ROAD, EYES = W.TEAMS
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


def eyeball(w, c, r, look):
    """One bit of glass. There is a mirror at the back of it, and that is the whole of it."""
    look = W.unit(look)
    e1, e2 = W.tangent_pair(look)
    for k, a in enumerate((0.16, 0.42, 0.68, 0.94, 1.20)):
        n = max(5, round(math.tau * math.sin(a) * r / 44))
        for i in range(n):
            g = math.tau * i / n
            o = e1 * math.cos(g) + e2 * math.sin(g)
            q = look * math.cos(a) + o * math.sin(a)
            if fits(c + q * r, 425, 1172):
                w.part = "eye"
                w.plate(c + q * r, q, np.cross(look, o), (r * 0.235, 14, math.tau * math.sin(a) * r / n * 0.9), EYES)
    for m in range(13):                                                      # and it comes back out the way that it went in
        for i in range(6 + m // 2):
            g = math.tau * i / (6 + m // 2) + 0.3 * m
            p = c + look * (r + 50 + 46 * m) + (e1 * math.cos(g) + e2 * math.sin(g)) * (r * 0.55 + 13 * m)
            if fits(p, 440, 1165):
                w.part = "beam"
                w.plate(p, e1 * math.cos(g) + e2 * math.sin(g), look, (9, 9, 34), EYES if (i + m) % 2 else W.BLUE)


def build(w):
    c = np.array([0.0, -40.0, 150.0])                                        # the shoe. It is a rubber one, in an iron box
    for e in (-1, 1):
        eyeball(w, c + X * e * 670 + UP * 30 - Z * 170, 222.0, np.array([e * 0.10, 0.12, -1.0]))
        for r, dom, z in ((262, IRON, -70), (322, W.BLUE, -20), (382, W.BLUE, 40), (440, IRON, 110)):
            n = round(math.tau * r / 60)
            for i in range(n):
                g = math.tau * i / n
                o = np.array([math.cos(g), math.sin(g), 0])
                p = c + X * e * 670 + UP * 30 + o * r + Z * z
                if fits(p, 485, 1165) and p[0] * e > 60:
                    w.part = "rubber"
                    w.plate(p, o * 0.8 - Z, np.cross(Z, o), (56, 17, math.tau * r / n * 0.93), dom)
        for m in range(4):                                                   # it wipes them for you
            for j in range(-4, 5):
                g = math.pi / 2 + j * 0.2
                o = np.array([math.cos(g), math.sin(g), 0])
                p = c + X * e * 670 + UP * 30 + o * (250 + 4 * m) + Z * (-150 - 30 * m)
                if fits(p, 440, 1165):
                    w.part = "lid"
                    w.plate(p, o, np.cross(Z, o), (27, 15, 46), IRON if m == 3 else W.BLUE)
    for s, half in ((-1, 1.0), (1, 0.8)):
        for i in range(-13, 14):
            for j in range(4):
                p = np.array([72.0 * i * half, -470.0 - 62 * j if s < 0 else 520.0 + 52 * j, 40.0 + 40 * j])
                if fits(p, 480, 1165):
                    w.part = "box"
                    w.plate(p, UP * s - Z * 0.8, X, (57, 17, 68 * half), IRON if j == 3 or abs(i) % 6 == 0 else W.BLUE)
    for i in range(9):                                                       # a fence, along the top, with a very big drop behind it
        x = -330 + 82.0 * i
        for y in range(5):
            p = np.array([x, 745.0 + 34 * y, -250.0])
            if fits(p, 440, 1172):
                w.part = "fence"
                w.plate(p, Z, UP, (30, 18, 31), W.BLUE if y < 4 else IRON)
    c = np.array([-20.0, 900.0, -250.0])                                     # and it was looking at him
    f = W.unit(np.array([0.15, 0, -1.0]))
    s = np.cross(UP, f)
    for i, q in enumerate(W.fibonacci(40)):
        w.part = "cat"
        w.plate(c + UP * 52 + q * np.array([46.0, 62, 46]), q, W.tangent_pair(q)[0], (31, 12, 31), ROAD)
    for i, q in enumerate(W.fibonacci(32)):
        w.part = "cat"
        w.plate(c + UP * 142 + f * 20 + q * np.array([42.0, 35, 38]), q, W.tangent_pair(q)[0], (25, 10, 25), ROAD)
    for e in (-1, 1):
        for m in range(2):
            w.part = "cat"
            w.plate(c + UP * (182 + 17 * m) + s * e * 28 + f * 20, f, UP, (25 - 11 * m, 10, 17), ROAD)
        w.part = "cat eye"
        w.plate(c + UP * 148 + s * e * 18 + f * 66, f, UP, (20, 9, 20), EYES)
    for m in range(9):
        w.part = "cat"
        w.plate(c + s * (54 + 9 * math.sin(m * 0.7)) + UP * (30 - 26 * m) + f * (4 * m - 60), f, UP, (17, 15, 23), ROAD if m % 3 else W.BLUE)
    def way(t):                                                              # the road, going off over the hill, and there is one every few yards
        g = math.pi * (0.06 + 0.88 * t)
        return np.array([240 * math.sin(3.4 * t - 0.4), -880.0 + 90 * math.sin(2.4 * t), -560.0 + 1150 * t])
    for i in range(40):
        t = (i + 0.5) / 40
        p, d = way(t), W.unit(way(t + 0.01) - way(t))
        side = W.unit(np.cross(UP, d))
        for j in range(-4, 5):
            q = p + side * 64 * j
            if fits(q, 440, 1168):
                w.part = "road"
                w.plate(q, UP, d, (60, 12, 27), ROAD if abs(j) == 4 else W.BLUE)
        if i % 3 == 0 and fits(p + UP * 26, 440, 1168):
            w.part = "stud"
            w.plate(p + UP * 24, UP, side, (30, 24, 50), IRON)
            for e in (-1, 1):
                w.plate(p + UP * 26 - d * 23 + side * 13 * e, d, UP, (15, 11, 15), EYES)
    t = 0.17                                                                 # a lorry
    p, d = way(t), W.unit(way(t + 0.01) - way(t))
    side = W.unit(np.cross(UP, d))
    q = p - side * 145 + UP * 70
    for x in range(-2, 3):
        for y in range(4):
            for z in range(7):
                if abs(x) == 2 or y in (0, 3) or z in (0, 6):
                    v = q + side * 34 * x + UP * 40 * y + d * 42 * z
                    n = side * x if abs(x) == 2 else UP * (1 if y == 3 else -1) if y in (0, 3) else d * (z - 3)
                    if fits(v, 440, 1170):
                        w.part = "lorry"
                        w.plate(v, n, d if abs(n @ d) < 0.5 else side, (37 if abs(n @ UP) < 0.5 else 31, 13, 39 if abs(n @ d) < 0.5 else 31), ROAD if z < 2 or y == 3 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "cat eye", "cat", "eye", "lorry", "stud", "lid", "rubber", "fence", "box", "road", "beam")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1175], [0, -20, 0], 122),
    "cat": eye([240, 840, -760], [-20, 960, -250], 88),
    "eye": eye([-300, 120, -960], [-680, 0, 0], 96),
    "road": eye([260, -560, -960], [0, -880, -300], 96),
}
PARTS = {"nucleus": "Donotlook", "membrane": "Thereismoreofhim", "cytoplasm": ("Castaway", "streams"), "sky": "Catwatch"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
