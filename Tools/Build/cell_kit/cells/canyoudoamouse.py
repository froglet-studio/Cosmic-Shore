"""It is a cat and he has got boots on and he is talking to a lion.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "canyoudoamouse"
SEED = 3063
NAME = "I Do Not Suppose You Could"
DESCRIPTION = "It is a cat, and he is standing up, and he has got a very good pair of boots on. And that is a lion, and it is roaring at him. Only it is not a lion, it is a giant, and he has got a castle, and he can turn into whatever he wants. And the cat has got his hat in his hand. And he says, that is marvellous. I was so frightened. I nearly fell off the roof, it was the boots. And he says, I heard that you could do small things as well. But I expect that is much harder. I expect that you can not do that. And you know what comes next! Everybody does. I shouted at him, do not do it. But he had to. Somebody had said that he could not. And now there is a very little mouse in the middle of the carpet, and he is ever so pleased with himself. And there is a cat. And that is how they got the castle. And the boy got it, really, the cat gave it to him. He was just a miller's boy, and his brothers had the mill and the donkey and he got the cat. And he nearly made some gloves out of him. And he said, give me a bag and some boots. He never told him why. And I asked why boots, and my mum said, because nobody listens to a cat, but if you have got the boots on, they think that you must be from somebody."
SUBJECT = "Puss in Boots and the ogre who turns into a lion and then a mouse, Perrault, castle, miller's son"
ORIGIN = {
    "maker": "a miller, who left him to the littlest one",
    "today": "he is saying that he does not suppose that he could",
    "needs": "a mouse, a very small one",
}
CASTLE, CAT, LION = W.TEAMS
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
    f = W.unit(P(0.10, 0.0, -1))
    for m in range(6):                                                       # and that is a lion, and it is roaring at him
        rr = 600 + 70 * m
        n = 26 + 2 * m
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            d = P(math.cos(g), math.sin(g), 0)
            L = 150
            q = d * rr * P(1.0, 0.94, 1) + Z * (-190 + 0.62 * (rr - 600) + 34 * math.sin(3 * g + m))
            if q[1] < -640:
                continue
            fill(w, q, P(0.55 * d[0], 0.55 * d[1], -1), d + P(-d[1], d[0], 0) * 0.35 * math.sin(2 * g + m) + Z * 0.5, (math.tau * rr / n * 0.72, 13, L), W.BLUE if (i + 2 * m) % 9 == 0 else LION, "his mane", 424, 1172)
    for m in range(3):                                                       # and all of his teeth
        rr = 432 + 8 * m
        n = 38
        for i in range(n):
            g = math.tau * i / n
            if m == 0 and i % 2 == 0:
                hh = 74 if i in (8, 12, 26, 30) else 42
                d = P(math.cos(g), math.sin(g), 0)
                fill(w, d * (450 - hh * 0.2) - Z * 175, Z, d, (30, 22, hh), W.BLUE, "his teeth", 424, 1172)
            d = P(math.cos(g), math.sin(g), 0)
            fill(w, d * (445 + 24 * m) - Z * (150 - 45 * m), d * -1 - Z, P(-d[1], d[0], 0), (44, 20, math.tau * 445 / n * 0.9), CAT, "his mouth", 424, 1172)
    for m in range(3):                                                       # and he has got all of that face
        rr = 500 + 48 * m
        n = round(math.tau * rr / 54)
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            d = P(math.cos(g), math.sin(g), 0)
            fill(w, d * rr - Z * (250 - 40 * m), d * 0.4 - Z, d, (math.tau * rr / n * 0.92, 14, 45), W.BLUE if (i + m) % 13 == 0 else CASTLE, "his face, all of it", 424, 1172)
    nb = P(0, 462, -360)
    for q in W.fibonacci(60):
        fill(w, nb + q * P(104, 62, 90), q, W.tangent_pair(q)[0], (42, 15, 42), CAT, "his nose", 424, 1172)
    for e in (-1, 1):
        ec = P(285 * e, 455, -350)
        for q in W.fibonacci(46):
            z = q[2] < -0.80 or abs(q[0]) < 0.24 and q[2] < 0
            fill(w, ec + q * P(122, 100, 84), q, W.tangent_pair(q)[0], (34, 14, 34), CAT if z else W.BLUE, "his eyes", 424, 1172)
        for i in range(6):
            fill(w, ec + P(e * (-105 + 42 * i), 86 + 15 * i, -60), P(0, 0.5, -1), P(e, 0.36, 0), (32, 30, 40), CASTLE, "his eyes", 424, 1172)
        for i in range(5):
            for j in range(3):
                fill(w, P(e * (540 + 38 * i * 0.6 + 34 * j), 640 + 48 * i - 10 * j, 20), P(0.3 * e, 0, -1), UP + X * 0.4 * e, (36 - 3 * i, 26, 46), LION if j else W.BLUE, "his ears", 424, 1172)
        for m in range(4):
            for i in range(9):
                fill(w, P(e * (150 + 40 * i), 372 - 26 * m + (1.5 - m) * 8 * i, -400 + 10 * i), Z, P(e, (m - 1.5) * -0.18, 0.2), (10, 10, 43), W.BLUE, "his whiskers", 424, 1172)
    c = P(-330, -790, -650)                                                  # it is a cat, and he is standing up
    u = W.unit(P(-0.06, 1, 0.08))
    fc = W.unit(P(0.62, 0.05, -0.62))
    s = np.cross(u, fc)
    K = 2.0
    for e in (-1, 1):                                                        # and he has got a very good pair of boots on
        ft = c + s * 54 * e
        for m in range(5):
            r = 38 + 7 * m
            for i in range(9):
                g = math.tau * i / 9
                v = s * math.cos(g) + fc * math.sin(g)
                fill(w, ft + u * (40 + 34 * m) + v * r, v, u, (math.tau * r / 9 * 0.93, 14, 32), W.BLUE if m == 4 else CASTLE, "his boots", 424, 1172)
        for i in range(4):
            fill(w, ft + u * (22 - 3 * i) + fc * (34 + 27 * i), u, fc, (66 - 11 * i, 42 - 8 * i, 26), CASTLE, "his boots", 424, 1172)
    bd = c + u * 330
    for q in W.fibonacci(110):
        o = s * q[0] * 98 + u * q[1] * 150 + fc * q[2] * 90
        fill(w, bd + o, s * q[0] / 98 + u * q[1] / 150 + fc * q[2] / 90, u, (36, 14, 38), W.BLUE if q[2] > 0.6 else CAT, "a cat", 424, 1172)
    hd = bd + u * 214
    for q in W.fibonacci(90):
        fill(w, hd + s * q[0] * 104 + u * q[1] * 88 + fc * q[2] * 94, s * q[0] + u * q[1] + fc * q[2], u, (37, 14, 37), CAT, "his face", 424, 1172)
    for e in (-1, 1):
        for i in range(3):
            fill(w, hd + u * (86 + 27 * i) + s * 62 * e, fc, u + s * 0.12 * e, (56 - 18 * i, 18, 26), CAT, "his face", 424, 1172)
        fill(w, hd + fc * 92 + s * 38 * e + u * 14, fc, u, (26, 16, 32), CASTLE, "his face", 424, 1172)
        fill(w, hd + fc * 102 + s * 38 * e + u * 14, fc, u, (8, 14, 28), W.BLUE, "his face", 424, 1172)
    fill(w, hd + fc * 104 - u * 14, fc, s, (14, 14, 20), LION, "his face", 424, 1172)
    tube(w, [bd + s * 90 + u * 80, bd + s * 180 + fc * 60 + u * 40, bd + s * 210 + fc * 170 + u * 70], [32, 28, 24], CAT, "his paw", 8, 32, None)
    tube(w, [bd - s * 90 + u * 80, bd - s * 170 + fc * 70 + u * 10, bd - s * 110 + fc * 150 - u * 30], [32, 28, 24], CAT, "his paw", 8, 32, None)
    tube(w, [bd - fc * 80 - u * 110, bd - fc * 190 - u * 60, bd - fc * 230 + u * 80, bd - fc * 180 + u * 190], [28, 27, 25, 20], CAT, "his tail", 8, 34, lambda v, g: W.BLUE if v > 2.4 else CAT)
    hc = bd + s * 210 + fc * 200 + u * 40                                    # and he has got his hat in his hand
    for m in range(5):
        r = 80 if m == 0 else 52 - 5 * m
        n = round(math.tau * r / 30)
        for i in range(n):
            g = math.tau * i / n
            v = s * math.cos(g) + u * math.sin(g)
            fill(w, hc + fc * (26 * m) + v * r, fc if m == 0 else v, v if m == 0 else fc, (math.tau * r / n * 0.92, 12, 46 if m == 0 else 25), W.BLUE if m == 1 else CASTLE, "his hat", 424, 1172)
    for i in range(7):
        fill(w, hc + v * 20 + u * (40 + 26 * i) - fc * (10 + 5 * i * i), fc, u - fc * 0.2 * i, (30 - 3 * i, 9, 27), LION, "his hat", 424, 1172)
    mc = P(330, -770, -700)                                                  # and now there is a very little mouse
    for q in W.fibonacci(26):
        fill(w, mc + q * P(46, 33, 33), q, W.tangent_pair(q)[0], (23, 10, 23), LION, "a very little mouse", 424, 1172)
    for e in (-1, 1):
        fill(w, mc + P(-26, 42, 22 * e), X * -1, UP, (32, 10, 34), W.BLUE, "a very little mouse", 424, 1172)
    for i in range(6):
        fill(w, mc + P(54 + 21 * i, -8 + 12 * math.sin(i), 0), UP, X, (8, 8, 19), W.BLUE, "a very little mouse", 424, 1172)
    for i in range(-15, 16):                                                 # in the middle of the carpet
        for j in range(-15, 5):
            x, z = 54 * i, 54 * j
            if math.hypot(x, z) > 830:
                continue
            d = max(abs(x) / 700, abs(z + 260) / 480)
            if d < 1:
                fill(w, P(x, -812, z), UP, X, (51, 13, 51), W.BLUE if 0.80 < d < 0.9 else (CAT if (abs(i) + abs(j + 5)) % 4 < 2 else LION), "the carpet", 424, 1172)
            else:
                fill(w, P(x, -824, z), UP, X, (51, 13, 51), CASTLE if (i + j) % 2 else W.BLUE, "the castle", 424, 1172)
    for e in (-1, 1):
        for zz in (-420, 60, 480):
            for j in range(23):
                for i in range(9):
                    g = math.tau * (i + 0.5 * (j % 2)) / 9
                    v = P(math.cos(g), 0, math.sin(g))
                    y = -800 + 56 * j
                    rr = 62 + (24 if j in (0, 22) else 0)
                    q = P(830 * e, y, zz) + v * rr
                    fill(w, q, v, UP, (math.tau * rr / 9 * 0.92, 15, 52), W.BLUE if j in (1, 21) else CASTLE, "the castle", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his boots", "his face", "a cat", "his paw", "his hat", "his tail", "a very little mouse", "his teeth", "his nose", "his eyes", "his whiskers", "his mouth", "his face, all of it", "his ears", "his mane", "the carpet", "the castle")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 0, -1168], [0, 0, 0], 124),
    "cat": eye([240, -420, -1090], [-280, -420, -560], 84),
    "mouse": eye([420, -560, -980], [320, -760, -690], 80),
    "lion": eye([620, 420, -900], [0, 160, 0], 104),
}
PARTS = {"nucleus": "Bootcaught", "membrane": "Suits", "cytoplasm": ("Mouse", "even"), "sky": "Notafool"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Sturgeon", "Time", 4), ("Lampris", "Mass", 4), ("PeacockSpider", "Space", 4), ("Pseudobiceros", "Charge", 4), ("Buceros", "Space", 4))]
HIVES = []
