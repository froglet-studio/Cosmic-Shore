"""He is on a bicycle and he has got his hand up.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hewasdoingeightandyouwereallowedtwo"
SEED = 3821
NAME = "He Was Doing Eight and You Were Only Allowed to Do Two"
DESCRIPTION = "It is a motor car and there is a policeman after it. Walter Arnold, in Kent. It was in 1896, and he had got a motor car, and there were about twenty of them in the whole country. And he went through Paddock Wood, past the policeman's house, and the policeman was having his dinner. And he saw it go past the window, and there was no horse. So he put his helmet on, and he got his bicycle, and he went after it. And it was going at eight miles an hour. And you were only allowed two. And you had to have a man walking in front of you with a red flag, and he had not got one. And the policeman went after him for five miles, and he was still chewing. And he caught him up. It was the first time that anybody had ever been stopped for it. They made him pay a shilling. And he sold cars, so he did not mind at all, it was in all the papers. And that same year they said you could do fourteen. And they all drove to Brighton, and somebody tore up a flag."
SUBJECT = "walter arnold, first speeding fine, paddock wood kent 1896, chased by a constable on a bicycle"
ORIGIN = {
    "maker": "a policeman who was in the middle of his dinner",
    "today": "he is still chewing",
    "needs": "your licence, only there is not one yet",
}
HELMET, CAR, ROAD = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # he put his helmet on, and the core is his face, and he has got his mouth full
    for m in range(11):
        ph = math.radians(8 + 80 * m / 10); k = max(6, round(46 * math.sin(ph)))
        for n in range(k):
            a = math.tau * (n + 0.5 * (m % 2)) / k; o = P(math.cos(a) * math.sin(ph), math.cos(ph), math.sin(a) * math.sin(ph)); q = P(o[0] * 590, 150 + o[1] * 800, o[2] * 610)
            if np.linalg.norm(q) > 1010 or np.linalg.norm(q) < 480: continue
            fill(w, q, W.unit(P(o[0], o[1] * 0.7, o[2])), P(-math.sin(a), 0, math.cos(a)), (112, 9, math.tau * 600 * math.sin(ph) / k * 0.92), W.BLUE if (n + m) % 6 == 0 else HELMET, "he put his helmet on", 446, 1130)
    ball(P(0, 985, 0), 52, W.BLUE, "he put his helmet on", 30, 12); [fill(w, P(math.cos(v) * R, 140 - 34 * (R > 640) - (50 if math.sin(v) < -0.4 else 0) * (R > 640), math.sin(v) * R), W.unit(UP + 0.3 * P(math.cos(v), 0, math.sin(v))), P(-math.sin(v), 0, math.cos(v)), (78, 16, math.tau * R / 40 * 0.92), HELMET if i % 5 else W.BLUE, "he put his helmet on", 446, 1130) for R in (630, 712) for i, v in enumerate(np.linspace(0, math.tau, 40, endpoint=False))]
    ct = P(0, 440, -585); [fill(w, ct + P(math.cos(v) * r_, math.sin(v) * r_ * 1.15, -10 * (r_ < 60)), W.unit(P(0, 0.35, -1)), P(math.cos(v), math.sin(v), 0), (44, 18, 40), W.BLUE if i % 2 else CAR, "he put his helmet on", 446, 1130) for r_, k in ((30, 5), (78, 11), (126, 11)) for i, v in enumerate(np.linspace(0, math.tau, k, endpoint=False))]
    # a moustache, and there is some gravy
    for e in (-1, 1): tube(w, [P(20 * e, -150, -560), P(150 * e, -190, -560), P(290 * e, -180, -500), P(380 * e, -100, -420), P(420 * e, -20, -370)], [52, 66, 52, 32, 10], CAR, "he was still chewing", 11, 44, lambda t, k: W.BLUE if k % 4 == 0 else CAR); [fill(w, P(math.sin(v) * 545 * e, 100 - 560 * (1 - math.cos(v)) * 0.0 - 520 * math.sin(v * 0) , 0) if False else P(560 * e * math.cos(v), 90 - 520 * math.sin(v), -250), W.unit(P(e * math.cos(v), -math.sin(v), 0)), Z, (40, 16, 62), W.BLUE if i % 3 == 0 else HELMET, "he was still chewing", 446, 1130) for i, v in enumerate(np.linspace(0.05, math.pi / 2, 15))]
    for i in range(3): ball(P(-40 + 60 * i, -262 - 22 * (i % 2), -560), P(17, 14, 11), ROAD, "he was still chewing", 12, 9)
    # his collar and his buttons
    for m in range(3): R = 380 + 100 * m; y = -560 - 50 * m; k = round(math.tau * R / 96); [fill(w, P(math.cos(a) * R, y, math.sin(a) * R * 0.8), W.unit(P(math.cos(a) * 0.6, 1, math.sin(a) * 0.6)), P(-math.sin(a), 0, math.cos(a)), (104, 9, math.tau * R / k * 0.9), W.BLUE if n % 4 == 0 else CAR if m == 1 else HELMET, "he was having his dinner", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (m % 2)) / k]]
    # and there is the motor car, and it is doing eight
    c = P(330, -830, -520); f = W.unit(P(0.92, 0, -0.38)); s_ = np.cross(UP, f)
    for d_, R in ((-118, 92), (128, 70)):
        for e in (-1, 1): q = c + f * d_ + s_ * 96 * e + UP * (R - 50); [fill(w, q + (f * math.cos(v) + UP * math.sin(v)) * R, f * math.cos(v) + UP * math.sin(v), s_, (24, 18, math.tau * R / 18 * 0.92), W.BLUE if i % 6 == 0 else ROAD, "it was a motor car and there was no horse", 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 18, endpoint=False))]; [rod(q + (f * math.cos(v) + UP * math.sin(v)) * 14, q + (f * math.cos(v) + UP * math.sin(v)) * (R - 10), 9, CAR, "it was a motor car and there was no horse", 36) for v in np.linspace(0, math.tau, 8, endpoint=False)]
    [fill(w, c + f * 50 * i + s_ * 50 * j_ + UP * 66, UP, f, (46, 20, 46), CAR if (i + j_) % 3 else W.BLUE, "it was a motor car and there was no horse", 446, 1130) for i in range(-3, 4) for j_ in (-1, 0, 1)]; [fill(w, c + f * (-60 + 0 * i) + s_ * 50 * j_ + UP * (100 + 48 * i) - f * 16 * i, f, UP, (45, 18, 46), CAR, "it was a motor car and there was no horse", 446, 1130) for i in range(3) for j_ in (-1, 0, 1)]; [fill(w, c + f * 154 + s_ * 50 * j_ + UP * (92 + 40 * i) + f * 14 * i, f, UP, (37, 16, 46), CAR, "it was a motor car and there was no horse", 446, 1130) for i in range(2) for j_ in (-1, 0, 1)]
    q = c + f * 0 + UP * 98; sit(w, q, f, ROAD, 1.35, ((1.1, 1.5), (1.1, 1.5)), "he had not got a man with a flag"); hd(q + UP * 165, 43, W.unit(f - s_ * 0.5), W.BLUE, CAR, "he had not got a man with a flag"); disc(q + UP * 196, UP, 56, ROAD, "he had not got a man with a flag", 25, 11); rod(c + f * 90 + UP * 80, c + f * 84 + UP * 190, 12, W.BLUE, "he had not got a man with a flag", 36); disc(c + f * 80 + UP * 200, W.unit(UP - f * 0.3), 34, W.BLUE, "he had not got a man with a flag", 16, 9)
    # and he got his bicycle and he went after it
    c = P(-330, -830, -520); f = W.unit(P(0.92, 0, 0.0)); s_ = np.cross(UP, f)
    for d_ in (-116, 116): q = c + f * d_ + UP * 40; [fill(w, q + (f * math.cos(v) + UP * math.sin(v)) * 88, f * math.cos(v) + UP * math.sin(v), s_, (18, 14, 28), W.BLUE if i % 5 == 0 else ROAD, "he got his bicycle and he went after it", 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 19, endpoint=False))]; [rod(q, q + (f * math.cos(v) + UP * math.sin(v)) * 78, 7, W.BLUE, "he got his bicycle and he went after it", 36) for v in np.linspace(0, math.tau, 8, endpoint=False)]
    [rod(c + f * a_[0] + UP * a_[1], c + f * b_[0] + UP * b_[1], 12, CAR, "he got his bicycle and he went after it", 40) for a_, b_ in (((-116, 40), (-46, 150)), ((-46, 150), (80, 150)), ((-10, 46), (-46, 150)), ((-10, 46), (80, 150)), ((-116, 40), (-10, 46)), ((116, 40), (72, 190)))]
    q = c - f * 52 + UP * 166; sit(w, q, f, HELMET, 1.45, ((1.2, 1.6), (0.9, 2.9)), "he got his bicycle and he went after it"); h = q + UP * 177; hd(h, 45, f, W.BLUE, CAR, "he got his bicycle and he went after it"); [fill(w, h + UP * (28 + 24 * m) + P(math.cos(v), 0, math.sin(v)) * (50, 46, 34, 16)[m], W.unit(P(math.cos(v), 0.3 + 0.3 * m, math.sin(v))), UP, (25, 11, (32, 29, 22, 12)[m]), W.BLUE if m == 0 else HELMET, "he got his bicycle and he went after it", 446, 1130) for m in range(4) for v in np.linspace(0, math.tau, 9, endpoint=False)]
    for r in range(6):
        R = 330 + 118 * r; k = round(math.tau * R / 118)
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; y = -888 if math.sin(a) < 0.05 else -760
            if math.hypot(R, y) < 1112: fill(w, P(math.cos(a) * R, y, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (110, 10, math.tau * R / k * 0.92), W.BLUE if (n + r) % 6 == 0 else CAR if (n + r) % 6 == 3 else ROAD, "he went after him for five miles", 446, 1130)
    for i in range(24): a = math.radians(4 + 172 * i / 23); o = P(math.cos(a), 0, math.sin(a)); q = o * 850 + UP * -690; [fill(w, q + UP * 62 * m, -o, UP, (58, 10, 62 + 26 * (m > 0)), W.BLUE if (i + m) % 6 == 0 else ROAD if i % 3 else CAR, "he went after him for five miles", 446, 1130) for m in range(2 + (i * 5) % 4)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was a motor car and there was no horse", "he had not got a man with a flag", "he got his bicycle and he went after it", "he was still chewing")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "car": eye([350, -450, -1750], [330, -720, -520], 42),
    "bicycle": eye([-350, -450, -1750], [-330, -700, -520], 42),
    "face": eye([250, 150, -1700], [0, 120, 0], 66),
}
PARTS = {"nucleus": "Dice", "membrane": "Gaslights", "cytoplasm": ("Cog", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cherry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tipula", "Space", 4), ("SugarGlider", "Space", 3), ("Sagittarius", "Time", 4), ("Musca", "Mass", 4), ("Cockroach", "Time", 3))]
HIVES = []
