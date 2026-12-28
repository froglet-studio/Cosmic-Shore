"""You can pour the two little ones into the big one, and there is not a drop over.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "notadropover"
SEED = 2852
NAME = "It Comes to Exactly the Big One"
DESCRIPTION = "There is a triangle, and it has got one good square corner. You make a box on each side of it, a small one, and a middling one, and a big one on the long side. And then you fill the small one up with water, and the middling one. You turn the whole thing over. And it all goes into the big one, and it comes right up to the top, and there is not a drop over. It does not matter what the triangle is. You can make it long and thin like a slice of cheese. They were doing it with a bit of rope in Egypt, to get the corners of their fields right when the river had been over them, a rope with twelve knots, three and four and five. There is a clay one with a schoolboy's thumb in it that is older than the man that it is called after. He would not eat beans. Some people say that he had a hundred oxen killed because he was so pleased. An American president thought of a new way to show it. Try it with the cheese."
SUBJECT = "Pythagoras theorem, right-angled triangle, squares on the sides, water demonstration of a squared plus b squared, Plimpton 322, Egyptian rope stretchers three four five"
ORIGIN = {
    "maker": "a bit of rope with twelve knots in it",
    "today": "the big one is full to the top",
    "needs": "a slice of cheese, to try it on",
}
SMALL, MIDDLE, BIG = W.TEAMS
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

R = 720.0
U = 0.139                                        # one square, as an angle on the ball
CORNER = (-1.05, -0.78)                          # where the good square corner of the triangle is
SLOPE = math.atan2(3.0, -4.0)


def on(x, y, r=R):
    """A place on the picture, x to the right and y up, laid on the ball in front of the core."""
    a, b = (x + CORNER[0]) * U, (y + CORNER[1]) * U
    d = math.hypot(a, b)
    s = math.sin(d) / d if d > 1e-6 else 1.0
    o = np.array([a * s, b * s, -math.cos(d)])
    return o * r, o


def tile(w, x, y, along, dom, part, r=R, size=0.92, thick=15):
    """along is the way that the square is turned."""
    p, o = on(x, y, r)
    q, _ = on(x + 0.1 * math.cos(along), y + 0.1 * math.sin(along), r)
    w.part = part
    w.plate(p, o, q - p, (r * U * size, thick, r * U * size), dom)


def box(w, a, b, n, dom, part):
    """A box of n by n on the side from a to b, on the left hand as you go."""
    ex = ((b[0] - a[0]) / n, (b[1] - a[1]) / n)
    ey = (-ex[1], ex[0])
    g = math.atan2(ex[1], ex[0])
    for i in range(n):
        for j in range(n):
            x, y = (a[k] + ex[k] * (i + 0.5) + ey[k] * (j + 0.5) for k in (0, 1))
            tile(w, x, y, g, dom if (i + j) % 2 == 0 else W.BLUE, part)
            if (i + j) % 2 == 0:
                tile(w, x, y, g, W.BLUE, part, R + 25, 0.5, 13)
    for i in range(n * 2):                                                   # the sides of the box
        t = (i + 0.5) / 2
        for u, v in ((t, 0.0), (t, float(n)), (0.0, t), (float(n), t)):
            x, y = (a[k] + ex[k] * u + ey[k] * v for k in (0, 1))
            p, o = on(x, y, R + 40)
            q, _ = on(x + 0.1 * math.cos(g), y + 0.1 * math.sin(g), R + 40)
            along = q - p if v in (0.0, float(n)) and u == t else np.cross(o, q - p)
            w.part = "rim"
            w.plate(p, o, along, (15, 44, R * U * 0.5), dom)


def build(w):
    a, b, c = (0.0, 0.0), (4.0, 0.0), (0.0, 3.0)
    box(w, b, a, 4, MIDDLE, "middle")
    box(w, a, c, 3, SMALL, "small")
    box(w, c, b, 5, BIG, "big")
    for i in range(12):                                                      # the good corner, and the edge of the hole in the middle
        t = (i + 0.5) / 12
        for p0, p1, dom in ((a, b, MIDDLE), (a, c, SMALL), (b, c, BIG)):
            x, y = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
            p, o = on(x, y, R - 34)
            q, _ = on(x + (p1[0] - p0[0]) * 0.02, y + (p1[1] - p0[1]) * 0.02, R - 34)
            w.part = "edge"
            w.plate(p, o, q - p, (20, 24, math.hypot(p1[0] - p0[0], p1[1] - p0[1]) * R * U / 12.6), dom)
    low = -560.0                                                             # the field in Egypt, and the rope with twelve knots
    u = 118.0
    feet = [np.array([-236.0, low, 320.0]), np.array([236.0, low, 320.0]), np.array([-236.0, low, 320.0 + 3 * u])]
    for k in range(3):
        p, q = feet[k] + UP * 105, feet[(k + 1) % 3] + UP * 105
        n = (4, 5, 3)[k]
        for m in range(n * 3):
            t = (m + 0.5) / (n * 3)
            w.part = "rope"
            w.plate(p + (q - p) * t, UP, q - p, (17, 17, np.linalg.norm(q - p) / (n * 3) * 0.95), W.BLUE if m % 3 else SMALL)
        for m in range(n):
            for e in W.fibonacci(6):
                w.part = "knot"
                w.plate(p + (q - p) * m / n + e * 21, e, W.tangent_pair(e)[0], (22, 10, 22), BIG)
        out = W.unit((feet[k] - np.array([-80.0, low, 460.0])) * np.array([1, 0, 1]))
        man(w, feet[k] + out * 82, UP, -out, (SMALL, MIDDLE, SMALL)[k], 1.45, ((0.8, -0.45), (0.8, -0.45)), part="man")
    for i in range(12):                                                      # some of the hundred oxen. They have heard
        g = 1.55 + (math.tau - 3.10) * (i + 0.5) / 12
        o = np.array([math.sin(g), 0, -math.cos(g)])
        beast(w, o * 965 + UP * low, UP, np.cross(UP, o), (SMALL, MIDDLE, SMALL)[i % 3], 1.12, legs=58, neck=(38, 26), ears=20, nose=32, tail=((-14, -10), (-14, -60)), horns=BIG if i % 2 else W.BLUE, part="ox", head_turn=0.5)
    for i in range(520):                                                     # and the river has been over it
        g = i * W.GOLDEN
        r = 1040 * math.sqrt((i + 0.5) / 520)
        p = np.array([r * math.cos(g), low - 16 + 9 * math.sin(r / 45), r * math.sin(g)])
        if p[2] > -120 and fits(p, 480, 1160):
            w.part = "field"
            w.plate(p, UP, X, (22, 11, 74), W.BLUE if i % 4 else MIDDLE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "small", "middle", "big", "rim", "edge", "man", "knot", "rope", "ox", "field")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 40, -1172], [20, 10, 0], 122),
    "corner": eye([-420, -220, -1080], [-60, -60, -600], 88),
    "field": eye([700, -100, 960], [-120, -420, 380], 104),
    "side": eye([1060, 300, -380], [200, 0, -400], 104),
}
PARTS = {"nucleus": "Higherplease", "membrane": "Zellige", "cytoplasm": ("Drop", "even"), "sky": "Leadlight"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
