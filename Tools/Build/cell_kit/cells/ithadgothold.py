"""He had been staring at it for years, and then he nodded off.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "ithadgothold"
SEED = 2838
NAME = "It Had Got Hold of Its Own Tail"
DESCRIPTION = "There were six of them, and six of the little ones, and he could not get them to go. He knew what was in it. He had tried them in a line, and there were always some hands left over with nobody to hold. He was sitting by the fire and he ought to have been writing his book. He turned his chair round and shut his eyes, and there they all were, jumping about. They got into rows. The rows were twisting and turning like snakes. And then one of the snakes had got hold of its own tail, and it went round and round in front of him, and he said that it seemed to be laughing at him. He woke up as if somebody had struck a match. It is a ring. It goes round. Nearly everything that smells nice has got one in it, and mothballs, and aspirin. He told them all about it at a party twenty-five years later. Let us learn to dream, gentlemen, he said. But do check it in the morning."
SUBJECT = "Kekule's dream of the benzene ring, August Kekule, ouroboros snake biting its own tail, six carbon atoms and six hydrogen atoms, alternating double bonds, aromatic hexagon"
ORIGIN = {
    "maker": "a man who ought to have been writing his book",
    "today": "he has just nodded off, and it has got hold of its own tail",
    "needs": "somebody to check it in the morning",
}
SNAKE, HAND, CHAIR = W.TEAMS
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
IN = W.unit(np.array([0.10, 0.16, -1.0]))
A = W.unit(np.cross(IN, UP))
B = np.cross(A, IN)


def ring(t):
    """Six sides, with the corners rounded off. t goes once round, from the mouth."""
    g = math.tau * t + math.radians(62)
    six = math.cos(math.pi / 6) / math.cos((g + math.pi / 6) % (math.pi / 3) - math.pi / 6)
    r = 800 * (0.34 + 0.66 * six)
    return A * r * math.cos(g) + B * r * math.sin(g) + IN * 26 * math.sin(12 * math.pi * t)


def build(w):
    n = 150
    for i in range(n):                                                       # all the way round, and in at its own mouth
        t = 0.045 + 0.945 * i / (n - 1)
        c, d = ring(t), W.unit(ring(t + 0.004) - ring(t - 0.004))
        r = 104 * min(1.0, 0.52 + 3.2 * (t - 0.045)) * min(1.0, 0.13 + 1.9 * (1 - t) ** 0.8)
        a = W.unit(np.cross(d, IN))
        b = np.cross(a, d)
        m = max(5, int(math.tau * r / 40))
        for j in range(m):
            g = math.tau * (j + 0.5 * (i % 2)) / m
            o = a * math.cos(g) + b * math.sin(g)
            belly = (o @ a) * (1 if a @ c < 0 else -1) > 0.72
            mark = (i // 4 + round(3 * math.cos(g))) % 5 == 0
            if fits(c + o * r, 455, 1165):
                w.part = "snake"
                w.plate(c + o * r, o + d * 0.22, d, (math.tau * r / m * 1.0, 6.5, 31), W.BLUE if belly or mark else SNAKE)
    c, d = ring(0.012), W.unit(ring(0.0) - ring(0.03))                       # the head of it
    a = W.unit(np.cross(d, IN))
    b = np.cross(a, d)
    a = a * (1 if a @ c > 0 else -1)
    for jaw, tilt in ((1, 0.34), (-1, -0.42)):
        f = W.unit(d + a * tilt)
        u = W.unit(np.cross(b, f)) * (1 if np.cross(b, f) @ a > 0 else -1)
        for x in range(6):
            for z in range(-2, 3):
                wide = 34 * (1.0 - 0.09 * x)
                p = c - d * 70 + f * 37 * x + b * wide * z + u * (jaw * (58 - 5 * x) - jaw * 7 * z * z)
                if fits(p, 455, 1168):
                    w.part = "head"
                    w.plate(p, u * jaw + b * 0.22 * z, f, (wide * 0.95, 14, 36), SNAKE if (x + z) % 4 else W.BLUE)
        for z in (-1, 1):
            w.part = "tooth"
            w.plate(c - d * 70 + f * 182 + b * 34 * z + u * jaw * 14, b, u, (11, 11, 40), W.BLUE)
    for z in (-1, 1):
        for q in W.fibonacci(10):
            w.part = "head"
            w.plate(c - d * 6 + a * 84 + b * 62 * z + q * 23, q, W.tangent_pair(q)[0], (22, 10, 22), CHAIR if (q @ (d * 0.3 + b * z)) < 0.6 else W.BLUE)
    for k in range(6):                                                       # and what it is really: six of them, holding hands
        t = (k * 60 - 62 + 30) / 360 % 1
        g = math.radians(60 * k + 30)
        o = A * math.cos(g) + B * math.sin(g)
        p = o * 985 + IN * 60
        for q in W.fibonacci(26):                                            # the little ones, one each
            w.part = "hand"
            w.plate(p + q * 47, q, W.tangent_pair(q)[0], (28, 11, 28), HAND if q @ IN < 0.55 else W.BLUE)
        for q in W.fibonacci(52):
            x = o * 560 + IN * 170 + q * 66
            if fits(x, 455, 1165):
                w.part = "hand"
                w.plate(x, q, W.tangent_pair(q)[0], (31, 11, 31), CHAIR if q @ IN < 0.62 else W.BLUE)
        v = A * math.cos(g + math.pi / 3) + B * math.sin(g + math.pi / 3)
        for e in ((-1, 1) if k % 2 else (0,)):                               # every other one holds on with both
            for m in range(6):
                s = 0.17 + 0.66 * (m + 0.5) / 6
                x = (o * (1 - s) + v * s) * 560 + IN * (170 + 24 * e)
                x = x + W.unit(o + v) * 24 * e * 0.4
                if fits(x, 455, 1165):
                    w.part = "bond"
                    w.plate(x, IN, v - o, (17, 13, 57), HAND if m % 3 else W.BLUE)
    c = np.array([-120.0, -890.0, -560.0])                                   # him, in his chair, with his feet to the fire
    f = W.unit(np.array([0.9, 0, -0.45]))
    s = np.cross(UP, f)
    h = lambda x, y, z=0.0: c + (f * x + UP * y + s * z) * 1.45
    for x in range(-1, 2):
        for z in (-1, 0, 1):
            w.part = "chair"
            w.plate(h(38 * x, 40, 38 * z), UP, f, (52, 26, 52), CHAIR)
            w.plate(h(-62 - 5 * (x + 1), 82 + 38 * (x + 1), 38 * z), f, UP - f * 0.14, (52, 24, 52), CHAIR if z or x else W.BLUE)
        for e in (-1, 1):
            w.plate(h(38 * x, 72, 62 * e), s, f, (46, 26, 52), CHAIR if x < 1 else W.BLUE)
    w.part = "man"
    T.limb(w, [h(-26, 66), h(-34, 100), h(-34, 134)], 34, HAND, 28)
    for q in W.fibonacci(22):
        w.plate(h(-20, 164, 12) + q * 40, q, W.tangent_pair(q)[0], (28, 12, 28), W.BLUE if q @ (f * 0.8 - UP * 0.5) > 0.1 else HAND)
    for e in (-1, 1):
        T.limb(w, [h(-10, 66, 14 * e), h(46, 70, 15 * e), h(64, 34, 16 * e), h(76, 10, 16 * e)], 17, W.BLUE, 27)
        T.limb(w, [h(-28, 124, 36 * e), h(-2, 96, 42 * e), h(22, 82, 20 * e)], 14, HAND, 26)
    for i in range(26):                                                      # the fire
        g = i * W.GOLDEN
        r = 15 * math.sqrt(i) * 0.9
        p = h(158, 14) + f * r * math.cos(g) * 0.6 + s * r * math.sin(g) + UP * (92 - 1.05 * r) * ((i * 0.7549) % 1 + 0.2)
        if fits(p, 455, 1168):
            w.part = "fire"
            w.plate(p, f, UP + s * 0.3 * math.sin(g), (17, 10, 46), CHAIR if i % 3 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "head", "tooth", "snake", "man", "chair", "hand", "bond", "fire")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 80, -1172], [0, 0, 0], 118),
    "head": eye([360, 560, -1000], [420, 640, 0], 90),
    "chair": eye([-120, -620, -1040], [-60, -760, -500], 96),
    "side": eye([-1060, 300, -420], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Swordinstone", "membrane": "Tendrils", "cytoplasm": ("Spark", "even"), "sky": "Nearlycalm"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
