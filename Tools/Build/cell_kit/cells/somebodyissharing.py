"""He has counted them twice, and he has counted the holes.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "somebodyissharing"
SEED = 2823
NAME = "Somebody Is Going to Have to Share"
DESCRIPTION = "There are ten pigeons. There are nine holes. You need not look. You can sit out here with your back to it and a cup of tea, and you know that in one of those holes there are two pigeons. You can't say which hole. You can't say who. But it is as certain as anything is. It is a silly little thing to know, and you would be surprised at what it can do. There are two people in London with exactly the same number of hairs on their heads, and nobody has had to count them, because there are more people in London than there are hairs on anybody. There are two of them. They have never met. And you can always squash a letter so it is smaller, but you can't do it to every letter. It is all pigeons. In the end one there are two of them, and one is being very nice about it, and the other one snores."
SUBJECT = "The pigeonhole principle, ten pigeons in nine holes, Dirichlet's box principle, counting argument, two Londoners with the same number of hairs, dovecote, combinatorics"
ORIGIN = {
    "maker": "nine holes, and ten pigeons",
    "today": "he has not looked, and he knows",
    "needs": "somebody to be nice about it",
}
LOFT, BIRD, PAIR = W.TEAMS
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
HOLES = 9
R = 800.0


def hole(w, c, u, f, dom):
    """A round hole with a perch. f is the way it looks."""
    s = np.cross(u, f)
    for d, r, n in ((0, 158, 26), (-58, 150, 24), (-116, 142, 22), (-170, 130, 20)):
        for k in range(n):
            g = math.tau * (k + 0.5 * ((d // 58) % 2)) / n
            o = s * math.cos(g) + u * math.sin(g)
            p = c + f * d + o * r
            if fits(p, 450, 1168):
                w.part = "hole"
                w.plate(p, o, f, (math.tau * r / n * 0.92, 9 if d == 0 else 5, 40 if d == 0 else 52), W.BLUE if d == 0 and k % 2 else dom)
    for r, n in ((44, 7), (92, 15)):
        for k in range(n):
            g = math.tau * k / n
            o = s * math.cos(g) + u * math.sin(g)
            p = c - f * 200 + o * r
            if fits(p, 450, 1168):
                w.part = "back"
                w.plate(p, f, o, (math.tau * r / n * 0.9, 9, 44), W.BLUE)
    for m in range(4):
        w.part = "hole"
        w.plate(c - u * 128 + f * (30 + 27 * m), u, f, (19, 19, 25), dom)


def pigeon(w, c, u, f, dom, k, lean=0.0, asleep=False):
    """A pigeon, looking out."""
    s = np.cross(u, f)
    u2 = W.unit(u + s * lean)
    s = np.cross(u2, f)
    h = lambda x, y, z=0.0: c + (f * x + u2 * y + s * z) * k
    for q in W.fibonacci(58):                                                # a fat front
        a, b, z = q @ f, q @ u2, q @ s
        p = h(-34 + 74 * a, -30 + 62 * b, 60 * z)
        w.part = "bird"
        w.plate(p, W.unit(f * a / 74 + u2 * b / 62 + s * z / 60), u2, (29 * k, 12 * k, 29 * k), W.BLUE if abs(z) > 0.72 and a < 0.3 else dom)
    head = h(38, 66)
    T.limb(w, [h(6, 14), h(26, 44)], 32 * k, dom, 19 * k)
    for q in W.fibonacci(26):
        w.part = "head"
        w.plate(head + q * 34 * k, q, W.tangent_pair(q)[0], (21 * k, 10 * k, 21 * k), dom)
    for m in range(2):
        w.plate(head + (f * (42 + 17 * m) - u2 * (4 + 5 * m)) * k, u2, f, ((17 - 6 * m) * k, 12 * k, 18 * k), W.BLUE)
    for e in (-1, 1):
        w.plate(head + (f * 21 + s * 31 * e + u2 * 7) * k, f * 0.5 + s * e, f, ((5 if asleep else 14) * k, 13 * k, 15 * k), W.BLUE)
        for m in range(3):
            w.part = "bird"
            w.plate(h(-30 - 27 * m, -18 - 5 * m, 66 * e - 4 * m * e), s, f, ((44 - 8 * m) * k, 9 * k, 40 * k), dom if m % 2 == 0 else W.BLUE)
        for m in range(3):
            w.part = "bird"
            w.plate(h(20 + 14 * m, -98, (22 + 9 * (m - 1)) * e), u2, f, (8 * k, 10 * k, 17 * k), PAIR if dom != PAIR else BIRD)


def build(w):
    out = np.array([0.0, 0.0, -1.0])
    for i in range(HOLES):
        g = math.pi / 2 + math.tau * i / HOLES
        o = np.array([math.cos(g), math.sin(g), 0.0])
        c = o * R + out * 60
        u = W.unit(UP + 0.0 * o)
        both = i == 7                                                        # this one
        hole(w, c, u, out, PAIR if both else LOFT)
        if both:
            pigeon(w, c + np.array([-58, -20, -34.0]), u, W.unit(out + np.array([0.35, 0, 0])), BIRD, 0.98, 0.14)
            pigeon(w, c + np.array([62, -16, -10.0]), u, W.unit(out + np.array([-0.25, 0, 0])), PAIR, 0.98, -0.12, asleep=True)
        else:
            pigeon(w, c + out * 26 - u * 18, u, W.unit(out + 0.35 * np.array([math.sin(i * 2.1), 0.0, 0.0])), BIRD, 1.14)
        a = math.tau * (i + 0.5) / HOLES + math.pi / 2                       # what the loft is made of, between one and the next
        for m in range(-2, 3):
            for r in range(4):
                q = np.array([math.cos(a + 0.052 * m), math.sin(a + 0.052 * m), 0]) * (575 + 62 * r * 1.5) + out * 40
                if min(np.linalg.norm((q - np.array([math.cos(b), math.sin(b), 0]) * R)[:2]) for b in (math.pi / 2 + math.tau * j / HOLES for j in range(HOLES))) < 192:
                    continue
                if fits(q, 470, 1160):
                    w.part = "loft"
                    w.plate(q, out, [math.cos(a), math.sin(a), 0], (40, 6, 86), LOFT if (m + r) % 2 else W.BLUE)
    c = np.array([-30.0, -640.0, -640.0]) + np.array([0, 40.0, -70])         # him, with his back to it and a cup of tea
    man(w, c - UP * 30, UP, np.array([0.12, 0, -1.0]), PAIR, 1.45, ((0.6, 0.75), (0.5, -0.5)), part="keeper")
    f = W.unit(np.array([0.12, 0, -1.0]))
    s = np.cross(UP, f)
    p = c - UP * 30 + (f * 52 + UP * 190 - s * 44) * 1.45
    for k in range(9):
        g = math.tau * k / 9
        o = f * math.cos(g) + s * math.sin(g)
        w.part = "keeper"
        w.plate(p + o * 24, o, UP, (15, 11, 31), W.BLUE)
    for m in range(4):
        for i in (-1, 0, 1):
            w.part = "chair"
            w.plate(c - f * 74 + s * 46 * i + UP * (26 + 46 * m), f, UP, (42, 9, 43), LOFT if (m + i) % 2 else W.BLUE)
    rng = np.random.default_rng(10)
    for i in range(70):                                                      # feathers
        p = W.unit(rng.normal(size=3)) * rng.uniform(620, 1090)
        if p[2] < -500 or np.hypot(p[0], p[1]) < 480:
            continue
        n = W.unit(rng.normal(size=3))
        w.part = "feather"
        w.plate(p, n, W.tangent_pair(n)[0], (14, 9, 46), BIRD if i % 3 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "head", "bird", "keeper", "chair", "hole", "back", "loft", "feather")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 0, -1174], [0, 0, 0], 118),
    "pair": eye([330, 160, -980], [620, 380, -60], 80),
    "side": eye([-1000, 260, -520], [0, 0, 0], 108),
    "keeper": eye([200, -420, -1080], [-40, -430, -300], 100),
}
PARTS = {"nucleus": "Thegeneral", "membrane": "Itisallhers", "cytoplasm": ("Feather", "whorl"), "sky": "Letter"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
