"""It is on a door and it is looking at you.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasonlytheknocker"
SEED = 3107
NAME = "He Had Never Looked at It Before"
DESCRIPTION = "It is a door knocker. It had been on the door for the whole time that he lived there, and he had never once looked at it. And he had got his key in the door, and it was a face. It was the man he used to work with. And that man had been dead for seven years, that same night. It was not cross. It had its glasses pushed up on its head like it always did, and its hair was moving about, as if there was hot air. And then it was a knocker. So he said pooh, and he shut the door, and he did look behind it first, in case the back of the head was sticking out into the hall. And after that there were four of them, with the chains. And he got given his whole life to look at in one go. And my brother says that it was a dream because he ate some cheese, and the man says that as well, he says you are a bit of old beef. But I like that it was the knocker. They could have started with anything. He walked past it two times every day and he never saw it, and I think that was what was wrong with him. And we did it at school, we had to draw our own front door. And nobody could do it. I had it with a letter box in the middle and it has not got one at all. It is at the side. It has been there since before I was born."
SUBJECT = "A Christmas Carol by Charles Dickens, Marley's face in the door knocker, Scrooge, ghost chains, cash boxes, inattentional blindness"
ORIGIN = {
    "maker": "somebody who was sorry, and seven years late",
    "today": "it is about to be a knocker again",
    "needs": "him to look at it",
}
DOOR, MARLEY, BRASS = W.TEAMS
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
    r2 = np.random.default_rng(3)
    for i in range(-12, 13):                                                 # it is a door
        for j in range(-13, 14):
            x, y = 64 * i, 66 * j
            r = math.hypot(x, y)
            if r > 1095 or r < 610 or (y > 330 and x * x + (y - 330) ** 2 > 770 ** 2):
                continue
            line = abs(abs(x) - 640) < 33 and abs(y) < 760 or abs(abs(y) - 726) < 34 and abs(x) < 640
            fill(w, P(x, y, 130 + (20 if line else 0)), Z, UP, (61, 10, 63), W.BLUE if line or (i % 6 == 3) else DOOR, "a door", 446, 1130)
    for i in range(24):
        a = 0.02 * math.pi + 0.96 * math.pi * i / 23
        q = P(850 * math.cos(a), 250 + 800 * math.sin(a), 90)
        q = q * min(1, 1075 / np.linalg.norm(q))
        fill(w, q, P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (60, 34, 98), W.BLUE if i % 3 == 0 else BRASS, "round the door", 446, 1130)
    for e in (-1, 1):
        for i in range(12):
            fill(w, P(845 * e, 210 - 72 * i, 90), X, UP, (60, 60, 66), W.BLUE if i % 4 == 0 else BRASS, "round the door", 446, 1130)
    for q in W.fibonacci(520):                                               # and it was a face
        if q[2] < 0.30 and q[1] < 0.40 and abs(q[0]) < 0.80 or q[2] > 0.72:
            continue
        o = q * P(1.0, 1.13, 1.0) * 500
        brow = q[1] >= 0.40 and q[2] < 0.3
        fill(w, o, q, UP - q * q[1] + X * 0.01, (72, 13, 72), (W.BLUE if q[1] < 0.55 else MARLEY) if brow else MARLEY, "a face", 446, 1130)
    for i in range(44):                                                      # it had a cloth tied round it
        a = math.tau * i / 44
        o = P(math.cos(a), math.sin(a), 0)
        for h in range(2):
            fill(w, P(540 * o[0], 615 * o[1], -30 - 58 * h), o, P(-math.sin(a), math.cos(a), 0), (54, 14, 78), W.BLUE if h else BRASS, "a cloth", 446, 1130)
    for e in (-1, 1):
        for i in range(5):
            fill(w, P(e * (40 + 40 * i), 668 + 42 * math.sin(i * 0.9), -80), Z, P(e, 0.5 - 0.3 * i, 0), (46 - 4 * i, 20, 42), BRASS, "a cloth", 446, 1130)
        for i in range(28):                                                  # and its glasses pushed up
            a = math.tau * i / 28
            q = P(e * 178, 330, -455) + P(math.cos(a), math.sin(a) * 0.9, 0.36 * math.sin(a)) * 118
            fill(w, q, W.unit(P(0, 0.42, -0.9)), P(-math.sin(a), math.cos(a), 0.36 * math.cos(a)), (22, 22, 27), DOOR, "its glasses", 446, 1130)
        for i in range(9):
            fill(w, P(e * (300 + 26 * i), 340 + 3 * i, -430 + 48 * i), X, P(0.5 * e, 0, 1), (18, 18, 50), DOOR, "its glasses", 446, 1130)
        for i in range(7):
            fill(w, P(e * (72 + 36 * i), 150 + 20 * math.sin(i * 0.55), -520 + 7 * i), -Z, P(1, 0.2 * e, 0), (24, 18, 37), MARLEY, "its eyebrows", 446, 1130)
        for m in range(4):
            n = (1, 7, 13, 18)[m]
            for i in range(n):
                a = math.tau * i / n
                fill(w, P(e * 180, 40, -520) + P(math.cos(a), math.sin(a) * 0.7, 0) * 26 * m, -Z, P(-math.sin(a), math.cos(a), 0), (24, 15, 26), DOOR if m == 0 else (W.BLUE if m < 3 else MARLEY), "it is looking", 446, 1130)
        for i in range(9):
            fill(w, P(e * 520, -120 - 24 * i, -70), X, UP, (60 - 4 * i, 22, 25), MARLEY, "its ears", 446, 1130)
    for m in range(6):
        for i in range(-1, 2):
            fill(w, P((20 + 7 * m) * i, 70 - 34 * m, -505 - 12 * m), -Z + X * 0.5 * i, UP, (22 + 6 * m, 16, 33), MARLEY, "its nose", 446, 1130)
    for i in range(-5, 6):
        fill(w, P(38 * i, -250 - 1.2 * i * i, -470 + 2 * i * i), -Z, X, (24, 16, 37), W.BLUE, "its mouth", 446, 1130)
    for k in range(17):                                                      # and its hair was moving about
        a = 0.14 * math.pi + 0.72 * math.pi * k / 16
        o = P(math.cos(a), math.sin(a), 0)
        t = P(-math.sin(a), math.cos(a), 0)
        for i in range(7):
            q = P(560 * o[0], 640 * o[1], 80) + o * (30 + 44 * i) + t * 46 * math.sin(0.9 * i + k * 1.3)
            fill(w, q, Z, o + t * math.cos(0.9 * i + k * 1.3) * 0.9, (34 - 4 * i, 14, 46), W.BLUE if i > 4 else MARLEY, "its hair", 446, 1130)
    for i in range(40):                                                      # and then it was a knocker
        a = math.tau * i / 40
        q = P(300 * math.cos(a), -530 + 250 * math.sin(a), -470 - 60 * max(0, -math.sin(a)))
        if np.linalg.norm(q) < 470:
            continue
        fill(w, q, P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (46 + 16 * max(0, -math.sin(a)), 46, 46), W.BLUE if i % 8 == 0 else BRASS, "a knocker", 446, 1130)
    for q in W.fibonacci(46):
        fill(w, P(0, -790, -540) + q * 82, q, W.tangent_pair(q)[0], (38, 14, 38), BRASS, "a knocker", 446, 1130)
    for e, x0 in ((-1, -520), (1, 540)):                                     # and there were chains
        p = P(x0, -260, -300)
        for i in range(17):
            q = p + P(e * (22 * i), -30 * i + 0.9 * i * i, -26 * i + 0.4 * i * i)
            d = W.unit(P(e * 22, -30 + 1.8 * i, -26 + 0.8 * i))
            n = W.unit(np.cross(d, UP if i % 2 else X))
            b = np.cross(d, n)
            for h in (-1, 1):
                fill(w, q + b * 17 * h, n, d, (12, 14, 42), BRASS if i % 4 else W.BLUE, "a chain", 446, 1130)
            if i % 5 == 4:                                                   # with money boxes on
                c = q - UP * 74
                for (dx, dy, dz) in ((0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)):
                    n2 = P(dx, dy, dz)
                    fill(w, c + n2 * P(48, 34, 34), n2, X if dx == 0 else UP, (62, 10, 90) if dx == 0 else (62, 10, 62), DOOR, "a money box", 446, 1130)
                fill(w, c - Z * 44 + UP * 6, -Z, UP, (18, 12, 24), W.BLUE, "a money box", 446, 1130)
    c = P(-330, -790, -600)                                                  # he had never looked at it before
    for i in range(-3, 4):
        for h in range(3):
            fill(w, c + P(64 * i + 40, -8 - 30 * h, 40 - 60 * h), UP, X, (56, 26, 61), W.BLUE if h % 2 else DOOR, "the step", 446, 1130)
    f = W.unit(P(0.35, 0, 0.94))
    man(w, c, UP, f, MARLEY, 1.8, ((0.8, 0.6), (0.3, 0.2)), 0.1, hat=DOOR, part="him")
    s = np.cross(UP, f)
    for e in (-1, 1):
        for i in range(4):
            fill(w, c - f * 52 + s * 26 * e + UP * (196 - 38 * i), f, UP, (46, 11, 35), DOOR if i < 3 else W.BLUE, "him", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "him", "limb", "it is looking", "its glasses", "its eyebrows", "its nose", "its mouth", "a knocker", "a money box", "a chain", "a cloth", "its ears", "its hair", "the step", "a face", "round the door", "a door")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([160, 40, -1140], [0, -40, -400], 90),
    "him": eye([-640, -420, -1000], [-300, -560, -500], 88),
    "above": eye([500, 860, -700], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Post", "membrane": "Somebodythere", "cytoplasm": ("Snowflake", "even"), "sky": "Lanterns"}
FLORA = [
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Charge", 4), ("Fox", "Time", 2), ("Harvestman", "Mass", 4), ("Vipera", "Space", 4), ("Actias", "Time", 4))]
HIVES = []
