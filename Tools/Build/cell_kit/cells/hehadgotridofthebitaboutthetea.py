"""It is a prison and he is telling somebody all about it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadgotridofthebitaboutthetea"
SEED = 3496
NAME = "He Said He Had Not Even Told Them the Half of It"
DESCRIPTION = "He had been away for twenty four years, and when he got home nobody knew who he was. And then there was a war, and he was on the wrong boat, and they put him in prison. And there was a man in there already, and he wrote books, and he had not got anything to write about. And he said, where have you been then. And he told him. And he said that there was some black stone, and that they set fire to it. And he said that they had money and it was only paper. And he said that there was a city with twelve thousand bridges. And there was a nut as big as your head and it had got a drink in it. And there was a dog as big as a donkey. And there was a bridge with lions on, and they were all different. And there was a desert, and it talked to you at night, and it knew your name. And the man wrote it all down as fast as he could. And the guards used to come in and sit on the bed. And he got let out, and there was the book, and everybody read it. And they did not believe a word. And they called him Mister Million. And there were children who ran after him. And he was an old man and he was in bed, and somebody said, go on, you made it up. And he said, no. He said, I have not told you the half of it."
SUBJECT = "Marco Polo dictates his Travels to Rustichello of Pisa in a Genoese prison in 1298: Il Milione, coal, paper money, Kublai Khan, Hangzhou and its bridges, coconuts, the singing sands of Lop."
ORIGIN = {
    "maker": "a man who had been away for twenty four years",
    "today": "he is telling him about the bridge and he has not got to the lions",
    "needs": "some more paper",
}
STONE, STORY, SEA = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    def nag(c, k, dom, part, g=-1):                                          # a small one, galloping
        c = np.array(c, float); q_ = lambda x, y, z=0: c + P(g * x * k, y * k, z * k); ball(c, (92 * k, 46 * k, 40 * k), dom, part, 26 * k ** 0.5, 12); tube(w, [q_(70, 20), q_(128, 74), q_(150, 92)], [34 * k, 24 * k, 20 * k], dom, part, 7, 30 * k ** 0.5); tube(w, [q_(146, 94), q_(200, 66)], [21 * k, 12 * k], dom, part, 6, 28 * k ** 0.5); [tube(w, [q_(a, -24, z), q_(b, -70, z), q_(d, -100, z)], [15 * k, 10 * k, 8 * k], dom, part, 5, 30 * k ** 0.5, lambda t, k_: W.BLUE if t > 0.85 else dom) for a, b, d, z in ((62, 120, 170, 18), (62, 104, 140, -18), (-66, -110, -166, 18), (-66, -128, -190, -18))]; tube(w, [q_(-88, 14), q_(-140, 34), q_(-196, 20)], [11 * k, 13 * k, 6 * k], W.BLUE, part, 5, 32 * k ** 0.5)
    def at(t):                                                                # it all came out of his mouth, and it went round and round
        a = math.radians(236 - 505 * t); r = 520 + 330 * t; p = P(math.cos(a) * r, math.sin(a) * r * 0.98, -300 + 420 * t); u = W.unit(P(-math.cos(a), -math.sin(a), 0)); return p, (UP if t < 2 else u), W.unit(P(math.sin(a), -math.cos(a), 0.2))
    for i in range(62):
        t = i / 61; p, u, d = at(t); n_ = W.unit(P(p[0], p[1], 0)); q_ = W.unit(np.cross(n_, d)); wd = 40 + 34 * min(1, t * 3)
        [fill(w, p + q_ * wd * 2 * v, n_, d, (wd * 1.86, 15, 84), W.BLUE if v and i % 3 == 0 else SEA if (i // 5) % 4 == 3 else STORY, "he had not told them the half of it", 446, 1130) for v in (-1, 0, 1) if np.linalg.norm(p) < 1060]
    def on(t): p, u, d = at(t); return p, W.unit(P(p[0], p[1], 0)), d
    for n, (t, k) in enumerate(((0.21, 1.2), (0.27, 1.3), (0.33, 1.4))): p, n_, d = on(t); beast(w, p + n_ * 14, n_, d, SEA if n % 2 else STONE, k, part="there was a dog as big as a donkey"); [ball(p + n_ * 150 * k + d * 30 * v, 26, W.BLUE, "there was a dog as big as a donkey", 16, 11) for v in (-1, 1)]
    for j, t in enumerate((0.44, 0.475, 0.51, 0.545)):                        # and there was a city with twelve thousand bridges
        p, n_, d = on(t); hh = (2, 4, 3, 2)[j]
        for h in range(hh): [fill(w, p + n_ * (48 + 74 * h) + Z * 50 * g, Z * g, n_, (64, 15, 58), W.BLUE if h % 2 else SEA, "there was a city", 446, 1130) for g in (-1, 1)]; [fill(w, p + n_ * (84 + 74 * h) + Z * 58 * g, Z * g + n_ * 0.9, d, (74, 14, 108 - 10 * h), STORY, "there was a city", 446, 1130) for g in (-1, 1)]
    for t0 in (0.62, 0.72):
        p, n_, d = on(t0); [fill(w, p + n_ * (30 + 100 * math.sin(q)) + d * 130 * math.cos(q), n_ * math.sin(q) + d * math.cos(q), n_ * math.cos(q) - d * math.sin(q), (130, 18, 50), W.BLUE if i % 3 == 0 else SEA, "there was a bridge with lions on", 446, 1130) for i, q in enumerate([math.pi * (z + 0.5) / 9 for z in range(9)])]; [ball(p + n_ * (170 - 60 * abs(v)) + d * 90 * v - Z * 40, 28, STORY, "there was a bridge with lions on", 17, 11) for v in (-1, 0, 1)]
    for n, t in enumerate((0.81, 0.86, 0.91, 0.96)): p, n_, d = on(t); (beast(w, p + n_ * 10, n_, d, STONE if n % 2 else SEA, 1.15, part="there was a desert, and it knew your name") if np.linalg.norm(p) < 940 else None)
    [ball(P(*c), (62, 70, 62), SEA, "a nut as big as your head", 30, 12, lambda q: W.BLUE if abs(q[1] - 0.3) < 0.18 else STONE) for c in ((-360, 860, -160), (-250, 930, -110), (-470, 800, -120))]
    for g in (-1, 1):                                                         # and there were the two of them
        c = P(430 * g, -770, -470); f = W.unit(P(-g, 0.15, -0.35)); sit(w, c, f, STORY if g < 0 else SEA, 2.3, ((1.1, 2.2), (0.9, 1.5)) if g < 0 else ((0.9, 0.9), (0.8, 0.7)), "he said where have you been then"); h_ = c + UP * 290; [fill(w, h_ + P(math.cos(q) * 56, 34 + 24 * m, math.sin(q) * 56) * 1.0, P(math.cos(q), 0.5 * m, math.sin(q)), UP, (36, 13, 27), W.BLUE if m else STONE, "he said where have you been then", 446, 1130) for m in range(2) for q in [math.tau * z / 9 for z in range(9)]]
    [fill(w, P(250 + 7 * v, -640 + 13 * v, -560 + 3 * v), P(-0.3, 1, -0.4), X, (104, 9, 120), W.BLUE if v % 2 else STORY, "he wrote it all down as fast as he could", 446, 1130) for v in range(4)]; tube(w, [P(310, -600, -590), P(350, -510, -600), P(330, -420, -590)], [9, 20, 6], W.BLUE, "he wrote it all down as fast as he could", 6, 34); [fill(w, P(150 - 70 * n, -800 + 22 * (n % 2), -560 - 30 * n), P(0.2 * math.sin(n * 3), 1, 0.2 * math.cos(n * 2)), P(math.sin(n), 0, math.cos(n)), (70, 11, 92), W.BLUE if n % 2 else STORY, "he wrote it all down as fast as he could", 446, 1130) for n in range(5)]
    for r in range(13):                                                       # and they put him in prison
        y = -820 + 128 * r
        for i in range(30):
            a = math.radians(-14 + 208 * (i + 0.5 * (r % 2)) / 29); p = P(math.cos(a) * 900, y, math.sin(a) * 780)
            if np.linalg.norm(p) > 1090 or (62 < math.degrees(a) < 118 and 2 < r < 10): continue
            fill(w, p, P(-math.cos(a), 0, -math.sin(a)), UP, (100, 11, 120), W.BLUE if (i * 5 + r * 3) % 13 == 0 else STONE, "they put him in prison", 446, 1130)
    [tube(w, [P(x, -420, 770), P(x, 80, 790), P(x, 500, 760)], [20, 20, 20], SEA, "they put him in prison", 6, 70, lambda t, k: W.BLUE if 0.4 < t < 0.5 else SEA) for x in (-300, -150, 0, 150, 300)]
    for x in range(-12, 13): [fill(w, P(x * 92, -850, z * 92), UP, X, (87, 13, 87), W.BLUE if (x + z * 2) % 5 == 0 else STONE if (x + z) % 2 else SEA, "the guards used to come in and sit on the bed", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 92, -850, z * 92)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he said where have you been then", "he wrote it all down as fast as he could", "there was a dog as big as a donkey", "there was a city", "there was a bridge with lions on", "a nut as big as your head", "there was a desert, and it knew your name")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "story": eye([0, 120, -1950], [0, 40, 0], 72),
    "two": eye([-240, -480, -1500], [0, -420, -100], 72),
    "city": eye([460, 820, -1250], [60, 260, 0], 74),
}
PARTS = {"nucleus": "Lamp", "membrane": "Caravan", "cytoplasm": ("Scroll", "even"), "sky": "Harbour"}
FLORA = [
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PaperLantern", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "OldManCactus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Sidewinder", "Time", 3), ("Minnow", "Charge", 5), ("Warthog", "Mass", 4), ("Betta", "Space", 4), ("Symphysodon", "Time", 4))]
HIVES = []
