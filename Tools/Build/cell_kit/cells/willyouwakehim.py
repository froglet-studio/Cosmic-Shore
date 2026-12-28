"""It is a boy and he is fast asleep and there are cows in the corn.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "willyouwakehim"
SEED = 3076
NAME = "If I Do He Is Sure to Cry"
DESCRIPTION = "It is a haystack, and there is a boy under it, and he is fast asleep. And he has got a horn. It is blue, it is the only thing that he has got to do. And he is blue as well. And there is a sheep in the meadow and it is up to its tummy. And there is a cow in the corn! She is in the middle of it, and there is only her back, and she has got it sticking out of both sides of her mouth. And nobody has blown anything. And a cow should not have it, it is much too good for her. She does not know how to stop. It goes all to gas inside and she blows up, and the farmer has to come and stick a thing in her side. So that is what the horn is for. It is not for the corn. And somebody is looking over the gate, and they have got to decide. And it says, will you wake him? And it says no. Not I. For if I do he is sure to cry. And I think that is the best thing that anybody says in any of them. Everything is going wrong, and it is hot, and he is only little, and he got up at four. And they all went and got the cow out themselves."
SUBJECT = "Little Boy Blue come blow your horn, sheep in the meadow, cow in the corn, under a haystack fast asleep, bloat"
ORIGIN = {
    "maker": "somebody who got up at four",
    "today": "he is fast asleep, and there is a cow in the corn",
    "needs": "nobody to wake him",
}
BOY, COW, HAY = W.TEAMS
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


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    r2 = np.random.default_rng(8)
    prof = [(-640, 640), (-420, 660), (-150, 600), (120, 500), (330, 380), (520, 210), (640, 70)]
    rad = lambda y: float(np.interp(y, [a for a, _ in prof], [b for _, b in prof]))
    for j in range(25):                                                      # it is a haystack
        y = -625 + 52 * j
        r = rad(y)
        sl = (rad(y + 10) - rad(y - 10)) / 20
        n = max(6, round(math.tau * r / 42))
        for i in range(n):
            g = math.tau * (i + 0.5 * (j % 2)) / n
            o = P(math.cos(g), 0, math.sin(g))
            t = P(-o[2], 0, o[0])
            q = o * (r + 14 * math.sin(i * 2.4 + j)) + UP * y
            if o[2] < -0.2 and (np.hypot(q[0], q[1]) < 345):                 # with a hollow in it
                continue
            fill(w, q, o - UP * sl, UP + o * sl + t * 0.55 * math.sin(i * 1.7 + j * 2.3), (30, 5, 57), W.BLUE if (i * 5 + j * 3) % 3 == 0 else HAY, "a haystack", 440, 1155)
    c = P(-300, -520, -650)                                                  # and there is a boy under it, and he is fast asleep
    d = W.unit(P(0.97, 0.20, -0.05))
    man(w, c, d, W.unit(P(-0.15, 0.75, -0.62)), BOY, 2.9, ((0.7, 0.2), (0.35, 0.6)), 0.5, part="Little Boy Blue")
    hd = c + d * 2.9 * 184
    for q in W.fibonacci(70):
        if q @ d > -0.2 and q @ P(-0.15, 0.75, -0.62) < 0.55:
            fill(w, hd + q * 100, q, W.tangent_pair(q)[0], (38, 22, 38), BOY if q @ d < 0.55 else W.BLUE, "his hat", 440, 1155)
    for i in range(20):
        g = math.tau * i / 20
        x, yy = W.tangent_pair(d)
        v = x * math.cos(g) + yy * math.sin(g)
        fill(w, hd + d * 20 + v * 135, d + v * 0.2, v, (40, 22, 62), W.BLUE if i % 4 == 0 else BOY, "his hat", 440, 1155)
    hx = [P(-520, -300, -800), P(-430, -330, -830), P(-330, -290, -840), P(-270, -190, -830), P(-330, -90, -810)]          # and he has got a horn
    for i in range(16):
        u = i / 15 * 3.999
        k = int(u)
        q = hx[k] + (hx[k + 1] - hx[k]) * (u - k)
        dd = W.unit(hx[k + 1] - hx[k])
        r = 11 + 3.7 * i
        x, yy = W.tangent_pair(dd)
        n = max(6, round(math.tau * r / 30))
        for j in range(n):
            g = math.tau * j / n
            v = x * math.cos(g) + yy * math.sin(g)
            fill(w, q + v * r, v, dd, (math.tau * r / n * 0.9, 21, 30), W.BLUE if i % 5 == 4 else BOY, "his horn", 440, 1155)
    grd = lambda x, z: -690 + 26 * math.sin(x / 170) + 22 * math.cos(z / 150)
    for i in range(-17, 18):
        for j in range(-17, 18):
            x, z = 56 * i, 56 * j
            rr = math.hypot(x, z)
            if rr > 930 or rr < 330:
                continue
            y = grd(x, z)
            corn = x > 130
            fill(w, P(x, y, z), UP, X, (53, 8, 53), W.BLUE if (i + j) % 6 == 0 else (HAY if corn else COW), "the meadow", 462, 1136)
            if rr < 640:
                continue
            if corn and (i + j) % 2 == 0 and not (abs(x - 640) < 230 and abs(z + 330) < 150):       # there is a cow in the corn
                hh = 5 + (i * 3 + j) % 2
                if z < -500 and x < 420:
                    hh = 2
                for m in range(hh):
                    q = P(x + 6 * m * math.sin(i), y + 26 + 38 * m, z)
                    if q @ q < 1140 ** 2:
                        fill(w, q, Z, UP + X * 0.12 * math.sin(i + m), (13, 13, 36) if m < hh - 1 else (24, 24, 44), HAY if m >= hh - 1 else W.BLUE, "the corn", 440, 1155)
    beast(w, P(648, -596, -330), UP, X * -1, COW, 2.9, legs=62, neck=(44, 6), ears=22, nose=30, tail=((-14, -20), (-20, -66)), horns=W.BLUE, trim=W.BLUE, part="a cow")
    for e in (-1, 1):                                                        # sticking out of both sides of her mouth
        for i in range(5):
            fill(w, P(330, -372 + 8 * i, -330 + e * (40 + 34 * i)), UP, Z * e + UP * 0.2, (14 + 5 * (i > 2), 14, 32), HAY, "the corn", 440, 1155)
    for k, (x, z) in enumerate(((-760, -280), (-800, 160), (-560, 560))):    # and there is a sheep in the meadow and it is up to its tummy
        cc = P(x, grd(x, z) + 110, z)
        for q in W.fibonacci(60):
            fill(w, cc + q * P(118, 84, 86), q, W.tangent_pair(q)[0], (36, 18, 36), W.BLUE if q[1] > -0.2 else COW, "a sheep", 440, 1155)
        for q in W.fibonacci(20):
            fill(w, cc + P(-128, 42, -20) + q * P(56, 46, 40), q, W.tangent_pair(q)[0], (28, 12, 28), COW, "a sheep", 440, 1155)
        for i in range(-3, 4):
            for e in (-1, 1):
                fill(w, cc + P(40 * i, -66, 98 * e), Z, UP + X * 0.2 * math.sin(i * 2), (18, 11, 84), COW, "the meadow", 462, 1136)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his horn", "his hat", "Little Boy Blue", "a cow", "limb", "a sheep", "the corn", "a haystack", "the meadow")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 80, -1168], [0, -60, 0], 124),
    "boy": eye([-160, -160, -1140], [-40, -400, -650], 88),
    "cow": eye([560, -160, -1010], [600, -440, -430], 92),
    "above": eye([-200, 1080, -330], [0, -160, 0], 106),
}
PARTS = {"nucleus": "Sheaves", "membrane": "Notscared", "cytoplasm": ("Bee", "even"), "sky": "Longgrass"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Hare", "Time", 3), ("Ladybird", "Mass", 3))]
HIVES = []
