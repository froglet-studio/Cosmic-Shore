"""It is Simple Simon and he is fishing in a bucket.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "inhismothers"
SEED = 3083
NAME = "He Has Not Got a Penny"
DESCRIPTION = "He met a man with some pies. And he said, can I taste one? And the man said show me your penny, and he had not got one. And everybody says that he is silly. He went to get a whale, and it was in his mum's bucket. And he went to get plums off a thistle. And he went to get some water, and it was in a sieve, and it all ran through. And I thought about it. If you put some fat on it then it does stay in! I did it with the tea strainer. You rub butter on it and you do it slowly, and it sits there, all bulging. And if you wait until it is winter then you can carry it in a sieve as much as you like. And there was one like him, and he asked why it is dark at night. And you would say that is silly. And it is because there has not been time for all of the light to get here. That is how they know that it all had a start! So I would like to know what he said when they pulled him away from the bucket. I do not think he thought there was a whale. I think he was looking to see how you would know."
SUBJECT = "Simple Simon met a pieman, fishing for a whale in a bucket, water in a sieve, surface tension, naive questions"
ORIGIN = {
    "maker": "his mum, who wanted some water",
    "today": "he is having a look",
    "needs": "a penny",
}
WHALE, BUCKET, SIMON = W.TEAMS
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
    r2 = np.random.default_rng(11)
    N = 40                                                                   # and it was in his mum's bucket
    rb = lambda y: 505 + 0.13 * (y + 700)
    for i in range(N):
        g = math.tau * (i + 0.5) / N
        o = P(math.cos(g), 0, math.sin(g))
        front = -o[2]
        top = -40 if front > 0.72 else (60 if front > 0.45 else 130)         # you can see in at the front
        for m in range(19):
            y = -745 + 50 * m
            if y > top:
                break
            r = rb(y)
            hoop = m in (2, 3, 12, 13)
            if front > 0.62 and y > -330 and not hoop:
                continue
            fill(w, o * r + UP * y, o - UP * 0.13, UP + o * 0.13, (math.tau * r / N * 0.90, 6, 47), W.BLUE if i % 3 == 0 else BUCKET, "a bucket", 446, 1130)
            if hoop:
                fill(w, o * (r + 24) + UP * y, o, UP, (math.tau * r / N * 0.98, 13, 47), W.BLUE, "a bucket", 446, 1130)
    for m in range(8):
        rr = 40 + 62 * m
        n = max(5, round(math.tau * rr / 62))
        for i in range(n):
            g = math.tau * i / n
            o = P(math.cos(g), 0, math.sin(g))
            fill(w, o * rr - UP * 740, UP, o, (math.tau * rr / n * 0.92, 8, 58), W.BLUE if m % 2 else BUCKET, "a bucket", 446, 1130)
    for i in range(34):                                                      # a handle
        a = math.pi * (i + 0.5) / 34
        q = P(630 * math.cos(a), 130 + 560 * math.sin(a), 330 * math.sin(a))
        d = P(-630 * math.sin(a), 560 * math.cos(a), 330 * math.cos(a))
        fill(w, q, Z - X * 0.1, d, (26, 26, 52), W.BLUE if 14 < i < 19 else BUCKET, "a bucket", 446, 1130)
    # there is not a whale
    body = [P(-330, -60, 520), P(-560, 130, 330), P(-640, 330, 60), P(-560, 500, -210), P(-420, 560, -420)]
    tube(w, body, [250, 200, 140, 84, 52], WHALE, "a whale", 22, 52, lambda t, g: W.BLUE if 2.2 < g < 3.8 and int(g * 8) % 2 else WHALE)
    tb = P(-400, 575, -450)
    for e in (-1, 1):
        for i in range(8):
            u = i / 7
            c = tb + X * e * (30 + 250 * u) + UP * (30 + 150 * u - 120 * u * u) - Z * (30 + 40 * u)
            L = (150 * (1 - u) ** 0.7 + 34)
            for j in range(3):
                fill(w, c + (UP * 0.75 - Z * 0.5) * (j - 1) * L / 3, W.unit(Z + UP * 0.6), UP * 0.75 - Z * 0.5, (34, 18, L / 3 * 0.9), W.BLUE if j == 0 else WHALE, "a whale", 446, 1130)
    wl = -40                                                                 # the water sits there, all bulging
    for m in range(6):
        for i in range(round(math.tau * (455 + 26 * m) / 50)):
            n = round(math.tau * (455 + 26 * m) / 50)
            g = math.tau * i / n
            o = P(math.cos(g), 0, math.sin(g))
            r = 455 + 26 * m
            if r > rb(wl) - 30:
                continue
            fill(w, o * r + UP * (wl + 14 * math.sin(3 * g + m)), UP, o, (math.tau * r / n * 0.9, 9, 24), W.BLUE if m % 2 else WHALE, "some water", 446, 1130)
    c = P(300, -70, -560)                                                    # and he is having a look
    f = W.unit(P(-0.80, 0, -0.45))
    s = np.cross(UP, f)
    man(w, c - UP * 0, UP, f, SIMON, 2.4, ((1.1, 0.2), (1.2, 0.35)), 1.7, part="Simple Simon")
    hd = c + UP * 2.4 * 184
    for i in range(18):
        g = math.tau * i / 18
        v = f * math.cos(g) + s * math.sin(g)
        for m in range(2):
            fill(w, hd + UP * (38 + 0 * m) + v * (74 + 42 * m), UP + v * 0.2, v, (28 + 14 * m, 17, 40), W.BLUE if m == 0 else SIMON, "Simple Simon", 446, 1130)
        if i % 2 == 0:
            fill(w, hd + UP * 74 + v * 58, v, UP, (38, 13, 48), SIMON, "Simple Simon", 446, 1130)
            fill(w, hd + UP * 104 + v * 26, UP, v, (30, 12, 48), SIMON, "Simple Simon", 446, 1130)
    a0 = c + f * 158 + UP * 345                                              # fishing
    a1 = P(-330, 480, -770)
    for i in range(15):
        u = (i + 0.5) / 15
        q = a0 + (a1 - a0) * u + UP * 80 * math.sin(math.pi * u)
        fill(w, q, Z, a1 - a0 + UP * 80 * math.pi * math.cos(math.pi * u), (22 - 0.9 * i, 22 - 0.9 * i, np.linalg.norm(a1 - a0) / 15 * 0.94), W.BLUE if i % 4 == 3 else SIMON, "a rod", 446, 1130)
    for i in range(11):
        fill(w, a1 - UP * (30 + 42 * i) + X * 10 * math.sin(i), Z, UP, (8, 8, 38), W.BLUE, "a rod", 446, 1130)
    for i in range(6):
        g = 0.2 + 0.75 * i
        fill(w, a1 - UP * (505 + 26 * math.sin(g)) + X * 28 * math.cos(g), Z, P(-math.sin(g), -math.cos(g), 0), (11, 12, 22), SIMON, "a rod", 446, 1130)
    c = P(-420, -760, -590)                                                  # he met a man with some pies
    f = W.unit(P(0.6, 0, -0.80))
    man(w, c, UP, f, BUCKET, 2.0, ((0.3, 1.3), (0.8, 0.3)), 0.6, part="a man with some pies")
    s = np.cross(UP, f)
    t0 = c + UP * 2.0 * 226
    for i in range(-3, 4):
        for j in range(-2, 3):
            fill(w, t0 + s * 48 * i + f * 48 * j, UP, f, (45, 13, 45), W.BLUE if abs(i) == 3 or abs(j) == 2 else BUCKET, "a man with some pies", 446, 1130)
    for i in range(-1, 2):
        for j in (-1, 1):
            p = t0 + s * 92 * i + f * 46 * j + UP * 34
            for k in range(10):
                g = math.tau * k / 10
                v = s * math.cos(g) + f * math.sin(g)
                fill(w, p + v * 34, v - UP * 0.4, UP + v * 0.4, (20, 10, 36), W.BLUE, "some pies", 446, 1130)
                if k % 2 == 0:
                    fill(w, p + v * 18 + UP * 24, UP + v * 0.4, v, (20, 11, 28), SIMON, "some pies", 446, 1130)
    c = P(520, -760, -560)                                                   # and he went to get some water, and it was in a sieve
    for m in range(5):
        a = 0.28 + 0.30 * m
        n = max(5, round(math.tau * 150 * math.sin(a) / 40))
        for i in range(n):
            g = math.tau * i / n
            o = P(math.sin(a) * math.cos(g), -math.cos(a), math.sin(a) * math.sin(g))
            if (i + m) % 2 or m == 4:
                fill(w, c + UP * 150 + o * 150, o, np.cross(o, UP), (34, 15, 30), SIMON, "a sieve", 446, 1130)
    for i in range(6):
        fill(w, c + UP * 146 + X * (172 + 40 * i), UP, X, (28, 20, 38), SIMON, "a sieve", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "Simple Simon", "limb", "a rod", "some pies", "a man with some pies", "a sieve", "a whale", "some water", "a bucket")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 120, -1168], [0, -40, 0], 124),
    "simon": eye([60, 240, -1150], [240, 180, -560], 88),
    "tail": eye([-760, 700, -720], [-440, 420, -200], 100),
    "above": eye([160, 1080, -340], [0, -60, 0], 108),
}
PARTS = {"nucleus": "Thereistheboat", "membrane": "Whales", "cytoplasm": ("Cork", "even"), "sky": "Forthebirds"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Crab", "Mass", 3), ("Hare", "Time", 3))]
HIVES = []
