"""She has got three mothers and not one father, and she would like a biscuit.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shehasgotthreemothers"
SEED = 2855
NAME = "There Is Another One of Her Somewhere"
DESCRIPTION = "There was a sheep, and she had been dead for three years, and they had a bit of her in a freezer. It was only a bit of her tummy. And there was another sheep who gave an egg, and they took out the middle of the egg, very carefully, like doing an apple. And they put a crumb of the first one in where the middle had been, and they gave it a small electric shock. That was to say go. They did it two hundred and seventy-seven times. And the crumb had been a tummy for years, and it had forgotten that it was ever anything else. And it remembered. It remembered how to be all of her. So there was a third sheep who carried it about, and she had a black face. And out came a white one. She was the very same sheep over again, down to the last curl. They called her after a singer. She got rather fat, because everybody who came to see her brought her something. She had six lambs in the ordinary way. You can go and look at her, she is in a glass box, and she goes slowly round."
SUBJECT = "Dolly the sheep, cloning, somatic cell nuclear transfer, Roslin Institute 1996, mammary gland cell, surrogate mother, enucleated egg, micropipette"
ORIGIN = {
    "maker": "a bit of a sheep, out of a freezer",
    "today": "it is the two hundred and seventy-seventh go",
    "needs": "a small electric shock, to say go",
}
TOOLS, MOTHERS, HERSELF = W.TEAMS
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


def sheep(w, c, u, f, k, wool, face, part, turn=0.0):
    """A sheep: a ball of wool with a face in the front of it."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    for q in W.fibonacci(74):
        o = f * q[0] + u * q[1] + s * q[2]
        w.part = part
        w.plate(c + (u * 96 + f * q[0] * 86 + u * q[1] * 56 + s * q[2] * 56) * k, o, W.tangent_pair(o)[0], (30 * k, 14 * k, 30 * k), W.BLUE if abs(q[1] - 0.05) < 0.16 else wool)
    g = W.unit(f * math.cos(turn) + s * math.sin(turn))
    t = np.cross(u, g)
    h = c + (f * 104 + u * 128) * k
    for q in W.fibonacci(22):
        o = g * q[0] + u * q[1] + t * q[2]
        w.plate(h + (g * (q[0] * 36 + 12) + u * (q[1] * 25 - q[0] * 9) + t * q[2] * 21) * k, o, W.tangent_pair(o)[0], (17 * k, 10 * k, 17 * k), face)
    for e in (-1, 1):
        w.plate(h + (-g * 8 + t * 37 * e + u * 9) * k, u, t, (17 * k, 10 * k, 27 * k), face)
        for x in (-44, 44):
            T.limb(w, [c + (f * x + s * 26 * e + u * 42) * k, c + (f * x + s * 26 * e + u * 4) * k], 9 * k, face, 18 * k)


def tube(w, a, b, r0, r1, dom, part, n=12):
    d = W.unit(b - a)
    p, q = W.tangent_pair(d)
    long = np.linalg.norm(b - a)
    k = max(1, round(long / 42))
    for m in range(k):
        t = (m + 0.5) / k
        r = r0 + (r1 - r0) * t
        c = max(6, round(n * max(r, 24) / max(r0, r1)))
        for i in range(c):
            g = math.tau * i / c
            o = p * math.cos(g) + q * math.sin(g)
            x = a + d * long * t + o * r
            if fits(x, 445, 1165):
                w.part = part
                w.plate(x, o, d, (math.tau * r / c * 0.94, 11, long / k * 0.93), dom if m % 4 == 0 else W.BLUE)


def build(w):
    for q in W.fibonacci(560):                                               # the egg. The front has been left open
        if q[2] < -0.62 or (q[0] > 0.86 and abs(q[1]) < 0.3):
            continue
        w.part = "egg"
        w.plate(q * 640, q, W.tangent_pair(q)[0], (70, 11, 70), HERSELF if (round(q[1] * 9)) % 4 == 0 else W.BLUE)
    for i in range(54):
        g = math.tau * i / 54
        o = np.array([math.cos(g), math.sin(g), 0])
        for r, z, dom in ((530, -395, HERSELF), (566, -372, W.BLUE)):
            w.part = "rim"
            w.plate(o * r + Z * z, -Z * 0.8 + o * 0.6, np.cross(Z, o), (32, 24, math.tau * r / 54 * 0.93), dom)
    a = np.array([640.0, 60.0, -300.0])
    tube(w, np.array([1080.0, 190.0, -390.0]), np.array([600.0, 40.0, -330.0]), 78, 30, TOOLS, "needle")       # the fine one, with a crumb in it
    for q in W.fibonacci(30):
        w.part = "crumb"
        w.plate(np.array([520.0, 18.0, -315.0]) + q * 37, q, W.tangent_pair(q)[0], (24, 11, 24), HERSELF)
    tube(w, np.array([-1100.0, 60.0, -260.0]), np.array([-690.0, 0.0, -150.0]), 118, 92, TOOLS, "holder")      # and the one that holds it still
    for i in range(16):
        g = math.tau * i / 16
        w.part = "holder"
        d = W.unit(np.array([410.0, -60.0, 110.0]))
        p, q = W.tangent_pair(d)
        o = p * math.cos(g) + q * math.sin(g)
        w.plate(np.array([-682.0, -2.0, -148.0]) + o * 92, d, np.cross(d, o), (36, 20, 34), TOOLS)
    low = -905.0                                                             # her three mothers, and there she is, in a glass box
    sheep(w, np.array([-430.0, low + 130, -560.0]), UP, np.array([0.8, 0, -0.5]), 1.35, MOTHERS, MOTHERS, "mother", 0.3)
    sheep(w, np.array([-150.0, low + 40, -760.0 + 80]), UP, np.array([-0.5, 0, -0.8]), 1.3, MOTHERS, W.BLUE, "mother", -0.3)
    sheep(w, np.array([460.0, low + 150, -520.0]), UP, np.array([-0.8, 0, -0.5]), 1.35, W.BLUE, MOTHERS, "mother", -0.3)
    c = np.array([170.0, low + 66, -640.0])
    sheep(w, c + UP * 12, UP, np.array([0.72, 0, -0.7]), 1.3, HERSELF, W.BLUE, "herself", -0.5)
    for i in range(20):
        g = math.tau * i / 20
        o = np.array([math.cos(g), 0, math.sin(g)])
        w.part = "glass"
        w.plate(c + o * 178 - UP * 4, UP, o, (52, 17, 70), TOOLS if i % 2 else W.BLUE)
    for x in (-1, 1):
        for z in (-1, 1):
            for m in range(7):
                w.part = "glass"
                w.plate(c + np.array([152.0 * x, 26 + 38 * m, 118.0 * z]), X, UP, (13, 13, 34), TOOLS)
    for m in range(7):
        for z in (-1, 1):
            w.plate(c + np.array([46.0 * (m - 3), 288, 118.0 * z]), UP, X, (13, 13, 42), TOOLS)
    for i in range(11):                                                      # and her lambs, in the ordinary way, and everybody who came with a biscuit
        g = 1.25 + (math.tau - 2.5) * (i + 0.5) / 11
        o = np.array([math.sin(g), 0, -math.cos(g)])
        p = o * 790 + UP * (low + 160)
        if i % 2:
            sheep(w, p, UP, np.cross(UP, o), 0.95, HERSELF if i % 4 == 1 else W.BLUE, HERSELF, "lamb", 0.6)
        else:
            man(w, p, UP, -o, TOOLS if i % 4 else MOTHERS, 1.25, ((0.8, -0.2), (0.3, -0.5)), part="man")
    for i in range(330):
        g = i * W.GOLDEN
        r = 830 * math.sqrt((i + 0.5) / 330)
        p = np.array([r * math.sin(g), low + 130 * (r / 830) ** 2 + 14, -r * math.cos(g)])
        if fits(p, 480, 1160):
            w.part = "grass"
            w.plate(p, UP - np.array([math.sin(g), 0, -math.cos(g)]) * 0.25, [math.sin(g), 0, -math.cos(g)], (25, 10, 58), MOTHERS if i % 4 == 0 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "crumb", "needle", "herself", "mother", "holder", "man", "lamb", "glass", "rim", "egg", "grass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1168], [0, -100, 0], 118),
    "needle": eye([420, 160, -1060], [480, 0, -300], 88),
    "herself": eye([60, -560, -1000], [100, -740, -560], 100),
    "above": eye([240, 1060, -400], [0, -160, -60], 108),
}
PARTS = {"nucleus": "Sheepdog", "membrane": "Talltale", "cytoplasm": ("Firstouting", "even"), "sky": "Joeys"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
