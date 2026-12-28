"""It is on that door, and that one, and it is on the bottom of somebody's shoe.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyputitonthebottomoftheambassadorsshoe"
SEED = 3863
NAME = "It Was Only a Number and They Put It on Everything"
DESCRIPTION = "He wrote number forty-five of his newspaper and it was rude about the king, so they put him in the Tower and then they had to let him out. After that everybody liked the number. They chalked it on all the doors from there to Hyde Park Corner. Somebody had a dinner at a quarter to four, which is forty-five, with forty-five people and forty-five pies and it had to be over in forty-five of something. A man had a wig made with forty-five curls. They stopped the coach of the ambassador and they turned him upside down and they chalked it on the bottoms of his shoes. He was very polite about it. Mr Wilkes had a squint and he said that it squinted no more than a gentleman ought to."
SUBJECT = "John Wilkes and Liberty, the North Briton number 45, 1763 to 1768 riots, 45 chalked on doors, on the soles of the Austrian ambassador's shoes, 45 candles, 45 curls in a wig"
ORIGIN = {
    "maker": "the ambassador, he was only going past",
    "today": "it is on the bottom of his shoes, both of them",
    "needs": "a bit of chalk, and that is all that they needed",
}
COAT, DOORS, CROWD = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    def num(c, rt, up_, s, dom, part, n_=None, th=13):
        nn = W.unit(np.cross(up_, rt)) if n_ is None else n_
        for g, rows in enumerate((("1.1", "1.1", "111", "..1", "..1"), ("111", "1..", "111", "..1", "111"))):
            for r, row in enumerate(rows):
                for i, ch in enumerate(row):
                    if ch == "1": q = c + rt * (g * 4 - 3.5 + i + 0.5) * s + up_ * (2 - r) * s; (fill(w, q, nn, up_, (s * 0.9, th, s * 0.9), dom, part, 446, 1130) if 440 < np.linalg.norm(q) < 1105 else None)
    # they have got him upside down, and the core is his tummy, and those are his feet
    for e in (-1, 1):
        tube(w, [P(e * 150, 430, -40), P(e * 200, 560, -60), P(e * 235, 700, -90), P(e * 245, 800, -130)], [104, 88, 74, 62], COAT, "they turned him upside down", 11, 52, lambda t, k: W.BLUE if 0.44 < t < 0.52 else CROWD if t > 0.5 else COAT)
        c = P(e * 262, 855, -230); 
        for i in range(7):
            for j_ in range(-2, 3):
                v = (i - 3) / 3; wd = 40 * (1 - 0.22 * abs(v) - (0.18 if i == 2 else 0)); q = c + P(j_ * wd, v * 170, 0); (fill(w, q, -Z, UP, (wd * 0.92, 24, 52), W.BLUE if abs(j_) == 2 or i in (0, 6) else DOORS, "they chalked it on the bottoms of his shoes", 446, 1130) if np.linalg.norm(q) < 1100 else None)
        num(c + P(0, 10, -34), X, UP, 20, CROWD, "it was forty five", -Z, 15)
    for r in range(9):
        ph = 0.95 - 0.235 * r; k = max(8, round(math.tau * 462 * math.cos(ph) / 74))
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; d = P(math.cos(a) * math.cos(ph), math.sin(ph), math.sin(a) * math.cos(ph)); fr = d[2] < -0.45 and abs(d[0]) < 0.42
            if fr and abs(d[1]) < 0.72: continue
            fill(w, d * 466, d, W.unit(UP - d * d[1]), (math.tau * 466 * math.cos(ph) / k * 0.9, 11, 100), W.BLUE if (abs(d[0]) < 0.50 and d[2] < 0) else COAT, "he had got his best coat on", 446, 1130)
    for i in range(6): ph = 0.55 - 0.22 * i; d = P(0, math.sin(ph), -math.cos(ph)); ball(d * 492, P(24, 24, 17), CROWD if i % 2 else DOORS, "he had got his best coat on", 18, 10)
    for e in (-1, 1):
        for i in range(5):
            for j_ in range(6): q = P(e * (300 + 66 * i), -250 - 74 * j_ + 26 * i, 170 - 30 * i); (fill(w, q, W.unit(P(0.3 * e, 0, -1)), UP, (60, 9, 69), W.BLUE if j_ == 5 else COAT if (i + j_) % 4 else CROWD, "it all fell down over his head", 446, 1130) if 470 < np.linalg.norm(q) < 1080 else None)
        tube(w, [P(e * 400, -300, -120), P(e * 520, -430, -240), P(e * 480, -590, -330), P(e * 420, -700, -360)], [62, 54, 44, 34], COAT, "he was very polite about it", 9, 48, lambda t, k: W.BLUE if t > 0.80 else COAT)
    h = P(0, -590, -120); hd(h, 108, W.unit(P(0, 0, -1)), W.BLUE, CROWD, "he was very polite about it", False)
    for e in (-1, 1): [fill(w, h + P(e * 44 + 15 * math.cos(b), -20 + 15 * math.sin(b), -122), -Z, W.unit(P(-math.sin(b), math.cos(b), 0)), (13, 13, 14), DOORS, "he was very polite about it", 446, 1130) for b in [math.tau * n / 6 for n in range(6)]]
    [fill(w, h + P(-32 + 16 * i, 42 + 3 * (i - 2) ** 2 * 0.9, -118), -Z, X, (14, 13, 15), DOORS, "he was very polite about it", 446, 1130) for i in range(5)]
    for i in range(26): a = math.tau * i / 13; r_ = 118 + 34 * (i // 13); ball(h + P(math.cos(a) * r_, -60 - 34 * (i // 13), math.sin(a) * r_ * 0.8), P(27, 27, 27), W.BLUE if i % 4 == 0 else CROWD, "his wig came off", 20, 10)
    # it is on that door, and that one
    for i in range(9):
        a = math.radians(-20 + 27.5 * i); d = P(math.cos(a), 0, math.sin(a)); s_ = P(-d[2], 0, d[0]); c = d * 850 + UP * -430
        for r in range(9):
            for j_ in range(-2, 3): q = c + s_ * j_ * 62 + UP * (r - 4) * 78; (fill(w, q, d, UP, (57, 11, 73), W.BLUE if abs(j_) == 2 or r == 8 else DOORS, "it was on all the doors", 446, 1130) if np.linalg.norm(q) < 1100 else None)
        num(c - d * 24 + UP * 60, -s_, UP, 33, CROWD if i % 2 else COAT, "it was forty five", -d, 13)
    # there was ever such a lot of them and they were all shouting it
    FY = -830
    for r in range(8):
        R = 70 + 92 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (87, 10, math.tau * R / k * 0.9), W.BLUE if (n * 3 + r) % 7 == 0 else CROWD if r % 2 else COAT, "it was all the way to Hyde Park Corner", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY, math.sin(a) * R)] if np.linalg.norm(q) < 1110]
    for i in range(14):
        a = math.radians(188 + 164 * i / 13); R = 500 + 110 * (i % 2); c = P(math.cos(a) * R, FY + 8, math.sin(a) * R); f = W.unit(P(-c[0], 0, -c[2] - 200)); C = (CROWD, DOORS, COAT)[i % 3]; k = 0.85 + 0.2 * ((i * 0.618) % 1)
        if abs(c[0]) < 90: continue
        man(w, c, UP, f, C, k, ((0.5, 2.3), (0.9, 2.1)), 0.3, part="they were all shouting it"); hd(c + UP * 196 * k, 28, f, W.BLUE, C, "they were all shouting it", False)
    c = P(-250, FY + 8, -600); f = W.unit(P(0.5, 0, 0.5)); [rod(c + P(0, 60, 0) + X * 40 * e, c + P(e * 40, 200, 0), 13, CROWD, "they were all shouting it", 60) for e in ()]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they chalked it on the bottoms of his shoes", "it was on all the doors", "he was very polite about it", "they were all shouting it", "his wig came off")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "whole": eye([0, 150, -1950], [0, 0, 0], 66),
    "shoes": eye([250, 950, -1350], [0, 780, -180], 44),
    "face": eye([-200, -480, -1500], [0, -620, -150], 44),
}
PARTS = {"nucleus": "Druse", "membrane": "Gaslights", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Fuchsia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Peafowl", "Space", 4), ("Cassida", "Mass", 3), ("Apteryx", "Charge", 4), ("Lampris", "Time", 4), ("Musca", "Charge", 4))]
HIVES = []
