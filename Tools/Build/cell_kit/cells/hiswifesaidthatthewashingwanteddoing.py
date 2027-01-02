"""He is running, and he is not going anywhere, and it is getting cleaner.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hiswifesaidthatthewashingwanteddoing"
SEED = 3701
NAME = "He Did It in the Bath with His Boots On"
DESCRIPTION = "He had to run every day, and she had to have the washing done, and it was snowing. So he put all the washing in the bath, and he put the water in and he put the soap in, and he got in as well, and he ran. And he ran on the shirts. And he ran for two hours. And the water went up the wall, and the foam came over the side and went down the stairs, and the man underneath looked up at his ceiling. And he had a face when he ran as if somebody had just stabbed him, and people said to him, you should smile, and he said, I have not got the talent to run and smile at the same time. And he went to the games, and he won the short one, and he won the long one. And then he thought that he would try the very long one, and he had never done it before. And he ran next to the man who was the best at it, and he said to him, excuse me, is this fast enough. And the man wanted to be rid of him, and he said, no, it is too slow. And he said, oh, thank you, and he went off, and nobody saw him again until the end. And he was signing his name for people when the next one came in. And the shirts were very clean."
SUBJECT = "Emil Zatopek, the runner who trained by running on the spot on the washing in a bathtub, and won three gold medals at Helsinki."
ORIGIN = {
    "maker": "a shirt, which has been run on for two hours",
    "today": "somebody else's ceiling",
    "needs": "is this fast enough, excuse me",
}
BATH, SHIRT, RUNNER = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # he put all the washing in the bath and he got in as well: a great bath all round, and there is a soap bubble in the middle of it
    def shirt(c, n, up, k, dom, t, part):
        n = W.unit(n); up = W.unit(up - n * (up @ n)); sd = np.cross(up, n)
        if not 505 < np.linalg.norm(c) < 1060: return
        for e in (-1, 1):
            fill(w, c + sd * 31 * k * e, n, up, (58 * k, t, 128 * k), dom, part, 446, 1130); fill(w, c + sd * 92 * k * e + up * 36 * k, n, W.unit(up + sd * 0.55 * e), (58 * k, t, 50 * k), W.BLUE if e > 0 else dom, part, 446, 1130)
        fill(w, c + up * 74 * k, n, up, (40 * k, t, 13 * k), W.BLUE, part, 446, 1130)
    N = 44; prof = [(800, -190), (790, -290), (750, -390), (680, -480), (590, -555), (470, -610)]
    for m in range(5):
        (R0, y0), (R1, y1) = prof[m], prof[m + 1]
        for n in range(N):
            a = math.tau * (n + 0.5) / N; A = P(math.cos(a) * R0, y0, math.sin(a) * R0); B = P(math.cos(a) * R1, y1, math.sin(a) * R1); d = W.unit(B - A); o = W.unit(np.cross(P(-math.sin(a), 0, math.cos(a)), d))
            fill(w, (A + B) / 2, o, d, (math.tau * (R0 + R1) / 2 / N * 0.93, 9, np.linalg.norm(B - A) * 0.93), W.BLUE if m == 1 and n % 2 else RUNNER if m in (1, 3) else BATH, "he put all the washing in the bath", 446, 1130)
    for n in range(52): a = math.tau * n / 52; fill(w, P(math.cos(a) * 836, -168, math.sin(a) * 836), UP, P(math.cos(a), 0, math.sin(a)), (94, 22, 76), BATH if n % 4 else W.BLUE, "he put all the washing in the bath", 446, 1130)
    for sx in (-1, 1):
        for sz in (-1, 1): tube(w, [P(430 * sx, -650, 330 * sz), P(510 * sx, -730, 380 * sz), P(480 * sx, -810, 350 * sz), P(560 * sx, -860, 400 * sz)], [66, 54, 42, 58], BATH, "it was a bath with feet", 9, 40)
    # the water, going round and round because he is running, and the shirts in it
    for r in range(4):
        R = 500 + 82 * r; k = round(math.tau * R / 92)
        for n in range(k): a = math.tau * n / k; y = -236 + 20 * math.sin(3 * a + r); (fill(w, P(math.cos(a) * R, y, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (74, 10, 84), W.BLUE if (n + 2 * r) % 5 else RUNNER, "he put the water in and he put the soap in", 446, 1130) if (n + r) % 3 else None)
    for n in range(17): a = math.tau * n / 17; R = 545 + 165 * ((n * 0.7549) % 1); shirt(P(math.cos(a) * R, -184, math.sin(a) * R), W.unit(P(0.25 * math.cos(a), 1, 0.25 * math.sin(a))), P(-math.sin(a), 0, math.cos(a)), 1.0, SHIRT, 13, "he ran on the shirts and he ran for two hours")
    # the foam came over the side
    for n in range(26):
        a = math.tau * n / 26 + 0.1; q = (n * 0.7549) % 1; c = P(math.cos(a) * 800, -96 + 40 * q, math.sin(a) * 800); (ball(c, 34 + 26 * q, W.BLUE, "the foam came over the side", 25, 11) if np.linalg.norm(c - P(-600, -90, -400)) > 330 else None)
    for n in range(9): c = P(-760 - 6 * n, -150 - 74 * n, -470 + 10 * n); (ball(c, 56 - 3 * n, W.BLUE, "the foam came over the side", 25, 11) if 520 < np.linalg.norm(c) < 1080 else None)
    # and there he is, and he had a face as if somebody had just stabbed him
    f = W.unit(P(1, 0, -0.42)); b = P(-600, -168, -400); man(w, b, UP, f, RUNNER, 2.7, ((1.6, 0.2), (-0.7, -0.9)), 0.95, part="he got in as well and he ran"); h = b + UP * 527 + f * 19
    hd(h, 90, W.unit(f + UP * 0.35), W.BLUE, RUNNER, "he had a face when he ran", False)
    fill(w, b + UP * 348 + P(0, 0, -1) * 110, P(0, 0, -1), UP, (120, 13, 94), W.BLUE, "he had a number on", 446, 1130)
    # one very big bubble, and the core is inside it
    for n in range(12):
        a = math.tau * (n + 0.5) / 12; q = [P(math.cos(a) * 528 * math.cos(t), 528 * math.sin(t), math.sin(a) * 528 * math.cos(t)) for t in [math.radians(-2 + 9.8 * m) for m in range(10)]]
        [fill(w, (A + B) / 2, W.unit(A + B), W.unit(B - A), (30, 12, np.linalg.norm(B - A) * 0.92), W.BLUE, "one very big bubble", 446, 1130) for m, (A, B) in enumerate(zip(q, q[1:]))]
    for R, y in ((90, 522), (170, 502), (250, 468)): k = round(math.tau * R / 60); [fill(w, P(math.cos(q) * R, y, math.sin(q) * R), P(math.cos(q) * R, y, math.sin(q) * R), P(-math.sin(q), 0, math.cos(q)), (30, 12, 54), W.BLUE, "one very big bubble", 446, 1130) for z_ in range(k) for q in [math.tau * z_ / k]]
    # the line, all the way round, with everything on it that is clean
    for n in range(60):
        a0, a1_ = math.tau * n / 60, math.tau * (n + 1) / 60; yy = lambda a: 470 - 46 * abs(math.sin(3 * a))
        if math.sin(a0) < -0.6: continue
        A = P(math.cos(a0) * 900, yy(a0), math.sin(a0) * 900); B = P(math.cos(a1_) * 900, yy(a1_), math.sin(a1_) * 900); rod(A, B, 11, W.BLUE, "and the shirts were very clean", 100, 0)
    for n in range(20):
        a = math.tau * n / 20; dz = math.sin(a); o = P(math.cos(a), 0, math.sin(a))
        if dz < -0.72: continue
        shirt(o * 900 + UP * (470 - 46 * abs(math.sin(3 * a)) - 150), -o, UP, 1.62, SHIRT if n % 5 else BATH, 12, "and the shirts were very clean")
    # three of them, and they are gold: the short one, the long one and the very long one
    for i, x in enumerate((-640, 560, 760)): c = P(x, 760 - abs(x) * 0.2, 640); disc(c, P(0, 0, -1), 92, SHIRT, "he won the short one and the long one and the very long one", 30, 12, lambda t: W.BLUE if 0.45 < t < 0.7 else SHIRT); [rod(c + UP * 96 + X * 12 * e, c + UP * 180 + X * 50 * e, 24, RUNNER, "he won the short one and the long one and the very long one", 42, 0) for e in (-1, 1)]
    # the man underneath, and he is looking at his ceiling
    b = P(330, -1050, -250); g = W.unit(P(-0.5, 0, -0.85)); man(w, b, UP, g, SHIRT, 1.35, ((1.0, 2.2), (1.0, 2.2)), 0.0, part="the man underneath looked up at his ceiling"); hd(b + UP * 264, 48, W.unit(g + UP * 0.9), W.BLUE, BATH, "the man underneath looked up at his ceiling", False)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he got in as well and he ran", "he had a face when he ran", "he had a number on", "the man underneath looked up at his ceiling", "he ran on the shirts and he ran for two hours")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "runs": eye([-250, 260, -2000], [-120, 40, 0], 60),
    "ceiling": eye([-300, -700, -1750], [120, -560, 0], 62),
    "over": eye([900, 900, -1500], [0, 60, 0], 74),
}
PARTS = {"nucleus": "Snowglobe", "membrane": "Icicles", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Liverwort", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swan", "Mass", 3), ("Sunbittern", "Space", 4), ("Paddlefish", "Charge", 4), ("Jacana", "Time", 4), ("Otter", "Mass", 2))]
HIVES = []
