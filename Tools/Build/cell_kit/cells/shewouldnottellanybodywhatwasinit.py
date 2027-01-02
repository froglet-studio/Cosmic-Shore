"""It is a lion and it has been in the oven for four days.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shewouldnottellanybodywhatwasinit"
SEED = 3823
NAME = "She Would Not Say What Was in It and It Did Not Wear Out"
DESCRIPTION = "It is a lion and it is not stone. Eleanor Coade, in London. It was in 1769, and she bought a shop that was going wrong. They made pretend stone, and it fell to bits in the frost. And she did something to it. It was a sort of a clay, and she put in some old pots, ground up, and some glass, and some sand, and she baked it in an oven as big as a room for four days and four nights, and somebody had to sit up. And it came out just the size that it was meant to, and the rain did nothing to it at all. And everybody wanted some. She made gods for the garden, and faces over the doors, and the King had a whole screen, and she made a lion for a brewery. He weighed thirteen tons. And she never told anybody what was in it. She did not have a husband, but she was called Mrs, because of business. And the lion is on the bridge now. He was red once. And everything next to him that is real stone has gone all soft, and it has lost its nose, and he has still got every curl."
SUBJECT = "eleanor coade and coade stone, the south bank lion on westminster bridge"
ORIGIN = {
    "maker": "a lady who bought a shop that was going wrong",
    "today": "he has been out in the rain since 1837 and he has not noticed",
    "needs": "somebody to sit up with the oven",
}
LION, BRIDGE, KILN = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # it is a lion and he has still got every curl, and the core is his nose
    def curl(c, n_, R, C_, turn, part):
        n_ = W.unit(n_); a1, a2 = W.tangent_pair(n_); disc(c, n_, R * 0.36, W.BLUE, part, 24, 12)
        for i in range(15):
            u = i / 14; v = turn + u * math.tau * 1.35; r_ = R * (0.36 + 0.64 * u); fill(w, c + (a1 * math.cos(v) + a2 * math.sin(v)) * r_ - n_ * 8 * u, W.unit(n_ + 0.35 * (a1 * math.cos(v) + a2 * math.sin(v))), -a1 * math.sin(v) + a2 * math.cos(v), (R * 0.42, 15, r_ * math.tau * 1.35 / 14 * 1.02 + 8), W.BLUE if i % 7 == 6 else C_, part, 446, 1130)
    # his eyes and his brow, and his chin with a ring in it
    for m in range(9):
        ph = math.radians(16 + 6.6 * m); k = round(math.tau * 500 * math.sin(ph) / 62)
        for n in range(k):
            a = math.tau * (n + 0.5 * (m % 2)) / k; o = P(math.cos(a) * math.sin(ph), math.cos(ph), math.sin(a) * math.sin(ph))
            if o[2] < 0.1 and not any(math.hypot(o[0] * 500 - 200 * e, o[1] * 500 - 290) < 120 for e in (-1, 1)): fill(w, o * 500, o, P(-math.sin(a), 0, math.cos(a)), (54, 11, math.tau * 500 * math.sin(ph) / k * 0.92), W.BLUE if (n * 3 + m) % 11 == 0 else LION, "everything next to him has gone soft and lost its nose", 446, 1130)
    for e in (-1, 1): c = P(200 * e, 290, -370); disc(c, W.unit(P(0.25 * e, 0.3, -1)), 84, W.BLUE, "everything next to him has gone soft and lost its nose", 30, 13, lambda t: BRIDGE if t < 0.5 else W.BLUE); [fill(w, c + P(math.cos(v) * 112, math.sin(v) * 84 + 22, -14), W.unit(P(0.25 * e, 0.4, -1)), P(-math.sin(v), math.cos(v) * 0.8, 0), (36, 24, 44), KILN, "everything next to him has gone soft and lost its nose", 446, 1130) for v in np.linspace(0.2, math.pi - 0.2, 8)]
    for e in (-1, 1): ball(P(150 * e, -330, -370), P(150, 104, 90), LION, "everything next to him has gone soft and lost its nose", 48, 11, lambda q: W.BLUE if (q[0] * 9 + q[1] * 11) % 5 < 0.6 else LION); [fill(w, P((210 + 70 * i) * e, -310 - 26 * i + 30 * j_, -450 + 34 * i), W.unit(P(0, 0.4, -1)), W.unit(P(e, 0.12 * j_, 0.3)), (64, 10, 12), W.BLUE, "everything next to him has gone soft and lost its nose", 446, 1130) for i in range(3) for j_ in (-1, 0, 1)]
    ball(P(0, -470, -330), P(130, 66, 70), KILN, "he was red once", 42, 11); [fill(w, P(170 * math.cos(v), -560 + 170 * math.sin(v), -440), P(math.cos(v), math.sin(v), 0), P(-math.sin(v), math.cos(v), 0), (36, 30, 44), W.BLUE if i % 3 else BRIDGE, "he was red once", 446, 1130) for i, v in enumerate(np.linspace(math.radians(-205), math.radians(25), 17))]
    for r, (R, k, z, s_) in enumerate(((640, 17, -190, 112), (800, 20, -60, 122), (940, 22, 110, 126))):
        for i in range(k):
            v = math.tau * (i + 0.5 * (r % 2)) / k; y = R * math.sin(v)
            if (r == 0 and math.sin(v) < -0.72) or y < -640: continue
            c = P(R * math.cos(v), y, z); C_ = LION if (i + r) % 3 else KILN
            if np.linalg.norm(c) < 1020: disc(c, W.unit(P(math.cos(v) * 0.5, math.sin(v) * 0.5, -1)), s_, C_, "he has still got every curl", 38, 15, lambda t, C_=C_: W.BLUE if 0.4 < t < 0.62 else C_)
    # she baked it in an oven as big as a room, and somebody had to sit up
    for m in range(9):
        y = -900 + 62 * m; R = (150, 158, 160, 152, 134, 108, 82, 64, 58)[m]; k = max(8, round(math.tau * R / 60)); c = P(-560, 0, -420)
        for n in range(k):
            v = math.tau * (n + 0.5 * (m % 2)) / k; q = c + P(math.cos(v) * R, y, math.sin(v) * R)
            if m in (1, 2) and math.sin(v) < -0.7: continue
            if np.linalg.norm(q) < 1110: fill(w, q, P(math.cos(v), 0.1, math.sin(v)), UP, (58, 14, math.tau * R / k * 0.9), W.BLUE if (n + 2 * m) % 7 == 0 else KILN, "she baked it in an oven for four days and four nights", 446, 1130)
    b = P(-320, -870, -520); g = W.unit(P(-0.9, 0, 0.2)); sit(w, b + UP * 46, g, BRIDGE, 1.25, ((1.1, 1.2), (1.1, 1.3)), "somebody had to sit up"); hd(b + UP * 198, 38, W.unit(g - UP * 0.5), W.BLUE, LION, "somebody had to sit up")
    # and she would not say what was in it
    b = P(330, -890, -500); g = W.unit(P(-0.35, 0, -0.93)); s_ = np.cross(UP, g); [[fill(w, b + UP * (28 + 50 * m) + P(math.cos(v), 0, math.sin(v)) * R, W.unit(P(math.cos(v), 0.4, math.sin(v))), UP, (math.tau * R / 13 * 0.88, 11, 47), W.BLUE if m == 4 or (i % 6 == 0) else LION, "she never told anybody what was in it", 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 13, endpoint=False))] for m, R in enumerate((146, 136, 118, 92, 62))]; tube(w, [b + UP * 276, b + UP * 370], [46, 62], LION, "she never told anybody what was in it", 9, 40); h = b + UP * 432; hd(h, 53, g, W.BLUE, KILN, "she never told anybody what was in it", True); ball(h + UP * 40, P(64, 44, 60), W.BLUE, "she never told anybody what was in it", 28, 9); tube(w, [b + UP * 350 + s_ * 64, b + UP * 330 + s_ * 100 + g * 70, h + g * 74 - UP * 22], [20, 17, 10], LION, "she never told anybody what was in it", 6, 34); tube(w, [b + UP * 350 - s_ * 64, b + UP * 270 - s_ * 100 + g * 40, b + UP * 220 - s_ * 60 + g * 110], [20, 17, 13], LION, "she never told anybody what was in it", 6, 34)
    for i in range(4): c = P(560 + 70 * (i % 2), -860 + 64 * (i // 2), -360 - 70 * (i % 2) + 40 * (i // 2)); tube(w, [c, c + UP * 30, c + UP * 56], [30, 38, 26], KILN if i % 2 else W.BLUE, "she put in some old pots ground up", 8, 28)
    # he is on the bridge now
    for n in range(27):
        a = math.radians(4 + 172 * n / 26); o = P(math.cos(a), 0, math.sin(a)); L = math.radians(172 / 26) * 900; 
        for m in range(5):
            y = -700 + 96 * m; ar = (n % 6) - 2.5
            if m < 3 and abs(ar) < 2.4 and (m < 2 or abs(ar) < 1): continue
            q = o * 900 + UP * y; (fill(w, q, -o, UP, (90, 20, L * 0.92), W.BLUE if (n + m) % 5 == 0 else BRIDGE, "the lion is on the bridge now", 446, 1130) if np.linalg.norm(q) < 1150 else None)
    for r in range(6): R = 330 + 118 * r; k = round(math.tau * R / 118); [fill(w, P(math.cos(a) * R, -915 if math.sin(a) < 0.1 else -790, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (110, 10, math.tau * R / k * 0.92), W.BLUE if (n * 2 + r) % 5 == 0 else BRIDGE, "it did nothing to it at all when it rained", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 915 if math.sin(a) < 0.1 else 790) < 1110]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she never told anybody what was in it", "somebody had to sit up", "everything next to him has gone soft and lost its nose", "he was red once")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "lady": eye([250, -400, -1750], [250, -650, -500], 44),
    "oven": eye([-500, -400, -1700], [-480, -720, -440], 44),
    "face": eye([200, 100, -1750], [0, 60, -100], 66),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Rainclouds", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "WindPine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Pterosaur", "Space", 2), ("Rootvole", "Time", 3), ("Hobby", "Time", 3), ("Pachycephalosaurus", "Charge", 2), ("Fox", "Time", 2))]
HIVES = []
