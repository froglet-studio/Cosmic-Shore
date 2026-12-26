"""One of them always does, and one of them never does, and they have only given you one go.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "oneofthemalwaystellslies"
SEED = 2868
NAME = "You May Only Ask One of Them, Once"
DESCRIPTION = "There are two doors. One is the way out and the other one is something with teeth. And there is a man at each door, and one of them always tells the truth and the other one always tells lies, and they know which, and you do not. They are dressed the same. You can ask one question. You cannot ask which door, because whoever is it that you have asked? You cannot ask if he is a liar, because they would both say no. They have been standing there for ever so long and they are very bored. What you do is, you go up to either one of them, it does not matter, and you say, what would he say? If I asked him, which door would he tell me? And the honest one tells you the truth about a lie. And the liar tells you a lie about the truth. So it is wrong, whichever, it has got one lie in it and only one. So you go out by the other door. They will not say goodbye. Well, one of them will, and he will say that he has not enjoyed it."
SUBJECT = "Knights and knaves logic puzzle, two guards two doors, liar and truth teller, Raymond Smullyan, one question, double negation"
ORIGIN = {
    "maker": "two men, two doors, and one question",
    "today": "somebody is just going to ask it",
    "needs": "one of them to tell a lie, and it does not matter which",
}
TRUTH, LIE, TEETH = W.TEAMS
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
LOW = -640.0


def door(w, c, f, dom, wide=150.0, tall=330.0, shut=0.0):
    """A door in a stone arch. shut is how far it has swung."""
    f = W.unit(f)
    s = np.cross(UP, f)
    for e in (-1, 1):                                                        # the posts
        for m in range(9):
            for d in (-1, 1):
                w.part = "arch"
                w.plate(c + s * (wide + 34) * e + UP * (22 + 40 * m) + f * 24 * d, f, UP, (56, 44, 37), dom if m % 2 == 0 and d > 0 else W.BLUE)
    n = 13
    for i in range(n):                                                       # and the arch
        g = math.pi * (i + 0.5) / n
        o = s * math.cos(g) + UP * math.sin(g)
        for d in (-1, 1):
            w.part = "arch"
            w.plate(c + UP * 360 + o * (wide + 34) + f * 24 * d, f, o, (math.pi * (wide + 34) / n * 0.9, 44, 58 if i != 6 else 86), dom if i % 2 == 0 and d > 0 else W.BLUE)
    h = c - s * wide
    a = s * math.cos(shut) + f * math.sin(shut)
    q = np.cross(a, UP)
    for x in range(6):                                                       # the boards
        px = 25 + 50 * x
        top = 360 + math.sqrt(max(0, wide ** 2 - (px - wide) ** 2)) - 14
        for m in range(int(top // 62)):
            w.part = "door"
            w.plate(h + a * px + UP * (32 + 62 * m), q, UP, (45, 17, 58), W.BLUE if (x + m) % 5 else dom)
    for y in (110, 300):                                                     # the straps
        for x in range(5):
            w.part = "strap"
            w.plate(h + a * (30 + 48 * x) + UP * y + q * 19, q, a, (24, 12, 44), dom)
            w.plate(h + a * (30 + 48 * x) + UP * y - q * 19, q, a, (24, 12, 44), dom)
    for i in range(8):
        g = math.tau * i / 8
        w.part = "strap"
        w.plate(h + a * (262 + 23 * math.cos(g)) + UP * (205 + 23 * math.sin(g)) + q * 24 * (1 if q @ f > 0 else -1), q, a * -math.sin(g) + UP * math.cos(g), (11, 12, 17), dom)


def guard(w, c, f, dom):
    f = W.unit(f)
    s = np.cross(UP, f)
    man(w, c, UP, f, dom, 1.75, ((0.35, -0.9), (0.6, 0.05)), part="man")
    for m in range(13):                                                      # with a pike
        w.part = "pike"
        w.plate(c + s * 128 + f * 34 + UP * (28 + 37 * m), f, UP, (13, 13, 33), dom if m % 3 == 0 else W.BLUE)
    for m in range(3):
        w.plate(c + s * 128 + f * 34 + UP * (508 + 28 * m), f, UP, (52 - 18 * m, 12, 26), dom)
    for i in range(12):                                                      # and a hat with a brim
        g = math.tau * i / 12
        o = s * math.cos(g) + f * math.sin(g)
        w.part = "hat"
        w.plate(c + UP * 392 + o * 66, UP + o * 0.3, o, (32, 12, 42), dom if i % 2 else W.BLUE)
    for m in range(3):
        for i in range(7):
            g = math.tau * i / 7
            o = s * math.cos(g) + f * math.sin(g)
            w.plate(c + UP * (414 + 25 * m) + o * (40 - 9 * m), o, UP, (32 - 7 * m, 11, 24), dom)


def build(w):
    a, b = np.array([-620.0, LOW, -190.0]), np.array([620.0, LOW, -190.0])
    fa, fb = np.array([0.36, 0, -1.0]), np.array([-0.36, 0, -1.0])
    door(w, a, fa, TRUTH, shut=0.0)
    door(w, b, fb, LIE, shut=0.75)
    guard(w, np.array([-300.0, LOW, -620.0]), np.array([0.25, 0, -1]), TRUTH)
    guard(w, np.array([300.0, LOW, -620.0]), np.array([-0.25, 0, -1]), LIE)
    man(w, np.array([0.0, LOW - 100, -870.0]), UP, np.array([0.0, 0, 1.0]), TEETH, 1.0, ((0.9, 0.9), (0.2, -0.4)), part="you")
    c = np.array([735.0, LOW + 240, 170.0])                                  # something with teeth. It is only waiting
    f = W.unit(np.array([-0.30, 0.05, -1.0]))
    s = W.unit(np.cross(UP, f))
    u = np.cross(f, s)
    for i, q in enumerate(W.fibonacci(210)):
        if q[2] > 0.55:
            continue
        p = c + s * q[0] * 230 + u * q[1] * 215 - f * q[2] * -190 * -1
        if fits(p, 440, 1165):
            w.part = "beast"
            w.plate(p, s * q[0] + u * q[1] + f * q[2], s * -q[1] + u * q[0] + f * 0.01, (54, 14, 54), TEETH if i % 3 == 0 else W.BLUE)
    for e in (-1, 1):
        for q in W.fibonacci(16):
            w.part = "eye"
            w.plate(c + s * 92 * e + u * 120 + f * 178 + q * 37, q, W.tangent_pair(q)[0], (30, 12, 30), W.BLUE)
        w.plate(c + s * 88 * e + u * 118 + f * 226, f, u, (24, 12, 40), TEETH)
        n = 11
        for i in range(n):
            t = (i + 0.5) / n * 2 - 1
            for m in range(2):
                w.part = "teeth"
                w.plate(c + s * 172 * t + u * (e * (56 - 34 * m) - 45 + 26 * t * t) + f * (212 - 70 * t * t), f, u, (28 - 14 * m, 15 - 4 * m, 34), TEETH)
    for i in range(5):                                                       # and on the other side it is only outdoors, with a path
        for m in range(3):
            p = np.array([-760.0 - 26 * i + 60 * (m - 1), LOW + 8, 10.0 + 66 * i])
            if fits(p, 480, 1165):
                w.part = "path"
                w.plate(p, UP, X, (58, 14, 56), TRUTH)
    for x in range(-14, 15):                                                 # flagstones
        for z in range(-14, 13):
            px, pz = 66.0 * (x + 0.5 * (z % 2)), 66.0 * z
            p = np.array([px, LOW - 14, pz])
            if fits(p, 480, 1130) and (pz < 60 or abs(px) < 380):
                w.part = "floor"
                w.plate(p, UP, X, (61, 14, 61), TEETH if (x * 5 + z * 7) % 13 == 0 else W.BLUE)
    for x in range(-9, 10):                                                  # the wall that they are doors in
        for m in range(13):
            px = 62.0 * (x + 0.5 * (m % 2))
            if abs(px) > 410:
                continue
            for k in (0,):
                p = np.array([px, LOW + 22 + 45 * m, 330.0 - 0.0006 * px * px])
                if fits(p, 440, 1165):
                    w.part = "wall"
                    w.plate(p, Z, X, (39, 26, 57), W.BLUE if (x + 2 * m) % 6 else (TRUTH if px < 0 else LIE))
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "you", "man", "hat", "pike", "strap", "door", "arch", "teeth", "eye", "beast", "path", "wall", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 20, -1172], [0, -190, 0], 120),
    "truth": eye([-600, -240, -1000], [-420, -420, -200], 92),
    "teeth": eye([420, -260, -1060], [620, -380, 200], 84),
    "above": eye([-260, 1000, -560], [0, -260, 0], 108),
}
PARTS = {"nucleus": "PuzzleBall", "membrane": "Honeycomb", "cytoplasm": ("Dart", "even"), "sky": "Lanterns"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
