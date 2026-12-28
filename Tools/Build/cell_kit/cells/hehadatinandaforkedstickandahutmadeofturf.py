"""Hold this tin a moment. Do not take the lid off.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadatinandaforkedstickandahutmadeofturf"
SEED = 3994
NAME = "He Had Caught Thirty Thousand and He Kept Them in a Tin"
DESCRIPTION = "It is a man in the forest with a big hat and a beard, and he has got a hut, and it is made of sticks and grass, like a beehive. And he caught snakes. And he had a stick with a fork on the end, and he put it down on their neck, and he put them in a tin, and it was tied on him. And he sent them to the zoo, for the birds who eat snakes. And he had four tins. And he had them in his pockets as well. And he got ever so famous, and people came on the train to have a look at him. And if he wanted everybody to go away in the pub he took the lid off. And if you live in a hut for thirty years it is yours, that is the law, and he had done twenty nine and something. And somebody came in the night and pulled it down. And they put him on the sign of the pub, and he is still there, with a snake."
SUBJECT = "Brusher Mills, snake catcher of the New Forest, charcoal burner's turf hut, forked stick, adders and grass snakes"
ORIGIN = {
    "maker": "a man with a big beard, he smells of bonfires",
    "today": "stand still, she is only having a look at you",
    "needs": "a drop of rum, and some bread, and a new lid",
}
SNAKE, HUT, TREE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # that is a snake, it is ever such a big one, and it has gone right round, and the core is what it is looking at
    PS = "it was a snake and it was the best one he ever caught"; FY = -800; pts = []
    for i in range(33): t = i / 32; a = -1.9 + t * math.tau * 1.72; R = 610 - 40 * math.sin(t * 5); pts.append(P(math.cos(a) * R, -560 + 170 * min(1, t / 0.66) + 800 * max(0, (t - 0.68) / 0.32) ** 1.2, math.sin(a) * R))
    hd_ = P(-330, 520, -640); pts += [P(-610, 420, -330) if False else (pts[-1] + hd_) / 2 + P(-120, 30, -60), hd_ + P(-60, 0, 60)]; rad = [22 + 66 * math.sin(min(1, (i + 1) / 12) * math.pi / 2) - (26 * max(0, (i - 28) / 7)) for i in range(len(pts))]
    tube(w, pts, rad, SNAKE, PS, 11, 58, lambda t, k: W.BLUE if k % 6 == 0 else HUT if k % 6 == 3 else SNAKE, th=12)
    ff = W.unit(P(0.62, -0.25, -0.75)); s_ = W.unit(np.cross(UP, ff)); ball(hd_, P(100, 62, 118), SNAKE, PS, 44, 13); [ball(hd_ + s_ * e * 66 + UP * 44 + ff * 40, P(28, 28, 28), W.BLUE, PS, 18, 12) for e in (-1, 1)]; [fill(w, hd_ + ff * (124 + 46 * g) - UP * 16, UP, ff, (15, 12, 42), HUT, PS, 446, 1130) for g in range(3)]; [fill(w, hd_ + ff * 276 - UP * 16 + s_ * e * 18, UP, W.unit(ff + s_ * e * 0.6), (13, 12, 46), HUT, PS, 446, 1130) for e in (-1, 1)]
    # there he is, he has got a stick with a fork on it, and four tins, and there is one in his pocket
    PM = "he had got a forked stick and he had tins all over him"; c = P(230, FY + 20, -770); f = W.unit(P(-0.8, 0, -0.5)); man(w, c, UP, f, HUT, 2.0, ((0.9, 1.0), (0.5, 0.2)), 0.2, part=PM); H = c + UP * 392; hd(H, 58, f, W.BLUE, HUT, PM, False); [fill(w, H + f * (52 - 8 * g) - UP * (40 + 40 * g), W.unit(f + UP * 0.1), UP, (76 - 18 * g, 28, 40), W.BLUE if g == 1 else TREE, PM, 446, 1130) for g in range(4)]; disc(H + UP * 56, UP, 118, TREE, PM, 38, 16); [fill(w, H + UP * (86 + 36 * m) + P(math.cos(b), 0, math.sin(b)) * 50, P(math.cos(b), 0, math.sin(b)), UP, (42, 13, 34), TREE if m else SNAKE, PM, 446, 1130) for m in range(2) for n in range(7) for b in [math.tau * n / 7]]
    h_ = c + f * 200 + UP * 300; [fill(w, h_ + UP * (60 * (g - 4)), W.unit(P(0, 0, -1)), UP, (22, 22, 56), W.BLUE if g % 3 == 0 else TREE, PM, 446, 1130) for g in range(6)]; [fill(w, h_ + UP * (60 * 2 + 40) + X * e * (18 + 0), -Z, W.unit(UP + X * e * 0.5), (18, 18, 66), TREE, PM, 446, 1130) for e in (-1, 1)]
    for (i, dd) in enumerate((np.cross(UP, f) * 120, np.cross(UP, f) * -120, f * 112 - np.cross(UP, f) * 50)): o = c + dd + UP * 170; [fill(w, o + P(math.cos(b) * 42, 38 * m, math.sin(b) * 42), P(math.cos(b), 0, math.sin(b)), UP, (30, 12, 35), W.BLUE if m == 1 else SNAKE, PM, 446, 1130) for m in range(3) for n in range(7) for b in [math.tau * n / 7]]
    # that is his hut, it is like a beehive, it is all sticks and grass, and he lives in it
    o = P(-560, FY + 10, -500); PH = "that is his hut and it was nearly his"
    for r in range(8):
        R = (190, 188, 178, 160, 134, 102, 66, 32)[r]; k = max(6, round(math.tau * R / 66)); y = 40 + 62 * r - 2 * max(0, r - 4) ** 2 * 3
        for n in range(k): b = math.tau * (n + 0.5 * (r % 2)) / k; dd = P(math.cos(b), 0, math.sin(b)); fill(w, o + dd * R + UP * y, W.unit(dd + UP * (0.12 * r)), W.unit(UP - dd * (0.12 * r)), (math.tau * R / k * 0.9, 16, 62), W.BLUE if (3 * n + r) % 11 == 0 else HUT if (n + r) % 4 else TREE, PH, 446, 1130) if not (r < 3 and dd @ W.unit(P(0.5, 0, -0.8)) > 0.86) else None
    [fill(w, o + P(math.cos(b) * 200, 40, math.sin(b) * 200) + UP * (240 + 60 * m) * 0 + W.unit(P(0.5, 0, -0.8)) * 60 + UP * (30 * m), UP, P(math.cos(b), 0, math.sin(b)), (26, 13, 40), TREE, PH, 446, 1130) for m in range(1) for b in (4.9, 5.2)]
    # and those are the trees, and there are some more snakes, and there is a lady from London on the train
    PT_ = "that is the forest and nobody else had got a hut in it"
    for i in range(11):
        a = math.radians(-24 + 23 * i); d = P(math.cos(a), 0, math.sin(a)); o = d * (820 + 40 * (i % 2)) + UP * FY; h = 7 + (i * 3) % 4; sw = P(-d[2], 0, d[0]) * 40 * math.sin(i * 2)
        tube(w, [o + UP * 20, o + UP * 300 + sw, o + UP * (84 * h) - sw * 0.5], [66, 42, 34], TREE, PT_, 8, 78, lambda t, k: W.BLUE if k % 5 == 1 else TREE, th=13)
        top = o + UP * (84 * h) - sw * 0.5
        for g in range(4): b = g * 1.571 + i; e_ = top + P(math.cos(b), 0.55, math.sin(b)) * 170; tube(w, [top - UP * 40, (top + e_) / 2 + UP * 20, e_], [24, 19, 14], TREE, PT_, 5, 50, th=12) if np.linalg.norm(e_) < 1080 else None; [fill(w, e_ + W.fibonacci(9)[n] * 74, W.fibonacci(9)[n], W.tangent_pair(W.fibonacci(9)[n])[0], (62, 12, 62), W.BLUE if n % 5 == 0 else SNAKE if (n + g) % 2 else HUT, PT_, 446, 1130) for n in range(9)] if np.linalg.norm(e_) < 1000 else None
    for (i, (x, z)) in enumerate(((560, -520), (-150, -620), (690, 120), (-680, 200), (120, 640))): p_ = [P(x - 110 + 40 * g, FY + 40 + 10 * math.sin(g), z + 46 * math.sin(g * 1.5 + i)) for g in range(7)]; tube(w, p_, [12, 20, 24, 24, 24, 22, 26], (SNAKE, TREE)[i % 2], "and there were some more that he had not got yet", 6, 38, lambda t, k, i=i: W.BLUE if k % 3 == 0 else (SNAKE, TREE)[i % 2], th=11)
    for r in range(12): R = 40 + 86 * r; k = max(5, round(math.tau * R / 94)); [fill(w, q, W.unit(P(0.14 * math.sin(n * 2.1 + r), 1, 0.14 * math.cos(n * 1.7 - r))), P(-math.sin(a), 0, math.cos(a)), (80, 12, math.tau * R / k * 0.88), W.BLUE if (5 * n + r) % 17 == 0 else TREE if (n + r) % 3 == 0 else HUT if (n * r) % 4 else SNAKE, PT_, 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY - 6 + 14 * math.sin(n + r), math.sin(a) * R)] if np.linalg.norm(q) < 1102]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had got a forked stick and he had tins all over him", "that is his hut and it was nearly his", "and there were some more that he had not got yet")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "snake": eye([0, 150, -1950], [0, 0, 0], 82),
    "man": eye([500, -200, -1850], [190, -500, -740], 46),
    "hut": eye([-950, -250, -1700], [-500, -580, -480], 46),
}
PARTS = {"nucleus": "Molecule", "membrane": "Birdcages", "cytoplasm": ("Leaf", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Chestnut", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Daffodil", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Kingfisher", "Time", 3), ("Sunbittern", "Mass", 4), ("Macrochelys", "Charge", 4), ("TreeFrog", "Space", 4), ("Poodle", "Charge", 4))]
HIVES = []
