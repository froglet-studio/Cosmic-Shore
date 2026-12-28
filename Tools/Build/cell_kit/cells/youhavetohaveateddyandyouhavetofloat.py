"""Are you ready? Hold on to your hat. Mind the river.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "youhavetohaveateddyandyouhavetofloat"
SEED = 3971
NAME = "It Is a Race and You Have Got to Be in Bed"
DESCRIPTION = "It is a bed and it is going down a hill, and there is a girl in it, and six people are running along with it. And there are ninety of them. And they are all dressed up, that one is a cake. And you go down through the town and up a very steep bit and all round, and then there is the river. And the river has not got a bridge, you have to go in. And so your bed has got to be able to float, and it has got to have a horn, and it has got to have four wheels. And the first time it was only soldiers. And it is freezing, and everybody goes under. And the girl has to stay in bed, she is not allowed to get out. And it is every year, in June."
SUBJECT = "Knaresborough Bed Race, North Yorkshire, River Nidd, since 1966, six runners and one passenger, decorated beds"
ORIGIN = {
    "maker": "a girl, she is in bed, she is not getting up",
    "today": "are you ready, mind the river, hold my teddy",
    "needs": "some toast, it is all wet",
}
BED, RIVER, TEAM = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # it is a bed, it is the biggest one in the race, and it is going down the hill, and the core is the lump, it is somebody's tummy
    u0 = W.unit(P(0.20, 1, 0)); fx = W.unit(P(1, -0.20, 0)); PB = "it is a race and you have got to be in bed"; O = P(0, 0, 0)
    def B(x, y, z): return O + fx * x + u0 * y + Z * z
    for i in range(18):
        for j_ in range(12):
            x, z = (i - 8.5) * 92, (j_ - 5.5) * 92; r_ = math.hypot(x, z); hump = 0 if r_ > 640 else 0; q = B(x, -330, z)
            if np.linalg.norm(q) < 474: continue
            fill(w, q, u0, fx, (87, 21, 87), W.BLUE if (i + j_) % 2 == 0 and i > 11 else TEAM if j_ in (0, 11) else BED, PB, 446, 1130)
    for r in range(6):
        ph = math.radians(-34 + 17 * r); R = 505; k = round(math.tau * R * math.cos(ph) / 88)
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; d = fx * math.cos(a) * math.cos(ph) + Z * math.sin(a) * math.cos(ph) + u0 * math.sin(ph); q = d * (R + 12 * math.sin(a * 6 + r))
            if d[2] < -0.45 and math.hypot(q[0], q[1]) < 380: continue
            fill(w, q, W.unit(d + P(0.12 * math.sin(n * 2), 0.1, 0)), u0, (math.tau * R * math.cos(ph) / k * 0.92, 13, 84), W.BLUE if (n // 2 + r) % 4 == 0 else BED if (n // 2 + r) % 2 else TEAM, "that is the cover, it is all squares, her gran did it", 446, 1130)
    for (x, ht) in ((-860, 8), (860, 4)):
        for j_ in range(12):
            for m in range(ht):
                q = B(x, -300 + 84 * m, (j_ - 5.5) * 90); arch = m < ht - 1 or 2 < j_ < 9
                if arch and np.linalg.norm(q) < 1095 and (j_ % 2 == 0 or m in (0, ht - 1, ht - 2)): fill(w, q, fx, u0, (40 if j_ % 2 == 0 and 0 < m < ht - 2 else 86, 24, 80), W.BLUE if m == ht - 1 and j_ % 3 == 0 else TEAM, "and it had got to have a horn on it", 446, 1130)
    for (x, e) in ((-640, -1), (640, -1), (-640, 1), (640, 1)):
        o = B(x, -500, e * 510); [fill(w, o + (fx * math.cos(b) + u0 * math.sin(b)) * R, fx * math.cos(b) + u0 * math.sin(b), -fx * math.sin(b) + u0 * math.cos(b), (46, 28, math.tau * R / k * 0.88), W.BLUE if R < 60 else TEAM, "it had got to have four wheels and it had got to float", 446, 1130) for (R, k) in ((34, 5), (118, 15)) for n in range(k) for b in [math.tau * n / k]]; [rod(o + (fx * math.cos(b) + u0 * math.sin(b)) * 50, o + (fx * math.cos(b) + u0 * math.sin(b)) * 104, 14, W.BLUE, "it had got to have four wheels and it had got to float", 54) for b in [math.tau * n / 6 for n in range(6)]]
    # there she is, she has got her teddy, and she is not allowed to get out
    c = B(-640, -270, -190); f = W.unit(fx - Z * 0.5); PG = "the girl had to stay in bed, she was not allowed out"; sit(w, c, f, RIVER, 1.95, ((1.0, 2.6), (0.7, 1.2)), PG); h = c + UP * 246; hd(h, 58, f, W.BLUE, BED, PG, True); [fill(w, h + f * 62 + W.unit(np.cross(UP, f)) * (g * 15) - UP * (20 - 6 * abs(g)), f, UP, (14, 13, 12), TEAM, PG, 446, 1130) for g in (-1, 0, 1)]
    t0 = B(-470, -230, -360); ball(t0, P(62, 70, 58), TEAM, "that is her teddy, he is the captain", 28, 13); ball(t0 + UP * 100, P(50, 46, 48), TEAM, "that is her teddy, he is the captain", 26, 13); [ball(t0 + UP * 142 + X * e * 38, P(20, 20, 14), W.BLUE, "that is her teddy, he is the captain", 17, 12) for e in (-1, 1)]; [ball(t0 + UP * 104 + X * e * 18 - Z * 50, P(10, 11, 10), RIVER, "that is her teddy, he is the captain", 12, 12) for e in (-1, 1)]
    [fill(w, B(-740, -270, (j_ - 1.5) * 96 - 160), W.unit(u0 - fx * -0.4), Z, (120, 44, 88), W.BLUE if j_ % 2 else RIVER, PG, 446, 1130) for j_ in range(4)]
    # those are all the ones who push, there are six of them, and that one has lost his shoe
    for i in range(8):
        e = -1 if i < 5 else 1; x = -560 + 290 * (i % 5) if i < 5 else -400 + 420 * (i - 5); c = B(x, -650, e * 640); u = W.unit(UP + fx * 0.35); C = (RIVER, TEAM)[i % 2]
        if np.linalg.norm(c) > 1100: c = c * 1090 / np.linalg.norm(c)
        man(w, c, u, fx, C, 1.65, ((1.0, 1.9), (0.9, 1.7)) if i % 3 else ((0.7, 2.9), (0.6, 0.5)), 0.95, part="there were six of them to push and they were all dressed up"); q = c + u * 323; hd(q, 47, fx, W.BLUE, BED, "there were six of them to push and they were all dressed up", i % 3 == 1); [fill(w, q + u * (40 + 26 * m), u, fx, ((96, 60, 30)[m], 22, (96, 60, 30)[m]), (BED, W.BLUE, BED)[m] if i % 2 else (TEAM, W.BLUE, TEAM)[m], "there were six of them to push and they were all dressed up", 446, 1130) for m in range(3)]
    # and that is the river, and there is not a bridge, you just go in
    for i in range(24):
        for j_ in range(24):
            x, z = (i - 11.5) * 90, (j_ - 11.5) * 90; y = -700 - 0.12 * x + 42 * math.sin(x / 110 + z / 300) + 20 * math.sin(z / 90); sp = math.hypot(x - 700, z) < 330; q = P(x, y + (46 if sp and (i + j_) % 2 else 0), z)
            if np.linalg.norm(q) > 1105: continue
            fill(w, q, W.unit(P(0.12 - 0.38 * math.cos(x / 110 + z / 300), 1, -0.2 * math.cos(z / 90))), X, (84, 13, 84), W.BLUE if sp and (i + j_) % 2 or (2 * i + 3 * j_) % 13 == 0 else TEAM if x < -420 and (i + j_) % 2 else RIVER, "and then there was the river and it was freezing", 446, 1130)
    for i in range(26): a = i * W.GOLDEN; t = (i * 0.618) % 1; q = P(780 + 150 * math.cos(a) * (0.4 + t), -620 + 520 * t - 300 * t * t, 560 * math.sin(a)); (ball(q, P(22, 34, 22), W.BLUE if i % 3 == 0 else RIVER, "and then there was the river and it was freezing", 19, 12) if np.linalg.norm(q) < 1070 else None)
    # that one is a cake, it is coming second
    o = P(-330, -500, 760); [fill(w, o + P(math.cos(b) * R, y, math.sin(b) * R * 0.6), W.unit(P(math.cos(b), 0, math.sin(b) / 0.6)), UP, (math.tau * R / k * 0.8, 17, 66), W.BLUE if (n + m) % 3 == 0 else (BED, TEAM, BED)[m], "that bed is a cake and it is coming second", 446, 1130) for (m, (y, R, k)) in enumerate(((0, 230, 16), (76, 170, 12), (152, 104, 8))) for n in range(k) for b in [math.tau * n / k] if np.linalg.norm(o + P(math.cos(b) * R, y, math.sin(b) * R * 0.6)) < 1090]
    for i in range(18): t = i / 17; q = P(-900 + 1800 * t, 610 + 180 * math.sin(math.pi * t) - 60 * abs(math.sin(6 * math.pi * t)), 330); (fill(w, q, W.unit(P(0.2, 0, -1)), UP, (62, 13, 84), (BED, TEAM, W.BLUE)[i % 3], "and there were flags all through the town", 446, 1130) if np.linalg.norm(q) < 1080 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the girl had to stay in bed, she was not allowed out", "that is her teddy, he is the captain", "there were six of them to push and they were all dressed up", "and it had got to have a horn on it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bed": eye([200, 500, -1950], [0, -120, 0], 72),
    "her": eye([-150, 150, -1700], [-560, -120, -260], 42),
    "river": eye([1450, 100, -1150], [250, -300, 0], 58),
}
PARTS = {"nucleus": "Dice", "membrane": "Bunting", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Liverwort", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Earthstar", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gharial", "Mass", 2), ("Triops", "Charge", 4), ("Otter", "Mass", 2), ("Minnow", "Time", 5), ("Kingfisher", "Time", 3))]
HIVES = []
