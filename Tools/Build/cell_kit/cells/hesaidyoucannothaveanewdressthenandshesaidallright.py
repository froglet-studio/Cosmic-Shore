"""It is a cup of coffee and she has got it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaidyoucannothaveanewdressthenandshesaidallright"
SEED = 3692
NAME = "He Said No Husband and She Thought About It for a Bit"
DESCRIPTION = "There was a coffee house, and it was on a Friday, and they had music. And he usually did ones for the church, and he had done about two hundred. And he said, I have done a silly one. And there was a man in it, and he came on, and he was grumbling like a bear. And he had a daughter. And he said, you have got to stop having it. And she said, but if I do not have it three times a day then I will go like an old dried up bit of goat. And he said, then you cannot go to any weddings. And she said, all right. And he said, then you cannot look out of the window. And she said, all right. And he said, you cannot have a silver ribbon. And she said, all right, but leave me my cup. And she did a whole song to it. And it was nicer than a thousand kisses, she said. And he thought. And he said, then there will not be any husband. And there was a bit where only the flute did anything. And she said, oh. And she said, I will stop then. And he went off to find one. And she told everybody, not very loud, that nobody was coming in the house unless he wrote down on a bit of paper that she could have it whenever she liked. And they all sang at the end, and it said that a cat will not leave a mouse alone. And everybody had another cup."
SUBJECT = "Johann Sebastian Bach's Coffee Cantata, Schweigt stille plaudert nicht, performed at Zimmermann's coffee house in Leipzig in the 1730s: Schlendrian and his daughter Lieschen."
ORIGIN = {
    "maker": "a father like a bear",
    "today": "she is having another cup",
    "needs": "a husband who has written it down",
}
DAUGHTER, FATHER, CUP = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # leave me my cup: it is the size of a church, and the core is in it, and she is sitting on the edge of it
    for r in range(7):
        t = r / 6; y = -150 - 640 * t; R = 790 - 400 * t ** 1.7; dR = -400 * 1.7 * t ** 0.7 / 640; k = round(math.tau * R / 100)
        for z_ in range(k): q = math.tau * z_ / k + 0.12 * r; o = P(math.cos(q), 0, math.sin(q)); p = o * R + UP * y; (fill(w, p, W.unit(o + UP * dR), W.unit(UP - o * dR), (math.tau * R / k * 0.92, 13, 104), W.BLUE if r == 0 and z_ % 2 else FATHER if r in (2, 4) and z_ % 3 == 0 else DAUGHTER if r == 3 and z_ % 2 else CUP, "but leave me my cup", 446, 1130) if 500 < np.linalg.norm(p) < 1100 else None)
    for r in range(3): R = 500 + 92 * r; k = round(math.tau * R / 100); [fill(w, P(math.cos(q) * R, -236 + 7 * math.sin(5 * q + r), math.sin(q) * R), UP, P(math.cos(q), 0, math.sin(q)), (math.tau * R / k * 0.92, 11, 87), W.BLUE if (z_ + r) % 5 == 0 else FATHER, "three times a day or i will go like an old bit of goat", 446, 1130) for z_ in range(k) for q in [math.tau * z_ / k + 0.1 * r]]
    tube(w, [P(770, -240, -160), P(960, -200, -200), P(1000, -380, -200), P(880, -560, -170), P(660, -600, -140)], [40, 44, 44, 42, 36], CUP, "but leave me my cup", 8, 60, lambda t, k_: W.BLUE if k_ % 3 == 0 else CUP)
    # and she did a whole song to it: the steam goes up in five lines, round and round, and it has got the tune on it
    def sp(t, v): a = 0.7 + 3.6 * math.pi * t; R = 640 + 60 * math.sin(2 * math.pi * t); y = -40 + 860 * t + 44 * (v - 2); lim = math.sqrt(max(0, 1070 ** 2 - y * y)); return P(math.cos(a) * min(R, lim), y, math.sin(a) * min(R, lim))
    for v in range(5):
        for n in range(74): a, b = sp(n / 74, v), sp((n + 1) / 74, v); d = W.unit(b - a); c = (a + b) / 2; (fill(w, c, W.unit(P(c[0], 0, c[2])), d, (13, 13, np.linalg.norm(b - a) * 0.93), W.BLUE if v in (0, 4) else DAUGHTER, "and she did a whole song to it", 446, 1130) if 480 < np.linalg.norm(c) < 1090 else None)
    for n in range(26):
        t = (n + 0.5) / 26; v = (0, 1, 2, 1, 3, 4, 3, 2)[n % 8]; c = sp(t, v); o = W.unit(P(c[0], 0, c[2])); s_ = -1 if c[2] < 0 else 1; c = c + o * 32
        if not 520 < np.linalg.norm(c) < 1040: continue
        ball(c, 34, CUP if n % 3 else FATHER, "and she did a whole song to it", 21, 13); tg = np.cross(UP, o); rod(c + tg * 30 + UP * 20, c + tg * 30 + UP * 150, 13, W.BLUE, "and she did a whole song to it", 44, 0)
    # she is on the edge, and he came on and he was grumbling like a bear
    b = P(-330, -120, -720); f = W.unit(P(0.45, 0, -0.9)); sit(w, b, f, DAUGHTER, 1.6, ((1.9, 1.7), (0.7, 0.7)), "she said all right and then she had another one"); h = b + UP * 230; hd(h, 58, f, W.BLUE, CUP, "she said all right and then she had another one", 1); cp = b + UP * 262 + f * 130 + np.cross(UP, f) * -30; [fill(w, cp + P(math.cos(q), 0, math.sin(q)) * (22 + 12 * m) + UP * 26 * m, W.unit(P(math.cos(q), -0.3, math.sin(q))), UP, (math.tau * (22 + 12 * m) / 8 * 0.92, 10, 26), W.BLUE if m == 2 else CUP, "she said all right and then she had another one", 446, 1130) for m in range(3) for q in [math.tau * z_ / 8 for z_ in range(8)]]
    b = P(410, -800, -600); f = W.unit(P(-0.75, 0.1, -0.5)); tube(w, [b + UP * 20, b + UP * 120, b + UP * 230, b + UP * 300], [104, 132, 118, 70], FATHER, "he came on and he was grumbling like a bear", 12, 46, lambda t, k_: W.BLUE if 0.35 < t < 0.5 else FATHER); hd(b + UP * 372, 72, f, W.BLUE, DAUGHTER, "he came on and he was grumbling like a bear"); [tube(w, [b + UP * 256 + np.cross(UP, f) * 100 * e, b + UP * 190 + np.cross(UP, f) * 190 * e, b + UP * 130 + np.cross(UP, f) * 120 * e + f * 60], [42, 38, 30], FATHER, "he came on and he was grumbling like a bear", 8, 40) for e in (-1, 1)]
    # and it said that a cat will not leave a mouse alone, and everybody had another cup
    c = P(-430, -780, -560); f = W.unit(P(0.9, 0, -0.3)); tube(w, [c - f * 100, c, c + f * 70], [54, 58, 48], CUP, "a cat will not leave a mouse alone", 9, 40); h = c + f * 116 + UP * 60; ball(h, 48, CUP, "a cat will not leave a mouse alone", 24, 13, lambda q, f=f: W.BLUE if q @ f > 0.6 else CUP); [rod(h + UP * 34 + np.cross(UP, f) * 28 * e, h + UP * 84 + np.cross(UP, f) * 34 * e, 17, DAUGHTER, "a cat will not leave a mouse alone", 26, 0) for e in (-1, 1)]; tube(w, [c - f * 100, c - f * 180 + UP * 60, c - f * 170 + UP * 190], [18, 15, 11], CUP, "a cat will not leave a mouse alone", 6, 34); ms = c + f * 300 - UP * 20; ball(ms, 34, FATHER, "a cat will not leave a mouse alone", 19, 11); [ball(ms + UP * 32 + np.cross(UP, f) * 26 * e, 15, W.BLUE, "a cat will not leave a mouse alone", 14, 9) for e in (-1, 1)]
    for r in range(3): R = 520 + 92 * r; k = round(math.tau * R / 100); [fill(w, P(math.cos(q) * R, -905 + 44 * r * 0.6, math.sin(q) * R), W.unit(P(-math.cos(q) * 0.25, 1, -math.sin(q) * 0.25)), P(math.cos(q), 0, math.sin(q)), (math.tau * R / k * 0.92, 13, 88), W.BLUE if r == 2 or z_ % 6 == 0 else CUP if (z_ + r) % 2 else DAUGHTER, "but leave me my cup", 446, 1130) for z_ in range(k) for q in [math.tau * z_ / k] if np.linalg.norm(P(R, -905 + 26 * r, 0)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she said all right and then she had another one", "a cat will not leave a mouse alone", "he came on and he was grumbling like a bear", "and she did a whole song to it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cup": eye([0, 260, -2050], [0, -20, 0], 88),
    "daughter": eye([-260, 160, -1700], [-260, -120, -400], 56),
    "bear": eye([300, -200, -1700], [120, -500, -300], 60),
}
PARTS = {"nucleus": "Candles", "membrane": "Fiddles", "cytoplasm": ("Note", "even"), "sky": "Chapel"}
FLORA = [
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Pomegranate", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.58},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mouse", "Time", 3), ("Musca", "Space", 4), ("Panda", "Mass", 2), ("Raphus", "Charge", 4), ("Goose", "Mass", 3))]
HIVES = []
