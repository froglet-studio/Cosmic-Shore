"""It came up out of the river with the answer on its back.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "fifteenwhicheverway"
SEED = 2952
NAME = "It Is Fifteen Whichever Way You Go"
DESCRIPTION = "The river kept on coming up, and it was in everybody's kitchen, and they gave it a present every time and it did not make any difference. And then a turtle walked out. And on its back there were some dots, in nine squares, one dot, and two dots, up to nine. And a boy counted them. He went along the top and it was fifteen. And he went along the middle and it was fifteen. He went down, and he went from corner to corner. It was always fifteen. So that was how many presents it had wanted. And it went down again. There is only one way to do it with nine squares. You can turn it over, but it is the same one. The turtle did not wait."
SUBJECT = "The Lo Shu magic square, three by three with every row, column and diagonal summing to fifteen, found as dots on the shell of a turtle from the flooding river Luo in the legend of Yu the Great"
ORIGIN = {
    "maker": "nobody, it was always there, and then it walked out of a river",
    "today": "the water is still coming up, and he has turned round so that you can count",
    "needs": "a boy who is good at adding up",
}
SHELL, RIVER, DOTS = W.TEAMS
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

SQUARE = ((4, 9, 2), (3, 5, 7), (8, 1, 6))                                   # as it was. The top row is the one by his head
PATTERN = {1: ((0, 0),), 2: ((-1, 0), (1, 0)), 3: ((-1, 1), (0, 0), (1, -1)), 4: ((-1, 1), (1, 1), (-1, -1), (1, -1)),
           5: ((-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)), 6: ((-1, 1), (0, 1), (1, 1), (-1, -1), (0, -1), (1, -1)),
           7: ((-1, 1), (0, 1), (1, 1), (0, 0), (-1, -1), (0, -1), (1, -1)),
           8: ((-1, 1), (0, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (0, -1), (1, -1)),
           9: ((-1, 1), (0, 1), (1, 1), (-1, 0), (0, 0), (1, 0), (-1, -1), (0, -1), (1, -1))}


def back(a, b, r):
    """A place on his back. a goes across and b goes up, and each square is one. Gives the place, the way out, and across."""
    x, y = 372.0 * a, 372.0 * b
    d = W.unit(np.array([0.0009 * x, 0.0009 * y, -1.0]))
    return np.array([x, y, 0.00045 * (x * x + y * y) - 620.0]) + d * (r - 520), d, W.unit(np.cross(d, UP)) * -1.0


def build(w):
    for i in range(3):
        for j in range(3):
            a0, b0 = i - 1.0, 1.0 - j
            n = SQUARE[j][i]
            for x in range(-2, 3):                                           # one square of him, and it is higher in the middle
                for y in range(-2, 3):
                    e = max(abs(x), abs(y))
                    p, d, s = back(a0 + 0.182 * x, b0 + 0.182 * y, 520 - 16 * e)
                    u = np.cross(d, s)
                    fill(w, p, d + (s * np.sign(x) * (1 if s[0] > 0 else -1) + u * np.sign(y) * (1 if u[1] > 0 else -1)) * 0.17 * (e == 2), s, (64, 17, 60), SHELL if e < 2 or n % 2 or abs(x) != abs(y) else W.BLUE, "shell", 440)
            for (x, y) in PATTERN[n]:
                p, d, s = back(a0 + 0.27 * x, b0 + 0.27 * y, 560.0)
                u = np.cross(d, s)
                for k in range(8):
                    g = math.tau * k / 8
                    o = s * math.cos(g) + u * math.sin(g)
                    fill(w, p + o * 27, d + o * 0.4, o, (22, 20, 30), DOTS, "dot", 440)
                fill(w, p + d * 9, d, s, (27, 20, 27), DOTS, "dot", 440)
    for i in range(44):                                                      # the edge of him
        g = math.tau * i / 44
        k = 1.72 / max(abs(math.cos(g)), abs(math.sin(g))) ** 0.55
        p, d, s = back(k * math.cos(g), k * math.sin(g), 560.0)
        q, _, _ = back(k * math.cos(g + 0.05), k * math.sin(g + 0.05), 560.0)
        for m in range(2):
            fill(w, p + Z * 62 * m, d + Z * -0.4 * m, q - p, (58, 22, 88), RIVER if i % 2 else W.BLUE, "rim", 440)
    tube(w, [(0, 640, -300), (0, 770, -340), (10, 870, -390)], (118, 100, 104), SHELL, "neck", 14, 50.0)
    h = np.array([20.0, 900, -440])                                          # he has turned round to see how you are getting on
    for q in W.fibonacci(130):
        fill(w, h + q * np.array([112, 88, 132.0]), q, W.tangent_pair(q)[0], (34, 17, 34), SHELL if abs(q[0]) < 0.75 or q[1] < 0 else W.BLUE, "head", 455, 1160)
    for e in (-1, 1):
        for k in range(6):
            g = math.tau * k / 6
            fill(w, h + np.array([e * 100.0, 26 + 17 * math.sin(g), -58 + 17 * math.cos(g)]), X * e - Z * 0.4, np.array([0, math.cos(g), -math.sin(g)]), (16, 20, 20), DOTS, "eye", 455, 1160)
        for f in range(-3, 4):
            fill(w, h + np.array([13.0 * f, -36 - 3 * abs(f), -131 + 3 * abs(f)]), -Z, X, (9, 12, 13), W.BLUE, "smile", 455, 1165)
        for up in (0, 1):                                                    # flippers
            a = np.array([e * 620.0, 400.0 if up else -440.0, -230.0])
            d = W.unit(np.array([e * 0.86, 0.42 if up else -0.52, -0.22 if up else 0.15]))
            t = W.unit(np.cross(Z, d))
            n = np.cross(d, t)
            long = 9 if up else 6
            for i in range(long):
                half = (118 if up else 96) * math.sin(math.pi * (0.22 + 0.74 * i / (long - 1))) ** 0.8
                m = max(1, round(2 * half / 48))
                for j in range(m):
                    c = a + d * 52 * i + t * (half * (2 * (j + 0.5) / m - 1)) - UP * (0.9 * i * i if up else 0)
                    fill(w, c, n + 0.2 * t * (j - (m - 1) / 2), d, (2 * half / m * 0.88, 26, 47), SHELL if (i + j) % 4 else W.BLUE, "flipper", 455, 1150)
    T.limb(w, [np.array([0.0, -650, -330]), np.array([20.0, -760, -320]), np.array([60.0, -850, -290])], 40, SHELL, 44, lambda t: 1.2 - 0.85 * t)
    for k in range(13):                                                      # the river, and it goes all round him
        x0 = -960 + 160.0 * k
        for i in range(38):
            t = -1 + 2 * (i + 0.5) / 38
            y = 1000 * t
            x = x0 + 74 * math.sin(3.1 * t + 0.6 * k) + 40 * math.sin(8 * t + k)
            z2 = 1080.0 ** 2 - x * x - y * y
            if z2 < 90 ** 2:
                continue
            z = math.sqrt(z2) * 0.94
            q = np.array([(74 * 3.1 * math.cos(3.1 * t + 0.6 * k) + 320 * math.cos(8 * t + k)) / 1000.0, 1.0, -y / max(200.0, z)])
            for m in range(2):
                fill(w, np.array([x + 58 * m, y, z - 24 * m]), np.array([0.5 * math.cos(8 * t + k), 0, -1.0]), q, (54, 9, 56), RIVER if m or i % 5 else W.BLUE, "river", 480, 1150)
    for k, (x, y, z, s) in enumerate(((-760, -560, -420, 1.0), (700, -640, -430, 1.1), (900, -380, 160, 0.9), (-930, -260, 120, 0.9))):   # everybody's kitchen
        c = np.array([float(x), float(y), float(z)])
        for i in range(-2, 3):
            for e in (-1, 1):
                fill(w, c + np.array([44.0 * i, 58, 46.0 * e]) * s, Z * e + UP * 1.1, X, (76 * s, 14, 41 * s), DOTS, "roof")
                fill(w, c + np.array([44.0 * i, 0, 62.0 * e]) * s, Z * e, UP, (40 * s, 12, 58 * s), W.BLUE if i == 0 else DOTS, "house")
    c = np.array([-250.0, -810.0, -690.0])                                       # and him, on the bank, counting
    for i in range(-5, 6):
        for j in range(-2, 3):
            fill(w, c + np.array([56.0 * i, -8 * abs(i), 52.0 * j]), UP + X * 0.12 * i, X, (48, 16, 52), DOTS if (i + j) % 4 else SHELL, "bank")
    man(w, c + UP * 14, UP, Z, RIVER, 1.0, ((0.7, 1.0), (0.2, 0.0)), part="boy")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "dot", "eye", "smile", "head", "neck", "boy", "shell", "rim", "flipper", "limb", "roof", "house", "bank", "river")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1172], [0, 60, 0], 114),
    "count": eye([260, 60, -960], [-60, 40, 0], 100),
    "boy": eye([-240, -560, -1010], [60, -200, -300], 96),
    "head": eye([420, 760, -900], [0, 760, -260], 88),
}
PARTS = {"nucleus": "Paddlefaster", "membrane": "Lilypads", "cytoplasm": ("Minnow", "even"), "sky": "Anglers"}
FLORA = [
    {"species": "WaterHyacinth", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
    {"species": "Lotus", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Crane", "Space", 3), ("Glasscud", "Time", 3), ("Beetle", "Time", 3), ("Swallow", "Time", 3))]
HIVES = []
