"""All aboard, no, not you, well, all right, but she sits on the floor.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shewastwentydollarsandshesleptunderhisbed"
SEED = 3963
NAME = "He Got Off to Stretch His Legs and Got Back On with a Bear"
DESCRIPTION = "It is a train, and it has stopped, and there is a soldier on the platform and he has got a baby bear on a string. And he was a vet, he was going to look after the horses. And there was a man on a bench with a bear cub, and he said, twenty dollars. And so he bought it. And he named it after his town. And his colonel was cross, and then he was not. And she slept under his bed, and she went to England on a boat. And then he had to go to France, and it was not safe for a bear. And so he put her in the zoo, just until he got back. And she was so nice that they let the children ride on her. And there was one little boy, and he went right in with her, and he gave her some condensed milk off a spoon. And he went home, and he had a teddy. And he changed its name."
SUBJECT = "Winnie the black bear, Harry Colebourn, White River Ontario station 1914, London Zoo, Christopher Robin Milne"
ORIGIN = {
    "maker": "a soldier, he looks after the horses",
    "today": "all aboard, mind the bear",
    "needs": "some condensed milk, on a spoon",
}
ENGINE, SOLDIER, BEAR = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # it is a train and it is coming straight at you, and it has stopped, and the core is the fire in the front of it
    PE = "it was only stopping to get some water"; FY = -760
    for r in range(9):
        z = -390 + 96 * r; R = 486 + (18 if r in (0, 4) else 0); k = round(math.tau * R / 94)
        for n in range(k):
            b = math.tau * (n + 0.5 * (r % 2)) / k; q = P(math.cos(b) * R, math.sin(b) * R, z)
            if np.linalg.norm(q) > 474 and np.linalg.norm(q) < 1090: fill(w, q, P(math.cos(b), math.sin(b), 0), Z, (math.tau * R / k * 0.95, 15, 90), W.BLUE if r == 4 or (2 * n + 3 * r) % 17 == 0 else SOLDIER if r in (0, 8) else ENGINE, PE, 446, 1130)
    for n in range(34): b = math.tau * n / 34; fill(w, P(math.cos(b) * 446, math.sin(b) * 446, -452), W.unit(P(math.cos(b) * 0.3, math.sin(b) * 0.3, -1)), P(math.cos(b), math.sin(b), 0), (78, 24, 84), W.BLUE if n % 4 == 0 else ENGINE, PE, 446, 1130)
    [ball(P(math.cos(b) * 446, math.sin(b) * 446, -486), P(15, 15, 13), SOLDIER, PE, 14, 13) for b in [math.tau * (n + 0.5) / 17 for n in range(17)]]
    [fill(w, P(math.cos(b) * R, 500 + 62 * m, -250 + math.sin(b) * R), P(math.cos(b), 0.2 * (m - 2), math.sin(b)), UP, (math.tau * R / 11 * 0.9, 17, 59), W.BLUE if (n + m) % 5 == 0 else SOLDIER if m == 4 else ENGINE, "and there was all smoke and it was white", 446, 1130) for (m, R) in enumerate((108, 96, 92, 98, 128)) for n in range(11) for b in [math.tau * n / 11]]
    for i in range(9): t = i / 8; ball(P(24 * math.sin(i * 2), 850 - 24 * i * 0.2 + 60 * math.sin(t * 2.4), -230 + 120 * i * 0.9), P(74 + 9 * i, 56 + 5 * i, 72 + 6 * i), W.BLUE if i % 3 == 0 else BEAR if i % 3 == 1 else SOLDIER, "and there was all smoke and it was white", 50, 10, None, lambda q: True) if 60 + 120 * i < 800 else None
    c = P(0, 566, -470); [fill(w, c + P(math.cos(b) * 70, math.sin(b) * 70, 30), P(math.cos(b), math.sin(b), 0), Z, (44, 15, 80), W.BLUE if n % 3 == 0 else SOLDIER, PE, 446, 1130) for n in range(9) for b in [math.tau * n / 9]]; disc(c, -Z, 52, BEAR, PE, 30, 13)
    for i in range(11): x = (i - 5) * 92; [fill(w, P(x, -520 - 78 * m, -470 - 50 * m), W.unit(P(0, 0.5 if m else 0, -1)), X, (76, 34 if m == 0 else 21, 87 if m == 0 else 30), (SOLDIER if i % 2 else W.BLUE) if m == 0 else ENGINE, "that is the bit that pushes the snow", 446, 1130) for m in range(3) if abs(x) < 480 - 110 * m * 0.5]
    for e in (-1, 1): [fill(w, P(e * 270, -520, -510) + P(math.cos(b), math.sin(b), 0) * R, -Z, P(math.cos(b), math.sin(b), 0), (math.tau * R / k * 0.88, 46, 40), W.BLUE if R < 40 else SOLDIER, "that is the bit that pushes the snow", 446, 1130) for (R, k) in ((24, 4), (66, 10)) for n in range(k) for b in [math.tau * n / k]]
    for e in (-1, 1):
        for z in (-190, 90, 370): o = P(e * 470, -560, z); [fill(w, o + P(0, math.cos(b), math.sin(b)) * R, P(0, math.cos(b), math.sin(b)), P(0, -math.sin(b), math.cos(b)), (46, 30, math.tau * R / k * 0.88), W.BLUE if R < 60 else ENGINE, PE, 446, 1130) for (R, k) in ((40, 5), (124, 15)) for n in range(k) for b in [math.tau * n / k]]
    # and there is the platform, and that is him, and that is her, she is on a string
    for e in (-1, 1):
        for i in range(4):
            for j_ in range(17):
                q = P(e * (600 + 92 * i), FY + 110, -700 + 92 * j_)
                if np.linalg.norm(q) < 1105: fill(w, q, UP, X, (87, 50 if i == 0 else 15, 87), W.BLUE if i == 0 and j_ % 2 else SOLDIER if (i + j_) % 2 else BEAR, "he got off to stretch his legs", 446, 1130)
    c = P(-190, FY + 14, -790); c = P(-170, FY + 14, -720); f = W.unit(P(0.7, 0, -0.5)); PS = "he had got twenty dollars and he bought her"; man(w, c, UP, f, SOLDIER, 1.75, ((0.9, 1.3), (0.3, 0.5)), 0.15, part=PS); h = c + UP * 343; hd(h, 50, f, W.BLUE, SOLDIER, PS, False); disc(h + UP * 40, UP, 90, SOLDIER, PS, 34, 17); [fill(w, h + UP * (62 + 30 * m) + (P(math.cos(b), 0, math.sin(b))) * (44 - 14 * m), W.unit(P(math.cos(b), 0.4 + m, math.sin(b))), UP, (40, 14, 36), W.BLUE if m == 0 else SOLDIER, PS, 446, 1130) for m in range(2) for b in [math.tau * n / 7 for n in range(7)]]
    b0 = P(150, FY + 96, -740); fb = W.unit(P(-0.55, 0, -0.8)); sb = P(-fb[2], 0, fb[0]); PB = "she was only a baby and she was called after his town"
    ball(b0, P(88, 96, 88), BEAR, PB, 36, 14); ball(b0 + UP * 140 + fb * 20, P(74, 68, 72), BEAR, PB, 32, 14); [fill(w, b0 + UP * (134 - 4 * m) + fb * (92 + 26 * m), fb, UP, (46 - 12 * m, 26, 38 - 8 * m), W.BLUE if m == 0 else SOLDIER, PB, 446, 1130) for m in range(2)]; [ball(b0 + UP * 158 + fb * 84 + sb * e * 32, P(14, 15, 13), SOLDIER, PB, 13, 12) for e in (-1, 1)]; [disc(b0 + UP * 206 + fb * 14 + sb * e * 52, fb, 26, BEAR, PB, 24, 15) for e in (-1, 1)]; [tube(w, [b0 + sb * e * 70 + UP * 40, b0 + sb * e * 108 + UP * 6 + fb * 50, b0 + sb * e * 96 + fb * 96 + UP * 10], [30, 28, 24], BEAR, PB, 7, 34, lambda t, k: W.BLUE if t > 0.8 else BEAR) for e in (-1, 1)]; [tube(w, [b0 - UP * 60 + sb * e * 50 + fb * 40, b0 - UP * 72 + sb * e * 62 + fb * 130], [36, 32], BEAR, PB, 8, 36, lambda t, k: W.BLUE if t > 0.8 else BEAR) for e in (-1, 1)]
    p0 = c + UP * 190 + f * 130; p1 = b0 + UP * 92 - fb * 0; [fill(w, p0 * (1 - t) + p1 * t - UP * 46 * math.sin(math.pi * t), W.unit(P(0, 0.4, -1)), W.unit(p1 - p0 - UP * 144 * math.cos(math.pi * t)), (13, 13, 26), W.BLUE if i % 2 else ENGINE, PS, 446, 1130) for i in range(8) for t in [(i + 0.5) / 8]]
    # that is the man with the bench, he has got twenty dollars now, and those are the horses, and that is the little boy, he is for later
    c = P(690, FY + 180, -420); f = W.unit(P(-0.6, 0, -0.7)); s_ = P(-f[2], 0, f[0]); [fill(w, c + s_ * (i - 1.5) * 76 + UP * (0 if g == 0 else 40 + 62 * g) - f * (0 if g == 0 else 74), UP if g == 0 else f, s_, (100 if g == 0 else 46, 21, 71), W.BLUE if (i + g) % 3 == 0 else ENGINE, "he was sat on a bench and he was selling her", 446, 1130) for i in range(4) for g in range(3)]; sit(w, c + UP * 24 - s_ * 40, f, ENGINE, 1.55, ((1.0, 1.4), (0.9, 2.6)), "he was sat on a bench and he was selling her"); hd(c + UP * 214 - s_ * 40, 44, f, W.BLUE, BEAR, "he was sat on a bench and he was selling her", False)
    for (i, (x, z)) in enumerate(((-690, -330), (-740, -60), (-700, 230))): beast(w, P(x, FY + 126, z), UP, W.unit(P(0.7, 0, -0.6)), (BEAR, ENGINE, BEAR)[i], 1.35, legs=88, neck=(50, 92), ears=26, nose=52, tail=((-30, 40), (-20, 90)), part="and he had to look after all of the horses")
    c = P(690, FY + 128, -90); f = W.unit(P(-0.5, 0, -0.8)); man(w, c, UP, f, SOLDIER, 1.15, ((0.9, 1.5), (0.3, 0.5)), 0.1, part="there was a little boy and he gave her some milk"); hd(c + UP * 226, 42, f, W.BLUE, BEAR, "there was a little boy and he gave her some milk", True); q = c + f * 100 + UP * 160; ball(q, P(30, 34, 28), BEAR, "there was a little boy and he gave her some milk", 20, 12); ball(q + UP * 48, P(26, 24, 24), W.BLUE, "there was a little boy and he gave her some milk", 18, 12)
    for j_ in range(20): z = -830 + 88 * j_; [fill(w, P((i - 5.5) * 92, FY - 14, z), UP, X, (62, 17, 88), W.BLUE if (i + j_) % 9 == 0 else BEAR if j_ % 2 else ENGINE, "it was a long long way from the sea", 446, 1130) for i in range(12) if np.linalg.norm(P((i - 5.5) * 92, FY, z)) < 1105]
    for e in (-1, 1): [fill(w, P(e * 400, FY + 30, -760 + 80 * j_), UP, Z, (34, 40, 76), W.BLUE if j_ % 3 == 0 else SOLDIER, "it was a long long way from the sea", 446, 1130) for j_ in range(19) if np.linalg.norm(P(e * 400, FY + 30, -760 + 80 * j_)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she was only a baby and she was called after his town", "he had got twenty dollars and he bought her", "there was a little boy and he gave her some milk", "he was sat on a bench and he was selling her")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "engine": eye([-250, 300, -1950], [0, -40, 0], 70),
    "bear": eye([60, -350, -1800], [0, -610, -700], 40),
    "side": eye([1300, 350, -1200], [100, -160, 0], 60),
}
PARTS = {"nucleus": "Campfires", "membrane": "Signals", "cytoplasm": ("Snowflake", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Shoebill", "Time", 4), ("Waterscorpion", "Space", 4), ("Caddis", "Mass", 4), ("Betta", "Charge", 4), ("Aix", "Charge", 4))]
HIVES = []
