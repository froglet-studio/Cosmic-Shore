"""It is a number and it is on a taxi.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaiditwasaboringoneandhewasveryillandhesatup"
SEED = 3659
NAME = "He Said No It Is Not It Is a Very Interesting One"
DESCRIPTION = "He had not got any paper, and so he did it on a slate, and he rubbed it out with his elbow. And he was a clerk at the harbour. And he did all these sums and nobody knew what they were. And he sent a letter, and it was nine pages, and it was to a man in England. And two men had got the same letter and they had sent it back. And this one sat up all night with it. And he said, they must be true, because nobody could have made them up. And so he came on a ship. And it was very cold, and he did not know about the blankets, that you get in between, and he had been sleeping on the top in his overcoat. And there was nothing he could eat. And he said that a goddess told him the sums when he was asleep, and she wrote them on his tongue. And he got ill, and the other one came to see him, and he did not know what to say, he never did. And he said, my taxi was one seven two nine and it is rather a dull number. And he said no. And he sat up. And he said, it is two cubes, and you can do it two ways, and it is the very smallest one. And it was. And people get it on the front of a shirt."
SUBJECT = "Srinivasa Ramanujan and G. H. Hardy, and the taxicab number 1729, the smallest sum of two cubes in two different ways, one and twelve, nine and ten; his slate at Madras."
ORIGIN = {
    "maker": "a taxi driver who had to wait",
    "today": "he has just sat up",
    "needs": "another number",
}
TAXI, SLATE, CUBE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    def hd(c, R, f, skin, hair, part, long=0.0):
        c = np.array(c, float); f = W.unit(np.array(f, float)); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_)
        ball(c, R, skin, part, max(26, R * 0.36), 12, lambda q: hair if q @ u_ > 0.45 or q @ f < -0.05 else skin)
        [ball(c + f * R * 0.95 + s_ * R * 0.36 * e + u_ * R * 0.14, R * 0.15, W.BLUE, part, 14, 11) for e in (-1, 1)]
        [fill(w, c + f * R * (1.04 - 0.06 * abs(e)) + s_ * R * 0.17 * e - u_ * R * (0.4 - 0.07 * abs(e)), f, s_, (R * 0.12, 12, R * 0.17), W.BLUE, part, 446, 1130) for e in (-1, 0, 1)]
        if long: [tube(w, [c + s_ * e * R * 0.95 + u_ * R * 0.3, c + s_ * e * R * 1.15 - u_ * R * long * 0.5, c + s_ * e * R * (1.0 + 0.3 * long) - u_ * R * long], [R * 0.24, R * 0.28, R * 0.1], hair, part, 7, 40) for e in (-1, 1)]
    # he did it on a slate, because he had not got any paper: it stands up behind the core and it leans over, and the number is on it
    for i in range(-9, 10):
        for j in range(-6, 8):
            x, y = 98 * i, 98 * j + 60; z = 560 - 0.00030 * (x * x + y * y); p = P(x, y, z); rim = abs(i) == 9 or j in (-6, 7)
            (fill(w, p, W.unit(P(-0.0004 * x, -0.0004 * y, -1)), UP, (94, 34 if rim else 12, 94), W.BLUE if rim and (i + j) % 2 else TAXI if rim else SLATE, "he did it on a slate and he rubbed it out with his elbow", 446, 1130) if 500 < np.linalg.norm(p) < 1096 else None)
    G = {"1": ((0, 1, 0), (1, 1, 0), (0, 1, 0), (0, 1, 0), (0, 1, 0), (1, 1, 1)), "7": ((1, 1, 1), (0, 0, 1), (0, 0, 1), (0, 1, 0), (0, 1, 0), (0, 1, 0)), "2": ((1, 1, 1), (0, 0, 1), (0, 1, 1), (1, 1, 0), (1, 0, 0), (1, 1, 1)), "9": ((1, 1, 1), (1, 0, 1), (1, 1, 1), (0, 0, 1), (0, 0, 1), (1, 1, 1))}
    for n, ch in enumerate("1729"):
        for r, row in enumerate(G[ch]):
            for c, v in enumerate(row):
                if not v: continue
                x = -360 + 240 * n + 56 * (c - 1); y = 690 - 54 * r; p = P(x, y, 480 - 0.00030 * (x * x + y * y)); [fill(w, p - Z * 16 * e, -Z * e, UP, (52, 26, 52), TAXI if e > 0 else W.BLUE, "it was one seven two nine", 446, 1130) for e in (1, -1) if np.linalg.norm(p) < 1110]
    # it is two cubes, and you can do it two ways: twelve and one on this side, ten and nine on that side
    def cube(c, S, k, D_, part):
        for (nn, u, v) in ((-Z, X, UP), (X, Z, UP), (-X, Z, UP), (UP, X, Z), (Z, X, UP), (-UP, X, Z)):
            for i in range(k):
                for j in range(k): p = c + nn * S / 2 + u * S * ((i + 0.5) / k - 0.5) + v * S * ((j + 0.5) / k - 0.5); (fill(w, p, nn, u, (S / k * 0.90, 14, S / k * 0.90), W.BLUE if (i + j) % 5 == 0 else D_, part, 446, 1130) if 500 < np.linalg.norm(p) < 1100 else None)
    cube(P(-700, -60, -360), 400, 6, CUBE, "it is two cubes"); cube(P(-560, 230, -470), 74, 1, SLATE, "and one of them is only a one")
    cube(P(620, 70, -400), 300, 5, CUBE, "and you can do it two ways"); cube(P(740, -230, -380), 272, 4, SLATE, "and you can do it two ways")
    # and the taxi, waiting
    b = P(-70, -690, -470)
    for g in (-1, 1):
        for (x, y, W_, H) in ((-60, 40, 300, 120), (-130, 190, 190, 170), (180, 30, 160, 110)): n1, n2 = max(1, round(W_ / 64)), max(1, round(H / 58)); [fill(w, b + P(x + W_ * ((i + 0.5) / n1 - 0.5), y + H * ((j + 0.5) / n2 - 0.5), 116 * g), Z * g, UP, (W_ / n1 * 0.93, 18, H / n2 * 0.93), W.BLUE if y > 100 and 0 < i < n1 - 1 or (i + j) % 6 == 0 else TAXI, "his taxi was a very dull one", 446, 1130) for i in range(n1) for j in range(n2)]
        for x in (-170, 200):
            for z_ in range(12): q = math.tau * z_ / 12; o = P(math.cos(q), math.sin(q), 0); fill(w, b + P(x, -60, 146 * g) + o * 76, o, P(-o[1], o[0], 0), (26, 24, 38), W.BLUE if z_ % 3 == 0 else SLATE, "his taxi was a very dull one", 446, 1130); fill(w, b + P(x, -60, 146 * g) + o * 38, Z, o, (12, 14, 50), TAXI, "his taxi was a very dull one", 446, 1130) if z_ % 2 else None
    [fill(w, b + P(-130 + 72 * i, 290, 74 * v), UP, X, (70, 18, 68), W.BLUE if v == 0 else TAXI, "his taxi was a very dull one", 446, 1130) for i in range(-2, 3) for v in (-1, 0, 1)]; [fill(w, b + P(180 + 58 * i, 100, 70 * v), UP, X, (54, 18, 66), TAXI, "his taxi was a very dull one", 446, 1130) for i in (-1, 0, 1) for v in (-1, 0, 1)]; ball(b + P(290, 60, 0), 44, W.BLUE, "his taxi was a very dull one", 22, 14)
    for i in range(-8, 9): [(fill(w, P(108 * i, -840, -470 + 108 * v), UP, X, (102, 12, 102), W.BLUE if (i + v) % 4 == 0 else SLATE, "his taxi was a very dull one", 446, 1130) if np.linalg.norm(P(108 * i, -840, -470 + 108 * v)) < 1100 else None) for v in (-1, 0, 1, 2)]
    him = P(440, -680, -560); sit(w, him, W.unit(P(-0.8, 0, -0.5)), CUBE, 1.7, ((1.4, 1.9), (0.8, 0.5)), "he was very ill and he sat up"); hd(him + UP * 250, 62, P(-0.8, 0.1, -0.6), TAXI, SLATE, "he was very ill and he sat up"); [fill(w, him + P(-40 + 78 * i, -40, 0) + Z * 76 * v, UP, X, (74, 40, 72), W.BLUE if i == 2 else CUBE, "he was very ill and he sat up", 446, 1130) for i in range(-1, 3) for v in (-1, 0, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was one seven two nine", "he was very ill and he sat up", "and one of them is only a one", "his taxi was a very dull one", "it is two cubes", "and you can do it two ways")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "number": eye([0, 60, -2050], [0, 20, 0], 86),
    "taxi": eye([-260, -380, -1750], [20, -480, -300], 62),
    "cubes": eye([1150, 420, -1250], [80, 60, -120], 78),
}
PARTS = {"nucleus": "Dice", "membrane": "Cartwheels", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.54},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Pagurus", "Space", 4), ("CoconutCrab", "Time", 4), ("Skua", "Space", 3), ("Euprymna", "Charge", 4), ("CombJelly", "Mass", 4))]
HIVES = []
