"""He lives on the train and he has got a coat made of medals.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itclinkedsomuchthattheycouldhearhimcoming"
SEED = 3726
NAME = "He Liked the Bags and He Went Wherever They Went"
DESCRIPTION = "He was only a dog, and he was a scruffy one, and it was raining, and somebody had left the post office door open. And he went in, and he went to sleep on the mail bags. And there was something about how they smelled. And in the morning they put the bags on the train, and he got on the train. And he slept on them all the way to New York, and he looked out, and he slept on them all the way back. And after that he went wherever they went. And one day a bag fell off a cart and nobody saw, and he sat on it until they came. And they put a little tag on him, to say who he was, and at the next place they put another one on, to say that he had been. And everybody did. And there were hundreds. And they were brass, and there were some that were good for a loaf of bread, and it was so many that he could not hold his head up. So somebody made him a coat, and they sewed them all on, and he clinked. And no train that he was on ever had an accident, and they noticed that. And he went all the way round the world, with a blanket and a brush, and it took him a hundred and thirty two days, and the emperor of Japan gave him one with the sun on. And he came home. And he went in, and he had a look round. And he went to sleep on the bags."
SUBJECT = "Owney, the stray terrier of the Albany post office, mascot of the Railway Mail Service, with his jacket of mail tags, 1888 to 1897."
ORIGIN = {
    "maker": "whoever left the post office door open",
    "today": "a hundred and thirty two days",
    "needs": "the emperor of Japan",
}
OWNEY, TAG, TRAIN = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # he went wherever they went: the line goes all the way round, and it comes back to where he got on
    for n in range(72):
        a = math.tau * n / 72; o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a))
        if o[2] < -0.6 and 0.02 < o[0] < 0.66: continue
        fill(w, o * 800 - UP * 330, UP, o, (34, 14, 236), W.BLUE if n % 4 == 0 else TAG, "the line goes all the way round", 446, 1130); [fill(w, o * R - UP * 314, UP, t, (20, 16, math.tau * R / 72 * 0.94), TRAIN, "the line goes all the way round", 446, 1130) for R in (730, 870)]
    def van(a, D_, L, part, roof=True):
        o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); c = o * 800 - UP * 270; m_ = round(L / 60)
        for i in range(m_):
            x = (i - (m_ - 1) / 2) * 60
            for j_ in range(4): [fill(w, c + t * x + o * 78 * e + UP * (52 * j_ + 26), o * e, UP, (56, 12, 49), W.BLUE if j_ == 2 and i % 2 else D_, part, 446, 1130) for e in (-1, 1)]
            for j_ in (-1, 0, 1): fill(w, c + t * x + o * 58 * j_ + UP * (222 - 12 * abs(j_)), W.unit(UP + o * 0.3 * j_), t, (54, 12, 57), TAG if D_ is not TAG else W.BLUE, part, 446, 1130)
        for e in (-1, 1): [fill(w, c + t * (m_ - 1) * 30 * e * 1.08 + o * 52 * i + UP * (52 * j_ + 26), t * e, UP, (48, 12, 49), D_ if i else W.BLUE, part, 446, 1130) for i in (-1, 0, 1) for j_ in range(4)]
        for x in (-0.32, 0.32): [disc(c + t * L * x + o * 88 * e - UP * 14, o * e, 38, W.BLUE, part, 20, 11) for e in (-1, 1)]
    for n in range(7): van(math.radians(-128 - 34 * (n + 1)), (TRAIN, OWNEY, TRAIN)[n % 3], 420, "they put the bags on the train and he got on the train")
    # the engine
    a = math.radians(-128); o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); c = o * 800 - UP * 210; tube(w, [c - t * 170, c + t * 190], [84, 84], TRAIN, "no train that he was on ever had an accident", 13, 50, lambda t_, k: W.BLUE if k % 3 == 2 else TRAIN); disc(c + t * 196, t, 78, W.BLUE, "no train that he was on ever had an accident", 26, 12); tube(w, [c + t * 130 + UP * 80, c + t * 130 + UP * 160, c + t * 130 + UP * 220], [28, 32, 62], TAG, "no train that he was on ever had an accident", 9, 42); [fill(w, c - t * 200 + o * 56 * i + UP * (40 + 56 * j_), -t, UP, (52, 12, 53), OWNEY if j_ < 3 else W.BLUE, "no train that he was on ever had an accident", 446, 1130) for i in (-1, 0, 1) for j_ in range(4)]; [disc(c + t * x + o * 92 * e - UP * 86, o * e, 58, OWNEY, "no train that he was on ever had an accident", 24, 12, lambda q: W.BLUE if q < 0.4 else OWNEY) for x in (-120, 10, 140) for e in (-1, 1)]
    for m in range(7): v = a - 0.13 * m + 0.16; q = P(math.cos(v) * 800, 130 + 62 * m, math.sin(v) * 800); (ball(q, 50 + 9 * m, W.BLUE, "no train that he was on ever had an accident", 30, 10) if np.linalg.norm(q) < 1010 else None)
    # there he is, on the bags, in his coat, and he could not hold his head up
    c = P(230, -640, -560); f = W.unit(P(-0.55, 0, -0.85)); s_ = np.cross(UP, f)
    for (x, y, z, R) in ((-190, -140, 40, 130), (30, -150, -60, 140), (230, -140, 60, 130), (90, -130, 170, 120), (-90, -130, 190, 120)): q = c + P(x, y, z); ball(q, (R, 84, R * 0.9), TRAIN, "he liked the feel of the bags", 42, 11, lambda u: W.BLUE if abs(u[0]) < 0.12 else TRAIN)
    tube(w, [c - f * 110 - UP * 20, c - f * 50 + UP * 90, c + f * 40 + UP * 230, c + f * 80 + UP * 310], [110, 118, 92, 60], OWNEY, "he was only a dog and he was a scruffy one", 13, 42, lambda t, k: W.BLUE if k % 5 == 0 else OWNEY); h = c + f * 130 + UP * 390; ball(h, 98, OWNEY, "he was only a dog and he was a scruffy one", 32, 12, lambda u: W.BLUE if u @ f > 0.6 and u[1] < 0.3 else OWNEY); tube(w, [h + f * 70 - UP * 22, h + f * 150 - UP * 40], [52, 38], W.BLUE, "he was only a dog and he was a scruffy one", 9, 38); ball(h + f * 178 - UP * 34, 24, TRAIN, "he was only a dog and he was a scruffy one", 14, 8); [ball(h + f * 84 + s_ * 38 * e + UP * 26, 15, TAG, "he was only a dog and he was a scruffy one", 11, 8) for e in (-1, 1)]; [tube(w, [h + s_ * 72 * e + UP * 60, h + s_ * 110 * e + UP * 96, h + s_ * 142 * e + UP * 20], [32, 30, 14], TRAIN, "he was only a dog and he was a scruffy one", 6, 38) for e in (-1, 1)]
    [tube(w, [c + f * 110 + s_ * 58 * e + UP * 170, c + f * 140 + s_ * 58 * e - UP * 40], [36, 32], OWNEY, "he was only a dog and he was a scruffy one", 8, 42) for e in (-1, 1)]; tube(w, [c - f * 190, c - f * 250 + UP * 90, c - f * 210 + UP * 190], [26, 22, 12], OWNEY, "he was only a dog and he was a scruffy one", 6, 38)
    for i in range(22):
        z_ = (i * 0.618) % 1; v = i * 2.399; ax = c + f * (-40 + 120 * z_) + UP * (60 + 230 * z_); q_ = s_ * math.cos(v) + W.unit(f - UP * 0.4) * math.sin(v); disc(ax + q_ * (142 - 34 * z_), q_, 26, TAG if i % 4 else W.BLUE, "somebody made him a coat and they sewed them all on", 17, 11)
    # and everybody did: every place he had been
    for n in range(30):
        a = math.tau * n / 30; o = P(math.cos(a), 0, math.sin(a)); y = 560 + 130 * math.sin(3 * a) + 60 * (n % 2); c2 = o * 720 + UP * y; g = W.unit(P(math.cos(a), 0.0, math.sin(a)))
        if np.linalg.norm(c2) > 1000 or (o[2] < -0.5 and n % 2): continue
        disc(c2, g, 78, TAG if n % 3 else TRAIN, "at the next place they put another one on", 26, 12, lambda t, n=n: W.BLUE if 0.62 < t < 0.85 else TAG if n % 3 else TRAIN); rod(c2 + UP * 82, c2 + UP * 150, 10, W.BLUE, "at the next place they put another one on", 40, 0)
    # and the emperor gave him one with the sun on
    c2 = P(-430, 330, -640); g = W.unit(P(0.1, 0, -1)); disc(c2, g, 140, TAG, "the emperor of Japan gave him one with the sun on", 34, 14, lambda t: W.BLUE if t > 0.8 else TAG); [rod(c2 + (X * math.cos(v) + UP * math.sin(v)) * 156, c2 + (X * math.cos(v) + UP * math.sin(v)) * 214, 22, OWNEY, "the emperor of Japan gave him one with the sun on", 50, 0) for m in range(14) for v in [math.tau * m / 14]]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was only a dog and he was a scruffy one", "somebody made him a coat and they sewed them all on", "the emperor of Japan gave him one with the sun on", "he liked the feel of the bags")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "round": eye([0, 200, -2200], [0, -40, 0], 74),
    "coat": eye([-150, -350, -1650], [200, -440, -500], 52),
    "train": eye([-1100, 500, -1200], [0, -200, 0], 76),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Signals", "cytoplasm": ("Suitcase", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Fuchsia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Harvestman", "Time", 4), ("Dryocopus", "Mass", 4), ("Greyhound", "Space", 4), ("Fox", "Time", 2), ("Poodle", "Charge", 4))]
HIVES = []
