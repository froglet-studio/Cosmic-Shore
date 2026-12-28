"""It is a pot and it has got everything in it that anybody knows.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "tiditonyourback"
SEED = 3116
NAME = "There Was Some That He Had Missed"
DESCRIPTION = "He is a spider and he is a man as well, it depends. And he went round and he got all of the clever out of everybody. He asked all of them, and he put it in a pot, and he put the lid on. And then he had all of it! So he had to put it somewhere where nobody could get at it. And there was a tree, it was the tallest one, with spikes on. And he tied the pot on his front. And he went up, and it got in the way of his knees. He had eight of them. And he slid down, and he went up, and it banged, and he slid down. And his little boy was standing there. And he said, dad. Why do you not tie it on your back? And it worked. He went straight up. And he got to the top and he sat there with all of the clever in the world in his arms. And he thought, so where did he get that from. And he was so cross that he dropped it. And it broke and it went in the river, and everybody ran and got a bit, and that is why nobody has got all of it. And he did not write it down, nobody did. They told it. And some of the people were taken away over the sea, in ships, and they were not let bring one single thing. And they are telling it on the other side. It is the same one, it has got the same tree. So you can not take it off people. He could have just asked them."
SUBJECT = "Anansi the spider and the pot of wisdom, Akan folk tale, Ghana, Jamaica, silk cotton tree"
ORIGIN = {
    "maker": "everybody else, a bit at a time",
    "today": "he is nearly at the top and it is in the way of his knees",
    "needs": "to be tied on the other side",
}
TREE, SPIDER, POT = W.TEAMS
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
    def pr(y):                                                               # it is a pot
        v = (y + 560) / 1060
        return 270 + 330 * math.sin(math.pi * min(1, max(0, 0.10 + 0.82 * v))) ** 0.75
    for j in range(19):
        y = -540 + 58 * j
        r = pr(y)
        n = round(math.tau * r / 62)
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            v = P(math.cos(a), 0, math.sin(a))
            if v[2] < -0.50 and -330 < y < 330:                              # so that you can see that he has got it
                continue
            sl = (pr(y + 5) - pr(y - 5)) / 10
            col = W.BLUE if j in (5, 13) else (TREE if j == 9 and i % 2 else POT)
            fill(w, v * r + UP * y, v - UP * sl, UP + v * sl, (math.tau * r / n * 0.94, 13, 56), col, "a pot", 446, 1130)
    for i in range(30):
        a = math.tau * i / 30
        v = P(math.cos(a), 0, math.sin(a))
        fill(w, v * 330 + UP * 566, v + UP, np.cross(UP, v), (52, 34, 66), W.BLUE if i % 3 == 0 else POT, "a pot", 446, 1130)
    for m in range(3):                                                       # and he put the lid on
        r = 270 - 90 * m
        for i in range(round(math.tau * r / 60)):
            a = math.tau * i / round(math.tau * r / 60)
            v = P(math.cos(a), 0, math.sin(a))
            fill(w, v * r + UP * (610 + 30 * m), UP + v * 0.3, v, (56, 14, 82), POT if m != 1 else W.BLUE, "the lid", 446, 1130)
    ball(P(0, 730, 0), 58, POT, "the lid", 32, 13)
    for i in range(38):                                                      # with spikes on
        y = -1000 + 54 * i
        lim = math.sqrt(max(0, 1090 ** 2 - y * y))
        c = P(min(760, lim - 100), y, 60)
        if lim < 260 or c[0] < 480:
            continue
        for k in range(12):
            a = math.tau * (k + 0.5 * (i % 2)) / 12
            v = P(math.cos(a), 0, math.sin(a))
            fill(w, c + v * 118, v, UP, (56, 14, 51), W.BLUE if (i * 5 + k * 3) % 7 == 0 else TREE, "a tree", 446, 1130)
            if (i + k * 5) % 9 == 0 and v[0] < 0.7:
                for h in range(3):
                    fill(w, c + v * (146 + 26 * h), UP, v, (28 - 9 * h, 28 - 9 * h, 25), W.BLUE if h == 2 else TREE, "spikes", 446, 1130)
    for k in range(6):
        a = 0.4 + 1.04 * k
        d = W.unit(P(-0.7 + 0.9 * math.cos(a), 0.42, 0.5 + 0.9 * math.sin(a)))
        for m in range(4):
            q = P(560, 820, 90) + d * (70 + 60 * m)
            if np.linalg.norm(q) < 1080:
                fill(w, q, Z, d, (32 - 4 * m, 26, 56), TREE, "its leaves", 446, 1130)
        ball(P(560, 850, 90) + d * 270, (120, 60, 120), TREE, "its leaves", 44, 12, lambda q: W.BLUE if q[1] < -0.4 else TREE)
    h = P(-90, 560, -590)                                                    # he is a spider and he is a man as well
    ball(h, (150, 134, 138), SPIDER, "him", 38, 14)
    for k in range(6):
        x, y = ((-62, 24), (62, 24), (-24, 66), (24, 66), (-108, 50), (108, 50))[k]
        r = 27 if k < 2 else 17
        q = h + P(x, y, -math.sqrt(max(0, 1 - (x / 150) ** 2 - (y / 134) ** 2)) * 138 - 10)
        for m in range(2):
            fill(w, q - Z * 12 * m, q - h, UP, ((r * 2, r * 0.9)[m], 13, (r * 2, r * 0.9)[m]), (W.BLUE, TREE)[m], "his eyes", 446, 1130)
    for i in range(-3, 4):
        fill(w, h + P(25 * i, -56 + 2.4 * i * i, -132 + 3 * i * i), -Z, X, (15, 14, 24), W.BLUE, "his eyes", 446, 1130)
    for m in range(4):
        r = (178, 104, 98, 90)[m]
        n = round(math.tau * r / 44)
        for i in range(n):
            a = math.tau * i / n
            v = P(math.cos(a), 0, math.sin(a))
            fill(w, h + UP * (124 + 36 * max(0, m - 0.6)) + v * r, UP if m == 0 else v, v if m == 0 else UP, (42, 13, 74 if m == 0 else 34), POT if m != 1 else W.BLUE, "his hat", 446, 1130)
    for e in (-1, 1):                                                        # he had eight of them
        for k in range(4):
            a = h + P(118 * e, -44 - 14 * k, 30 + 12 * k)
            y1 = 360 - 220 * k
            if e < 0:
                pts = [a, P(-560 - 30 * math.sin(k * 1.5), y1 + 200, -470 + 40 * k), P(-690 + 14 * k, y1 - 40, -300 + 60 * k), P(-600 + 20 * k, y1 - 230, -200 + 10 * k)]
            else:
                pts = [a, P(330 + 40 * k, y1 + 230, -640 + 50 * k), P(610, y1 + 70, -470 + 30 * k), P(690, y1 - 60 - 20 * k, -130)]
            tube(w, pts, [38, 34, 30, 24], SPIDER, "his knees", 7, 44, lambda t, g: W.BLUE if min(abs(t - 1), abs(t - 2)) < 0.17 else SPIDER)
    for i in range(44):                                                      # and he tied it on his front
        a = math.tau * i / 44
        q = P(660 * math.cos(a), -30 + 150 * math.sin(a), 0) + Z * 0
        q = P(650 * math.cos(a), -20 + 210 * math.sin(a) * 0.6, 650 * math.sin(a))
        if q[2] < -400:
            continue
        fill(w, q, UP, np.cross(UP, W.unit(q)), (26, 26, 88), W.BLUE if i % 4 == 0 else SPIDER, "some string", 446, 1130)
    c = P(-330, -900, -470)                                                  # dad, why do you not
    man(w, c, UP, W.unit(P(0.5, 0, -0.1)), SPIDER, 1.5, ((0.65, 1.15), (0.3, 0.1)), 0.1, part="his little boy")
    for e in (-1, 1):
        for k in range(2):
            tube(w, [c + UP * (190 - 40 * k), c + P(90 * e, 230 - 60 * k, -30), c + P(130 * e, 110 - 70 * k, -30)], [13, 12, 9], SPIDER, "his little boy", 5, 26, None)
    for i in range(-13, 14):
        for j in range(-11, 9):
            x, z = 60 * i, 60 * j
            if x * x + z * z < 640 ** 2 and (i * 3 + j) % 4:
                fill(w, P(x, -925 + 10 * math.sin(i + j * 2), z), UP, X, (54, 12, 54), W.BLUE if (i + j) % 3 == 0 else TREE, "down there", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his eyes", "his hat", "him", "his little boy", "limb", "his knees", "spikes", "some string", "the lid", "a pot", "a tree", "its leaves", "down there")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-60, 460, -1140], [-60, 380, -500], 88),
    "boy": eye([-700, -560, -960], [-240, -640, -300], 88),
    "side": eye([1060, 120, -460], [100, 40, 0], 106),
}
PARTS = {"nucleus": "Potterswheel", "membrane": "Bakehouse", "cytoplasm": ("Pip", "even"), "sky": "Neighbour"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Ladybird", "Mass", 4), ("Ant", "Mass", 5), ("Swift", "Space", 4))]
HIVES = []
