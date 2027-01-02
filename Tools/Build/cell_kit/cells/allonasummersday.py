"""It is a tart and there are a lot of them and somebody has got them all under their arm.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "allonasummersday"
SEED = 3075
NAME = "He Brought Them Back"
DESCRIPTION = "It is a table, and it is outside, and it is hot. And there is a queen, and she has got flour on her nose, and she made some tarts. She made them herself. And they are all in rows and they are red. And there is a man, and he is a knave, and he has got a feather in his hat, and he has got his arms full of them. And he is climbing over the hedge. And one of them is falling out. And they are all playing cards! They are flat. She is a queen from one side and if you turn her over she is still a queen. She has got two heads and no legs, and so has he. And he only ever looks sideways, the knave of hearts, you can only see one of his eyes. So nobody ever knows what the other one is doing. And there is a king, and he shouted at him, and he beat him full sore. And everybody forgets the last bit. It says that he brought back the tarts! And he said that he would not do it any more. All of them. He had not eaten one. And it is only that somebody put him in a book, in a courtroom, and there was a girl in it who got very big, and everybody remembers that one. And in there they never do find out."
SUBJECT = "The Queen of Hearts she made some tarts, Knave of Hearts stole them, playing cards, trial in Alice"
ORIGIN = {
    "maker": "the queen, and she has got flour on her nose",
    "today": "he has got his arms full of them",
    "needs": "bringing back",
}
KNAVE, TART, QUEEN = W.TEAMS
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
    def card(c, n, up, wd, hh, who, rows):                                   # they are flat
        n, up = W.unit(n), W.unit(up)
        s = np.cross(up, n)
        S = 42
        for j in range(-hh, hh + 1):
            for i in range(-wd, wd + 1):
                if abs(i) == wd and abs(j) == hh:
                    continue
                edge = abs(i) == wd or abs(j) == hh
                y, x = (j, i) if j >= 0 else (-j, -i)                        # she has got two heads and no legs
                r = rows[hh - y] if 0 <= hh - y < len(rows) else ""
                ch = r[x + wd] if 0 <= x + wd < len(r) else "."
                if ch == " ":
                    continue
                dom = {"o": who, "#": TART, "-": W.BLUE, ".": W.BLUE, "c": QUEEN, "k": KNAVE}[ch]
                fill(w, c + s * S * i + up * S * j, n, up, (S * 0.92, 24 if ch != "." else 9, S * 0.92), QUEEN if edge and who != QUEEN else (TART if edge else dom), "playing cards", 424, 1172)
    face = ["...........", "..#.c.c.c..", "....ccccc..", "...oo...oo.", "...o.k.k.o.", "...o..#..o.", "...oo.-.oo.", "..kkkkkkkk.", ".kkk#kk#kk.", ".kk#kk#kkk."]
    for k, (g, who) in enumerate(((-2.45, QUEEN), (-0.70, KNAVE), (0.55, QUEEN), (2.6, KNAVE), (1.57, TART))):
        o = P(math.cos(g), 0, math.sin(g))
        card(P((-790, 790)[k], 130, 40) if k < 2 else o * 840 + UP * 60, P((0.30, -0.30)[k], 0, -1) if k < 2 else -o + UP * 0.08, UP + P((-0.10, 0.10)[k], 0, 0) if k < 2 else UP + o * 0.12, 5, 9, who, face)
    tilt = W.unit(P(0, 0.90, -0.43))                                         # it is a table, and it is outside, and there are some tarts
    ax = X
    az = np.cross(ax, tilt)
    def tart(c, up, R2, col):
        up = W.unit(up)
        a, b = W.tangent_pair(up)
        n = 11
        for i in range(n):
            g = math.tau * i / n
            v = a * math.cos(g) + b * math.sin(g)
            fill(w, c + v * R2 + up * 12, v - up * 0.5, up + v * 0.5, (math.tau * R2 / n * 0.92, 13, 0.55 * R2), W.BLUE if i % 2 else QUEEN, "some tarts", 424, 1172)
        for i in range(6):
            g = math.tau * i / 6
            v = a * math.cos(g) + b * math.sin(g)
            fill(w, c + v * R2 * 0.5 + up * 16, up + v * 0.15, v, (R2 * 0.5, 14, R2 * 0.52), TART, "some tarts", 424, 1172)
        fill(w, c + up * 24, up, a, (R2 * 0.42, 15, R2 * 0.42), TART, "some tarts", 424, 1172)
    for m in range(3):                                                       # and they are all in rows and they are red
        rr = 520 + 118 * m
        n = 16 + 4 * m
        for i in range(n):
            g = math.tau * i / n + 0.1 * m
            q = (ax * math.cos(g) + az * math.sin(g)) * rr - tilt * 130
            if m == 1 and i % 5 == 2 or (m == 2 and 9 < i < 14):              # and somebody has got them
                continue
            tart(q, tilt, 46, TART)
    for m in range(9):
        rr = 468 + 47 * m
        n = round(math.tau * rr / 54)
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            q = (ax * math.cos(g) + az * math.sin(g)) * rr - tilt * 168
            fill(w, q, tilt, ax * math.cos(g) + az * math.sin(g), (math.tau * rr / n * 0.92, 12, 44), W.BLUE if m % 2 == 0 or m == 8 else KNAVE, "a table", 424, 1172)
    kc = P(330, -560, -740)                                                  # and there is a man, and he is a knave
    kf = W.unit(P(0.95, 0, -0.32))
    man(w, kc, W.unit(UP + X * 0.22), kf, KNAVE, 2.4, ((0.8, 0.8), (0.7, 0.9)), 1.4, hat=TART, part="the knave of hearts")
    s = np.cross(UP, kf)
    for i in range(6):                                                       # and he has got a feather in his hat
        fill(w, kc + X * (116 - 22 * i) + UP * (560 + 14 * i - 3 * i * i), Z, X - UP * 0.2 * (2 - i), (34 - 4 * i, 10, 25), QUEEN, "the knave of hearts", 424, 1172)
    for k in range(7):
        q = kc + X * 90 + kf * 96 + UP * (210 + 42 * (k // 2)) + s * (44 if k % 2 else -40)
        tart(q, UP + P(math.sin(k * 2), 0, math.cos(k * 3)) * 0.4, 40, TART)
    tart(kc + P(-130, 150, -40), P(-0.6, 0.5, -0.6), 40, TART)
    tart(kc + P(-230, 30, 30), P(-0.3, -0.5, -0.8), 40, TART)
    qc = P(-420, -560, -690)                                                 # and there is a queen, and she has got flour on her nose
    qf = W.unit(P(0.5, 0, -0.86))
    man(w, qc, UP, qf, QUEEN, 2.5, ((1.3, 1.0), (1.1, 0.4)), 0.2, part="the queen of hearts")
    for m in range(6):
        r = 164 - 19 * m
        n = round(math.tau * r / 42)
        for i in range(n):
            g = math.tau * i / n
            v = P(math.cos(g), 0, math.sin(g))
            heart = v @ qf > 0.72 and m in (1, 2, 3)
            fill(w, qc + UP * (34 + 41 * m) + v * r, v + UP * 0.42, UP - v * 0.42, (math.tau * r / n * 0.92, 12, 41), TART if heart else (W.BLUE if m == 0 else QUEEN), "the queen of hearts", 424, 1172)
    for i in range(9):
        g = math.tau * i / 9
        v = P(math.cos(g), 0, math.sin(g))
        for m in range(1 + (i % 3 == 0)):
            fill(w, qc + UP * (524 + 30 * m) + v * 58, v, UP, (36 - 14 * m, 13, 28), TART if m else W.BLUE, "the queen of hearts", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the knave of hearts", "the queen of hearts", "limb", "some tarts", "playing cards", "a table")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 160, -1160], [0, -40, 0], 124),
    "knave": eye([480, -140, -1080], [330, -360, -700], 92),
    "queen": eye([-300, -140, -1130], [-420, -330, -690], 88),
    "above": eye([120, 1080, -360], [0, -60, 0], 108),
}
PARTS = {"nucleus": "Itusedtobecolder", "membrane": "Suits", "cytoplasm": ("Cherries", "even"), "sky": "Wildflowers"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Macaw", "Time", 3), ("Cordylus", "Charge", 4), ("Phrynosoma", "Mass", 4), ("Heloderma", "Space", 4), ("AntLion", "Time", 4))]
HIVES = []
