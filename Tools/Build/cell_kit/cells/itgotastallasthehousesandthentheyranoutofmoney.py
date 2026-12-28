"""It is a tower, and it was going to be the biggest there was, and it stopped.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itgotastallasthehousesandthentheyranoutofmoney"
SEED = 3744
NAME = "He Wanted a Bigger One and Now There Is a Football Pitch"
DESCRIPTION = "They had got one in Paris, and he had been up it, and he did not see why they should have one and we should not. And he had got a lot of railways, and he wanted people to have somewhere to go on them. And he said to everybody, send me a drawing. And there were sixty eight of them. And there was one like a screw, and one with a train that went up it in a spiral, and there was one like a wedding cake, and there was one where you could live at the top and only eat vegetables. And he picked the one that was most like Paris, only it was a bit taller. And it had got to have a theatre in it, and a Turkish bath. And they dug the holes, and they put in the legs. And it got up as far as the first floor. And it leaned. And there was not any more money, and there was a wet summer. And people came on the railway and looked at it. And they said, is that it. And they had a nice time in the park, and there was a boating lake. And he was poorly, and he went. And they called it his folly. And one day they blew it up, and it was only feet. And years after somebody was making a football pitch, and the digger hit something, and it was one of its toes. And everybody in the whole country has looked at the grass there, and hardly any of them know."
SUBJECT = "Watkin's Tower at Wembley, Sir Edward Watkin's attempt to beat the Eiffel Tower, abandoned at its first stage in 1894 and later the site of the stadium."
ORIGIN = {
    "maker": "a man with a lot of railways, who had been up the one in Paris",
    "today": "as far as the first floor",
    "needs": "the rest of it, there is not any money",
}
IRON, PARK, PAPER = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # it got up as far as the first floor, and then it stopped
    TP = 330
    def leg(sx, sz):
        def at(t): R = 720 - 270 * t ** 0.72; return P(sx * R * 0.72, -700 + 1000 * t, sz * R * 0.72)
        hw = lambda t: 84 - 34 * t
        for m in range(9):
            t0, t1 = m / 9, (m + 1) / 9; A, B = at(t0), at(t1); u = W.unit(B - A)
            for ex in (-1, 1):
                for ez in (-1, 1): p0 = A + P(ex, 0, ez) * hw(t0); p1 = B + P(ex, 0, ez) * hw(t1); fill(w, (p0 + p1) / 2, P(ex, 0, ez), W.unit(p1 - p0), (27, 24, np.linalg.norm(p1 - p0) * 0.93), W.BLUE if m % 4 == 1 else IRON, "it got as far as the first floor", 446, 1130)
            for ax in range(4):
                e1, e2 = ((P(-1, 0, 1), P(1, 0, 1)), (P(1, 0, 1), P(1, 0, -1)), (P(1, 0, -1), P(-1, 0, -1)), (P(-1, 0, -1), P(-1, 0, 1)))[ax]
                if m % 2: e1, e2 = e2, e1
                p0 = A + e1 * hw(t0) * 0.86; p1 = B + e2 * hw(t1) * 0.86; fill(w, (p0 + p1) / 2, e1 + e2, W.unit(p1 - p0), (15, 12, np.linalg.norm(p1 - p0) * 0.8), IRON, "it got as far as the first floor", 446, 1130)
    for sx in (-1, 1):
        for sz in (-1, 1): leg(sx, sz)
    for r in range(3):
        for e in range(4):
            d = (X, Z, -X, -Z)[e]; t = np.cross(UP, d); hw = 440 - 52 * r
            for n in range(12): x = -hw + 2 * hw * (n + 0.5) / 12; q = d * hw + t * x + UP * (TP + 16); (fill(w, q, UP, t, (48, 18, 2 * hw / 12 * 0.92), W.BLUE if (n + r) % 4 == 0 else IRON if r % 2 == 0 else PAPER, "and there it stopped", 446, 1130) if abs(x) < hw - 26 * 0 else None)
    for e in range(4):
        d = (X, Z, -X, -Z)[e]; t = np.cross(UP, d); [fill(w, d * 462 + t * (-430 + 78 * n) + UP * (TP + 74), d, UP, (12, 12, 84), W.BLUE if n % 3 else IRON, "and there it stopped", 446, 1130) for n in range(12)]
        # an arch between each two of the legs
        for n in range(13): z = math.pi * (n + 0.5) / 13; q = d * 430 + t * -360 * math.cos(z) + UP * (-90 + 330 * math.sin(z)); q2 = d * 430 + t * -360 * math.cos(z + 0.1) + UP * (-90 + 330 * math.sin(z + 0.1)); fill(w, q, d, W.unit(q2 - q), (30, 18, 84), PAPER if n % 2 else IRON, "it got as far as the first floor", 446, 1130)
    # there were some bits sticking up, and a crane, and nobody in it
    for n, (x, z, H) in enumerate(((-330, -330, 210), (330, -330, 90), (330, 330, 290), (-330, 330, 150))): tube(w, [P(x, TP + 40, z), P(x * 0.97, TP + 40 + H, z * 0.97)], [17, 14], IRON, "and there was not any more money", 5, 40, lambda t, k: W.BLUE if k % 3 == 2 else IRON); rod(P(x, TP + 40 + H * 0.5, z), P(x * 0.72, TP + 70 + H, z * 0.8), 13, PARK, "and there was not any more money", 40)
    A = P(200, TP + 60, 200); rod(A, A + UP * 300, 26, PARK, "and there was not any more money", 48); rod(A + UP * 290 + X * 130, A + UP * 330 - X * 330 - Z * 180, 22, PARK, "and there was not any more money", 48); B = A + UP * 330 - X * 320 - Z * 175; rod(B, B - UP * 170, 6, W.BLUE, "and there was not any more money", 40); fill(w, B - UP * 190, UP, X, (40, 24, 40), PAPER, "and there was not any more money", 446, 1130)
    # sixty eight drawings, and there was one like a screw, and one with a train that went up it
    for i in range(9):
        a = math.radians(-172 + 164 * i / 8); o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); c = o * (900 - 20 * (i % 2)) + UP * (150 + 260 * (i % 2) - 40 * abs(i - 4)); nn = o; 
        if abs(o[0]) < 0.36: continue
        for x in range(-2, 3): [fill(w, c + t * 38 * x + UP * 38 * y, nn, UP, (35, 9, 35), W.BLUE, "he said send me a drawing", 446, 1130) for y in range(-3, 4)]
        for m in range(9):
            y = -98 + 24 * m; wd = (70 - 7 * m, 26 + 18 * (m % 2), 64 - 14 * (m // 2), 84 * abs(math.cos(m * 0.5)) + 12, 60 * (1 - m / 9) ** 2 + 8)[i % 5]; fill(w, c + UP * y + nn * 13, nn, t, (19, 10, max(14, wd)), PAPER if i % 2 else IRON, "he said send me a drawing", 446, 1130)
    # they had a nice time in the park, and there was a boating lake
    for r in range(6):
        R = 430 + 104 * r; k = round(math.tau * R / 112)
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; q = P(math.cos(a) * R, -735, math.sin(a) * R); lake = (q[0] / 420) ** 2 + ((q[2] + 620) / 250) ** 2 < 1
            if np.linalg.norm(q) < 1115: fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (97, 11, 104), W.BLUE if lake else PARK if (n + r) % 6 else PAPER, "there was a boating lake" if lake else "they had a nice time in the park", 446, 1130)
    for n, (x, z, h_) in enumerate(((-130, -690, 0.6), (150, -590, 2.7))):
        c = P(x, -706, z); f = P(math.cos(h_), 0, math.sin(h_)); s_ = np.cross(UP, f); [fill(w, c + f * (-90 + 36 * i) + s_ * e * 40 * math.sin(math.pi * (0.12 + 0.76 * i / 5)) + UP * 14, W.unit(s_ * e - UP * 0.3), f, (34, 11, 34), IRON if n else PAPER, "there was a boating lake", 446, 1130) for i in range(6) for e in (-1, 1)]; sit(w, c + UP * 8 - f * 20, f, PARK, 1.0, ((1.2, 1.0), (1.2, 1.2)), "there was a boating lake"); hd(c + UP * 132 - f * 20, 38, f, W.BLUE, IRON, "there was a boating lake"); [rod(c + UP * 50 + s_ * 34 * e, c + UP * 14 + s_ * 170 * e, 8, W.BLUE, "there was a boating lake", 36) for e in (-1, 1)]
    # and they looked at it, and they said, is that it
    for n, (x, z) in enumerate(((-560, -560), (-440, -650), (520, -600), (640, -480))): b = P(x, -728, z); g = W.unit(P(-x, 0, -z)); C_ = (PAPER, IRON, PARK, PAPER)[n]; man(w, b, UP, g, C_, 1.35, ((0.5, 0.6), (1.2, 2.4 if n % 2 else 0.8)), 0.0, part="they said is that it"); h = b + UP * 265; hd(h, 46, W.unit(g + UP * 0.8), W.BLUE, C_, "they said is that it"); (tube(w, [h + UP * 34, h + UP * 46, h + UP * 120], [70, 40, 42], IRON if C_ is not IRON else PAPER, "they said is that it", 8, 34) if n % 2 == 0 else disc(h + UP * 40, W.unit(UP - g * 0.3), 76, PARK if C_ is not PARK else PAPER, "they said is that it", 28, 11))
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and there it stopped", "they said is that it", "there was a boating lake", "he said send me a drawing")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tower": eye([500, -100, -1900], [0, -80, 0], 62),
    "lake": eye([-150, -250, -1650], [0, -640, -560], 54),
    "drawings": eye([-60, 260, -1700], [-600, 260, -500], 50),
}
PARTS = {"nucleus": "Paddlesteamer", "membrane": "Kites", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GiantPad", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Calopteryx", "Charge", 4), ("Matamata", "Time", 4), ("Symphysodon", "Space", 4), ("TreeFrog", "Mass", 4), ("Mayfly", "Charge", 5))]
HIVES = []
