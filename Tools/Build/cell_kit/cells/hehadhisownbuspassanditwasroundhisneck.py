"""It is the number four. He is getting on. Hold tight.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadhisownbuspassanditwasroundhisneck"
SEED = 3961
NAME = "He Went on the Bus and He Got Them All Out of the Pub"
DESCRIPTION = "It is a bus and there is a very big dog on it. And he was a sailor, he was on a Norwegian ship, and there was a war on. And he had a tin hat, and he stood on the front by the gun. And he knew what time they had to be back. And so he went to the bus stop, by himself, and he got on, and he went upstairs, and he had got a bus pass on his collar. And he got off at the pub. And he went in, and he found them all, and he made them come home. And if they were having a fight he stood up, and he put his paws on their shoulders, and he was bigger than they were. And he pulled one out of the sea. And when he died there were eight hundred children, they shut the schools. And there is a statue in Montrose, and he is looking at Norway."
SUBJECT = "Bamse the St Bernard, Norwegian minesweeper Thorodd, Montrose and Dundee, bus pass round his neck, Second World War mascot"
ORIGIN = {
    "maker": "a dog, he has paid, look, it is on his collar",
    "today": "upstairs, please, he likes the front",
    "needs": "a sausage, the lady in the pub gives him one",
}
HAT, DOG, BUS = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # it is a bus and it has got an upstairs, and there is not a roof on it, and the core is inside, it is the seat he likes
    FY = -790; PB = "he got on the bus by himself and he went upstairs"; hx, hz = 780, 470
    for m in range(9):
        y = -590 + 86 * m
        for (n_, s_, H, L) in ((-Z, X, hz, hx), (Z, X, hz, hx), (X, Z, hx, hz), (-X, Z, hx, hz)):
            k = round(2 * L / 92)
            for i in range(k):
                a_ = -L + (i + 0.5) * 2 * L / k; q = n_ * H + s_ * a_ + UP * y
                win = m in (2, 3, 4) and i % 3 != 0; front = n_[2] < 0 and math.hypot(a_, y) < 372
                if win or front or np.linalg.norm(q) < 470 or np.linalg.norm(q) > 1100: continue
                fill(w, q, n_, UP, (2 * L / k * 0.95, 11, 80), W.BLUE if m == 5 or (i * 2 + m * 3) % 19 == 0 else HAT if m == 1 and i % 4 == 2 else BUS, PB, 446, 1130)
    for i in range(17):
        for j_ in range(10):
            q = P((i - 8) * 92, 200, (j_ - 4.5) * 94)
            if np.linalg.norm(q) < 480 or (abs(q[0]) < 390 and abs(q[2]) < 390): continue
            fill(w, q, UP, X, (89, 11, 87), W.BLUE if (i + j_) % 5 == 0 else BUS if j_ % 3 else HAT, PB, 446, 1130)
    for (x, e) in ((-520, -1), (520, -1), (-520, 1), (520, 1)):
        o = P(x, FY + 118, e * 500); [fill(w, o + P(math.cos(b), math.sin(b), 0) * R, P(math.cos(b), math.sin(b), 0), P(-math.sin(b), math.cos(b), 0), (62, 34, math.tau * R / k * 0.88), W.BLUE if R < 70 else HAT, "it is the number four and it goes to the pub", 446, 1130) for (R, k) in ((48, 6), (104, 13)) for n in range(k) for b in [math.tau * n / k]]
    [fill(w, P(x_, y_, -488), -Z, UP if v else X, (17, 17, L), W.BLUE, "it is the number four and it goes to the pub", 446, 1130) for (x_, y_, v, L) in ((-560, 60 - 60, 1, 50), (-532, 30 - 60, 0, 62), (-510, 40 - 60, 1, 96))]
    # there he is, he is upstairs at the front, and he has got his tin hat on
    PD = "he had a tin hat and a bus pass on his collar"; c = P(-420, 212, -200); f = W.unit(P(-0.45, 0, -1)); s_ = P(-f[2], 0, f[0])
    prof = [(20, 205), (90, 222), (160, 220), (230, 204), (300, 180), (365, 150), (425, 126)]
    for r, (y, R) in enumerate(prof): k = round(math.tau * R / 66); [fill(w, q, W.unit(P(math.cos(a), 0.1 * (r - 2), math.sin(a))), UP, (math.tau * R / k * 0.92, 13, 65), W.BLUE if (math.cos(a) * f[0] + math.sin(a) * f[2]) > 0.86 and r > 0 else HAT if r == 5 else DOG, PD, 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] for q in [c + P(math.cos(a) * R, y, math.sin(a) * R)] if 474 < np.linalg.norm(q) < 1095]
    h = c + UP * 520 + f * 40; ball(h, P(140, 132, 140), DOG, PD, 48, 14, lambda q: W.BLUE if abs(q[0] * s_[0] + q[2] * s_[2]) < 0.24 and (q[0] * f[0] + q[2] * f[2]) > 0 else DOG); [fill(w, h + f * (138 + 40 * m) + s_ * j_ * 48 - UP * (42 + 6 * m), W.unit(UP + f * 0.2), f, (44, 58 - 8 * m, 38), W.BLUE if m == 0 else DOG, PD, 446, 1130) for m in range(2) for j_ in (-1, 0, 1)]; ball(h + f * 216 - UP * 26, P(30, 24, 26), HAT, PD, 20, 12); [ball(h + f * 116 + s_ * e * 62 + UP * 30, P(22, 24, 20), HAT, PD, 18, 12) for e in (-1, 1)]; [fill(w, h + s_ * e * (138 + 12 * m) + UP * (30 - 66 * m), W.unit(s_ * e + UP * 0.2), W.unit(UP + f * 0.2), (76 - 16 * m, 19, 63), BUS, PD, 446, 1130) for e in (-1, 1) for m in range(2)]
    [fill(w, h + UP * (108 + 36 * m) + (P(math.cos(b), 0, math.sin(b))) * R, W.unit(P(math.cos(b), t_, math.sin(b))), P(-math.sin(b), 0, math.cos(b)), (56, 14, math.tau * R / 12 * 0.9), W.BLUE if n % 6 == 0 else HAT, PD, 446, 1130) for (m, R, t_) in ((0, 172, 3.0), (0.6, 118, 0.8), (1.7, 72, 1.5)) for n in range(12) for b in [math.tau * n / 12]]
    q = c + f * 222 + UP * 330; [fill(w, q + s_ * (i - 0.5) * 48 + UP * (j_ - 1) * 38, f, s_, (34, 15, 44), W.BLUE if j_ == 1 else BUS, PD, 446, 1130) for i in range(2) for j_ in range(3)]; [fill(w, c + f * (170 + 0 * e) + s_ * e * 92 + UP * (30 + 52 * m), f, UP, (74, 46, 49), DOG if m else W.BLUE, PD, 446, 1130) for e in (-1, 1) for m in range(3)]
    # and those are the sailors, they have got to come home now
    for i in range(7):
        x = -60 + 118 * i; z = -330 + 100 * (i % 3) - (60 if i > 3 else 0); c = P(x, 214, z)
        if np.linalg.norm(c) < 520 or np.linalg.norm(c + UP * 230) > 1080: c = P(x, 214, (-1) ** i * 400)
        if np.linalg.norm(c + UP * 200) > 1090: continue
        man(w, c, W.unit(UP + X * 0.16 * math.sin(i * 2)), W.unit(P(-1, 0, -0.5)), HAT, 1.35, ((0.8, 2.7 - 0.3 * (i % 3)), (0.6, 0.8)), 0.2, part="he went in and he got them all out"); q = c + W.unit(UP + X * 0.16 * math.sin(i * 2)) * 264; hd(q, 42, W.unit(P(-1, 0, -0.5)), W.BLUE, BUS, "he went in and he got them all out", False); [fill(w, q + UP * (42 + 16 * m), UP, X, (80 - 20 * m, 17, 80 - 20 * m), HAT if m == 0 else W.BLUE, "he went in and he got them all out", 446, 1130) for m in range(2)]
    # that is the pub, it is shut now, and that is the lady
    c = P(-330, FY, -780); c = P(-250, FY + 14, -700); f = W.unit(P(0.6, 0, -0.6)); man(w, c, UP, f, DOG, 1.45, ((0.9, 2.9), (0.4, 0.6)), 0.1, part="she waved, she had given him a sausage"); hd(c + UP * 284, 46, f, W.BLUE, BUS, "she waved, she had given him a sausage", True); [fill(w, c + UP * (26 + 44 * m) + P(math.cos(b), 0, math.sin(b)) * (108 - 17 * m), W.unit(P(math.cos(b), 0.35, math.sin(b))), UP, (math.tau * (108 - 17 * m) / 10 * 0.88, 13, 41), W.BLUE if (n + m) % 5 == 0 else DOG, "she waved, she had given him a sausage", 446, 1130) for m in range(4) for n in range(10) for b in [math.tau * n / 10]]
    c = P(330, FY + 6, -720); rod(c, c + UP * 380, 30, HAT, "that is the bus stop, he knew which one it was", 54, 4); [fill(w, c + UP * (430 + 62 * (j_ - 0.5)) + X * (i - 1) * 62, -Z, X, (57, 17, 57), W.BLUE if i == 1 else DOG, "that is the bus stop, he knew which one it was", 446, 1130) for i in range(3) for j_ in range(2)]
    c = P(90, FY + 90, -770); [fill(w, c + (P(math.cos(b) * R, 0, math.sin(b) * R)) + UP * (y - 80), P(math.cos(b), 0, math.sin(b)), UP, (math.tau * R / 10 * 0.88, 15, 50), W.BLUE if m in (1, 3) else DOG, "and that is a barrel, it is empty now", 446, 1130) for (m, (y, R)) in enumerate(((10, 60), (62, 76), (114, 78), (166, 62))) for n in range(10) for b in [math.tau * n / 10]]
    for r in range(11): R = 50 + 88 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (82, 11, math.tau * R / k * 0.9), W.BLUE if abs(q[2] + 640) < 40 and (n % 2) else HAT if q[2] > -560 and (n + r) % 2 else DOG if (n + r) % 2 else HAT, "it was raining and he did not mind, he had got his coat", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY, math.sin(a) * R)] if np.linalg.norm(q) < 1108]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had a tin hat and a bus pass on his collar", "he went in and he got them all out", "she waved, she had given him a sausage", "that is the bus stop, he knew which one it was")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bus": eye([-350, 450, -1950], [0, -40, 0], 72),
    "him": eye([-1000, 750, -1500], [-400, 480, -200], 46),
    "stop": eye([250, -250, -1900], [20, -620, -700], 42),
}
PARTS = {"nucleus": "Microscope", "membrane": "Bunting", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SpinyLobster", "Mass", 4), ("Chiton", "Time", 4), ("Solaster", "Space", 4), ("EagleRay", "Charge", 2), ("Chelmon", "Space", 4))]
HIVES = []
