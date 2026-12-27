"""It is a jug and there is some water in it, right down there.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "ittookhimallafternoon"
SEED = 3404
NAME = "The Next One Has Got to Be a Bit Smaller"
DESCRIPTION = "It had not rained since the spring and he had flown a very long way with his mouth open. And he was a crow. And there was a jug in a garden, a tall one, and nobody was about. And he got up on the edge and he looked down it, and there was some water. And it was right at the bottom. And he put his head in, and he got as far as his shoulders. And he could see himself in it, and that was all he could get. So he got hold of the edge and he pulled, and it was much too heavy, and if it had gone over it would only have gone in the ground. And he sat on the path. And he was sitting on a pebble. And he looked at it. And he picked it up, and he hopped up, and he dropped it in. And it went plop. And he looked. And it was the same. And he thought, no, it is not. So he got another one. And he got one from the flower bed and he got one from the drain. And he went up and down, and there was a line in the dust where he had been walking. And a sparrow said, what are you doing that for. And he did not say anything, because he had one in his mouth. And it was getting dark in the jug. And it was all stones. And there was a bit of sky on top, and it was coming up. And it was forty or it was fifty. And then he bent over, and there was a crow coming up the other way, and their noses touched. And it was cold. And he shut his eyes."
SUBJECT = "The Crow and the Pitcher, Aesop's fable: thirsty crow drops pebbles into a tall pitcher to raise the water level; rooks and New Caledonian crows do it too, displacement."
ORIGIN = {
    "maker": "somebody who had gone in for a rest",
    "today": "it has come up as far as his beak",
    "needs": "one more",
}
JUG, CROW, WATER = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    def rad(y): return 540 + 120 * math.exp(-((y + 330) / 360) ** 2) - 60 * math.exp(-((y - 430) / 110) ** 2) + 100 * max(0, (y - 480) / 100)      # there was a jug in a garden, a tall one
    for h in range(18):
        y = -790 + 78 * h; R = rad(y) * (0.62 + 0.38 * min(1, (h + 1) / 4)); k = round(math.tau * R / 84)
        for i in range(k):
            a = math.tau * (i + 0.5 * (h % 2)) / k; e = P(math.sin(a), 0, -math.cos(a))
            da = abs((a + math.pi) % math.tau - math.pi)
            if -560 < y < 470 and da < 0.80 * math.sqrt(max(0, 1 - ((y + 45) / 520) ** 2)): continue
            p = e * R + UP * y
            if np.linalg.norm(p) > 1090 or np.linalg.norm(p) < 430: continue
            pat = CROW if h in (4, 16) else W.BLUE if h in (3, 5, 15) and i % 2 else W.BLUE if (i * 3 + h * 7) % 19 == 0 else JUG; fill(w, p, e + UP * 0.15 * (1 if y < -330 else -1), UP, (math.tau * R / k * 0.95, 22, 75), pat, "a tall one", 446, 1130)
    for i in range(30): t = math.tau * i / 30; sx = 0.80 * math.cos(t); y = -45 + 520 * math.sin(t); R = rad(y) + 8; p = P(math.sin(sx) * R, y, -math.cos(sx) * R); fill(w, p, W.unit(P(p[0], 0, p[2])), W.unit(P(-math.sin(t) * 480, 520 * math.cos(t), 0)), (40, 34, 96), W.BLUE if i % 3 == 0 else CROW, "you could see right down it", 446, 1130)
    hn = [P(580, 520, 60), P(800, 560, 60), P(900, 380, 60), P(880, 120, 60), P(780, -100, 60), P(650, -230, 60)]; tube(w, hn, [66, 62, 58, 56, 58, 70], JUG, "a tall one", 11, 52, lambda t, k: W.BLUE if k % 5 == 1 else CROW if k % 5 == 3 else JUG)
    for i in range(210):                                                      # it was all stones
        a = i * W.GOLDEN; lv = i // 42; r = 470 * math.sqrt(((i % 42) + 0.5) / 42) * (0.72 + 0.09 * lv); p = P(math.cos(a) * r, -720 + 62 * lv + 24 * math.sin(i * 2.3), math.sin(a) * r)
        if np.linalg.norm(p) < 470 or np.linalg.norm(p) > 1080: continue
        n = W.unit(P(0.6 * math.sin(i * 1.9), 1, 0.6 * math.cos(i * 2.7))); [fill(w, p + n * 17 * g, n * g, W.tangent_pair(n)[0], (66 + 10 * math.sin(i), 26, 58), (CROW, W.BLUE, JUG, CROW, WATER)[i % 5], "it was all stones", 446, 1130) for g in (1, )]
    for x in range(-5, 6): [fill(w, P(x * 88, 450 + 12 * math.sin(x * 1.1 + z), z * 88), P(0.13 * math.cos(x * 1.1 + z), 1, 0.13 * math.cos(x * 1.1 + z)), X, (85, 22, 85), W.BLUE if (round(math.hypot(x, z)) % 3) == 2 else WATER, "it was coming up", 446, 1130) for z in range(-5, 6) if math.hypot(x, z) * 88 < 420 and np.linalg.norm(P(x * 88, 450, z * 88)) > 445]
    for i in range(60): a = i * W.GOLDEN; y = -330 + 760 * ((i * 0.618) % 1); R = 478 - 20 * ((i * 0.7549) % 1); p = P(math.cos(a) * R, y * 0.6, abs(math.sin(a)) * R); [fill(w, p, P(math.cos(a), 0, abs(math.sin(a))), UP, (52, 16, 66), WATER if i % 3 else W.BLUE, "it was coming up", 446, 1130)] if np.linalg.norm(p) > 440 else None
    cb = P(-250, 860, -120); f = W.unit(P(0.86, -0.42, -0.10)); s = W.unit(np.cross(UP, f)); up = np.cross(f, s)            # he had one in his mouth
    bd = P(-400, 770, -330); tube(w, [bd - f * 130, bd - f * 40, bd + f * 60, bd + f * 140], [70, 122, 124, 84], CROW, "he had one in his mouth", 15, 46, lambda t, k: W.BLUE if k == 2 else CROW); hd = bd + f * 210 + up * 40; ball(hd, 88, CROW, "he had one in his mouth", 34, 14)
    for g in (-1, 1): fill(w, hd + f * 120 + up * (16 * g - 8), up * g, f + up * 0.12 * g, (50, 18, 96), JUG, "he had one in his mouth", 446, 1130); ball(hd + f * 38 + s * g * 72 + up * 26, 19, W.BLUE, "he had one in his mouth", 14, 11)
    ball(hd + f * 188 - up * 8, 36, WATER, "he had one in his mouth", 24, 14)
    for g in (-1, 1): [fill(w, bd - f * (10 + 50 * q) + s * g * (118 - 6 * q) + up * (30 - 14 * m - 6 * q) - up * 30 * m, s * g + up * 0.3, W.unit(-f - up * 0.15 * m), (44, 15, 54), W.BLUE if (q + m) % 5 == 0 else CROW, "he had one in his mouth", 446, 1130) for m in range(3) for q in range(5) if np.linalg.norm(bd - f * (10 + 50 * q) + s * g * 118) < 1095]; tube(w, [bd - up * 90 + s * g * 44, bd - up * 170 + s * g * 50 + f * 40, bd - up * 190 + s * g * 50 + f * 110], [20, 15, 15], JUG, "he had one in his mouth", 6, 34)
    for m in range(5): d = W.unit(-f + up * 0.12 + s * (m - 2) * 0.16); [fill(w, bd - f * 130 + d * (30 + 52 * q), up, d, (40, 14, 50), W.BLUE if q == 3 else CROW, "he had one in his mouth", 446, 1130) for q in range(4) if np.linalg.norm(bd - f * 130 + d * (30 + 52 * q)) < 1095]
    for n in range(26):                                                       # there was a line in the dust where he had been walking
        t = n / 25; a = math.radians(236 + 70 * t); r = 690 + 260 * t; c = P(math.cos(a) * r, -905, math.sin(a) * r * 0.9); d = W.unit(P(-math.sin(a), 0, math.cos(a)))
        if np.linalg.norm(c) < 1095: [fill(w, c + d * 20 + W.unit(np.cross(UP, d)) * z * 24, UP, W.unit(d + W.unit(np.cross(UP, d)) * z * 0.7), (13, 13, 46), CROW, "a line in the dust", 446, 1130) for z in (-1, 0, 1)]
    for n in range(5): c = P(470 + 70 * n, -890, -560 + 74 * n); [fill(w, c + P(math.cos(q) * 44, 24 + 0 * n, math.sin(q) * 44), W.unit(P(math.cos(q), 0.9, math.sin(q))), P(-math.sin(q), 0, math.cos(q)), (52, 26, 52), (WATER, CROW, W.BLUE)[(n + int(q * 2)) % 3], "he got one from the flower bed", 446, 1130) for q in [math.tau * z / 5 + n for z in range(5)] if np.linalg.norm(c) < 1080]
    for n in range(13):                                                       # it had not rained since the spring
        a = math.radians(-20 + 220 * n / 12); r = 860 + 50 * (n % 2); c = P(math.cos(a) * r, -920, math.sin(a) * r); H = 4 + n % 4; tw = P(0.14 * math.sin(n * 2), 1, 0.14 * math.cos(n)); rod(c, c + tw * 62 * H, 17, WATER, "it had not rained since the spring", 48); tp_ = c + tw * 62 * H; [fill(w, tp_ + (X * math.cos(q) + Z * math.sin(q)) * 48 - UP * 26, UP + (X * math.cos(q) + Z * math.sin(q)) * 0.9, X * math.cos(q) + Z * math.sin(q) - UP * 0.7, (34, 13, 78), W.BLUE if n % 3 == 0 else JUG, "it had not rained since the spring", 446, 1130) for q in [math.tau * z / 7 for z in range(7)] if np.linalg.norm(tp_) < 1080]
    for i in range(190): a = i * W.GOLDEN; r = 980 * math.sqrt((i + 0.5) / 190); p = P(math.cos(a) * r, -950, math.sin(a) * r); fill(w, p, UP + P(0.12 * math.sin(i * 2), 0, 0.12 * math.cos(i * 3)), P(math.cos(i), 0, math.sin(i)), (96, 16, 80), W.BLUE if i % 5 == 0 else JUG if i % 3 else WATER, "it was much too heavy", 446, 1130) if np.linalg.norm(p) < 1100 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had one in his mouth", "a line in the dust", "he got one from the flower bed", "you could see right down it", "it was all stones", "it was coming up", "a tall one")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "crow": eye([-160, 760, -1480], [-160, 520, 0], 64),
    "stones": eye([120, -520, -1640], [0, -620, 0], 60),
    "side": eye([1160, 260, -760], [0, 0, 0], 92),
}
PARTS = {"nucleus": "Splash", "membrane": "Contours", "cytoplasm": ("Feather", "streams"), "sky": "Oasis"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Bee", "Mass", 3), ("Swift", "Space", 4))]
HIVES = []
