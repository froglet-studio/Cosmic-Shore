"""There is a poodle, and a parrot, and a tortoise, and everybody has been asked.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "everybodyvoted"
SEED = 2887
NAME = "They All Won and Nobody Is Happy"
DESCRIPTION = "There are three of them, and they are going to get a pet, and it is all going to be quite fair. The first one says, a dog is best, and then a cat, and then a fish. And the second one says, a cat is best, and then a fish, and then a dog. And the last one says, it is a fish, and then a dog, and a cat is only better than nothing. So they vote. Is it a dog or a cat? It is a dog, two of them like it better. Well, is it a cat or a fish? It is a cat, by two to one. So then it is a dog. But somebody says, what about a dog or a fish? And two of them would sooner have a fish. So the fish is better than the dog, and the dog is better than the cat, and the cat is better than the fish, and round it goes. They did it again. They did it on bits of paper. A Frenchman found it, and he was a marquis, and it did not do him any good. And then a man in America proved that it is not only pets. There is not any way of doing it, he said, that is fair every time. They gave him a prize. I do not know who voted. It is still the best thing that anybody has thought of. They got a hamster."
SUBJECT = "Condorcet paradox, Arrow's impossibility theorem, majority voting cycle, ranked preferences, ballot box, Marquis de Condorcet, Kenneth Arrow 1951"
ORIGIN = {
    "maker": "three people, and they want to be fair",
    "today": "somebody has said, what about a dog or a fish",
    "needs": "a hamster",
}
DOG, CAT, FISH = W.TEAMS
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

R = 770.0


def ball(w, c, r, dom, part, n=30, squash=(1.0, 1, 1), every=0):
    for i, q in enumerate(W.fibonacci(n)):
        s = np.array(squash)
        size = r * math.sqrt(4 * math.pi / n) * 0.9
        p = c + q * r * s
        if fits(p, 425, 1172):
            w.part = part
            w.plate(p, q / s, W.tangent_pair(W.unit(q / s))[0], (size, 13, size), dom if not every or i % every else W.BLUE)


def arrow(w, g0, g1, dom):
    """A great arrow, going round. The one it points at is not as good."""
    n = 17
    for i in range(n):
        g = g0 + (g1 - g0) * (i + 0.5) / n
        o = np.array([math.cos(g), math.sin(g), 0])
        t = np.array([-math.sin(g), math.cos(g), 0]) * np.sign(g1 - g0)
        for x in (-1, 0, 1):
            w.part = "arrow"
            w.plate(o * (R + 37 * x) + Z * -40, Z, t, (34, 34, abs(g1 - g0) * R / n * 0.9), dom if x else W.BLUE)
    o = np.array([math.cos(g1), math.sin(g1), 0])
    t = np.array([-math.sin(g1), math.cos(g1), 0]) * np.sign(g1 - g0)
    for m in range(5):
        half = 118 - 25 * m
        for x in (-1, 1):
            w.part = "arrow"
            w.plate(o * (R + half * 0.5 * x) + t * (14 + 29 * m) + Z * -40, Z, t, (half * 0.94, 34, 27), dom)


def build(w):
    at = [math.pi / 2, math.pi / 2 - math.tau / 3, math.pi / 2 + math.tau / 3]
    pos = [np.array([math.cos(g), math.sin(g), 0]) * R + Z * -60 for g in at]
    half = 0.44
    for k, dom in enumerate((DOG, CAT, FISH)):                               # the dog is better than the cat, and the cat is better than the fish, and round it goes
        arrow(w, at[k] - half, at[k] - math.tau / 3 + half + 0.15, dom)
    c = pos[0] - UP * 96                                                     # a dog
    beast(w, c, UP, X * 0.9 - Z * 0.4, DOG, 1.75, legs=52, neck=(34, 44), ears=30, nose=40, tail=((-22, 26), (-20, 34)), part="dog", head_turn=0.5)
    c = pos[1] - UP * 90                                                     # a cat, sitting down
    f = W.unit(np.array([-0.45, 0, -1.0]))
    s = np.cross(UP, f)
    ball(w, c + UP * 62, 84, CAT, "cat", 44, (0.82, 1.15, 0.82), 4)
    ball(w, c + UP * 192 + f * 14, 62, CAT, "cat", 34, (1.1, 0.92, 1), 5)
    for e in (-1, 1):
        for m in range(3):
            w.part = "ear"
            w.plate(c + UP * (250 + 19 * m) + s * e * (40 + 5 * m) + f * 10, f, UP + s * e * 0.2, (40 - 12 * m, 14, 20), CAT)
            w.plate(c + UP * (186 - 11 * m) + s * e * (92 + 4 * abs(m - 1)) + f * 60, f, s * e + UP * 0.2 * (1 - m), (7, 7, 58), W.BLUE)
        w.plate(c + UP * 206 + s * e * 24 + f * 76, f, UP, (17, 11, 26), W.BLUE)
        for m in range(3):
            w.part = "cat"
            w.plate(c + UP * (-14 + 27 * m) + s * e * 34 + f * 74, f, UP, (28, 28, 25), CAT if m else W.BLUE)
    for m in range(12):
        a = 0.30 * m
        w.part = "tail"
        w.plate(c + UP * (-26 + 13 * (1 - math.cos(a)) * 2) + s * (74 + 74 * math.sin(a * 0.8)) - f * (40 - 20 * m), UP, s * math.cos(a) + f, (23, 21, 27), CAT if m % 3 else W.BLUE)
    c = pos[2] + UP * 20                                                     # and a fish, in a bowl
    f = W.unit(np.array([0.9, 0.05, -0.55]))
    s = np.cross(UP, f)
    for i, q in enumerate(W.fibonacci(70)):
        p = c + f * q[0] * 118 + UP * q[1] * 62 + s * q[2] * 40
        w.part = "fish"
        w.plate(p, f * q[0] * 0.5 + UP * q[1] + s * q[2] * 1.5, f, (24, 12, 32), FISH if (int((q[0] + 1) * 5)) % 2 else W.BLUE)
    for e in (-1, 1):
        for m in range(4):
            w.part = "fish"
            w.plate(c - f * (124 + 25 * m) + UP * e * (16 + 21 * m), s, -f + UP * e * 0.8, (22 + 7 * m, 10, 27), FISH)
        w.plate(c + UP * e * 74 - f * 10, s, UP * e - f * 0.6, (58, 10, 38), FISH)
        w.plate(c + f * 84 + UP * 16 + s * e * 36, s, UP, (19, 10, 19), DOG)
    for r, y in ((150, -104), (186, -44), (196, 16), (186, 76), (160, 122)):
        k = 26
        for i in range(k):
            g = math.tau * i / k
            o = np.array([math.cos(g), 0, math.sin(g)])
            if fits(c + o * r + UP * y, 425, 1172) and (y in (-104, 122) or i % 2 == 0):
                w.part = "bowl"
                w.plate(c + o * r + UP * y, o, np.cross(UP, o), (13, 9, math.tau * r / k * 0.92), W.BLUE if y != 122 else FISH)
    low = -860.0                                                             # the box
    c = np.array([0.0, low + 100, -420.0])
    for d, a, b in ((Z, X, UP), (X, Z, UP), (UP, X, Z)):
        for e in (-1, 1):
            for i in range(-2, 3):
                for j in range(-2, 3):
                    if d is UP and e > 0 and j == 0 and abs(i) < 2:
                        continue                                             # where you put it in
                    p = c + d * e * 112 + a * 44 * i + b * 44 * j
                    if fits(p, 440, 1172):
                        w.part = "box"
                        rim = abs(i) == 2 or abs(j) == 2
                        w.plate(p, d, a, (41, 15, 41), (DOG if e > 0 else CAT) if rim and (i + j) % 2 else W.BLUE)
    for i in range(110):                                                     # they did it on bits of paper
        t = ((i * 0.7549) % 1)
        g = i * W.GOLDEN
        p = c + UP * (130 + 330 * t ** 0.8) + np.array([math.cos(g), 0, math.sin(g) * 0.7]) * (14 + 520 * t * ((i * 0.5698) % 1) ** 0.5) - Z * 170 * t
        if fits(p, 440, 1165):
            v = np.array([math.sin(3 * i), 0.7, math.cos(2 * i)])
            w.part = "paper"
            w.plate(p, v, W.tangent_pair(W.unit(v))[0], (25, 8, 36), (DOG, CAT, FISH)[i % 3] if i % 2 else W.BLUE)
    for i, (x, z, dom) in enumerate(((-420.0, -560.0, DOG), (430.0, -560.0, CAT), (0.0, -760.0, FISH))):
        man(w, np.array([x, low + 20 - 20 * (i == 2), z]), UP, np.array([-x, 0, 160.0 if i < 2 else 500.0]), dom, 1.5 if i < 2 else 0.9, ((0.2, 1.2), (0.5, -0.1)), part="man")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "dog", "cat", "ear", "tail", "fish", "man", "arrow", "bowl", "box", "paper")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 0, -1175], [0, -10, 0], 122),
    "dog": eye([-360, 760, -900], [0, 720, -40], 92),
    "box": eye([-300, -480, -1060], [0, -720, -420], 92),
    "fish": eye([-900, -60, -760], [-560, -340, 0], 96),
}
PARTS = {"nucleus": "Shewonitatthefair", "membrane": "Birdcages", "cytoplasm": ("Confetti", "even"), "sky": "Pulledrightback"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
