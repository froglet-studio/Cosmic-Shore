"""It is a horse and he is having you to stay.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hewenthomeandhemovedintothestable"
SEED = 3582
NAME = "They Were Very Kind About It and They Said He Had to Go"
DESCRIPTION = "He got off a boat and he did not know where he was, and there were some things up a tree, and they were horrid, and they threw things. And then two horses came along. And they looked at him all over, and they looked at his shoes, and they had a talk about his gloves. And one of them said a word, and he said it back. And they were so surprised. And they took him home, and there were some horses in there, and they were sitting down, and they were threading needles. And he stayed for three years. And they had milk, and they had oats, and he had to make his own bread. And they did not have a word for lying, they said that it was the thing which is not. And he told them about where he lived, and he said that we have horses. And they said, oh, lovely, and what do they do. And he told them. And nobody said anything for a bit. And the ones up the tree, they were called Yahoos. And they had got two hands and they had got a nose, and he did not like to look at them, because he had seen himself in a pond. And the horses had a meeting. And they said, he is very nice but he is one of those. And so he had to go home, and he kissed the hoof. And he got home and his wife gave him a cuddle and he fainted. And he bought two horses, and he goes out and he talks to them for four hours every day, and he thinks that they understand him quite well."
SUBJECT = "The fourth part of Gulliver's Travels by Jonathan Swift, 1726: the voyage to the country of the Houyhnhnms, the reasoning horses, and the Yahoos; the sorrel nag, the word for the thing which is not, and Gulliver at home in his stable."
ORIGIN = {
    "maker": "somebody very sensible",
    "today": "they are having a talk about his gloves",
    "needs": "somebody who can thread a needle",
}
HORSE, HUT, MAN = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    nk = [P(820, -520, 60), P(810, -130, 40), P(735, 250, 10), P(560, 540, -30), P(310, 690, -70), P(90, 730, -110)]   # and it was a horse, and he looked at him all over: the core is under his neck
    tube(w, nk, [210, 180, 146, 122, 108, 112], HORSE, "it was a horse and he looked at him all over", 19, 62, lambda t, k: W.BLUE if (k * 7 + int(t * 29)) % 19 == 0 else HORSE)
    hx = [P(20, 740, -120), P(-150, 700, -150), P(-330, 590, -190), P(-490, 440, -230), P(-610, 310, -250), P(-680, 220, -260)]; tube(w, hx, [150, 208, 170, 112, 118, 74], HORSE, "he looked at his face", 19, 50, lambda t, k: W.BLUE if t > 0.90 or 0.60 < t < 0.64 else HORSE)
    [fill(w, P(-60 - 86 * m, 960 - 104 * m - 6 * m * m * 0, -200 - 12 * m), P(-0.75, 0.65, -0.5), P(-0.64, -0.77, 0), (60 - 5 * m, 22, 122), W.BLUE, "he looked at his face", 446, 1130) for m in range(6) if np.linalg.norm(P(-60 - 86 * m, 960 - 104 * m, -200 - 12 * m)) < 1100]
    disc(P(-200, 760, -372), P(-0.15, 0.1, -1), 58, MAN, "he looked at his face", 28, 24, lambda t: MAN if t > 0.4 else W.BLUE); disc(P(-640, 330, -385), P(-0.3, 0.1, -1), 30, MAN, "he looked at his face", 20, 20); [fill(w, P(-470 - 44 * m, 330 - 34 * m, -352), P(-0.1, 0, -1), P(-0.8, -0.6, 0), (18, 20, 54), MAN, "he looked at his face", 446, 1130) for m in range(4)]
    for g in (-1, 1): tube(w, [P(20, 880, -120 + 84 * g), P(60, 970, -120 + 104 * g), P(50, 1060, -120 + 90 * g)], [64, 58, 10], HORSE, "he looked at his face", 9, 36, lambda t, k: W.BLUE if t < 0.25 or k % 3 == 0 else HORSE)
    for m in range(26):
        u = m / 25; j = min(4, int(u * 5)); f = u * 5 - j; c = nk[j] + (nk[j + 1] - nk[j]) * f; d = W.unit(nk[j + 1] - nk[j]); o = W.unit(np.cross(Z, d)); o = -o if o @ c < 0 else o; R = [210, 180, 146, 122, 108, 112]; r_ = R[j] + (R[j + 1] - R[j]) * f
        [(fill(w, c + o * (r_ + 88 + 14 * (m % 2)) + Z * (30 * g), Z, o * 0.8 - d * 0.6, (42, 18, 132), W.BLUE if (m + v) % 2 == 0 else HUT, "they looked at his shoes", 446, 1130) if np.linalg.norm(c + o * (r_ + 88)) < 1072 else None) for v in (0,) for g in (-1, 1)]
    b = P(-600, -700, -470); man(w, b, UP, W.unit(P(0.5, 0.6, -0.6)), MAN, 2.4, ((1.1, 2.4), (0.7, 0.6)), 0.2, part="he said it back"); hd(b + UP * 462, 76, P(0.3, 0.7, -0.6), MAN, W.BLUE, "he said it back", 1.3); [fill(w, b + UP * (538 + 36 * v), UP, X, (150 - 60 * v, 16 + 20 * v, 150 - 60 * v), W.BLUE if v == 0 else HUT, "he said it back", 446, 1130) for v in (0, 1)]
    [fill(w, P(-380 + 30 * v, 180 - 34 * v, -420) + P(-300, -10, 60), P(0.2, 0, -1), UP, (30, 13, 74), W.BLUE, "they had a talk about his gloves", 446, 1130) for v in range(3)]
    tb = P(270, -600, -560); [fill(w, tb + P(74 * i, 0, 70 * j), UP, X, (70, 22, 66), W.BLUE if (i + j) % 2 else HUT, "they were sitting down", 446, 1130) for i in range(-2, 3) for j in (-1, 0, 1)]; [rod(tb + P(150 * a, -16, 70 * c_), tb + P(150 * a, -190, 70 * c_), 22, HUT, "they were sitting down", 46) for a in (-1, 1) for c_ in (-1, 1)]
    for e in (-1, 1):                                                         # and there were some horses in there, and they were sitting down, and they were threading needles
        c = tb + P(290 * e, -60, 10); f = P(-e, 0, 0); ball(c, (104, 128, 88), HORSE, "they were sitting down", 34, 14, lambda q: W.BLUE if q[1] < -0.7 else HORSE); tube(w, [c + UP * 100, c + P(-20 * e, 220, 0)], [66, 50], HORSE, "they were sitting down", 10, 40); hq = c + P(-30 * e, 260, 0); tube(w, [hq + P(20 * e, 10, 0), hq + P(-70 * e, -10, -10), hq + P(-140 * e, -56, -20)], [54, 44, 36], HORSE, "they were sitting down", 9, 36, lambda t, k: W.BLUE if t > 0.86 else HORSE); [tube(w, [hq + P(20 * e, 50, 24 * g), hq + P(24 * e, 104, 30 * g)], [18, 7], HORSE, "they were sitting down", 6, 28) for g in (-1, 1)]; [fill(w, c + P(20 * e + 26 * e * 1, 210 - 44 * m, 0), Z, P(0, 1, 0), (26, 17, 40), HUT, "they were sitting down", 446, 1130) for m in range(4)]
        tube(w, [c + P(-70 * e, 50, -60), c + P(-150 * e, 80, -80), c + P(-190 * e, 120, -90)], [36, 28, 28], HORSE, "they were threading needles", 8, 36, lambda t, k: W.BLUE if t > 0.75 else HORSE)
    rod(tb + P(-60, 90, -70), tb + P(80, 190, -70), 15, W.BLUE, "they were threading needles", 40); tube(w, [tb + P(74, 186, -70), tb + P(130, 160, -76), tb + P(150, 90, -80), tb + P(110, 40, -84)], [10, 10, 10, 10], MAN, "they were threading needles", 5, 34)
    tr = P(-860, -560, 330); tube(w, [tr, tr + P(-10, 340, 10), tr + P(40, 540, 20), tr + P(90, 680, 30)], [84, 70, 58, 40], HUT, "there were some things up a tree", 11, 56, lambda t, k: W.BLUE if (k + int(t * 11)) % 6 == 0 else HUT) if np.linalg.norm(tr) < 1100 else None
    for n in range(5):
        c = tr + P(50 + 70 * (n % 2), 170 + 120 * n, -130 + 30 * (n % 3)); (ball(c, (46, 62, 44), MAN, "there were some things up a tree", 24, 13), ball(c + P(0, 88, -10), 40, MAN, "there were some things up a tree", 20, 12, lambda q: W.BLUE if q[2] < -0.75 else MAN), tube(w, [c + P(30, 40, -20), c + P(90, 70 - 20 * (n % 2), -60), c + P(130, 120, -90)], [14, 13, 12], MAN, "there were some things up a tree", 5, 32)) if np.linalg.norm(c + P(60, 100, -60)) < 1080 else None
    for n in range(26):
        a = 2.399 * n; c = tr + P(100 + math.cos(a) * 230, 700 + 90 * math.sin(a * 1.7) - 0.5 * n, 20 + math.sin(a) * 230); (fill(w, c, P(math.cos(a), 1, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (92, 13, 110), W.BLUE if n % 4 == 0 else HUT, "there were some things up a tree", 446, 1130) if 485 < np.linalg.norm(c) < 1106 else None)
    for x in range(-12, 13): [fill(w, P(x * 92, -880, z * 92), UP, X, (87, 13, 87), W.BLUE if (x + z * 2) % 5 == 0 else HUT if (x + z) % 2 else MAN, "he stayed for three years", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 92, -880, z * 92)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they were threading needles", "they were sitting down", "he said it back", "there were some things up a tree", "he looked at his face", "it was a horse and he looked at him all over")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "horse": eye([0, 120, -2050], [0, 20, 0], 80),
    "man": eye([-760, -160, -1500], [-240, 40, -40], 72),
    "table": eye([420, -300, -1550], [140, -240, -40], 68),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Horseshoes", "cytoplasm": ("Barley", "even"), "sky": "Longgrass"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 3), ("Bee", "Mass", 2))]
HIVES = []
