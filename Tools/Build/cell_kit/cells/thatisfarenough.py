"""It is a king on a chair, and it is in the sea.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thatisfarenough"
SEED = 3097
NAME = "He Got His Feet Wet on Purpose"
DESCRIPTION = "He had them carry it down there. He had them put it right on the edge, on the sand, and he sat on it with his crown on. And he said to the sea, stop. And it did not. It came over his shoes, and it came up to his knees, and all of the people were standing behind him going oh dear. And everybody says what a silly king. My teacher said it on the news, she said he is like that man with the tide. But that is not what he did! They kept telling him how good he was. They said that he could do anything, and he was fed up with it. So he said, get my chair. And he knew that it would come. He was from Denmark, he had been in a boat for his whole life. And he got up with his socks all wet and he said, there you are then. And he took his crown off and he never put it on again. And the first people who wrote it down all knew that. It is just that it is funnier the other way. So he showed everybody that he was not stupid, and it is the only thing that we know about him, and it is that he was. And the chair is still there and it is going out. And it did come twice a day, all of the time that people were getting it wrong."
SUBJECT = "King Canute and the tide, throne on the beach, courtiers' flattery, misremembered story"
ORIGIN = {
    "maker": "people who would not stop saying how good he was",
    "today": "it is up to his knees",
    "needs": "somebody to tell it the right way round",
}
SEA, KING, THEM = W.TEAMS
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
    for m, (r, col) in enumerate(((478, W.BLUE), (520, KING), (566, KING), (608, W.BLUE))):          # it is a chair
        n = round(math.pi * 1.36 * r / 50)
        for i in range(n):
            a = -0.18 * math.pi + math.pi * 1.36 * (i + 0.5) / n
            o = P(math.cos(a), math.sin(a), 0)
            fill(w, o * r, Z, o, (math.pi * 1.36 * r / n * 0.92, 44 if m in (1, 2) else 26, 40), THEM if m in (1, 2) and i % 6 == 0 else col, "a chair", 446, 1130)
    for i in range(7):                                                       # with points on
        a = math.pi * (0.14 + 0.72 * i / 6)
        o = P(math.cos(a), math.sin(a), 0)
        for m in range(3 if i != 3 else 5):
            fill(w, o * (656 + 40 * m), Z, o, (62 - 15 * m if m < 4 else 14, 30, 38), KING if m < 2 else THEM, "a chair", 446, 1130)
    for e in (-1, 1):
        for i in range(9):
            fill(w, P(330 * e, -430, -60 - 62 * i), UP, Z, (84, 40, 58), KING if i % 3 else W.BLUE, "a chair", 446, 1130)
        for h in range(8):
            for z in (-30, -580):
                fill(w, P(330 * e, -470 - 44 * h, z), Z, UP, (66, 50, 41), KING if h % 3 else W.BLUE, "a chair", 446, 1130)
    for i in range(-5, 6):
        for j in range(10):
            fill(w, P(56 * i, -560, -60 - 56 * j), UP, X, (52, 34, 52), W.BLUE if abs(i) == 5 or j == 9 else (THEM if (i + j) % 2 else KING), "a chair", 446, 1130)
    c = P(0, -540, -560)
    hd = sit(w, c, (0, 0, -1), KING, 2.3, ((1.1, 1.25), (0.8, -0.25)), "a king")      # and he said to the sea, stop
    for i in range(12):
        g = math.tau * i / 12
        v = P(math.cos(g), 0, math.sin(g))
        fill(w, hd + UP * 62 + v * 60, v, UP, (30, 13, 32), THEM, "a king", 446, 1130)
        if i % 2 == 0:
            fill(w, hd + UP * 94 + v * 60, v, UP, (18, 13, 30), THEM, "a king", 446, 1130)
    for i in range(-2, 3):
        for m in range(3 - abs(i) // 2):
            fill(w, hd + P(20 * i, -52 - 22 * m, -68), -Z, UP, (18, 12, 21), W.BLUE, "a king", 446, 1130)
    for i in range(-3, 4):                                                   # that is his hand
        pass
    r2 = np.random.default_rng(3)
    for i in range(-20, 21):                                                 # it came over his shoes
        for j in range(-20, 21):
            x, z = 52 * i, 54 * j
            y = -735 + 30 * math.sin(z / 95 + 1.3 * math.sin(x / 260)) + 16 * math.sin(x / 80)
            if x > 250:
                y += 0.0011 * (x - 250) ** 2 * (0.5 + 0.5 * math.cos(max(-math.pi, min(math.pi, (z - 80) / 210))))
            q = P(x, y, z)
            rr = np.linalg.norm(q)
            if rr > 1100 or (x < -430 and z < 200):
                continue
            crest = math.sin(z / 95 + 1.3 * math.sin(x / 260)) > 0.62
            fill(w, q, UP + Z * 0.3 * math.cos(z / 95), X, (49, 10, 51), W.BLUE if crest or (i + j) % 3 == 0 else SEA, "the sea", 446, 1130)
    for i in range(27):                                                      # and it is coming anyway
        u = i / 26
        a = -0.95 + 3.05 * u
        for j in range(-7, 8):
            v = j / 7
            rr = 800 - 60 * u - 120 * u * u
            q = P(rr * math.cos(a) + 40, rr * math.sin(a) * 0.98, 170 + 58 * j + 90 * u)
            if u > 0.97 - 0.30 * v * v:
                continue
            o = P(math.cos(a), math.sin(a), 0)
            fill(w, q, o, P(-o[1], o[0], 0), (54, 11, 88), W.BLUE if j % 3 == 0 or u > 0.86 - 0.30 * v * v else SEA, "a big one", 446, 1130)
            if u > 0.82 - 0.30 * v * v:
                for h in range(3):
                    fill(w, q - o * (34 + 30 * h) - P(-o[1], o[0], 0) * -12 * h, P(-o[1], o[0], 0) + o * 0.4, o + X * 0.3 * math.sin(j * 2 + h), (28 - 6 * h, 11, 29), W.BLUE if h else SEA, "a big one", 446, 1130)
    for k in range(7):                                                       # and all of the people were going oh dear
        q = P(-560 - 62 * (k % 4), -700 + 0 * k, -470 + 118 * (k // 2) + 40 * (k % 2))
        man(w, q, UP, W.unit(P(-q[0], 0, -560 - q[2])), THEM, 1.35 + 0.12 * (k % 3), ((0.5, 0.55), (0.45, 0.6)), 0.1, hat=KING if k % 2 else None, part="people going oh dear")
    for i in range(-20, -7):
        for j in range(-20, 5):
            x, z = 52 * i, 54 * j
            q = P(x, -722 + 0.0 * x, z)
            if np.linalg.norm(q) > 1095:
                continue
            fill(w, q, UP, X, (49, 12, 51), W.BLUE if (i + 2 * j) % 4 else THEM, "the sand", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a king", "limb", "people going oh dear", "a chair", "a big one", "the sand", "the sea")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -40, 0], 124),
    "king": eye([140, -260, -1160], [0, -430, -600], 84),
    "them": eye([-1000, -240, -480], [-420, -560, -320], 96),
    "wave": eye([-620, 640, -760], [300, 100, 100], 104),
}
PARTS = {"nucleus": "Frogking", "membrane": "Buoys", "cytoplasm": ("Allfools", "even"), "sky": "Barometer"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Crab", "Mass", 4), ("Swift", "Space", 4), ("Lantern", "Charge", 3))]
HIVES = []
