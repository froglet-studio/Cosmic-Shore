"""It is a hand and he thinks that he has got to the end of the world.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "iwashere"
SEED = 3108
NAME = "He Wrote His Name on One of Them"
DESCRIPTION = "He is a monkey, and he came out of a stone, and he could do anything. He had a stick that went as small as a needle and he kept it in his ear. And he had a cloud. And he could do one jump and it was a hundred and eight thousand miles, and so he told everybody that he should be in charge of heaven. And there was somebody very big and very quiet, and he said, all right. If you can jump out of my hand then you can have it. And the monkey thought, that is easy. It is only a hand! So he jumped. And he went past everything that there is, and he came to where it stops, and there were five big pink pillars holding up the sky. And he wanted to show that he had been, so he got a hair and he made it into a brush, and he wrote it on the middle one. And then he did a wee on the first one. It is in the book, it is a very old book, and it does say it. And he jumped all of the way back and he said, there, I did it. And the big one said, look down. And there was writing on his finger. And it did not smell very nice. And he had five hundred years with a mountain on him, to think about it. And I have thought about it as well. I do not think that he was silly. If you got to the end of the world and it was a finger, how would you know?"
SUBJECT = "Monkey King Sun Wukong, Journey to the West, Buddha's palm, five pillars, somersault cloud, golden cudgel"
ORIGIN = {
    "maker": "somebody very big, holding it out flat",
    "today": "he has just signed it",
    "needs": "him to look down",
}
CLOUD, HAND, HIM = W.TEAMS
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
    pal = lambda x, z: -640 + 0.00020 * (x * x + (z + 40) ** 2)              # he thinks that it is the end of the world
    for i in range(-14, 15):
        for j in range(-14, 15):
            x, z = 56 * i, 56 * j - 20
            r = math.hypot(x / 1.05, z)
            if r > 760:
                continue
            crease = abs(z + 330 - 0.0007 * x * x + 0.25 * x) < 30 or abs(z + 120 + 0.0006 * (x - 300) ** 2 - 40) < 30 or abs(math.hypot(x + 640, z + 200) - 470) < 30
            fill(w, P(x, pal(x, z), z), UP - P(x, 0, z) / 1500, X, (53, 3, 53), W.BLUE if crease or (i + j) % 4 == 0 else HAND, "a hand", 446, 1130)
    for m in range(6):                                                       # and that is his sleeve
        rr = 470 + 26 * m
        for i in range(40):
            a = math.tau * (i + 0.5 * (m % 2)) / 40
            v = P(math.cos(a), 0, math.sin(a))
            fill(w, P(0, -745 - 44 * m, 0) + v * rr, v, UP, (math.tau * rr / 40 * 0.92, 26, 42), HIM if m in (0, 1, 4) else (W.BLUE if m != 3 else CLOUD), "his sleeve", 446, 1130)
    fing = [(-500, 330, 1.0, 0.94), (-190, 520, 0.9, 1.05), (150, 530, 0.9, 1.08), (460, 380, 0.95, 0.98)]
    base = [P(-440, -560, 470), P(-160, -560, 620), P(150, -560, 620), P(430, -560, 480)]
    tips = [P(-640, 640, 150), P(-240, 960, 190), P(230, 970, 190), P(650, 650, 150)]
    for k in range(4):                                                       # and there were five big pillars
        a, d = base[k], tips[k]
        m1 = (a * 0.62 + d * 0.38) * 1.0 + P(a[0] * 0.30, -30, 190)
        m2 = (a * 0.25 + d * 0.75) + P(a[0] * 0.16, 30, 110)
        tube(w, [a, m1, m2, d], [112, 104, 92, 66], HAND, "five pillars", 13, 54, lambda t, g: W.BLUE if min(abs(t - 1), abs(t - 2)) < 0.2 or 3.0 < g < 5.4 or t > 2.62 and 4.0 < g < 5.4 else HAND)
        for q in W.fibonacci(18):
            if q[1] > 0:
                fill(w, d + q * P(64, 70, 64), q, W.tangent_pair(q)[0], (38, 13, 38), HAND, "five pillars", 446, 1130)
    tube(w, [P(-620, -540, -230), P(-840, -330, -330), P(-880, -80, -400), P(-820, 130, -430)], [116, 108, 96, 66], HAND, "five pillars", 13, 54, lambda t, g: W.BLUE if abs(t - 2) < 0.2 or 0.9 < g < 2.6 else HAND)
    for q in W.fibonacci(18):
        if q[1] > 0:
            fill(w, P(-820, 130, -430) + q * P(64, 70, 64), q, W.tangent_pair(q)[0], (38, 13, 38), HAND, "five pillars", 446, 1130)
    sg = [(-1, 3), (0, 3), (1, 3), (0, 2), (-1, 1), (0, 1), (1, 1), (0, 0), (-1, -1), (0, -1), (1, -1), (-1, -2.2), (1, -2.2), (0, -3), (-1, -3.8), (1, -3.8)]
    for (x, y) in sg:                                                        # he wrote it on the middle one
        fill(w, P(205 + 34 * x - 3 * y, 700 + 37 * y, 60 - 3 * y), -Z, X if x == 0 else UP, (17, 18, 40), HIM, "i was here", 446, 1130)
    c = P(470, 250, -640)                                                    # and he had a cloud
    r2 = np.random.default_rng(5)
    for k in range(9):
        o = c + P(-190 + 48 * k, -40 + 34 * math.sin(k * 1.9), 60 * math.cos(k * 2.1))
        rr = 66 + 26 * math.sin(k * 0.8)
        for q in W.fibonacci(30):
            fill(w, o + q * rr, q, W.tangent_pair(q)[0], (32, 12, 32), W.BLUE if q[1] < -0.35 else CLOUD, "a cloud", 446, 1130)
    for i in range(12):
        fill(w, c + P(230 + 24 * i, -30 + 26 * math.sin(i * 0.7), 40 + 26 * i), UP, X, (44 - 3 * i, 11, 26), CLOUD if i % 2 else W.BLUE, "a cloud", 446, 1130)
    m = c + P(0, 62, -10)
    f = W.unit(P(-0.75, 0, -0.66))
    man(w, m, UP, f, HIM, 1.75, ((0.9, 0.9), (0.2, 0.95)), 0.6, part="a monkey")
    s = np.cross(UP, f)
    hd = m + UP * 1.75 * 184
    for e in (-1, 1):
        for q in W.fibonacci(10):
            fill(w, hd + s * e * 64 + q * 22, q, W.tangent_pair(q)[0], (19, 10, 19), HIM, "a monkey", 446, 1130)
        for i in range(9):                                                   # two long feathers on his hat
            fill(w, hd + UP * (64 + 26 * i - 1.2 * i * i) + s * e * (20 + 5 * i) - f * 2.4 * i * i, s, UP - f * 0.16 * i, (18 - i, 11, 27), HAND, "a monkey", 446, 1130)
    for i in range(12):
        a = math.tau * i / 12
        v = f * math.cos(a) + s * math.sin(a)
        fill(w, hd + UP * 34 + v * 56, v, np.cross(UP, v), (17, 12, 27), W.BLUE, "a monkey", 446, 1130)
    for i in range(9):
        a = 0.42 * i
        fill(w, m + UP * (110 + 22 * i) - f * (52 + 44 * math.sin(a)) , s, UP - f * math.cos(a), (15, 15, 32), HIM, "a monkey", 446, 1130)
    st = m + (f * 60 + UP * 200 + s * 44) * 1.75 * 0.9
    sd = W.unit(P(-0.72, 0.62, -0.1))
    for i in range(-9, 10):                                                  # it went as small as a needle
        fill(w, st + sd * 34 * i, Z, sd, (20, 20, 31), HAND if abs(i) > 7 else (W.BLUE if i % 3 == 0 else HIM), "his stick", 446, 1130)
    for k in range(7):                                                       # and he went past everything that there is
        a = 0.5 + 0.85 * k
        o = P(890 * math.cos(a), -250 + 70 * k, 890 * math.sin(a) * 0.8)
        for h in range(4):
            for q in W.fibonacci(18):
                if q[1] > -0.35:
                    fill(w, o + P(-math.sin(a), 0, math.cos(a)) * (62 * h - 93) + q * (56 - 10 * abs(h - 1.5)), q, W.tangent_pair(q)[0], (32, 11, 32), CLOUD if (h + k) % 3 else W.BLUE, "some clouds", 446, 1130)
    c = P(-250, pal(-250, -600) + 14, -600)                                  # a hair off his arm, and it was a brush
    f = W.unit(P(0.5, 0, -0.85))
    man(w, c, UP, f, HIM, 1.5, ((0.8, 0.9), (0.4, 0.1)), 0.5, hat=CLOUD, part="another one of him")
    b0 = c + UP * 330 + f * 90
    for i in range(7):
        fill(w, b0 + W.unit(P(0.3, 0.9, -0.2)) * 33 * i, Z, P(0.3, 0.9, 0), (15, 15, 30), CLOUD if i > 4 else W.BLUE, "a brush", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "i was here", "a monkey", "limb", "another one of him", "a brush", "his stick", "a cloud", "five pillars", "some clouds", "a hand", "his sleeve")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([380, 420, -1130], [380, 380, -500], 88),
    "name": eye([420, 900, -760], [180, 640, 100], 88),
    "side": eye([-1040, 260, -420], [0, -60, 0], 106),
}
PARTS = {"nucleus": "Stonehead", "membrane": "Swirl", "cytoplasm": ("Feather", "even"), "sky": "Neighbour"}
FLORA = [
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hobby", "Time", 3), ("Manis", "Charge", 4), ("Kestrel", "Charge", 2), ("Tapejara", "Space", 2), ("Styracosaurus", "Mass", 2))]
HIVES = []
