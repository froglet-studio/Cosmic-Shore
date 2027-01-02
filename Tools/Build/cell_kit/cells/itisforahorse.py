"""It is three monkeys and they are very busy not doing something.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itisforahorse"
SEED = 3106
NAME = "There Is Another One and Nobody Says"
DESCRIPTION = "One of them has got his hands on his ears. One of them has got his hands on his mouth, and one of them has got them on his eyes. And you have to do it for a photo, and I am always ears. And they are on a stable! It is a very grand one, with gold on, and it is for a horse. They used to keep a monkey in with the horses, because it kept them well, and nobody knows if it did. So when they built the best stable that there ever was, they put monkeys on it. And it goes all the way round and it is one monkey's whole life. She is a baby, and her mum looks a long way off to see how it will turn out. And then she is little and she gets the three hands. And then she is big, and she sits by herself, and then somebody is sad and another one is patting his back. And there is one looking at the sea. And at the end she is going to have a baby. And nobody has ever got a photo of those. And the joke is that in Japanese the word for do not sounds like the word for monkey. So it is do not look monkey, and do not listen monkey. That is all that it was, it was a joke that somebody made for a horse. And there is a fourth one, sometimes, and he is do not do it. And he has got his arms folded and he looks as if he has."
SUBJECT = "Three wise monkeys, see no evil hear no evil speak no evil, Toshogu stable at Nikko, Sacred Horse, monkey life carvings"
ORIGIN = {
    "maker": "somebody who liked a joke, on a stable",
    "today": "he has been not doing it since 1636",
    "needs": "a horse to keep well",
}
MONKEY, WOOD, FACE = W.TEAMS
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
    def head(c, R, f, part, ears=True):                                      # they are on a stable
        f = W.unit(f); s = np.cross(UP, f); u = np.cross(f, s)
        for q in W.fibonacci(int(12.6 * (R / 46) ** 2 * 0.95)):
            a, b, d = q @ s, q @ u, q @ f
            heart = d > 0.35 and (a / 0.72) ** 2 + ((b + 0.10) / 0.72) ** 2 < 1 and not (abs(a) < 0.14 and b > 0.36)
            fill(w, c + q * R * (0.97 if heart else 1.0), q, u - q * (u @ q) + s * 0.01, (47, 13, 47), FACE if heart else (W.BLUE if b > 0.86 else MONKEY), part, 446, 1130)
        if ears:
            for e in (-1, 1):
                for m in range(3):
                    n = (1, 6, 11)[m]
                    for i in range(n):
                        a = math.tau * i / n
                        fill(w, c + s * e * R * 1.12 + u * R * 0.12 + (s * e * math.cos(a) + u * math.sin(a)) * 40 * m * R / 210, f, s * math.sin(a) - u * math.cos(a) * e, (36, 16, 40), FACE if m < 2 else MONKEY, part, 446, 1130)
        return f, s, u
    def paw(p, n, up, k, part):
        n = W.unit(n); up = W.unit(up - n * (up @ n)); t = np.cross(up, n)
        for i in range(-1, 2):
            for j in range(-1, 2):
                fill(w, p + t * 40 * k * i + up * 40 * k * j, n, up, (38 * k, 30 * k, 38 * k), W.BLUE if j == -1 else MONKEY, part, 446, 1130)
        for i in range(-2, 2):
            for j in range(3):
                fill(w, p + t * (33 * i + 17) * k + up * (78 + 32 * j) * k, n, up, (27 * k, 26 * k, 29 * k), W.BLUE if j == 2 else MONKEY, part, 446, 1130)
    pass                                                                     # and one of them has got them on his mouth
    for q in W.fibonacci(400):
        if q[2] < -0.18 and not (q[2] > -0.42):
            continue
        r = 545
        ring2 = -0.42 < q[2] < -0.18
        fill(w, q * (r + (24 if ring2 else 0)), q, UP - q * q[1] + X * 0.01, (92, 13, 92), FACE if ring2 else (W.BLUE if q[1] > 0.8 else MONKEY), "do not say it", 446, 1130)
    for e in (-1, 1):
        for m in range(4):
            n = (1, 6, 12, 17)[m]
            for i in range(n):
                a = math.tau * i / n
                fill(w, P(e * 640, 110, -40) + P(e * math.cos(a), math.sin(a), 0) * 40 * m, -Z, P(-math.sin(a) * e, math.cos(a), 0), (36, 18, 39), FACE if m < 3 else MONKEY, "do not say it", 446, 1130)
        paw(P(118 * e, -250, -520), P(0.12 * e, -0.2, -1), P(-0.72 * e, 0.5, 0), 1.3, "do not say it")
        tube(w, [P(180 * e, -330, -500), P(330 * e, -480, -430), P(470 * e, -640, -260), P(420 * e, -740, -60)], [58, 66, 74, 80], MONKEY, "do not say it", 10, 50, lambda t, g: W.BLUE if int(t * 3) % 3 == 2 else MONKEY)
    cl, cr = P(-790, -60, -430), P(790, -60, -430)
    f, s, u = head(cl, 190, P(0.45, 0, -0.9), "do not listen", False)
    for e in (-1, 1):
        paw(cl + s * e * 205 - u * 30, s * e + f * 0.25, u + f * 0.1, 1.0, "do not listen")
        tube(w, [cl + s * e * 225 - u * 90, cl + s * e * 250 - u * 210, cl + s * e * 130 - u * 330], [38, 44, 48], MONKEY, "do not listen", 8, 40, None)
    for e in (-1, 1):
        fill(w, cl + f * 192 + s * 62 * e + u * 30, f, u, (36, 13, 24), W.BLUE, "do not listen", 446, 1130)
        fill(w, cl + f * 202 + s * 62 * e + u * 30, f, u, (14, 13, 22), MONKEY, "do not listen", 446, 1130)
    fill(w, cl + f * 200 - u * 70, f, s, (15, 13, 70), W.BLUE, "do not listen", 446, 1130)
    f, s, u = head(cr, 190, P(-0.45, 0, -0.9), "do not look")
    for e in (-1, 1):
        paw(cr + f * 208 + s * e * 66 + u * 6, f + s * e * 0.3, s * -e * 0.45 + u, 0.82, "do not look")
        tube(w, [cr + f * 200 + s * e * 110 - u * 50, cr + f * 150 + s * e * 200 - u * 200, cr + s * e * 130 - u * 330], [32, 40, 48], MONKEY, "do not look", 8, 40, None)
    fill(w, cr + f * 200 - u * 100, f, s, (15, 13, 70), W.BLUE, "do not look", 446, 1130)
    for c in (cl, cr):
        for q in W.fibonacci(60):
            fill(w, c + UP * -390 + q * P(150, 130, 120), q, UP + X * 0.01, (46, 13, 46), W.BLUE if q[2] < -0.6 else MONKEY, "the rest of them", 446, 1130)
    for e in (-1, 1):                                                        # it is for a horse
        for i in range(17):
            t = i / 16
            q = P(e * (1010 * t), 890 - 430 * t ** 0.8, 60)
            d = W.unit(P(e, -0.42, 0))
            for h in range(4):
                fill(w, q + Z * (56 * h - 160) + UP * 6 * h, np.cross(Z, d), d, (54, 22, 64), W.BLUE if h == 1 else WOOD, "a roof", 446, 1130)
        for m in range(3):
            for i in range(4):
                fill(w, P(e * (30 + 34 * i), 930 + 34 * i - 6 * m, 60 * m - 120), Z, P(e * 0.7, 0.7, 0), (30, 24, 46), WOOD, "a roof", 446, 1130)
        for i in range(17):
            fill(w, P(e * 1010, 400 - 50 * i, 180), Z, UP, (62, 62, 47), W.BLUE if i % 5 == 0 else WOOD, "a post", 446, 1130)
    for i in range(-17, 18):
        fill(w, P(56 * i, -745, -190), Z, X, (56, 40, 53), W.BLUE if i % 6 == 0 else WOOD, "the beam", 446, 1130)
        for h in range(5):
            fill(w, P(56 * i, -700, -130 + 60 * h), UP, X, (56, 16, 53), WOOD if (i + h) % 3 else W.BLUE, "the beam", 446, 1130)
    c = P(0, -735, -560)                                                     # and there is a fourth one
    man(w, c, UP, -Z, FACE, 1.35, ((0.55, 0.15), (0.55, 0.05)), 0.2, part="do not do it")
    for e in (-1, 1):
        fill(w, c + P(36 * e, 128 * 1.35, -48), -Z, X + UP * 0.25 * e, (22, 20, 76), MONKEY, "do not do it", 446, 1130)
        for m in range(2):
            fill(w, c + P(e * (44 + 16 * m), 184 * 1.35, 0), -Z, UP, (18, 14, 32 - 9 * m), W.BLUE if m else FACE, "do not do it", 446, 1130)
    for i in range(6):
        a = 0.6 * i
        fill(w, c + P(46 + 70 * math.sin(a), 60 + 26 * i, 60), Z, P(math.cos(a), 0.5, 0), (15, 15, 40), FACE, "do not do it", 446, 1130)
    h = P(-440, 560, -560)                                                   # and he is very well
    pts = [P(-330, 700, 90), P(-380, 700, -160), P(-430, 640, -400)]
    tube(w, pts, [112, 96, 84], FACE, "a horse", 12, 46, lambda t, g: W.BLUE if g < 0.7 else FACE)
    hf = W.unit(P(-0.35, -0.55, -0.75)); hs = W.unit(np.cross(UP, hf)); hu = np.cross(hf, hs)
    for m in range(8):
        rr = (74, 80, 76, 66, 57, 52, 55, 46)[m]
        for i in range(10):
            a = math.tau * i / 10
            v = hs * math.cos(a) * 0.8 + hu * math.sin(a)
            fill(w, h + hf * (34 * m - 20) + v * rr, v, hf, (math.tau * rr / 10 * 0.9, 13, 33), W.BLUE if i in (2, 3) or m == 7 else FACE, "a horse", 446, 1130)
    for e in (-1, 1):
        for m in range(3):
            fill(w, h - hf * 24 + hs * 40 * e + hu * (82 + 30 * m), hf, hu, (34 - 9 * m, 13, 29), FACE, "a horse", 446, 1130)
        fill(w, h + hf * 40 + hs * 70 * e + hu * 20, hs * e, hf, (24, 14, 30), WOOD, "a horse", 446, 1130)
    for m in range(9):
        fill(w, P(-330 - 10 * m, 818 - 6 * m, 90 - 46 * m), X, Z, (52, 14, 42), WOOD if m % 2 else W.BLUE, "a horse", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "do not do it", "limb", "do not look", "do not listen", "do not say it", "a horse", "the rest of them", "a roof", "a post", "the beam")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "mouth": eye([-200, -120, -1140], [0, -160, -400], 92),
    "eyes": eye([900, 100, -1000], [660, -120, -380], 84),
    "ears": eye([-900, 100, -1000], [-660, -120, -380], 84),
}
PARTS = {"nucleus": "Anyprizefromthetop", "membrane": "Horseshoes", "cytoplasm": ("Swingby", "even"), "sky": "Topfloor"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Time", 3), ("Swift", "Space", 4), ("Bee", "Mass", 3))]
HIVES = []
