"""He has been measured for his ceiling.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hedidnotfitandhesprayedthecardinals"
SEED = 3815
NAME = "He Knelt Down Three Times and Then He Did the Cardinals"
DESCRIPTION = "It is an elephant and he is in the Pope's garden. He was called Hanno. It was in 1514, and the King of Portugal sent him for a present, and he was white, and he had come on a boat from India. And he had to walk the last bit to Rome, and there were so many people looking that they broke a wall and a roof fell in. And he had a silver castle on his back. And he stopped in front of the Pope, and he went down on his knees, three times. And everybody said ah. And then there was a bucket, and he put his trunk in it, and he did all the cardinals, and then he did the Pope, and then he did the people. The Pope laughed until he had to hold on to something. He used to go and play with him. He had a house next to the church. And two years later he had a bad tummy, and they gave him some medicine, and it had gold in it, because that was what you gave to somebody important. And the Pope sat with him. He wrote what it says on the grave himself. He was only seven."
SUBJECT = "hanno, the white elephant of pope leo x, given by king manuel of portugal"
ORIGIN = {
    "maker": "a king who wanted to be polite",
    "today": "he has found the bucket",
    "needs": "another bucket, and has the Pope got a towel",
}
BEASTS, CLOTH, ROME = W.TEAMS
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
    # he is an elephant and he is white, and the core is his heart
    def hide(t, k): return W.BLUE if (k * 3 + int(t * 26)) % 6 == 0 else BEASTS
    for m in range(14):
        ph = math.pi * (m + 0.5) / 14; k = max(6, round(36 * math.sin(ph)))
        for n in range(k):
            a = math.tau * (n + 0.5 * (m % 2)) / k; o = P(math.cos(ph), math.sin(a) * math.sin(ph), math.cos(a) * math.sin(ph)); q = P(o[0] * 680, o[1] * 560 + 10, o[2] * 540 + 40)
            if (o[2] < -0.5 and abs(o[0]) < 0.72 and abs(o[1]) < 0.72) or np.linalg.norm(q) < 460: continue
            fill(w, q, W.unit(P(o[0] * 0.8, o[1], o[2])), W.unit(P(0, math.cos(a), -math.sin(a))), (math.pi * 680 / 14 * 0.9, 8, math.tau * 550 * math.sin(ph) / k * 0.92), hide(m / 14, n), "he was white and he had come on a boat", 446, 1130)
    for x, z in ((-400, -250), (-360, 260), (400, -230), (370, 280)): tube(w, [P(x, -440, z), P(x * 1.04, -640, z), P(x * 1.04, -790, z)], [142, 118, 126], BEASTS, "he went down on his knees three times", 14, 58, lambda t, k: W.BLUE if t > 0.86 or k == 5 else BEASTS, th=10)
    hc = P(-770, 330, -190); ball(hc, P(210, 230, 200), BEASTS, "he was called Hanno", 62, 10, lambda q: W.BLUE if (q[0] * 7 + q[1] * 10) % 5 < 0.6 else BEASTS, lambda q: np.linalg.norm(hc + q * 210) < 1085)
    for e, c, nn in ((-1, P(-640, 330, -410), P(-0.25, 0.1, -1)), (1, P(-560, 420, 120), P(0.1, 0.4, 1))): nn = W.unit(nn); uu = W.unit(UP - nn * nn[1]); s2 = np.cross(nn, uu); [fill(w, c + s2 * R * math.cos(v) + uu * R * 1.25 * math.sin(v), W.unit(nn + 0.25 * (s2 * math.cos(v) + uu * math.sin(v))), W.unit(-s2 * math.sin(v) + uu * math.cos(v)), (62, 11, math.tau * R / kk * 0.92), CLOTH if R > 140 else hide(0.2, i), "he was called Hanno", 446, 1130) for R in (32, 96, 160) for kk in [max(5, round(math.tau * R / 62))] for i, v in enumerate(np.linspace(0, math.tau, kk, endpoint=False))]
    ball(hc + P(-120, 50, -170), P(19, 24, 14), CLOTH, "he was called Hanno", 15, 10); tube(w, [hc + P(-70, -120, -140), hc + P(-150, -230, -230), hc + P(-130, -270, -330)], [28, 24, 11], W.BLUE, "he was called Hanno", 8, 36)
    # there was a bucket and he put his trunk in it, and he did all the cardinals
    tr = [hc + P(-130, -60, -110), hc + P(-150, -280, -230), hc + P(-80, -500, -330), hc + P(60, -640, -400), hc + P(210, -560, -440), hc + P(260, -430, -450)]; tube(w, tr, [100, 84, 66, 54, 46, 42], BEASTS, "he put his trunk in the bucket", 11, 46, lambda t, k: W.BLUE if int(t * 26) % 3 == 0 else BEASTS, th=10)
    tip = tr[-1]
    for i in range(110):
        u = ((i * 0.618) % 1); a = i * 2.39996; q = tip + P(80 + 700 * u, 130 + 420 * u - 830 * u * u, -60 - 60 * u) + P(0, math.cos(a), math.sin(a)) * (12 + 95 * u) * ((i * 0.7549) % 1) ** 0.5
        if 450 < np.linalg.norm(q) < 1080: fill(w, q, W.unit(P(math.cos(a), math.sin(a), -0.6)), W.unit(P(1, 0.6 - 2 * u, 0)), (17, 13, 38), W.BLUE if i % 3 else ROME, "and he did all the cardinals", 446, 1130)
    for m in range(4): [fill(w, P(-560, -770 + 48 * m, -560) + P(math.cos(v), 0, math.sin(v)) * (62 + 7 * m), W.unit(P(math.cos(v), 0, math.sin(v))), UP, (45, 13, 36), W.BLUE if m == 2 else ROME, "he put his trunk in the bucket", 446, 1130) for v in np.linspace(0, math.tau, 11, endpoint=False)]
    def cardinal(b, g, k, arms, C_): s_ = np.cross(UP, g); [[fill(w, b + UP * (28 + 48 * m) * k + P(math.cos(v), 0, math.sin(v)) * R * k, W.unit(P(math.cos(v), 0.2, math.sin(v))), UP, (math.tau * R * k / 9 * 0.88, 11, 45 * k), W.BLUE if m == 0 or i == 2 else C_, "and he did all the cardinals", 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 9, endpoint=False))] for m, R in enumerate((84, 76, 70, 66, 60))]; h = b + UP * 310 * k; hd(h, 42 * k, g, W.BLUE, ROME, "and he did all the cardinals"); disc(h + UP * 32 * k, UP, 88 * k, C_, "and he did all the cardinals", 28, 10); ball(h + UP * 46 * k, P(38, 24, 38) * k, C_, "and he did all the cardinals", 18, 9); [tube(w, [b + UP * 244 * k + s_ * 60 * e * k, b + UP * (244 + arms) * k + s_ * 118 * e * k + g * 20, b + UP * (244 + 2 * arms) * k + s_ * 130 * e * k + g * 60 * k], [20 * k, 17 * k, 13 * k], C_, "and he did all the cardinals", 6, 32, lambda t, q: W.BLUE if t > 0.85 else C_) for e in (-1, 1)]
    [cardinal(P(x, -790, z), W.unit(P(-0.7, 0, -0.55)), 1.0 + 0.07 * (i % 2), a_, CLOTH) for i, (x, z, a_) in enumerate(((-40, -600, 50), (160, -520, 20), (310, -640, 62), (60, -740, 34)))]
    # and the Pope laughed until he had to hold on to something
    b = P(600, -760, -380); g = W.unit(P(-0.7, 0, -0.7)); cardinal(b, g, 1.5, -30, W.BLUE); h = b + UP * 465; [[fill(w, h + UP * (52 + 36 * m) + P(math.cos(v), 0, math.sin(v)) * R, W.unit(P(math.cos(v), 0.4, math.sin(v))), UP, (34, 13, math.tau * R / 9 * 0.86), CLOTH if m % 2 == 0 else ROME, "the Pope laughed until he had to hold on to something", 446, 1130) for v in np.linspace(0, math.tau, 9, endpoint=False)] for m, R in enumerate((62, 66, 62, 52, 36))]; [fill(w, b + P(66 * i, -16, 66 * j_), UP, X, (62, 18, 62), CLOTH, "the Pope laughed until he had to hold on to something", 446, 1130) for i in (-1, 0, 1) for j_ in (-1, 0, 1)]
    # he had a silver castle on his back
    for x in range(-3, 4):
        for z in (-1, 1): [fill(w, P(74 * x + 60, 640 + 72 * m, 60 + 190 * z), Z * z, UP, (68, 14, 68), W.BLUE if (x + m) % 2 else ROME, "he had a silver castle on his back", 446, 1130) for m in range(3 if x % 2 == 0 else 2)]
    for z in range(-2, 3): [fill(w, P(60 + 262 * e, 640 + 72 * m, 60 + 76 * z), X * e, UP, (68, 14, 70), W.BLUE if (z + m) % 2 else ROME, "he had a silver castle on his back", 446, 1130) for e in (-1, 1) for m in range(3 if z % 2 == 0 else 2)]
    for i in range(9): v = math.pi * (i / 8 - 0.5); [fill(w, P(60 + 90 * x, 40 + 600 * math.cos(v), 40 + 590 * math.sin(v)), W.unit(P(0, math.cos(v), math.sin(v))), X, (84, 13, 196 * 0.92), CLOTH if (x + i) % 2 else W.BLUE, "he had a silver castle on his back", 446, 1130) for x in (-2, -1, 0, 1, 2) if 40 + 600 * math.cos(v) > 330]
    # and Rome is looking out of the windows
    for n in range(24):
        a = math.radians(8 + 164 * n / 23); o = P(math.cos(a), 0, math.sin(a)); L = math.radians(164 / 23) * 930; [fill(w, o * 930 + UP * (-680 + 108 * m), -o, UP, (100, 10, L * 0.9), W.BLUE if m % 2 and n % 3 == 1 else ROME, "a wall broke because there were so many people looking", 446, 1130) for m in range(3 + (n * 7) % 5) if np.linalg.norm(o * 930 + UP * (-680 + 108 * m)) < 1120 and np.linalg.norm(o * 930 + UP * (-680 + 108 * m)) > 0]
    for r in range(6): R = 300 + 122 * r; k = round(math.tau * R / 122); [fill(w, P(math.cos(a) * R, -835, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (114, 10, math.tau * R / k * 0.92), W.BLUE if (n + r) % 6 == 0 else ROME if (n // 2 + r) % 2 else CLOTH, "a wall broke because there were so many people looking", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 835) < 1105]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he put his trunk in the bucket", "and he did all the cardinals", "the Pope laughed until he had to hold on to something", "he had a silver castle on his back")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bucket": eye([-450, -250, -1750], [-420, -480, -480], 50),
    "pope": eye([450, -250, -1700], [420, -520, -480], 46),
    "castle": eye([-600, 900, -1600], [-60, 420, 0], 58),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Festmasks", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PassionFlower", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Solaster", "Mass", 4), ("Chelmon", "Space", 4), ("Mola", "Time", 2), ("Physalia", "Charge", 4), ("Eunice", "Mass", 4))]
HIVES = []
