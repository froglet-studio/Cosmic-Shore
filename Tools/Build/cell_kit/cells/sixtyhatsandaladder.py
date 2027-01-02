"""It is a shop and it is on one man and he can not sit down.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sixtyhatsandaladder"
SEED = 3046
NAME = "He Has Got the Shop On"
DESCRIPTION = "He is a man, and he is selling brooms. And he has got all of them. He has got brooms sticking out of his back like a peacock, and he has got feather dusters, pink ones, in a big ball, and there are sieves on his elbows, and buckets, and there are baskets inside of baskets, and a mop. And in the middle of it there are two feet, and they are going along. And you can hear him before you can see him. He has got a song. It is only got one word in it. And I said, how does he get on the bus? And my auntie said, he does not. He walks it. And he comes on Fridays, and he starts at the top of the hill in the morning, when he is as wide as the road, and the cars have to wait. And he gets thinner. Everybody has a bit off him. By the time that he gets to the bottom he is only a man with a stool. And then he sits on it. And my auntie always gets the thing that is on the bottom, that is holding everything up, and he is quite cross, and he has to put it all down. And she gives him a cup of tea. And she has got nine brooms. They are all in the cupboard. I said, why have you got nine? And she said, he was tired."
SUBJECT = "a street vendor carrying a mountain of brooms, dusters, baskets and buckets on the back, street cry"
ORIGIN = {
    "maker": "a man at the top of the hill, in the morning",
    "today": "he is as wide as the road, and the cars have to wait",
    "needs": "a cup of tea and a sit down",
}
BROOMS, DUSTERS, TINS = W.TEAMS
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
    F = P(0, 0, -1)
    def broom(a, d, L, dom, kind):                                           # he has got brooms sticking out of his back like a peacock
        d = W.unit(d)
        s = W.unit(np.cross(d, Z) + 0.001 * UP)
        n = round(L / 34)
        for i in range(n):
            fill(w, a + d * (34 * i + 17), Z, d, (18, 18, 32), W.BLUE if i % 5 else dom, "sticks", 424, 1172)
        c = a + d * (34 * n)
        if kind == 0:                                                        # a flat one
            for j in range(7):
                for i in range(4):
                    fill(w, c + d * (18 + 38 * i) + s * (j - 3) * (22 + 5 * i), Z + s * 0.1 * (j - 3), d + s * 0.13 * (j - 3), (21 + 4 * i, 30, 36), W.BLUE if i == 1 else dom, "brooms", 424, 1172)
        elif kind == 1:                                                      # feather dusters, pink ones, in a big ball
            for q in W.fibonacci(40):
                fill(w, c + d * 80 + q * 78, W.tangent_pair(q)[0], q, (30, 11, 62), dom, "feather dusters", 424, 1172)
        else:                                                                # and a mop
            for j in range(12):
                g = math.tau * j / 12
                o = s * math.cos(g) + Z * math.sin(g)
                for i in range(6):
                    fill(w, c + o * (18 + 17 * i) + d * (24 + 20 * i - 4.6 * i * i), o, o + d * (1 - 0.46 * i), (20, 14, 25), W.BLUE if j % 3 == 0 else dom, "a mop", 424, 1172)
    for k in range(27):
        g = math.radians(-24 + 228 * k / 26)
        o = P(math.cos(g), math.sin(g), 0)
        lay = k % 3
        a = o * 455 + Z * (120 + 110 * lay)
        kind = (0, 1, 0, 2, 0, 1)[k % 6]
        broom(a, o + Z * 0.10 * (lay - 1), (330, 400, 240)[lay] * (1.0 if kind != 1 else 0.88), (BROOMS, DUSTERS, BROOMS, BROOMS, BROOMS, DUSTERS)[k % 6], kind)
    def tub(c, ax, r, L, dom, part, weave=False):                            # and buckets, and there are baskets inside of baskets
        ax = W.unit(ax)
        x, y = W.tangent_pair(ax)
        m = max(2, round(L / 42))
        for j in range(m):
            rr = r * (0.76 + 0.24 * (j + 0.5) / m)
            n = max(9, round(math.tau * rr / 40))
            for i in range(n):
                g = math.tau * (i + 0.5 * (j % 2)) / n
                o = x * math.cos(g) + y * math.sin(g)
                fill(w, c + ax * (42 * j) + o * rr, o - ax * 0.2, ax + o * 0.2, (math.tau * rr / n * 0.9, 14, 39), (W.BLUE if (i + j) % 2 else dom) if weave else (W.BLUE if j == m - 1 else dom), part, 424, 1172)
        for rr in (r * 0.2, r * 0.52):
            n = max(3, round(math.tau * rr / 40))
            for i in range(n):
                g = math.tau * i / n
                o = x * math.cos(g) + y * math.sin(g)
                fill(w, c - ax * 24 + o * rr, ax, o, (math.tau * rr / n * 0.9, 12, r * 0.3), dom, part, 424, 1172)
        for i in range(11):
            g = math.pi * i / 10
            fill(w, c + ax * (42 * m + r * 0.7 * math.sin(g)) + x * r * math.cos(g), y, x * -math.sin(g) + ax * math.cos(g), (13, 13, r * 0.28), W.BLUE, part, 424, 1172)
    for k in range(9):
        g = math.radians(-62 + 304 * k / 8) if False else math.radians((-38, -12, 192, 218, 24, 156, -56, 236, 60)[k])
        o = P(math.cos(g), math.sin(g), 0)
        c = o * 505 + F * (150 + 60 * (k % 2))
        if k % 3 == 2:
            tub(c, o * 0.7 + F * 0.7, 96, 130, BROOMS, "baskets", True)
        else:
            tub(c, o * 0.8 + F * 0.6, 88, 150, TINS, "buckets")
    for e in (-1, 1):                                                        # there are sieves on his elbows
        for k in range(3):
            c = P(e * (520 + 84 * k), -330 - 70 * k, -200 + 40 * k)
            ax = W.unit(P(e, 0.2, -0.6))
            for m in range(2):
                ring(w, c + ax * 24 * m, ax, 132 - 10 * k, 22, (12, 22), TINS if m else W.BLUE, "sieves")
            x, y = W.tangent_pair(ax)
            for i in range(-3, 4):
                half = math.sqrt(max(0, 120 ** 2 - (34 * i) ** 2))
                for j in range(5):
                    t = -half + (j + 0.5) * 2 * half / 5
                    fill(w, c + x * 34 * i + y * t, ax, y, (7, 8, 2 * half / 5 * 0.9), W.BLUE, "sieves", 424, 1172)
    hd = P(0, -480, -300)                                                    # you can hear him before you can see him
    for q in W.fibonacci(120):
        if (q @ W.unit(P(0, -0.35, -1))) > 0.93:
            continue
        fill(w, hd + q * P(96, 110, 98), q, W.tangent_pair(q)[0], (34, 14, 34), W.BLUE if q[2] < -0.2 and q[1] < 0.6 else DUSTERS, "him", 424, 1172)
    for e in (-1, 1):
        fill(w, hd + P(36 * e, 24, -98), Z, UP, (18, 16, 18), TINS, "him", 424, 1172)
    ring(w, hd + P(0, -36, -96), Z, 26, 9, (12, 16), TINS, "him")
    for m in range(4):
        ring(w, hd + UP * (66 + 12 * m) * 1.0, UP, (112, 92, 86, 70)[m], (19, 16, 14, 11)[m], (15, 26), BROOMS if m else W.BLUE, "his hat", (0.9, 0.2, 0.2, 0.5)[m])
    tube(w, [P(0, -580, -240), P(0, -680, -220), P(0, -780, -220)], [104, 122, 112], DUSTERS, "him", 15, 42)
    for e in (-1, 1):                                                        # and in the middle of it there are two feet, and they are going along
        go_ = 110 * e
        tube(w, [P(52 * e, -790, -220), P(60 * e, -870, -220 - 0.7 * go_), P(62 * e, -985, -220 - go_)], [56, 48, 42], TINS, "two feet", 10, 36)
        for i in range(4):
            fill(w, P(62 * e, -1024, -200 - go_ - 34 * i), UP, Z, (66 - 6 * i, 36, 32), W.BLUE, "two feet", 424, 1172)
        tube(w, [P(104 * e, -600, -230), P(250 * e, -560, -260), P(400 * e, -420, -230)], [42, 38, 34], DUSTERS, "him", 9, 36, lambda u, g: W.BLUE if u > 1.7 else DUSTERS)
    for k in range(4):                                                       # it has only got one word in it
        r = 170 + 74 * k
        for i in range(11 + 2 * k):
            g = -math.pi / 2 + (i / (10 + 2 * k) - 0.5) * 1.3
            q = hd + P(r * math.cos(g), -40, -100 + r * math.sin(g) * 1.0)
            fill(w, q, P(math.cos(g), 0, math.sin(g)), P(-math.sin(g), 0, math.cos(g)), (15 + 3 * k, 13, 20), W.BLUE if k % 2 else TINS, "a song", 424, 1172)
    for i in range(-9, 10):                                                  # he starts at the top of the hill
        for j in range(-15, 13):
            x, z = 57 * i, 57 * j
            y = -1062 + 0.00020 * 0 * z * z
            fill(w, P(x, y, z), UP, X, (54, 12, 54), W.BLUE if i == 0 and j % 3 else TINS, "the road", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his hat", "him", "two feet", "a song", "sieves", "buckets", "baskets", "feather dusters", "a mop", "brooms", "sticks", "the road")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-30, -20, -1165], [0, 0, 0], 122),
    "him": eye([-420, -760, -760], [0, -500, -260], 100),
    "side": eye([-1020, 260, -520], [0, 0, 0], 108),
    "back": eye([260, 320, 1080], [0, 60, 0], 110),
}
PARTS = {"nucleus": "Itisgreener", "membrane": "Heiscomingdown", "cytoplasm": ("Wonkywheel", "even"), "sky": "Doyoumind"}
FLORA = [
    {"species": "Muguet", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mouse", "Mass", 4), ("Echidna", "Mass", 3), ("Koala", "Space", 2), ("Hedgehog", "Time", 2), ("Fox", "Time", 2))]
HIVES = []
