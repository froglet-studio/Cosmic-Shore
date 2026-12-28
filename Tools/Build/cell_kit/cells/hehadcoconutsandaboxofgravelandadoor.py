"""There is a man in the box and he is doing all the voices.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadcoconutsandaboxofgravelandadoor"
SEED = 3750
NAME = "It Is Raining and It Is Only Some Peas in a Tray"
DESCRIPTION = "You could not see anything, because it was the wireless. And somebody had to be coming along the road on a horse. And there was a man, and he had got half a coconut in each hand. And he did the horse coming, and he did it going over a bridge. And he had a tray with peas in, and he tipped it one way and it rained, and he tipped it the other way and the rain went out to sea. And he had a sheet of tin, and he shook it, and an old lady in Leeds put her knives away in a drawer. And there was a door, and it was only a little door, and it was in the middle of the floor and it did not go anywhere, and he opened it and he shut it and somebody had come in. And he walked in a box of gravel, and he was two people, and one of them was a lady. And when it snowed it was a bag of flour, and he squeezed it. And a fire was cellophane. And when somebody was hit it was a cabbage, and he was sorry about the cabbage. And a bird flying off was a pair of gloves. And he did it all in his socks, and he was not allowed to cough. And they said at the end who had been the duke, and who had been the maid. And they did not say who had been the sea. And a boy wrote in from Hull. And he said, I liked the sea."
SUBJECT = "Radio drama sound effects man, Foley art with coconut shells, a thunder sheet, dried peas and a gravel box."
ORIGIN = {
    "maker": "a man in his socks, who must not cough",
    "today": "somebody is coming along the road on a horse",
    "needs": "another cabbage",
}
SEA, STUDIO, STORM = W.TEAMS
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
    # it was the wireless, and he was in it
    for n in range(46):
        v = math.radians(-38 + 256 * (n + 0.5) / 46); o = P(math.cos(v), math.sin(v), 0); t = P(-math.sin(v), math.cos(v), 0)
        for r in range(3): fill(w, o * (560 + 0 * r) + P(0, 0, -150 + 104 * r), o, t, (97, 24, 52), W.BLUE if r == 0 and n % 5 == 0 else STUDIO, "it was the wireless", 446, 1130)
    for i in range(15): x = -448 + 64 * i; [fill(w, P(x, -400 - 46 * m, -150 - 6 * m), -Z, X, (43, 20, 60), STUDIO if (i + m) % 5 else W.BLUE, "it was the wireless", 446, 1130) for m in range(3)]
    for e in (-1, 0, 1): ball(P(210 * e, -446, -186), P(44, 44, 26), STORM, "it was the wireless", 21, 10, lambda q: W.BLUE if abs(q[0]) < 0.25 else STORM)
    # he had got half a coconut in each hand
    b = P(20, -690, -640); g = P(0, 0, -1); man(w, b, UP, g, SEA, 1.9, ((1.5, 1.5), (1.5, 1.5)), 0.0, part="half a coconut in each hand"); h = b + UP * 372; hd(h, 64, g, W.BLUE, STORM, "half a coconut in each hand")
    for e in (-1, 1): q = b + P(100 * e, 268, -190); ball(q, P(58, 50, 58), STORM, "half a coconut in each hand", 22, 12, None, (lambda e: lambda p: p[0] * e > -0.15)(e)); disc(q - X * 8 * e, X, 46, W.BLUE, "half a coconut in each hand", 22, 9); [fill(w, b + P(40 * e, 14, -30 - 34 * m), UP, Z, (44, 26, 31), W.BLUE if m else STORM, "he did it all in his socks", 446, 1130) for m in range(3)]
    # and there was a horse, and it was only that
    for n, a0 in enumerate((150, 118, 86, 54)): a = math.radians(a0); q = P(math.cos(a) * 800, 330 + 60 * math.sin(n * 1.9), math.sin(a) * 800); f = W.unit(P(math.sin(a), 0.1 * math.cos(n * 1.9), -math.cos(a))) * (1); beast(w, q, UP, f, SEA if n % 2 else STORM, 1.5, neck=(74, 70), ears=30, nose=50, part="somebody was coming along the road on a horse", trim=W.BLUE); [fill(w, q - f * (150 + 40 * m) + UP * (210 - 14 * m), np.cross(UP, f), f, (20 - 2 * m, 10, 38), W.BLUE, "somebody was coming along the road on a horse", 446, 1130) for m in range(5)]
    # he had a tray with peas in, and he tipped it one way and it rained
    c = P(-430, -480, -590); ti = W.unit(P(0.25, 1, -0.2)); u = W.unit(np.cross(ti, Z)); v_ = np.cross(ti, u); [fill(w, c + u * 50 * i + v_ * 50 * j_, ti, u, (47, 13, 47), STUDIO, "a tray with peas in", 446, 1130) for i in range(-2, 3) for j_ in range(-1, 2)]; [fill(w, c + u * 50 * i + v_ * 86 * e + ti * 26, v_, u, (44, 12, 47), W.BLUE, "a tray with peas in", 446, 1130) for i in range(-2, 3) for e in (-1, 1)]; [ball(c + u * (-90 + 180 * ((i * 0.618) % 1)) + v_ * (-60 + 120 * ((i * 0.7549) % 1)) + ti * 26, 13, SEA, "a tray with peas in", 12, 8) for i in range(20)]; [rod(c - UP * 20 + P(80 * e, 0, 50 * z), c - UP * 250 + P(80 * e, 0, 50 * z), 14, STUDIO, "a tray with peas in", 44) for e in (-1, 1) for z in (-1, 1)]
    for i in range(120):
        a = i * W.GOLDEN; R = 590 + 380 * ((i * 0.7549) % 1); y = 640 - 560 * ((i * 0.5698) % 1); q = P(math.cos(a) * R, y, math.sin(a) * R)
        if np.linalg.norm(q) < 1090 and q[0] < -120 and not (q[2] < -200 and abs(q[0]) < 300): fill(w, q, W.unit(P(q[0], 0, q[2])), W.unit(P(0.16, -1, 0)), (9, 8, 74), W.BLUE if i % 3 == 0 else SEA, "and it rained", 446, 1130)
    # he had a sheet of tin, and he shook it, and an old lady in Leeds put her knives away
    T_ = P(690, 80, -330); n_ = W.unit(P(-0.55, 0, -0.85)); r_ = np.cross(UP, n_)
    for i in range(-2, 3):
        for j_ in range(-5, 5): fill(w, T_ + r_ * 54 * i + UP * 54 * j_ + n_ * 34 * math.sin(j_ * 0.95 + i * 0.35), W.unit(n_ + UP * -0.5 * math.cos(j_ * 0.95 + i * 0.35)), UP, (50, 9, 50), W.BLUE if (i + j_) % 4 == 0 else STORM, "he had a sheet of tin and he shook it", 446, 1130)
    rod(T_ + UP * 280 - r_ * 150, T_ + UP * 280 + r_ * 150, 20, STUDIO, "he had a sheet of tin and he shook it", 46); [fill(w, T_ + UP * (300 + 60 * m) + r_ * (26 * (1 if m % 2 else -1) + 150) * e, n_, W.unit(UP + r_ * 0.9 * (1 if m % 2 else -1)), (24, 13, 78), STORM, "he had a sheet of tin and he shook it", 446, 1130) for m in range(5) for e in (-1, 1) if np.linalg.norm(T_ + UP * (300 + 60 * m)) < 1060]
    # there was a door, and it did not go anywhere, and he opened it and he shut it and somebody had come in
    D_ = P(430, -700, -560); dn = W.unit(P(-0.35, 0, -0.94)); dr = np.cross(UP, dn); [fill(w, D_ + dr * 92 * e + UP * (30 + 58 * m), dn, UP, (32, 40, 55), STUDIO, "a door and it did not go anywhere", 446, 1130) for e in (-1, 1) for m in range(6)]; [fill(w, D_ + dr * 46 * i + UP * 362, dn, dr, (34, 40, 44), STUDIO, "a door and it did not go anywhere", 446, 1130) for i in range(-2, 3)]; op = W.unit(dn * 0.8 + dr * 0.6); [fill(w, D_ - dr * 74 + op * (26 + 46 * i) + UP * (34 + 54 * m), np.cross(UP, op), UP, (43, 12, 51), W.BLUE if m in (1, 4) and i == 1 else STORM, "a door and it did not go anywhere", 446, 1130) for i in range(3) for m in range(6)]
    # and the rain went out to sea, and nobody said who had been the sea
    for r in range(6):
        R = 520 + 96 * r; k = round(math.radians(204) * R / 96)
        for n in range(k): a = math.radians(-12 + 204 * (n + 0.5) / k); y = -470 + 66 * math.sin(6 * a + 1.3 * r) + 10 * r; q = P(math.cos(a) * R, y, math.sin(a) * R); fill(w, q, W.unit(UP + 0.5 * math.cos(6 * a + 1.3 * r) * P(math.sin(a), 0, -math.cos(a))), P(-math.sin(a), 0, math.cos(a)), (88, 11, 89), W.BLUE if math.sin(6 * a + 1.3 * r) > 0.7 else SEA, "nobody said who had been the sea", 446, 1130) if np.linalg.norm(q) < 1110 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "half a coconut in each hand", "somebody was coming along the road on a horse", "he had a sheet of tin and he shook it", "a door and it did not go anywhere")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-80, -300, -1750], [20, -520, -640], 50),
    "horses": eye([0, 300, -1000], [-60, 330, 600], 78),
    "storm": eye([100, 50, -1650], [620, 60, -330], 52),
}
PARTS = {"nucleus": "Gramophones", "membrane": "Rainclouds", "cytoplasm": ("Note", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Flyingfish", "Charge", 5), ("Wobbegong", "Mass", 4), ("Albatross", "Space", 2), ("Fregata", "Time", 4), ("Hymenocera", "Charge", 4))]
HIVES = []
