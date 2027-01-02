"""You are the new ones. Do not look at my face, you will not see it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hepushedapramandnobodywastoseehisface"
SEED = 3956
NAME = "He Had to Go Round the World in a Helmet and Get Married"
DESCRIPTION = "It is a man in an iron helmet and he is pushing a pram. And there were two very rich men, and they had a bet, and one said that nobody could go round the world and never be seen. And so he said, I will. And he had to have a knight's helmet on, and he had to push a pram, and he had to pay for it all by selling postcards of himself. And he had only got a pound, and he was allowed one pair of pants. And he had to find a wife, on the way, and she was not allowed to see him. And two hundred ladies wrote to him. And he sold a postcard to the king. And a lady hid under his bed to have a look. And he had only got six more countries to do, he said, and there was a war. And some people think that he only went to Kent."
SUBJECT = "Harry Bensley, the Man in the Iron Mask walk around the world with a perambulator, 1908, wager, postcards"
ORIGIN = {
    "maker": "a man in a helmet, it is a secret who",
    "today": "good morning, would you like a postcard, they are a penny",
    "needs": "a sandwich, he has to push it up under",
}
HELM, PRAM, CARD = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # it is his helmet, and nobody is allowed to see in, and the core is his face, do not look
    PH = "it was a knight's helmet and he was not allowed to take it off"
    for r in range(15):
        y = -470 + 82 * r; R = (500, 520, 535, 545, 550, 550, 550, 548, 540, 525, 500, 455, 385, 290, 170)[r]; k = round(math.tau * R / 90)
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; d = P(math.cos(a), 0, math.sin(a)); q = P(d[0] * R, y + 30, d[2] * R * 1.04)
            if np.linalg.norm(q) < 468: q = q * 480 / np.linalg.norm(q)
            if d[2] < -0.15 and -330 < q[1] < 330 and abs(q[0]) < 440: continue
            fill(w, q, W.unit(P(d[0], (r - 6) * 0.11 if r > 8 else 0.0, d[2])), UP, (math.tau * R / k * 0.97, 13, 78), W.BLUE if (2 * n + 3 * r) % 13 == 0 else CARD if r in (0, 1) else HELM, PH, 446, 1130)
    # that is the bit that goes up and down, it has got bars, and he can see out, but you cannot see in
    for i in range(9):
        x = -400 + 100 * i; 
        for m in range(8): y = -290 + 83 * m; z = -math.sqrt(max(0, 640 ** 2 - x * x * 1.05 - 0.30 * y * y)); q = P(x, y, z); fill(w, q, W.unit(q), UP, (27, 31, 77), W.BLUE if (i + m) % 5 == 0 else HELM, "he could see out and you could not see in", 446, 1130)
    for y in (-330, 365): [fill(w, P(math.sin(a) * 600, y, -math.cos(a) * 570), P(math.sin(a), 0, -math.cos(a)), UP, (76, 34, 62), W.BLUE if n % 4 == 0 else CARD, "he could see out and you could not see in", 446, 1130) for n in range(17) for a in [math.radians(-64 + 8 * n)]]
    for e in (-1, 1): c = P(e * 590, 20, -120); [fill(w, c + P(0, math.cos(b) * R, math.sin(b) * R), X * e, P(0, math.cos(b), math.sin(b)), (math.tau * R / k * 0.88, 26, 44), W.BLUE if R < 40 else CARD, "he could see out and you could not see in", 446, 1130) for (R, k) in ((24, 4), (72, 10)) for n in range(k) for b in [math.tau * n / k]]
    # and there is a feather on the top, it is for looking smart
    for i in range(20):
        t = i / 19; q = P(0, 760 + 190 * math.sin(math.pi * t * 0.9), -130 + 760 * t - 60); 
        for e in (-2, -1, 0, 1, 2): p_ = q + P(e * 44, -abs(e) * 24, 26 * abs(e)); (fill(w, p_, W.unit(P(0.4 * e, 1, 0.4 * (t - 0.4))), W.unit(P(e * 0.7, -0.2, 1)), (30, 12, 74), W.BLUE if e == 0 else PRAM if i % 4 else CARD, "and it had a feather on so that he looked smart", 446, 1130) if np.linalg.norm(p_) < 1095 else None)
    # that is the pram, and that is him pushing it, and there is not a baby
    FY = -780; c = P(150, FY + 190, -700); PP = "he had to push a pram and there was not a baby in it"
    for i in range(9):
        x = -150 + 37 * i
        for n in range(9): b = math.pi + math.pi * n / 8; hw = 96 * math.sqrt(max(0.1, 1 - (x / 190) ** 2)); fill(w, c + P(x, math.sin(b) * 100 + 34, math.cos(b) * hw), W.unit(P(0, math.sin(b), math.cos(b))), X, (36, 13, 34), W.BLUE if (n + i) % 6 == 0 else PRAM, PP, 446, 1130)
    for i in range(6): a = math.radians(0 + 25 * i); [fill(w, c + P(70 + math.cos(a) * 112, 40 + math.sin(a) * 124, (j_ - 1) * 62), P(math.cos(a), math.sin(a), 0), Z, (50, 13, 57), W.BLUE if i % 2 and j_ == 1 else PRAM, PP, 446, 1130) for j_ in range(3)]
    for (wx, e) in ((-100, -1), (100, -1), (-100, 1), (100, 1)):
        o = c + P(wx, -118, e * 84); [fill(w, o + P(math.cos(b), math.sin(b), 0) * 58, P(math.cos(b), math.sin(b), 0), P(-math.sin(b), math.cos(b), 0), (17, 13, 31), HELM, PP, 446, 1130) for b in [math.tau * n / 11 for n in range(11)]]; [fill(w, o + P(math.cos(b), math.sin(b), 0) * 26, Z, P(math.cos(b), math.sin(b), 0), (13, 13, 44), CARD, PP, 446, 1130) for b in [math.tau * n / 5 for n in range(5)]]
    rod(c + P(-160, 60, 0), c + P(-270, 120, 0), 22, HELM, PP, 40)
    c = P(-250, FY + 16, -700); f = X; man(w, c, UP, f, PRAM, 1.75, ((0.95, 1.6), (0.95, 1.5)), 0.6, part="he could not be seen by anybody at all"); h = c + UP * 343; [fill(w, h + UP * (-34 + 34 * g) + P(math.cos(b), 0, math.sin(b)) * (56, 60, 52, 32)[g], W.unit(P(math.cos(b), (0, 0, 0.3, 1.2)[g], math.sin(b))), UP, (math.tau * (56, 60, 52, 32)[g] / 9 * 0.9, 15, 32), CARD if g == 1 and abs(math.cos(b) - 1) < 0.5 else W.BLUE if (n + g) % 4 == 0 else HELM, "he could not be seen by anybody at all", 446, 1130) for g in range(4) for n in range(9) for b in [math.tau * n / 9]]
    # those are the ladies, two hundred of them wrote, and one of them is under the bed
    for i in range(12):
        a = math.radians(4 + 172 * i / 11); d = P(math.cos(a), 0, math.sin(a)); c = d * (690 + 60 * (i % 2)) + UP * (FY + 14); f = -d; C = (PRAM, CARD)[i % 2]
        [fill(w, c + UP * (30 + 54 * m) + P(math.cos(b), 0, math.sin(b)) * (90 - 22 * m), W.unit(P(math.cos(b), 0.4, math.sin(b))), UP, (math.tau * (90 - 22 * m) / 8 * 0.9, 13, 52), W.BLUE if (n + m) % 5 == 0 else C, "two hundred ladies wrote to him and they had not even seen him", 446, 1130) for m in range(3) for n in range(8) for b in [math.tau * n / 8]]; hd(c + UP * 228, 42, f, W.BLUE, HELM, "two hundred ladies wrote to him and they had not even seen him", True); fill(w, c + UP * 160 - d * 84, W.unit(-d + UP * 0.6), UP, (70, 13, 50), CARD if C is PRAM else PRAM, "two hundred ladies wrote to him and they had not even seen him", 446, 1130)
    # and that is all of the postcards, they are of him, and he had to pay for it with those
    for i in range(44):
        a = i * W.GOLDEN; y = -520 + 1200 * ((i * 0.618) % 1); R = 730 + 230 * ((i * 0.7549) % 1); q = P(math.cos(a) * R, y, math.sin(a) * R)
        if np.linalg.norm(q) > 1070 or (q[2] < -300 and abs(q[0]) < 470): continue
        n_ = W.unit(P(-q[0], 100 * math.sin(i), -q[2]) * (1 if i % 2 else 1)); s_ = W.unit(np.cross(UP, n_)); u = np.cross(n_, s_); [fill(w, q + s_ * (g - 0.5) * 62 + u * (v - 0.5) * 52, n_, s_, (47, 13, 57), HELM if (g, v) == (0, 1) else W.BLUE if (g + v) % 2 else CARD, "he sold postcards and they were all of him", 446, 1130) for g in range(2) for v in range(2)]
    # it is the world, and that is the way that he went, or he only went to Kent
    for r in range(11):
        R = 50 + 88 * r; k = max(6, round(math.tau * R / 96))
        for n in range(k): a = math.tau * n / k; q = P(math.cos(a) * R, FY - 14, math.sin(a) * R); ld = math.sin(a * 3 + 1.1 * math.sin(R / 170)) + 0.7 * math.sin(R / 120 + a) > 0.35; (fill(w, q + UP * (15 if ld else 0), UP, P(-math.sin(a), 0, math.cos(a)), (82, 12, math.tau * R / k * 0.9), W.BLUE if (n + r) % 9 == 0 else PRAM if ld and q[2] > -380 else CARD if ld or (n + r) % 2 else HELM, "it was all round the world and it was on foot", 446, 1130) if np.linalg.norm(q) < 1112 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he could not be seen by anybody at all", "he had to push a pram and there was not a baby in it", "he could see out and you could not see in", "he sold postcards and they were all of him")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "helmet": eye([300, 300, -1950], [0, 60, 0], 70),
    "pram": eye([150, -200, -1850], [-40, -580, -690], 42),
    "ladies": eye([700, 700, -1500], [0, -100, 0], 64),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Tracery", "cytoplasm": ("Button", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Whale", "Mass", 2), ("Earwig", "Time", 4), ("Deinopis", "Charge", 4), ("Corgi", "Space", 4), ("Tomopteris", "Charge", 4))]
HIVES = []
