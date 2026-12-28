"""Every one of them wants to get away from all the others.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "eachhairtoitself"
SEED = 2953
NAME = "Put Your Hand on It and Do Not Let Go"
DESCRIPTION = "There is a belt, and it goes up the inside, round and round, and it is only rubber. And there is a comb at the bottom that does not quite touch it, and it puts something on the belt, like you put butter on, and it goes up. And there is a big round ball at the top, and it is all hollow. And it comes off on to that. And it can not get down again. So there is more and more, and it can not stand itself, it all wants to be as far away as it can get from the rest of it, and that is why it goes to the outside. And if you put your hand on it then it goes on you. And then your hair does. Every hair is trying to leave."
SUBJECT = "The Van de Graaff generator: a rubber belt carrying electric charge up a column to a hollow metal sphere, combs, sparks, like charges repelling and hair standing on end"
ORIGIN = {
    "maker": "a rubber belt, and a man who said that it did not hurt",
    "today": "she has put her hand on it, and she has not let go",
    "needs": "nobody else to touch her nose",
}
JUMPER, FACE, HAIR = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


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


def spark(w, a, b, k, dom):
    """It does not go straight. It never does."""
    d = b - a
    x, y = W.tangent_pair(W.unit(d))
    n = max(3, int(np.linalg.norm(d) / 44))
    p = [a]
    for i in range(1, n):
        p.append(a + d * i / n + (x * math.sin(2.4 * i + k) + y * math.cos(3.7 * i + 2 * k)) * 24)
    p.append(b)
    for s, t in zip(p, p[1:]):
        fill(w, (s + t) / 2, np.cross(t - s, x + 0.3 * y), t - s, (12, 12, np.linalg.norm(t - s) * 0.86), dom, "spark")


def build(w):
    n = 210                                                                  # her hair, and every one of them wants to go somewhere else
    for k in range(n):
        y = 0.99 - 1.12 * (k + 0.5) / n
        g = k * W.GOLDEN
        c = math.sqrt(max(0.0, 1 - y * y))
        d = np.array([c * math.sin(g), y, -c * math.cos(g)])
        if d[2] < -0.42 and y < 0.62:                                        # not on her face
            continue
        long = 480 + 150 * math.sin(2.7 * k)
        side = W.unit(np.cross(d, np.array([math.sin(k), math.cos(1.7 * k), math.sin(2.3 * k)])))
        m = round(long / 58)
        for i in range(m):
            t = (i + 0.5) / m
            p = d * (446 + long * t) + side * 46 * math.sin(2.2 * t + k) * t - UP * 40 * t * t
            q = d * long + side * 46 * (math.sin(2.2 * t + k) + 2.2 * t * math.cos(2.2 * t + k)) - UP * 80 * t
            fill(w, p, side, q, (22 - 9 * t, 15 - 5 * t, long / m * 0.9), HAIR if i < m - 1 else W.BLUE, "hair", 436, 1160)
    for e in (-1, 1):
        a = W.unit(np.array([0.36 * e, 0.16, -0.92]))                        # eyes, and they are as wide as they go
        s = W.unit(np.cross(UP, a))
        u = np.cross(a, s)
        for r, m, dom in ((74.0, 14, W.BLUE), (42.0, 9, FACE), (14.0, 4, JUMPER)):
            for i in range(m):
                g = math.tau * i / m
                o = s * math.cos(g) + u * math.sin(g)
                fill(w, W.unit(a * 470 + o * r) * (462 + 12 * (r < 60)), a, o, (math.tau * r / m * 0.86, 17, 27), dom, "eye", 436)
        for i in range(5):
            h = (i - 2) * 0.13
            b = W.unit(np.array([0.36 * e + h, 0.46 - 0.9 * h * h, -0.88]))
            fill(w, b * 468, b, X + UP * -1.8 * h, (24, 18, 54), HAIR, "eyebrow", 436)
        b = W.unit(np.array([0.98 * e, -0.02, 0.10]))                         # ears
        for i in range(12):
            g = math.tau * i / 12
            o = UP * math.cos(g) * 1.25 + Z * math.sin(g)
            fill(w, b * 474 + o * 62 + X * e * 24, X * e + o * 0.3, np.cross(X, o), (24, 24, 36), FACE, "ear", 436)
        for i in range(12):                                                  # and red cheeks
            o = W.unit(np.array([0.60 * e, -0.20, -0.78])) + 0.052 * math.sqrt(i) * (UP * math.cos(i * W.GOLDEN) + X * math.sin(i * W.GOLDEN))
            o = W.unit(o)
            fill(w, o * 458, o, W.tangent_pair(o)[0], (44, 14, 44), FACE, "cheek", 436)
    for q in W.fibonacci(30):
        if q[2] < 0.35:
            fill(w, np.array([0.0, -40, -472.0]) + q * np.array([42, 40, 52.0]), q, W.tangent_pair(q)[0], (26, 13, 26), FACE, "nose", 436)
    for i in range(15):                                                      # she has got a tooth out
        h = (i - 7) / 7
        o = W.unit(np.array([0.46 * h, -0.52 + 0.17 * h * h, -0.86]))
        fill(w, o * 468, o, X + UP * 0.70 * h, (20, 17, 31), FACE, "mouth", 436)
        o = W.unit(np.array([0.42 * h, -0.43 + 0.13 * h * h, -0.88]))
        if i not in (6,):
            fill(w, o * 464, o, X + UP * 0.6 * h, (42, 13, 29), W.BLUE, "tooth", 436)
    for m in range(3):
        ring(w, UP * (-486.0 - 46 * m), UP, 176, 20, (22, 41), FACE, "neck")
    for m in range(8):                                                       # her best jumper, with stripes on it
        r = (228, 330, 420, 480, 512, 520, 500, 450)[m]
        y = -600 - 47.0 * m
        n = round(math.tau * r / 60)
        for i in range(n):
            g = math.tau * i / n
            o = np.array([math.sin(g) * 1.12, 0, -math.cos(g) * 0.72])
            fill(w, o * r + UP * y, o + UP * (0.9 if m < 3 else 0.15), np.cross(o, UP), (52, 20, math.tau * r / n * 0.86), JUMPER if m % 3 != 2 else HAIR if i % 2 else W.BLUE, "jumper")
    band = lambda u, g: HAIR if 0.9 < u < 1.15 else JUMPER
    tube(w, [(440, -700, -160), (640, -600, -260), (740, -400, -320), (770, -250, -320)], (92, 82, 66, 54), JUMPER, "sleeve", 12, 44.0, bands=band)
    c = np.array([815.0, 10.0, -330.0])                                       # the machine. It hums
    for f in range(5):
        a = c + np.array([-46.0 + 23 * f, -150 + 6 * abs(f - 2), -60 - 10 * f + 20])
        T.limb(w, [np.array([770.0, -235, -330]) + X * 13 * (f - 2), a - UP * 20, a + UP * 60 + Z * -6], 11, FACE, 28)
    for q in W.fibonacci(170):
        fill(w, c + q * 158, q, W.tangent_pair(q)[0], (39, 15, 39), W.BLUE if abs(q[1]) < 0.08 else JUMPER, "globe", 455, 1160)
    for m in range(13):
        for k in range(8):
            g = math.tau * k / 8
            o = np.array([math.cos(g), 0, math.sin(g)])
            if k % 2 == 0:
                fill(w, c + UP * (-196 - 48.0 * m) + X * 40 + o * 56 + Z * 60, o, UP, (18, 12, 44), W.BLUE, "column", 455, 1160)
        fill(w, c + UP * (-196 - 48.0 * m) + np.array([40.0, 0, 60]), Z, UP, (46, 10, 43), HAIR if m % 2 else FACE, "belt", 455, 1160)
    for m in range(3):
        ring(w, c + np.array([20.0, -790 - 34 * m, 100.0]), UP, 120 + 14 * m, 16, (26, 30), JUMPER, "foot")
    for k in range(9):                                                       # and it goes off by itself
        q = W.unit(np.array([math.sin(2.1 * k), 0.2 + 0.7 * math.cos(1.3 * k), -0.7 * math.cos(2.7 * k)]))
        spark(w, c + q * 172, c + q * (300 + 40 * math.sin(k)), k, HAIR)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "nose", "eyebrow", "tooth", "mouth", "ear", "cheek", "limb", "neck", "sleeve", "globe", "belt", "column", "jumper", "hair", "foot", "spark")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 20, -1172], [0, 30, 0], 116),
    "face": eye([-300, -60, -940], [10, -10, -300], 92),
    "machine": eye([1000, 160, -900], [700, -80, -260], 92),
    "hair": eye([-420, 860, 480], [60, 260, 0], 104),
}
PARTS = {"nucleus": "Itisdeceptivelyspacious", "membrane": "Alittleoffthetop", "cytoplasm": ("Spark", "even"), "sky": "Dawn"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Beetle", "Time", 3), ("Butterfly", "Time", 3))]
HIVES = []
