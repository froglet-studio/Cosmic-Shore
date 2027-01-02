"""It is a cup of tea, and he has put the bag in as well.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaidthattheywereonlytoshowpeople"
SEED = 3804
NAME = "He Sent It in a Little Silk Bag and They Did It Wrong"
DESCRIPTION = "There was a man who sold tea in New York. And he used to send some to people so that they could try it, and he sent it in a tin. And tins cost money. So he had a think. And he got some silk, and he had some little bags sewn, by hand, and he put a spoonful in each and he tied the top. And it was only to show them. You were meant to undo it and tip it in the pot. And he posted them. And there was a man in a restaurant, and he had got a lot to do, and he did not read the letter. And he put the whole thing in the pot, bag and all, and he poured it on. And it was brown. And he fished it out by the string, and there was nothing to wash up. And he thought, that is clever. And he wrote, and he said, can we have some more of those. And they all wrote. And the man with the tea said, more tea, how nice. And he sent them some tea. And they said, no, no, the bags. And one of them said that the silk was a bit too close, and could it have bigger holes. And he sat down on a box. He had not invented anything. He was only saving up. And he got some gauze. And in England they said that it was disgusting, and they said it for fifty years. And they put a cosy on the pot, and they had a strainer, and they had a little dish for the strainer. And now it is all bags. And nobody knows what to do with the wet one. You put it on the side, and it makes a ring."
SUBJECT = "Thomas Sullivan, the New York tea merchant whose silk sample bags became the tea bag in 1908."
ORIGIN = {
    "maker": "a man who was only trying to save up for some tins",
    "today": "it has made a ring",
    "needs": "somewhere to put the wet one",
}
TEA, SILK, CHINA = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # he put it in a little silk bag, and he tied the top, and the core is the tea
    def bag(y, a):
        s = 1.0 if y < 100 else max(0.12, 1 - (y - 100) / 560); c_, sn = math.cos(a), math.sin(a); r = 1 / (abs(c_) ** 5 + abs(sn) ** 5) ** 0.2; return P(c_ * r * 500 * s, y, sn * r * 440 * s)
    for m in range(16):
        y = -430 + 68 * m; k = 40
        for n in range(k):
            a = math.tau * n / k; q = bag(y, a); q2 = bag(y, a + math.tau / k); q3 = bag(y + 68, a)
            if y > 640 or np.linalg.norm(q) < 470: continue
            if m % 2 == 0: (fill(w, (q + q2) / 2, W.unit(P(q[0], 60, q[2])), W.unit(q2 - q), (13, 11, np.linalg.norm(q2 - q) * 0.9), SILK, "he had some little bags sewn by hand out of silk", 446, 1130) if np.linalg.norm(q2 - q) > 14 else None)
            if n % 2 == 0 and (y < 420 or n % 4 == 0): fill(w, (q + q3) / 2 + W.unit(P(q[0], 0, q[2])) * 13, W.unit(P(q[0], 60, q[2])), W.unit(q3 - q), (13, 11, np.linalg.norm(q3 - q) * 0.92), W.BLUE if n % 8 == 0 else SILK, "he had some little bags sewn by hand out of silk", 446, 1130)
    for i in range(4): fill(w, P(-105 + 70 * i, 650, 0), UP, X, (110, 40, 64), W.BLUE if i % 2 else SILK, "he tied the top", 446, 1130)
    st = [P(0, 690, 0), P(60, 850, -90), P(220, 900, -210), P(380, 800, -330), P(470, 560, -430), P(500, 330, -480)]; tube(w, st, [12] * 6, W.BLUE, "he fished it out by the string", 4, 48); lb = P(505, 210, -500); [fill(w, lb + P(62 * i, 62 * j_, 0), W.unit(P(0.1, 0.05, -1)), UP, (58, 15, 58), CHINA if abs(i) == 1 or abs(j_) == 1 else W.BLUE, "he fished it out by the string", 446, 1130) for i in (-1, 0, 1) for j_ in (-1, 0, 1)]; [fill(w, lb + P(-6 + 30 * i, 0, -17), W.unit(P(0.1, 0.05, -1)), W.unit(UP + X * 0.5 * i), (11, 11, 40), TEA, "he fished it out by the string", 446, 1130) for i in (-1, 0, 1)]
    # and it was brown, and it is in a cup
    for m, (R, y) in enumerate(((800, -390), (780, -480), (730, -570), (650, -650), (540, -720), (400, -770))): k = round(math.tau * R / 128); [fill(w, P(math.cos(a) * R, y, math.sin(a) * R), W.unit(P(math.cos(a), -0.3 * m, math.sin(a))), W.unit(P(-math.cos(a) * 0.25 * m, -1, -math.sin(a) * 0.25 * m)), (math.tau * R / k * 0.92, 9, 86), W.BLUE if m == 0 or (m == 2 and n % 3 == 0) else TEA if m == 1 and n % 2 else SILK if m == 3 and n % 3 == 0 else CHINA, "it is a cup of tea", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (m % 2)) / k] if np.linalg.norm(P(R, y, 0)) < 1050]
    tube(w, [P(800, -420, 60), P(960, -380, 40), P(1000, -500, 30), P(900, -600, 40), P(720, -620, 60)], [34, 36, 36, 34, 30], CHINA, "it is a cup of tea", 8, 48, lambda t, k: W.BLUE if k == 1 else CHINA)
    for r in range(4): R = 420 + 104 * r; k = round(math.tau * R / 110); [fill(w, P(math.cos(a) * R, -470 + 14 * math.sin(4 * a + 2 * r), math.sin(a) * R), W.unit(UP + 0.14 * P(math.cos(4 * a + 2 * r), 0, math.sin(3 * a))), P(-math.sin(a), 0, math.cos(a)), (98, 13, math.tau * R / k * 0.92), W.BLUE if (n * 2 + r) % 9 == 0 else TEA, "and it was brown", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k]]
    for i in range(20): a = i * 2.39996; R = 470 + 210 * ((i * 0.618) % 1); q = P(math.cos(a) * R, -380, math.sin(a) * R); [fill(w, q + P(26 * math.sin(j_ + i), 62 * j_, 18 * math.cos(j_ * 0.8 + i)), W.unit(P(math.cos(i), 0, math.sin(i))), W.unit(P(0.4 * math.cos(j_ + i), 1, 0)), (26 - 3 * j_, 9, 56), TEA if j_ < 2 else W.BLUE, "he poured it on", 446, 1130) for j_ in range(5) if np.linalg.norm(q + UP * 62 * j_) > 480] if i % 2 else None
    # there was a man in a restaurant and he had got a lot to do
    b = P(-330, -900, -560); b = P(-400, -880, -590); g = W.unit(P(0.6, 0, -0.75)); s_ = np.cross(UP, g); man(w, b, UP, g, SILK, 1.6, ((1.1, 2.3), (1.1, 1.3)), 0.4, part="there was a man in a restaurant and he had got a lot to do"); h = b + UP * 314; hd(h, 51, g, W.BLUE, TEA, "there was a man in a restaurant and he had got a lot to do"); [fill(w, b + g * (64 + 4 * m) + UP * (190 - 42 * m), g, UP, (90 + 7 * m, 12, 39), W.BLUE, "there was a man in a restaurant and he had got a lot to do", 446, 1130) for m in range(4)]
    for m in range(3): [fill(w, h + UP * (42 + 26 * m) + P(math.cos(v), 0, math.sin(v)) * (50 + 7 * m), P(math.cos(v), 0, math.sin(v)), UP, (34, 11, 24), CHINA if m == 0 else W.BLUE, "there was a man in a restaurant and he had got a lot to do", 446, 1130) for v in np.linspace(0, math.tau, 9, endpoint=False)]
    tp = b + g * 190 + UP * 90; ball(tp, P(64, 54, 64), CHINA, "he put the whole thing in the pot", 28, 10, lambda q: W.BLUE if abs(q[1]) < 0.2 else CHINA); ball(tp + UP * 66, 15, TEA, "he put the whole thing in the pot", 11, 9); tube(w, [tp + X * 58, tp + X * 104 + UP * 20, tp + X * 128 + UP * 54], [18, 14, 11], CHINA, "he put the whole thing in the pot", 6, 30); tube(w, [tp - X * 56 + UP * 30, tp - X * 104 + UP * 20, tp - X * 100 - UP * 28, tp - X * 58 - UP * 30], [10, 10, 10, 10], CHINA, "he put the whole thing in the pot", 5, 30)
    # the man with the tea sat down on a box, and he had not invented anything
    b = P(380, -900, -560); [fill(w, b + P(0, 60, 0) + d_ * 90 + UP * 0 + np.cross(UP, d_) * 44 * z + UP * 44 * y, d_, UP, (84, 14, 84), W.BLUE if z * y > 0 else SILK, "he sat down on a box and he had not invented anything", 446, 1130) for d_ in (-Z, Z, X, -X) for z in (-1, 1) for y in (-1, 1)]; [fill(w, b + P(44 * i, 152, 44 * j_), UP, X, (84, 13, 84), SILK, "he sat down on a box and he had not invented anything", 446, 1130) for i in (-1, 1) for j_ in (-1, 1)]; g = W.unit(P(-0.35, 0, -1)); sit(w, b + UP * 185, g, TEA, 1.6, ((1.2, 1.7), (0.7, 0.9)), "he sat down on a box and he had not invented anything"); h = b + UP * 390; hd(h, 49, W.unit(g - UP * 0.1), W.BLUE, CHINA, "he sat down on a box and he had not invented anything"); ball(h + UP * 40, P(58, 28, 58), CHINA, "he sat down on a box and he had not invented anything", 23, 10)
    for i in range(9): x = 540 + 60 * (i % 3) ; q = P(x, -860 + 62 * (i // 3), -520 + 30 * (i % 2)); (fill(w, q, W.unit(P(0.1 * math.sin(i), 0.2, -1)), UP, (50, 34, 50), W.BLUE if i % 3 == 0 else TEA, "he sent them some and they said no no the bags", 446, 1130), fill(w, q + UP * 34, -Z, UP, (18, 13, 18), SILK, "he sent them some and they said no no the bags", 446, 1130)) if np.linalg.norm(q) < 1110 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a man in a restaurant and he had got a lot to do", "he put the whole thing in the pot", "he sat down on a box and he had not invented anything", "he fished it out by the string")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pot": eye([-300, -550, -1650], [-300, -720, -590], 42),
    "box": eye([400, -500, -1650], [420, -700, -540], 42),
    "string": eye([500, 700, -1550], [200, 250, -150], 62),
}
PARTS = {"nucleus": "Bones", "membrane": "Mobiles", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Banana", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Macrotermes", "Charge", 4), ("Cockroach", "Time", 4), ("Meleagris", "Space", 4), ("Babirusa", "Mass", 4), ("Raphus", "Space", 4))]
HIVES = []
