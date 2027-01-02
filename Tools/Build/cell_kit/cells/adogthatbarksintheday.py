"""It is some sleeves and there is somebody in the middle of them.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "adogthatbarksintheday"
SEED = 3574
NAME = "She Had Some Paper and She Did a List of What Is Annoying"
DESCRIPTION = "She worked for the empress, and it was mostly sitting. And you had to sit behind a screen, and nobody was allowed to see you, but they could see your sleeves. So you had to have good sleeves. And there were twelve of them, and they were one on top of the other, and each one stuck out a little bit more, and they were plum, and they were willow, and if you had one of them wrong then everybody talked about it. And somebody gave the empress some paper, and it was a lot of paper. And the empress said, what shall we do with this. And she said, I would like it for a pillow. And so she had it. And she wrote things down at night. And she did a list of things that make your heart go faster, and it was sparrows feeding their babies. And she did a list of things that are annoying, and it was somebody who has come round and will not go home when you are busy. And it was a hair in the ink. And it was a mosquito that has got a tiny little voice. And there was a list of things that look nice in the snow. And then somebody came to see her, and she had left it on a mat, and she put it out for him to sit on by mistake. And he took it away with him. And that is why we have got it."
SUBJECT = "Sei Shonagon, lady in waiting to Empress Teishi at the Heian court, about 1000, author of The Pillow Book with its lists; the twelve layered robe junihitoe with sleeves shown under the blinds; Governor Tsunefusa carrying the book off on a mat."
ORIGIN = {
    "maker": "somebody who had bought too much paper",
    "today": "he has sat on it and he has not noticed",
    "needs": "a hair to come off the brush",
}
PLUM, INK, WILLOW = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for l_ in range(7):                                                       # and there were twelve of them, and each one stuck out a little bit more
        R = 500 + 70 * l_; dm = (PLUM, W.BLUE, WILLOW, INK, PLUM, W.BLUE, WILLOW)[l_]; k = round(math.tau * R * 0.80 / 90)
        for j in range(k + 1):
            a = math.radians(-54 + 288 * j / k); p = P(math.cos(a) * R * 1.0, math.sin(a) * R * 0.96 - 10, -150 + 62 * l_ + 16 * math.sin(j * 1.1 + l_)); (fill(w, p, P(math.cos(a) * 0.5, math.sin(a) * 0.5, -1), P(-math.sin(a), math.cos(a), 0), (70, 17, R * math.radians(288) / k * 0.93), (INK if j % 4 == 0 else W.BLUE) if dm is W.BLUE else W.BLUE if (j * 3 + l_) % 13 == 0 else dm, "each one stuck out a little bit more", 446, 1130) if 485 < np.linalg.norm(p) < 1105 else None)
    for e in (-1, 1):                                                         # and you had to have good sleeves
        for l_ in range(6):
            dm = (PLUM, WILLOW, INK, PLUM, WILLOW, INK)[l_]
            for m in range(7 - l_ // 3): p = P(e * (370 + 60 * l_ + 26 * m * 0), -500 - 44 * m - 22 * l_ + 14 * m, -560 + 52 * l_ + 20 * m); (fill(w, p, P(e * 0.35, 0.3, -1), P(0, 1, 0.1), (56, 14, 28), W.BLUE if m == 0 else dm, "you had to have good sleeves", 446, 1130) if 485 < np.linalg.norm(p) < 1105 else None)
            [fill(w, P(e * (330 + 72 * l_ + 24 * v), -770 - 10 * l_, -560 + 60 * l_), P(e * 0.3, 1, -0.6), P(1, 0, 0), (66, 14, 22), W.BLUE if v else dm, "you had to have good sleeves", 446, 1130) for v in (0, 1) if np.linalg.norm(P(e * (330 + 72 * l_), -770 - 10 * l_, -560 + 60 * l_)) < 1105]
        for m in range(17): p = P(e * (300 + 26 * math.sin(m * 0.30) + 11 * m), 520 - 74 * m, -330 - 10 * m); p = p if np.linalg.norm(p) > 492 else p * 492 / np.linalg.norm(p); [fill(w, p + P(e * 40 * v, 0, 14 * v), P(0.2 * e, 0, -1), P(0.12 * e, -1, 0), (38, 18, 72), W.BLUE if (m + v) % 6 == 0 else INK, "it was a hair in the ink", 446, 1130) for v in (0, 1) if np.linalg.norm(p) < 1105]
    ball(P(0, 610, -60), (290, 150, 250), INK, "it was a hair in the ink", 56, 18, lambda q: W.BLUE if abs(q[0]) < 0.07 else INK)
    for i in range(-10, 11):                                                  # and you had to sit behind a screen
        for m in range(2): p = P(i * 84, 860 - 62 * m - 0.0003 * (i * 84) ** 2, -230 + 0.0002 * (i * 84) ** 2); (fill(w, p, P(0, 0, -1), X, (24, 16, 80), W.BLUE if m else WILLOW, "you had to sit behind a screen", 446, 1130) if np.linalg.norm(p) < 1105 else None)
        if i % 5 == 0: [fill(w, P(i * 84, 800 - 60 * m - 0.0003 * (i * 84) ** 2, -250), P(0, 0, -1), UP, (30, 14, 56), PLUM if m % 2 else W.BLUE, "you had to sit behind a screen", 446, 1130) for m in range(4) if 485 < np.linalg.norm(P(i * 84, 800 - 60 * m - 0.0003 * (i * 84) ** 2, -250)) < 1105]
    pp = P(-40, -720, -610)                                                   # and it was a lot of paper
    for i in range(9): [fill(w, pp + P(-300 + 74 * i, 0 + 22 * math.sin(i * 0.9), -84 + 84 * j), P(-0.25 * math.cos(i * 0.9), 1, -0.2), X, (80, 12, 71), INK if (i * 3 + j) % 4 == 1 else W.BLUE, "she did a list of what is annoying", 446, 1130) for j in range(3) if np.linalg.norm(pp + P(-300 + 74 * i, 0, -84 + 84 * j)) < 1105]
    br = P(260, -560, -690); tube(w, [br + P(0, -90, 0), br + P(14, -30, 0), br + P(40, 40, 10)], [8, 30, 24], INK, "she did a list of what is annoying", 7, 32); rod(br + P(44, 50, 10), br + P(150, 320, 40), 27, PLUM, "she did a list of what is annoying", 46, 3)
    mq = P(-330, -300, -650); ball(mq, (52, 18, 18), INK, "a mosquito with a tiny little voice", 16, 11); ball(mq + P(-56, -6, 0), 19, INK, "a mosquito with a tiny little voice", 13, 11); rod(mq + P(-70, -14, 0), mq + P(-124, -50, 0), 9, W.BLUE, "a mosquito with a tiny little voice", 28); [fill(w, mq + P(14, 36, 40 * e), P(0, 1, 0.4 * e), P(0.5, 0.2, e), (28, 9, 78), W.BLUE, "a mosquito with a tiny little voice", 446, 1130) for e in (-1, 1)]; [tube(w, [mq + P(20 * a, -10, 16 * b), mq + P(44 * a, 24, 60 * b), mq + P(60 * a, -70, 80 * b)], [7, 7, 6], INK, "a mosquito with a tiny little voice", 4, 34) for a in (-1, 1) for b in (-1, 1)]
    mn = P(660, -700, -420); [fill(w, mn + P(62 * i, -26, 60 * j), UP, X, (58, 24, 56), W.BLUE if (i + j) % 2 else WILLOW, "he sat on it by mistake", 446, 1130) for i in range(-2, 3) for j in (-1, 0, 1) if np.linalg.norm(mn + P(62 * i, -26, 60 * j)) < 1105]; sit(w, mn, W.unit(P(-0.6, 0, -0.8)), WILLOW, 2.1, ((1.0, 1.0), (1.1, 0.9)), "he sat on it by mistake"); hm = mn + P(-6, 292, -20); hd(hm, 70, P(-0.5, 0, -0.85), W.BLUE, INK, "he sat on it by mistake"); tube(w, [hm + UP * 60, hm + UP * 120, hm + P(30, 200, 20)], [44, 32, 20], INK, "he sat on it by mistake", 8, 34)
    for n in range(4): c = P(-760 + 74 * n, -640 - 20 * (n % 2), -330 - 40 * n); ball(c, (36, 34, 34), PLUM, "it was sparrows feeding their babies", 18, 11, lambda q: W.BLUE if q[1] < -0.4 else PLUM); ball(c + P(10, 44, -14), 24, WILLOW, "it was sparrows feeding their babies", 15, 11); fill(w, c + P(40, 46, -20), P(0, 1, 0), X, (13, 13, 30), W.BLUE, "it was sparrows feeding their babies", 446, 1130)
    for x in range(-12, 13): [fill(w, P(x * 92, -880, z * 92), UP, X, (87, 13, 87), W.BLUE if (x + z * 2) % 5 == 0 else WILLOW if (x + z) % 2 else PLUM, "it was mostly sitting", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 92, -880, z * 92)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a mosquito with a tiny little voice", "she did a list of what is annoying", "he sat on it by mistake", "it was sparrows feeding their babies", "you had to have good sleeves", "it was a hair in the ink", "you had to sit behind a screen")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "robes": eye([0, 140, -2050], [0, 20, 0], 78),
    "list": eye([-300, -340, -1600], [-20, -240, -60], 66),
    "visitor": eye([740, -160, -1500], [240, -160, -40], 70),
}
PARTS = {"nucleus": "Theymatch", "membrane": "Cranes", "cytoplasm": ("Petal", "even"), "sky": "Pagodas"}
FLORA = [
    {"species": "PaperLantern", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "BleedingHeart", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wolf", "Time", 2), ("Deinopis", "Space", 4), ("Tomopteris", "Charge", 4), ("Actias", "Mass", 4), ("Merops", "Charge", 4))]
HIVES = []
