"""He is on his hands and knees and there is a lady sitting on him.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewasonlyonechairandhewassittingonit"
SEED = 3738
NAME = "There Was a Mat on the Floor for Her and She Looked at It"
DESCRIPTION = "She had come to see the governor, and she had come to make peace, and she had come a long way, and she had on all her feathers. And he was in his big chair, with velvet on. And there was not another one. And there was a mat, on the floor, and it was a nice mat, and he waved his hand at it. And she looked at it. And everybody went quiet. And she did not say anything, and she did not sit down on it, and she did not go red. And she turned round a very little bit, and one of her people came out, and got down on hands and knees. And she sat on that. And she put her skirts straight. And her head was up as high as his was. And she said, now then. And she talked to him for hours, and it was all in his own language, and it was better than his. And she got everything that she had come for. And they got up to go, and the one on the floor stayed there. And he said, you have forgotten your, and he did not know what to call it. And she said, no, I have not. She said, I never use the same chair twice. And she was a queen after that, and she was one for forty years, and they did not get her country while she was in it. And there is a picture. And he is in it, but it is her that you look at."
SUBJECT = "Queen Nzinga of Ndongo and Matamba meeting the Portuguese governor at Luanda in 1622 and sitting on her attendant because she was offered no chair."
ORIGIN = {
    "maker": "a governor, in a big chair, with velvet on",
    "today": "she has been offered a mat",
    "needs": "nothing, thank you, she has brought her own",
}
ROBES, HALL, FEATHERS = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # there was a mat, on the floor, and it was a nice mat, and she looked at it
    for i in range(-8, 9):
        for j_ in range(-8, 9):
            q = P(78 * i, -520, 78 * j_)
            if 416 < np.linalg.norm(q) < 1000 and abs(i) + abs(j_) < 12: d_ = (abs(i) + abs(j_)) % 4; fill(w, q, UP, X, (72, 11, 72), (HALL, W.BLUE, FEATHERS, ROBES)[d_], "there was a mat and she looked at it", 446, 1130)
    # one of her people came out and got down on hands and knees, and she sat on that
    c = P(390, -505, -590); f = W.unit(P(-0.85, 0, -0.5)); s_ = np.cross(UP, f); u = W.unit(P(0.5, 0, -0.85)); v_ = np.cross(UP, u)
    tube(w, [c - u * 150 + UP * 150, c - u * 60 + UP * 168, c + u * 60 + UP * 164, c + u * 150 + UP * 160], [54, 60, 62, 48], HALL, "I never use the same chair twice", 11, 40); hd(c + u * 222 + UP * 176, 50, W.unit(u - UP * 0.5), HALL, W.BLUE, "I never use the same chair twice")
    for e in (-1, 1): tube(w, [c + u * 130 + v_ * 44 * e + UP * 130, c + u * 136 + v_ * 50 * e + UP * 14], [24, 20], HALL, "I never use the same chair twice", 7, 36); tube(w, [c - u * 130 + v_ * 40 * e + UP * 120, c - u * 134 + v_ * 44 * e + UP * 18, c - u * 250 + v_ * 44 * e + UP * 16], [30, 27, 20], W.BLUE, "I never use the same chair twice", 7, 38)
    q = c + UP * 236; tube(w, [q, q + UP * 90, q + UP * 180, q + UP * 226], [74, 58, 78, 36], ROBES, "she put her skirts straight", 13, 36, lambda t, k: W.BLUE if 0.3 < t < 0.45 else ROBES)
    for m in range(7): R = 92 + 20 * m; cc = q + f * (34 + 17 * m) + UP * (10 - 38 * m); [fill(w, cc + (f * math.cos(a) + s_ * math.sin(a)) * R, W.unit(f * math.cos(a) + s_ * math.sin(a) + UP * 0.6), -f * math.sin(a) + s_ * math.cos(a), (43, 11, math.tau * R / 18 * 0.9), W.BLUE if m == 6 else FEATHERS if (n_ + m) % 3 == 0 else ROBES, "she put her skirts straight", 446, 1130) for n_, a in enumerate(np.linspace(-1.9, 1.9, 13))]
    h = q + UP * 292; hd(h, 64, f, W.BLUE, ROBES, "her head was up as high as his was"); [fill(w, h + UP * 86 + (f * math.cos(a) + s_ * math.sin(a)) * 44 + W.unit(UP + (f * math.cos(a) + s_ * math.sin(a)) * 0.55) * 62, f * math.cos(a) + s_ * math.sin(a), W.unit(UP + (f * math.cos(a) + s_ * math.sin(a)) * 0.55), (27, 11, 128), FEATHERS if n_ % 2 else W.BLUE, "she had on all her feathers", 446, 1130) for n_, a in enumerate(np.linspace(0, math.tau, 13, endpoint=False))]
    for r in range(3): [fill(w, q + UP * (190 - 24 * r) + (f * math.cos(a) + s_ * math.sin(a)) * (70 + 11 * r), W.unit(f * math.cos(a) + s_ * math.sin(a) + UP * 0.6), -f * math.sin(a) + s_ * math.cos(a), (17, 12, 22), FEATHERS if r % 2 == 0 else W.BLUE, "she had on all her feathers", 446, 1130) for a in np.linspace(0, math.tau, 14, endpoint=False)]
    for e in (-1, 1): sh = q + UP * 176 + s_ * 72 * e; tube(w, [sh, sh - UP * 70 + s_ * 40 * e + f * 40, sh - UP * 96 + f * 150], [25, 21, 17], W.BLUE, "she put her skirts straight", 7, 34)
    # he was in his big chair, with velvet on, and there was not another one
    c2 = P(-480, -490, -520); g = W.unit(P(0.9, 0, -0.45)); t_ = np.cross(UP, g)
    for m in range(3): [fill(w, c2 + t_ * 74 * i + g * 74 * j_ - UP * (16 + 40 * m) , UP, g, (70 + 6 * m, 34, 70 + 6 * m), W.BLUE if m == 1 else HALL, "he was in his big chair", 446, 1130) for i in range(-2 - (m > 0), 3 + (m > 0)) for j_ in range(-2 - (m > 0), 3 + (m > 0)) if m == 0 or abs(i) > 1 or abs(j_) > 1]
    for i in range(-2, 3): [fill(w, c2 + t_ * 52 * i + g * 52 * j_ + UP * 110, UP, g, (49, 16, 49), FEATHERS, "he was in his big chair", 446, 1130) for j_ in range(-1, 2)]; [fill(w, c2 + t_ * 52 * i - g * 100 + UP * (146 + 58 * j_), g, UP, (49, 16, 55), W.BLUE if abs(i) == 2 else FEATHERS, "he was in his big chair", 446, 1130) for j_ in range(8 - (abs(i) == 2))]
    sit(w, c2 + UP * 122, g, HALL, 1.75, ((1.2, 1.6), (0.9, 1.0)), "he waved his hand at it"); hd(c2 + UP * 336, 60, g, W.BLUE, FEATHERS, "he waved his hand at it", long=1); disc(c2 + UP * 268 + g * 6, W.unit(UP + g * 0.2), 92, W.BLUE, "he waved his hand at it", 30, 12)
    # and everybody went quiet
    for n in range(17):
        a = math.radians(-6 + 192 * n / 16); o = P(math.cos(a), 0, math.sin(a)); mine = n < 8; C_ = (ROBES if n % 2 else FEATHERS) if mine else (HALL if n % 2 else W.BLUE); b = o * (800 + 50 * (n % 2)) - UP * 500; man(w, b, UP, -o, C_, 1.45, ((0.5, 0.7), (0.5, 0.7)), 0.0, part="everybody went quiet"); hd(b + UP * 284, 48, -o, W.BLUE, ROBES if mine else HALL, "everybody went quiet")
        fill(w, b + UP * 356, -o, UP, (18, 12, 62), FEATHERS, "everybody went quiet", 446, 1130) if mine else fill(w, b + UP * 336, UP, o, (110, 11, 96), HALL, "everybody went quiet", 446, 1130)
    # it was a long hall, with arches, and the sea in them
    for i in range(7):
        a0 = math.radians(-8 + 196 * i / 6); o = P(math.cos(a0), 0, math.sin(a0)); tube(w, [o * 900 - UP * 480, o * 900 - UP * 100, o * 900 + UP * 200], [36, 27, 38], HALL, "it was a long hall with arches", 8, 62, lambda t, k: W.BLUE if k % 5 == 0 else HALL)
        if i < 6:
            for n in range(12): z = math.pi * (n + 0.5) / 12; a = a0 + math.radians(196 / 6) * (0.5 - 0.5 * math.cos(z)); a2 = a0 + math.radians(196 / 6) * (0.5 - 0.5 * math.cos(z + 0.1)); q = P(math.cos(a) * 900, 210 + 230 * math.sin(z), math.sin(a) * 900); q2 = P(math.cos(a2) * 900, 210 + 230 * math.sin(z + 0.1), math.sin(a2) * 900); fill(w, q, P(-math.cos(a), 0, -math.sin(a)), W.unit(q2 - q), (54, 20, 62), W.BLUE if n % 3 == 0 else FEATHERS if i % 2 else ROBES, "it was a long hall with arches", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "her head was up as high as his was", "she put her skirts straight", "I never use the same chair twice", "he waved his hand at it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([-150, -100, -1700], [380, -260, -580], 50),
    "him": eye([250, -100, -1600], [-460, -290, -500], 52),
    "mat": eye([0, 450, -1300], [0, -460, -60], 74),
}
PARTS = {"nucleus": "Druse", "membrane": "Knotwork", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "Fritillary", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Uroplatus", "Space", 4), ("Anteater", "Charge", 4), ("VelvetWorm", "Mass", 4), ("Phyllosoma", "Time", 4), ("Octopus", "Space", 4))]
HIVES = []
