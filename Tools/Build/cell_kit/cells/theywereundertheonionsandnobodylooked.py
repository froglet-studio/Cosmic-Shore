"""It is a donkey, and it is carrying a library.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theywereundertheonionsandnobodylooked"
SEED = 3766
NAME = "He Had Bought Every Trunk in the Town and It Was All Books"
DESCRIPTION = "There is a town at the edge of the desert, and it is made of mud, and it had more books than anybody. And they were very old, and they were about the stars, and about what to do if you have a cough, and there was one about how to be polite. And people kept them at home, under the bed. And their grandads had kept them. And some men came with guns and black flags, and they did not like the books, only one. And there was a librarian. And he had not got anything to fight with. So he went to the market, and he bought a tin trunk. And then he bought another one, and then he bought all of them, and then they made some more out of oil drums. And every night there were some boys, and they had a torch, and they put the books in the trunks. And in the morning there was a donkey cart, and it had carrots on it. And there was an old lady, and she sat on one the whole way. And they went on the river in boats, with a sack of rice on the top, and a helicopter came down to look, and they opened one. And it was paper. And the helicopter went away. And it was nine hundred kilometres. And there were hundreds of people who knew, and there was not one who said. And when the men with the flags went they set fire to the library. And they thought that that was all of them. And it was the ones that he had left out on purpose. And the rest of them were in somebody's kitchen, down in the south, and it was damp, and he was worrying about that."
SUBJECT = "The smuggling of the Timbuktu manuscripts to Bamako in tin trunks by donkey cart and river boat, led by the librarian Abdel Kader Haidara in 2012."
ORIGIN = {
    "maker": "a man whose grandad had kept them under the bed",
    "today": "that is a lot of carrots for one donkey",
    "needs": "one more trunk, and there is not one in the town",
}
TRUNKS, TOWN, DONKEY = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # it is made of mud, and it has sticks coming out
    def tower(x, z, H, R0): 
        for m in range(round(H / 76)):
            u = m * 76 / H; R = R0 * (1 - 0.55 * u); y = -560 + 76 * m
            for n in range(8):
                a = math.tau * (n + 0.5) / 8; o = P(math.cos(a), 0, math.sin(a)); q = P(x, y, z) + o * R; (fill(w, q, W.unit(o + UP * 0.2), UP, (math.tau * R / 8 * 0.92, 12, 71), W.BLUE if m % 4 == 3 else TOWN, "a town and it is made of mud", 446, 1130) if 445 < np.linalg.norm(q) < 1100 else None)
                if m % 2 == 1 and n % 2 == 0 and 470 < np.linalg.norm(q) < 1060: rod(q + o * 12, q + o * 66, 9, DONKEY, "a town and it is made of mud", 50)
        q = P(x, -560 + H + 30, z); (ball(q, P(24, 32, 24), W.BLUE, "a town and it is made of mud", 14, 9) if np.linalg.norm(q) < 1100 else None)
    for x, z, H, R0 in ((-560, 420, 760, 130), (0, 640, 1180, 160), (560, 420, 800, 130), (-820, 60, 480, 110), (840, 60, 520, 110)): tower(x, z, H, R0)
    for (x0, z0), (x1, z1) in (((-560, 420), (0, 640)), ((0, 640), (560, 420)), ((-820, 60), (-560, 420)), ((840, 60), (560, 420))):
        d = P(x1 - x0, 0, z1 - z0); L = np.linalg.norm(d); d = d / L; nn = np.cross(UP, d); nn = nn if nn @ P(x0 + x1, 0, z0 + z1) < 0 else -nn
        for i in range(round((L - 230) / 82)):
            for m in range(4): q = P(x0, -530 + 78 * m, z0) + d * (150 + 82 * i); fill(w, q, nn, UP, (76, 13, 73 if m < 3 else 40), W.BLUE if m == 1 and i % 3 == 1 else TOWN, "a town and it is made of mud", 446, 1130)
    # and he bought all of them, and then they made some more, and the books are in the trunks
    def trunk(c, f, k_, C_, open_=0.0, books=True):
        s_ = np.cross(UP, f); W2, H2, D2 = 105 * k_, 74 * k_, 62 * k_
        for i in (-1, 0, 1): fill(w, c + f * D2 + s_ * 70 * k_ * i + UP * H2 / 2, f, UP, (65 * k_, 11, H2 * 0.92), W.BLUE if i == 0 and k_ > 1 else C_, "he bought a tin trunk", 446, 1130); fill(w, c - f * D2 + s_ * 70 * k_ * i + UP * H2 / 2, -f, UP, (65 * k_, 11, H2 * 0.92), C_, "he bought a tin trunk", 446, 1130); q = c + UP * H2 - f * D2 + (f * math.cos(open_) + UP * math.sin(open_)) * D2; fill(w, q + s_ * 70 * k_ * i + UP * 10, W.unit(UP * math.cos(open_) - f * math.sin(open_)), f * math.cos(open_) + UP * math.sin(open_), (65 * k_, 11, 2 * D2 * 0.95), C_ if i else W.BLUE, "he bought a tin trunk", 446, 1130)
        for e in (-1, 1): fill(w, c + s_ * W2 * e + UP * H2 / 2, s_ * e, UP, (2 * D2 * 0.86, 11, H2 * 0.9), C_, "he bought a tin trunk", 446, 1130)
        if open_ > 0.3: [fill(w, c + s_ * (-80 + 32 * i) * k_ + UP * (H2 * 0.8 + 9 * (i % 2)), s_, UP, (80 * k_, 17, 60 * k_), (DONKEY, W.BLUE, TOWN)[i % 3], "they were about the stars", 446, 1130) for i in range(6)]
    trunk(P(-400, -710, -600), W.unit(P(0.3, 0, -1)), 1.6, TRUNKS, 1.75); trunk(P(-640, -640, -420), W.unit(P(0.6, 0, -1)), 1.3, TRUNKS); trunk(P(-630, -530, -425), W.unit(P(0.4, 0, -1)), 1.1, TRUNKS)
    # some of the books are out, and they open
    for n in range(12):
        a = math.tau * n / 12 + 0.2; q = P(math.cos(a) * 640, 200 + 300 * math.sin(2.3 * n) * 0.8, math.sin(a) * 640); u = W.unit(P(math.sin(n), 2, math.cos(2 * n))); f = W.unit(np.cross(u, P(math.cos(a), 0, math.sin(a)))); s_ = np.cross(u, f)
        if np.linalg.norm(q) < 1030 and not (q[2] > 200): [[fill(w, q + s_ * e * (34 + 6) + u * 14, W.unit(u - s_ * e * 0.35), f, (64, 9, 96), W.BLUE, "more books than anybody and they were very old", 446, 1130), fill(w, q + s_ * e * 40 - u * 4, W.unit(u - s_ * e * 0.35), f, (76, 9, 108), TRUNKS, "more books than anybody and they were very old", 446, 1130), [fill(w, q + s_ * e * (40) + u * 25 + f * (-26 + 26 * j_), W.unit(u - s_ * e * 0.35), s_, (8, 7, 44), DONKEY, "more books than anybody and they were very old", 446, 1130) for j_ in range(3)]] for e in (-1, 1)]
    # there was a donkey cart, and it had carrots on it, and an old lady sat on one the whole way
    f = W.unit(P(0.95, 0, -0.32)); s_ = np.cross(UP, f); c = P(430, -540, -610); beast(w, c, UP, f, DONKEY, 1.35, neck=(62, 74), ears=66, nose=48, part="there was a donkey cart"); k0 = P(60, -500, -600)
    [fill(w, k0 + f * 62 * i + s_ * 62 * j_, UP, f, (57, 13, 57), W.BLUE if (i + j_) % 3 == 0 else DONKEY, "there was a donkey cart", 446, 1130) for i in range(-2, 3) for j_ in (-1, 0, 1)]; [rod(k0 + f * 150 + s_ * 70 * e, c + s_ * 58 * e + UP * 10, 12, DONKEY, "there was a donkey cart", 50) for e in (-1, 1)]
    for e in (-1, 1): q = k0 + s_ * 118 * e - UP * 50 - f * 20; [fill(w, q + (f * math.cos(v) + UP * math.sin(v)) * 92, f * math.cos(v) + UP * math.sin(v), -f * math.sin(v) + UP * math.cos(v), (18, 14, math.tau * 92 / 14 * 0.9), DONKEY if i % 4 else W.BLUE, "there was a donkey cart", 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 14, endpoint=False))]; [rod(q, q + (f * math.cos(v) + UP * math.sin(v)) * 80, 8, TOWN, "there was a donkey cart", 40) for v in np.linspace(0, math.tau, 6, endpoint=False)]
    trunk(k0 + UP * 14 - f * 60, -s_ if s_[2] > 0 else s_, 1.15, TRUNKS); [tube(w, [k0 + UP * 30 + f * (50 + 26 * (i % 3)) + s_ * (-50 + 34 * (i // 3)), k0 + UP * 96 + f * (56 + 28 * (i % 3)) + s_ * (-54 + 36 * (i // 3))], [7, 15], TOWN, "it had carrots on it", 5, 30) for i in range(9)]
    b = k0 + UP * 116 - f * 60; g = W.unit(f * 0.5 - Z * 0.8); sit(w, b, g, DONKEY, 1.1, ((0.9, 1.0), (0.9, 1.0)), "an old lady and she sat on one the whole way"); hd(b + UP * 134, 38, g, TOWN, TRUNKS, "an old lady and she sat on one the whole way", True)
    # and they went on the river in boats
    for r in range(4):
        for n in range(15): x = -980 + 140 * n; z = -260 - 150 * r; q = P(x, -780 + 16 * math.sin(x / 120 + r), z); (fill(w, q, W.unit(P(-0.14 * math.cos(x / 120 + r), 1, 0)), X, (138, 11, 130), W.BLUE if (n + 2 * r) % 5 == 0 else DONKEY, "they went on the river in boats", 446, 1130) if np.linalg.norm(q) < 1110 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a donkey cart", "he bought a tin trunk", "an old lady and she sat on one the whole way", "a town and it is made of mud")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cart": eye([250, -250, -1600], [240, -440, -600], 48),
    "trunk": eye([-450, -200, -1550], [-430, -580, -560], 46),
    "town": eye([-900, 350, -1700], [0, -50, 300], 58),
}
PARTS = {"nucleus": "Candles", "membrane": "Pendulums", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Raccoon", "Mass", 2), ("Mouse", "Time", 3), ("Goose", "Time", 5), ("Crocodile", "Mass", 2), ("Tadpole", "Charge", 4))]
HIVES = []
