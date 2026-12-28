"""It is the saw out of the shed, and it is singing.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "outoftheshed"
SEED = 2998
NAME = "It Sounds Like a Lady in the Next Room"
DESCRIPTION = "He has got it between his knees with the handle at the bottom, and he has got hold of the other end, and he bends it. It goes like an S. And then he gets a violin bow and he goes up the back of it, the side with no teeth, and it goes wooOOOOooo. It is a ghost. It is a very sad lady. And if he bends it more then she goes up. There are not any notes on it. There is only one place in the whole saw that is doing it, a little bit in the middle where it is not bending either way, and everywhere else is quiet. The sound can not get out, so it stays in there and it goes round. And he waggles his leg, and that is the wobble. He did Silent Night. My gran had to go and stand in the kitchen. And then when he had finished, he got up and he cut the end off the Christmas tree with it, because it would not go in the bucket."
SUBJECT = "Musical saw, singing saw: a hand saw bent into an S curve between the knees and bowed on its smooth edge, trapped vibration at the inflection point, vibrato, eerie ghostly tone"
ORIGIN = {
    "maker": "a man with a shed and a bow",
    "today": "it is a very sad lady, and she is going up",
    "needs": "to be bent one way at the bottom and the other way at the top",
}
STEEL, BOW, WOOD = W.TEAMS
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


def fill(w, p, n, al, size, dom, part, near=455.0, far=1155.0):
    if fits(p, near, far):
        w.part = part
        w.plate(p, n, al, size, dom)


def ring(w, c, ax, r, n, size, dom, part, tilt=0.0, skip=None):
    """A ring of plates that look outwards. size is (how thick, how tall)."""
    x, y = W.tangent_pair(ax)
    for i in range(n):
        g = math.tau * (i + 0.5) / n
        if skip is not None and skip(g):
            continue
        o = x * math.cos(g) + y * math.sin(g)
        fill(w, c + o * r, o + ax * tilt, ax - o * tilt, (math.tau * r / n * 0.88, size[0], size[1]), dom[i % len(dom)] if isinstance(dom, tuple) else dom, part)


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None):
    """A thick thing with a bend in it. bands says what colour it is, by how far along."""
    P = [np.array(p, float) for p in pts]
    q = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, 12, endpoint=False):
            q.append((0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3), i + t))
    q.append((P[-1], len(P) - 1.0))
    L = [0.0]
    for (a, _), (b, _) in zip(q, q[1:]):
        L.append(L[-1] + np.linalg.norm(b - a))
    m = max(1, round(L[-1] / step))
    for k in range(m):
        s = L[-1] * (k + 0.5) / m
        i = min(len(q) - 2, int(np.searchsorted(L, s)) - 1)
        i = max(0, i)
        f = (s - L[i]) / max(1e-6, L[i + 1] - L[i])
        p = q[i][0] * (1 - f) + q[i + 1][0] * f
        u = q[i][1] * (1 - f) + q[i + 1][1] * f
        ax = W.unit(q[i + 1][0] - q[i][0])
        r = float(np.interp(u, range(len(radii)), radii))
        x = W.unit(np.cross(ax, np.array([0.35, 0.1, -0.93])))
        y = np.cross(ax, x)
        for e in range(n):
            g = math.tau * (e + 0.5 * (k % 2)) / n
            o = x * math.cos(g) + y * math.sin(g)
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)


def way(t):
    """The saw, from the handle up. It goes like an S, and the middle of the S is the only place that is singing."""
    return np.array([-600 * math.sin(math.pi * t), 900 * t, 40 * t])


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    n = 52
    for i in range(n):
        t = -0.98 + 1.96 * (i + 0.5) / n
        c, d = way(t), W.unit(way(t + 0.01) - way(t - 0.01))
        side = W.unit(P(0.62, 0, -0.78) - d * (P(0.62, 0, -0.78) @ d))         # turned, so that you can see the flat of it
        nrm = np.cross(d, side)
        half = 300 - 90 * (t + 1) / 2
        m = 7
        for j in range(-m, m + 1):
            q = c + side * half * j / m
            edge = j == -m
            fill(w, q, nrm, d, (half / m * 0.92, 17, 1.96 * 1330 / n * 0.95), W.BLUE if edge or j == 0 else STEEL, "saw", 424, 1168)
        for k in range(2):                                                   # the side with the teeth is the wrong side
            q = c + side * (half + 40) + d * (k - 0.5) * 25
            fill(w, q, nrm, side + 0.5 * d, (20, 16, 52), WOOD if t < 0.9 else W.BLUE, "teeth", 424, 1172)
    H = way(-0.98)                                                           # that is the handle, and he has got it between his knees
    for i in range(26):
        g = math.tau * i / 26
        for r in (0, 1):
            fill(w, H + P(-20 + (176 + 44 * r) * math.cos(g), -70 + (96 + 40 * r) * math.sin(g), 0), Z, P(-math.sin(g) * 1.8, math.cos(g), 0), (42, 78 - 20 * r, 46), WOOD, "handle", 424, 1172)
    for e in (-1, 1):
        tube(w, [H + P(250 * e, 30, -60), H + P(290 * e, -20, 260), H + P(260 * e, 40, 560)], [104, 116, 120], BOW, "knees", 12, 48, lambda u, g: BOW if int(u * 6) % 5 else W.BLUE)
    top = way(0.98)                                                          # and he has got hold of the other end
    for i in range(4):
        for j in range(4):
            fill(w, top + P(-90 + 58 * i, 34 - 40 * abs(j - 1.2), -110 + 62.0 * j), UP, Z, (50, 34, 56), W.BLUE if j == 0 else WOOD, "hand", 424, 1172)
    tube(w, [top + P(40, 10, 150), P(330, 760, 480), P(480, 420, 760)], [60, 78, 100], BOW, "sleeve", 11, 46)
    a, b = P(470, 60, -560), P(1010, 330, -300)                              # he goes up the back of it with that
    a, b = P(-860, 60, -560), P(420, 640, -640)
    d = W.unit(b - a)
    u = W.unit(np.cross(d, P(0, 0.2, -1)))
    u = u if u[1] < 0 else -u
    L = np.linalg.norm(b - a)
    for i in range(30):
        t = (i + 0.5) / 30
        fill(w, a + d * L * t - u * (70 + 74 * math.sin(math.pi * t)), Z, d - u * 0.30 * math.cos(math.pi * t), (30, 34, L / 30 * 0.95), WOOD if i > 25 else BOW, "bow", 424, 1172)
        for k in range(3):
            fill(w, a + d * L * t + P(0, 0, 13 * (k - 1)), u, d, (10, 13, L / 30 * 0.98), W.BLUE, "horse hair", 424, 1172)
    for t in (0.02, 0.98):
        for i in range(3):
            fill(w, a + d * L * t - u * (18 + 34 * i), Z, u, (44, 40, 33), WOOD, "bow", 424, 1172)
    for k in range(7):                                                       # wooOOOOooo
        for e in (-1, 1):
            r = 480 + 62 * k
            for i in range(-6, 7):
                g = 0.055 * i * (1 - 0.05 * k)
                o = P(e * math.cos(g), math.sin(g), 0.55)
                o = W.unit(o)
                fill(w, o * r + UP * (60 * math.sin(k * 0.9) * e), o, UP, (20, 20 + 1.5 * k, 30), STEEL if k % 2 else W.BLUE, "singing", 424, 1168)
    G = -965.0
    for i in range(-10, 11):
        for j in range(-10, 11):
            fill(w, P(57 * i, G - 12, 57 * j), UP, X, (52, 14, 52), W.BLUE if (i // 3 + j) % 4 == 0 else BOW, "floor", 600, 1172)
    c = P(500, G, 330)                                                       # it would not go in the bucket
    for m in range(4):
        ring(w, c + UP * (24 + 40 * m), UP, 86 + 7 * m, 15, (14, 38), W.BLUE if m == 2 else BOW, "bucket")
    for m in range(9):
        r = 206 - 21 * m
        y = 240 + 62 * m
        n = max(6, round(r / 8))
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = P(math.cos(g), 0, math.sin(g))
            fill(w, c + UP * y + o * r * 0.62, UP * 0.9 + o * 0.8, o - UP * 0.7, (math.tau * r / n * 0.62, 14, r * 0.62), STEEL, "tree", 424, 1172)
            if (i + m) % 3 == 0:
                fill(w, c + UP * (y - 46) + o * r, o, UP, (22, 22, 22), WOOD if i % 2 else BOW, "tree", 424, 1172)
    k = P(-560, -600, 420)                                                   # my gran had to go and stand in the kitchen
    for i in range(-3, 4):
        for j in range(-6, 6):
            if abs(i) == 3 or j == 5:
                fill(w, k + P(46 * i, 46 * j - 60, 0), Z, UP, (42, 40, 42), STEEL, "kitchen door", 424, 1172)
    man(w, P(-560, G + 30, 380), UP, P(0.4, 0, -1), WOOD, 1.15, ((0.7, 0.85), (0.7, 0.85)), part="gran")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "horse hair", "hand", "teeth", "saw", "bow", "handle", "gran", "limb", "singing", "knees", "sleeve", "bucket", "tree", "kitchen door", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([330, 40, -1095], [-30, 0, 0], 116),
    "teeth": eye([900, 160, -640], [0, 60, 0], 108),
    "up": eye([-560, -620, -760], [60, 120, 0], 108),
    "tree": eye([-330, 160, 1050], [160, -260, 0], 108),
}
PARTS = {"nucleus": "Cello", "membrane": "Symphony", "cytoplasm": ("Shaving", "even"), "sky": "Flukes"}
FLORA = [
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hops", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tarsier", "Space", 4), ("Tomopteris", "Time", 4), ("Lemur", "Mass", 3), ("Panda", "Charge", 2), ("Helix", "Mass", 4))]
HIVES = []
