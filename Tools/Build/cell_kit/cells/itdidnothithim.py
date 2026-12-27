"""It is an apple and it has just let go.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itdidnothithim"
SEED = 3105
NAME = "The Moon Is Doing It as Well"
DESCRIPTION = "It did not hit him. Everybody says that it did, and it did not, he was having tea. He was only in the garden because there was a plague and they had shut the school. And he saw it come down and he thought, why does it always go down. Why does it not go a bit to the side. And he thought, does it get to the top of the tree? It does. Does it get to the top of a hill? It does. So where does it stop? And he looked up and there was the moon. And it had not come down. And that is the good bit, because he thought, yes it has. It is coming down right now. It is falling the whole time, only it is going along so fast that it keeps on missing us. I had to have that done with a ball on a string. And the tree fell over in a storm, that was two hundred years ago, and nobody took it away. And it grew up again out of its own side. And it still has apples on, they are green and a bit red and they are for cooking. You can go and stand there. And they took a piece of it up in a rocket, so that it could be the one bit of that tree that did not come down. And it did not, it floated about. But it was falling. It was falling just as much as the apple. It kept missing."
SUBJECT = "Isaac Newton's apple tree at Woolsthorpe, gravity, the Moon falling round the Earth, plague year, Flower of Kent"
ORIGIN = {
    "maker": "a tree, and it was not even a very good one for eating",
    "today": "it has let go and it has not got there",
    "needs": "somebody with nothing else to do",
}
TREE, APPLE, HIM = W.TEAMS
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
    for i in range(23):                                                      # it is an apple
        th = 0.10 + (math.pi - 0.2) * i / 22
        n = max(6, round(math.tau * 560 * math.sin(th) / 66))
        for j in range(n):
            g = math.tau * (j + 0.5 * (i % 2)) / n
            v = P(math.cos(g), 0, math.sin(g))
            r = 560 * (1 + 0.10 * math.sin(th) - 0.20 * math.exp(-(th / 0.42) ** 2) - 0.12 * math.exp(-((math.pi - th) / 0.35) ** 2)) * (1 + 0.025 * math.cos(5 * g) * (th > 1.8))
            if v[2] < -0.36 - 0.25 * math.cos(th * 2 + 0.4) and 0.75 < th < 2.55:
                continue
            o = v * math.sin(th) + UP * math.cos(th)
            fill(w, o * r, o, UP - o * o[1], (62, 5, 73), W.BLUE if (j * 7 + i * 3) % 11 == 0 else APPLE, "an apple", 446, 1130)
    for i in range(7):                                                       # and it has just let go
        fill(w, P(4 * i * i, 500 + 46 * i, 0), Z, UP + X * 0.17 * i, (34, 34, 44), TREE, "its stalk", 446, 1130)
    for i in range(9):
        t = i / 8
        for h in range(-2, 3):
            wd = 105 * math.sin(math.pi * min(1, t + 0.06)) ** 0.8
            fill(w, P(110 + 330 * t, 720 + 90 * math.sin(t * 2.6), h * wd / 2.4) , UP - X * 0.4 * math.cos(t * 2.6), X + UP * 0.4 * math.cos(t * 2.6), (max(14, wd / 2.6), 10, 40), W.BLUE if h == 0 else TREE, "a leaf", 446, 1130)
    R = 910                                                                  # and the moon is doing it as well
    ax = W.unit(P(0.24, 0.93, -0.28))
    e1 = W.unit(np.cross(ax, Z)); e2 = np.cross(ax, e1)
    for i in range(72):
        a = math.tau * i / 72
        v = e1 * math.cos(a) + e2 * math.sin(a)
        if i % 3 != 2:
            fill(w, v * R, ax, np.cross(ax, v), (26, 24, 66), W.BLUE if i % 3 else HIM, "it keeps missing", 446, 1130)
    am = 3.62
    mc = (e1 * math.cos(am) + e2 * math.sin(am)) * R
    for q in W.fibonacci(110):
        fill(w, mc + q * 128, q, W.tangent_pair(q)[0], (40, 24, 40), W.BLUE if (q @ P(0.5, 0.4, -0.7) > 0.75 or q @ P(-0.4, -0.5, -0.7) > 0.86) else HIM, "the moon", 446, 1130)
    g0 = -690                                                                # and he was in the garden
    for i in range(-15, 16):
        for j in range(-15, 16):
            x, z = 54 * i, 54 * j - 60
            y = g0 + 26 * math.sin(x / 170) + 20 * math.cos(z / 150)
            if x * x + z * z < 860 ** 2:
                fill(w, P(x, y, z), UP, X, (50, 9, 50), W.BLUE if (i + 2 * j) % 3 else TREE, "the garden", 446, 1130)
    c = P(330, g0 + 90, -590)
    f = W.unit(P(-0.62, 0, -0.78))
    s = np.cross(UP, f)
    for i in range(-2, 3):                                                   # he was having tea
        for h in range(2):
            fill(w, c + s * 50 * i + f * (30 * h - 26), UP, s, (28, 16, 47), W.BLUE, "a bench", 446, 1130)
        for h in range(3):
            fill(w, c + s * 50 * i - f * 52 + UP * (36 + 42 * h), f, s, (34, 14, 47), TREE, "a bench", 446, 1130)
    hd = sit(w, c, f, HIM, 1.9, ((0.75, 0.25), (0.35, 0.95)), "him")
    for m in range(6):                                                       # with his long hair
        for i in range(9):
            a = math.pi * (0.5 + i / 8)
            v = f * math.cos(a) + s * math.sin(a)
            fill(w, hd + UP * (44 - 27 * m) + v * (60 + 5 * m), v, UP + v * 0.2 * math.sin(2 * m), (24, 13, 25), HIM if (i + m) % 3 else W.BLUE, "him", 446, 1130)
    cp = c + f * 150 - s * 80 + UP * 40
    for i in range(10):
        a = math.tau * i / 10
        v = P(math.cos(a), 0, math.sin(a))
        fill(w, cp + v * 27 + UP * 24, v, UP, (15, 8, 30), APPLE, "his tea", 446, 1130)
        fill(w, cp + v * 40, UP, v, (22, 8, 26), W.BLUE, "his tea", 446, 1130)
    for i in range(-1, 2):
        fill(w, cp + P(26 * i, -18, 0), UP, X, (80, 12, 25), TREE, "his tea", 446, 1130)
        fill(w, cp + P(0, -44 - 30 * (i + 1), 0), Z, UP, (18, 18, 28), TREE, "his tea", 446, 1130)
    c = P(-660, g0 + 10, -250)                                               # and it fell over, and it grew up again
    pts = [c + P(300, 40, -300), c + P(180, 60, -170), c + P(60, 70, -40), c + P(-60, 170, 50), c + P(-90, 370, 90), c + P(-30, 600, 80), c + P(60, 830, 40)]
    tube(w, pts, [64, 74, 80, 70, 58, 46, 34], TREE, "the tree", 10, 48, lambda t, g: W.BLUE if int(t * 4) % 4 == 0 else TREE)
    for k, (b, d) in enumerate(((3.4, P(-0.6, 0.6, -0.5)), (4.2, P(0.5, 0.5, -0.6)), (4.8, P(-0.7, 0.4, 0.3)), (5.4, P(-0.4, 0.8, -0.4)), (5.8, P(0.7, 0.6, 0.1)))):
        i = int(b); q = pts[i] + (pts[i + 1] - pts[i]) * (b - i)
        d = W.unit(d)
        for m in range(5):
            fill(w, q + d * (56 + 44 * m), Z, d, (26 - 3 * m, 26 - 3 * m, 41), TREE, "the tree", 446, 1130)
        for u in W.fibonacci(44):
            fill(w, q + d * 300 + u * P(116, 78, 116), u, W.tangent_pair(u)[0], (38, 11, 40), W.BLUE if u[1] < -0.5 else TREE, "the tree", 446, 1130)
        for m in range(2):
            o = q + d * 300 + P(90 * math.cos(k * 2 + 3 * m), -110, 80 * math.sin(k * 2 + 3 * m) - 60)
            for u in W.fibonacci(16):
                fill(w, o + u * 30, u, W.tangent_pair(u)[0], (24, 11, 24), APPLE, "some more of them", 446, 1130)
    for k in range(9):
        o = P(-480 + 110 * k, g0 + 58, -560 - 70 * (k % 3))
        for u in W.fibonacci(14):
            fill(w, o + u * 27, u, W.tangent_pair(u)[0], (22, 11, 22), APPLE if k % 3 else W.BLUE, "some more of them", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his tea", "him", "limb", "a bench", "its stalk", "a leaf", "the moon", "some more of them", "it keeps missing", "the tree", "an apple", "the garden")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([60, -330, -1110], [260, -520, -520], 88),
    "tree": eye([-1020, 60, -500], [-420, -120, -120], 96),
    "moon": eye([-300, 900, -700], [0, 0, 0], 106),
}
PARTS = {"nucleus": "Orrery", "membrane": "Moons", "cytoplasm": ("Pip", "even"), "sky": "Pencil"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Ladybird", "Mass", 4), ("Swift", "Space", 4), ("Bee", "Mass", 4))]
HIVES = []
