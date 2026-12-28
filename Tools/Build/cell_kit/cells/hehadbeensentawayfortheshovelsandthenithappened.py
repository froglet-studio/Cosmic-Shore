"""It is all ice, and he is telling them that it is lovely.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadbeensentawayfortheshovelsandthenithappened"
SEED = 3798
NAME = "He Said That People Would Come if It Had a Nice Name"
DESCRIPTION = "There was a man with a red beard, and he had been told to go away. And it was about some shovels. He had lent a man some shovels, or they were bits of a bed, and he had asked for them back, and it had ended up with some people being dead. And he had to go for three years. And he had heard that somebody had been blown past something, once, on the left. So he went that way. And it was there. And it was very big. And it was ice. It was ice right down to the edge, and it was two miles thick in the middle, and it had bits falling off. And he went round the bottom of it. And there was one place, up a long inlet, and it was a bit green, if you went in July. And there was a flower. And he sat on a rock and he had a think. And he went home, and he stood up on a bench. And they said, what is it like. And he said, it is called Greenland. And he did not say anything else for a bit. And they said, oh. And they looked at where they lived, and that was called Iceland, and it was raining. And they got twenty five boats, and they put the cows in, and their grandmothers, and the bed. And eleven of them got lost or went back. And fourteen got there. And they came round the corner. And nobody said anything. And there was an old lady, and she had a spade. And she looked at it, all the way up and all the way down. And she said, where do you want these cabbages?"
SUBJECT = "Erik the Red naming Greenland so that settlers would come, and the fleet of twenty-five ships from Iceland in about 985."
ORIGIN = {
    "maker": "a man with a red beard, and it was about some shovels",
    "today": "nobody has said anything yet",
    "needs": "some cabbages, she has only brought four",
}
SHIPS, ICE, BEARD = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # it was ice right down to the edge, and it is all round
    for n in range(34):
        a = math.radians(-34 + 248 * n / 33); o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a))
        for row in range(3):
            R = 640 + 132 * row + 40 * math.sin(3.3 * n + row); H = 300 + 250 * row + 130 * math.sin(1.9 * n + 2 * row) + 90 * math.sin(4.3 * n); 
            for m in range(int(max(2, H / 118))):
                q = o * R + UP * (-620 + 118 * m) + t * 12 * math.sin(5 * m + n); (fill(w, q, W.unit(-o + t * 0.35 * math.sin(2.7 * n + m) + UP * 0.12), UP, (math.radians(248 / 33) * R * 0.94, 7, 112), W.BLUE if (m + 1) * 118 > H - 90 or (n + 2 * m + row) % 5 == 0 else ICE, "it was ice right down to the edge", 446, 1130) if 500 < np.linalg.norm(q) < 1080 else None)
            if row and n % 3 == 0: q = o * R + UP * (-560 + 118 * int(max(2, H / 118))); (tube(w, [q, q + UP * 90, q + UP * 170], [46, 28, 6], ICE, "it was ice right down to the edge", 5, 56, lambda t_, k: W.BLUE if k == 1 else ICE) if np.linalg.norm(q + UP * 170) < 1080 else None)
    for i in range(6): c = P(-330 + 620 * ((i * 0.618) % 1) * (1 if i % 2 else -1), 0, 0); a = math.radians(-150 + 24 * i); c = P(math.cos(a) * 760, -690, math.sin(a) * 760) ; (tube(w, [c - UP * 30, c + UP * 40, c + P(20, 120, 0)], [70, 56, 8], ICE, "it had bits falling off", 6, 50, lambda t_, k: W.BLUE if k % 3 == 0 else ICE) if i in (0, 5) else None)
    # and they got twenty five boats, and they put the cows in, and their grandmothers
    def ship(c, d, k_, part, sail=True):
        d = W.unit(d); s_ = np.cross(UP, d)
        for i in range(9):
            u = (i + 0.5) / 9 * 2 - 1; hw = 74 * k_ * math.sqrt(max(0.04, 1 - abs(u) ** 2.4)); lf = 80 * k_ * abs(u) ** 3; q = c + d * u * 250 * k_ + UP * lf; [fill(w, q + s_ * hw * z * (1 - 0.18 * m) + UP * (54 - 36 * m) * k_, W.unit(s_ * z - UP * 0.25 * m + d * u * 0.4), d, (33 * k_, 12, 52 * k_), W.BLUE if m == 1 else SHIPS, part, 446, 1130) for z in (-1, 1) for m in range(2)]; (disc(q + s_ * (hw + 16) * z + UP * 58 * k_, s_ * z, 24 * k_, (BEARD, W.BLUE)[i % 2], part, 15 * k_, 9) if False else None)
            [fill(w, q + s_ * (hw + 15) * z + UP * 60 * k_, s_ * z, UP, (40 * k_, 10, 40 * k_), BEARD if i % 2 else W.BLUE, part, 446, 1130) for z in (-1, 1)] if 0 < i < 8 else None; fill(w, q + UP * 6 * k_, UP, d, (hw * 1.5, 11, 52 * k_), SHIPS, part, 446, 1130)
        for e in (-1, 1): tube(w, [c + d * 250 * k_ * e + UP * 90 * k_, c + d * 296 * k_ * e + UP * 170 * k_, c + d * 280 * k_ * e + UP * 240 * k_, c + d * 316 * k_ * e + UP * 262 * k_], [20 * k_, 16 * k_, 14 * k_, 9 * k_], BEARD if e > 0 else SHIPS, part, 6, 36 * k_)
        if sail:
            rod(c + UP * 20 * k_, c + UP * 390 * k_, 17 * k_, SHIPS, part, 52); [fill(w, c + UP * (150 + 58 * m) * k_ + s_ * 58 * j_ * k_ + d * (26 - 9 * abs(j_)) * k_, W.unit(d + s_ * 0.14 * j_), UP, (54 * k_, 9, 54 * k_), W.BLUE if j_ % 2 == 0 else SHIPS, part, 446, 1130) for m in range(4) for j_ in range(-2, 3) if np.linalg.norm(c + UP * (150 + 58 * m) * k_ + s_ * 58 * j_ * k_) > 480]
    ship(P(-560, -690, -470), P(0.8, 0, 0.35), 0.95, "they got twenty five boats"); ship(P(-60, -870, -420), P(1, 0, 0.1), 0.8, "they got twenty five boats", False) if False else None; ship(P(600, -690, -440), P(-0.8, 0, 0.35), 0.95, "they got twenty five boats")
    for n in range(7): a = math.radians(16 + 24.7 * n); ship(P(math.cos(a) * 520, -640, math.sin(a) * 520), P(-math.sin(a), 0, math.cos(a)), 0.55, "they got twenty five boats")
    # he stood up on a bench, and he said, it is called Greenland
    b = P(-120, -700, -640); [fill(w, P(-120 + 74 * i, -716, -640 + 60 * j_), UP, X, (68, 18, 55), BEARD if (i + j_) % 3 else W.BLUE, "he stood up on a bench", 446, 1130) for i in (-1, 0, 1) for j_ in (0, 1)]; [rod(P(-120 + 90 * e, -730, -610), P(-120 + 100 * e, -850, -610), 20, BEARD, "he stood up on a bench", 44) for e in (-1, 1)]
    g = W.unit(P(0.25, 0, -1)); s_ = np.cross(UP, g); man(w, b, UP, g, SHIPS, 1.85, ((0.5, 2.0), (0.5, 2.0)), 0.2, part="he said that it was called Greenland"); h = b + UP * 363; hd(h, 60, g, W.BLUE, BEARD, "he said that it was called Greenland", True); [fill(w, h + g * (62 - 4 * m) + s_ * 26 * j_ * (1 - m / 7) - UP * (30 + 32 * m), W.unit(g + s_ * 0.3 * j_), UP, (25, 16, 30), BEARD, "he had a red beard", 446, 1130) for m in range(5) for j_ in (-2, -1, 0, 1, 2)]; [fill(w, h + UP * (62 + 15 * i), UP, X, (104 - 34 * i, 14, 104 - 34 * i), BEARD if i % 2 else SHIPS, "he said that it was called Greenland", 446, 1130) for i in range(3)]
    # and there was a flower
    c = P(230, -770, -650); [fill(w, c + P(52 * i, 10 * math.cos(i), 46 * j_), W.unit(UP + 0.2 * P(math.sin(i), 0, math.cos(j_))), X, (50, 16, 44), ICE if (i + j_) % 2 else W.BLUE, "it was a bit green and there was a flower", 446, 1130) for i in range(-1, 2) for j_ in range(-1, 2)]; tube(w, [c + UP * 12, c + UP * 90, c + P(10, 170, 0)], [10, 9, 8], ICE, "it was a bit green and there was a flower", 5, 40); ball(c + P(10, 190, -8), 17, W.BLUE, "it was a bit green and there was a flower", 11, 9); [fill(w, c + P(10, 190, 0) + P(math.cos(v), math.sin(v), 0) * 48, W.unit(P(0, 0.1, -1)), P(math.cos(v), math.sin(v), 0), (34, 11, 48), BEARD, "it was a bit green and there was a flower", 446, 1130) for v in np.linspace(0, math.tau, 7, endpoint=False)]; [fill(w, c + P(34 * e, 70, 0), W.unit(P(0.3 * e, 1, -0.6)), X, (24, 9, 52), ICE, "it was a bit green and there was a flower", 446, 1130) for e in (-1, 1)]
    # there was an old lady, and she had a spade
    b = P(420, -840, -620); g = W.unit(P(-0.35, 0, -1)); s_ = np.cross(UP, g); [[fill(w, b + UP * (24 + 44 * m) + P(math.cos(v), 0, math.sin(v)) * R, W.unit(P(math.cos(v), 0.35, math.sin(v))), UP, (math.tau * R / 10 * 0.88, 11, 41), W.BLUE if m == 1 else SHIPS, "she said where do you want these cabbages", 446, 1130) for v in np.linspace(0, math.tau, 10, endpoint=False)] for m, R in enumerate((94, 84, 72, 60, 44))]; h = b + UP * 276; hd(h, 43, W.unit(g + UP * 0.3), W.BLUE, SHIPS, "she said where do you want these cabbages", True); rod(b + s_ * 110 + UP * 10, b + s_ * 110 + UP * 250, 15, BEARD, "she had a spade", 48); fill(w, b + s_ * 110 + UP * 274, g, UP, (56, 13, 64), W.BLUE, "she had a spade", 446, 1130)
    for i in range(4): c = b + g * 90 + P(-110 + 74 * i, 30, -10 * (i % 2)); ball(c, 32, ICE, "she said where do you want these cabbages", 18, 9); [fill(w, c + P(math.cos(v) * 38, 6, math.sin(v) * 38), W.unit(P(math.cos(v), 0.8, math.sin(v))), UP, (30, 9, 34), ICE if j_ % 2 else W.BLUE, "she said where do you want these cabbages", 446, 1130) for j_, v in enumerate(np.linspace(0, math.tau, 6, endpoint=False))]
    for r in range(6): R = 360 + 122 * r; k = round(math.tau * R / 122); [fill(w, P(math.cos(a) * R, -870 + (180 if math.sin(a) > -0.3 else 0) + 12 * math.sin(4 * a + r), math.sin(a) * R), W.unit(UP + 0.12 * P(math.cos(4 * a + r), 0, math.sin(3 * a))), P(-math.sin(a), 0, math.cos(a)), (114, 11, math.tau * R / k * 0.92), W.BLUE if (n * 2 + r) % 6 == 0 else BEARD if (r + n // 3) % 2 == 0 else SHIPS, "somebody had been blown past it once on the left", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 870 - (180 if math.sin(a) > -0.3 else 0)) < 1108]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he said that it was called Greenland", "it was a bit green and there was a flower", "she said where do you want these cabbages", "they got twenty five boats")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bench": eye([0, -250, -1700], [-60, -500, -620], 42),
    "cabbages": eye([350, -450, -1600], [340, -690, -620], 40),
    "ice": eye([-900, 500, -1500], [0, -80, 0], 66),
}
PARTS = {"nucleus": "Nautilus", "membrane": "Icicles", "cytoplasm": ("Snowflake", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "WindPine", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owl", "Space", 2), ("Megaloceros", "Mass", 2), ("Seal", "Mass", 2), ("YetiCrab", "Charge", 4), ("Stag", "Time", 2))]
HIVES = []
