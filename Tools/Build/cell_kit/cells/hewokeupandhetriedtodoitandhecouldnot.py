"""He is in bed and somebody is sitting on the end of it with a violin.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hewokeupandhetriedtodoitandhecouldnot"
SEED = 3784
NAME = "He Lent Him His Violin to See What He Would Do"
DESCRIPTION = "There was a man, and he played the violin, and he was asleep. And in his dream there was somebody sitting on the end of the bed. And he had a tail, and it was hanging down, and he was quite polite. And they had made a bargain, and it was all going very well, everything that he wanted he got it. And he thought, I wonder if he can play. And he gave him his violin. And he put it under his chin. And it was the most beautiful thing that anybody has ever heard. And there was one bit, and it was two tunes at once, and one of them was shaking all the time on the top, like a leaf, and he only had one lot of fingers. And the man in the bed forgot to breathe. And that woke him up. And he sat up, and it was dark, and there was not anybody there. And he got hold of the violin, and it was in its box. And he tried to do it, quickly, before it went. And he wrote some of it down on the sheet. And it was good. It was the best one that he ever did. And people came from a long way off to learn it, and you have to have very strong little fingers. And he used to look at it. And he said that it was nothing like. He said that if he could have done anything else for a living he would have broken his violin and given it up. And the bed had a dent in it. It was at the end, and it was on the left. And his wife said, have you had the cat up here."
SUBJECT = "Giuseppe Tartini's Devil's Trill Sonata and the dream in which the devil played his violin at the foot of the bed."
ORIGIN = {
    "maker": "somebody with a tail, and he was quite polite",
    "today": "it is the bit with two tunes at once",
    "needs": "one more finger",
}
DEVIL, BED, NIGHT = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # he had a tail, and it was hanging down, and it goes all the way round
    b = P(420, -510, -560); g = W.unit(P(-0.55, 0, -0.8)); s_ = np.cross(UP, g)
    tl = [P(470, -470, -480), P(560, -330, -330), P(640, -100, -200), P(640, 190, -170), P(480, 470, -170), P(200, 640, -160), P(-140, 660, -160), P(-450, 510, -170), P(-660, 240, -180), P(-720, -60, -200), P(-690, 40, -30), P(-560, 400, 150), P(-230, 740, 200), P(200, 800, 180), P(580, 640, 120), P(800, 300, 60), P(880, -60, 0)]
    tube(w, tl, [22, 26, 32, 40, 47, 52, 55, 56, 55, 52, 48, 46, 43, 39, 34, 28, 20], DEVIL, "he had a tail and it was hanging down", 11, 58, lambda t, k: W.BLUE if k % 5 == 1 else DEVIL)
    c = P(890, -130, -10); [fill(w, c - UP * 40 * m, W.unit(P(0.3, 0, -1)), UP, ((56, 150, 110, 56)[m], 14, 37), W.BLUE if m == 1 else DEVIL, "he had a tail and it was hanging down", 446, 1130) for m in range(4)]
    # and it was shaking all the time on the top
    for i in range(34): t_ = i / 34; a = math.radians(168 - 156 * t_); R = 850 + 26 * (i % 2) ; q = P(math.cos(a) * R, math.sin(a) * R * 0.98 + 30, -330); ball(q, P(27, 21, 11), W.BLUE if i % 4 == 3 else NIGHT, "one of them was shaking all the time", 14, 9); fill(w, q + P(23, 52, 0), -Z, UP, (10, 9, 86), NIGHT, "one of them was shaking all the time", 446, 1130)
    for i in range(17): a = math.radians(163 - 156 * i / 17); q = P(math.cos(a) * 850, math.sin(a) * 833 + 130, -330); (fill(w, q, -Z, P(math.sin(a), -math.cos(a), 0), (18, 11, 66), NIGHT, "one of them was shaking all the time", 446, 1130) if np.linalg.norm(q) < 1100 else None)
    # there was a man in the bed, and he forgot to breathe
    for i in range(-7, 8):
        for j_ in range(3): x = 84 * i; q = P(x, -690 + (26 if j_ == 1 else 0) + (30 * math.exp(-((x + 200) / 210) ** 2) if j_ == 1 else 0), -760 + 116 * j_); fill(w, q, W.unit(UP - Z * (0.35 if j_ == 0 else 0)), X, (108, 12, 77), W.BLUE if x < -330 or (i + j_) % 4 == 0 else BED, "he was in bed", 446, 1130)
        fill(w, P(84 * i, -770, -826), -Z, X, (76, 13, 77), W.BLUE if i % 3 == 0 else BED, "he was in bed", 446, 1130)
    for z in (-800, -480):
        for x in (-640, 640): rod(P(x, -880, z), P(x, -330 if x < 0 else -590, z), 34, BED, "he was in bed", 56, 4); ball(P(x, -290 if x < 0 else -550, z), 34, W.BLUE, "he was in bed", 18, 10)
    for j_ in range(5): [fill(w, P(-652, -640 + 64 * m, -770 + 66 * j_), X, UP, (60, 13, 59), W.BLUE if (j_ + m) % 3 == 0 else BED, "he was in bed", 446, 1130) for m in range(5 - abs(j_ - 2) // 2)]
    tube(w, [P(-470, -640, -650), P(-540, -540, -650)], [62, 66], W.BLUE, "he forgot to breathe", 10, 40); h = P(-560, -455, -650); hd(h, 62, W.unit(P(0.9, 0.1, -0.5)), W.BLUE, BED, "he forgot to breathe"); [fill(w, h + UP * (52 + 30 * m) - X * (10 + 22 * m), W.unit(P(-0.4, 1, 0)), Z, (70 - 18 * m, 26, 70 - 18 * m), NIGHT if m % 2 else W.BLUE, "he forgot to breathe", 446, 1130) for m in range(3)]; tube(w, [P(-480, -560, -730), P(-380, -560, -760), P(-300, -600, -760)], [22, 20, 15], W.BLUE, "he forgot to breathe", 7, 34)
    # there was somebody sitting on the end of it with a violin
    sit(w, b, g, DEVIL, 2.0, ((0.9, 1.35), (1.1, 1.15)), "somebody was sitting on the end of the bed"); h = b + UP * 250; hd(h, 60, g, DEVIL, NIGHT, "somebody was sitting on the end of the bed"); [tube(w, [h + s_ * 34 * e_ + UP * 40, h + s_ * 60 * e_ + UP * 88, h + s_ * 46 * e_ + UP * 136], [17, 13, 5], W.BLUE, "somebody was sitting on the end of the bed", 6, 32) for e_ in (-1, 1)]; [fill(w, h + g * 58 - UP * (54 + 26 * m), g, UP, (32 - 11 * m, 14, 24), NIGHT, "somebody was sitting on the end of the bed", 446, 1130) for m in range(2)]
    v0 = h + g * 96 - UP * 112 - s_ * 10; vd = W.unit(-s_ * 0.8 + g * 0.5 - UP * 0.05); nn = W.unit(np.cross(vd, s_ * 0.3 + g) ); nn = nn if nn[1] > 0 else -nn; nn = W.unit(nn - Z * 0.9); nn = W.unit(nn - vd * (nn @ vd)); ww = np.cross(nn, vd)
    for i, W_ in enumerate((60, 88, 74, 56, 78, 70, 40)): fill(w, v0 + vd * 30 * i, nn, vd, (W_ * 1.35, 30, 28), W.BLUE if i == 3 else BED, "he lent him his violin", 446, 1130)
    fill(w, v0 + vd * 270, nn, vd, (22, 20, 112), NIGHT, "he lent him his violin", 446, 1130); fill(w, v0 + vd * 344, nn, vd, (34, 26, 30), W.BLUE, "he lent him his violin", 446, 1130); m0 = v0 + vd * 100 + nn * 36; rod(m0 - ww * 190, m0 + ww * 190, 11, W.BLUE, "he lent him his violin", 60)
    # it was dark, and there were curtains, and there was a window
    for i in range(26):
        a = math.radians(-32 + 244 * i / 25); o = P(math.cos(a), 0, math.sin(a)); R = 900 + 34 * (i % 2); [fill(w, o * R + UP * (-600 + 104 * m), -o, UP, (92, 9, 99), W.BLUE if (i * 3 + m) % 8 == 0 else NIGHT if i % 6 < 3 else BED, "and it was dark", 446, 1130) for m in range(9 if i % 6 < 3 else 4) if np.linalg.norm(o * R + UP * (-600 + 104 * m)) < 1100]
    ct = P(-200, -860, -520); ball(ct, P(76, 34, 40), NIGHT, "have you had the cat up here", 24, 9); ball(ct + P(84, 26, -14), 30, NIGHT, "have you had the cat up here", 13, 8); [fill(w, ct + P(84 + 16 * e_, 58, -14), -Z, UP, (15, 9, 24), W.BLUE, "have you had the cat up here", 446, 1130) for e_ in (-1, 1)]; tube(w, [ct - X * 74, ct - X * 130 + UP * 20, ct - X * 140 + UP * 80], [11, 10, 7], NIGHT, "have you had the cat up here", 5, 30)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he lent him his violin", "somebody was sitting on the end of the bed", "he forgot to breathe", "one of them was shaking all the time")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "devil": eye([250, -200, -1650], [350, -330, -560], 42),
    "bed": eye([-250, -150, -1700], [-250, -560, -640], 48),
    "tail": eye([1400, 300, -1400], [0, 100, 0], 60),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Neurons", "cytoplasm": ("Spore", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "BleedingHeart", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "PaperLantern", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "InkCap", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tarsier", "Mass", 4), ("Lemur", "Mass", 3), ("Caligo", "Space", 4), ("Opabinia", "Time", 4), ("Tomopteris", "Charge", 4))]
HIVES = []
