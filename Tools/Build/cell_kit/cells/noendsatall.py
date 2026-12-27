"""It is a knot and it has not got any ends.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "noendsatall"
SEED = 3110
NAME = "It Is Not in the Rules That You Can't"
DESCRIPTION = "It is on a cart. It was a very old cart, and a man came into the town on it when they needed a king, and so they had him. He was a farmer and he was only bringing his shopping. And he tied it up outside of the temple and he said thank you. And it was the bark off a tree, and it was tied so that you could not see where it started and you could not see where it stopped. And they said that whoever got it undone would have the whole of Asia. And everybody had a go. They had a go for hundreds of years. And there was a boy, he was only twenty three, and he had got an army outside. And he looked at it for a bit. And everyone was watching. And he said, it does not matter how you do it, and he got his sword out. And some of them said that is cheating, and there was thunder all night, and they said well it must be all right then. But there was another man who was really there, and he wrote that it was not that at all. He said there was a peg through the middle, that held the pole on. And he just pulled out the peg. And then you could see both of the ends. And nobody tells that one. It is a much better one, it is really clever! But it has not got a sword in it."
SUBJECT = "Gordian knot, Alexander the Great, ox cart of King Gordias, sword cut or pulled pin, lateral thinking"
ORIGIN = {
    "maker": "a man who was only bringing his shopping",
    "today": "everybody has had a go and there is a boy looking at it",
    "needs": "anything, it does not say what",
}
ROPE, CART, HIM = W.TEAMS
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
    N = 300                                                                  # it is a knot
    def kn(t):
        a = 2 * t
        r = 640 + 118 * math.cos(5 * t + 0.4)
        e = 0.88 * math.sin(5 * t + 0.4)
        q = P(math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e))
        q = P(q[0], q[1] * math.cos(0.5) - q[2] * math.sin(0.5), q[1] * math.sin(0.5) + q[2] * math.cos(0.5))
        return q * r
    def kn2(t):
        q = kn(t + 0.63) * 1.0
        q = P(q[1], -q[0], q[2])
        return q * (1.0 + 0.10 * math.cos(5 * t))
    for k, fn in enumerate((kn, kn2)):                                       # and you could not see where it stopped
        for i in range(N):
            t = math.tau * i / N
            p, d = fn(t), W.unit(fn(t + 0.01) - fn(t - 0.01))
            L = np.linalg.norm(fn(t + math.tau / N) - p)
            o = W.unit(p - d * (p @ d))
            b = np.cross(d, o)
            for j in range(6):
                a = math.tau * j / 6 + 0.16 * i
                v = o * math.cos(a) + b * math.sin(a)
                fill(w, p + v * 40, v, d + 0.55 * np.cross(d, v), (36, 8, max(14, L * 1.0)), W.BLUE if j in (0, 3) else ROPE, "a knot", 446, 1130)
    for i in range(24):                                                      # the pole of it
        q = P(-900 + 76 * i, -640 + 17 * i, -470)
        fill(w, q, Z, X + UP * 0.22, (58, 58, 73), W.BLUE if i % 5 == 0 else CART, "the pole", 446, 1130)
    for i in range(9):                                                       # and there was a peg through the middle
        fill(w, P(0, -300 - 58 * i, -520), Z, UP, (54 if i else 104, 54 if i else 104, 54), HIM, "one peg", 446, 1130)
    for e, zz in ((-1, -330), (1, 330)):
        c = P(-700, -520, zz)
        for i in range(26):
            a = math.tau * i / 26
            v = P(math.cos(a), math.sin(a), 0)
            for h in range(2):
                fill(w, c + v * (236 - 34 * h), v, P(-math.sin(a), math.cos(a), 0), (52 - 10 * h, 28, 54 - 8 * h), W.BLUE if h else CART, "a wheel", 446, 1130)
        for k in range(8):
            a = math.tau * k / 8
            v = P(math.cos(a), math.sin(a), 0)
            for i in range(4):
                fill(w, c + v * (48 + 41 * i), Z, v, (22, 22, 38), CART if i % 2 else W.BLUE, "a wheel", 446, 1130)
        for q in W.fibonacci(18):
            fill(w, c + q * 40, q, W.tangent_pair(q)[0], (27, 12, 27), HIM, "a wheel", 446, 1130)
    for i in range(-5, 6):
        for h in range(-3, 4):
            fill(w, P(-740 + 52 * i, -430, 58 * h), UP, X, (55, 20, 49), W.BLUE if h % 3 == 0 else CART, "it is a cart", 446, 1130)
            if h in (-3, 3):
                for m in range(3):
                    fill(w, P(-740 + 52 * i, -396 + 42 * m, 62 * h), Z, UP, (47, 13, 36), CART if (i + m) % 3 else W.BLUE, "it is a cart", 446, 1130)
    for k in range(4):                                                       # and that was his shopping
        o = P(-840 + 90 * k, -350, 40 * (-1) ** k)
        for q in W.fibonacci(22):
            fill(w, o + q * P(44, 52, 44), q, UP + X * 0.01, (28, 12, 28), HIM if k % 2 else ROPE, "his shopping", 446, 1130)
    c = P(600, -640, -560)                                                   # and he was only twenty three
    f = W.unit(P(-0.86, 0, -0.32))
    man(w, c, UP, f, HIM, 2.3, ((0.55, 0.2), (0.35, 1.25)), 0.6, part="him")
    s = np.cross(UP, f)
    hd = c + UP * 2.3 * 184
    for i in range(9):                                                       # with his hair up
        fill(w, hd + UP * (62 + 20 * math.sin(i * 0.4)) - f * (14 * i - 50), s, UP - f * 0.3 * i, (22, 16, 46), W.BLUE if i % 3 == 0 else ROPE, "him", 446, 1130)
    for m in range(6):
        for i in range(-2, 3):
            fill(w, c - f * (72 + 13 * m) + s * 32 * i + UP * (320 - 45 * m), f, UP + f * 0.28, (30, 11, 43), W.BLUE if m == 5 else CART, "him", 446, 1130)
    h0 = c + (f * 66 * 0.35 + UP * (134 + 66 * 1.25) + s * 44) * 2.3
    sd = W.unit(P(-0.55, 0.62, 0.1))
    for i in range(11):                                                      # and he got his sword out
        fill(w, h0 + sd * (36 * i - 20), -Z, sd, (40 - 1.8 * i if i != 2 else 130, 16, 34), W.BLUE if i > 2 and i % 2 else HIM, "his sword", 446, 1130)
    for k in range(9):                                                       # and everyone was watching
        a = 0.05 + 0.36 * k
        o = P(880 * math.cos(a), -660, 60 + 760 * math.sin(a))
        man(w, o, UP, W.unit(-o * P(1, 0, 1)), (ROPE, CART, HIM)[k % 3], 1.35, ((0.3, 0.9 if k % 2 else 0.1), (0.4, 0.2)), 0.1, hat=W.BLUE if k % 4 == 0 else None, part="everyone")
    for i in range(-14, 15):
        for j in range(-14, 15):
            x, z = 62 * i, 62 * j
            if x * x + z * z < 850 ** 2 and (abs(i) + abs(j)) % 3:
                fill(w, P(x, -735 + 8 * math.sin(i * 2 + j), z), UP, X, (56, 9, 56), W.BLUE if (i + 2 * j) % 5 < 3 else CART, "outside of the temple", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "one peg", "his sword", "him", "limb", "his shopping", "the pole", "it is a cart", "a wheel", "everyone", "a knot", "outside of the temple")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([420, -160, -1120], [420, -340, -500], 90),
    "peg": eye([-200, -560, -1040], [-60, -480, -440], 84),
    "back": eye([-500, 260, 1010], [0, -140, 0], 108),
}
PARTS = {"nucleus": "Molecule", "membrane": "Bunting", "cytoplasm": ("Bakersdozen", "even"), "sky": "Neighbour"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Ant", "Mass", 5), ("Swift", "Space", 4), ("Beetle", "Time", 3))]
HIVES = []
