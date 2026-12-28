"""It is a present for a king and it has got birds in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwentoffbyitselffourtimesadayandhehadtofinishit"
SEED = 3724
NAME = "He Had to Do It With His Back to the King and It Was Rude"
DESCRIPTION = "The queen of England wanted to give the sultan something, and he had got everything. So she had an organ made. And it was as tall as a house, and it played by itself, and it had a clock on it, and there were trumpeters, and they put up their trumpets, and there was a holly bush on the top, and it was full of blackbirds. And the man who made it was a blacksmith's son from up north, and he had to go with it, and it was six months in a ship. And they opened the boxes. And the glue had all melted, and the pipes were bent. And everybody said, oh dear. And he mended it. And the sultan came in, and he sat down in his big chair, and there were four hundred people behind him and none of them could speak. And it struck. And it rang the bells, and it played a tune, and the trumpets went up, and then the holly bush shook, and all of the blackbirds sang and flapped their wings. And the sultan said, is there anybody who can play it with his hands. And there was only him. And it was so close that he had to stand with his back to the king, and you got your head cut off for that. And the king leaned over to see his fingers, and he gave him a push. And he thought, that is my head. And he played it all the way to the end. And he got a bag of gold for it. And he ran all the way back to the boat."
SUBJECT = "Thomas Dallam's mechanical organ clock, sent by Queen Elizabeth to Sultan Mehmed III at Constantinople in 1599, with a holly bush of singing birds."
ORIGIN = {
    "maker": "a blacksmith's son, from up north",
    "today": "four times a day",
    "needs": "a push, and he thought that is my head",
}
PIPES, SULTAN, HOLLY = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # it was as tall as a house and it played by itself, and the core is where the clock is
    N = 27
    for n in range(N):
        a = math.radians(-22 + 224 * n / (N - 1)); o = P(math.cos(a), 0, math.sin(a)); R1 = 690; hh = 500 + 260 * abs(math.sin(3 * math.pi * n / (N - 1))); r_ = 38
        for m in range(9):
            y = -330 + hh * (m + 0.5) / 9
            for z_ in range(6): v = math.tau * z_ / 6 + a; p = P(math.cos(v), 0, math.sin(v)); (fill(w, o * R1 + p * r_ + UP * y, p, UP, (37, 10, hh / 9 * 0.93), W.BLUE if m == 1 or (m == 8) else PIPES, "the pipes were bent and he mended them", 446, 1130) if p @ o < 0.6 else None)
        tube(w, [o * R1 - UP * 420, o * R1 - UP * 335], [16, 38], W.BLUE, "the pipes were bent and he mended them", 6, 44)
    for r in range(3): R = 560 + 100 * r; [fill(w, P(math.cos(a) * R, -430 - 16 * r, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (94, 16, math.radians(228 / 24) * R * 0.92), W.BLUE if n % 6 == 0 else HOLLY if r == 1 else SULTAN, "she had an organ made", 446, 1130) for n in range(24) for a in [math.radians(-24 + 228 * (n + 0.5) / 24)]]
    # a clock round the middle of it
    for n in range(48): v = math.tau * n / 48; o = X * math.cos(v) + UP * math.sin(v); (fill(w, o * 560 - Z * 40, -Z, o, (66, 14, 74), SULTAN if n % 4 else W.BLUE, "it had a clock on it", 446, 1130) if True else None)
    for n in range(12): v = math.tau * n / 12; o = X * math.cos(v) + UP * math.sin(v); ball(o * 640 - Z * 60, 28, PIPES, "it had a clock on it", 17, 10)
    # there were trumpeters and they put up their trumpets
    for e in (-1, 1):
        b = P(760 * e, 130, -250); g = W.unit(P(0.5 * e, 0, -0.85)); fill(w, b - UP * 14, UP, g, (190, 26, 190), W.BLUE, "there were trumpeters", 446, 1130); tube(w, [b - UP * 30, b - UP * 190, b - UP * 420], [84, 34, 40], SULTAN, "there were trumpeters", 9, 50); man(w, b, UP, g, SULTAN, 1.5, ((1.5, 2.5), (1.5, 2.3)), 0.0, part="there were trumpeters"); h = b + UP * 294; hd(h, 50, W.unit(g + UP * 0.5), W.BLUE, HOLLY, "there were trumpeters"); d = W.unit(g + UP * 0.75); tube(w, [h + d * 56, h + d * 180, h + d * 230, h + d * 262], [11, 15, 34, 62], PIPES, "there were trumpeters", 8, 40)
    # there was a holly bush on the top, and it was full of blackbirds, and they flapped
    c = P(0, 760, 60)
    for i, q in enumerate(W.fibonacci(190)): z_ = q * P(330, 170, 260); n_ = W.unit(q / P(330, 170, 260)); t = W.tangent_pair(n_)[i % 2]; (fill(w, c + z_, W.unit(n_ + 0.4 * t), t, (42, 9, 82), W.BLUE if i % 9 == 0 else HOLLY, "there was a holly bush on the top", 446, 1130), ball(c + z_ * 1.1, 17, PIPES, "there was a holly bush on the top", 12, 8) if i % 8 == 3 else None) if np.linalg.norm(c + z_ * 1.1) < 1080 else None
    for n in range(8):
        v = math.tau * n / 8 + 0.35; q = c + P(math.cos(v) * 400, 60 + 40 * (n % 2), math.sin(v) * 330); d = W.unit(P(math.cos(v), 0.15, math.sin(v))); s_ = W.unit(np.cross(UP, d))
        if np.linalg.norm(q) > 1010: continue
        tube(w, [q - d * 66, q - d * 20, q + d * 34, q + d * 56], [12, 33, 27, 18], SULTAN, "it was full of blackbirds", 7, 34); tube(w, [q + d * 56 + UP * 12, q + d * 96 + UP * 16], [14, 4], PIPES, "it was full of blackbirds", 5, 34); [fill(w, q + s_ * (40 + 46 * m) * e + UP * (20 + 26 * m), W.unit(UP - s_ * 0.5 * e), s_, (58 - 14 * m, 9, 48), W.BLUE if m else SULTAN, "it was full of blackbirds", 446, 1130) for e in (-1, 1) for m in range(2)]
    # it was so close that he had to stand with his back to the king
    b = P(60, -690, -500); g = P(0, 0, 1); man(w, b, UP, g, HOLLY, 1.7, ((1.3, 1.1), (1.3, 1.1)), 0.0, part="he had to stand with his back to the king"); hd(b + UP * 333, 56, g, W.BLUE, PIPES, "he had to stand with his back to the king")
    for r in range(2): [fill(w, b + P(-230 + 42 * i, 170 + 34 * r, 150 + 60 * r), W.unit(UP - Z * 0.2), Z, (38, 15, 60), W.BLUE if (i + r) % 3 else SULTAN, "is there anybody who can play it with his hands", 446, 1130) for i in range(12)]
    [fill(w, P(84 * i, -712, -900 + 84 * j_), UP, X, (80, 10, 80), W.BLUE if (i + j_) % 4 == 0 else (HOLLY, SULTAN, PIPES)[max(abs(i), abs(j_ - 5)) % 3], "the carpet and you could not hear him walk", 446, 1130) for i in range(-6, 7) for j_ in range(0, 8) if np.linalg.norm(P(84 * i, -712, -900 + 84 * j_)) < 1100]
    c = P(-270, -600, -720); g = W.unit(P(0.5, 0, 0.8)); s_ = np.cross(UP, g); [fill(w, c + s_ * 62 * i + UP * (62 * j_) - g * 120, g, UP, (58, 15, 58), W.BLUE if abs(i) == 2 else PIPES, "the sultan sat down in his big chair", 446, 1130) for i in range(-2, 3) for j_ in range(5)]; [fill(w, c + s_ * 62 * i + g * 62 * j_, UP, g, (58, 15, 58), PIPES, "the sultan sat down in his big chair", 446, 1130) for i in range(-2, 3) for j_ in range(-1, 2)]
    sit(w, c + UP * 16, g, SULTAN, 1.7, ((1.4, 1.2), (0.6, 0.3)), "the sultan sat down in his big chair"); h = c + UP * 226; hd(h, 58, g, W.BLUE, W.BLUE, "the sultan sat down in his big chair"); tube(w, [h + UP * 34, h + UP * 70, h + UP * 120, h + UP * 150], [66, 96, 82, 30], HOLLY, "the sultan sat down in his big chair", 11, 36, lambda t, k: W.BLUE if k % 2 else HOLLY)
    # there were four hundred people behind him and none of them could speak
    for r in range(2):
        for n in range(7): a = math.radians(-90 + (n - 3) * 17 + 8 * r); R = 900 + 60 * r; q = P(math.cos(a) * R, -640 - 80 * r + (60 if abs(n - 3) > 1 else -60), math.sin(a) * R * 0.86); (tube(w, [q - UP * 130, q - UP * 40], [44, 34], HOLLY if (n + r) % 2 else SULTAN, "none of them could speak", 8, 44), ball(q, 34, W.BLUE, "none of them could speak", 19, 9), tube(w, [q + UP * 24, q + UP * 60], [44, 26], SULTAN if (n + r) % 2 else HOLLY, "none of them could speak", 8, 34)) if np.linalg.norm(q - UP * 130) < 1120 and abs(n - 3) > 1 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had to stand with his back to the king", "the sultan sat down in his big chair", "it was full of blackbirds", "there were trumpeters")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "organ": eye([60, 140, -2250], [0, 0, 0], 76),
    "back": eye([700, -450, -1700], [-50, -560, -480], 58),
    "bush": eye([-700, 1100, -1100], [0, 640, 0], 66),
}
PARTS = {"nucleus": "Clocks", "membrane": "Birdcages", "cytoplasm": ("Note", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Velociraptor", "Time", 2), ("Carnotaurus", "Mass", 2), ("Agapornis", "Space", 4), ("Corythosaurus", "Charge", 2), ("Cucumaria", "Charge", 4))]
HIVES = []
