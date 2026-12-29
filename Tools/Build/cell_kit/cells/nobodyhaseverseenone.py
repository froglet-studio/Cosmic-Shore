"""Everybody has eaten one, and nobody has ever seen where they come from.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "nobodyhaseverseenone"
SEED = 2886
NAME = "He Followed Them for Twenty Years"
DESCRIPTION = "There are some in the ditch, and they are as long as your arm, and nobody has ever found one with an egg in it. People had wondered. One of them said they came out of the mud, and one said it was dew, and one said if you cut up a horse's tail. There was a young man who cut up four hundred to look, and he gave it up and did dreams instead. And then somebody caught a thing in the sea like a willow leaf made of glass, with a face. And it was a baby one. So a man got in a boat. He thought, if I find a smaller one then I must be nearer. And he let down a net, and he measured them, and he went the way that they got little. He did it for years and years. There was a war in the middle, and a ship sank under him. He went right across the whole ocean. And they were as small as an eyelash. It was a warm place with no wind, and no land to it at all, only weed going round. It was there. He never saw a big one. Nobody ever has, not to this day. They go off down the river on a wet night when there is no moon, and they stop eating, and their eyes get big. And that is all that we know."
SUBJECT = "European eel migration to the Sargasso Sea, Johannes Schmidt, leptocephalus larvae, Anguilla anguilla, Freud dissecting eels, Aristotle, spawning ground never observed"
ORIGIN = {
    "maker": "a man in a boat with a net and a ruler",
    "today": "he has got one as small as an eyelash",
    "needs": "a big one, and nobody has ever seen it",
}
GLASS, WEED, BOAT = W.TEAMS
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


def willow(w, c, along, up, long, dom, part, bend=0.0, fine=1.0):
    """A baby one. It is a willow leaf made of glass, with a face. bend carries it round the core."""
    along = W.unit(along)
    up = W.unit(up - along * (up @ along))
    side = np.cross(along, up)
    n = max(5, int(long / (34 * fine)))

    def spine(t):
        if not bend:
            return c + along * long * (t - 0.5), along
        g = bend * (t - 0.5)
        r = long / bend
        o = -side * r
        return c + o * (1 - math.cos(g)) + along * r * math.sin(g), W.unit(along * math.cos(g) - side * math.sin(g))
    for i in range(n):
        t = (i + 0.5) / n
        p, d = spine(t)
        s = np.cross(d, up)
        tall = long * 0.155 * math.sin(math.pi * min(1, t * 1.02 + 0.03) ** 0.8) ** 0.75
        rows = max(1, int(tall / (30 * fine)))
        for y in range(-rows, rows + 1):
            f = y / rows
            sweep = tall * 0.34 * (abs(f) if abs(f) < 0.6 else 1.2 - abs(f))   # it is all in chevrons, and you can see them through it
            q = p + up * tall * f + d * -sweep
            if fits(q, 425, 1170):
                edge = abs(y) == rows
                w.part = part
                lean = d * -0.34 * np.sign(f) if abs(f) < 0.6 else d * 0.34 * np.sign(f)
                w.plate(q, s, up + lean, ((12 if not edge else 17) * fine, 10, tall / rows * 0.88), dom if edge or i % 4 == 0 or y == 0 else W.BLUE)
        w.part = part
        if fits(p, 425, 1170) and rows > 1:
            pass
    p, d = spine(1.0)
    r = max(8, long * 0.030)
    for q in W.fibonacci(12 if r < 16 else 26):
        v = p + d * r * 0.9 + q * r * np.array([1, 1, 1])
        if fits(v, 425, 1170):
            w.part = part
            w.plate(v, q, W.tangent_pair(q)[0], (r * (0.98 if r < 16 else 0.68), max(7, r * 0.3), r * (0.98 if r < 16 else 0.68)), dom)


def build(w):
    willow(w, np.array([0.0, -30.0, 700.0]) * np.array([1, 1, -1.0]) + np.array([0, -470.0, 0]), X, UP + Z * 0.55, 1500.0, GLASS, "leaf", 1.75)
    n = 34                                                                   # he went the way that they got little
    for i in range(n):
        t = i / (n - 1)
        g = 0.4 + math.tau * 1.9 * t
        r = 930 - 330 * t
        y = 420 - 260 * t + 130 * math.sin(2.3 * g)
        o = np.array([math.sin(g), 0, -math.cos(g)])
        p = o * r + UP * y
        if fits(p, 470, 1120):
            tan = np.array([math.cos(g), 0.18 * math.cos(2.3 * g), math.sin(g)])
            willow(w, p, tan, UP + o * 0.4, 330.0 * 0.945 ** (i * 1.35) + 46, GLASS if i % 2 else BOAT if i == n - 1 else GLASS, "little ones", 0.0, max(0.42, 1 - 0.62 * t))
    c = np.array([-430.0, 850.0, -330.0])                                    # the boat
    f = W.unit(np.array([0.9, 0, 0.42]))
    s = np.cross(UP, f)
    for m in range(-5, 6):
        wide = 78 * math.sqrt(max(0.05, 1 - (m / 6.2) ** 2))
        for j in range(-3, 4):
            a = j / 3 * 1.35
            p = c + f * 43 * m + s * wide * math.sin(a) + UP * (-62 * math.cos(a) + 9 * (m / 5) ** 2 * 5)
            if fits(p, 440, 1172):
                w.part = "boat"
                w.plate(p, s * math.sin(a) - UP * math.cos(a), f, (wide * 0.40, 13, 40), BOAT if abs(j) == 3 or m % 5 == 0 else W.BLUE)
    for m in range(6):
        w.part = "mast"
        p = c + UP * (24 + 36 * m) + f * 20
        if fits(p, 440, 1172):
            w.plate(p, s, UP, (15, 15, 33), BOAT)
    top = c + f * 170 - UP * 60                                              # and he let down a net
    for m in range(16):
        t = m / 15
        r = 20 + 118 * (1 - t) ** 0.8
        p0 = top + np.array([150.0 * t, -70 - 460 * t, -120 - 60 * t])
        k = max(6, round(math.tau * r / 40))
        for i in range(k):
            g = math.tau * (i + 0.5 * (m % 2)) / k
            o = np.array([math.cos(g), 0.0, math.sin(g)])
            if fits(p0 + o * r, 430, 1165):
                w.part = "net"
                w.plate(p0 + o * r, o, np.cross(UP, o) + UP * (1 if m % 2 else -1), (8, 8, math.tau * r / k * 0.95), BOAT if m == 0 else W.BLUE)
    for i in range(20):                                                      # weed, going round, and there is no land to it at all
        g = math.tau * i / 20 + 0.1 * math.sin(3 * i)
        o = np.array([math.sin(g), 0, -math.cos(g)])
        r = 830 + 90 * math.sin(2.7 * i)
        y = 640 + 40 * math.sin(1.9 * i)
        if (o * r + UP * y - c) @ (o * r + UP * y - c) < 300 ** 2:
            continue
        for m in range(11):
            p = o * (r - 9 * m) + UP * (y - 30 * m) + np.cross(UP, o) * 34 * math.sin(0.8 * m + i)
            if fits(p, 440, 1165):
                w.part = "weed"
                w.plate(p, o, UP + np.cross(UP, o) * 0.8 * math.cos(0.8 * m + i), (14, 11, 31), WEED if m % 3 == 1 else W.BLUE)
                for e in (-1, 1):
                    q = p + np.cross(UP, o) * 32 * e
                    if fits(q, 440, 1165):
                        if (m + (e > 0)) % 2:
                            w.plate(q, o, np.cross(UP, o) * e + UP * 0.7, (19, 9, 38), WEED)
                        elif m % 4 == 1:
                            for v in (X, Z):
                                w.plate(q + v * 9, v, UP, (18, 9, 18), W.BLUE)
    pts = []                                                                 # and that one is a big one, going by behind, and it has got big eyes
    for i in range(60):
        t = i / 59
        g = 2.0 + 2.5 * t
        pts.append(np.array([math.sin(g) * 830, -430 + 90 * math.sin(6 * t), -math.cos(g) * 830]))
    for i in range(59):
        p, d = pts[i], pts[i + 1] - pts[i]
        L = np.linalg.norm(d)
        d = d / L
        r = 62 * min(1, 0.35 + 3 * i / 59, 0.25 + 6 * (59 - i) / 59)
        e1 = W.unit(np.cross(d, UP))
        e2 = np.cross(e1, d)
        for j in range(9):
            a = math.tau * (j + 0.5 * (i % 2)) / 9
            o = e1 * math.cos(a) * 0.8 + e2 * math.sin(a)
            if fits(p + o * r, 430, 1165):
                w.part = "eel"
                w.plate(p + o * r, o, d, (math.tau * r / 9 * 0.9, 11, L * 0.92), WEED if j in (2, 6) or i % 13 == 0 else W.BLUE)
    p = pts[-1]
    d = W.unit(pts[-1] - pts[-2])
    for e in (-1, 1):
        for q in W.fibonacci(12):
            v = p - d * 26 + np.cross(d, UP) * 34 * e + UP * 24 + q * 21
            w.part = "eye"
            w.plate(v, q, W.tangent_pair(q)[0], (21, 9, 21), BOAT)
    man(w, c + UP * -30 - f * 60, UP, f, BOAT, 0.9, ((0.9, 0.1), (0.7, 0.4)), part="man")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "man", "mast", "boat", "leaf", "little ones", "eel", "net", "weed")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1172], [0, -40, 0], 120),
    "leaf": eye([-560, -160, -1030], [60, -480, -500], 92),
    "boat": eye([160, 640, -960], [-330, 660, -260], 92),
    "big": eye([300, 200, 1120], [0, -300, 400], 104),
}
PARTS = {"nucleus": "Goodspot", "membrane": "Kelp", "cytoplasm": ("Copepod", "whorl"), "sky": "Spooks"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
