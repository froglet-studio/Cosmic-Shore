"""It is a wig and there is a very clever man in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hewassayingitandhewaswritingitdown"
SEED = 3571
NAME = "He Kicked the Stone and He Said, There, That Is How I Know"
DESCRIPTION = "He was enormous, and he was very untidy, and he had written a dictionary, and it was all of the words, and he had done it on his own. And his wig was burnt down the front, because he read in bed with a candle, and he could not see. And there was a young man, and he thought that he was the best person in the world. And he went to a shop where he might come in, and he did come in. And he was very rude to him, and the young man was thrilled. And after that he went everywhere he went. And if he said anything at dinner then he ran round the corner and he wrote it down. And it was twenty years. And he wrote down that he had to touch every post in the street, and that if he missed one then he went back. And he wrote down that he kept orange peel in his pocket, and he would not say why. And he wrote down that he had a cat called Hodge, and that he went out himself to buy it oysters. And he wrote down what he had for his tea, and it was sixteen cups of tea. And people said, are you not sick of him. And the big man said, sir, you have only got two things to talk about, and they are you and me, and I am sick of both."
SUBJECT = "James Boswell and Samuel Johnson, met in Tom Davies's bookshop in 1763; the scorched wig, touching the posts, the orange peel, the cat Hodge and his oysters, the stone kicked to refute Bishop Berkeley; The Life of Samuel Johnson, 1791."
ORIGIN = {
    "maker": "a candle, and it was a bit near",
    "today": "he is on his fourteenth cup",
    "needs": "somebody to ask him about the orange peel",
}
COAT, WIG, TEA = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for r in range(9):                                                        # and his wig was burnt down the front, and the core is his face
        for g in range(-9, 10):
            a = g / 9 * 2.75; q = P(math.sin(a), 0, -math.cos(a)); front = abs(a) < 0.95
            if front and r > 2: continue
            ph = math.radians(78 - 17 * r) if r < 5 else 0; y = 60 + 520 * math.sin(ph) if r < 5 else 60 - 118 * (r - 4.4); R = 560 * max(0.12, math.cos(ph)) + (40 if r > 5 else 0) + (24 if g % 2 else 0); p = P(0, y, 40) + q * R
            if not 485 < np.linalg.norm(p) < 1100: continue
            n = P(q[0] * math.cos(ph), math.sin(ph), q[2] * math.cos(ph)); (fill(w, p, n, P(math.cos(a), 0, math.sin(a)), (104, 24, 100), COAT if front and r == 2 and g % 2 else W.BLUE if (g + r) % 5 == 0 else WIG, "his wig was burnt down the front", 446, 1130))
    for e in (-1, 1):                                                         # and it had got curls
        for m in range(8): c = P(e * (610 + 22 * (m > 4) * (m - 4)), 330 - 118 * m, -60 - 14 * m); (tube(w, [c - P(0, 0, 110), c, c + P(0, 0, 120)], [70, 74, 70], WIG, "it was very untidy", 11, 50, lambda t, k, m=m: W.BLUE if (k + m) % 4 == 0 else WIG), disc(c - P(0, 0, 134), P(0, 0, -1), 60, WIG, "it was very untidy", 28, 14, lambda t: W.BLUE if 0.3 < t < 0.7 else WIG)) if np.linalg.norm(c) < 960 else None
        tube(w, [P(e * 330, -560, 60), P(e * 660, -640, 20), P(e * 820, -720, -140), P(e * 640, -700, -430)], [190, 200, 140, 92], COAT, "he was enormous", 19, 58, lambda t, k: W.BLUE if (k * 5 + int(t * 17)) % 19 == 0 or t > 0.93 else COAT); [fill(w, P(e * (46 + 38 * m), -490 - 84 * m, -480 - 30 * m), P(0.2 * e, 0.2, -1), P(0.4 * e, -1, 0), (70, 16, 86), W.BLUE, "he was enormous", 446, 1130) for m in range(3)]
    [ball(P(0, -560 - 84 * m, -560 - 20 * m), 21, WIG, "he was enormous", 15, 12) for m in range(4)]
    for m in range(4): fl = P(-60 + 40 * m, 640 + 70 * (m % 2), -260); fill(w, fl, P(0, 0, -1), P(0.3 * (-1) ** m, 1, 0), (44, 14, 96), W.BLUE if m % 2 else COAT, "he read in bed with a candle", 446, 1130)
    cd_ = P(-300, 760, -330); tube(w, [cd_ - UP * 60, cd_ + UP * 80], [36, 34], TEA, "he read in bed with a candle", 8, 40); tube(w, [cd_ + UP * 96, cd_ + UP * 150, cd_ + UP * 214], [18, 34, 7], WIG, "he read in bed with a candle", 7, 30, lambda t, k: W.BLUE if t < 0.4 else WIG); disc(cd_ - UP * 74, UP, 84, W.BLUE, "he read in bed with a candle", 36, 16)
    bs = P(-720, -640, -420); man(w, bs, UP, W.unit(P(0.75, 0.3, -0.6)), TEA, 2.3, ((1.1, 1.2), (1.2, 1.7)), 0.1, part="he wrote it down"); hb = bs + UP * 440; hd(hb, 72, P(0.7, 0.35, -0.7), TEA, W.BLUE, "he wrote it down"); [fill(w, bs + P(150 + 60 * i, 250 - 66 * m, -110 - 14 * m), P(0.2, 0.3, -1), UP, (56, 14, 62), W.BLUE if (i + m) % 2 else WIG, "he wrote it down", 446, 1130) for i in (0, 1) for m in range(3)]
    for n in range(16):                                                       # and it was sixteen cups of tea
        c = P(140 + 104 * (n % 6) + 40 * ((n // 6) % 2), -820 + 78 * (n // 6), -690 + 52 * (n % 6) + 20 * (n // 6)); (tube(w, [c, c + UP * 36, c + UP * 62], [26, 46, 52], TEA, "it was sixteen cups of tea", 9, 26, lambda t, k, n=n: W.BLUE if t > 0.66 or (k + n) % 4 == 0 else TEA), disc(c + UP * 56, UP, 34, COAT, "it was sixteen cups of tea", 26, 11)) if np.linalg.norm(c) < 1060 else None
    ho = P(720, -330, -470); ball(ho, (92, 78, 70), COAT, "he had a cat called Hodge", 30, 13, lambda q: W.BLUE if q[1] < -0.5 else COAT); hh = ho + P(-84, 88, -30); ball(hh, 56, COAT, "he had a cat called Hodge", 25, 12, lambda q: W.BLUE if q[2] < -0.8 else COAT); [tube(w, [hh + P(30 * e, 40, 0), hh + P(40 * e, 92, 0)], [21, 7], COAT, "he had a cat called Hodge", 6, 26) for e in (-1, 1)]; tube(w, [ho + P(84, 0, 0), ho + P(150, 60, 20), ho + P(140, 170, 20), ho + P(180, 220, 20)], [23, 21, 19, 11], COAT, "he had a cat called Hodge", 7, 34, lambda t, k: W.BLUE if t > 0.85 else COAT)
    [fill(w, ho + P(-150 + 62 * i, -104, 62 * j), UP, X, (58, 26, 58), W.BLUE if (i + j) % 2 else TEA, "he went out himself to buy it oysters", 446, 1130) for i in range(5) for j in range(-1, 2)]; [disc(ho + P(-170 + 60 * i, -70, -70), P(0, 0.8, -0.6), 28, W.BLUE, "he went out himself to buy it oysters", 20, 14, lambda t: TEA if t < 0.5 else W.BLUE) for i in range(3)]
    for m in range(20): a = 0.62 * m; fill(w, P(860 - 0 * m + math.cos(a) * 60, 560 - 34 * m, -60 + math.sin(a) * 60), P(math.cos(a), 0.2, math.sin(a)), P(-math.sin(a), -0.5, math.cos(a)), (36, 13, 46), W.BLUE if m % 5 == 0 else WIG, "he kept orange peel in his pocket", 446, 1130)
    for x in range(-12, 13): [fill(w, P(x * 92, -880, z * 92), UP, X, (87, 13, 87), W.BLUE if (x + z * 2) % 5 == 0 else TEA if (x + z) % 2 else COAT, "he had to touch every post", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 92, -880, z * 92)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he wrote it down", "he had a cat called Hodge", "he went out himself to buy it oysters", "it was sixteen cups of tea", "he read in bed with a candle", "he kept orange peel in his pocket", "it was very untidy", "his wig was burnt down the front")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "doctor": eye([0, 140, -2050], [0, 20, 0], 78),
    "young man": eye([-760, -160, -1500], [-260, -120, -40], 68),
    "cat": eye([680, -100, -1500], [260, -120, -40], 68),
}
PARTS = {"nucleus": "Books", "membrane": "Script", "cytoplasm": ("Teacup", "even"), "sky": "Streetlamps"}
FLORA = [
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Artichoke", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Musca", "Charge", 4), ("Dryocopus", "Mass", 4), ("Dachshund", "Space", 4), ("Squirrel", "Mass", 3))]
HIVES = []
