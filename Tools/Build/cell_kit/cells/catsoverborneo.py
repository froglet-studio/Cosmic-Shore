"""It has got a parachute on, and it did not want one.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "catsoverborneo"
SEED = 2937
NAME = "They Sent Down Some Cats"
DESCRIPTION = "There was a place where everybody was poorly, because of the mosquitoes. So they sprayed all the houses. And then nobody was poorly, but the roofs fell in, because the spray had got the wasps, and it was the wasps that ate the caterpillars that ate the roofs. And the lizards ate the flies, and the cats ate the lizards, and then there were no cats. And then there were rats. So somebody had to ring up the air force. And the air force went over, and it let out some cats, in baskets, with a parachute each. Nobody wrote down how many. They came down very slowly, all looking."
SUBJECT = "Operation Cat Drop, Borneo 1960: after DDT spraying against malaria killed the cats, the Royal Air Force dropped cats by parachute in baskets over longhouses to deal with the rats"
ORIGIN = {
    "maker": "the air force, on a Thursday, with a list",
    "today": "they have all been let out at once, and there is no wind",
    "needs": "somebody to be underneath, and to open the basket",
}
SILK, CATS, ROOFS = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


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


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def canopy(w, c, r, deep, gores, doms, part, vent=0.12, size=52.0):
    """A parachute, from the top. Each strip of it is blown out a bit in the middle."""
    out = []
    for i in range(gores):
        g = math.tau * (i + 0.5) / gores
        o, t = np.array([math.cos(g), 0, math.sin(g)]), np.array([-math.sin(g), 0, math.cos(g)])
        m = max(2, int(1.5 * r / size))
        for j in range(m):
            f = vent + (1 - vent) * (j + 0.5) / m
            a = f * 1.45
            wide = math.tau * r * math.sin(a) / gores
            n = max(1, round(wide / size))
            for e in range(n):
                s = (e + 0.5) / n - 0.5
                puff = 1 + 0.07 * math.cos(math.pi * s) if n > 1 else 1.05
                p = c + o * r * math.sin(a) * puff + t * s * wide + UP * deep * math.cos(a) * puff
                if fits(p, 455, 1160):
                    w.part = part
                    w.plate(p, o * math.sin(a) * deep / r + UP * math.cos(a) + t * s * 0.8, o * math.cos(a) - UP * math.sin(a) * deep / r, (wide / n * 0.9, 12, 1.45 * r * (1 - vent) / m * 0.9 * (deep / r if a > 0.9 else 1)), doms[i % len(doms)] if j < m - 1 else W.BLUE)
        out.append(c + o * r * math.sin(1.45) + UP * deep * math.cos(1.45))
    return out


def cat(w, c, f, k, dom, part="cat"):
    """The top of a cat. The rest of it is in the basket."""
    s = np.cross(UP, f)
    for q in W.fibonacci(44):
        w.part = part
        w.plate(c + (f * (q @ Z) * 44 + UP * (q @ UP) * 40 + s * (q @ X) * 50) * k, f * (q @ Z) + UP * (q @ UP) + s * (q @ X), W.tangent_pair(f * (q @ Z) + UP * (q @ UP) + s * (q @ X))[0], (21 * k, 10, 21 * k), dom)
    for e in (-1, 1):
        for m in range(3):
            w.part = "ear"
            w.plate(c + (UP * (44 + 15 * m) + s * e * (30 + 3 * m)) * k, f, UP, ((32 - 10 * m) * k, 12, 14 * k), dom)
        w.part = "eye"
        w.plate(c + (f * 52 + UP * 8 + s * e * 19) * k, f, UP, (17 * k, 11, 22 * k), W.BLUE)
        for m in range(2):
            w.part = "paw"
            w.plate(c + (f * (50 - 4 * m) - UP * (38 + 9 * m) + s * e * 34) * k, f, UP, (18 * k, 13, 15 * k), dom)


def basket(w, c, r, h, dom, part="basket"):
    n = max(8, round(math.tau * r / 40))
    for m in range(max(2, round(h / 34))):
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = np.array([math.cos(g), 0, math.sin(g)])
            p = c + o * (r + 4 * ((i + m) % 2)) - UP * (20 + 34 * m)
            if fits(p, 455, 1160):
                w.part = part
                w.plate(p, o, UP, (math.tau * r / n * 0.88, 13, 30), dom)


def build(w):
    big = np.array([0.0, 540.0, 0.0])                                        # the big one, and it has got the middle of the world for a cat
    ends = canopy(w, big, 800, 520, 16, (SILK, SILK, ROOFS), "canopy", size=58)
    for i, a in enumerate(ends):
        g = math.tau * (i + 0.5) / 16
        o = np.array([math.cos(g), 0, math.sin(g)])
        b = o * 520 - UP * 330
        if i % 2 == 0:
            T.limb(w, [a - UP * 20, (a + b) / 2 + o * 25, b], 9, W.BLUE, 62)
    for m in range(4):
        n = 44
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = np.array([math.cos(g), 0, math.sin(g)])
            w.part = "big basket"
            w.plate(o * (505 - 22 * m + 7 * ((i + m) % 2)) - UP * (350 + 50 * m), o + UP * -0.4, UP, (62 - 3 * m, 18, 44), ROOFS)
    for e in (-1, 1):                                                        # and it has got ears, look
        for m in range(6):
            for j in range(-2, 3):
                half = 118 * (1 - m / 6.3)
                if abs(j) * 46 <= half:
                    p = np.array([e * (250 + 10 * m) + j * 46.0, 385 + 41.0 * m + -0.5 * abs(j) * 10, -40.0])
                    if fits(p, 445, 1100):
                        w.part = "big ear"
                        w.plate(p, -Z + X * e * 0.2, UP, (43, 20, 38), CATS)
        for j in range(3):                                                   # whiskers
            for m in range(6):
                p = np.array([e * (210 + 52.0 * m), -110 - 44.0 * (j - 1) + e * 0 + (1 - j) * 9 * m, -405.0 + 14 * m])
                if fits(p, 440, 1100):
                    w.part = "whisker"
                    w.plate(p, -Z, X + UP * e * (1 - j) * 0.17, (11, 10, 47), W.BLUE)
        for m in range(4):                                                   # two paws on the edge
            for j in range(-1, 2):
                w.part = "big paw"
                w.plate(np.array([e * 190 + 40.0 * j, -335 - 42.0 * m, -530.0 + 6 * m - 14 * (1 - abs(j))]), -Z + X * 0.25 * j, UP, (38, 22, 38), CATS)
    little = ((-790, 330, -470, 150), (800, 180, -430, 165), (-880, -120, 180, 140), (860, -60, 330, 150), (-420, 40, 850, 160), (430, 150, 820, 150), (-560, -130, -760, 130), (590, -200, -720, 140))
    for k, (x, y, z, r) in enumerate(little):
        c = np.array([x, y + 60.0, z])
        f = W.unit(np.array([-x * 0.4, 0, -900.0]))
        doms = (SILK,) if k % 2 else (SILK, CATS)
        ends = canopy(w, c, r, r * 0.86, 10, doms, "small canopy", size=44)
        d = c - UP * 265
        for i, a in enumerate(ends):
            if i % 2 == 0:
                g = math.tau * (i + 0.5) / 10
                T.limb(w, [a - UP * 10, d + np.array([math.cos(g), 0, math.sin(g)]) * 62], 6, W.BLUE, 52)
        basket(w, d, 64, 90, ROOFS)
        if fits(d + UP * 40, 480, 1110):
            cat(w, d + UP * 34, f, 1.05, CATS)
    for k, (x, z, turn, n) in enumerate(((-430, -560, 0.25, 9), (420, -600, -0.3, 9), (0, 480, 0.05, 12), (-700, 120, 1.3, 7), (700, 60, 1.75, 7))):
        a = np.array([math.cos(turn), 0, math.sin(turn)])                    # long houses, on legs, and you can see where the roof went
        b = np.cross(UP, a)
        y = -800.0
        for i in range(n):
            q = np.array([x, y, z]) + a * 60 * (i - (n - 1) / 2)
            for e in (-1, 1):
                for m in range(3):
                    p = q + b * e * (28 + 46 * m) + UP * (175 - 38 * m)
                    if fits(p, 455, 1165) and not (i in (2, 3) and m == 0 and e > 0):
                        w.part = "roof"
                        w.plate(p, UP + b * e * 0.82, a, (56, 15, 55), ROOFS)
                p = q + b * e * 92 + UP * 48
                if fits(p, 455, 1165):
                    w.part = "wall"
                    w.plate(p, b * e, a, (50, 15, 54), CATS if i % 3 else W.BLUE)
            for m in (-1, 0, 1):
                p = q + b * m * 62 + UP * 14
                if fits(p, 455, 1165):
                    w.part = "deck"
                    w.plate(p, UP, a, (58, 14, 56), CATS)
    for i, (x, z) in enumerate(((-120, -760), (40, -800), (170, -740), (-560, -300), (560, -260))):
        c = np.array([x, -745.0, z])                                         # and that is what they have come about
        f = W.unit(np.array([1.0 if i % 2 else -1.0, 0, -0.3]))
        T.limb(w, [c - f * 55, c, c + f * 45], 30, SILK, 24)
        T.limb(w, [c - f * 60, c - f * 110 + UP * 14, c - f * 150 - UP * 4], 7, SILK, 26)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "ear", "paw", "cat", "big ear", "big paw", "whisker", "big basket", "basket", "canopy", "small canopy", "roof", "wall", "deck")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, -40, -1170], [0, 60, 0], 118),
    "cat": eye([-440, -250, -1070], [-570, -300, -740], 84),
    "under": eye([420, -560, -900], [-60, 420, 0], 104),
    "roofs": eye([-880, -360, -560], [260, -720, 240], 100),
}
PARTS = {"nucleus": "Goldfishbowl", "membrane": "Nobodysawathing", "cytoplasm": ("Paw", "even"), "sky": "Comingdown"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Acacia", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 3), ("Beetle", "Time", 3), ("Moth", "Space", 3), ("Gecko", "Time", 3))]
HIVES = []
