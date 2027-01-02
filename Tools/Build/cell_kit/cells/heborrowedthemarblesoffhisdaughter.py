"""That was nine, mind the washing.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "heborrowedthemarblesoffhisdaughter"
SEED = 3848
NAME = "He Bounced Her Marbles Off the Bath in the Garden"
DESCRIPTION = "It is a tin bath and it is on the grass, and there is a string across it. Barnes Wallis, in Surrey. It was in April in 1942, and there was a war, and there was a big wall with a lake behind it. And you could not hit it from up there. You could not put it in the lake, there were nets. And he remembered that when you are at the seaside, and you throw a flat stone, it goes along the top. So he went in the garden. And he said to Elisabeth, can I borrow your marbles. And there was a bath, it was the one for the washing, and he had made a sort of a catapult, and he put it on a table, and he fired one. And it hopped. And there were four children there and they all had a job. One of them had the string, and she moved it up and down, to see how high it was hopping. And one of them went and got them out of the flower bed. And one of them wrote it down. And it did not always do it, and then he had a look at it, and it was better if it was going round backwards. And they wrote on the paper that it was nine. And nobody was allowed to say. They all knew and they never told anybody at school. And he did not give her the marbles back until she asked."
SUBJECT = "barnes wallis skimming marbles over a tin bath at effingham 1942, bouncing bomb experiment, his children helping"
ORIGIN = {
    "maker": "a man in Surrey who had borrowed his daughter's marbles",
    "today": "that was nine, mind the washing",
    "needs": "the marbles, when he has finished",
}
MARBLE, WATER, GARDEN = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # it is one of hers, and it has got a twist in it, and it is going round backwards
    ax = W.unit(P(1, 0.25, 0.3)); a0 = W.unit(np.cross(ax, UP)); b0 = np.cross(ax, a0)
    for s in range(4):
        C = (MARBLE, W.BLUE, WATER, MARBLE)[s]
        for i in range(26):
            u = (i + 0.5) / 26; la = -1.25 + 2.5 * u; 
            for j_ in range(3): lo = math.tau * s / 4 + 2.6 * u + (j_ - 1) * 0.15; d = ax * math.sin(la) + (a0 * math.cos(lo) + b0 * math.sin(lo)) * math.cos(la); la2 = la + 0.02; d2 = ax * math.sin(la2) + (a0 * math.cos(lo + 0.0208) + b0 * math.sin(lo + 0.0208)) * math.cos(la2); al = W.unit(d2 - d); fill(w, d * 474, d, al, (474 * 0.15 * 0.9 * max(math.cos(la), 0.35), 15, 474 * 2.5 / 26 * (1 + 0.4 * math.cos(la)) * 0.9), C, "it was one of her marbles", 446, 1130)
    # it hopped, and it hopped, and it hopped
    xs = [-930, -640, -380, -130, 100, 320, 530]; BY = -560; BZ = -520
    for h_ in range(6):
        x0, x1 = xs[h_], xs[h_ + 1]; H = 400 - 46 * h_; n = 9
        for i in range(n): t = (i + 0.5) / n; q = P(x0 + (x1 - x0) * t, BY + 4 * H * t * (1 - t), BZ + 40 * h_); dx = W.unit(P(x1 - x0, 4 * H * (1 - 2 * t), 0)); fill(w, q, W.unit(np.cross(dx, Z)), dx, (38, 26, (x1 - x0) / n * 0.8), W.BLUE if i % 3 == 1 else MARBLE, "it hopped", 446, 1130) if 450 < np.linalg.norm(q) < 1130 else None
        if h_ < 5: [fill(w, P(x1, BY - 30, BZ + 40 * h_) + P(math.cos(a), 0, math.sin(a)) * 46 + UP * 22, W.unit(P(math.cos(a), 0.3, math.sin(a))), W.unit(P(math.cos(a) * 0.5, 1, math.sin(a) * 0.5)), (24, 9, 54), WATER, "it hopped", 446, 1130) for a in [math.tau * k / 8 for k in range(8)]]
    ball(P(215, BY + 130, BZ + 180), P(46, 46, 46), MARBLE, "it hopped", 23, 13)
    # it is the bath for the washing, and it is tin
    for i in range(44):
        a = math.tau * i / 44; ex = lambda k, b=a: P(math.cos(b) * 690 * k - 30, 0, math.sin(b) * 330 * k - 420); L = np.linalg.norm(ex(1, a + math.tau / 44) - ex(1)); t_ = W.unit(ex(1, a + 0.02) - ex(1, a - 0.02)); o_ = W.unit(np.cross(UP, t_)) * -1; o_ = o_ if o_ @ P(math.cos(a), 0, math.sin(a)) > 0 else -o_
        for m in range(4): q = ex(0.84 + 0.05 * m) + UP * (-780 + 58 * m); (fill(w, q, W.unit(o_ - UP * 0.35), t_, (55, 12, L * (0.84 + 0.05 * m) * 0.93), W.BLUE if m == 3 and i % 2 or (i + 3 * m) % 11 == 0 else GARDEN, "it was the bath for the washing", 446, 1130) if 450 < np.linalg.norm(q) < 1130 else None)
        q = ex(1.03) + UP * -556; (fill(w, q, W.unit(UP + o_ * 0.4), t_, (36, 20, L * 1.02 * 0.93), GARDEN, "it was the bath for the washing", 446, 1130) if 450 < np.linalg.norm(q) < 1130 else None)
    for i in range(15):
        for r in range(7): x = -620 + 84 * i; z = -660 + 80 * r; ins = ((x + 30) / 640) ** 2 + ((z + 420) / 290) ** 2 < 1; q = P(x, -612 + 9 * math.sin(i * 1.1 + r), z); (fill(w, q, W.unit(P(0.12 * math.cos(i * 1.1 + r), 1, 0)), X, (75, 9, 79), W.BLUE if (i + 2 * r) % 5 == 0 else WATER, "it was full of water", 446, 1130) if ins and 450 < np.linalg.norm(q) < 1130 else None)
    # it is on the grass
    for r in range(6):
        R = 130 + 106 * r; k = max(8, round(math.tau * R / 106)); [fill(w, P(math.cos(a) * R, -845, math.sin(a) * R - 40), UP, P(-math.sin(a), 0, math.cos(a)), (98, 9, math.tau * R / k * 0.9), W.BLUE if (n + r) % 7 == 0 else GARDEN if r % 2 else MARBLE, "he went in the garden", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if np.linalg.norm(P(math.cos(a) * R, -845, math.sin(a) * R - 40)) < 1115]
    # they all had a job
    def kid(c, f, C, k, ar, part, long_): man(w, c, UP, W.unit(f), C, k, ar, 0.1, part=part); hd(c + UP * 196 * k, 32, W.unit(f), W.BLUE, C, part, long_)
    KJ = "they all had a job"; kid(P(150, -830, -690), P(-0.2, 0, 1), MARBLE, 1.15, ((1.5, 2.3), (0.4, 0.6)), KJ, True); kid(P(430, -830, -560), P(-1, 0, 0.2), GARDEN, 1.0, ((1.4, 1.3), (1.4, 1.1)), KJ, False); kid(P(600, -830, -180), P(-0.6, 0, -1), WATER, 0.9, ((0.7, 0.4), (0.7, 0.3)), KJ, True)
    for (x, z) in ((330, -640), (330, 40)): rod(P(x, -560, z), P(x, -330, z), 17, GARDEN, "one of them had the string", 46) if np.linalg.norm(P(x, -330, z)) > 450 else None
    for i in range(13): z = -640 + 680 * i / 12; q = P(330, -350 - 34 * math.sin(math.pi * i / 12), z); (fill(w, q, UP, Z, (12, 12, 50), W.BLUE, "one of them had the string", 446, 1130) if np.linalg.norm(q) > 440 else None)
    c = P(-720, -830, -470); man(w, c, UP, P(1, 0, 0), MARBLE, 1.7, ((1.6, 1.5), (1.5, 1.2)), 0.3, part="he fired one"); hd(c + UP * 333, 46, P(1, 0, -0.3), W.BLUE, W.BLUE, "he fired one", False); g0 = c + P(150, 232, -30); rod(g0 - X * 30, g0 + X * 70, 22, GARDEN, "he fired one", 40); [rod(g0 + X * 70, g0 + X * 110 + Z * e * 56 + UP * 46, 17, GARDEN, "he fired one", 34) for e in (-1, 1)]; [rod(g0 + X * 110 + Z * e * 56 + UP * 46, g0 - X * 36 + UP * 40, 9, WATER, "he fired one", 40) for e in (-1, 1)]
    # mind the washing
    top = lambda u: P(-760 + 1500 * u, 640 - 90 * math.sin(math.pi * u), 330)
    for i in range(20): p_, q_ = top(i / 20), top((i + 1) / 20); fill(w, (p_ + q_) / 2, UP, W.unit(q_ - p_), (12, 12, np.linalg.norm(q_ - p_) * 0.94), W.BLUE, "mind the washing", 446, 1130)
    for i in range(7):
        c = top(0.10 + 0.13 * i); C = (WATER, MARBLE, GARDEN)[i % 3]
        if i % 2 == 0: [fill(w, c + P((x - 1) * 46, -34 - 50 * r, 14 * math.sin(r + i + x)), W.unit(P(0.2 * math.sin(i + x), 0.1, -1)), UP, (42, 9, 46), W.BLUE if r == 0 else C, "mind the washing", 446, 1130) for x in range(3) for r in range(4)]
        else: [fill(w, c + P(e * 26, -30 - 48 * r, 10 * r * e), -Z, UP, (36, 10, 44), W.BLUE if r == 3 else C, "mind the washing", 446, 1130) for e in (-1, 1) for r in range(4)]; [fill(w, c + P(e * 26 - 20, -216, 0), -Z, X, (28, 10, 44), C, "mind the washing", 446, 1130) for e in (-1, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it hopped", "they all had a job", "one of them had the string", "he fired one", "it was one of her marbles")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "marble": eye([0, 200, -1950], [0, 0, 0], 62),
    "bath": eye([100, -150, -1750], [0, -600, -450], 46),
    "catapult": eye([-1000, -150, -1450], [-350, -560, -480], 44),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Kites", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Daffodil", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triturus", "Mass", 4), ("Symphysodon", "Time", 4), ("Salamander", "Space", 4), ("Anhinga", "Charge", 4), ("Shoebill", "Charge", 4))]
HIVES = []
