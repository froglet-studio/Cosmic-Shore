"""They were after a hare and they came round the corner.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewasavillageinitandnobodyhadsaid"
SEED = 3864
NAME = "It Was the Biggest One There Was and They Put a Pub in It"
DESCRIPTION = "He was out with his friends on horses and there was a hare. They went through a village and he stopped, and all the others went on. There was a great big bank all the way round and a ditch, and there were stones as big as sheds standing in a ring, and there were houses in the middle, and somebody had got a stone in his garden wall. He said has anybody noticed this. They said that they had always been there. He told the king about it and the king came to look, and he said it beats the other one like a cathedral beats a church. They still have the pub. You can put your hand on the stones and there is one that is a chair."
SUBJECT = "John Aubrey discovers Avebury henge stone circle while hunting in January 1649, village inside the stones, bank and ditch, sarsen stones, Charles the Second, Red Lion pub"
ORIGIN = {
    "maker": "a man called John who had come out to look for a hare",
    "today": "it is there, it has always been there",
    "needs": "one with a hole in it like a chair, you can sit in it",
}
VILLAGE, STONE, GRASS = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # they are as big as sheds and they are standing up, and nobody had said
    def stone(c, H, wd, dp, lean, C, part, seed):
        ax = W.unit(UP + lean); s0 = P(1, 0, 0) if abs(c[0]) < 30 else W.unit(np.cross(UP, W.unit(P(c[0], 0, c[2])))); s1 = W.unit(s0 - ax * (s0 @ ax)); n1 = np.cross(ax, s1); rows = max(3, round(H / 66))
        for r in range(rows):
            t = (r + 0.5) / rows; pf = (0.62 + 0.55 * math.sin(math.pi * (0.18 + 0.62 * t))) * (1 + 0.07 * math.sin(seed + 3 * r)); k = max(8, round(math.pi * (wd + dp) * pf / 66))
            for n in range(k):
                b = math.tau * (n + 0.5 * (r % 2)) / k; q = c + ax * H * t + s1 * wd * pf * math.cos(b) + n1 * dp * pf * math.sin(b); nn = W.unit(s1 * math.cos(b) / wd + n1 * math.sin(b) / dp); al = W.unit(ax - nn * (ax @ nn)); L = math.tau * math.sqrt((wd * wd * math.sin(b) ** 2 + dp * dp * math.cos(b) ** 2)) * pf / k
                (fill(w, q, nn, al, (max(L * 0.88, 15), 12, H / rows * 0.90), W.BLUE if (n * 5 + r * 3 + int(seed)) % 9 == 0 else C, part, 446, 1130) if 455 < np.linalg.norm(q) < 1105 else None)
        for n in range(6): b = math.tau * n / 6; q = c + ax * (H + 4) + (s1 * wd * math.cos(b) + n1 * dp * math.sin(b)) * 0.40; (fill(w, q, ax, W.unit(-s1 * math.sin(b) + n1 * math.cos(b)), (wd * 0.42, 12, wd * 0.42), W.BLUE if n % 3 == 0 else C, part, 446, 1130) if np.linalg.norm(q) < 1105 else None)
    stone(P(-700, -640, 60), 1080, 205, 100, P(0.09, 0, 0), STONE, "there were stones as big as sheds", 1)
    stone(P(690, -640, 60), 900, 160, 105, P(-0.13, 0, 0), STONE, "there were stones as big as sheds", 4)
    for i in range(11): a = math.radians(22 + 13.6 * i); R = 860; stone(P(math.cos(a) * R, -560, math.sin(a) * R), 330 + 210 * ((i * 0.618) % 1), 92 + 30 * ((i * 0.7549) % 1), 60, P(0.12 * math.sin(i), 0, 0), STONE if i % 3 else VILLAGE, "they were all standing in a ring", i)
    for (x, z, H, s_) in ((-560, -560, 210, 7), (610, -480, 250, 9), (-340, -740, 150, 2), (400, -720, 130, 5)): stone(P(x, -760, z), H, 74, 48, P(0.1 * math.sin(s_), 0, 0), STONE, "they were all standing in a ring", s_)
    # there is a great big bank and a ditch
    for r in range(5):
        R = 470 + 86 * r; y = (-800, -806, -840, -780, -700)[r]; k = round(math.tau * R / 90); [fill(w, q, W.unit(UP + P(math.cos(a), 0, math.sin(a)) * (0, 0.1, -0.3, -0.7, -0.5)[r]), P(-math.sin(a), 0, math.cos(a)), (94, 11, math.tau * R / k * 0.9), W.BLUE if (n * 2 + r) % 9 == 0 else GRASS if r != 2 else STONE, "there was a big bank all the way round", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] for q in [P(math.cos(a) * R, y, math.sin(a) * R)] if np.linalg.norm(q) < 1125]
    for r in range(5): R = 60 + 84 * r; k = max(6, round(math.tau * R / 86)); [fill(w, P(math.cos(a) * R, -800, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (78, 10, math.tau * R / k * 0.9), W.BLUE if n % 6 == 0 else GRASS, "there was a village in it", 446, 1130) for n in range(k) for a in [math.tau * n / k]]
    # there were houses in the middle of it, and one of them was the pub
    for i, (x, z, S, C) in enumerate(((-250, -430, 1.0, VILLAGE), (-20, -560, 1.35, VILLAGE), (250, -400, 0.95, VILLAGE), (-120, -200, 0.9, VILLAGE), (170, -120, 0.9, VILLAGE))):
        for (d_, L) in ((-Z, 1.3), (X, 1.0), (Z, 1.3), (-X, 1.0)):
            t_ = P(-d_[2], 0, d_[0]); [fill(w, P(x, -768 + 50 * S * r, z) + d_ * (62 if abs(d_[2]) > 0.5 else 82) * S + t_ * j_ * 50 * S, d_, UP, (46 * S, 11, 45 * S), W.BLUE if (r == 1 and j_ != 0) or (r == 0 and j_ == 0 and d_[2] < 0) else C, "there was a village in it", 446, 1130) for r in range(2) for j_ in (-1, 0, 1) if abs(d_[2]) > 0.5 or j_ != 1]
        for e in (-1, 1): [fill(w, P(x + 58 * S * j_, -668 * 1.0 + (S - 1) * 90 + 30 * S - 32 * S * m, z + e * (24 + 40 * m) * S), W.unit(P(0, 0.9, e)), X, (47 * S, 13, 54 * S), W.BLUE if m == 1 and j_ % 2 else STONE, "there was a village in it", 446, 1130) for j_ in (-1, 0, 1) for m in range(2)]
        for m in range(2): fill(w, P(x + 72 * S, -610 + 40 * m + (S - 1) * 120, z), X, UP, (26 * S, 26 * S, 36), VILLAGE if i != 1 else STONE, "there was a village in it", 446, 1130)
    c = P(-175, -640, -640); rod(c + UP * -140, c + UP * 70, 14, STONE, "they put a pub in it", 50); [fill(w, c + P(46, 34 - 30 * r, 0), -Z, X, (27, 13, 78), W.BLUE if r == 1 else STONE, "they put a pub in it", 446, 1130) for r in range(3)]
    # they were after a hare and they all went on, and he stopped
    for i in range(3):
        a = math.radians(222 + 27 * i); c = P(math.cos(a) * 845, -676, math.sin(a) * 845); f = W.unit(P(-math.sin(a), 0, math.cos(a))); beast(w, c, UP, f, (STONE, VILLAGE, STONE)[i], 0.62, legs=96, neck=(66, 86), ears=20, nose=48, tail=((-24, -6), (-40, -50)), part="the other ones all went on"); man(w, c + UP * 96, UP, f, (VILLAGE, GRASS, VILLAGE)[i], 0.62, ((1.0, 1.1), (0.9, 0.9)), 0.7, part="the other ones all went on"); hd(c + UP * 218, 22, f, W.BLUE, VILLAGE, "the other ones all went on", False)
    a = math.radians(312); c = P(math.cos(a) * 850, -650, math.sin(a) * 850); f = W.unit(P(-math.sin(a), 0, math.cos(a))); ball(c + UP * 40, P(30, 28, 30), VILLAGE, "there was a hare", 20, 10); ball(c + f * 44 + UP * 66, P(20, 20, 20), VILLAGE, "there was a hare", 15, 9); [rod(c + f * 40 + UP * 82, c + f * (14 + 10 * e) + UP * 150, 12, W.BLUE, "there was a hare", 36) for e in (-1, 1)]; [rod(c + f * g * 34 + UP * 24, c + f * g * 84 + UP * -4, 11, VILLAGE, "there was a hare", 36) for g in (-1, 1)]
    c = P(120, -792, -760); f = W.unit(P(-0.2, 0, 1)); man(w, c, UP, f, STONE, 1.15, ((0.7, 2.2), (0.9, 1.9)), 0.1, part="he said has anybody noticed this"); hd(c + UP * 225, 33, f, W.BLUE, STONE, "he said has anybody noticed this", True); [fill(w, c + UP * (264 + 20 * m), UP, f, (54 if m else 90, 18, 54 if m else 90), STONE, "he said has anybody noticed this", 446, 1130) for m in range(2)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he said has anybody noticed this", "there was a hare", "the other ones all went on", "they put a pub in it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "ring": eye([0, 250, -1950], [0, -60, 0], 66),
    "village": eye([300, -150, -1700], [0, -700, -300], 46),
    "over": eye([-900, 700, -1300], [0, -350, 0], 58),
}
PARTS = {"nucleus": "Meander", "membrane": "Birdcages", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clubmoss", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.43},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Kentrosaurus", "Time", 2), ("Protoceratops", "Space", 2), ("Rootvole", "Time", 3), ("Dimetrodon", "Charge", 2), ("Pachycephalosaurus", "Mass", 2))]
HIVES = []
