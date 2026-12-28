"""It is a man in a tree and he is whistling.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "heonlyhadtowhistleatyou"
SEED = 3440
NAME = "He Had Built His Nest Across Seven Oak Trees"
DESCRIPTION = "He had sat on the stove until he was thirty-three, because his legs did not go. And some people came in for a drink of water, and they told him to get up. So he got up. And then he wanted to go and see the prince. And everybody said, do not go on the straight road, nobody has been down it for thirty years. There is a man up a tree. And he only had to whistle at you. And the grass went flat, and the flowers fell off, and all of the trees bent over, and if there was anybody there they fell down. And he had built his nest across seven oak trees. And he saw him coming, and he put two fingers in his mouth, and he did it. And the horse went down on its knees. And he said to the horse, have you never heard a bird before. And he got his bow out. And he took him along to the palace, tied on by his foot. And the prince said, go on then, let us hear it. And he said, only do it a little bit. And he did not do it a little bit. And the roof came off, and all of the windows went, and the prince was going round the yard on his hands and knees with his coat over his head."
SUBJECT = "Ilya Muromets and Nightingale the Robber, Solovei Razboinik, a Russian bylina: the whistling brigand in his nest on the oaks by the Smorodina river, the horse stumbles, he whistles for Prince Vladimir in Kiev."
ORIGIN = {
    "maker": "a man who does not like visitors, nobody has been down there for thirty years",
    "today": "he has just put two fingers in his mouth",
    "needs": "somebody who never heard about it, because of his legs",
}
OAK, ROBBER, NEST = W.TEAMS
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
    for n in range(7):                                                        # it was seven oak trees
        a = math.radians(-34 + 248 * n / 6); d = P(math.cos(a), 0, math.sin(a)); lean = 0.6 + 0.5 * (n % 2); b = d * 640 + UP * -870; q = [b, d * 610 + UP * -560, d * 640 + UP * -240, d * (700 + 60 * lean) + UP * 60, d * (820 + 40 * lean) + UP * 300]; tube(w, q, [104, 82, 74, 62, 40], OAK, "seven oak trees", 11, 62, lambda t, k: W.BLUE if k % 6 == 5 else OAK, 12)
        for m in range(3): c = q[3 + m % 2] + d * (40 * (m % 3)) + P(-d[2], 0, d[0]) * (190 * (m - 1)) + UP * (70 * (m % 2) + 40); ball(c, (104, 62, 104), OAK, "all of the trees bent over", 50, 11, lambda q_: W.BLUE if q_[1] > 0.75 else OAK) if np.linalg.norm(c) < 990 else None
    for r in range(4):                                                        # his nest
        for i in range(34): a = math.tau * (i + 0.5 * (r % 2)) / 34; R = 500 + 44 * r; y = -330 + 66 * r; j = 0.35 * math.sin(i * 2.7 + r); fill(w, P(math.cos(a) * R, y + 14 * math.sin(i * 1.9), math.sin(a) * R), P(math.cos(a), -0.3, math.sin(a)), P(-math.sin(a), j, math.cos(a)), (40, 46, 112), W.BLUE if (i * 5 + r) % 11 == 0 else NEST if (i + r) % 6 else ROBBER, "he had built his nest", 446, 1130)
    for r in range(5): R = 90 + 84 * r; k = max(6, round(math.tau * R / 90)); [fill(w, P(math.cos(a) * R, -500 + 0.0004 * R * R, math.sin(a) * R), P(-0.3 * math.cos(a), 1, -0.3 * math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (80, 28, 88), NEST if (i + r) % 3 else OAK, "he had built his nest", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)])]
    rb = P(-500, -60, -330); sit(w, rb, W.unit(P(0.45, 0, -1)), ROBBER, 3.4, ((0.55, 1.2), (0.4, 0.3)), "he put two fingers in his mouth"); hh = rb + UP * 415; [fill(w, hh + P(math.cos(a) * 106, 60 + 20 * math.sin(a * 5), math.sin(a) * 106), P(math.cos(a), 0.3, math.sin(a)), UP, (52, 22, 74), W.BLUE if i % 4 == 0 else NEST, "there is a man up a tree", 446, 1130) for i, a in enumerate([math.tau * z / 13 for z in range(13)])]
    mw = rb + P(110, 380, -130); dd = W.unit(P(0.74, -0.60, -0.30)); a1 = W.unit(np.cross(dd, UP)); a2 = np.cross(a1, dd)      # and he did it
    for m in range(7): R = 34 + 21 * m; c = mw + P(0, 0, -60) + dd * (60 + 104 * m); k = 8 + 2 * m; [fill(w, c + (a1 * math.cos(q) + a2 * math.sin(q)) * R, a1 * math.cos(q) + a2 * math.sin(q), -a1 * math.sin(q) + a2 * math.cos(q) + dd * 0.35, (20, 12, math.tau * R / k * 0.86), W.BLUE if m % 3 == 2 else ROBBER, "he only had to whistle at you", 446, 1130) for q in [math.tau * z / k + 0.3 * m for z in range(k)] if 452 < np.linalg.norm(c + (a1 * math.cos(q) + a2 * math.sin(q)) * R) < 1090]
    ho = P(330, -880, -590); beast(w, ho, UP, W.unit(P(-1, 0, 0.1)), NEST, 1.9, part="the horse went down on its knees"); man(w, ho + P(20, 190, 0), UP, W.unit(P(-1, 0.1, 0.1)), ROBBER, 1.6, ((1.3, 1.6), (0.9, 1.5)), 0.6, hat=W.BLUE, part="he had sat on the stove until he was thirty-three"); [fill(w, ho + P(-150 - 44 * math.cos(q), 420 + 130 * math.sin(q), -20), Z, P(math.sin(q) * 44, math.cos(q) * 130, 0), (18, 18, 40), W.BLUE, "he got his bow out", 446, 1130) for q in [math.radians(-80 + 20 * z) for z in range(9)]]; rod(ho + P(-40, 420, -20), ho + P(-260, 440, -20), 12, OAK, "he got his bow out", 44)
    for n in range(46): a = n * W.GOLDEN; r = 330 + 640 * ((n * 0.7549) % 1); p = P(math.cos(a) * r, -920, math.sin(a) * r); [fill(w, p + P(40 * m, 24 + 26 * m, 0), P(-0.7, 0.7, 0), P(1, 0.5, 0.2 * math.sin(n)), (22 - 5 * m, 10, 52), W.BLUE if m and n % 3 == 0 else OAK, "the grass went flat", 446, 1130) for m in range(2)] if np.linalg.norm(p) < 1060 else None
    pl = P(620, -700, 330)                                                    # and the roof came off
    for h in range(4): [fill(w, pl + P(math.cos(q) * 170, 60 + 80 * h - 160, math.sin(q) * 170), P(math.cos(q), 0, math.sin(q)), UP, (84, 28, 77), W.BLUE if h == 2 and i % 2 else ROBBER, "the roof came off", 446, 1130) for i, q in enumerate([math.tau * z / 12 for z in range(12)])]
    rows(pl + P(150, 420, 60), (170, 190, 170), 58, 16, "the roof came off", lambda q, m, i: W.BLUE if m % 3 == 0 else NEST, lambda q: q[1] > -0.1 and np.linalg.norm(pl + P(150, 420, 60) + q * 170) < 1090)
    for n in range(26): t = n / 26; a = 6 * t * math.pi; p = P(math.cos(a) * (560 + 300 * t), 330 + 560 * t, math.sin(a) * (560 + 300 * t)); fill(w, p, W.unit(P(math.sin(n), 1, math.cos(n))), P(-math.sin(a), 0.2, math.cos(a)), (40, 10, 58), W.BLUE if n % 3 == 0 else OAK, "the flowers fell off", 446, 1130) if np.linalg.norm(p) < 1080 else None
    for x in range(-12, 13): [fill(w, P(x * 88, -965, z * 88), UP, X, (83, 14, 83), W.BLUE if (x + z * 2) % 5 == 0 else NEST if (x + z) % 2 else OAK, "nobody has been down it for thirty years", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -965, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he put two fingers in his mouth", "there is a man up a tree", "he only had to whistle at you", "the horse went down on its knees", "he had sat on the stove until he was thirty-three", "he got his bow out", "he had built his nest")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "whistle": eye([-240, 220, -1480], [-160, 60, 0], 74),
    "horse": eye([260, -520, -1640], [60, -460, 0], 64),
    "above": eye([-700, 960, -900], [0, -40, 0], 84),
}
PARTS = {"nucleus": "Holdthedoor", "membrane": "Wheat", "cytoplasm": ("Feather", "streams"), "sky": "Woodland"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Beetle", "Mass", 3))]
HIVES = []
