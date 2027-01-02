"""It is a sword and look what it is on.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "nothungryanymore"
SEED = 3109
NAME = "He Asked If He Could Get Down Now"
DESCRIPTION = "He said, you are so lucky. He said it to the king every day, look at all your plates, look at your bed, you must be the happiest one that there is. And the king said, do you want a go? So he got to sit on the gold chair. And they brought him everything, there were cakes and there was music, and there was somebody just to do his hair. And he lay back and he had got a grape. And he looked up. And there was a sword, and it was pointing at him, and it was on one hair. It was one hair off a horse. And after that he did not want the grape. And he did not look at the cakes, and he kept his neck very still, and he said, please may I get down. And the king said, it is always there. It is there when I am asleep. And that king was scared of the barber, that is true. He would not have anybody near him with a razor, and he made his girls do it, and then he got scared of them as well, and they had to burn the hairs off with hot nutshells. And we got a hair from the farm, off a tail. We hung an apple on it and it held. It held for all of tea. And you would think that would be nice to know. But nobody sat on that chair. And there was not even a sword on it, it was only an apple."
SUBJECT = "Sword of Damocles hanging by a single horsehair, Dionysius of Syracuse, banquet, throne, anxiety of power"
ORIGIN = {
    "maker": "somebody who said that he would like a go",
    "today": "he has looked up",
    "needs": "one hair, and for nobody to sneeze",
}
SWORD, FEAST, HIM = W.TEAMS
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
    g, n, d = X, -Z, -UP                                                     # it is a sword
    for i in range(44):                                                      # there is a window and it is all very grand
        a = math.tau * i / 44
        o = X * math.cos(a) + UP * math.sin(a)
        for h in range(3):
            fill(w, o * (520 + 52 * h) + Z * (40 * h - 40), -Z * 0.8 + o * 0.6, o, (74 + 7 * h, 20, 46), (HIM, W.BLUE, FEAST)[h] if i % 4 else (W.BLUE, HIM, W.BLUE)[h], "a window", 446, 1130)
        if i % 2 == 0 and o[1] > -0.5:
            for h in range(3 + (i % 4 == 0)):
                fill(w, o * (690 + 56 * h) + Z * 60, -Z, o, (44 - 9 * h, 18, 51), HIM if h % 2 else FEAST, "a window", 446, 1130)
    z0 = -640
    for i in range(16):                                                      # and it is pointing at him
        y = 370 - 44 * i
        wd = 62 if i < 12 else 62 - 15 * (i - 11)
        for e in (-1, 1):
            fill(w, P(e * wd * 0.52, y, z0), -Z + X * e * 0.5, UP, (wd, 14, 41), SWORD if i % 5 else W.BLUE, "the blade", 446, 1130)
            fill(w, P(e * wd * 0.52, y, z0 + 34), Z + X * e * 0.5, UP, (wd, 12, 41), SWORD, "the blade", 446, 1130)
    for i in range(-6, 7):
        for h in range(2):
            fill(w, P(40 * i, 426 + 34 * h - 2.2 * i * i, z0 + 10), -Z, X, (32, 66 - 4 * abs(i), 38), W.BLUE if h and i % 3 == 0 else HIM, "the handle", 446, 1130)
    for i in range(7):
        for j in range(8):
            a = math.tau * j / 8
            v = P(math.cos(a), 0, math.sin(a))
            fill(w, P(0, 508 + 27 * i, z0 + 10) + v * 34, v, X * -math.sin(a) + UP * 0.3 + Z * math.cos(a), (25, 12, 26), HIM if (i + j) % 3 == 0 else FEAST, "the handle", 446, 1130)
    for q in W.fibonacci(30):
        fill(w, P(0, 736, z0 + 10) + q * 50, q, W.tangent_pair(q)[0], (31, 13, 31), HIM if q[1] < 0.6 else W.BLUE, "the handle", 446, 1130)
    for i in range(5):                                                       # and look what it is on
        fill(w, P(5 * math.sin(i * 2), 806 + 34 * i, z0 + 12 + 26 * i), -Z, UP + Z * 0.76, (7, 7, 38), W.BLUE, "one hair", 446, 1130)
    for i in range(-8, 9):
        fill(w, P(84 * i, 985 - 6 * i * i, -470 + 5 * i * i), Z, X - UP * 0.14 * i, (60, 34, 81), W.BLUE if i % 2 == 0 else FEAST, "a beam", 446, 1130)
    c = P(0, -660, -600)                                                   # so he got to sit on the gold chair
    f = W.unit(P(0.0, 0, -1))
    for i in range(-2, 3):
        for h in range(3):
            fill(w, c + X * 48 * i + Z * (44 * h - 40), UP, X, (45, 24, 41), W.BLUE if h == 0 else FEAST, "a chair", 446, 1130)
        for h in range(7):
            if (i / 2.4) ** 2 + (h / 6.6) ** 2 < 1.1:
                fill(w, c + X * 48 * i + Z * 96 + UP * (30 + 46 * h), Z, UP, (45, 20, 43), HIM if abs(i) == 2 or h == 6 else FEAST, "a chair", 446, 1130)
    for e in (-1, 1):
        for i in range(4):
            fill(w, c + X * 118 * e + UP * (20 + 26 * (i == 3)) + Z * (40 - 46 * i), X, Z, (52, 20, 43), HIM, "a chair", 446, 1130)
    hd = sit(w, c + UP * 14, f, HIM, 1.75, ((0.4, 0.95), (0.4, 0.95)), "he looked up")
    for i in range(14):
        a = math.tau * i / 14
        fill(w, hd + P(math.cos(a) * 44, 56 + 12 * (i % 2), math.sin(a) * 44), P(math.cos(a), 0.2, math.sin(a)), UP, (19, 11, 34), SWORD if i % 2 else W.BLUE, "he looked up", 446, 1130)
    for e in (-1, 1):                                                        # and they brought him everything
        for i in range(9):
            for h in range(3):
                q = P(e * (330 + 62 * i), -600, -620 + 34 * i + 62 * h)
                fill(w, q, UP, X, (59, 20, 59), W.BLUE if h == 1 and i % 2 else FEAST, "a table", 446, 1130)
            if i % 4 == 1:
                for m in range(3):
                    fill(w, P(e * (330 + 62 * i), -640 - 46 * m, -560 + 34 * i), Z, UP, (36, 36, 43), FEAST, "a table", 446, 1130)
        for k in range(5):
            o = P(e * (360 + 112 * k), -578, -570 + 60 * k)
            for i in range(10):
                a = math.tau * i / 10
                v = P(math.cos(a), 0, math.sin(a))
                fill(w, o + v * 38, UP - v * 0.3, v, (24, 9, 32), W.BLUE, "a plate", 446, 1130)
            if k % 3 == 0:                                                   # there were cakes
                for m in range(3):
                    for i in range(8 - 2 * m):
                        a = math.tau * i / (8 - 2 * m)
                        v = P(math.cos(a), 0, math.sin(a))
                        fill(w, o + v * (36 - 11 * m) + UP * (28 + 32 * m), v, UP, (24, 14, 29), HIM if m % 2 else SWORD, "a cake", 446, 1130)
                fill(w, o + UP * 126, Z, UP, (18, 18, 24), HIM, "a cake", 446, 1130)
            elif k % 3 == 1:                                                 # and he had got a grape
                for q in W.fibonacci(18):
                    if q[1] > -0.5:
                        fill(w, o + UP * 48 + q * P(38, 44, 38), q, UP + X * 0.01, (23, 18, 23), HIM if q[0] > 0 else FEAST, "some grapes", 446, 1130)
            else:
                for i in range(6):
                    rr = (26, 10, 8, 20, 30, 34)[i]
                    for j in range(7):
                        a = math.tau * j / 7
                        v = P(math.cos(a), 0, math.sin(a))
                        fill(w, o + v * rr + UP * (14 + 25 * i), v, UP, (math.tau * rr / 7 * 0.95, 9, 23), SWORD, "a cup", 446, 1130)
    for k, (x, z, f2, col) in enumerate(((-760, -300, P(0.8, 0, -0.6), FEAST), (-560, -90, P(0.7, 0, -0.7), HIM), (780, -300, P(-0.8, 0, -0.6), FEAST), (590, -90, P(-0.7, 0, -0.7), SWORD))):      # and somebody just to do his hair
        c2 = P(x, -760, z)
        man(w, c2, UP, W.unit(f2), col, 1.45, ((0.7, 0.4), (0.7, 0.5)), 0.1, hat=None, part="and music")
        s = np.cross(UP, W.unit(f2))
        o = c2 + UP * 210 + W.unit(f2) * 100
        for i in range(7):
            fill(w, o + s * (30 * i - 90), W.unit(f2), UP, (14, 14, 110 - 9 * i), W.BLUE if i % 2 else HIM, "and music", 446, 1130)
    for i in range(-15, 16):                                                 # it is only a floor
        for j in range(-12, 13):
            x, z = 62 * i, 62 * j - 100
            if x * x + z * z < 760 ** 2 and (i + j) % 2 == 0:
                fill(w, P(x, -770, z), UP, X, (59, 5, 59), W.BLUE if i % 3 else FEAST, "a floor", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the blade", "he looked up", "limb", "a cake", "some grapes", "a cup", "a plate", "a chair", "a table", "and music", "one hair", "the handle", "a beam", "a window", "a floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-120, -420, -1080], [120, -600, -520], 88),
    "table": eye([-860, -260, -760], [-460, -600, -400], 88),
    "above": eye([360, 960, -560], [0, -160, -100], 104),
}
PARTS = {"nucleus": "Nodding", "membrane": "Swords", "cytoplasm": ("Touche", "even"), "sky": "Errantry"}
FLORA = [
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Buceros", "Space", 4), ("Lampris", "Charge", 4), ("Argusianus", "Time", 4), ("Paradisaea", "Mass", 4), ("Myrmecobius", "Mass", 4))]
HIVES = []
