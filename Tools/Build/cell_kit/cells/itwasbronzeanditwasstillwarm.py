"""It is a volcano and it has got a shoe out.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasbronzeanditwasstillwarm"
SEED = 3463
NAME = "There Was Only the One Shoe and It Had Come Back Up"
DESCRIPTION = "He knew everything. He knew what things were made of, and it was four things, and he said that what held them together was love. And he stopped the wind once, with some donkey skins. And he got a lady up who had been dead for a month. And he went about in a purple coat, with a gold belt on, and a wreath, and he had got bronze shoes. And wherever he went they all ran after him. And he said that he was not a man any more, he was a god, and he did not mind who knew. And they had a picnic, by the mountain, and it was very nice. And they all went to sleep under the trees. And in the morning they got up and he was not there. And they looked everywhere. And somebody said that they had heard a very loud voice in the night, and there had been a light. So they all thought, well, that is that then, he has gone up. And that is what he wanted them to think. He had gone up to the top on his own, in the dark, and he had jumped in. So that there would not be anything left. And it would have worked. And then the mountain coughed. And something came flying out, and it came down by the picnic things. And it was a shoe."
SUBJECT = "Empedocles of Acragas, who is said to have leapt into the crater of Etna to be taken for a god, and the volcano threw back one of his bronze sandals: four roots, Love and Strife, Diogenes Laertius, Matthew Arnold."
ORIGIN = {
    "maker": "nobody, it has always been like that",
    "today": "it has just had a cough",
    "needs": "somebody to find the other one",
}
MOUNTAIN, PEOPLE, FIRE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    def rad(y): return 505 + 0.62 * max(0, 430 - y) ** 0.93                    # he had gone up to the top on his own
    for h in range(16):
        y = -740 + 78 * h; R = rad(y); k = round(math.tau * R / 82)
        for i in range(k):
            a = math.tau * (i + 0.5 * (h % 2)) / k; r = R + 34 * math.sin(6 * a + 0.5 * math.sin(h)) + 14 * math.sin(11 * a + h); p = P(math.cos(a) * r, y, math.sin(a) * r)
            if p[2] < 0 and math.hypot(p[0], p[1] - 10) < 455 or not 455 < np.linalg.norm(p) < 1090: continue
            hot = math.sin(6 * a + 0.5 * math.sin(h)) < -0.7 and y > -620; fill(w, p, P(math.cos(a), 0.6, math.sin(a)), UP, (78, 12, 84), FIRE if hot else W.BLUE if h >= 14 or (i * 5 + h * 3) % 19 == 0 else PEOPLE if h < 7 and (i + h) % 3 == 0 else MOUNTAIN, "he had gone up to the top on his own", 446, 1130)
    for i in range(46): a = math.tau * i / 46; fill(w, P(math.cos(a) * 474, 10 + math.sin(a) * 470, -500 - 70 * max(0, -math.sin(a))), P(0.3 * math.cos(a), 0.3 * math.sin(a), -1), P(-math.sin(a), math.cos(a), 0), (58, 40, 60 + 14 * (i % 2)), FIRE if i % 3 else W.BLUE, "he had gone up to the top on his own", 446, 1130)
    for i in range(34): a = math.tau * i / 34; fill(w, P(math.cos(a) * 490, 500 + 16 * (i % 3), math.sin(a) * 490), P(math.cos(a), 0.4, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (60, 44, 84), FIRE if i % 2 else MOUNTAIN, "the mountain coughed", 446, 1130)
    for n in range(18):                                                       # and then the mountain coughed
        a = n * W.GOLDEN; t_ = 0.35 + 0.65 * ((n * 0.7549) % 1); pts = [P(math.cos(a) * (60 + 380 * t_ * u), 480 + 420 * (1.7 * u - 1.05 * u * u) * (1.1 - 0.4 * t_), math.sin(a) * (60 + 380 * t_ * u)) for u in (0.1, 0.4, 0.7, 1.0)]; tube(w, pts, [22, 17, 13, 9], FIRE, "the mountain coughed", 5, 44, lambda t, k, n=n: W.BLUE if (k + n) % 5 == 0 else FIRE); ball(pts[-1], 24 + 14 * (n % 3), MOUNTAIN if n % 3 else W.BLUE, "the mountain coughed", 22, 13)
    c = P(330, 700, -500); u = W.unit(P(0.95, 0.3, 0.05)); v = W.unit(P(-0.28, 0.9, -0.33)); s_ = np.cross(u, v)      # and it was a shoe
    for x in range(-4, 5):
        wd = (64, 70, 62, 54, 54, 64, 76, 70, 46)[x + 4]; [fill(w, c + u * 46 * x + s_ * wd * 0.52 * g, v, u, (wd, 28, 43), W.BLUE if abs(x) == 4 else FIRE, "and it was a shoe", 446, 1130) for g in (-1, 1)]
    for x, h_ in ((-150, 150), (20, 92), (100, 74)): [fill(w, c + u * (x + 26 * v_) + s_ * math.cos(q) * 74 + v * (18 + math.sin(q) * h_), s_ * math.cos(q) + v * math.sin(q), -s_ * math.sin(q) + v * math.cos(q), (22, 14, 44), PEOPLE if v_ else W.BLUE, "and it was a shoe", 446, 1130) for v_ in (0, 1) for i, q in enumerate([math.pi * z / 7 for z in range(8)])]
    for n in range(7):                                                        # and they had a picnic
        a = math.radians(-150 + 20 * n); p = P(math.cos(a) * 600, -845, math.sin(a) * 600); (man(w, p, UP, W.unit(P(-0.2, 0.2, 0.9)), PEOPLE if n % 3 else W.BLUE, 1.35, ((1.1, 1.8), (0.7, 0.8 + 0.9 * (n % 2))), 0.3, part="wherever he went they all ran after him") if n % 2 else sit(w, p + UP * 10, W.unit(P(0.3, 0, -1)), PEOPLE, 1.4, ((0.9, 1.2), (1.1, 0.8)), "wherever he went they all ran after him"))
    [fill(w, P(-140 + 56 * x, -905, -800 + 56 * z), UP, X, (52, 14, 52), W.BLUE if (x + z) % 2 else FIRE, "they had a picnic", 446, 1130) for x in range(6) for z in range(3)]; [ball(P(x, -872, z), r, d, "they had a picnic", 15, 11) for x, z, r, d in ((-90, -770, 24, PEOPLE), (0, -740, 30, MOUNTAIN), (80, -770, 22, FIRE))]
    for n in range(9): a = math.radians(10 + 20 * n); b = P(math.cos(a) * 900, -640, math.sin(a) * 640 + 60); rod(b - UP * 110, b, 24, MOUNTAIN, "they all went to sleep under the trees", 44, 0); ball(b + UP * 70, (70, 84, 70), PEOPLE, "they all went to sleep under the trees", 38, 13, lambda q: W.BLUE if q[1] > 0.75 else PEOPLE) if np.linalg.norm(b) < 1060 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and it was a shoe", "the mountain coughed", "they had a picnic", "wherever he went they all ran after him")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "mountain": eye([-120, 60, -1880], [0, 40, 0], 66),
    "shoe": eye([420, 980, -1420], [20, 420, 0], 74),
    "picnic": eye([-420, -560, -1660], [0, -360, 0], 70),
}
PARTS = {"nucleus": "Splash", "membrane": "Geckos", "cytoplasm": ("Spark", "even"), "sky": "Oasis"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Kestrel", "Charge", 2), ("Rootvole", "Time", 3), ("Lacewing", "Space", 3), ("Butterfly", "Time", 4), ("Buceros", "Mass", 4))]
HIVES = []
