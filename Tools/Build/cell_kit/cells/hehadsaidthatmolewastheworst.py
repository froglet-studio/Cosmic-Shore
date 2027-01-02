"""It is a dinner and you should ask him what it is.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadsaidthatmolewastheworst"
SEED = 3459
NAME = "They Passed It Round in a Box and It Did Not Come Back"
DESCRIPTION = "He wanted to eat one of everything. He had got a big house, next to the cathedral, and it was full of animals, and there was a bear, and the bear had a hat and it came to parties. And you went to his house for your tea, and you had mice on toast. And you had crocodile, and that was all right. And hedgehog. And he said that mole was the worst thing that he had ever had. And then he had some bluebottles. And there were owls, and there was a hyena under the sofa, and it was eating something, and you could hear it. And there were bones on all of the chairs. And he was very clever, he found the first dinosaur, before there was even a word for it. And he went to somebody's house for dinner, a lord. And after the pudding they got out a silver box, and they passed it round. And it was a little brown thing, like a walnut. And it had come out of a tomb, and it was a king's. It was the King of France's heart. And everybody had a look and passed it on. And it got to him. And he said, I have eaten some funny things, but I have never had one of those. And nobody was quick enough."
SUBJECT = "William Buckland, geologist and Dean of Westminster, who tried to eat his way through the animal kingdom and is said to have swallowed the preserved heart of Louis XIV at Nuneham: the bear Tiglath Pileser, Megalosaurus."
ORIGIN = {
    "maker": "a king, and he had finished with it",
    "today": "it has got as far as him",
    "needs": "somebody to count the spoons after",
}
BOX, HIM, BEAR = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None, th=16):
    """A thick thing with a bend in it. bands says what colour it is, by how far along and which plate round."""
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, th, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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

    def ball(c, R, dom, part, s=42, th=13, col=None, keep=None):
        R = np.array(R if hasattr(R, "__len__") else (R, R, R), float)
        for q in W.fibonacci(max(8, int(12.6 * (R.mean() / s) ** 2))):
            if keep is None or keep(q):
                fill(w, c + q * R, q / R, W.tangent_pair(W.unit(q / R))[0], (s * 0.94, th, s * 0.94), col(q) if col else dom, part, 446, 1130)

    def rod(a, b, size, dom, part, step=44, band=0):
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        d = (b - a) / L
        k = max(1, round(L / step))
        n = Z if abs(d[2]) < 0.8 else UP
        for i in range(k):
            fill(w, a + d * L * (i + 0.5) / k, n, d, (size, size, L / k * 0.92), W.BLUE if band and i % band == band - 1 else dom, part, 446, 1130)

    def disc(c, n, R, dom, part, s=46, th=11, col=None):
        n = W.unit(np.array(n, float))
        a, b = W.tangent_pair(n)
        m = max(1, round(R / s))
        for h in range(m + 1):
            rr = R * h / m
            k = max(1, round(math.tau * rr / s))
            for i in range(k):
                v = a * math.cos(math.tau * i / k) + b * math.sin(math.tau * i / k)
                fill(w, c + v * rr, n, np.cross(n, v) if h else a, (s * 0.92, th, math.tau * rr / k * 0.92 if h else s), col(h / m) if col else dom, part, 446, 1130)
    def rows(c, R, s, th, part, col, keep=lambda q: True, ax=UP, sx=X):         # a ball or an egg, laid in rows like bricks
        R = np.array(R, float); sz = np.cross(sx, ax); n = max(4, round(math.pi * R.mean() / s))
        for m in range(n):
            ph = math.pi * (m + 0.5) / n; k = max(4, round(math.tau * R.mean() * math.sin(ph) / s))
            for i in range(k):
                a = math.tau * (i + 0.5 * (m % 2)) / k; l = np.array([math.sin(ph) * math.sin(a), math.cos(ph), -math.sin(ph) * math.cos(a)])
                if not keep(l): continue
                g = lambda v: sx * v[0] + ax * v[1] + sz * v[2]
                e = np.array([math.cos(ph) * math.sin(a), -math.sin(ph), -math.cos(ph) * math.cos(a)]) * R; fill(w, c + g(l * R), W.unit(g(l / R)), W.unit(g(e)), (math.tau * R.mean() * math.sin(ph) / k * 0.95, th, math.pi * np.linalg.norm(e) / n * 0.96), col(l, m, i), part, 446, 1130)
    H_ = [(x, z, n) for n, (ax_, g) in enumerate((("x", 1), ("x", -1), ("z", 1), ("z", -1))) for x, z in [((580 * g), 0) if ax_ == "x" else (0, 500 * g)]]      # and they got out a silver box
    for h in range(8):
        y = -500 + 74 * h
        for x in range(-7, 8):
            for g in (-1, 1):
                p = P(x * 80, y, g * 510)
                if g < 0 and y > -330: continue
                fill(w, p, P(0, 0, g), X, (68, 18, 74), W.BLUE if h == (2 if g < 0 else 7) or (x + h) % 5 == 0 else HIM if (x - h) % 5 == 0 else BOX, "they got out a silver box", 446, 1130) if np.linalg.norm(p) > 455 else None
        for z in range(-6, 7):
            for g in (-1, 1):
                if y > -330 + 0.42 * (z * 80 + 480): continue
                p = P(g * 606, y, z * 80); fill(w, p, P(g, 0, 0), Z, (68, 18, 74), W.BLUE if (z + h) % 5 == 0 else HIM if (z - h) % 5 == 0 else BOX, "they got out a silver box", 446, 1130) if np.linalg.norm(p) > 455 else None
    for x in range(-7, 8):
        for z in range(-6, 7): fill(w, P(x * 80, -546, z * 80), UP, X, (74, 20, 74), HIM if (x + z) % 2 else W.BLUE if x % 3 == 0 else BOX, "they got out a silver box", 446, 1130)
    for x in range(-7, 8):                                                     # the lid
        for m in range(8):
            a = math.pi * m / 7.0; p = P(x * 80, 130 + 95 * m, 560 + 170 * math.sin(a)); e = abs(x) == 7 or m in (0, 7)
            fill(w, p, W.unit(P(0, -0.6 * math.cos(a), 1)), X, (90, 20, 74), W.BLUE if e else HIM if (abs(x) + abs(m - 4)) % 4 == 0 else BOX, "it had come out of a tomb", 446, 1130) if 455 < np.linalg.norm(p) < 1090 else None
    for x, y in ((0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (-1, 2), (1, 2), (-2, 3), (2, 3), (-3, 3.4), (3, 3.4), (-3, 2.5), (3, 2.5), (-1, 0), (1, 0), (-1, -1), (1, -1)): fill(w, P(x * 44, 520 + y * 60, 470), -Z, UP, (38, 18, 54), BEAR if y != 2 else W.BLUE, "it was a king's", 446, 1130)
    bk = P(800, -640, -260); f = W.unit(P(-1, 0, -0.45)); man(w, bk, UP, f, HIM, 3.5, ((1.7, 1.15), (1.5, 1.75)), 0.3, part="nobody was quick enough"); hh = bk + UP * 182 * 3.5
    tube(w, [hh + f * 74 + UP * -10, hh + f * 100 + UP * -14], [46, 46], W.BLUE, "nobody was quick enough", 11, 24); [ball(hh + f * 84 + UP * 40 + P(0, 0, 1) * 34 * g, 13, W.BLUE, "nobody was quick enough", 10, 10) for g in (-1, 1)]; [fill(w, hh + P(math.cos(q) * 82, 74 + 38 * r, math.sin(q) * 82), P(math.cos(q), 0, math.sin(q)), UP, (44, 12, 36), W.BLUE if r == 0 else BOX, "nobody was quick enough", 446, 1130) for r in range(4) for q in [math.tau * z / 11 for z in range(11)]]
    br = P(-790, -640, -260); g_ = W.unit(P(1, 0, -0.45)); man(w, br, UP, g_, BEAR, 3.4, ((1.0, 1.9), (1.5, 1.3)), 0.3, part="the bear had a hat"); bh = br + UP * 182 * 3.4; tube(w, [bh + g_ * 50 + UP * -8, bh + g_ * 140 + UP * -20], [46, 28], BEAR, "the bear had a hat", 9, 32, lambda t, k: W.BLUE if t > 0.7 else BEAR); [ball(bh + UP * 66 + W.unit(np.cross(UP, g_)) * 54 * g, 28, BEAR, "the bear had a hat", 15, 11) for g in (-1, 1)]; [fill(w, bh + UP * 112 + X * 62 * a + Z * 62 * b, UP, X, (58, 14, 58), W.BLUE if a == b else BOX, "the bear had a hat", 446, 1130) for a in (-1, 0, 1) for b in (-1, 0, 1)]; [fill(w, bh + UP * (96 - 34 * m) + P(-104, 0, -90), X, UP, (12, 12, 30), W.BLUE, "the bear had a hat", 446, 1130) for m in range(4)]
    for n in range(7):                                                        # mice on toast
        x = -480 + 160 * n; c = P(x, -800, -560 + 40 * abs(n - 3) * 0.8); disc(c, UP, 70, BOX if n % 2 else W.BLUE, "you had mice on toast", 30, 12); fill(w, c + UP * 24, UP, X, (70, 20, 70), HIM, "you had mice on toast", 446, 1130); ball(c + UP * 62, (22, 24, 38), BEAR, "you had mice on toast", 17, 11); [ball(c + UP * 88 + P(15 * g, 0, -26), 11, BEAR, "you had mice on toast", 10, 9) for g in (-1, 1)]; tube(w, [c + P(0, 56, 40), c + P(30, 58, 74), c + P(10, 66, 108)], [7, 6, 4], BEAR, "you had mice on toast", 4, 26)
    sf = P(0, -800, 560); [fill(w, sf + P(74 * x, 74 * y, 40 + 0 * y), Z, X, (68, 40, 70), W.BLUE if (x + y) % 4 == 0 else HIM, "a hyena under the sofa", 446, 1130) for x in range(-5, 6) for y in range(2, 4)]; [fill(w, sf + P(74 * x, 100, 74 * z + 90), UP, X, (68, 40, 70), W.BLUE if (x + z) % 4 == 0 else HIM, "a hyena under the sofa", 446, 1130) for x in range(-5, 6) for z in range(0, 3)]; beast(w, sf + P(0, -60, 190), UP, X, BEAR, 1.3, part="a hyena under the sofa")
    for x in range(-12, 13): [fill(w, P(x * 88, -965, z * 88), UP, X, (83, 14, 83), W.BLUE if (x + z * 2) % 5 == 0 else BEAR if (x + z) % 2 else BOX, "it was full of animals", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -965, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "nobody was quick enough", "the bear had a hat", "it was a king's", "you had mice on toast", "a hyena under the sofa")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "box": eye([0, 120, -1720], [0, -60, 0], 66),
    "buckland": eye([-240, 120, -1480], [420, -20, 0], 72),
    "sofa": eye([360, -260, 1660], [0, -360, 0], 68),
}
PARTS = {"nucleus": "Hearts", "membrane": "Skulls", "cytoplasm": ("Fork", "even"), "sky": "Cloister"}
FLORA = [
    {"species": "Hops", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Maize", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Charge", 4), ("Squirrel", "Space", 2), ("Cockroach", "Time", 3), ("Micromys", "Mass", 4), ("Musca", "Charge", 4))]
HIVES = []
