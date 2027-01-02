"""There is a man in the sea and he has got a sail on his toe.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaiditwasquitecoldandcouldhehaveacigar"
SEED = 3746
NAME = "He Lay on His Back and He Put Up a Little Sail"
DESCRIPTION = "There was a man, and somebody had made him a suit out of rubber, and it blew up. And there was a bit for each leg and a bit for his behind, and there was a bit under his head like a pillow. And he got in the sea in it, and he did not sink. And he lay on his back, and he had a paddle, and he smoked a cigar. And he had a little boat on a string, and it was called Baby Mine, and it had his dinner in it and a trumpet. And he put a sail on his foot. And he went over to France like that, on his feet, with his feet first. And in the night a big fish came and looked at him, and he blew the trumpet, and it went. And he stood up on the beach, and it was two in the morning, and a lady had been waiting up. And the Queen asked him to come round and do it in a pond. And he did the Rhine, and there was a band on every bridge, and he did the Mississippi, and he did the Tiber, and he came out of the river at Rome with weed on him and people ran. And he ate in the water. He cooked an egg on his chest. And he did not ever drown. And after that the lifeboat people all wanted one. And what I like is that he was going along, by himself, in the middle, in the dark. And he had got a flag. And a ship went by, and somebody leaned over and said, do you want any help. And he said, have you got a newspaper."
SUBJECT = "Paul Boyton crossing the English Channel in 1875 feet first in an inflatable rubber survival suit with a sail on his foot."
ORIGIN = {
    "maker": "a man in a rubber suit that blew up",
    "today": "half way over, on his back",
    "needs": "a newspaper, if you have got one",
}
SUIT, SEA, FRANCE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # he was in the sea, and he did not sink
    for r in range(9):
        R = 440 + 74 * r; k = round(math.tau * R / 104)
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; q = P(math.cos(a) * R, -420 + 54 * math.sin(5 * a + 1.1 * r) + 22 * math.sin(11 * a), math.sin(a) * R)
            if np.linalg.norm(q) < 1115: fill(w, q, W.unit(UP + 0.42 * P(math.cos(5 * a), 0, math.sin(4 * a + r))), P(-math.sin(a), 0, math.cos(a)), (69, 11, 97), W.BLUE if math.sin(5 * a + 1.1 * r) > 0.62 else SEA if (n + r) % 9 else FRANCE, "he was in the sea and he did not sink", 446, 1130)
    # he lay on his back with his feet first, and there was a bit for each leg and a bit for his behind
    f = W.unit(P(0.94, 0, -0.30)); s_ = np.cross(UP, f); c = P(-90, -270, -640); d = W.unit(f + UP * 0.10)
    tube(w, [c - d * 190, c - d * 130, c - d * 20, c + d * 60], [70, 104, 112, 88], SUIT, "a suit and it blew up", 13, 40, lambda t, k: W.BLUE if k % 4 == 2 else SUIT)
    for e in (-1, 1): L = [c + d * 60 + s_ * 58 * e, c + d * 190 + s_ * 78 * e + UP * 8, c + d * 330 + s_ * 84 * e + UP * 16]; tube(w, L, [58, 70, 48], SUIT, "a suit and it blew up", 10, 38, lambda t, k: W.BLUE if k % 4 == 2 else SUIT); ft = L[-1] + d * 26; tube(w, [ft, ft + UP * 84], [38, 27], SUIT, "a suit and it blew up", 8, 34)
    hh = c - d * 262 + UP * 62; ball(c - d * 270 - UP * 26, P(110, 44, 110), SUIT, "a bit under his head like a pillow", 34, 12, lambda q: W.BLUE if abs(q[1]) < 0.2 else SUIT); hd(hh, 62, W.unit(d * 0.75 + UP * 0.65), W.BLUE, SUIT, "he smoked a cigar"); cg = hh + W.unit(d * 0.75 + UP * 0.65) * 66 - UP * 6; rod(cg, cg + W.unit(d * 0.4 + UP) * 86, 15, FRANCE, "he smoked a cigar", 28)
    for i in range(7): ball(cg + UP * (120 + 62 * i) + d * -26 * i + s_ * 24 * math.sin(i * 1.4), 17 + 7 * i, W.BLUE, "he smoked a cigar", 20, 9)
    # he put a sail on his foot, and it had a flag
    m0 = c + d * 356 + s_ * 84 + UP * 100; rod(m0, m0 + UP * 440, 14, FRANCE, "he put up a sail on his toe", 44)
    for r in range(8): hw_ = 190 - 21 * r; k = max(1, round(hw_ / 44)); [fill(w, m0 + UP * (70 + 46 * r) - d * (14 + hw_ * (i + 0.5) / k) + s_ * -26 * math.sin(math.pi * (i + 0.5) / k), W.unit(s_ - d * 0.2), d, (43, 9, hw_ / k * 0.92), W.BLUE if r % 3 == 1 else FRANCE, "he put up a sail on his toe", 446, 1130) for i in range(k)]
    for i in range(4): fill(w, m0 + UP * (418 + 0 * i) + d * (22 + 34 * i) + s_ * 12 * math.sin(i * 1.5), s_, d, (62, 9, 31), SUIT if i % 2 else W.BLUE, "he put up a sail on his toe", 446, 1130)
    # he had a paddle
    A = c + UP * 168 + d * 150 - s_ * 210; B = c + UP * 196 + d * 170 + s_ * 210; rod(A, B, 15, FRANCE, "he had a paddle", 46); [fill(w, p + W.unit(p - q) * 54, W.unit(UP + d * 0.4), W.unit(p - q), (54, 12, 98), FRANCE, "he had a paddle", 446, 1130) for p, q in ((A, B), (B, A))]; [tube(w, [c - d * 130 + s_ * 88 * e + UP * 40, c + d * 40 + s_ * 140 * e + UP * 120, c + d * 140 + s_ * 90 * e + UP * 166], [32, 28, 23], SUIT, "he had a paddle", 8, 34) for e in (-1, 1)]
    # he had a little boat on a string and it was called Baby Mine, and it had his dinner in it and a trumpet
    b = P(-560, -330, -330); g = W.unit(P(0.6, 0, -0.75)); t_ = np.cross(UP, g); [fill(w, b + g * (-130 + 260 * (i + 0.5) / 7) + t_ * e * (26 + 16 * m) * math.sin(math.pi * (0.12 + 0.8 * (i + 0.5) / 7)) * 1.4 + UP * (28 * m), W.unit(t_ * e - UP * 0.4), g, (27, 13, 35), W.BLUE if m == 2 else FRANCE, "a little boat called Baby Mine", 446, 1130) for i in range(7) for m in range(3) for e in (-1, 1)]; tube(w, [b + UP * 76 - g * 60, b + UP * 104 + g * 30, b + UP * 122 + g * 92, b + UP * 130 + g * 120], [9, 12, 28, 48], SUIT, "a little boat called Baby Mine", 8, 30); rod(b + g * 140 + UP * 50, c - d * 330 - UP * 10, 6, W.BLUE, "a little boat called Baby Mine", 40)
    # in the night a big fish came and looked at him
    q = P(330, -660, -520); f2 = W.unit(P(-0.9, 0.36, -0.1)); u2 = np.cross(UP, f2); tube(w, [q + f2 * 230, q + f2 * 160, q + f2 * 20, q - f2 * 160, q - f2 * 270], [30, 86, 122, 66, 20], SEA, "a big fish came and looked at him", 13, 48, lambda t, k: W.BLUE if k == 1 else FRANCE if k % 3 == 0 else SEA); [ball(q + f2 * 150 + u2 * 78 * e + UP * 34, 25, W.BLUE, "a big fish came and looked at him", 16, 9) for e in (-1, 1)]; [fill(w, q - f2 * 310 + UP * 62 * e, u2, W.unit(UP * e - f2 * 0.8), (58, 13, 122), SEA, "a big fish came and looked at him", 446, 1130) for e in (-1, 1)]; [fill(w, q + UP * (130 + 30 * m) - f2 * (12 + 20 * m), u2, W.unit(UP - f2 * 0.6), (80 - 22 * m, 13, 42), SEA, "a big fish came and looked at him", 446, 1130) for m in range(3)]
    # and there was France, and a lady had been waiting up, and there was a band on every bridge
    for n in range(40):
        a = math.radians(12 + 156 * (n + 0.5) / 40); o = P(math.cos(a), 0, math.sin(a)); H = 300 + 70 * math.sin(3 * a) + 44 * math.sin(9 * a); k = round(H / 56); [fill(w, o * (890 + 26 * math.sin(2.3 * n + m)) + UP * (-360 + 56 * m), W.unit(-o + UP * 0.12), UP, (57, 16, 53), W.BLUE if (n + 2 * m) % 5 == 0 else FRANCE if m == k - 1 or (n + m) % 3 == 0 else SUIT, "and there was France", 446, 1130) for m in range(k)]
    lh = P(330, -40, 800); tube(w, [lh, lh + UP * 200, lh + UP * 300], [66, 48, 42], FRANCE, "a lady had been waiting up", 10, 48, lambda t, k: W.BLUE if k % 2 else FRANCE); tube(w, [lh + UP * 310, lh + UP * 370], [52, 52], W.BLUE, "a lady had been waiting up", 8, 34); [fill(w, lh + UP * 400 + P(math.cos(v), 0, math.sin(v)) * 30, W.unit(P(math.cos(v), 0, math.sin(v)) + UP), UP, (36, 12, 54), SUIT, "a lady had been waiting up", 446, 1130) for v in np.linspace(0, math.tau, 7, endpoint=False)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he put up a sail on his toe", "he smoked a cigar", "a suit and it blew up", "a big fish came and looked at him")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-100, 0, -1800], [0, -190, -640], 48),
    "sail": eye([600, 100, -1500], [200, 0, -640], 56),
    "fish": eye([330, -700, -1450], [280, -600, -520], 56),
}
PARTS = {"nucleus": "Lightship", "membrane": "Buoys", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Shark", "Mass", 2), ("Pelican", "Space", 2), ("AngelShark", "Charge", 4), ("Remora", "Time", 4), ("Cucumaria", "Mass", 4))]
HIVES = []
