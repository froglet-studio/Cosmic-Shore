"""It is a king and he has got three people playing, and his feet are up.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hecalledforhisbowl"
SEED = 3054
NAME = "He Was a Merry Old Soul on a Tuesday"
DESCRIPTION = "It is a king, and he is as wide as his chair. And he has got his feet on a dog. And he has called for his pipe, and he has called for his bowl, and he has called for his fiddlers, and there are three. And they are going at it! They have got their elbows out. And one of them is on the table. And he is laughing, and all of his chins are laughing, and his crown is on his ear. And they say that he was a real one. There is a town with his name, and there is a hole in the ground there, and they say, that is his kitchen. And it is not! It was a Roman quarry. And there is a pipe, but it might be the sort that you blow, and there is a bowl, but it might be a drum. So perhaps he did not have anything to smoke or to drink, and it was just all music. I like that one better. And I said to my nan, was he always merry? And she said, he was a king, love. They only sing about the one day. And there is a bit that everybody does, where you have to do all of the noises, and somebody adds one on. So there are the fiddlers, tweedle dee, and then there are the harpers, and then there are the drummers. And you go right back to the beginning every time. And by the end you have got no breath at all, and that is when you are a merry old soul."
SUBJECT = "Old King Cole with pipe, bowl and fiddlers three, cumulative song, Colchester legend, throne and hall"
ORIGIN = {
    "maker": "a town with a hole in the ground, and they say that it is his kitchen",
    "today": "it is Tuesday, and he is merry",
    "needs": "the harpers, and then the drummers",
}
CHAIR, KING, MUSIC = W.TEAMS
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


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    for k, q in enumerate(W.fibonacci(560)):                                 # it is a king, and he is as wide as his chair
        if q[2] < -0.30 and np.hypot(q[0], q[1] + 0.05) < 0.80:
            continue
        o = q * P(545, 465, 500)
        n = W.unit(q / P(545, 465, 500))
        fur = q[2] < -0.30 and np.hypot(q[0], q[1] + 0.05) < 0.93
        fill(w, o, n, W.tangent_pair(n)[0], (62, 26 if fur else 18, 62), W.BLUE if fur or k % 17 == 0 else KING, "the king", 424, 1172)
    hd = P(20, 560, -190)
    for q in W.fibonacci(230):
        fill(w, hd + q * P(214, 200, 200), q, W.tangent_pair(q)[0], (48, 17, 48), W.BLUE if q[2] < -0.3 and q[1] < 0.35 and q[1] > -0.75 else KING, "his face", 424, 1172)
    for m in range(3):                                                       # and all of his chins are laughing
        for i in range(13):
            g = math.pi * (0.12 + 0.76 * i / 12)
            r = 128 + 34 * m
            fill(w, hd + P(r * math.cos(g), -60 - 44 * m - 46 * math.sin(g), -176 - 6 * m), P(math.cos(g) * 0.4, -0.4, -1), P(-math.sin(g), -math.cos(g), 0), (40, 24, r * math.pi * 0.76 / 13 * 0.9), KING if m % 2 else W.BLUE, "his chins", 424, 1172)
    for e in (-1, 1):
        for i in range(5):
            g = math.pi * (0.15 + 0.7 * i / 4)
            fill(w, hd + P(82 * e + 40 * math.cos(g), 40 + 34 * math.sin(g), -200), Z, P(-math.sin(g), math.cos(g), 0), (17, 22, 27), CHAIR, "his face", 424, 1172)
    for q in W.fibonacci(22):
        fill(w, hd + P(0, -6, -218) + q * 36, q, W.tangent_pair(q)[0], (27, 12, 27), KING, "his face", 424, 1172)
    for i in range(9):
        g = math.pi * (1.15 + 0.7 * i / 8)
        fill(w, hd + P(96 * math.cos(g), -44 + 62 * math.sin(g), -196), Z, P(-math.sin(g), math.cos(g), 0), (24, 22, 25), CHAIR, "his face", 424, 1172)
    K = W.unit(P(0.42, 0.90, 0))                                             # and his crown is on his ear
    x, y = W.tangent_pair(K)
    for i in range(24):
        g = math.tau * i / 24
        o = x * math.cos(g) + y * math.sin(g)
        for m in range(2 + 2 * (i % 3 == 0) + (i % 3 == 0)):
            fill(w, hd + K * (150 + 36 * m) + o * 166, o, K, (41 if m < 2 else 41 - 10 * (m - 1), 20, 34), W.BLUE if m == 0 or m == 4 else MUSIC, "his crown", 424, 1172)
    for e in (-1, 1):
        sh = P(400 * e, 400, -120)                                           # and he has called for his pipe, and he has called for his bowl
        ha = P(-560, 330, -620) if e < 0 else P(590, 160, -610)
        tube(w, [sh, P(700 * e, 220, -330), ha], [140, 118, 74], KING, "his arms", 15, 46, lambda u, g: W.BLUE if 1.55 < u < 1.8 else KING)
        for q in W.fibonacci(40):
            fill(w, ha + q * 72, q, W.tangent_pair(q)[0], (36, 14, 36), KING, "his arms", 424, 1172)
        hip, kn, ft = P(270 * e, -420, -180), P(330 * e, -480, -560), P(300 * e, -800, -640)
        tube(w, [hip, kn, ft], [150, 118, 76], KING, "his legs", 15, 46, lambda u, g: W.BLUE if 1.0 < u < 1.2 else KING)
        for i in range(5):
            for j in (-1, 0, 1):
                fill(w, ft + P(38 * j, -50 + 9 * (i == 4), 30 - 40 * i), UP, Z, (36, 46 - 5 * i, 37), W.BLUE if i == 4 else MUSIC, "his feet", 424, 1172)
    p0 = P(-560, 420, -650)
    pd = W.unit(P(0.86, 0.36, 0.30))
    for i in range(14):
        fill(w, p0 + pd * 30 * i, Z, pd, (17, 17, 28), W.BLUE, "his pipe", 424, 1172)
    for m in range(3):
        ring(w, p0 + UP * (10 + 32 * m) - pd * 34, UP, 42 + 5 * m, 9, (14, 30), CHAIR, "his pipe")
    for k in range(12):
        q = p0 - pd * 34 + UP * (130 + 46 * k) + X * 40 * math.sin(k * 0.8)
        fill(w, q, Z, UP + X * 0.6 * math.cos(k * 0.8), (24 + 4 * k, 13, 38), W.BLUE, "smoke", 424, 1172)
    bo = P(590, 260, -640)
    for m in range(4):
        r = (46, 84, 108, 118)[m]
        n = round(math.tau * r / 38)
        for i in range(n):
            g = math.tau * i / n
            o = P(math.cos(g), 0, math.sin(g))
            fill(w, bo + UP * 30 * m + o * r, o - UP * (1.1 - 0.35 * m), UP + o * (1.1 - 0.35 * m), (math.tau * r / n * 0.9, 14, 37), W.BLUE if m == 3 else CHAIR, "his bowl", 424, 1172)
    for i in range(-6, 7):                                                   # that is his chair
        for j in range(26):
            y0 = -800 + 62 * j
            top = 760 + 170 * math.cos(i / 6 * math.pi / 2)
            if y0 > top:
                continue
            q = P(100 * i, y0, 560)
            for h in (-25, 25):
                fill(w, q + X * h, Z, UP, (47, 24, 58), W.BLUE if abs(i) == 6 or y0 > top - 62 else CHAIR, "his chair", 424, 1172)
    for e in (-1, 1):
        for i in range(17):
            z = 520 - 60 * i
            for m in range(2):
                fill(w, P(e * 720, -230 - 58 * m, z), X, Z, (54, 60, 56), W.BLUE if i == 16 else CHAIR, "his chair", 424, 1172)
        for j in range(9):
            for z in (-420, 480):
                fill(w, P(e * 720, -345 - 55 * j, z), X, UP, (54, 54, 51), CHAIR, "his chair", 424, 1172)
    beast(w, P(20, -905, -560), UP, X * -1, CHAIR, 1.25, legs=30, neck=(10, 14), ears=46, nose=40, tail=((-30, -6), (-60, -10)), part="a dog", head_turn=0.9)            # and he has got his feet on a dog
    for k, (px, pz, ku) in enumerate(((-700, -400, 0), (710, -390, 0), (500, -700, 0))):         # and he has called for his fiddlers, and there are three
        c = P(px, -700 if k < 2 else -720, pz)
        f = W.unit(P(-px, 0, -pz - 500))
        man(w, c, UP, f, MUSIC, 1.55, ((0.55, 0.85), (0.95, 0.55)), 0.45, hat=True, part="fiddlers")
        s = np.cross(UP, f)
        fa = W.unit(f * 0.75 + s * 0.55 + UP * 0.15)
        fc = c + UP * 225 + f * 44 + s * 40
        fb = W.unit(np.cross(fa, UP))
        for i in range(11):
            hw = (28, 38, 38, 28, 30, 34, 26, 9, 9, 9, 9)[i]
            fill(w, fc + fa * (19 * i - 30), UP, fa, (hw * 2, 22, 17), CHAIR if i < 7 else W.BLUE, "a fiddle", 424, 1172)
        for i in range(9):
            fill(w, fc + fa * 60 + UP * 24 + fb * (26 * i - 104), UP, fb, (9, 9, 24), W.BLUE, "a fiddle", 424, 1172)
    for i in range(-15, 16):
        for j in range(-15, 16):
            X0, Z0 = 57 * i, 57 * j
            if math.hypot(X0, Z0) > 800:
                continue
            fill(w, P(X0, -835, Z0), UP, X, (54, 10, 54), MUSIC if (i // 2 + j // 2) % 2 else W.BLUE, "the hall", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his crown", "his chins", "his face", "his pipe", "his bowl", "his feet", "a dog", "a fiddle", "fiddlers", "limb", "his arms", "his legs", "the king", "smoke", "his chair", "the hall")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, 0, 0], 124),
    "face": eye([-360, 700, -960], [20, 620, 0], 88),
    "fiddlers": eye([200, -560, -1040], [200, -560, -400], 104),
    "side": eye([-1080, 260, -380], [0, 0, 0], 110),
}
PARTS = {"nucleus": "Feast", "membrane": "Suits", "cytoplasm": ("Allfools", "even"), "sky": "Bounceandagain"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Theraphosa", "Mass", 4), ("Cacatua", "Space", 4), ("Centrocercus", "Time", 4), ("Agapornis", "Charge", 4), ("Velociraptor", "Space", 2))]
HIVES = []
