"""It is a barrel and there is a queen in it, and a baby.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hisfatherwasnotevenaskedaboutit"
SEED = 3423
NAME = "He Had Got So Big That He Put His Head Through the Lid"
DESCRIPTION = "There were three sisters, and they were sewing, and they said what they would do if they were the queen. And one said, I would cook. And one said, I would make a lot of cloth. And one said, I would have a very big baby. And the king was listening at the window. So he married that one. And the other two did the cooking and the sewing, and they were not happy about it. And he went off to a war, and the baby came, and it was very big, and they wrote him a letter. And the sisters changed the letter. And it said, it is not a boy and it is not a girl, it is not a mouse and it is not a frog. And then they changed the one that he sent back. And that one said, put them both in a barrel and put it in the sea. So they did. And they put tar on it. And it was dark, and there were stars going past, and you could not see them. And the boy got bigger every hour. And he said, wave, you go where you like, put us down on something. And it did. And he stood up, and he pushed with his feet and his head, and the bottom came out."
SUBJECT = "The Tale of Tsar Saltan by Pushkin, opera by Rimsky-Korsakov: the tsaritsa and Prince Gvidon sealed in a tarred barrel and thrown in the sea, the island of Buyan, the envious sisters, the swan, the bumblebee."
ORIGIN = {
    "maker": "a cooper, and he did not ask what it was for",
    "today": "somebody has got too big for it in the night",
    "needs": "an island",
}
QUEEN, SEA, BARREL = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    ax = W.unit(P(0.965, 0.262, 0)); up = W.unit(np.cross(P(0, 0, 1), ax)); fr = -Z        # they put it in the sea
    for m in range(17):
        u = (m - 8) / 8; R = 575 * (1 - 0.24 * u * u); sl = -575 * 0.48 * u / 690
        for i in range(40):
            a = math.tau * i / 40; e = up * math.cos(a) + fr * math.sin(a); p = ax * 690 * u + e * R
            if math.sin(a) > 0 and math.hypot(690 * u / 470, math.cos(a) * R / 420) < 1: continue
            fill(w, p, e, ax + e * sl, (math.tau * R / 40 * 0.95, 22, 82), QUEEN if m in (3, 13) else W.BLUE if m in (0, 16) or (i * 7 + m) % 31 == 0 else BARREL, "they put it in the sea", 446, 1130)
    for i in range(46): a = math.tau * i / 46; e = ax * math.cos(a) * 492 + up * math.sin(a) * 440; fill(w, e - Z * (430 + 40 * abs(math.cos(a))), W.unit(e / 480 * 0.4 - Z), ax * -math.sin(a) + up * math.cos(a), (52, 28, 58), W.BLUE if i % 2 else SEA, "they put tar on it", 446, 1130)
    for h in range(5): R = 90 * h + 20; k = max(4, round(math.tau * R / 78)); [fill(w, -ax * 705 + (up * math.cos(a) + fr * math.sin(a)) * R, -ax, up * math.cos(a) + fr * math.sin(a), (math.tau * R / k * 0.94, 20, 86), W.BLUE if h == 2 else BARREL if h % 2 else QUEEN, "they put tar on it", 446, 1130) for a in [math.tau * z / k for z in range(k)]]
    hd = ax * 850 + up * 60; tube(w, [ax * 640, ax * 760 + up * 20], [120, 84], SEA, "he got bigger every hour", 13, 46); ball(hd, 132, SEA, "he got bigger every hour", 40, 15, lambda q: QUEEN if q[1] > 0.5 or q[2] > 0.45 else SEA); [ball(hd + P(g * 46 + 34, 18, -118), 20, W.BLUE, "he got bigger every hour", 13, 11) for g in (-1, 1)]; [fill(w, hd + P(36 + 22 * m, -56 - 5 * abs(m), -112), -Z, X, (16, 16, 20), BARREL, "he got bigger every hour", 446, 1130) for m in (-1, 0, 1)]; [fill(w, hd + P(math.cos(a) * 104, 104 + 18 * (z % 2), math.sin(a) * 104), P(math.cos(a), 0.2, math.sin(a)), UP, (40, 13, 54), W.BLUE if z % 2 else BARREL, "he got bigger every hour", 446, 1130) for z, a in enumerate([math.tau * v / 14 for v in range(14)])]
    for g in (-1, 1): b_ = ax * 700 + up * (300 * g) + fr * 130; tube(w, [ax * 690 + up * 190 * g + fr * 60, b_ + ax * 90, b_ + ax * 30 + up * 60 * g + fr * 90], [54, 48, 34], SEA, "he pushed with his feet and his head", 9, 42, lambda t, k: W.BLUE if k == 1 else SEA)
    for n in range(9): a = n * 2.4; p = ax * (860 + 40 * (n % 3)) + (up * math.cos(a) + fr * math.sin(a)) * (330 + 30 * (n % 2)); fill(w, p, P(math.cos(n), 0.4, math.sin(n)), ax + up * math.cos(a), (62, 18, 130), W.BLUE if n % 3 == 0 else BARREL, "the bottom came out", 446, 1130) if np.linalg.norm(p) < 1060 else None
    q_ = P(-210, -400, -330); sit(w, q_, W.unit(P(0.5, 0, -1)), QUEEN, 1.05, ((0.8, 0.6), (0.8, 0.5)), "there is a queen in it, and a baby"); [fill(w, q_ + P(0, 205, 0) + P(math.cos(a) * 34, 0, math.sin(a) * 34), P(math.cos(a), 0, math.sin(a)), UP, (18, 9, 34), W.BLUE if z % 2 else BARREL, "there is a queen in it, and a baby", 446, 1130) for z, a in enumerate([math.tau * v / 9 for v in range(9)])]
    for g, x0, z0 in ((-1, -560, -430), (1, 470, -470)):                      # wave, you go where you like
        for m in range(16):
            t = m / 15; a = math.radians(-60 + 300 * t); R = 250 * (1 - 0.62 * t); c = P(x0, -640, z0); p = c + P(g * (math.cos(a) * R - 40), math.sin(a) * R + 110, 0); [fill(w, p + Z * 74 * z + X * 14 * z * g, P(g * math.cos(a), math.sin(a), 0), P(-g * math.sin(a), math.cos(a), 0), (71, 16, 66), W.BLUE if m > 12 or (m + z) % 6 == 0 else SEA, "wave, you go where you like", 446, 1130) for z in (-1, 0, 1, 2) if np.linalg.norm(p + Z * 74 * z) < 1100]
    be = P(-520, 640, -480); ball(be, (92, 66, 60), BARREL, "nobody had asked the bee", 34, 13, lambda q: QUEEN if abs(q[0] * 3.2) % 2 < 0.8 else BARREL); ball(be + P(108, 0, -8), 44, QUEEN, "nobody had asked the bee", 22, 12); [fill(w, be + P(-20 + g * 26, 88 + 30 * m, 30 * g), P(0.3, 0.2, -1), P(-0.4 + 0.5 * g, 1, 0), (64 - 10 * m, 10, 54), W.BLUE, "nobody had asked the bee", 446, 1130) for g in (-1, 1) for m in range(2)]; fill(w, be + P(-112, -6, 0), UP, X, (16, 16, 44), W.BLUE, "nobody had asked the bee", 446, 1130)
    sw = P(120, -800, -660); ball(sw, (118, 56, 66), W.BLUE, "a swan was going past", 32, 13, lambda q: SEA if q[1] < -0.3 else W.BLUE); tube(w, [sw + P(90, 30, 0), sw + P(150, 110, 0), sw + P(110, 200, 0), sw + P(140, 250, 0), sw + P(190, 236, 0)], [32, 24, 20, 26, 12], W.BLUE, "a swan was going past", 7, 34, lambda t, k: BARREL if t > 0.9 else W.BLUE); [fill(w, sw + P(-60 - 26 * m, 60 + 22 * m, 24 * g), P(0, 1, 0.4 * g), P(-1, 0.6, 0), (52, 11, 64), QUEEN if m == 0 else W.BLUE, "a swan was going past", 446, 1130) for g in (-1, 1) for m in range(3)]
    for i in range(46): a = i * W.GOLDEN; y = 1 - 0.95 * (i * 0.7549 % 1); r = math.sqrt(1 - y * y); p = P(math.cos(a) * r, y, math.sin(a) * r) * 1040; [fill(w, p, p, P(math.cos(q), math.sin(q), 0), (13, 11, 50), W.BLUE if i % 3 else BARREL, "there were stars going past", 446, 1130) for q in (0.3, 1.87)]
    qy = P(-760, -560, 420); [fill(w, qy + P(x * 70, -70 * y, z * 70), UP if y == 0 else (P(0, 0, -1) if z == -1 else X * (1 if x > 0 else -1)), X if y == 0 or z == -1 else UP, (67, 24, 67), W.BLUE if (x + y + z) % 4 == 0 else QUEEN, "and the sisters changed the letter", 446, 1130) for x in range(-2, 3) for y in range(4) for z in range(-1, 3) if (y == 0 or z == -1 or abs(x) == 2) and np.linalg.norm(qy + P(x * 70, -70 * y, z * 70)) < 1100]; [man(w, qy + P(110 * g - 20, 14, 0), UP, P(0.7, 0, -0.7), (BARREL, QUEEN)[g > 0], 1.35, ((1.2, 1.5), (0.6, 0.4)), 0.0, hat=W.BLUE, part="and the sisters changed the letter") for g in (-1, 1)]; [fill(w, qy + P(20 + 44 * x, 260 + 44 * y, -120), P(0.5, 0, -1), UP, (42, 9, 42), W.BLUE, "and the sisters changed the letter", 446, 1130) for x in (0, 1) for y in (0, 1)]
    for x in range(-13, 14):
        for z in range(-12, 13):
            h_ = math.sin(x * 0.7 + z * 0.4) + 0.5 * math.sin(z * 1.1 - x * 0.3); p = P(x * 83, -950 + 52 * h_, z * 83)
            if np.linalg.norm(p) < 1125: fill(w, p, UP + P(-0.44 * math.cos(x * 0.7 + z * 0.4), 0, -0.25 * math.cos(x * 0.7 + z * 0.4)), X, (80, 19, 80), W.BLUE if h_ > 1.05 else QUEEN if h_ < -1.0 else SEA, "they put it in the sea", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he got bigger every hour", "there is a queen in it, and a baby", "nobody had asked the bee", "a swan was going past", "and the sisters changed the letter", "he pushed with his feet and his head", "the bottom came out")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "lid": eye([980, 520, -1160], [260, 60, 0], 76),
    "bee": eye([-560, 560, -1480], [-160, 140, 0], 72),
    "sisters": eye([-1140, -120, -700], [-160, -160, 0], 88),
}
PARTS = {"nucleus": "Crowns", "membrane": "Breakers", "cytoplasm": ("Bubbles", "even"), "sky": "Moonroad"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Bee", "Mass", 4), ("Crab", "Mass", 3))]
HIVES = []
