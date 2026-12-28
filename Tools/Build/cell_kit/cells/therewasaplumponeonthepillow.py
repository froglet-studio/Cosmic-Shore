"""It is a cannon and it is four inches long.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewasaplumponeonthepillow"
SEED = 3576
NAME = "She Had Been Up Since Four and She Got It on the Pillow"
DESCRIPTION = "She was the queen, and she was six when she started. And they had said at the beginning that she was a boy, because she was very hairy and she was very loud, and then they looked again. And her dad said, she will be good, she has tricked everybody already. And she did not like dresses, and she did not like combing. And she got up at four and she did philosophy, and she sent for the cleverest man in France to come and do it with her, and it was five in the morning, and it was Sweden, and he caught a cold. And there were fleas. Everybody had them, and you had to not scratch when there was an ambassador. And she had somebody make her a cannon. And it was brass, and it had got little wheels, and it was as long as your hand. And you put in a bit of powder, and it was a pinch, and you put in a ball, and it was like a peppercorn. And you waited. And there was a flea, and it was on the pillow, and it was having a sit down. And she got her eye right down behind it. And there was a bang, and somebody dropped a tray. And then she said that she did not want to be the queen any more, and she took off the crown herself because nobody else would do it. And she went to Rome on a horse. And she took the paintings, and she took the cannon."
SUBJECT = "Queen Christina of Sweden, 1626 to 1689, crowned as a child and said to have had a tiny cannon made for shooting at fleas; the dawn lessons with Descartes in Stockholm, and her abdication at Uppsala in 1654."
ORIGIN = {
    "maker": "somebody who could not sleep",
    "today": "it is having a sit down",
    "needs": "a very small target",
}
FLEA, GUN, BED = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for i in range(19):                                                       # and there was a flea, and it was on the pillow, and the core is under its tummy
        u = i / 18; a = math.radians(196 - 222 * u); R = 700; tall = 250 * math.sin(math.pi * min(1, 0.12 + 0.95 * u)) ** 0.7
        c = P(math.cos(a) * R * 1.04, math.sin(a) * R * 0.92 + 20, 0); o = W.unit(P(math.cos(a), math.sin(a), 0)); t = P(-math.sin(a), math.cos(a), 0)
        for m in range(11):
            q = math.radians(-24 + 228 * m / 10); v = o * math.sin(q) + P(0, 0, 1) * math.cos(q); p = c + v * P(tall * 0.75, tall * 0.75, tall * 0.62)
            if 485 < np.linalg.norm(p) < 1108: fill(w, p, v, t, (tall * 0.24 + 14, 20, 128 if i % 2 else 108), W.BLUE if i % 3 == 0 and m % 2 else FLEA, "there was a flea and it was on the pillow", 446, 1130)
        if i % 2 == 0 and 1 < i < 18: [rod(c + o * tall * 0.78 + Z * 40 * e, c + o * (tall * 0.78 + 90) - t * 60 + Z * 60 * e, 11, W.BLUE, "there was a flea and it was on the pillow", 40) for e in (-1, 1) if np.linalg.norm(c + o * (tall * 0.78 + 100)) < 1100]
    for g in (-1, 1): disc(P(-706, -40, 118 * g), P(0, 0, g), 34, W.BLUE, "it had got its eye on somebody", 20, 18); tube(w, [P(-690, -190, 50 * g), P(-650, -300, 50 * g), P(-600, -400, 40 * g)], [24, 20, 10], FLEA, "it had got its eye on somebody", 6, 34, lambda t, k: W.BLUE if t > 0.8 else FLEA)
    for g in (-1, 1):                                                         # and it had got very big back legs
        for (A, B, C, D_, r) in ((P(560, 260, 150 * g), P(920, 330, 300 * g), P(790, -210, 330 * g), P(980, -480, 280 * g), 62), (P(-240, 520, 120 * g), P(-470, 210, 470 * g), P(-560, -150, 560 * g), P(-700, -470, 540 * g), 38), (P(-560, 240, 130 * g), P(-840, 60, 340 * g), P(-830, -260, 420 * g), P(-900, -480, 380 * g), 34)):
            tube(w, [A, B], [r * 1.5, r * 0.8], FLEA, "it had got very big back legs", 9, 46, lambda t, k: W.BLUE if k == 4 else FLEA); tube(w, [B, C], [r * 0.8, r * 0.55], FLEA, "it had got very big back legs", 8, 44); tube(w, [C, D_], [r * 0.5, r * 0.26], FLEA, "it had got very big back legs", 6, 40, lambda t, k: W.BLUE if t > 0.85 else FLEA); [rod(B + (C - B) * s, B + (C - B) * s + P(46, -30, 20 * g), 9, W.BLUE, "it had got very big back legs", 30) for s in (0.3, 0.55, 0.8)]
    for i in range(-10, 11):                                                  # the pillow
        for r in range(-7, 8):
            x = i * 94; z = r * 104; b = max(0, 1 - (x / 1010) ** 2) * max(0, 1 - (z / 800) ** 2); p = P(x, -760 + 210 * b ** 0.5 - 0 * r, z)
            if b > 0.02 and 485 < np.linalg.norm(p) < 1108: fill(w, p, P(0.0012 * x, 1, 0.0014 * z), X, (100, 18, 90), W.BLUE if i % 4 == 0 else GUN if (i % 4 == 2 and r % 3 == 0) else BED, "it was the queen's pillow", 446, 1130)
    for i in range(-9, 10): [fill(w, P(i * 100, -800 + 16 * (i % 2), z * 1.0), P(0, 0.3, z), X, (70, 14, 92), W.BLUE if i % 2 else BED, "it was the queen's pillow", 446, 1130) for z in (-720, 720) if np.linalg.norm(P(i * 100, -800, z)) < 1105]
    cn = P(250, -500, -520); dr = W.unit(P(-0.75, 0.62, 0.05)); sd = W.unit(np.cross(dr, Z)); lo = cn - dr * 130; hi = cn + dr * 250   # and it was brass and it had got little wheels
    tube(w, [lo - dr * 40, lo, cn, hi - dr * 30, hi], [40, 88, 76, 60, 76], GUN, "it was brass and it was as long as your hand", 12, 40, lambda t, k: W.BLUE if t > 0.93 or 0.12 < t < 0.2 or 0.5 < t < 0.57 else GUN); ball(lo - dr * 78, 30, GUN, "it was brass and it was as long as your hand", 18, 14)
    for g in (-1, 1):
        wc = cn + P(-20, -70, 118 * g); [fill(w, wc + P(math.cos(q) * 122, math.sin(q) * 122, 0), P(math.cos(q), math.sin(q), 0), P(-math.sin(q), math.cos(q), 0), (28, 26, 50), W.BLUE if z % 4 == 0 else GUN, "it had got little wheels", 446, 1130) for z in range(15) for q in [math.tau * z / 15]]; [rod(wc + P(math.cos(q), math.sin(q), 0) * 18, wc + P(math.cos(q), math.sin(q), 0) * 104, 15, GUN, "it had got little wheels", 40) for z in range(8) for q in [math.tau * z / 8]]
    bl = hi + dr * 150; ball(bl, 34, W.BLUE, "it was like a peppercorn", 20, 14); [rod(hi + dr * 20 + v * 40, hi + dr * 90 + v * 130, 16, W.BLUE if z % 2 else GUN, "there was a bang", 34) for z in range(8) for v in [sd * math.cos(math.tau * z / 8) + Z * math.sin(math.tau * z / 8)]]
    qn = P(560, -640, -540); man(w, qn, UP, W.unit(P(-0.85, 0.1, -0.35)), BED, 2.7, ((1.5, 1.0), (1.4, 0.7)), 0.5, part="she got her eye right down behind it"); hq = qn + UP * 510 + P(-40, 0, 0); hd(hq, 86, P(-0.85, 0.1, -0.5), BED, GUN, "she got her eye right down behind it", 1.7); [fill(w, hq + P(math.cos(q) * 70, 92 + 14 * (z % 2), math.sin(q) * 70), P(math.cos(q), 0, math.sin(q)), UP, (34, 13, 46 + 26 * (z % 2)), W.BLUE if z % 2 else GUN, "she took off the crown herself", 446, 1130) for z in range(12) for q in [math.tau * z / 12]]
    dc = P(-560, -640, -640); sit(w, dc, W.unit(P(0.6, 0.1, -0.8)), GUN, 1.9, ((1.0, 1.0), (1.1, 1.4)), "he caught a cold"); hd(dc + UP * 264, 66, P(0.6, 0.1, -0.8), W.BLUE, FLEA, "he caught a cold", 1.4)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it had got little wheels", "she took off the crown herself", "she got her eye right down behind it", "he caught a cold", "it was like a peppercorn", "there was a bang", "it was brass and it was as long as your hand", "it had got its eye on somebody", "there was a flea and it was on the pillow", "it had got very big back legs")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "flea": eye([0, 100, -2050], [0, 0, 0], 80),
    "gun": eye([-120, -260, -1550], [100, -220, -40], 68),
    "queen": eye([760, -160, -1500], [220, -120, -40], 70),
}
PARTS = {"nucleus": "Candles", "membrane": "Tapestry", "cytoplasm": ("Feather", "even"), "sky": "Bedroom"}
FLORA = [
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MorningGlory", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Frond", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Peacock", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SeaAngel", "Charge", 4), ("StarMole", "Mass", 4), ("Nightjar", "Space", 3), ("Sloth", "Mass", 2), ("Lemur", "Mass", 3))]
HIVES = []
