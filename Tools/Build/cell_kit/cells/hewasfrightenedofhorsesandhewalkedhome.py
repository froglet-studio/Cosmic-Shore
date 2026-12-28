"""He has left a poem in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hewasfrightenedofhorsesandhewalkedhome"
SEED = 3819
NAME = "He Said Please and He Left Them a Poem in the Box"
DESCRIPTION = "It is a box and there is no money in it. Black Bart, in California. It was in 1877, and he held up the stage coach. He had a flour sack on his head with two holes in it, and a long white coat, and he said please. He said would you throw down the box. And there were guns all along behind the rocks, pointing, and it was only him, they were sticks. And he did not take anything from the ladies. And when they came back for the box there was a bit of paper in it, and it was a poem, and it rhymed. He signed it, the Po 8. He did it twenty eight times. And he walked home, every time, over the mountains, because he did not like horses. And the last time he dropped his handkerchief. And it had a little mark on it from the laundry. And there were ninety one laundries in San Francisco, and a man went to all of them. And they said oh yes, that is Mr Bolton, he is in on Thursdays. He had a gold watch and a very nice hat, and he said he was in mines."
SUBJECT = "black bart charles boles, stagecoach robber poet of california, caught by a laundry mark"
ORIGIN = {
    "maker": "a schoolmaster who did not like horses",
    "today": "he has got a poem in his pocket and it nearly scans",
    "needs": "please, and would you throw down the box",
}
SACK, ROCKS, COACH = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # he had a flour sack on his head with two holes in it, and the core is him
    PO8 = ("XX..XXX..XX.", "X.X.X.X.X..X", "XX..X.X..XX.", "X...X.X.X..X", "X...XXX..XX.")
    for m in range(17):
        ph = math.radians(20 + 134 * m / 16); k = round(46 * math.sin(ph) ** 0.8)
        for n in range(k):
            a = math.tau * (n + 0.5 * (m % 2)) / k; o = P(math.cos(a) * math.sin(ph), math.cos(ph), math.sin(a) * math.sin(ph)); R = 600 + 16 * math.sin(7 * a) * (m / 16); q = o * P(R, R * 1.04, R * 0.96)
            if any(math.hypot((q[0] - 215 * e) / 128, (q[1] - 110) / 92) < 1 for e in (-1, 1)) and q[2] < 0 or np.linalg.norm(q) < 470: continue
            fill(w, q, W.unit(o), P(-math.sin(a), 0, math.cos(a)), (86, 8, math.tau * R * math.sin(ph) / k * 0.92), W.BLUE if (n * 5 + m * 3) % 13 == 0 else SACK, "he had a flour sack on his head with two holes in it", 446, 1130)
    for e in (-1, 1): [fill(w, P(215 * e + 148 * math.cos(v), 110 + 110 * math.sin(v), -math.sqrt(max(1, 590 ** 2 - (215 * e + 148 * math.cos(v)) ** 2 - (110 + 110 * math.sin(v)) ** 2)) - 24), -Z, P(-math.sin(v), math.cos(v), 0), (30, 18, 46), COACH, "he had a flour sack on his head with two holes in it", 446, 1130) for v in np.linspace(0, math.tau, 17, endpoint=False)]
    for r, row in enumerate(PO8):
        for c_, ch in enumerate(row):
            if ch == "X": x = (c_ - 5.5) * 46; y = -90 - 46 * r; fill(w, P(x, y, -math.sqrt(585 ** 2 - x * x - y * y) - 34), W.unit(P(x, y, -500)), UP, (42, 16, 42), ROCKS, "he signed it the Po 8", 446, 1130)
    [fill(w, P(math.cos(v) * 300, -560, math.sin(v) * 290), P(math.cos(v), 0, math.sin(v)), UP, (58, 22, 84), W.BLUE if i % 3 == 0 else COACH, "he had a flour sack on his head with two holes in it", 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 21, endpoint=False))]
    # he had a very nice hat
    tube(w, [P(0, 560, 0), P(0, 610, 0), P(0, 800, 0), P(0, 880, 0)], [350, 340, 310, 190], COACH, "he had a very nice hat", 34, 62, lambda t, k: W.BLUE if 0.2 < t < 0.36 else COACH); [fill(w, P(math.cos(v) * R, 566 + 10 * (R > 430), math.sin(v) * R), UP, P(-math.sin(v), 0, math.cos(v)), (76, 14, math.tau * R / 34 * 0.92), COACH, "he had a very nice hat", 446, 1130) for R in (400, 482) for v in np.linspace(0, math.tau, 34, endpoint=False)]
    # and there were guns all along behind the rocks, and they were sticks
    for i in range(17):
        a = math.radians(-24 + 228 * i / 16); o = P(math.cos(a), 0, math.sin(a)); c = o * 850 + UP * (-560 + 70 * math.sin(3 * i)); s_ = (150, 190, 170)[i % 3]
        ball(c, P(s_, s_ * 0.9, 130), ROCKS, "there were guns all along behind the rocks", 74, 11, lambda q, i=i: W.BLUE if (q[0] * 5 + q[1] * 7 + i) % 5 < 0.5 else ROCKS, lambda q, o=o: (q @ o) < 0.45)
        p0 = c + UP * s_ * 0.86; g = W.unit(P(0, -500, -300) - p0); rod(p0 - g * 60, p0 + g * 190, 17, SACK if i % 2 else W.BLUE, "and they were only sticks", 52)
        if i % 2 == 0 and np.linalg.norm(p0 + UP * 60) < 1060: disc(p0 + UP * 34, UP, 72, COACH, "and they were only sticks", 32, 11); ball(p0 + UP * 56, P(38, 30, 38), COACH, "and they were only sticks", 20, 10)
    # he said would you throw down the box
    b = P(-430, -820, -440); f = W.unit(P(0.95, 0, -0.3)); s_ = np.cross(UP, f)
    for i in range(-2, 3):
        for m in range(4): [fill(w, b + f * 62 * i + UP * (70 + 58 * m) + s_ * 104 * e, s_ * e, UP, (55, 13, 58), W.BLUE if (i in (-1, 1) and m == 2) else COACH, "he held up the stage coach", 446, 1130) for e in (-1, 1) if not (i == 0 and m == 2)]
        for j_ in (-1, 0, 1): fill(w, b + f * 62 * i + UP * 308 + s_ * 68 * j_, UP, f, (58, 14, 64), COACH, "he held up the stage coach", 446, 1130)
    for i in (-2, 2): [disc(b + f * 92 * i / 1.4 + s_ * 134 * e + UP * 10, s_ * e, 84 if i < 0 else 66, SACK, "he held up the stage coach", 27, 16, lambda t: W.BLUE if t > 0.72 else SACK) for e in (-1, 1)]
    q = b + f * 130 + UP * 310; sit(w, q, f, ROCKS, 1.15, ((1.2, 2.7), (1.2, 2.7)), "he said would you throw down the box"); hd(q + UP * 141, 37, f, W.BLUE, SACK, "he said would you throw down the box"); disc(q + UP * 166, UP, 62, SACK, "he said would you throw down the box", 27, 10)
    # and there was a bit of paper in it
    c = P(330, -840, -500); [fill(w, c + P(56 * i, 46 * m, 88 * e), Z * e, UP, (43, 14, 53), W.BLUE if i in (-2, 2) else COACH, "there was a bit of paper in the box and it was a poem", 446, 1130) for i in range(-2, 3) for m in range(3) for e in (-1, 1)]; [fill(w, c + P(146 * e, 46 * m, 48 * j_), X * e, UP, (43, 14, 46), COACH, "there was a bit of paper in the box and it was a poem", 446, 1130) for e in (-1, 1) for m in range(3) for j_ in (-1, 0, 1)]; [fill(w, c + P(56 * i, 150 + 46 * m, 104 + 26 * m), W.unit(P(0, 0.4, -1)), X, (53, 14, 44), W.BLUE if i in (-2, 2) else COACH, "there was a bit of paper in the box and it was a poem", 446, 1130) for i in range(-2, 3) for m in range(3)]; [fill(w, c + P(44 * i, 170 + 44 * j_, 10), W.unit(P(0.1, 0.25, -1)), UP, (41, 10, 41), W.BLUE, "there was a bit of paper in the box and it was a poem", 446, 1130) for i in (-1, 0, 1) for j_ in (-1, 0, 1, 2)]; [fill(w, c + P(-14 + 6 * (i % 2), 140 + 34 * i, -4), W.unit(P(0.1, 0.25, -1)), X, (9, 9, 88 - 18 * (i % 2)), SACK, "there was a bit of paper in the box and it was a poem", 446, 1130) for i in range(4)]
    for r in range(6): R = 330 + 118 * r; k = round(math.tau * R / 118); [fill(w, P(math.cos(a) * R, -850 + (170 if math.sin(a) > 0.1 else 0), math.sin(a) * R), W.unit(UP + 0.1 * P(math.sin(5 * n), 0, math.cos(4 * n))), P(-math.sin(a), 0, math.cos(a)), (110, 11, math.tau * R / k * 0.9), W.BLUE if (n + 2 * r) % 8 == 0 else ROCKS if (n + r) % 2 else SACK, "he walked home over the mountains", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 850 - (170 if math.sin(a) > 0.1 else 0)) < 1108]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a bit of paper in the box and it was a poem", "he said would you throw down the box", "he held up the stage coach", "he signed it the Po 8")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "poem": eye([250, -450, -1700], [290, -720, -500], 42),
    "coach": eye([-450, -400, -1750], [-420, -640, -440], 46),
    "sack": eye([250, 300, -1700], [0, 140, 0], 62),
}
PARTS = {"nucleus": "Bones", "membrane": "Cartwheels", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Cooksonia", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Gentian", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Peacock", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Manis", "Space", 4), ("Sloth", "Mass", 2), ("Diplodocus", "Charge", 2), ("Echidna", "Mass", 3), ("Dimetrodon", "Time", 2))]
HIVES = []
