"""He is going backwards and he has not noticed.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hewantedittolookmorelikeapicture"
SEED = 3831
NAME = "He Went Back a Bit to Get It All In and There Was a Lake"
DESCRIPTION = "It is a man and he is just going to be in the lake. Doctor Syntax. It was in 1809, and he was in a book, and everybody had it. He was a schoolmaster, and he was very thin, with a wig, and his wife was not thin. And it was the holidays. And in those days people had started to look at hills, they had not done that before, they had only gone round them. There was a word for it, it was picturesque, and it had to be a bit broken. And he thought that he would go and find some, and he would draw it, and he would make a book, and they would be rich. So he got on his horse, she was called Grizzle, and he went. And there was a post at the cross roads with no writing on it, and he drew the post. And some robbers tied him to a tree. And a bull chased him up another one. And somebody cut off Grizzle's ears and her tail for a joke. And there was a lake and there was a castle. And he was drawing, and he wanted to get it all in, so he went back a bit. And he went back a bit. And there was a splash. And his hat was still on. And he said that it was a lovely view of the castle from there."
SUBJECT = "doctor syntax in search of the picturesque by william combe and thomas rowlandson, falling into the lake while sketching"
ORIGIN = {
    "maker": "a schoolmaster who wanted it to look more like a picture",
    "today": "it is all in now, and so is he",
    "needs": "a towel, and has anybody got the pencil",
}
FRAME, HILLS, LAKE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # it has got to look like a picture, so there is a frame round it, and the core is just coming up over the hill
    A, B = 760, 560
    for (n_, sx) in ((0, 1),):
        for e in (-1, 1):
            for i in range(-8, 9):
                q = P(92 * i, B * e, -120)
                for j_ in range(3): fill(w, q + UP * e * 44 * j_ + Z * (0, -28, 0)[j_], W.unit(P(0, -0.5 * e * (1 - j_), -1)), X, (42, 16, 88), W.BLUE if j_ == 1 and i % 2 else FRAME, "there was a word for it and it was picturesque", 446, 1130)
            for i in range(-5, 6):
                q = P(A * e, 92 * i, -120)
                for j_ in range(3): fill(w, q + X * e * 44 * j_ + Z * (0, -28, 0)[j_], W.unit(P(-0.5 * e * (1 - j_), 0, -1)), UP, (42, 16, 88), W.BLUE if j_ == 1 and i % 2 else FRAME, "there was a word for it and it was picturesque", 446, 1130)
            for f_ in (-1, 1): c = P(A * e + 30 * e, B * f_ + 30 * f_, -160); (disc(c, -Z, 98, FRAME, "there was a word for it and it was picturesque", 32, 20, lambda t: HILLS if t < 0.4 else W.BLUE if t < 0.7 else FRAME) if np.linalg.norm(c) < 1010 else None)
    # it had to be a bit broken, there is a castle
    def tower(x, y0, h_, R, z, part, bite):
        for m in range(h_):
            k = max(6, round(math.tau * R / 60))
            for n in range(k):
                v = math.tau * (n + 0.5 * (m % 2)) / k
                if m > h_ - 1 - (2 + bite * math.sin(v * 1.0 + bite)) or (m == h_ // 2 and n % 4 == 0): continue
                q = P(x + math.cos(v) * R, y0 + 62 * m, z + math.sin(v) * R); (fill(w, q, P(math.cos(v), 0, math.sin(v)), UP, (59, 14, math.tau * R / k * 0.9), W.BLUE if (n + 2 * m) % 6 == 0 else HILLS, part, 446, 1130) if 450 < np.linalg.norm(q) < 1090 else None)
    tower(-560, -330, 12, 110, 260, "it had to be a bit broken", 1.6); tower(-330, -330, 7, 86, 420, "it had to be a bit broken", 2.2); tower(590, -330, 6, 74, 330, "it had to be a bit broken", 1.2)
    for m in range(4): [fill(w, P(-470 + 56 * i, -330 + 62 * m, 380), -Z, UP, (59, 14, 53), W.BLUE if (i + m) % 5 == 0 else HILLS, "it had to be a bit broken", 446, 1130) for i in range(4 - m)]
    for r in range(4):
        for i in range(24): u = i / 23; x = -720 + 1440 * u; y = -440 + (110 + 60 * r) * math.sin(2.2 * u + 1.3 * r) ** 2 + 60 * r; q = P(x, y, 330 + 110 * r); dx = P(1, (110 + 60 * r) * math.sin(2 * (2.2 * u + 1.3 * r)) * 2.2 / 1440, 0); (fill(w, q, W.unit(np.cross(W.unit(dx), Z) * -1 * np.sign((np.cross(W.unit(dx), Z) * -1)[1]) - Z * 0.35), W.unit(dx), (104, 11, 58), W.BLUE if i % 7 == 3 else HILLS if r % 2 == 0 else FRAME, "people had started to look at hills", 446, 1130) if 450 < np.linalg.norm(q) < 1090 else None)
    # there was a lake, and he went back a bit
    for r in range(7):
        R = 300 + 112 * r; k = round(math.tau * R / 104)
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; q = P(math.cos(a) * R, -800 + 10 * math.sin(3 * a + 2 * r), math.sin(a) * R)
            sp = P(-120, -800, -560); ds = np.linalg.norm(q - sp)
            if ds < 120 or np.linalg.norm(q) > 1105: continue
            rk = 0.45 * math.sin(ds / 38) * math.exp(-ds / 260); fill(w, q + UP * 26 * math.cos(ds / 38) * math.exp(-ds / 260), W.unit(UP + W.unit(q - sp) * rk), P(-math.sin(a), 0, math.cos(a)), (106, 11, math.tau * R / k * 0.9), W.BLUE if (n + 2 * r) % 6 == 0 else LAKE, "there was a splash", 446, 1130)
    c = P(-120, -800, -560)
    for i in range(34): a = i * 2.39996; u = (i * 0.618) % 1; d = P(math.cos(a), 0, math.sin(a)); (tube(w, [c + d * 112, c + d * (150 + 30 * u) + UP * (70 + 90 * u), c + d * (196 + 50 * u) + UP * (90 + 100 * u), c + d * (230 + 60 * u) + UP * (40 + 60 * u)], [17, 13, 9, 12], LAKE, "there was a splash", 4, 34, lambda t, k: W.BLUE if t > 0.8 else LAKE) if i < 17 else fill(w, c + d * (90 + 210 * u) + UP * (190 + 120 * ((i * 0.7549) % 1)), W.unit(d + UP), W.unit(np.cross(d, UP)), (17, 14, 17), W.BLUE, "there was a splash", 446, 1130))
    # his hat was still on, and he has got his feet up
    bk = W.unit(P(-0.62, 0.72, -0.2)); b = c + UP * 96 + P(130, 60, 10); man(w, b, W.unit(P(-0.78, 0.34, -0.1)), W.unit(P(0.34, 0.8, -0.5)), FRAME, 1.5, ((1.4, 2.4), (1.2, 2.2)), 0.9, part="his hat was still on"); h = b + W.unit(P(-0.78, 0.34, -0.1)) * 294; hd(h, 46, W.unit(P(0.4, 0.6, -0.7)), W.BLUE, W.BLUE, "his hat was still on", True); up2 = W.unit(P(-0.78, 0.34, -0.1)); disc(h + up2 * 40, up2, 80, FRAME, "his hat was still on", 30, 11); ball(h + up2 * 58, P(44, 40, 44), FRAME, "his hat was still on", 21, 9)
    # and he was drawing, and she was called Grizzle and somebody had cut off her tail
    e0 = P(210, -770, -560); g = W.unit(P(-0.75, 0.1, -0.65)); s_ = W.unit(np.cross(UP, g)); [rod(e0 + s_ * x_ - g * y_ * 1.0, e0 + UP * 260, 13, HILLS, "he was drawing and he wanted to get it all in", 44) for x_, y_ in ((-90, 0), (90, 0), (0, 110))]; [fill(w, e0 + UP * (190 + 50 * j_) + s_ * 50 * i + g * 26, g, UP, (47, 13, 47), W.BLUE if abs(i) < 2 else FRAME, "he was drawing and he wanted to get it all in", 446, 1130) for i in (-2, -1, 0, 1, 2) for j_ in (-1, 0, 1)]; [fill(w, e0 + UP * (150 + 34 * j_) + s_ * (-40 + 20 * i) + g * 40, g, UP, (30, 10, 17), HILLS, "he was drawing and he wanted to get it all in", 446, 1130) for i, h_ in enumerate((3, 1, 1, 2)) for j_ in range(h_)]
    beast(w, P(520, -790, -330), UP, W.unit(P(-0.85, 0, -0.5)), HILLS, 1.9, legs=84, neck=(66, 84), ears=9, nose=52, trim=W.BLUE, part="she was called Grizzle"); 
    p0 = P(-520, -790, -360); rod(p0, p0 + UP * 330, 24, FRAME, "there was a post with no writing on it", 56); [fill(w, p0 + UP * (300 - 74 * i) + X * (60 + 0 * i) * (1 if i % 2 else -1) + X * 52 * j_, W.unit(P(0.2, 0, -1)), X, (50, 15, 49), W.BLUE, "there was a post with no writing on it", 446, 1130) for i in range(3) for j_ in (-1, 0, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his hat was still on", "he was drawing and he wanted to get it all in", "she was called Grizzle", "there was a post with no writing on it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "splash": eye([-50, -300, -1750], [-60, -690, -560], 46),
    "grizzle": eye([450, -350, -1750], [400, -640, -440], 44),
    "picture": eye([0, 120, -1900], [0, 60, 0], 66),
}
PARTS = {"nucleus": "Druse", "membrane": "Rainclouds", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "WaterNet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Fuchsia", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Caddis", "Charge", 4), ("Sunbittern", "Time", 4), ("Chelodina", "Mass", 4), ("Fox", "Time", 2), ("Salamander", "Space", 4))]
HIVES = []
