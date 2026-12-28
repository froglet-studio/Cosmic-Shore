"""It is Rumpelstiltskin and he has put his foot through the floor.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "roundtheonefire"
SEED = 3085
NAME = "That Is Not Your Name"
DESCRIPTION = "It is all straw, and it is up to the ceiling. And there is a wheel, and there is a girl, and she has got to make it into gold or they will chop off her head. And it was her dad who said that she could! She never said it. And a little man came. And he did it for a necklace, and then he did it for a ring, and then she had not got anything. So he said, your baby. And she said yes, because she did not have one. It is easy to say it when there is not one. And then there was. And he said you can have three days, and if you know my name then you can keep it. And she did all of them, she did all of the names in the country. And somebody saw him in the wood, and he was hopping round a fire and singing it. He was so pleased that nobody knew! That is what did it. He told everyone, he told all of the trees. And he was so cross that his foot went through the floor. And my dad says that if you have got a secret, it is not hard to keep it. It is hard not to tell somebody that you have got one. And I would like to know what he wanted a baby for. He said that something alive is better than all of the gold."
SUBJECT = "Rumpelstiltskin, spinning straw into gold, guessing the name, dancing round the fire, foot through the floor"
ORIGIN = {
    "maker": "a miller, showing off",
    "today": "somebody has told her",
    "needs": "a new floor",
}
QUEEN, HIM, GOLD = W.TEAMS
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
    r2 = np.random.default_rng(4)
    for i in range(60):                                                      # there is a wheel
        g = math.tau * i / 60
        o = P(math.cos(g), math.sin(g), 0)
        for m in range(3):
            fill(w, o * (560 + 40 * m), Z, o, (math.tau * (560 + 40 * m) / 60 * 0.9, 9 if m != 1 else 9, 36), W.BLUE if m == 1 else QUEEN, "a wheel", 446, 1130)
        fill(w, o * 668, o, Z, (math.tau * 668 / 60 * 0.9, 12, 84), W.BLUE if i % 2 else GOLD, "a wheel", 446, 1130)
    for i in range(14):
        g = math.tau * (i + 0.5) / 14
        o = P(math.cos(g), math.sin(g), 0)
        for m in range(2):
            fill(w, o * (468 + 44 * m), Z, o, (30 + 12 * m, 30 + 12 * m, 41), W.BLUE if m else QUEEN, "a wheel", 446, 1130)
    for e in (-1, 1):
        for i in range(11):
            q = P(150 * e + 28 * e * i * 0.6, -300 - 45 * i, 150 + 20 * i)
            fill(w, q + P(280 * e, 0, 0), X, P(0.4 * e, -1, 0.3), (32, 32, 44), W.BLUE, "a wheel", 446, 1130)
    fl = [P(668 * math.cos(1.0), 668 * math.sin(1.0), 0), P(700, 420, -160), P(800, 160, -330), P(760, -80, -440)]      # and it is going to be gold
    tube(w, fl, [12, 11, 10, 9], GOLD, "some gold", 5, 34, None)
    for k in range(9):
        c = P(690 + 130 * (k % 3) - 30 * (k // 3), -520 + 118 * (k // 3), -470 + 150 * (k % 3))
        for m in range(5):
            r = (60, 30, 38, 30, 60)[m]
            n = max(8, round(math.tau * r / 26))
            for i in range(n):
                g = math.tau * i / n
                o = P(math.cos(g), 0, math.sin(g))
                fill(w, c + UP * (-44 + 22 * m) + o * r, o, UP, (math.tau * r / n * 0.9, 20, 20), W.BLUE if m in (0, 4) else GOLD, "some gold", 446, 1130)
    for k in range(330):                                                     # it is all straw, and it is up to the ceiling
        g = 2.05 + 1.75 * r2.random()
        r = 640 + 330 * r2.random()
        top = 420 * math.sin(math.pi * min(1, max(0, (g - 1.95) / 1.95))) ** 0.7
        y = -590 + (top + 260) * r2.random() ** 0.8
        q = P(r * math.cos(g), y, r * math.sin(g) * 0.9 - 60)
        d = W.unit(r2.normal(size=3) * P(1, 0.6, 1))
        fill(w, q, W.tangent_pair(d)[0], d, (16, 16, 105), GOLD if k % 4 else W.BLUE, "straw", 446, 1130)
    hc = P(40, -590, -700)                                                   # and he was so cross that his foot went through the floor
    for i in range(-19, 20):
        for j in range(-19, 20):
            x, z = 51 * i + (25 if j % 2 else 0), 51 * j
            q = P(x, -590, z)
            d = math.hypot(x - hc[0], z - hc[2])
            if np.linalg.norm(q) > 1090 or d < 92:
                continue
            ga = math.atan2(z - hc[2], x - hc[0])
            crack = abs(math.sin(ga * 4.5 + 0.3 * math.sin(d / 40))) < 0.17 and d < 420
            if crack:
                continue
            tilt = max(0, 1 - d / 240)
            o = P(math.cos(ga), 0, math.sin(ga))
            fill(w, q + UP * 60 * tilt * tilt, UP - o * 0.8 * tilt, X, (47, 5, 47), W.BLUE if (i + 2 * j) % 5 < 3 else QUEEN, "the floor", 446, 1130)
    f = W.unit(P(0.25, 0, -0.97))
    s = np.cross(UP, f)
    b = hc + UP * 150
    for q in W.fibonacci(90):
        belt = abs(q[1]) < 0.14
        fill(w, b + q * P(96, 104, 92), q, W.tangent_pair(q)[0], (37, 24, 37), GOLD if belt else HIM, "a little man", 446, 1130)
    tube(w, [b - UP * 80 + s * 34, b - UP * 170 + s * 30, b - UP * 270 + s * 26], [32, 27, 25], HIM, "a little man", 8, 34, lambda t, g: W.BLUE if int(t * 5) % 2 else HIM)
    tube(w, [b - UP * 66 - s * 44, b - UP * 40 - s * 150 + f * 60, b + UP * 40 - s * 200 + f * 130], [32, 28, 24], HIM, "a little man", 8, 32, lambda t, g: W.BLUE if int(t * 5) % 2 else HIM)
    fill(w, b + UP * 66 - s * 204 + f * 176, UP - s, f, (52, 30, 90), HIM, "a little man", 446, 1130)
    for e in (-1, 1):                                                        # he is pulling the other one
        tube(w, [b + UP * 70 + s * 84 * e, b + UP * 130 + s * 190 * e, b + UP * 260 + s * 220 * e], [27, 25, 22], HIM, "a little man", 7, 32, None)
        for i in range(4):
            fill(w, b + UP * (300 + 4 * i) + s * (220 * e + 17 * (i - 1.5)), f, UP + s * 0.2 * (i - 1.5), (14, 16, 44), W.BLUE, "a little man", 446, 1130)
    h = b + UP * 172
    for q in W.fibonacci(70):
        fill(w, h + q * 76, q, W.tangent_pair(q)[0], (30, 12, 30), W.BLUE if q @ f > 0.15 else HIM, "a little man", 446, 1130)
    for e in (-1, 1):
        n = W.unit(f + s * 0.42 * e + UP * 0.2)
        fill(w, h + n * 88, n, UP, (20, 12, 24), HIM, "a little man", 446, 1130)
        n = W.unit(f + s * 0.42 * e + UP * 0.52)
        fill(w, h + n * 90, n, s * e + UP * 0.6, (13, 14, 42), GOLD, "a little man", 446, 1130)
        fill(w, h + s * 96 * e + UP * 10, f, s * e + UP * 0.8, (28, 13, 54), HIM, "a little man", 446, 1130)
    fill(w, h + f * 94 - UP * 26, f, UP, (44, 13, 24), HIM, "a little man", 446, 1130)
    for m in range(7):
        r = 60 - 8 * m
        for i in range(max(5, round(math.tau * r / 26))):
            g = math.tau * i / max(5, round(math.tau * r / 26))
            o = P(math.cos(g), 0, math.sin(g))
            fill(w, h + UP * (54 + 26 * m) + s * 2.4 * m * m + o * r, o, UP, (math.tau * r / max(5, round(math.tau * r / 26)) * 0.92, 11, 24), GOLD if m == 0 else HIM, "a little man", 446, 1130)
    for m in range(6):                                                       # and a beard
        for i in range(-(5 - m) // 2, (5 - m) // 2 + 1):
            fill(w, h + f * (84 + 4 * m) - UP * (56 + 22 * m) + s * 21 * i, f, UP, (18, 12, 24), W.BLUE if (i + m) % 2 else GOLD, "a little man", 446, 1130)
    c = P(-440, -580, -640)                                                  # and you can keep it
    f = W.unit(P(0.75, 0, -0.55))
    s = np.cross(UP, f)
    man(w, c, UP, f, QUEEN, 2.25, ((0.75, 0.05), (0.75, 0.05)), 0.0, part="the queen")
    for m in range(6):
        r = 168 - 19 * m
        n = round(math.tau * r / 40)
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n
            v = f * math.cos(a) + s * math.sin(a)
            fill(w, c + UP * (36 + 38 * m) + v * r, v + UP * 0.42, UP - v * 0.42, (math.tau * r / n * 0.92, 7, 39), W.BLUE if m in (0, 3) else QUEEN, "the queen", 446, 1130)
    for i in range(9):
        a = math.tau * i / 9
        v = f * math.cos(a) + s * math.sin(a)
        fill(w, c + UP * 478 + v * 50, v, UP, (32, 13, 46 if i % 2 else 28), GOLD, "the queen", 446, 1130)
    bb = c + f * 128 + UP * 300
    for q in W.fibonacci(48):
        fill(w, bb + s * q[0] * 100 + UP * q[1] * 50 + f * q[2] * 50, s * q[0] / 100 + UP * q[1] / 50 + f * q[2] / 50, s, (26, 12, 30), W.BLUE, "a baby", 446, 1130)
    for q in W.fibonacci(22):
        fill(w, bb + s * 122 + UP * 22 + q * 38, q, W.tangent_pair(q)[0], (22, 11, 22), HIM if q[1] > 0.4 else W.BLUE, "a baby", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a little man", "a baby", "the queen", "limb", "some gold", "the floor", "a wheel", "straw")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -40, 0], 124),
    "him": eye([120, -120, -1165], [40, -340, -700], 88),
    "queen": eye([-300, -60, -1130], [-420, -300, -620], 90),
    "gold": eye([1060, -40, -420], [500, -240, -100], 100),
}
PARTS = {"nucleus": "Swordinstone", "membrane": "Goldenallover", "cytoplasm": ("Ring", "even"), "sky": "Undercroft"}
FLORA = [
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Phyllosoma", "Mass", 4), ("Anteater", "Time", 4), ("VelvetWorm", "Space", 4), ("Latimeria", "Charge", 4), ("StickInsect", "Space", 4))]
HIVES = []
