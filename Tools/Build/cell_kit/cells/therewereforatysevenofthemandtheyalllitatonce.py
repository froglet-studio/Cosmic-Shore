"""He would like to go to the moon and he has got a chair.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewereforatysevenofthemandtheyalllitatonce"
SEED = 3722
NAME = "There Were Forty Seven and They All Lit Them at Once"
DESCRIPTION = "He was a very important man and he had got everything. And he had a garden, and he had a lake, and he sat in it, and he looked at the moon. And he thought, I have never been there. And he had a good chair. So he had them tie two kites on the chair, big ones, with dragons on, and he had them tie rockets on underneath, the biggest there were, and there were forty seven of them. And there were forty seven servants, and every one of them had a candle on a stick. And he put on his best coat. And he sat down, and he did up the strap, and he had a cushion. And he looked at the moon. And he put up his hand, and he put it down. And they all lit them, and they all ran. And there was a bang, and it was such a bang that the ducks went, and all of the lanterns in the garden went out. And there was a great deal of smoke. And it took a long time to go. And there was no chair. And there was no him. And nobody ever found so much as a button. And some people shook their heads about it. And there was a very small boy, and he said, well, he is not here, is he. And he looked up. And they have called one of the holes on the moon after him, and it has a very good view."
SUBJECT = "Wan Hu, the legendary Chinese official who tried to reach the moon on a chair with forty-seven rockets and two kites."
ORIGIN = {
    "maker": "a man who has got everything",
    "today": "not so much as a button",
    "needs": "a small boy, to look up",
}
FLAME, GARDEN_, SILK = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # he looked at the moon, and he had a good chair
    c = P(0, -470, -560); g = W.unit(P(0, 0, -1))
    for i in range(-2, 3): [fill(w, c + P(62 * i, 0, 62 * j_), UP, Z, (58, 14, 58), SILK if abs(i) < 2 and j_ < 1 else GARDEN_, "he had a good chair and he had a cushion", 446, 1130) for j_ in range(-2, 3)]
    for i in range(-2, 3): [fill(w, c + P(62 * i, 42 + 62 * j_, 150), g, UP, (57, 13, 58), W.BLUE if (i + j_) % 2 else GARDEN_, "he had a good chair and he had a cushion", 446, 1130) for j_ in range(5)]
    for e in (-1, 1): tube(w, [c + P(166 * e, 60, 130), c + P(170 * e, 90, 0), c + P(176 * e, 80, -150), c + P(190 * e, 30, -190)], [20, 20, 22, 26], FLAME, "he had a good chair and he had a cushion", 7, 42); tube(w, [c + P(150 * e, 330, 150), c + P(210 * e, 400, 140), c + P(190 * e, 460, 120)], [20, 18, 26], FLAME, "he had a good chair and he had a cushion", 7, 40)
    q = c + UP * 14; sit(w, q, g, SILK, 1.75, ((0.9, 2.5), (0.7, 0.3)), "he put on his best coat and he put up his hand"); hd(q + UP * 214, 60, W.unit(g + UP * 0.6), W.BLUE, SILK, "he put on his best coat and he put up his hand"); tube(w, [q + UP * 262, q + UP * 290, q + UP * 330], [66, 40, 12], FLAME, "he put on his best coat and he put up his hand", 9, 32)
    # there were forty seven of them, and they all lit them at once
    for i in range(47):
        z_ = W.GOLDEN * i; R = 27 * math.sqrt(i + 0.5); x, z = math.cos(z_) * R, math.sin(z_) * R; a_ = c + P(x, -44, z); L = 92
        if np.linalg.norm(a_ - UP * 250) > 1090: continue
        for m in range(4): v = math.tau * m / 4 + z_; o = P(math.cos(v), 0, math.sin(v)); fill(w, a_ + o * 11 - UP * L / 2, o, UP, (17, 7, L), W.BLUE if i % 3 == 0 else FLAME if i % 3 == 1 else SILK, "there were forty seven of them", 446, 1130)
        h_ = 90 + 110 * ((i * 0.7549) % 1); d = W.unit(P(x * 0.9, -240, z * 0.9)); rod(a_ - UP * (L + 12), a_ - UP * (L + 12) + d * h_, 22, FLAME, "and they all lit them", 44, 3)
    # he had them tie two kites on it, big ones, with dragons on
    DR = ("...##....##.","..####..#..#","..##.#.#....",".....####...","...##...##..","..#......##.","..#.....##..","...##..##...","....####....")
    for e in (-1, 1):
        k0 = P(640 * e, 170, -330); n_ = W.unit(P(-0.35 * e, -0.1, -1)); a1 = W.unit(np.cross(UP, n_)); a1 = a1 if a1[0] > 0 else -a1; a2 = np.cross(n_, a1); a2 = a2 if a2[1] > 0 else -a2
        for i in range(-6, 7):
            for j_ in range(-7, 8):
                if abs(i) / 6.6 + abs(j_) / 7.8 > 1: continue
                r_, c_ = 4 - j_, 5 + i * e; dr = 0 <= r_ < 9 and 0 <= c_ < 12 and DR[r_][c_] == "#"; q = k0 + a1 * 46 * i + a2 * 46 * j_; fill(w, q, n_, a2, (42, 9, 42), FLAME if dr else W.BLUE if abs(i) / 6.6 + abs(j_) / 7.8 > 0.84 else SILK if e < 0 else GARDEN_, "two kites with dragons on", 446, 1130)
        last = k0 - a2 * 340
        for m in range(9): nx = last + P(30 * e * math.sin(m * 1.1), -44, -10); (rod(last, nx, 10, W.BLUE, "two kites with dragons on", 60, 0), fill(w, nx, n_, X, (24, 10, 78), FLAME if m % 2 else SILK, "two kites with dragons on", 446, 1130)) if np.linalg.norm(nx) < 1090 else None; last = nx
        rod(k0, c + P(170 * e, 240, 120), 9, W.BLUE, "two kites with dragons on", 60, 0)
    # and they all ran
    for n in range(14):
        a = math.radians(-60 + 300 * n / 13); o = P(math.cos(a), 0, math.sin(a)); b = o * 800 - UP * 620; g_ = W.unit(o + P(-math.sin(a), 0, math.cos(a)) * 0.4); man(w, b, W.unit(UP + g_ * 0.25), g_, (GARDEN_, SILK)[n % 2], 1.3, ((1.6, 2.1), (1.4, 2.4)), 0.9, part="and they all ran"); hd(b + W.unit(UP + g_ * 0.25) * 254, 44, W.unit(-g_ + UP * 0.2) if n % 3 == 0 else g_, W.BLUE, SILK if n % 2 == 0 else GARDEN_, "and they all ran")
    # he had a garden and he had a lake, and the lanterns went out
    for r in range(6):
        R = 520 + 88 * r; k = round(math.tau * R / 104)
        for n in range(k): a = math.tau * (n + 0.5 * (r % 2)) / k; q = P(math.cos(a) * R, -640 + (10 * math.sin(6 * a) if r in (1, 2) else 0), math.sin(a) * R); (fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (80, 10, 95), W.BLUE if r in (1, 2) and n % 2 else GARDEN_, "he had a garden and he had a lake", 446, 1130) if np.linalg.norm(q) < 1100 and not (math.sin(a) < -0.6 and abs(math.cos(a) * R) < 330) else None)
    for n in range(8): a = math.radians(6 + 168 * n / 7); c_ = P(math.cos(a) * 850, 330 + 60 * (n % 2), math.sin(a) * 700); ball(c_, (66, 80, 66), FLAME if n % 2 else SILK, "all of the lanterns in the garden went out", 28, 10, lambda q, n=n: W.BLUE if abs(q[1]) > 0.8 or abs(q[1]) < 0.12 else FLAME if n % 2 else SILK); rod(c_ + UP * 84, c_ + UP * 190, 9, W.BLUE, "all of the lanterns in the garden went out", 54, 0)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he put on his best coat and he put up his hand", "there were forty seven of them", "two kites with dragons on", "and they all ran")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "chair": eye([0, 60, -2250], [0, -90, 0], 72),
    "rockets": eye([350, -900, -1650], [0, -560, -400], 60),
    "garden": eye([-1200, 500, -1200], [0, -200, 0], 76),
}
PARTS = {"nucleus": "Snowglobe", "membrane": "Climbers", "cytoplasm": ("Ash", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PaperLantern", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Opabinia", "Time", 4), ("Anglerfish", "Charge", 2), ("Wisp", "Space", 4), ("VampireSquid", "Mass", 4), ("StarMole", "Charge", 4))]
HIVES = []
