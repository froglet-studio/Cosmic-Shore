"""It is under the grass, and it is a book, and it is the best one there is.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhadonlywantedtheoutsideofit"
SEED = 3793
NAME = "They Took the Gold Off It and They Put It Under a Sod"
DESCRIPTION = "There was a book, and it had taken three or four people all their lives. And they had done it on calves, and it was a hundred and eighty five calves. And there was a page that was one letter. And you could look at it for a week. And there was a knot, and it went in and it went out, and it was a man's beard, and he was pulling it, and it was his leg, and there was a cat, and there were two mice, and they had got a biscuit. And there was blue in it from the other side of the world. And somebody had put it in a box, and the box was gold, and it had jewels on. And one night somebody came in at the side door. And he wanted the box. And he did not know what the other thing was. And he got a good way off, and he pulled it. And there was a book left over. And he looked at it, probably. And he had not got a light. And he cut a square of grass, and he folded it back, like a blanket, and he put it in, and he put the grass on the top. And he trod on it. And it rained. And it was two months and twenty nights. And there was a cow, and it stood there. And somebody was cutting turf. And there was a corner. And it was all right. It had lost a bit off the front and a bit off the back, and it was damp. And they carried it home, and nobody said anything. And the gold has not ever been found. And I expect that he sold it, and that he bought a cow."
SUBJECT = "The Book of Kells, stolen in 1007 from the stone church at Kells for its gold cover and found under a sod two months and twenty nights later."
ORIGIN = {
    "maker": "four people who never signed it",
    "today": "there is a cow standing on it",
    "needs": "the gold bit, somebody has got it",
}
KNOT, GRASS, GOLD = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # there was a knot, and it went in and it went out, and it goes all the way round
    M = 420
    for st, (C_, ph0) in enumerate(((KNOT, 0.0), (GOLD, math.tau / 3), (KNOT, 2 * math.tau / 3))):
        prev = None
        def pt(u): a = math.tau * u; return P(math.cos(a) * (610 + 92 * math.sin(8 * a + ph0)), math.sin(a) * (610 + 92 * math.sin(8 * a + ph0)) + 60, -90 + 46 * math.cos(16 * a + 2 * ph0))
        for i in range(96):
            u = (i + 0.5) / 96; q = pt(u); d = W.unit(pt(u + 0.004) - pt(u - 0.004)); L = np.linalg.norm(pt(u + 0.5 / 96) - pt(u - 0.5 / 96)); sd = W.unit(np.cross(d, Z)); [fill(w, q + sd * 25 * e, -Z, d, (22, 14, L * 0.92), C_ if e else W.BLUE, "there was a knot and it went in and it went out", 446, 1130) for e in (-1, 0, 1)]
    # and it had a square round it, and every bit of the edge is different
    for n in range(4):
        d = (X, UP, -X, -UP)[n]; o = (UP, -X, -UP, X)[n]
        for i in range(-7, 8):
            q = o * 830 + d * 108 * i + UP * 60 - Z * 40
            if np.linalg.norm(q) > 1085 or (n == 2 and True): continue
            fill(w, q, -Z, d, (96, 13, 99), W.BLUE if i % 3 == 0 else GOLD if i % 2 else KNOT, "there was a page that was one letter", 446, 1130); fill(w, q - Z * 15, -Z, W.unit(d + o), (34, 11, 34), GRASS if i % 2 else GOLD, "there was a page that was one letter", 446, 1130)
    # there was a cat, and there were two mice, and they had got a biscuit
    c = P(-560, 640, -300); f = W.unit(P(1, -0.3, -0.2)); ball(c, P(74, 44, 44), GOLD, "there was a cat and there were two mice", 28, 10); ball(c + f * 84 + UP * 34, 38, GOLD, "there was a cat and there were two mice", 18, 9); [fill(w, c + f * 84 + UP * 78 + Z * 20 * e, Z, UP, (18, 10, 28), W.BLUE, "there was a cat and there were two mice", 446, 1130) for e in (-1, 1)]; tube(w, [c - f * 74, c - f * 130 + UP * 50, c - f * 100 + UP * 110], [13, 11, 7], GOLD, "there was a cat and there were two mice", 5, 32)
    for e in (-1, 1): m0 = P(560 + 90 * e, 660, -300); ball(m0, P(36, 24, 24), GRASS, "there was a cat and there were two mice", 16, 9); ball(m0 - X * 40 * e + UP * 8, 17, GRASS, "there was a cat and there were two mice", 11, 8); tube(w, [m0 + X * 36 * e, m0 + X * 80 * e + UP * 20, m0 + X * 110 * e], [6, 5, 4], W.BLUE, "there was a cat and there were two mice", 4, 26)
    disc(P(560, 660, -320), -Z, 34, W.BLUE, "they had got a biscuit", 17, 13)
    # he cut a square of grass and he folded it back like a blanket, and he put it in
    for i in range(-8, 9):
        for j_ in range(-1, 5):
            x = 112 * i; z = -760 + 112 * j_ * 1.0; q = P(x, -640 + 14 * math.sin(2 * i + j_), z)
            if (abs(x) < 300 and -700 < z < -350) or np.linalg.norm(q) > 1100: continue
            fill(w, q, W.unit(UP + 0.08 * P(math.sin(3 * i), 0, math.cos(2 * j_))), X, (104, 14, 104), W.BLUE if (i * 2 + j_) % 9 == 0 else GRASS, "they put it under a sod", 446, 1130)
    for i in range(-2, 3):
        for m in range(5): v = math.radians(4 + 33 * m); q = P(112 * i, -640 + 150 * math.sin(v) + 14 * m, -330 + 150 - 150 * math.cos(v) + 30 * m); fill(w, q, W.unit(P(0, math.cos(v), -math.sin(v)) * -1), X, (104, 14, 82), KNOT if i % 2 else GOLD, "he folded it back like a blanket", 446, 1130); fill(w, q + W.unit(P(0, -math.cos(v), math.sin(v))) * 26, W.unit(P(0, -math.cos(v), math.sin(v))), X, (104, 13, 82), GRASS, "he folded it back like a blanket", 446, 1130)
    for i in range(24): a = math.tau * i / 24; q = P(300 * max(-1, min(1, 1.4 * math.cos(a))), -720, -525 + 185 * max(-1, min(1, 1.4 * math.sin(a)))); fill(w, q, W.unit(P(-math.cos(a), 0, -math.sin(a))), UP, (72, 11, 118), GOLD if i % 2 else GRASS, "he folded it back like a blanket", 446, 1130)
    # there was a book left over
    c = P(0, -720, -560)
    for e in (-1, 1):
        for i in range(4):
            for j_ in range(4): x = (30 + 58 * i) * e; q = c + P(x, 44 * math.sin((i + 0.6) / 4 * 2.4), -84 + 58 * j_); fill(w, q, W.unit(UP - X * e * 0.5 * math.cos((i + 0.6) / 4 * 2.4)), X, (53, 13, 54), W.BLUE if i in (0, 3) or j_ in (0, 3) else (KNOT if e < 0 else GOLD), "there was a book left over", 446, 1130)
        [fill(w, c + P((40 + 60 * i) * e, -28, 4), UP, X, (232, 12, 56), KNOT, "there was a book left over", 446, 1130) for i in range(4)]
    # and there was a cow, and it stood there
    b = P(560, -640, -480); beast(w, b + UP * 0, UP, W.unit(P(-0.85, 0, -0.5)), W.BLUE, 1.25, neck=(60, 26), ears=26, nose=44, part="there was a cow and it stood there", trim=KNOT); bf = W.unit(P(-0.85, 0, -0.5)); [fill(w, b + UP * 190 + bf * (40 - 70 * i) + np.cross(UP, bf) * -66 * 1, np.cross(UP, bf), bf, (62, 14, 54), KNOT, "there was a cow and it stood there", 446, 1130) for i in range(2)]
    # somebody was cutting turf
    b = P(-620, -640, -480); g = W.unit(P(0.8, 0, -0.5)); man(w, b, UP, g, KNOT, 1.4, ((1.0, 1.0), (1.0, 1.5)), 0.6, part="somebody was cutting turf"); hd(b + UP * 274, 46, g, W.BLUE, GOLD, "somebody was cutting turf"); sp = b + g * 120; rod(sp + UP * 260, sp + UP * 60, 17, W.BLUE, "somebody was cutting turf", 48); fill(w, sp + UP * 24, W.unit(g), UP, (62, 13, 84), GOLD, "somebody was cutting turf", 446, 1130); [fill(w, P(-820 + 30 * (m % 2), -600 + 42 * m, -330), UP, X, (86, 34, 130), GRASS if m % 2 else W.BLUE, "somebody was cutting turf", 446, 1130) for m in range(4)]
    for r in range(4): R = 560 + 118 * r; k = round(math.pi * R / 120); [fill(w, P(math.cos(a) * R, -640 + 40 * r + 30 * math.sin(4 * a), math.sin(a) * R), W.unit(P(-0.25 * math.cos(a), 1, -0.25 * math.sin(a))), P(-math.sin(a), 0, math.cos(a)), (112, 13, math.pi * R / k * 0.92), W.BLUE if (n * 2 + r) % 9 == 0 else GRASS, "they put it under a sod", 446, 1130) for n in range(k) for a in [math.pi * (n + 0.5) / k] if math.sin(a) * R > 0]
    for i in range(60): a = i * 2.39996; x = 780 * math.cos(a); z = -500 + 230 * math.sin(a); (fill(w, P(x, -600, z), W.unit(P(math.cos(3 * i), 0, math.sin(3 * i))), W.unit(P(0.3 * math.sin(i), 1, 0)), (15, 9, 58), GRASS, "they put it under a sod", 446, 1130) if abs(x) > 330 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a book left over", "there was a cow and it stood there", "somebody was cutting turf", "there was a cat and there were two mice")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "book": eye([0, -250, -1650], [0, -640, -540], 44),
    "cow": eye([650, -300, -1650], [520, -520, -480], 42),
    "cat": eye([0, 700, -1650], [0, 500, -300], 62),
}
PARTS = {"nucleus": "Meander", "membrane": "Knotwork", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Alucita", "Charge", 4), ("Lacewing", "Space", 3), ("MoleCricket", "Mass", 4), ("Gallus", "Time", 4), ("Spirobranchus", "Mass", 4))]
HIVES = []
