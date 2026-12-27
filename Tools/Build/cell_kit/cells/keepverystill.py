"""It is a boy and he has got an apple on his head.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "keepverystill"
SEED = 3095
NAME = "He Had Got a Second One"
DESCRIPTION = "There was a hat on a pole. And you had to bow to it! It was only a hat, and it was the bad man's. And there was a man from up the mountain, and he had come to do some shopping with his little boy, and he did not bow. And he was the best at shooting in all of the country. So the bad man got an apple. And he put it on the boy, and he said go on then. And they paced it out. And the boy said, I will not move, dad. And he shut his eyes. No, he did not shut them. He looked at his dad. And it went right through the middle. And everybody cheered. And the bad man said, why did you take two arrows? And he said, if I had hit him then the other one was for you. And that is how they got a country. And my uncle does arrows. He says that you do not look at the arrow and you do not look at the apple. You look at one little spot on the apple, and then you have already done it. And he says an arrow bends. It goes round the bow like a fish! And they do not know if there was a man. They only know that there was an apple. But they all still know what they would have done about the hat."
SUBJECT = "William Tell shooting the apple off his son's head, crossbow, hat on a pole, Gessler, archer's paradox"
ORIGIN = {
    "maker": "somebody who would not bow to a hat",
    "today": "he said, I will not move, dad",
    "needs": "one arrow, and he has got two",
}
LEAF, HIM, APPLE = W.TEAMS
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


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    for j in range(25):                                                      # it is an apple
        el = -1.42 + 0.118 * j
        n = max(6, round(math.tau * 540 * math.cos(el) / 72))
        for i in range(n):
            g = math.tau * (i + 0.5 * (j % 2)) / n
            q = P(math.cos(el) * math.cos(g), math.sin(el), math.cos(el) * math.sin(g))
            r = 540 * (1 + 0.05 * math.sin(el) - 0.13 * max(0, math.sin(el)) ** 12 + 0.02 * math.cos(5 * g) * (q[1] < -0.5))
            o = q * r * P(1.05, 0.96, 1.05)
            if q[2] < -0.30 and (q[0] / 0.80) ** 2 + ((q[1] - 0.02) / 0.74) ** 2 < 1:
                continue
            shine = abs(g - 3.9) < 0.22 and 0.1 < el < 0.9
            fill(w, o, q, UP - q * q[1], (68, 6, 59), W.BLUE if shine or (i * 7 + j * 5) % 17 == 0 else APPLE, "an apple", 446, 1130)
    for i in range(40):                                                      # and one bite of white round the edge
        a = math.tau * i / 40
        o = P(0.80 * math.cos(a), 0.02 + 0.74 * math.sin(a), 0)
        z = -math.sqrt(max(0.02, 1 - o[0] ** 2 - o[1] ** 2))
        q = W.unit(o + Z * z)
        fill(w, q * 520, q, P(-math.sin(a), math.cos(a), 0), (30, 40, 74), W.BLUE, "an apple", 446, 1130)
    for i in range(6):
        fill(w, P(10 + 5 * i * i, 480 + 48 * i, 0), X, UP + X * 0.2 * i, (32, 32, 47), HIM, "a stalk", 446, 1130)
    for i in range(10):
        hw = 96 * math.sin(math.pi * (0.08 + 0.88 * i / 9))
        c = P(110 + 42 * i, 640 + 70 * math.sin(i / 3.0), -40 - 12 * i)
        for h in range(-2, 3):
            fill(w, c + Z * hw * h / 2.5 + UP * -abs(h) * 9, UP + Z * 0.2 * h, X, (hw / 2.5 * 0.92, 12, 40), W.BLUE if h == 0 else LEAF, "a leaf", 446, 1130)
    bc = P(0, -955, -300)                                                   # and he put it on the boy
    man(w, bc, UP, -Z, HIM, 1.95, ((0.05, -0.8), (0.05, -0.8)), 0.0, part="a boy")
    hd = bc + UP * 1.95 * 184
    for e in (-1, 1):
        fill(w, hd + P(24 * e, 5, -64), -Z, UP, (16, 12, 22), HIM, "a boy", 446, 1130)
        fill(w, hd + P(26 * e, 26, -62), -Z, X, (10, 12, 26), HIM, "a boy", 446, 1130)
        for m in range(4):
            fill(w, bc + P(34 * e, 280 - 34 * m, -62), -Z, UP, (16, 13, 32), W.BLUE, "a boy", 446, 1130)
    fill(w, hd + P(0, -25, -64), -Z, X, (12, 12, 26), HIM, "a boy", 446, 1130)
    y0, x0 = 30, 0                                                           # and it went right through the middle
    a0, a1 = P(880, 250, -560), P(-760, -120, 480)
    d = W.unit(a1 - a0)
    L = np.linalg.norm(a1 - a0)
    x, y = W.tangent_pair(d)
    for i in range(int(L / 46)):
        q = a0 + d * (46 * i + 23)
        if np.linalg.norm(q) < 470:
            continue
        fill(w, q, x, d, (26, 26, 43), W.BLUE if i % 4 else HIM, "an arrow", 446, 1130)
    for m in range(3):
        for i in range(5):
            g = math.tau * m / 3 + 0.4
            v = x * math.cos(g) + y * math.sin(g)
            fill(w, a0 + d * (10 + 42 * i) + v * (44 + 5 * (4 - i)), np.cross(d, v), d - v * 0.35, (60, 11, 39), HIM if i % 2 else W.BLUE, "an arrow", 446, 1130)
    for i in range(4):
        for h in (-1, 1):
            fill(w, a1 + d * (20 + 32 * i) + y * h * (34 - 9 * i), x, d - y * h * 0.8, (38, 15, 40), HIM, "an arrow", 446, 1130)
    c = P(620, -700, -560)                                                   # he looked at his dad
    f = W.unit(P(-0.72, 0, 0.42))
    man(w, c, UP, f, HIM, 2.35, ((1.0, 0.30), (0.75, 0.22)), 0.7, hat=LEAF, part="his dad")
    s = np.cross(UP, f)
    b = c + UP * 2.35 * 150 + f * 60
    for i in range(7):
        fill(w, b + f * (28 * i), UP, f, (30 if i < 4 else 24, 26, 27), W.BLUE if i == 3 else HIM, "a crossbow", 446, 1130)
    for i in range(13):
        a = -1.05 + 2.10 * i / 12
        fill(w, b + f * (150 + 60 * math.cos(a) - 40) + s * 190 * math.sin(a), UP, s * math.cos(a) - f * 0.32 * math.sin(a), (20, 22, 32), LEAF, "a crossbow", 446, 1130)
    for i in range(5):                                                       # why did you take two
        fill(w, c + UP * (190 + 36 * i) - f * 86 + s * 30, f, UP, (11 if i < 4 else 30, 13, 34), APPLE if i == 4 else W.BLUE, "the second one", 446, 1130)
    c = P(-660, -740, -440)                                                  # there was a hat on a pole
    for i in range(16):
        fill(w, c + UP * (20 + 44 * i), Z, UP, (22, 22, 41), W.BLUE if i % 4 == 0 else LEAF, "a hat on a pole", 446, 1130)
    t = c + UP * 730
    for m in range(3):
        r = (150, 104, 60)[m]
        n = round(math.tau * r / 44)
        for i in range(n):
            g = math.tau * i / n
            v = P(math.cos(g), 0, math.sin(g))
            fill(w, t + v * r, UP + v * 0.15, v, (math.tau * r / n * 0.92, 14, 43), HIM if m else W.BLUE, "a hat on a pole", 446, 1130)
    for m in range(3):
        for i in range(10):
            g = math.tau * i / 10
            v = P(math.cos(g), 0, math.sin(g))
            fill(w, t + UP * (26 + 36 * m) + v * (70 - 8 * m), v, UP, (39 - 3 * m, 13, 34), W.BLUE if m == 0 else HIM, "a hat on a pole", 446, 1130)
    for i in range(6):
        fill(w, t + P(76 + 24 * i, 60 + 40 * i - 5 * i * i, 0), Z, X * 0.8 + UP * (1 - 0.3 * i), (30 - 2 * i, 12, 40), APPLE, "a hat on a pole", 446, 1130)
    for k in range(5):                                                       # and you had to bow to it
        a = 0.3 + 1.1 * k
        q = c + P(200 * math.cos(a), 0, 190 * math.sin(a))
        if np.linalg.norm(q) > 1070:
            q = q * 1070 / np.linalg.norm(q)
        f2 = W.unit(P(c[0] - q[0], 0, c[2] - q[2]))
        man(w, q, UP + f2 * 0.9, f2, LEAF if k % 2 else APPLE, 1.0, ((0.3, -0.6), (0.3, -0.6)), 0.0, part="people bowing")
    for i in range(-18, 19):
        for j in range(-18, 19):
            x1, z1 = 54 * i, 56 * j
            q = P(x1, -962 + 0.00047 * (x1 * x1 + (z1 + 200) ** 2), z1)
            if np.linalg.norm(q) > 1100 or math.hypot(x1, z1 + 300) < 60:
                continue
            fill(w, q, UP - P(x1, 0, z1 + 200) * 0.00094, X, (51, 9, 53), W.BLUE if (i + 2 * j) % 4 else LEAF, "the square", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a boy", "limb", "an arrow", "the second one", "a crossbow", "his dad", "people bowing", "a hat on a pole", "a stalk", "a leaf", "an apple", "the square")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -60, 0], 124),
    "boy": eye([-140, -560, -960], [0, -700, -300], 92),
    "dad": eye([900, -140, -720], [420, -320, -400], 94),
    "hat": eye([-1000, 60, -540], [-520, -200, -360], 96),
}
PARTS = {"nucleus": "Shields", "membrane": "Weathercocks", "cytoplasm": ("Shaving", "even"), "sky": "Sierra"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Bee", "Mass", 3), ("Swift", "Space", 4), ("Hare", "Time", 3))]
HIVES = []
