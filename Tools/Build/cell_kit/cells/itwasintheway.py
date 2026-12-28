"""It is a mountain and he has got a bucket.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasintheway"
SEED = 3470
NAME = "He Said That It Was Only a Matter of Keeping On at It"
DESCRIPTION = "He was ninety. And there were two mountains outside of his front door, and he had to go all the way round them to get anywhere. And he was fed up with it. So he got everybody together and he said, let us move them. And his wife said, you could not even shift a little hill. And where are you going to put all the bits. And they said, in the sea. So they got started. And there was him and his son and his grandson, and there was a little boy from next door, he was only seven, and he came skipping along to help. And they had a hammer and some baskets. And it was so far to the sea that they only got back once, between the winter and the summer. And there was a man by the river who was supposed to be clever, and he laughed at him. He said, look at you, you could not pull a weed up. And the old man said, when I am dead there is my son. And he will have a son, and he will have one. And we get more and more, and the mountain does not get any bigger. So why would it not work. And the clever man did not know what to say. And somebody up there heard about it, and they were a bit worried that he meant it. So they sent two giants. And they picked them up, on their backs, and they went off with them in the night."
SUBJECT = "The Foolish Old Man Who Moved the Mountains, Yu Gong Yi Shan, from the Liezi: Taihang and Wangwu carried off by the sons of Kua'e, the Wise Old Man of the River Bend, a neighbour's child of seven."
ORIGIN = {
    "maker": "nobody, it was there when he was a boy",
    "today": "they have come for it in the night",
    "needs": "about another four hundred years",
}
MOUNTAIN, GIANTS, HIM = W.TEAMS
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
    def rad(y): return np.interp(y, [-420, -200, 0, 200, 400, 600, 760, 900], [880, 800, 700, 600, 500, 370, 230, 90])      # it was in the way
    def ok(p): return 456 < np.linalg.norm(p) < 1080 and not (p[2] < 0 and math.hypot(p[0], p[1]) < 452)
    for h in range(18):
        y = -410 + 74 * h; R = rad(y); k = max(6, round(math.tau * R / 80))
        for i in range(k):
            a = math.tau * (i + 0.5 * (h % 2)) / k; r = R * (1 + 0.075 * math.sin(5 * a + 1) + 0.05 * math.sin(9 * a + 0.6 * h)); p = P(math.cos(a) * r, y, math.sin(a) * r)
            if not ok(p): continue
            fill(w, p, P(math.cos(a), 0.7, math.sin(a)), UP, (76, 8, 80), W.BLUE if h > 13 or (h * 3 + i * 5) % 17 == 0 else HIM if (math.sin(5 * a + 1) < -0.8 and h < 11) else MOUNTAIN, "it was in the way", 446, 1130)
    for i in range(46): a = math.tau * i / 46; fill(w, P(math.cos(a) * 470, math.sin(a) * 464, -520 - 80 * max(0, -math.sin(a)) + 60 * max(0, math.sin(a))), P(0.3 * math.cos(a), 0.3 * math.sin(a), -1), P(-math.sin(a), math.cos(a), 0), (54, 40, 58 + 16 * (i % 2)), W.BLUE if i % 3 == 0 else GIANTS, "they had a hammer and some baskets", 446, 1130)
    for n in range(24): a = n * W.GOLDEN; y = -330 + 760 * ((n * 0.7549) % 1); r = rad(y) * 1.06; p = P(math.cos(a) * r, y, math.sin(a) * r); [fill(w, p + UP * (54 + 46 * m), UP, X, (86 - 26 * m, 26, 86 - 26 * m), W.BLUE if m == 2 else HIM, "somebody planted some trees on it", 446, 1130) for m in range(3)] if ok(p) and np.linalg.norm(p) < 960 else None
    for r in range(5): R = 470 + 88 * r; k = round(math.tau * R / 94); [fill(w, P(math.cos(a) * R, -470 - 20 * (r % 2), math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (80, 14, 88), W.BLUE if (i + r) % 4 == 0 else GIANTS if r % 2 else MOUNTAIN, "they picked it up", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)])]
    for g in (-1, 1):                                                         # so they sent two giants
        c = P(560 * g, -905, -260); f = W.unit(P(0.5 * g, 0, -1)); man(w, c, UP, f, GIANTS, 1.95, ((0.55, 2.35), (0.55, 2.35)), 0.7, part="they sent two giants"); [fill(w, c + P(math.cos(q) * 78, 150 - 44 * m, math.sin(q) * 78), P(math.cos(q), 0.3, math.sin(q)), UP, (50, 14, 42), W.BLUE if (i + m) % 3 == 0 else GIANTS, "they sent two giants", 446, 1130) for m in range(2) for i, q in enumerate([math.tau * z / 9 for z in range(9)])]
        c = P(480 * g, -905, 420); man(w, c, UP, W.unit(P(0.5 * g, 0, 1)), GIANTS, 1.95, ((0.55, 2.35), (0.55, 2.35)), 0.7, part="they sent two giants")
    om = P(-90, -900, -640); man(w, om, UP, W.unit(P(0.5, 0, -0.8)), HIM, 1.7, ((1.3, 1.3), (1.0, 1.2)), 0.4, part="he was ninety"); [fill(w, om + P(20, 270 - 40 * m, -62 - 8 * m), P(0.3, 0.2, -1), UP, (44 - 9 * m, 11, 38), W.BLUE, "he was ninety", 446, 1130) for m in range(4)]; bc = om + P(110, 120, -100); [fill(w, bc + P(math.cos(q) * 40, 0, math.sin(q) * 40), P(math.cos(q), -0.2, math.sin(q)), UP, (30, 11, 66), W.BLUE if i % 4 == 0 else GIANTS, "he has got a bucket", 446, 1130) for i, q in enumerate([math.tau * z / 8 for z in range(8)])]; ball(bc + UP * 44, (38, 26, 38), MOUNTAIN, "he has got a bucket", 22, 11)
    ch = P(150, -870, -640); man(w, ch, UP, W.unit(P(-0.7, 0, -0.6)), HIM, 1.05, ((0.8, 2.3), (0.9, 2.2)), 1.0, hat=GIANTS, part="he came skipping along to help")
    for n in range(3): c = P(300 + 130 * n, -905, -600 + 60 * n); man(w, c, UP, W.unit(P(1, 0, -0.1)), HIM, 1.3, ((0.7, 1.9), (0.7, 1.9)), 0.8, part="the baskets") if n < 2 else None; ball(c + UP * 262, (60, 40, 60), MOUNTAIN, "the baskets", 30, 12, lambda q: W.BLUE if q[1] < -0.2 else MOUNTAIN) if n < 2 else None
    wm = P(-400, -900, -560); man(w, wm, UP, W.unit(P(0.9, 0, -0.4)), GIANTS, 1.5, ((1.4, 1.4), (0.7, 0.8)), 0.2, hat=W.BLUE, part="a man by the river who was supposed to be clever"); [fill(w, P(-520 + 50 * math.sin(m * 0.8), -930, -640 + 74 * m), UP, Z, (74, 12, 70), W.BLUE if m % 3 else HIM, "a man by the river who was supposed to be clever", 446, 1130) for m in range(10) if np.linalg.norm(P(-520, -930, -640 + 74 * m)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they sent two giants", "he was ninety", "he has got a bucket", "he came skipping along to help", "the baskets", "a man by the river who was supposed to be clever", "somebody planted some trees on it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "mountain": eye([0, 120, -1880], [0, 0, 0], 66),
    "old man": eye([-160, -640, -1600], [0, -600, 0], 60),
    "giants": eye([1200, -520, -1080], [160, -300, 0], 72),
}
PARTS = {"nucleus": "Orderinthecourt", "membrane": "Cranes", "cytoplasm": ("Bucket", "even"), "sky": "Moonrise"}
FLORA = [
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Stag", "Time", 2), ("Vulture", "Time", 2), ("Bison", "Mass", 2), ("SeaDragon", "Charge", 4), ("Kudu", "Space", 2))]
HIVES = []
