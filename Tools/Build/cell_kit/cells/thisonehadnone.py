"""It is a foot and there are pigs on it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thisonehadnone"
SEED = 3111
NAME = "He Did Not Go There to Buy Anything"
DESCRIPTION = "This one went to market. And this one stayed at home, and that one had roast beef, and this one had not got any. And the last one went wee wee wee all the way home, and that is where you get tickled, it goes right up to your arm. And I always thought that he had a basket. I thought that he went to the market and he got some apples. And my cousin has got a farm and she said, why do you think a pig goes to market. And I did not like it after that. And I do not know why that one is having beef either. And you have to have somebody else to do it. It does not work if you do it to yourself, your head knows that it is coming and it turns it down. And you do not know which toe it is, not really. They did it with grown ups. They had to shut their eyes, and somebody touched one toe with a pencil and they said which. And they got the big one right, and they got the little one right. And in the middle they were hopeless. They said it was the next one along. And some of them were sure that they had got a toe missing! They had to look. So he is not the only one who does not know what is going on. You have had them for your whole life, and there are three of them in the middle and you could not say who had the beef."
SUBJECT = "This little piggy went to market, toe game, tickling yourself, telling which toe was touched, toe agnosia"
ORIGIN = {
    "maker": "five pigs, and one of them had been told",
    "today": "they are all on the wrong toe if you ask it with its eyes shut",
    "needs": "somebody else to do it",
}
THINGS, PIG, FOOT = W.TEAMS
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


def sit(w, c, f, dom, k, arms, part, face=True):
    """Somebody sitting down, legs over the edge. c is the seat."""
    f = W.unit(np.array(f, float))
    s = np.cross(UP, f)
    w.part = part
    T.limb(w, [c + UP * 12 * k, c + UP * 46 * k, c + UP * 84 * k], 27 * k, dom, 20 * k)
    for j, e in enumerate((-1, 1)):
        T.limb(w, [c + s * 15 * k * e + UP * 12 * k, c + (s * 17 * e + f * 58) * k + UP * 12 * k, c + (s * 18 * e + f * 66) * k - UP * 52 * k], 13 * k, dom, 19 * k)
        x, y = arms[j]
        T.limb(w, [c + (s * 30 * e + UP * 78) * k, c + (s * 44 * e + f * 26 * x + UP * (62 + 34 * y)) * k, c + (s * 44 * e + f * 66 * x + UP * (76 + 66 * y)) * k], 10 * k, dom, 18 * k)
    hd = c + UP * 124 * k + f * 3 * k
    for q in W.fibonacci(34):
        w.plate(hd + q * 29 * k, q, W.tangent_pair(q)[0], (17 * k, 11, 17 * k), W.BLUE if q @ f > 0.2 else dom)
    for e in (-1, 1):
        w.plate(hd + (f * 31 + s * 11 * e + UP * 5) * k + f * 6, f, s, (9 * k, 11, 9 * k), dom)
    return hd


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    toes = [(-440, 510, 196), (-130, 650, 138), (120, 650, 124), (345, 580, 112), (530, 470, 104)]       # it is a foot
    def half(v):
        return 250 + 60 * math.sin(math.pi * v) * 0 + 170 * v ** 1.5 - 70 * math.sin(math.pi * v)
    G = 54
    for i in range(-11, 12):
        for j in range(-19, 10):
            x, y = G * i, G * j
            v = (y + 960) / 1330
            if not 0 < v < 1:
                continue
            hw = half(v) * 1.85 * math.sqrt(max(0.0, 1 - max(0, (0.16 - v) / 0.16) ** 2)) * math.sqrt(max(0.0, 1 - max(0, (v - 0.86) / 0.17) ** 2))
            mid = -30 + 46 * math.sin(math.pi * v)
            if abs(x - mid) > hw or math.hypot(x, y) < 452:
                continue
            e = abs(x - mid) / hw
            line = abs(y + 520 - 0.12 * x) < 27 or abs(math.hypot(x + 520, y - 80) - 470) < 26
            for z, n in ((-150 + 210 * e ** 3, -1), (210 - 140 * e ** 3, 1)):
                fill(w, P(x, y, z), P(1.1 * (x - mid) / hw * e, 0, n), UP, (52, 6, 52), W.BLUE if line and n < 0 else FOOT, "a foot", 446, 1130)
    for i in range(52):
        a = math.tau * i / 52
        o = P(math.cos(a), math.sin(a), 0)
        fill(w, o * 484 - Z * 170, o - Z, P(-math.sin(a), math.cos(a), 0), (44, 20, 54), W.BLUE if i % 4 == 0 else PIG, "it tickles", 446, 1130)
    for k, (x, y, r) in enumerate(toes):
        for q in W.fibonacci(int(12.6 * (r / 42) ** 2)):
            if q[1] < -0.86:
                continue
            nail = q[2] > 0.5 and q[1] > 0.1
            fill(w, P(x, y, 10) + q * r * P(0.92, 1.1, 0.95), q, UP - q * q[1] + X * 0.01, (43, 13, 43), W.BLUE if nail or (q[2] < -0.8) else FOOT, "its toes", 446, 1130)
    def pig(c, f, k, part, stand=True):                                      # and there are pigs on it
        f = W.unit(f); s = np.cross(UP, f)
        for q in W.fibonacci(int(66 * k)):
            fill(w, c + (f * q[0] * 66 + UP * q[1] * 50 + s * q[2] * 50) * k, f * q[0] / 66 + UP * q[1] / 50 + s * q[2] / 50, UP + f * 0.01, (24 * k ** 0.5, 12, 24 * k ** 0.5), W.BLUE if q[1] < -0.55 else PIG, part, 446, 1130)
        h = c + (f * 78 + UP * 30) * k
        for q in W.fibonacci(30):
            fill(w, h + q * 40 * k, q, W.tangent_pair(q)[0], (23 * k, 11, 23 * k), PIG, part, 446, 1130)
        for m in range(2):
            fill(w, h + f * (46 + 12 * m) * k - UP * 6 * k, f, UP, ((38 - 6 * m) * k, 14, (30 - 4 * m) * k), W.BLUE if m else PIG, part, 446, 1130)
        for e in (-1, 1):
            fill(w, h + (UP * 44 + s * 27 * e) * k, f, UP + s * e * 0.5, (24 * k, 10, 28 * k), PIG, part, 446, 1130)
            fill(w, h + (f * 36 + UP * 12 + s * 22 * e) * k, f, UP, (10 * k, 14, 13 * k), THINGS, part, 446, 1130)
            for d in (-1, 1):
                for m in range(2):
                    fill(w, c + (f * 38 * d + s * 26 * e - UP * (54 + 20 * m)) * k, f, UP, (17 * k, 17 * k, 18 * k), W.BLUE if m else PIG, part, 446, 1130)
        for i in range(5):
            a = 1.2 * i
            fill(w, c - f * (70 + 8 * i) * k + (UP * (14 + 12 * math.sin(a)) + s * 12 * math.cos(a)) * k, f, UP * math.cos(a) - s * math.sin(a), (8, 8, 15), PIG, part, 446, 1130)
        return h, f, s
    h, f, s = pig(P(-560, 800, -60), P(-0.75, 0, -0.66), 1.6, "this one went to market")      # he did not have a basket
    b = P(-590, 700, -230)
    for i in range(-3, 4):                                                   # that is the market
        for j in range(3):
            fill(w, P(-840 + 44 * i, 560 + 34 * j, -330 - 34 * j + 60), UP + Z * -0.5, X, (38, 10, 41), THINGS if i % 2 else W.BLUE, "the market", 446, 1130)
        fill(w, P(-840 + 44 * i, 380, -300), UP, X, (70, 20, 41), THINGS, "the market", 446, 1130)
        for q in W.fibonacci(10):
            fill(w, P(-840 + 44 * i, 418, -310) + q * 17, q, W.tangent_pair(q)[0], (16, 9, 16), FOOT if i % 2 else PIG, "the market", 446, 1130)
    for e in (-1, 1):
        for i in range(6):
            fill(w, P(-840 + 146 * e, 330 + 40 * i, -290), Z, UP, (18, 18, 38), W.BLUE, "the market", 446, 1130)
    pig(P(-130, 870, -90), P(-0.2, 0, -1), 1.25, "this one stayed at home")   # and this one stayed at home
    for i in range(-3, 4):
        for h in range(4):
            fill(w, P(-130 + 44 * i, 935 + (3 - abs(i)) * 38 , 60 - 46 * h + 40), UP + X * 0.86 * np.sign(i), X - UP * 0.86 * np.sign(i), (43, 12, 56), THINGS if (i + h) % 3 else W.BLUE, "home", 446, 1130)
    for e in (-1, 1):
        for i in range(4):
            fill(w, P(-130 + 122 * e, 820 + 34 * i, 60), X, UP, (90, 12, 32), THINGS if i % 2 else W.BLUE, "home", 446, 1130)
    h, f, s = pig(P(135, 855, -100), P(0.25, 0, -1), 1.15, "this one had roast beef")      # and I do not know why
    o = P(170, 745, -330)
    for i in range(14):
        a = math.tau * i / 14
        v = P(math.cos(a), 0, math.sin(a))
        fill(w, o + v * 62, UP - v * 0.3, v, (27, 9, 40), W.BLUE, "roast beef", 446, 1130)
    for q in W.fibonacci(26):
        if q[1] > -0.4:
            fill(w, o + UP * 32 + q * P(48, 32, 36), q, X + UP * 0.01, (20, 11, 20), THINGS if q[0] > 0.6 else FOOT, "roast beef", 446, 1130)
    pig(P(385, 770, -100), P(0.2, -0.1, -1), 1.1, "this one had none")
    h, f, s = pig(P(700, 600, -220), P(0.86, 0.1, -0.5), 1.3, "wee wee wee")            # all of the way home
    for i in range(9):
        for e in (-1, 1):
            q = h - f * 20 * i + s * e * (44 + 11 * i) + UP * (24 + 26 * math.sin(0.5 * i) - 3.4 * i * i * 0.6)
            fill(w, q, s, f - UP * 0.4, (14, 16, 22), THINGS if i % 2 else W.BLUE, "wee wee wee", 446, 1130)
    p0, p1 = P(860, -420, -420), P(500, -330, -330)                          # you have to have somebody else to do it
    qd = W.unit(P(-0.86, 0.38, 0.10))
    for i in range(22):
        c = P(980, -620, -250) * 0.93 + qd * 30 * i
        fill(w, c, Z, qd, (13, 13, 29), W.BLUE, "a feather", 446, 1130)
        if i > 4:
            for e in (-1, 1):
                b = W.unit(np.cross(Z, qd) * e + qd * 0.75)
                L = 120 * math.sin(math.pi * min(1, (i - 4) / 18)) ** 0.6 + 12
                for m in range(3):
                    fill(w, c + b * (L / 3 * (m + 0.6)), Z + 0.15 * e * qd, b, (24, 9, max(14, L / 3)), PIG if m == 2 else THINGS, "a feather", 446, 1130)
    c = P(-690, -560, -420)                                                  # they had to shut their eyes
    hd = sit(w, c, W.unit(P(0.5, 0, -0.86)), THINGS, 1.8, ((0.5, 0.95), (0.6, 0.95)), "a grown up")
    for i in range(-2, 3):
        fill(w, c + X * 46 * i - UP * 24, UP, X, (120, 30, 43), W.BLUE if i % 2 else PIG, "a grown up", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "roast beef", "this one went to market", "this one stayed at home", "this one had roast beef", "this one had none", "wee wee wee", "home", "the market", "a feather", "limb", "a grown up", "its toes", "it tickles", "a foot")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pigs": eye([60, 760, -1040], [0, 760, -100], 92),
    "market": eye([-900, 640, -760], [-500, 640, -150], 84),
    "back": eye([420, 420, 1060], [0, 120, 0], 106),
}
PARTS = {"nucleus": "Wheresthelastone", "membrane": "Onetopofanother", "cytoplasm": ("Cherries", "even"), "sky": "Pigsmight"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Ladybird", "Mass", 4), ("Bee", "Mass", 4), ("Swift", "Space", 3))]
HIVES = []
