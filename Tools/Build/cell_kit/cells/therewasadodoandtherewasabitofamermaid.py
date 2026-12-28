"""They had one of everything and you could see it for sixpence.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewasadodoandtherewasabitofamermaid"
SEED = 3732
NAME = "They Called It the Ark and It Was Only a House in Lambeth"
DESCRIPTION = "There was a gardener, and he had a big beard, and he worked for the king, and wherever he went he brought something back. And his boy did it as well. And they brought back the plane tree, and the lilac, and the tulip tree, and they brought back a boot. And they put it all in the house. And it was sixpence. And you could stay all day. And there was the coat of an Indian king, all done in shells. And there was a dodo, and it was a real one, and there was a crocodile, and it was on the ceiling. And there was a hundred faces done on one cherry stone, and there was a hat that had been shot. And there was the hand of a mermaid, and there was a feather off a phoenix, it said, and there was a bit of blood that had rained. And there was a whale's bone in the yard and people hung their coats on it. And there was a kitchen, and she had to cook in it, and she said, John, there is a snake in the flour. And everybody came. And they called it the Ark. And a man got it off them, and it was not very nice how he did it, and he put it in a big building with his own name on. And the moths got the dodo. And they put it on the fire. And somebody burned his fingers, and he got out the head, and one foot."
SUBJECT = "The Tradescants' Ark at Lambeth, John Tradescant's cabinet of curiosities, Powhatan's mantle and the dodo, later the Ashmolean Museum."
ORIGIN = {
    "maker": "a gardener with a big beard, and his boy after him",
    "today": "sixpence, and you can stay all day",
    "needs": "somewhere to cook, there is a snake in the flour",
}
SHELVES, BIRD, THINGS = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # it was only a house, and it had shelves all the way round it
    for r, y in enumerate((-400, -170, 60)):
        for n in range(40):
            a = math.radians(-58 + 296 * (n + 0.5) / 40); o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); L = math.radians(296 / 40) * 800
            fill(w, o * 790 + UP * y, UP, t, (110, 14, L * 0.94), W.BLUE if n % 8 == 0 else SHELVES, "it was only a house in Lambeth", 446, 1130)
            if n % 5 == 2: fill(w, o * 800 + UP * (y + 112), t, UP, (100, 14, 196), SHELVES, "it was only a house in Lambeth", 446, 1130)
    # one of everything
    for r, y in enumerate((-400, -170, 60)):
        for n in range(24):
            a = math.radians(-54 + 288 * (n + 0.5) / 24); o = -P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); q = -o * 775 + UP * (y + 12); z_ = (n * 5 + r * 3) % 7; C_ = (THINGS, BIRD)[(n + r) % 2]
            if z_ == 0: tube(w, [q, q + UP * 50, q + UP * 120, q + UP * 150], [22, 48, 20, 34], C_, "one of everything", 8, 32, lambda t_, k: W.BLUE if 0.4 < t_ < 0.55 else C_)
            elif z_ == 1: tube(w, [q + UP * 30 - o * 34, q + UP * 24 + o * 70], [27, 23], C_, "one of everything", 7, 32); tube(w, [q + UP * 30 - o * 34, q + UP * 150 - o * 34], [29, 35], C_, "one of everything", 7, 34, lambda t_, k: W.BLUE if t_ > 0.8 else C_)
            elif z_ == 2: disc(q + UP * 14, UP, 78, C_, "one of everything", 30, 10); tube(w, [q + UP * 18, q + UP * 90], [44, 36], C_, "one of everything", 9, 34, lambda t_, k: W.BLUE if t_ < 0.4 else C_)
            elif z_ == 3: [fill(w, q + UP * 80 + (t * math.cos(v) + UP * math.sin(v)) * R_, o, -t * math.sin(v) + UP * math.cos(v), (18, 14, 0.62 * R_), W.BLUE if R_ < 30 else C_, "one of everything", 446, 1130) for R_ in (20, 42, 64) for v in np.linspace(0, math.tau, 9, endpoint=False)]
            elif z_ == 4: ball(q + UP * 66, P(46, 58, 46), C_, "one of everything", 24, 11, lambda p: W.BLUE if abs(p[1]) < 0.2 else C_)
            elif z_ == 5: [fill(w, q + UP * (20 + 34 * m) + t * 10 * math.sin(m * 1.3), o, UP, (92 - 14 * m, 24, 31), W.BLUE if m % 2 else C_, "one of everything", 446, 1130) for m in range(5)]
            else: [fill(w, q + UP * 26 + W.unit(UP + t * s2) * 84, o, W.unit(UP + t * s2), (15, 12, 60), W.BLUE if s2 == 0 else C_, "a feather off a phoenix, it said", 446, 1130) for s2 in (-0.7, -0.35, 0, 0.35, 0.7)]
    # there was a dodo, and it was a real one
    c = P(110, -540, -640); f = W.unit(P(-0.95, 0, -0.32)); s_ = np.cross(UP, f); B_ = P(1, 1, 1)
    for i, q in enumerate(W.fibonacci(230)): z_ = f * q[0] * 215 + UP * q[1] * 165 + s_ * q[2] * 150; nn = W.unit(f * q[0] / 215 + UP * q[1] / 165 + s_ * q[2] / 150); al = W.unit(-f - UP * 0.4 + 0.01 * s_); al = W.unit(al - nn * (al @ nn)); fill(w, c + z_, nn, al, (46, 12, 54), W.BLUE if q[1] < -0.45 else BIRD, "there was a dodo and it was a real one", 446, 1130)
    tube(w, [c + f * 150 + UP * 70, c + f * 215 + UP * 170, c + f * 225 + UP * 270], [90, 62, 58], BIRD, "there was a dodo and it was a real one", 10, 40); h = c + f * 245 + UP * 320; ball(h, 78, BIRD, "there was a dodo and it was a real one", 27, 12); tube(w, [h + f * 62, h + f * 118 + UP * 4, h + f * 162 - UP * 12, h + f * 178 - UP * 52], [46, 29, 33, 12], SHELVES, "there was a dodo and it was a real one", 9, 30, lambda t_, k: W.BLUE if t_ < 0.2 else SHELVES)
    for e in (-1, 1): [fill(w, h + f * 14 + s_ * (88 + 4 * (R_ == 0)) * e + UP * 24 + (f * math.cos(v) + UP * math.sin(v)) * R_, s_ * e, f * math.cos(v) + UP * math.sin(v), (24, 12, 24), W.BLUE if R_ else THINGS, "there was a dodo and it was a real one", 446, 1130) for R_ in (0, 27) for v in (np.linspace(0, math.tau, 8, endpoint=False) if R_ else [0])]; [fill(w, c + s_ * (172 - 5 * m) * e - f * (10 + 34 * m) + UP * (56 - 32 * m), s_ * e, W.unit(-f - UP * 0.45), (30, 14, 124 - 14 * m), THINGS if m % 2 == 0 else W.BLUE, "there was a dodo and it was a real one", 446, 1130) for m in range(4)]; tube(w, [c + s_ * 66 * e - UP * 150, c + s_ * 66 * e - UP * 290], [27, 24], THINGS, "there was a dodo and it was a real one", 7, 34); [fill(w, c + s_ * (66 * e + 34 * j_) - UP * 300 + f * 54, UP, W.unit(f + s_ * 0.5 * j_), (24, 14, 100), THINGS, "there was a dodo and it was a real one", 446, 1130) for j_ in (-1, 0, 1)]
    for m in range(6): v = -0.9 + 0.36 * m; d = W.unit(-f * math.cos(v) + UP * (0.8 + math.sin(v) * 0.4) + s_ * 0.5 * math.sin(v)); fill(w, c - f * 210 + UP * 70 + d * 50, s_, d, (28, 16, 90), W.BLUE, "there was a dodo and it was a real one", 446, 1130)
    # there was a crocodile, and it was on the ceiling
    d = W.unit(P(1, 0.04, -0.12)); c = P(0, 560, -140); s_ = np.cross(UP, d); s_ = W.unit(s_)
    tube(w, [c + d * 560, c + d * 330, c + d * 250, c + d * 60, c - d * 190, c - d * 420, c - d * 640 + s_ * 60], [34, 52, 84, 108, 92, 44, 12], THINGS, "a crocodile and it was on the ceiling", 12, 50, lambda t_, k: BIRD if k % 3 == 0 else THINGS); [fill(w, c + d * (210 - 62 * m) + UP * (120 - 5.2 * m), s_, W.unit(UP - d * 0.4), (44, 14, 46), W.BLUE, "a crocodile and it was on the ceiling", 446, 1130) for m in range(13)]
    for m in range(7): [fill(w, c + d * (350 + 32 * m) + s_ * 40 * e - UP * 42, d, UP, (18, 12, 34), W.BLUE, "a crocodile and it was on the ceiling", 446, 1130) for e in (-1, 1)]
    for e in (-1, 1):
        for x in (190, -160): tube(w, [c + d * x + s_ * 92 * e - UP * 40, c + d * (x + 40) + s_ * 170 * e - UP * 80, c + d * (x + 90) + s_ * 180 * e - UP * 150], [32, 26, 20], THINGS, "a crocodile and it was on the ceiling", 7, 36)
        rod(c + d * 260 * e + UP * 130, P(c[0] + d[0] * 260 * e, 960, 0), 13, W.BLUE, "a crocodile and it was on the ceiling", 44)
    # a whale's bone in the yard, and people hung their coats on it
    for e in (-1, 1):
        L_ = [P(e * (760 * math.cos(z) ** 0.7 if z < 1.5 else 60), -620 + 1290 * math.sin(z), -330 + 60 * math.sin(z)) for z in np.linspace(0.05, 1.42, 9)]; L_ = [p * min(1, 1090 / np.linalg.norm(p)) for p in L_]; tube(w, L_, [54, 50, 46, 42, 40, 36, 32, 28, 22], W.BLUE, "people hung their coats on a whale", 8, 58, lambda t_, k: SHELVES if k % 4 == 0 else W.BLUE)
        q = L_[3] + P(70 * e, 0, 40); [fill(w, q + P(38 * i * (1 + 0.12 * m), -52 * m, 0), -Z, UP, (36 * (1 + 0.12 * m), 12, 49), BIRD if e > 0 else THINGS, "people hung their coats on a whale", 446, 1130) for i in (-1, 0, 1) for m in range(5)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a dodo and it was a real one", "a crocodile and it was on the ceiling", "one of everything", "people hung their coats on a whale")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "dodo": eye([-250, -250, -1700], [0, -480, -600], 50),
    "crocodile": eye([250, 150, -1600], [0, 560, -140], 58),
    "shelves": eye([100, 80, -900], [-700, -150, 200], 76),
}
PARTS = {"nucleus": "Bones", "membrane": "Birdcages", "cytoplasm": ("Button", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Hops", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Maize", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Mass", 4), ("Goose", "Time", 4), ("Gurnard", "Charge", 4), ("Amblyrhynchus", "Space", 4), ("Micromys", "Charge", 4))]
HIVES = []
