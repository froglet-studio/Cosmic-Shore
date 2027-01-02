"""It is a lady and she is standing in the fire.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shewentinitasecondtime"
SEED = 3519
NAME = "She Said It Was Quite Safe and She Would Go In First"
DESCRIPTION = "She was two thousand years old, and you would never have known. She lived inside a mountain, and she kept a scarf over her face, because if you saw it then you went silly. And she had been waiting for somebody to come back, and he had been dead all that time. And then a man came with a boat, and he had got the same face. So she was very pleased. And she said, you want to live for ever as well, and then we can get on. And they had to go across a plank, and there was not any bottom, and there was a wind. And right down in the middle of the world there was a cave, and it was pink, and there was a noise like a lot of carts. And a fire came round the corner. It was a big tall one, and it went round and round, and it was all colours. And she said, you just stand in it. And he did not like the look of it. And she said, oh, honestly. And she let her hair down, and it went right to the floor. And she got in. And it went all over her, and she washed her face in it. And she looked wonderful. And then she did not. And nobody had ever told her that you only do it once."
SUBJECT = "She by H. Rider Haggard, 1887: Ayesha, She who must be obeyed, bathing a second time in the rolling Pillar of Life in the caves of Kor, withering before Leo Vincey and Horace Holly."
ORIGIN = {
    "maker": "nobody knows, it comes round every so often",
    "today": "she has got in to show them how easy it is",
    "needs": "somebody to read the instructions",
}
FIRE, LADY, ROCK = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    hc = P(0, 640, -120); hd(hc, 150, P(0, -0.08, -1), LADY, FIRE if False else LADY, "she let her hair down")
    for n in range(17):                                                       # and she let her hair down, and it went right to the floor
        e = -1 if n % 2 else 1; m = n // 2; x0 = 30 + 17 * m; tube(w, [hc + P(e * x0, 150 - 9 * m, 10 + 14 * m), P(e * (210 + 26 * m), 560 - 6 * m, -90 + 44 * m), P(e * (480 + 24 * m), 180, -110 + 56 * m), P(e * (500 + 26 * m), -240, -140 + 58 * m), P(e * (400 + 58 * m), -700, -190 + 62 * m)], [30, 40, 42, 40, 22], LADY, "she let her hair down", 7, 50, lambda t, k, m=m: W.BLUE if (k + m) % 7 == 0 else LADY)
    for e in (-1, 1): tube(w, [P(e * 120, 470, -190), P(e * 420, 400, -330), P(e * 690, 600, -350), P(e * 730, 780, -330)], [52, 50, 40, 32], LADY, "she got in", 10, 44, lambda t, k: W.BLUE if 0.72 < t < 0.80 else LADY); [tube(w, [P(e * 730, 800, -330), P(e * (720 + 34 * q), 890, -350)], [11, 9], LADY, "she got in", 5, 30) for q in (-1, 0, 1)]
    for n in range(40):                                                       # and it went round and round, and it was all colours
        a = math.tau * n / 40 * 1.0 + (0.5 if n % 2 else 0); R = 660 + 120 * (n % 3); h0 = -780; H = 520 + 420 * ((n * 7) % 5) / 4
        q = [P(math.cos(a + 0.5 * t) * (R + 40 * math.sin(t * 6 + n)) * (1 - 0.10 * t), h0 + H * t, math.sin(a + 0.5 * t) * (R + 40 * math.sin(t * 6 + n)) * (1 - 0.10 * t)) for t in (0, 0.3, 0.6, 0.85, 1.0)]
        if min(p[2] for p in q) < -420 and abs(q[2][0]) < 430: q = [P(p[0], h0 + (p[1] - h0) * 0.42, p[2]) for p in q]
        for i in range(4):
            a_, b_ = q[i], q[i + 1]; L = np.linalg.norm(b_ - a_); k = max(1, round(L / 70)); [fill(w, a_ + (b_ - a_) * (j + 0.5) / k, P(math.cos(a), 0.1, math.sin(a)), b_ - a_, ([104, 124, 96, 50][i], 20, L / k * 0.93), W.BLUE if (n + i) % 5 == 0 else ROCK if n % 5 == 2 and i > 1 else FIRE, "a fire came round the corner", 446, 1130) for j in range(k) if np.linalg.norm(a_ + (b_ - a_) * (j + 0.5) / k) < 1120]
    for i in range(26):                                                       # and it was pink, right down in the middle of the world
        for v in range(6):
            a = math.radians(-34 + 248 * i / 25); r = 1010 + 40 * math.sin(i * 1.9 + v); p = P(math.cos(a) * r, math.sin(a) * r * 0.98 - 60, 330 - 150 * v + 30 * math.sin(i * 2.3)); 
            if np.linalg.norm(p) < 1120: fill(w, p, P(-math.cos(a), -math.sin(a), 0.3 * math.sin(i + v)), P(-math.sin(a), math.cos(a), 0), (120, 26 + 14 * (v % 2), 120), W.BLUE if (i * 5 + v * 3) % 11 == 0 else ROCK, "right down in the middle of the world", 446, 1130)
    for m in range(9): fill(w, P(-1000 + 62 * m, -380 - 6 * m, -520), UP, X, (110, 20, 56), W.BLUE if m % 3 == 1 else ROCK, "they had to go across a plank", 446, 1130) if np.linalg.norm(P(-1000 + 62 * m, -380, -520)) < 1130 else None
    for n, (x, k) in enumerate(((-760, 1.8), (-600, 1.6))): man(w, P(x, -366, -520), UP, W.unit(P(1, 0.3, -0.2)), ROCK if n else FIRE, k, ((1.1, 1.9), (0.8, 2.4)) if n else ((0.4, 0.4), (1.2, 2.2)), 0.2, hat=W.BLUE if n == 0 else None, part="he did not like the look of it")
    for r in range(4, 11): R = 92 * r; k = round(math.tau * R / 96); [fill(w, P(math.cos(a) * R, -850 + 24 * math.sin(r * 2 + i), math.sin(a) * R), P(0.3 * math.sin(i), 1, 0.3 * math.cos(i * 1.3)), P(-math.sin(a), 0, math.cos(a)), (88, 20, 88), W.BLUE if (r + i) % 8 == 0 else ROCK if (r + i) % 3 else FIRE, "there was not any bottom", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)]) if np.linalg.norm(P(math.cos(a) * R, -850, math.sin(a) * R)) < 1110]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she let her hair down", "he did not like the look of it", "she got in", "they had to go across a plank")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "lady": eye([0, 100, -2000], [0, 0, 0], 76),
    "plank": eye([-820, 80, -1600], [-200, -60, -100], 70),
    "face": eye([280, 520, -1450], [0, 320, 0], 70),
}
PARTS = {"nucleus": "Nearlydone", "membrane": "Flames", "cytoplasm": ("Ash", "streams"), "sky": "Cavemouth"}
FLORA = [
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "WindPine", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clubmoss", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.43},
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Stag", "Time", 2), ("Sloth", "Mass", 2), ("Hobby", "Time", 3), ("Ankylosaur", "Space", 2), ("Echidna", "Mass", 3))]
HIVES = []
