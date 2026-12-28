"""It is a skirt and it is holding a lady up.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itiswhatyouneedandnottrousers"
SEED = 3562
NAME = "She Sat on Nine Spikes and She Was Quite Comfortable"
DESCRIPTION = "Everybody had told her to wear trousers. And she had said no, because you never know who you might meet. So she had got her long black skirt on, and it was a good thick one, and she had got a hat, and she had got an umbrella. And she was in the jungle, and she was a bit in front. And there was a path, and she thought, oh good, a short cut. And then she was not on the path, and she was in a hole. And it was fifteen feet, and it was for catching something big, and it had got spikes in the bottom of it. And they were as long as your arm nearly, and they were sharp. And there she was, and she was sitting on nine of them. And she had a think. And she was all right. And she had got all of her skirt underneath her, and it had gone up in a big bunch. And she said that if she had listened to people then she would have been done for. And they looked over the edge, and one of them said, are you dead. And she said, not very. And they got a creeper, and they pulled her up. And on the way home she hit a crocodile on the nose, and she poked a hippopotamus with the umbrella, because it was in the way."
SUBJECT = "Mary Kingsley in West Africa, 1895, Travels in West Africa: the fall into a game pit with ebony spikes and the blessing of a good thick skirt; the crocodile and the paddle, the hippopotamus and the umbrella; the Fan of Gabon."
ORIGIN = {
    "maker": "somebody who wanted to catch something big",
    "today": "they have looked over the edge and she has said not very",
    "needs": "a creeper",
}
PIT, JUNGLE, SKIRT = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for r in range(11):                                                       # and it was fifteen feet
        R = 800 + 16 * math.sin(r * 1.7); y = -720 + 116 * r; k = 46
        for j in range(k):
            a = math.tau * (j + 0.5 * (r % 2)) / k; da = abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2)))
            if da < 1.05: continue
            q = R + 34 * math.sin(j * 1.9 + r * 2.3); p = P(math.cos(a) * q, y, math.sin(a) * q)
            if np.linalg.norm(p) < 1100: fill(w, p, P(-math.cos(a), 0.2 * math.sin(j + r), -math.sin(a)), UP, (102, 12, 108), W.BLUE if (j * 3 + r * 5) % 19 == 0 else JUNGLE if r > 8 or (j * 5 + r) % 17 == 0 else PIT, "she was in a hole and it was fifteen feet", 446, 1130)
    for i in range(34): a = math.tau * i / 34; R = 760; L_ = 2 + (i * 3) % 5; [fill(w, P(math.cos(a) * (R - 26 * m), 640 - 66 * m + 20 * math.sin(i), math.sin(a) * (R - 26 * m)), P(-math.cos(a), 0.5, -math.sin(a)), P(-math.cos(a) * 0.4, -1, -math.sin(a) * 0.4), (58 - 7 * m, 12, 64), W.BLUE if (m + i) % 5 == 0 else JUNGLE, "she was in the jungle", 446, 1130) for m in range(L_) if np.linalg.norm(P(math.cos(a) * R, 640 - 66 * m, math.sin(a) * R)) < 1110]
    for n in range(9):                                                        # and she was sitting on nine of them
        a = math.tau * n / 9 + 0.35; R = 330 + 200 * (n % 2); b = P(math.cos(a) * R, -850, math.sin(a) * R - 40); h_ = 430 - 60 * (n % 2); [fill(w, b + UP * (h_ * (m + 0.5) / 6) + P(math.cos(q), 0, math.sin(q)) * 46 * (1 - m / 6.3), P(math.cos(q), 0.15, math.sin(q)), UP, (52 * (1 - m / 6.6), 16, h_ / 6 * 0.93), W.BLUE if m == 5 or (m + z) % 7 == 0 else PIT, "it had got spikes in the bottom of it", 446, 1130) for m in range(6) for z in range(6) for q in [math.tau * z / 6] if 480 < np.linalg.norm(b + UP * (h_ * (m + 0.5) / 6)) < 1100]
    for r in range(9):                                                        # and she had got all of her skirt underneath her
        u = r / 8; R = 230 + 440 * math.sin(u * 1.5); y = 480 - 960 * u; k = round(math.tau * R / 76)
        for j in range(k):
            a = math.tau * (j + 0.5 * (r % 2)) / k; da = abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2)))
            if da < 0.86 and 1 < r < 8: continue
            rr = R * (1 + 0.07 * math.sin(9 * a)); p = P(math.cos(a) * rr, y + (30 * math.sin(9 * a) if r == 8 else 0), math.sin(a) * rr); p = p * max(1, 490 / np.linalg.norm(p)); fill(w, p, P(math.cos(a), 0.4, math.sin(a)), P(-0.4 * math.cos(a), 1, -0.4 * math.sin(a)), (74, 18, 122), W.BLUE if (j % 6 == 0 and r % 2) or (da < 0.98 and r % 2) else SKIRT, "it was a good thick skirt", 446, 1130)
    tb = P(0, 560, 0); tube(w, [tb, tb + UP * 110, tb + UP * 220], [112, 88, 122], SKIRT, "she had a think", 13, 48, lambda t, k: W.BLUE if k == 10 or t < 0.12 else SKIRT); hc = tb + UP * 330; hd(hc, 98, P(0.1, -0.1, -1), PIT, SKIRT, "she had a think"); disc(hc + UP * 82, UP, 150, SKIRT, "she had a think", 40, 17, lambda t: W.BLUE if t > 0.8 else SKIRT)
    tube(w, [tb + P(-110, 190, -10), tb + P(-250, 110, -60), tb + P(-330, 220, -110)], [44, 38, 26], SKIRT, "she had a think", 9, 42, lambda t, k: PIT if t > 0.85 else SKIRT); tube(w, [tb + P(110, 190, -10), tb + P(260, 160, -80), tb + P(330, 60, -150)], [44, 38, 26], SKIRT, "she had a think", 9, 42, lambda t, k: PIT if t > 0.85 else SKIRT)
    um = tb + P(-350, 250, -130); rod(um + P(10, -220, 10), um + P(-20, 60, -10), 20, W.BLUE, "she had got an umbrella", 44); [fill(w, um + P(-20 + math.cos(q) * (30 + 44 * m), 80 - 22 * m * m * 0.55, -10 + math.sin(q) * (30 + 44 * m)), P(math.cos(q) * 0.5 * m, 1, math.sin(q) * 0.5 * m), P(math.cos(q), -0.3 * m, math.sin(q)), (26 + 24 * m, 12, 46), W.BLUE if z % 3 == 0 else JUNGLE, "she had got an umbrella", 446, 1130) for m in range(4) for z in range(12) for q in [math.tau * z / 12] if np.linalg.norm(um + P(math.cos(q) * 160, 60, math.sin(q) * 160)) < 1120]
    for n, (x, z) in enumerate(((700, -250), (590, -470), (-690, -330))): man(w, P(x, 420, z), UP, W.unit(P(-x, -200, -z)), JUNGLE, 1.35, (((1.5, 1.0), (0.5, 0.6)), ((0.8, 2.3), (0.7, 2.2)), ((1.4, 1.2), (1.3, 1.0)))[n], 0.1, part="they looked over the edge"); [fill(w, P(x + 60 * i, 404, z + 60 * j), UP, X, (56, 22, 56), W.BLUE if (i + j) % 3 == 0 else PIT, "they looked over the edge", 446, 1130) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    cr = P(470, -800, -560); ball(cr, (150, 50, 62), JUNGLE, "she hit a crocodile on the nose", 32, 13, lambda q: W.BLUE if q[1] < -0.5 else JUNGLE); [fill(w, cr + P(-190 - 52 * m, 14 + (26 if e > 0 else -20) + (14 * m if e > 0 else 0), 0), P(0, e, 0), X, (76 - 9 * m, 24, 50), W.BLUE if e < 0 else JUNGLE, "she hit a crocodile on the nose", 446, 1130) for m in range(5) for e in (-1, 1)]; [fill(w, cr + P(-196 - 44 * m, 14, -34 + 0 * m), P(0, 0, -1), UP, (13, 13, 26), W.BLUE, "she hit a crocodile on the nose", 446, 1130) for m in range(5)]; tube(w, [cr + P(130, 0, 0), cr + P(230, -10, 50), cr + P(300, 0, 130)], [40, 28, 9], JUNGLE, "she hit a crocodile on the nose", 7, 40, lambda t, k: W.BLUE if k == 1 else JUNGLE)
    hp = P(-560, -760, -530); ball(hp, (138, 92, 92), PIT, "she poked a hippopotamus", 38, 14); ball(hp + P(150, 34, -30), (86, 70, 74), PIT, "she poked a hippopotamus", 32, 13, lambda q: W.BLUE if q[0] > 0.72 else PIT); [ball(hp + P(110, 106, -30 + 44 * e), 21, W.BLUE, "she poked a hippopotamus", 15, 12) for e in (-1, 1)]
    for m in range(16): p = P(330 + 24 * math.sin(m * 0.9), 860 - 62 * m, -560); (fill(w, p, P(0, 0, -1), P(0.3 * math.cos(m * 0.9), 1, 0), (24, 16, 58), W.BLUE if m % 4 == 0 else JUNGLE, "they got a creeper", 446, 1130) if np.linalg.norm(p) > 480 and np.linalg.norm(p) < 1100 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she had a think", "she had got an umbrella", "they looked over the edge", "they got a creeper", "she hit a crocodile on the nose", "she poked a hippopotamus", "it had got spikes in the bottom of it", "it was a good thick skirt")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "skirt": eye([0, 140, -2050], [0, 20, 0], 78),
    "spikes": eye([-520, -360, -1500], [-60, -200, 0], 70),
    "edge": eye([700, 560, -1450], [180, 160, -40], 72),
}
PARTS = {"nucleus": "Parasols", "membrane": "Monkeyvines", "cytoplasm": ("Fork", "even"), "sky": "Overgrown"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Mass", 3), ("Swift", "Space", 2))]
HIVES = []
