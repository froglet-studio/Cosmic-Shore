"""He did not write it, he was asleep on it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadtypedwesoheputhiscatontheend"
SEED = 3911
NAME = "He Had Put We All the Way Through and It Was Only Him"
DESCRIPTION = "It is a cat and he is a doctor of physics. And there was a man, and he had written about atoms and how cold they were, and it was ten pages. And his friend read it and said, it is very good, but you have put we, and there is only one of you. And it was a typewriter, so he would have had to do it all again. So he put his cat down as well. And the cat was called Chester, and he put F D C Willard, and that was for felis domesticus, and Willard was his dad. And it was printed. And people wrote to the cat. And somebody rang up to talk to one of them, and the man was out, and they said, can I speak to Willard then. And he signed some of them with his paw. And after that he wrote one on his own, and it was in French."
SUBJECT = "F D C Willard, Chester the Siamese cat, co-author with Jack Hetherington of a 1975 physics paper on helium three, paw print signature"
ORIGIN = {
    "maker": "the cat, he has been on it all morning",
    "today": "who is Willard, then",
    "needs": "a biscuit, he has got to sign something",
}
MACHINE, CAT, KEYS = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # it is a typewriter and the core is where the letters go up and hit it
    def slab(c, n_, a_, b_, ha, hb, C, alt, part, s=92, th=11):
        na, nb = max(1, round(2 * ha / s)), max(1, round(2 * hb / s)); [fill(w, q, n_, a_, (2 * hb / nb * 0.9, th, 2 * ha / na * 0.9), W.BLUE if (2 * i + 3 * j_) % 7 == 0 else alt if (i + j_) % 6 == 0 else C, part, 446, 1130) for i in range(na) for j_ in range(nb) for q in [c + a_ * (i - (na - 1) / 2) * 2 * ha / na + b_ * (j_ - (nb - 1) / 2) * 2 * hb / nb] if 458 < np.linalg.norm(q) < 1095]
    for e in (-1, 1): slab(P(e * 545, -120, 30), P(e, 0, 0), Z, UP, 440, 430, MACHINE, CAT, "he would have had to do it all again"); slab(P(e * 430, 330, 60), UP, X, Z, 140, 440, MACHINE, KEYS, "he would have had to do it all again")
    slab(P(0, -120, 480), Z, X, UP, 540, 430, MACHINE, CAT, "he would have had to do it all again"); slab(P(0, -560, -20), UP, X, Z, 540, 500, MACHINE, KEYS, "he would have had to do it all again")
    # those are the letters, they all stand round in a fan
    for i in range(19):
        a = math.radians(202 + 136 * i / 18); d = P(math.cos(a), math.sin(a), 0); [fill(w, d * 470 + Z * (-330 + 0 * m) + d * 34 * m - Z * 24 * m, -Z, d, (15, 15, 46), W.BLUE if m % 2 else KEYS, "that one is stuck, it is the w", 446, 1130) for m in range(3)]; fill(w, d * 455 - Z * 350, W.unit(-d * 0.3 - Z), d, (32, 30, 32), KEYS if i != 9 else CAT, "that one is stuck, it is the w", 446, 1130)
    # there are the keys, four rows, and each of them has got a letter on
    GL = dict(Q=('111','101','101','111','001'),W=('101','101','111','111','101'),E=('111','100','110','100','111'),R=('110','101','110','101','101'),T=('111','010','010','010','010'),Y=('101','101','010','010','010'),U=('101','101','101','101','111'),I=('111','010','010','010','111'),O=('111','101','101','101','111'),A=('010','101','111','101','101'),S=('111','100','111','001','111'),D=('110','101','101','101','110'),F=('111','100','110','100','100'),G=('111','100','101','101','111'),H=('101','101','111','101','101'),J=('001','001','001','101','111'),K=('101','110','100','110','101'),L=('100','100','100','100','111'),Z=('111','001','010','100','111'),X=('101','101','010','101','101'),C=('111','100','100','100','111'),V=('101','101','101','101','010'),B=('110','101','110','101','110'),N=('111','101','101','101','101'),M=('101','111','111','101','101'))
    for (r, row) in enumerate(('QWERTYUIO', 'ASDFGHJKL', 'ZXCVBNM')):
        nn = W.unit(P(0, 1, -0.9)); al = W.unit(np.cross(nn, X)); al = al if al[1] > 0 else -al
        for (i, L) in enumerate(row): c = P((i - (len(row) - 1) / 2) * 116 + 14 * r, -400 - 78 * r, -600 - 82 * r); down = L == 'W'; c = c - nn * (26 if down else 0); [fill(w, c + X * math.cos(b) * 38 + al * math.sin(b) * 38, nn, -X * math.sin(b) + al * math.cos(b), (17, 24, 25), KEYS if not down else CAT, "he had put we all the way through", 446, 1130) for b in [math.tau * n / 9 for n in range(9)]]; [fill(w, c + X * (x_ - 1) * 15 + al * (2 - y_) * 11 + nn * 8, nn, al, (14, 11, 10), W.BLUE if not down else KEYS, "he had put we all the way through", 446, 1130) for y_ in range(5) for x_ in range(3) if GL[L][y_][x_] == '1']; fill(w, c - nn * 40, nn, X, (24, 40, 24), MACHINE, "he had put we all the way through", 446, 1130)
    [fill(w, P((i - 3) * 90, -640, -850), W.unit(P(0, 1, -0.9)), X, (54, 24, 84), W.BLUE if i % 3 == 0 else KEYS, "he had put we all the way through", 446, 1130) for i in range(7) if np.linalg.norm(P((i - 3) * 90, -640, -850)) < 1100]
    # there is the roller and there is the paper, and it is ten pages
    for i in range(15): [fill(w, q, P(0, math.cos(b), math.sin(b)), X, (62, 15, 84), W.BLUE if (i + n) % 5 == 0 else KEYS if i in (0, 14) else MACHINE, "it was ten pages", 446, 1130) for n in range(9) for b in [math.tau * n / 9] for q in [P((i - 7) * 92, 470 + math.cos(b) * 80, 160 + math.sin(b) * 80)] if np.linalg.norm(q) < 1085]
    for r in range(6): [fill(w, q, W.unit(P(0, 0.4, -1)), X, (76, 9, 88), KEYS if r % 2 and i not in (0, 8) else W.BLUE, "it was ten pages", 446, 1130) for i in range(9) for q in [P((i - 4) * 92, 590 + 78 * r, 250 + 34 * r)] if np.linalg.norm(q) < 1090]
    # and that is him, he is lying all along the top, he is a doctor of physics
    tube(w, [P(-330, 640, -10), P(-120, 670, 10), P(120, 675, 10), P(330, 630, 0)], [110, 138, 138, 118], CAT, "he put his cat on the end", 14, 62, lambda t, k: KEYS if int(t * 22) % 4 == 0 else CAT); ball(P(-480, 640, -70), P(118, 104, 104), CAT, "he put his cat on the end", 40, 13)
    for e in (-1, 1): [fill(w, P(-480 + e * 72, 744 + 27 * m, -80), -Z, UP, (52 - 16 * m, 24, 30), KEYS if m == 0 else CAT, "he put his cat on the end", 446, 1130) for m in range(3)]; ball(P(-490 + e * 44, 662, -184), P(20, 14, 13), KEYS, "he put his cat on the end", 14, 10); [rod(P(-490 + e * 50, 606 - 9 * j_, -186), P(-490 + e * 190, 612 - 34 * j_, -220), 9, W.BLUE, "he put his cat on the end", 66) for j_ in range(3)]
    tube(w, [P(420, 600, -30), P(560, 500, -80), P(600, 300, -110), P(560, 120, -110), P(620, 0, -120)], [52, 46, 42, 38, 28], CAT, "that is his tail, it is on the w", 8, 52, lambda t, k: KEYS if int(t * 30) % 4 == 0 else CAT); tube(w, [P(-430, 560, -120), P(-400, 470, -250), P(-390, 400, -330)], [54, 48, 44], CAT, "he signed it with his paw", 9, 50, lambda t, k: W.BLUE if t > 0.8 else CAT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he put his cat on the end", "he had put we all the way through", "he signed it with his paw", "that is his tail, it is on the w", "that one is stuck, it is the w")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "machine": eye([0, 300, -1950], [0, 20, 0], 66),
    "cat": eye([-900, 950, -1350], [-260, 610, -20], 44),
    "keys": eye([-250, 300, -1750], [0, -480, -660], 40),
}
PARTS = {"nucleus": "Molecule", "membrane": "Festmasks", "cytoplasm": ("Note", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "WindPine", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cygnus", "Space", 4), ("Calopteryx", "Charge", 4), ("WaterBug", "Mass", 4), ("Moose", "Mass", 2), ("TreeFrog", "Time", 4))]
HIVES = []
