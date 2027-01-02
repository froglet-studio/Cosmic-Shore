"""It is a house made of cake, and there are some crumbs.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "morselbymorsel"
SEED = 3084
NAME = "The Birds Had Had It"
DESCRIPTION = "It is made of bread, and the roof is cake, and the windows are sugar. And there are two of them and they are eating it. And they have been in the wood for three days. He put stones down the first time, and they were white, and the moon came out and they could see them all the way home. And the next time he only had some bread. And the birds had had it. And it was not a mean thing, they were just birds. And there is a lady in the house, and she says who is nibbling? And they said it is the wind. And they did not even stop! And she has got a cage and an oven, and he puts a bone out so that she thinks that he is thin. And my gran says that there was a time when it rained all summer and there was nothing to eat for years. And there really were people who left them. So it is somebody who was very hungry who thought of it. You would not think of a house like that if you had just had your tea. And I said why is it her that is bad? And she said, because you cannot say to a child that it was the mum. In the first book it was their mum. And they changed it."
SUBJECT = "Hansel and Gretel, gingerbread house, breadcrumb trail, witch, cage, Great Famine origin"
ORIGIN = {
    "maker": "somebody who was very hungry",
    "today": "there is not much left of the corner",
    "needs": "some stones, and a moon",
}
WOOD, CAKE, SUGAR = W.TEAMS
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
    HX, HY0, HY1, HZ = 470, -560, 210, 470                                   # it is made of bread
    ridge = 660
    S = 55
    gone = lambda x, y, z: (x + 470) ** 2 + (y - 90) ** 2 * 0.8 + (z + 470) ** 2 < 215 ** 2       # and they are eating it
    for zz in (-HZ, HZ):
        for i in range(-9, 10):
            for j in range(23):
                x, y = 52.5 * i, HY0 + 26 + 52.5 * j
                if y > HY1 and abs(x) > (ridge - 30 - y) * HX / (ridge - HY1):
                    continue
                if zz < 0 and (abs(x) < 215 and y < 190 or x * x + (y - 190) ** 2 < 215 ** 2):   # you go in at the front
                    continue
                if gone(x, y, zz):
                    continue
                edge = zz < 0 and (abs(x) < 275 and y < 190 or x * x + (y - 190) ** 2 < 275 ** 2)
                fill(w, P(x, y, zz), Z * np.sign(zz), UP, (50, 26, 50), SUGAR if edge else (W.BLUE if (i + j) % 7 == 0 else CAKE), "a house made of cake", 446, 1130)
    for xx in (-HX, HX):
        for i in range(-8, 9):
            for j in range(15):
                z, y = 55 * i, HY0 + 26 + 52.5 * j
                if gone(xx, y, z):
                    continue
                win = abs(z - 20) < 130 and -270 < y < 40
                fill(w, P(xx, y, z), X * np.sign(xx), UP, (52, 9 if win else 26, 50), W.BLUE if win else CAKE, "a house made of cake", 446, 1130)
                if win and (i % 2 == 0):
                    fill(w, P(xx + 24 * np.sign(xx), y, z), X, UP, (13, 13, 50), SUGAR, "the windows are sugar", 446, 1130)
    sl = W.unit(P(HX + 70, -(ridge - HY1) - 30, 0))                          # and the roof is cake
    L = math.hypot(HX + 70, ridge - HY1 + 30)
    for e in (-1, 1):
        d = sl * P(e, 1, 1)
        nn = W.unit(P(e * -sl[1], sl[0], 0))
        for m in range(12):
            for j in range(-10, 11):
                q = P(0, ridge + 34, 0) + d * (L * (m + 0.5) / 12) + Z * (54 * j + (27 if m % 2 else 0)) + nn * (12 + 6 * (m % 2))
                if gone(*(q - UP * 100)):
                    continue
                fill(w, q, nn, d, (50, 18, L / 12 * 1.0), SUGAR if m % 3 == 1 else (W.BLUE if m % 3 == 2 else CAKE), "the roof is cake", 446, 1130)
        for j in range(22):                                                  # with icing, and it drips
            z = -575 + 55 * j
            q = P(0, ridge + 20, z) + d * (L + 16)
            if gone(*(q - UP * 60)):
                continue
            k = 1 + (j * 5) % 3
            for h in range(k):
                fill(w, q - UP * 30 * h, X * e, UP, (40 - 8 * h, 20, 29), W.BLUE, "the roof is cake", 446, 1130)
        for m in range(11):                                                  # and there are sweets all up the front
            q = P(0, ridge + 40, -HZ - 90) + d * (L * (m + 0.5) / 11) + nn * 20
            if gone(*(q - UP * 80)):
                continue
            for u in W.fibonacci(14):
                fill(w, q + u * 30, u, W.tangent_pair(u)[0], (22, 11, 22), (SUGAR, W.BLUE)[m % 2], "some sweets", 446, 1130)
    for i in range(6):
        for a in range(4):
            n = (X, Z, -X, -Z)[a]
            fill(w, P(255, 560 + 44 * i, 180) + n * 52, n, UP, (92, 20, 41), W.BLUE if i == 5 else WOOD, "a chimney", 446, 1130)
    c = P(-10, -555, -560)                                                   # and there is a lady in the house
    man(w, c, UP, -Z, WOOD, 1.75, ((1.1, 0.5), (0.7, 0.1)), 0.2, part="a lady in the house")
    hd = c + UP * 1.75 * 184
    for m in range(7):
        r = (92, 56, 48, 38, 28, 18, 10)[m]
        n = max(5, round(math.tau * r / 30))
        for i in range(n):
            g = math.tau * i / n
            o = P(math.cos(g), 0, math.sin(g))
            fill(w, hd + UP * (36 + 28 * m) + o * r + X * m * m * 1.5, UP if m == 0 else o, o if m == 0 else UP, (math.tau * r / n * 0.92, 11, 56 if m == 0 else 27), SUGAR if m == 1 else WOOD, "a lady in the house", 446, 1130)
    for i in range(7):
        fill(w, c + X * 96 - Z * 60 + UP * (22 + 40 * i), Z, UP, (14, 14, 37), W.BLUE, "a lady in the house", 446, 1130)
    for (x, z, dom, k, f, ar) in ((-560, -660, SUGAR, 1.55, P(0.75, 0, 0.66), ((1.0, 0.95), (0.9, 0.8))), (-330, -720, WOOD, 1.7, P(-0.55, 0, 0.83), ((0.9, 1.0), (1.1, 0.5)))):
        man(w, P(x, -560, z), UP, W.unit(f), dom, k, ar, 0.3, part="two of them")
        for i in range(2):
            fill(w, P(x, -560 + k * 158, z) + W.unit(f) * k * 74 - UP * 6 * i, W.unit(f), UP, (52, 30, 42), CAKE if i == 0 else W.BLUE, "two of them", 446, 1130)
    for i in range(-16, 17):
        for j in range(-17, 12):
            x, z = 56 * i + (28 if j % 2 else 0), 56 * j
            q = P(x, -586, z)
            if np.linalg.norm(q) > 1085:
                continue
            fill(w, q, UP, X, (53, 10, 53), W.BLUE if (i * 3 + j) % 5 else WOOD, "the wood", 446, 1130)
    kc = P(530, -560, -640)                                                  # and she has got a cage
    for i in range(16):
        g = math.tau * i / 16
        o = P(math.cos(g), 0, math.sin(g))
        for m in range(6):
            fill(w, kc + o * 124 + UP * (24 + 44 * m), o, UP, (13, 13, 41), WOOD, "a cage", 446, 1130)
        for m in range(3):
            a = 0.35 + 0.42 * m
            fill(w, kc + UP * 268 + (o * math.cos(a) + UP * math.sin(a)) * 124, o * math.cos(a) + UP * math.sin(a), UP * math.cos(a) - o * math.sin(a), (13, 13, 48), WOOD, "a cage", 446, 1130)
        for y in (6, 268):
            fill(w, kc + o * 134 + UP * y, o, UP, (48, 16, 22), W.BLUE, "a cage", 446, 1130)
    for k in range(12):                                                      # and the birds had had it
        u = k / 11
        q = P(-760 + 520 * u + 90 * math.sin(5 * u), -560, -420 - 480 * u)
        for h in range(2):
            fill(w, q + UP * (18 + 24 * h) + X * 6 * h, UP, X + Z * math.sin(k), (34 - 10 * h, 18, 32 - 9 * h), CAKE, "some crumbs", 446, 1130)
        if k % 2 == 0:
            b = q + P(62, 52, -62)
            f = W.unit(P(-0.6, -0.3, 0.6))
            s = np.cross(UP, f)
            for u2 in W.fibonacci(18):
                fill(w, b + f * u2[0] * 36 + UP * u2[1] * 24 + s * u2[2] * 24, f * u2[0] / 36 + UP * u2[1] / 24 + s * u2[2] / 24, f, (18, 10, 20), SUGAR if u2[1] > -0.3 else W.BLUE, "some birds", 446, 1130)
            fill(w, b - f * 52 + UP * 12, UP, f, (20, 9, 40), SUGAR, "some birds", 446, 1130)
            fill(w, b + f * 44 - UP * 6, UP, f, (9, 9, 18), CAKE, "some birds", 446, 1130)
    for k in range(9):                                                       # and they have been in the wood for three days
        g = 0.05 + 0.36 * k
        r = 880 + 60 * (k % 2)
        b = P(r * math.cos(g), -570, r * math.sin(g))
        H = 5 + k % 3
        for m in range(4):
            fill(w, b + UP * (24 + 44 * m), P(b[0], 0, b[2]), UP, (40, 40, 41), W.BLUE, "the wood", 446, 1130)
        for m in range(H):
            rr = 150 - 135 * m / H
            n = max(5, round(math.tau * rr / 58))
            for i in range(n):
                a = math.tau * (i + 0.5 * (m % 2)) / n
                o = P(math.cos(a), 0, math.sin(a))
                fill(w, b + UP * (210 + 78 * m) + o * rr, o + UP * 0.6, UP - o * 0.6, (math.tau * rr / n * 0.92, 13, 82), WOOD, "the wood", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "some crumbs", "two of them", "a lady in the house", "limb", "some sweets",  "some birds", "a cage", "the windows are sugar", "a chimney", "a house made of cake", "the roof is cake", "the wood")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "them": eye([-420, -160, -1080], [-440, -240, -560], 92),
    "door": eye([200, -260, -1140], [40, -380, -560], 90),
    "side": eye([-1060, 360, -300], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Candles", "membrane": "Teacupstorm", "cytoplasm": ("Gingerbread", "even"), "sky": "Redwoods"}
FLORA = [
    {"species": "Lemon", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Artichoke", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Time", 4), ("Raccoon", "Mass", 2), ("Musca", "Charge", 4), ("Cockroach", "Time", 4), ("Fox", "Time", 2))]
HIVES = []
