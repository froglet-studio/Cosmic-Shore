"""It is a statue and he has got a real heart, but it is lead.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "onemorenight"
SEED = 3176
NAME = "He Said That It Was Quite Warm"
DESCRIPTION = "He was up on a pole and he was gold all over, and he had a red stone on his sword and two blue ones for his eyes. And there was a swallow, and he was late. All of the others had gone to Egypt. He only stopped for one night, and he got under the feet, and a drop fell on him, and there was not a cloud. It was the statue. And he said, I can see all of it from here, I can see a boy and he has got a temperature and they have only got river water. Will you take him my ruby? And he said, I am supposed to be in Egypt. And he took it. And he said that it was funny, he felt quite warm, and it was freezing. And then it was one more night, and it was an eye. And then it was the other eye. And he said, now I can not see, and the swallow said, I will stop with you then. And he did all of the gold, he picked it off a leaf at a time, and he took it round. And then it snowed. And he had just got enough left to get up on to his shoulder. And something went crack, inside, and it was the heart, and it had gone right in half. And in the morning the mayor said, how shabby, take it down. And they melted him, and the heart would not melt. So they threw it on the rubbish and the bird was already there. And my grandad was reading it to me, and he stopped, and he said, you do the last bit. I do not think that he had got his glasses."
SUBJECT = "The Happy Prince by Oscar Wilde, gilded statue, swallow, sapphire eyes, ruby sword hilt, broken lead heart"
ORIGIN = {
    "maker": "a town that wanted something shiny",
    "today": "it has gone right in half and it is snowing",
    "needs": "somebody to take it round to number nine",
}
HEART, GOLD, BIRD = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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

    def ball(c, R, dom, part, s=42, th=13, col=None, keep=None):
        R = np.array(R if hasattr(R, "__len__") else (R, R, R), float)
        for q in W.fibonacci(max(8, int(12.6 * (R.mean() / s) ** 2))):
            if keep is None or keep(q):
                fill(w, c + q * R, q / R, W.tangent_pair(W.unit(q / R))[0], (s * 0.94, th, s * 0.94), col(q) if col else dom, part, 446, 1130)

    def rod(a, b, size, dom, part, step=44, band=0):
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        d = (b - a) / L
        k = max(1, round(L / step))
        n = Z if abs(d[2]) < 0.8 else UP
        for i in range(k):
            fill(w, a + d * L * (i + 0.5) / k, n, d, (size, size, L / k * 0.92), W.BLUE if band and i % band == band - 1 else dom, part, 446, 1130)

    def disc(c, n, R, dom, part, s=46, th=11, col=None):
        n = W.unit(np.array(n, float))
        a, b = W.tangent_pair(n)
        m = max(1, round(R / s))
        for h in range(m + 1):
            rr = R * h / m
            k = max(1, round(math.tau * rr / s))
            for i in range(k):
                v = a * math.cos(math.tau * i / k) + b * math.sin(math.tau * i / k)
                fill(w, c + v * rr, n, np.cross(n, v) if h else a, (s * 0.92, th, math.tau * rr / k * 0.92 if h else s), col(h / m) if col else dom, part, 446, 1130)
    def at(t, k):                                                            # it is a heart and it is lead
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        return P(x * 37 * k, y * 34 * k + 20, 0)
    crack = lambda y: 34 * (((y + 1000) / 92) % 2 - 1) * (1 if int((y + 1000) / 184) % 2 else -1) * 1.5
    N = 78
    def edge(p):
        return p + X * (24 if p[0] > crack(p[1]) else -24)
    for i in range(N):
        t = math.tau * (i + 0.5) / N
        for m in range(8):
            z = -330 + 94 * m
            k = 1.0 + 0.10 * math.sin(math.pi * (m + 0.5) / 8)
            p = at(t, k); q = at(t + 0.02, k)
            tg = W.unit(q - p); n = W.unit(P(tg[1], -tg[0], 0)); n = n if n @ (p - P(0, 0, 0)) > 0 else -n
            p = edge(p)
            if abs(p[0]) < 26 and p[1] > 0:
                continue
            fill(w, p + Z * z, n - Z * 0.25 * math.cos(math.pi * (m + 0.5) / 8), tg, (89, 12, np.linalg.norm(at(math.tau * (i + 1) / N, k) - at(math.tau * i / N, k)) * 0.94), W.BLUE if m == 0 or (i * 5 + m * 3) % 17 == 0 else HEART, "it is lead", 446, 1130)
    ol = [at(math.tau * i / 90, 0.97) for i in range(90)]

    def within(x, y):
        c = False
        for i in range(90):
            a, b = ol[i], ol[i - 1]
            if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]:
                c = not c
        return c
    for i in range(-10, 11):
        for j in range(-11, 9):
            x, y = 62 * i, 62 * j
            if within(x, y) and abs(x - crack(y)) > 34:
                fill(w, edge(P(x, y, 0)) + Z * (500 - 0.00045 * (x * x + y * y)), Z + P(x, y, 0) * 0.0007, UP, (57, 11, 57), W.BLUE if (i * 3 + j) % 9 == 0 else HEART, "it is lead", 446, 1130)
    for j in range(17):                                                      # and something went crack
        y = -560 + 58 * j
        if abs(y) < 430 or y > 400:
            for e in (-1, 1):
                fill(w, P(crack(y) + 44 * e, y, -350), P(0.2 * e, 0, -1), P(0.5 if j % 2 else -0.5, 1, 0), (24, 40, 60), W.BLUE, "something went crack", 446, 1130)
    c = P(-740, -230, -250); f = W.unit(P(0.42, 0, -0.9)); s = np.cross(UP, f)                    # he was gold all over
    for j in range(10):
        for i in range(12):
            a = math.tau * i / 12
            v = P(math.cos(a), 0, math.sin(a))
            r = 74 if 0 < j < 8 else 108
            fill(w, c + UP * (-600 + 58 * j) + v * r, v, UP, (math.tau * r / 12 * 0.9, 18, 54), W.BLUE if i % 3 == 0 else BIRD, "he was up on a pole", 446, 1130)
    man(w, c, UP, f, GOLD, 2.9, ((0.25, -0.2), (0.7, 0.3)), 0.12, part="he was gold all over")
    hd = c + UP * 2.9 * 184
    for i in range(9):
        a = math.tau * i / 9
        v = P(math.cos(a), 0, math.sin(a))
        for m in range(2):
            fill(w, hd + v * 66 + UP * (74 + 34 * m), v, UP, (44 - 22 * m, 15, 34), W.BLUE if m else GOLD, "he was gold all over", 446, 1130)
    for m in range(7):
        for i in range(-2, 3):
            fill(w, c - f * (96 + 10 * m) + s * i * (36 + 7 * m) + UP * (420 - 54 * m), -f, UP, (36 + 6 * m, 14, 51), W.BLUE if m == 6 or i == 0 else GOLD, "he was gold all over", 446, 1130)
    sw = c + s * 118 + f * 60 + UP * 190
    rod(sw, sw - UP * 330 + s * 60, 28, W.BLUE, "he had got a red stone", 46)
    ball(sw + UP * 34, 38, BIRD, "he had got a red stone", 22, 13)
    b = P(420, 520, -560); f = W.unit(P(0.62, 0.22, -0.72)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)                   # and there was a swallow, and he was late
    ball(b, (76, 62, 76), BIRD, "there was a swallow", 28, 13, lambda q: W.BLUE if q[1] < -0.35 else BIRD)
    tube(w, [b - f * 90, b, b + f * 90], [40, 60, 40], BIRD, "there was a swallow", 9, 40, lambda t, g: BIRD)
    ball(b + f * 130 + u * 14, 46, BIRD, "there was a swallow", 24, 12)
    fill(w, b + f * 186 + u * 6, u, f, (18, 16, 36), GOLD, "there was a swallow", 446, 1130)
    fill(w, b + f * 216 + u * 2, u, f, (46, 13, 38), GOLD, "it was a leaf at a time", 446, 1130)
    for e in (-1, 1):
        for i in range(9):
            t = i / 8
            r0 = b + s * e * (60 + 330 * t) + u * (30 + 120 * math.sin(1.7 * t)) - f * (170 * t * t)
            L = 170 - 95 * t
            for m in range(2):
                fill(w, r0 - f * (L * 0.5 * m), u - s * e * 0.2, f + s * e * 0.25 * t, (41, 14, L * 0.48), W.BLUE if m and i % 2 else BIRD, "there was a swallow", 446, 1130)
        for m in range(6):
            fill(w, b - f * (120 + 42 * m) + s * e * (14 + 16 * m), u, f - s * e * 0.38, (32 - 4 * m, 13, 41), W.BLUE if m == 5 else BIRD, "there was a swallow", 446, 1130)
    def house(c, wd, h, dm, sd):                                             # I can see all of it from here
        for i in range(wd):
            for j in range(h):
                for (n, o, al) in ((-Z, P(46 * (i - (wd - 1) / 2), 0, -72), X), (Z, P(46 * (i - (wd - 1) / 2), 0, 72), X)):
                    fill(w, c + o + UP * (24 + 46 * j), n, UP, (42, 18, 42), W.BLUE if (i + 2 * j + sd) % 3 == 0 else dm, "I can see all of it", 446, 1130)
        for j in range(h):
            for k in (-1, 0, 1):
                for e in (-1, 1):
                    fill(w, c + P(e * 23 * wd, 24 + 46 * j, 46 * k), X * e, UP, (42, 18, 42), dm, "I can see all of it", 446, 1130)
        for m in range(3):
            for e in (-1, 1):
                for i in range(wd):
                    fill(w, c + P(46 * (i - (wd - 1) / 2), 46 * h + 78 - 32 * m, e * (12 + 30 * m)), P(0, 1, e), X, (40, 16, 42), W.BLUE, "I can see all of it", 446, 1130)
    for n, (x, z, wd, h) in enumerate(((-420, -600, 3, 4), (-190, -700, 4, 3), (80, -720, 3, 5), (320, -640, 4, 3), (560, -520, 3, 5), (730, -280, 4, 4), (760, 20, 3, 5), (-560, 330, 4, 4), (-280, 640, 3, 5), (60, 700, 4, 4), (400, 600, 3, 5), (650, 370, 4, 4))):
        house(P(x, -880, z), wd, h, (BIRD, GOLD, HEART)[n % 3], n)
    for i in range(-15, 16):
        for k in range(-14, 14):
            q = P(64 * i, -892 + 10 * math.sin(i) * math.sin(k * 0.8), 64 * k)
            if np.linalg.norm(q) < 1105:
                fill(w, q, UP, X, (59, 13, 59), GOLD if (i % 5 == 0 or k % 5 == 0) and (i + k) % 2 else W.BLUE, "and then it snowed", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was a leaf at a time", "he had got a red stone", "there was a swallow", "he was gold all over", "limb", "something went crack", "he was up on a pole", "I can see all of it", "it is lead", "and then it snowed")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bird": eye([260, 640, -1180], [300, 420, -420], 84),
    "him": eye([-420, 220, -1180], [-640, 60, -230], 86),
    "town": eye([520, -440, -1220], [80, -760, -360], 92),
}
PARTS = {"nucleus": "Hearts", "membrane": "Casements", "cytoplasm": ("Lovestruck", "even"), "sky": "Rooftops"}
FLORA = [
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "WindPine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owl", "Space", 2), ("Walrus", "Mass", 1), ("Mammuthus", "Time", 2), ("Manis", "Charge", 4), ("Waxwing", "Space", 3))]
HIVES = []
