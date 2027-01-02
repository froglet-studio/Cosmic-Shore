"""It is a pot and it has got a stone in it and that is the soup.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itonlywantsacarrot"
SEED = 3056
NAME = "It Is Nearly Ready but It Would Be Better with an Onion"
DESCRIPTION = "There is a very big pot, and there is a fire under it, and it is in the middle of the village. And there is a man, and he is stirring. And there is only water in it, and a stone. And everybody is looking out from behind their curtains, because they have all said that they have not got anything. They have shut all the cupboards. And he has a taste. And he says, mmm. That is a good one. It is a pity about the carrot. And somebody says, what carrot? And he says, no, no, it does not matter, it is lovely as it is. It is only that the last time there was a carrot. And there is a lady, and she goes in, and she comes back, and she has got a carrot. She says that she just found it. And then there is a man with an onion. And there is a bone, and there is some barley, and there is somebody's gran with a whole cabbage up her jumper. And they are all pushing. And it is the best soup that anybody ever had, and there are two hundred of them, and there is enough. And they are all saying, it is amazing, it was only a stone! And he takes it out, and he dries it, and he puts it in his pocket. And I said, that is a trick. And my grandad said, yes. But who was it on? They had all got soup in them."
SUBJECT = "stone soup folk tale, a cauldron on the village green, a traveller stirring, villagers bringing carrots and onions"
ORIGIN = {
    "maker": "everybody, only they do not know it",
    "today": "it is nearly ready",
    "needs": "an onion, and it is a pity about the carrot",
}
SOUP, THEM, POT = W.TEAMS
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
    prof = lambda v: (600 * math.sin(math.pi * (0.06 + 0.60 * v)) ** 0.8 + 30, -640 + 640 * v)
    m = 15
    for j in range(m):                                                       # there is a very big pot
        v = (j + 0.5) / m
        r, y = prof(v)
        r2, y2 = prof(min(1, v + 0.03))
        t = W.unit(P(r2 - r + 1e-6, y2 - y, 0))
        n = round(math.tau * r / 56)
        L = 1.0 * (math.hypot(prof((j + 1) / m)[0] - prof(j / m)[0], 640 / m))
        for i in range(n):
            g = math.tau * (i + 0.5 * (j % 2)) / n
            o = P(math.cos(g), 0, math.sin(g))
            fill(w, o * r + UP * y, o * t[1] - UP * t[0], o * t[0] + UP * t[1], (math.tau * r / n * 0.93, 14, L * 0.92), W.BLUE if j == 11 else POT, "a very big pot", 424, 1172)
    r, y = prof(1.0)
    ring(w, UP * (y + 14), UP, r + 26, 62, (66, 36), W.BLUE, "a very big pot")
    for e in (-1, 1):
        for i in range(12):
            g = math.pi * i / 11
            fill(w, P(e * (r + 40 + 120 * math.sin(g)), -40 - 60 + 95 * math.cos(g), 0), Z, P(e * math.cos(g), -math.sin(g) * 0.8, 0), (34, 34, 30), W.BLUE, "a very big pot", 424, 1172)
        for z in (-1, 1):
            for i in range(6):
                fill(w, P(e * (330 + 12 * i), -610 - 48 * i, z * (270 + 10 * i)), P(e, 0, z), UP, (50, 50, 45), POT, "a very big pot", 424, 1172)
    soup = lambda x, z: -70 + 16 * math.sin(x / 60 + z / 90) + 12 * math.cos(z / 50)
    for m2 in range(4):                                                      # and there is only water in it, and a stone
        rr = 434 + 50 * m2
        n = round(math.tau * rr / 52)
        for i in range(n):
            g = math.tau * (i + 0.5 * (m2 % 2)) / n
            x, z = rr * math.cos(g), rr * math.sin(g)
            fill(w, P(x, soup(x, z), z), UP, P(math.cos(g), 0, math.sin(g)), (math.tau * rr / n * 0.92, 14, 46), W.BLUE if (i + 2 * m2) % 7 == 0 else SOUP, "soup", 424, 1172)
    def carrot(c, a, L, dom, tip):
        a = W.unit(a)
        x, yy = W.tangent_pair(a)
        for i in range(6):
            rr = L * 0.17 * (1 - i / 6.5)
            for k in range(6):
                g = math.tau * k / 6
                o = x * math.cos(g) + yy * math.sin(g)
                fill(w, c + a * L * i / 6 + o * rr, o, a, (rr * 0.98, 12, L / 6 * 0.9), dom, "carrots", 424, 1172)
        for k in range(5):
            d = W.unit(-a + 0.6 * (x * math.cos(k * 1.26) + yy * math.sin(k * 1.26)))
            for i in range(3):
                fill(w, c + d * (22 + 27 * i), W.tangent_pair(d)[0], d, (12, 9, 25), tip, "carrots", 424, 1172)
    def onion(c, s, dom):
        for q in W.fibonacci(34):
            fill(w, c + q * s, q, W.tangent_pair(q)[0], (s * 0.52, 12, s * 0.52), W.BLUE if q[1] > 0.8 else dom, "onions", 424, 1172)
        for i in range(3):
            fill(w, c + UP * (s + 14 + 22 * i), Z, UP + X * 0.3 * (i - 1), (14, 14, 21), W.BLUE, "onions", 424, 1172)
    for k in range(11):                                                      # they are all pushing
        g = math.tau * k / 11 + 0.28
        a = P(math.cos(g), 0, math.sin(g))
        h = 170 + 210 * ((k * 0.618) % 1)
        c = a * 560 + UP * (h + 60)
        if k % 3 == 0:
            onion(c, 62, SOUP)
        elif k % 3 == 1:
            carrot(c, P(-0.5 * a[0], -1, -0.5 * a[2]), 210, SOUP, W.BLUE)
        else:
            for q in W.fibonacci(60):                                        # a whole cabbage
                fill(w, c + q * 84, q + W.tangent_pair(q)[1] * 0.35, W.tangent_pair(q)[0], (44, 9, 44), W.BLUE if q[1] < -0.6 else SOUP, "a cabbage", 424, 1172)
        if abs(a[0]) < 0.5 and a[2] < 0:
            continue
        man(w, a * 850 - UP * 740, UP, -a, THEM, 1.75, ((0.4, 1.25), (0.6, 1.2)), 0.35, hat=W.BLUE if k % 2 == 0 else None, part="everybody")
    c = P(-660, 60, -470)                                                    # and there is a man, and he is stirring
    f = W.unit(P(0.8, 0, 0.45))
    for i in range(9):
        for e in (-1, 1):
            fill(w, P(-770, -760 + 92 * i, -560) + P(0.45, 0, -0.8) * 60 * e, f, UP, (40, 30, 88), W.BLUE, "a ladder", 424, 1172)
        fill(w, P(-770, -760 + 92 * i, -560), f, P(0.45, 0, -0.8), (28, 28, 78), W.BLUE, "a ladder", 424, 1172)
    man(w, c + P(-60, -20, -50), UP, f, THEM, 2.2, ((0.9, 0.7), (0.75, 0.55)), 0.6, hat=True, part="he is stirring")
    s0, s1 = P(-500, 520, -420), P(-300, -90, -330)
    d = W.unit(s1 - s0)
    for i in range(20):
        fill(w, s0 + d * 34 * i, Z, d, (26, 26, 31), W.BLUE, "a spoon", 424, 1172)
    for k in range(26):                                                      # there is a fire under it
        g = math.tau * k / 26
        for i in range(4):
            q = P((430 - 26 * i) * math.cos(g + 0.14 * i), -870 + 56 * i, (430 - 26 * i) * math.sin(g + 0.14 * i))
            fill(w, q, P(math.cos(g), 0.3, math.sin(g)), UP + X * 0.4 * math.sin(k * 2 + i), (58 - 12 * i, 20, 53), W.BLUE if i == 3 else (POT if k % 2 else THEM), "a fire", 424, 1172)
    for k in range(9):                                                       # and it smells of it
        g = math.tau * k / 9
        for i in range(9):
            q = P((300 + 24 * i) * math.cos(g + 0.16 * i), 470 + 62 * i, (300 + 24 * i) * math.sin(g + 0.16 * i))
            if i % 2 == 0 or k % 3 == 0:
                fill(w, q, P(math.cos(g), 0, math.sin(g)), UP + P(-math.sin(g), 0, math.cos(g)) * 0.7, (34, 10, 56), W.BLUE, "steam", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he is stirring", "limb", "a spoon", "carrots", "onions", "a cabbage", "everybody", "a ladder", "soup", "a very big pot", "a fire", "steam")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 160, -1165], [0, -40, 0], 122),
    "above": eye([-260, 1000, -560], [0, 0, 0], 108),
    "him": eye([-260, 520, -960], [-480, 100, -300], 92),
    "fire": eye([240, -700, -1000], [0, -420, 0], 104),
}
PARTS = {"nucleus": "Crockery", "membrane": "Itiscoming", "cytoplasm": ("Carrot", "even"), "sky": "Apointtomake"}
FLORA = [
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lemon", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "ScaleTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Weta", "Time", 4), ("Diplodocus", "Space", 2), ("Kudu", "Charge", 2), ("Rupicola", "Mass", 4), ("Triceratops", "Mass", 2))]
HIVES = []
