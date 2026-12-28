"""He is a king and he has got a chicken, and somebody has run in.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadgivenhersomecornonlythismorning"
SEED = 3777
NAME = "He Said But She Has Only Just Had Her Breakfast"
DESCRIPTION = "There was an emperor, and he was not very good at it. And he had been one since he was ten. And he lived in a town with water all round it, because nobody could get at him there. And he liked chickens. And he had a lot of them, and he gave them all names, and he fed them himself, out of his hand. And there was a big one, and she was his best one, and she was called Rome. And there was a man with a big beard, and he had an army, and he was cross, because they had said that they would pay him and they had not. And he went to the real Rome. And he sat outside. And they said, you will have to give us some gold. And they gave him some, and some pepper, they had a lot of pepper. And then somebody opened the gate. And it was the first time for eight hundred years. And a man ran all the way to tell the emperor. And it was the man who looked after the birds. And he came in, and he was out of breath, and he said, Rome has perished. And the emperor stood up, and he had gone white. And he said, but she was just eating out of my hand. And the man had to explain. And he said, no, sir. It is the city. And the emperor sat down again. And he let out his breath. And he said, oh, thank goodness, my friend. I thought you meant the hen. And she had come in by then. She was under the chair. And she had not perished at all."
SUBJECT = "The emperor Honorius at Ravenna and his pet hen named Roma, on hearing of the sack of Rome by Alaric in 410, told by Procopius."
ORIGIN = {
    "maker": "a boy who was made emperor when he was ten",
    "today": "she is under the chair, and he has gone white",
    "needs": "some corn, and not the hard sort",
}
HEN, WATER, PURPLE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # there was a big one, and she was his best one, and she was called Rome, and she has got the core in her
    c0 = P(0, -10, 40)
    for m in range(12):
        ph = math.pi * (m + 0.5) / 12; cy = -math.cos(ph)
        for n in range(max(6, round(math.sin(ph) * 32))):
            k = max(6, round(math.sin(ph) * 32)); a = math.tau * (n + 0.5 * (m % 2)) / k; o = P(math.cos(a) * math.sin(ph), cy, math.sin(a) * math.sin(ph)); fa = abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2)))
            q = c0 + o * P(700, 540, 560) * (1 + 0.12 * max(0, -o[0]) * max(0, o[1]))
            if (fa < 0.8 and abs(cy) < 0.72) or np.linalg.norm(q) < 480: continue
            nn = W.unit(o * P(1, 1.4, 1.3) + X * 0.3); al = W.unit(-X - nn * (-X @ nn) - UP * 0.15); fill(w, q, nn, al, (math.tau * 600 * math.sin(ph) / k * 0.86, 9, 118), W.BLUE if (n + 2 * m) % 7 == 0 else PURPLE if m in (3, 8) else HEN, "there was a big one and she was his best one", 446, 1130)
    # her neck and her head, and she is looking at you
    nk = [P(500, 270, -60), P(600, 440, -140), P(590, 600, -220)]; tube(w, nk, [230, 160, 116], HEN, "she was called Rome", 15, 52, lambda t, k: W.BLUE if k % 3 == 1 else HEN); hh = P(570, 690, -260); ball(hh, P(122, 112, 112), HEN, "she was called Rome", 52, 11)
    lk = W.unit(P(-0.45, -0.1, -1)); lk2 = W.unit(P(0.7, -0.05, -0.75)); tube(w, [hh + lk2 * 108, hh + lk2 * 154 - UP * 10, hh + lk2 * 196 - UP * 30], [42, 30, 9], PURPLE, "she was called Rome", 7, 26); disc(hh + P(-30, 26, -112), W.unit(P(-0.2, 0.1, -1)), 30, W.BLUE, "she was called Rome", 18, 10); disc(hh + P(-32, 26, -128), W.unit(P(-0.2, 0.1, -1)), 13, PURPLE, "she was called Rome", 12, 9)
    for i in range(4): q = hh + P(-66 + 42 * i, 122 + (14, 34, 30, 8)[i], 0); (fill(w, q, -Z, UP, (37, 24, 70 + (0, 20, 14, 0)[i]), PURPLE, "she was called Rome", 446, 1130) if np.linalg.norm(q) < 1100 else None)
    [fill(w, hh + lk2 * 98 - UP * (84 + 34 * m) - Z * 10, lk2, UP, (32 - 6 * m, 14, 32), PURPLE, "she was called Rome", 446, 1130) for m in range(2)]
    # her tail
    for i in range(7):
        b = P(-560, 260 - 34 * i, 40); d = W.unit(P(-0.62 - 0.12 * i, 1.0 - 0.13 * i, 0.06 * (i - 3))); [fill(w, b + d * (70 + 74 * j_) - X * 7 * j_ * j_, W.unit(np.cross(d, Z)), d, (64 - 5 * abs(j_ - 2), 11, 70), W.BLUE if j_ == 4 or (i % 3 == 0 and j_ == 1) else PURPLE if i % 3 == 1 else HEN, "there was a big one and she was his best one", 446, 1130) for j_ in range(5) if np.linalg.norm(b + d * (70 + 74 * j_)) < 1080]
    # her legs
    for x in (-150, 170): tube(w, [P(x, -545, 0), P(x + 20, -660, -20), P(x, -790, -30)], [40, 26, 22], PURPLE, "she had not perished at all", 8, 38, lambda t, k: W.BLUE if k % 3 == 1 else PURPLE); [tube(w, [P(x, -790, -30), P(x + 100 * math.sin(v), -806, -30 - 110 * math.cos(v))], [20, 11], PURPLE, "she had not perished at all", 6, 34) for v in (-0.6, 0, 0.6, math.pi)]
    # he fed them himself, out of his hand
    b = P(-330, -830, -640); g = W.unit(P(0.75, 0, -0.5)); man(w, b, UP, g, PURPLE, 1.75, ((1.4, 1.5), (0.6, 0.9)), 0.0, part="he fed them himself out of his hand"); h = b + UP * 343; hd(h, 58, W.unit(g + UP * 0.2 - Z * 0.5), W.BLUE, HEN, "he fed them himself out of his hand"); [fill(w, h + UP * 58 + P(math.cos(v), 0, math.sin(v)) * 54, P(math.cos(v), 0, math.sin(v)), UP, (26, 11, 34 if i % 2 else 54), HEN if i % 2 else W.BLUE, "he fed them himself out of his hand", 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 12, endpoint=False))]; [fill(w, b + UP * 14 + P(math.cos(v), 0, math.sin(v)) * 104, W.unit(P(math.cos(v), 0.7, math.sin(v))), UP, (54, 11, 74), W.BLUE if i % 3 == 0 else PURPLE, "he fed them himself out of his hand", 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 11, endpoint=False))]
    for i in range(16): a = i * 2.4; q = P(-40 + 150 * math.cos(a) * ((i * 0.618) % 1), -800, -650 + 90 * math.sin(a) * ((i * 0.618) % 1)); fill(w, q, UP, X, (17, 14, 17), W.BLUE if i % 3 == 0 else HEN, "somebody had given her some corn", 446, 1130)
    # and he liked chickens, and he had a lot of them
    for n, (x, z, s_) in enumerate(((150, -760, 1), (330, -690, -1), (480, -600, 1), (-560, -520, 1), (640, -430, -1))): c = P(x, -790, z); f = P(s_, 0, -0.3); f = W.unit(f); ball(c, P(50, 42, 40), W.BLUE if n % 2 else WATER, "he had a lot of them and he gave them all names", 26, 9); ball(c + f * 46 + UP * 56, 22, W.BLUE if n % 2 else WATER, "he had a lot of them and he gave them all names", 10, 8); fill(w, c + f * 72 + UP * 54, f, UP, (11, 24, 11), PURPLE, "he had a lot of them and he gave them all names", 446, 1130); fill(w, c + f * 46 + UP * 86, UP, f, (10, 20, 30), PURPLE, "he had a lot of them and he gave them all names", 446, 1130); [fill(w, c - f * 50 + UP * (22 + 24 * i) - f * 14 * i, W.unit(-f + UP * 0.4), UP, (34, 9, 40), HEN, "he had a lot of them and he gave them all names", 446, 1130) for i in range(2)]
    # a man ran all the way, and he was out of breath
    b = P(690, -800, -250); g = W.unit(P(-0.8, 0, -0.5)); ld = W.unit(UP + g * 0.3); man(w, b, ld, W.unit(g - ld * (g @ ld)), WATER, 1.45, ((1.2, 2.3), (0.6, 2.4)), 1.4, part="a man ran all the way to tell the emperor"); hd(b + ld * 284, 46, g, W.BLUE, HEN, "a man ran all the way to tell the emperor")
    # he lived in a town with water all round it
    for r in range(5): R = 440 + 124 * r - (0 if r else 40); k = round(math.tau * R / 116); [fill(w, P(math.cos(a) * R, -850 + 0 * r, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (112, 11, math.tau * R / k * 0.92), W.BLUE if (n + r) % 3 == 0 else WATER, "a town with water all round it", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 850) < 1115]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she was called Rome", "he fed them himself out of his hand", "a man ran all the way to tell the emperor", "he had a lot of them and he gave them all names")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "head": eye([350, 620, -1550], [540, 580, -180], 46),
    "emperor": eye([-150, -450, -1700], [-200, -640, -640], 46),
    "side": eye([-1500, 200, -1500], [-50, 0, 0], 60),
}
PARTS = {"nucleus": "Druse", "membrane": "Tracery", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maize", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Carrot", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Helix", "Time", 4), ("Micromys", "Space", 4), ("Gallus", "Charge", 4), ("StagBeetle", "Mass", 4), ("WeaverBird", "Time", 4))]
HIVES = []
