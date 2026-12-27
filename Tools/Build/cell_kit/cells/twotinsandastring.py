"""There are two tins, and a very long bit of string, and you have got to pull.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "twotinsandastring"
SEED = 2921
NAME = "You Have to Pull It Tight or I Cannot Hear"
DESCRIPTION = "You need two tins, and somebody has to have eaten what was in them. You make a hole in the bottom with a nail. Then you put the string through, and you tie a knot in it, so that it can't come out, and you do the other one the same. Then he goes down to the end of the garden, and I stop here. If the string is floppy then you do not hear anything, only him shouting, and that is not the telephone, that is only shouting. You have got to walk backwards till it goes tight. Then you talk in the tin, and it makes the bottom of the tin shiver, and the bottom of the tin makes the string shiver, and it all goes along. It goes a lot faster than shouting does. It goes ten times as fast. It does not go round corners. We did it round the shed and the shed heard it. You must not both talk at once, and you must not both listen at once, we did that for ages. You have got to say over. And then he said something, and it was very quiet, and it was right inside my ear. I said, what. And he said, I am not telling you again. So I will never know."
SUBJECT = "Tin can telephone, string telephone, lovers' telephone, mechanical acoustic device, taut string longitudinal waves, Robert Hooke"
ORIGIN = {
    "maker": "two tins, a nail, and all the string that there was in the drawer",
    "today": "he is talking, and I am listening, and it is my turn next",
    "needs": "you to walk backwards a bit",
}
LAWN, FENCE, TIN = W.TEAMS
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

FLOOR = -600.0


def tin(w, c, ax, r, long, dom):
    """A tin with nothing in it. ax goes from the bottom of it to the open end."""
    a, b = W.tangent_pair(ax)
    n = 20
    for k in range(6):
        rib = 7 if k in (2, 3) else 0
        for i in range(n):
            g = math.tau * (i + 0.5 * (k % 2) * 0) / n
            o = a * math.cos(g) + b * math.sin(g)
            p = c + ax * long * (k + 0.5) / 6 + o * (r + rib)
            if fits(p, 440, 1168):
                w.part = "tin"
                w.plate(p, o, ax, (math.tau * r / n * 0.9, 12, long / 6 * 0.9), dom if k in (0, 5) or k in (2, 3) and i % 2 else W.BLUE)
    for i in range(26):
        q = r * 0.92 * math.sqrt((i + 0.5) / 26)
        g = i * W.GOLDEN
        w.part = "tin"
        w.plate(c + (a * math.cos(g) + b * math.sin(g)) * q, ax, a, (34, 9, 34), W.BLUE if i else dom)


def child(w, at, f, dom, k, ear):
    """One of the two of them. The tin goes on the mouth, or it goes on the ear."""
    man(w, at, UP, f, dom, k, ((0.75, 0.75), (0.75, 0.75)) if not ear else ((0.45, 0.95), (0.2, -0.4)), stride=0.25, part="child")


def build(w):
    k = 2.5
    here, there = np.array([-800.0, FLOOR, -330.0]), np.array([800.0, FLOOR, -330.0])
    child(w, here, W.unit(np.array([1.0, 0, -0.25])), FENCE, k, False)
    child(w, there, W.unit(np.array([-0.35, 0, -1.0])), LAWN, k, True)
    a, b = np.array([-560.0, -140.0, -420.0]), np.array([590.0, -140.0, -420.0])
    tin(w, a, W.unit(np.array([-1.0, 0.03, 0.22])), 92, 170, TIN)
    tin(w, b, W.unit(np.array([1.0, 0.03, 0.26])), 92, 170, TIN)
    mid = np.array([15.0, -168.0, -545.0])
    last = a
    for m in range(1, 41):                                                   # it goes a lot faster than shouting does
        t = m / 40
        p = a * (1 - t) ** 2 + (2 * mid - (a + b) / 2) * 2 * t * (1 - t) + b * t * t
        d = p - last
        w.part = "string"
        w.plate((p + last) / 2, np.cross(d, UP), d, (11, 11, np.linalg.norm(d) * 0.9), TIN)
        if m % 4 == 2:
            x, y = W.tangent_pair(W.unit(d))
            r = 26 + 26 * abs(math.sin(m * 0.55))
            for i in range(10):
                g = math.tau * i / 10
                o = x * math.cos(g) + y * math.sin(g)
                if fits(p + o * r, 440, 1168):
                    w.part = "talking"
                    w.plate(p + o * r, o, np.cross(d, o), (9, 7, math.tau * r / 10 * 0.75), TIN if m % 8 == 2 else W.BLUE)
        last = p
    for i in range(-15, 16):                                                 # the lawn has been done in stripes
        for j in range(-15, 16):
            x, z = 62.0 * i, 62.0 * j
            r = math.hypot(x, z)
            if r > 940 or not fits(np.array([x, FLOOR - 16, z]), 480, 1160):
                continue
            w.part = "lawn"
            w.plate(np.array([x, FLOOR - 16, z]), UP, Z, (56, 13, 56), LAWN if (i // 3) % 2 and (i + j) % 2 else W.BLUE)
    for i in range(46):                                                      # and there is a fence, and next door's cat
        g = 0.95 + (math.tau - 1.9) * i / 45
        o = np.array([math.sin(g), 0, -math.cos(g)])
        for m in range(3):
            p = o * 925 + UP * (FLOOR + 38 + 66 * m)
            if fits(p, 480, 1165):
                w.part = "fence"
                w.plate(p, o, UP, (70 if m < 2 else 42, 13, 60), FENCE if i % 2 else W.BLUE)
    shed = np.array([330.0, FLOOR, 520.0])
    for e in (-1, 1):
        for i in range(5):
            for m in range(5):
                w.part = "shed"
                w.plate(shed + np.array([-140 + 70.0 * i, 40 + 72.0 * m, 130 * e]), Z * e, UP, (63, 14, 66), W.BLUE if m % 2 else FENCE)
                if i < 4:
                    w.plate(shed + np.array([170.0 * e, 40 + 72.0 * m, -100 + 66.0 * i]), X * e, UP, (60, 14, 66), W.BLUE if m % 2 else FENCE)
        for i in range(6):
            for m in range(3):
                w.part = "shed"
                w.plate(shed + np.array([-175 + 70.0 * i, 470 - 46.0 * m, e * (28 + 62.0 * m)]), UP + Z * e * 0.75, X, (72, 15, 64), TIN if (i + m) % 3 == 0 else W.BLUE)
    for q in W.fibonacci(120):                                               # an apple tree, and it is nearly ready
        c = np.array([-420.0, -190.0, 560.0])
        p = c + q * np.array([230.0, 180, 200]) * (1 + 0.1 * math.sin(7 * q[0] + 5 * q[1]))
        if fits(p, 480, 1165):
            w.part = "tree"
            w.plate(p, q, W.tangent_pair(q)[0], (46, 14, 46), LAWN if q[1] > 0.35 else W.BLUE)
            if abs(math.sin(41 * q[0] + 17 * q[2])) > 0.86:
                w.plate(p + q * 26, q, UP, (24, 24, 24), TIN)
    T.limb(w, [np.array([-420.0, FLOOR, 560]), np.array([-400.0, -480, 560]), np.array([-420.0, -340, 560])], 34, FENCE, 38)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "tin", "string", "talking", "child", "shed", "tree", "fence", "lawn")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1175], [0, -120, 0], 122),
    "talker": eye([-420, -60, -1060], [-700, -200, -360], 84),
    "listener": eye([460, 40, -1060], [720, -200, -360], 84),
    "garden": eye([-760, 260, -820], [180, -420, 200], 104),
}
PARTS = {"nucleus": "Bullfighter", "membrane": "Stringsattached", "cytoplasm": ("Plucked", "even"), "sky": "Yarnballs"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
