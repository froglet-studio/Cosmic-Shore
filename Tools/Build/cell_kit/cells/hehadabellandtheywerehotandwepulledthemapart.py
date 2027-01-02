"""Can you hear that? That is him. Quick, get a plate.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadabellandtheywerehotandwepulledthemapart"
SEED = 3981
NAME = "He Walked About with Our Tea on His Head and Rang a Bell"
DESCRIPTION = "It is a man and he has got a tray on his head, and there is a cloth on it, and they are still hot. And he came at four o'clock, when it was getting dark. And you heard the bell. And everybody ran out with a plate. And they were a halfpenny each. And you had to toast them on both sides, and you were not allowed to cut them, you had to pull them apart. And if it was raining he had a bit of oilcloth. And some people did not like the bell, they were trying to have a nap, and so they made a law, and he was not allowed to ring it. And he still did. And he had a green apron. And there was one who did it for so long that his head went flat, he said. And yes, he did live in Drury Lane, one of them."
SUBJECT = "The muffin man, London street seller, green baize cloth, handbell banned by Act 1840, Drury Lane, tea time"
ORIGIN = {
    "maker": "a man with a tray, he can not look up",
    "today": "ding a ling, get a plate, get a plate",
    "needs": "one with butter on, do not cut it, pull it",
}
MUFFIN, APRON, BRICK = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # that is his head, no, the core is his head, and that is the tray, and he does not hold on
    PT_ = "it was on his head and he did not hold on"; TY = 490; FY = -800; UQ = W.unit(P(0, 1, -0.36)); TL = lambda p: P(p[0], p[1] + 0.36 * p[2], p[2])
    for r in range(9):
        R = 40 + 82 * r; k = max(5, round(math.tau * R / 88)); [fill(w, TL(P(math.cos(a) * R, TY, math.sin(a) * R * 0.86)), UQ, P(-math.sin(a), 0, math.cos(a)), (77, 10, math.tau * R / k * 0.88), W.BLUE if (n + 2 * r) % 9 == 0 else BRICK, PT_, 446, 1130) for n in range(k) for a in [math.tau * n / k]]
    for n in range(46): a = math.tau * n / 46; fill(w, TL(P(math.cos(a) * 742, TY + 26, math.sin(a) * 742 * 0.86)), P(math.cos(a), 0, math.sin(a)), UQ, (math.tau * 720 / 46 * 0.9, 17, 78), W.BLUE if n % 6 == 0 else BRICK, PT_, 446, 1130)
    # and those are them, they are hot, and there is a cloth
    lay = [(TL(P(math.cos(b) * R, TY + 60 + 74 * m, math.sin(b) * R * 0.86)), (m + n) % 4) for (m, R, k) in ((0, 620, 17), (0, 440, 12), (0, 260, 7), (1, 520, 14), (1, 320, 9), (2, 400, 10), (2, 190, 5), (3, 250, 6), (4, 90, 3)) for n in range(k) for b in [math.tau * n / k + m * 0.3]]
    for (q, g) in lay:
        if np.linalg.norm(q) > 1040: continue
        [fill(w, q + P(math.cos(b), 0, math.sin(b)) * 58, P(math.cos(b), 0, math.sin(b)), UP, (40, 14, 48), W.BLUE, "they were hot and there was a cloth on them", 446, 1130) if (n + g) % 4 == 0 else fill(w, q + P(math.cos(b), 0, math.sin(b)) * 58, P(math.cos(b), 0, math.sin(b)), UP, (40, 14, 48), MUFFIN, "they were hot and there was a cloth on them", 446, 1130) for n in range(8) for b in [math.tau * n / 8]]; [fill(w, q + UP * 32 + P(math.cos(b), 0, math.sin(b)) * 26, UP, P(math.cos(b), 0, math.sin(b)), (44, 14, 46), W.BLUE if n == 0 and g == 1 else MUFFIN, "they were hot and there was a cloth on them", 446, 1130) for n in range(4) for b in [math.tau * n / 4]]
    for i in range(13):
        for m in range(8): q = P(330 - 94 * m + 4 * i, 940 - 62 * max(0, i - 5) - 6 * (m - 3.5) ** 2 + 14 * math.sin(i * 1.1), 40 + 62 * i); (fill(w, q, W.unit(P(0.2 * math.cos(i), 1, 0.35)), Z, (92, 12, 62), W.BLUE if (i + m) % 2 else APRON, "they were hot and there was a cloth on them", 446, 1130) if np.linalg.norm(q) < 1090 and i < 11 else None)
    # there are his eyes, and his moustache, and his scarf, and his apron, it is a green one
    PM = "he came at four o'clock when it was getting dark"
    for e in (-1, 1): ball(P(e * 136, 96, -482), P(48, 34, 24), APRON, PM, 25, 13); ball(P(e * 136, 92, -508), P(18, 20, 15), MUFFIN, PM, 15, 12); [fill(w, P(e * (46 + 62 * g), -96 - 14 * g * g + 26 * (g == 3), -506 + 12 * g), W.unit(P(0.2 * e, 0.1, -1)), W.unit(P(e, -0.45 * g + 0.2 + 1.0 * (g == 3), 0)), (56 - 9 * g, 26, 68), W.BLUE if g == 3 else BRICK, PM, 446, 1130) for g in range(4)]
    for r in range(3): R = 440 + 26 * r; [fill(w, P(math.cos(a) * R, -330 - 72 * r + 14 * math.sin(a * 5), math.sin(a) * R), W.unit(P(math.cos(a), -0.5 + 0.5 * r, math.sin(a))), P(-math.sin(a), 0, math.cos(a)), (77, 26, math.tau * R / 32 * 0.92), W.BLUE if (n + r) % 4 == 0 else MUFFIN if (n + r) % 4 == 2 else BRICK, PM, 446, 1130) for n in range(32) for a in [math.tau * n / 32] if np.linalg.norm(P(math.cos(a) * R, -330 - 72 * r, math.sin(a) * R)) > 480]
    for r in range(4): R = 540 + 34 * r; k = round(math.tau * R / 90); [fill(w, q, W.unit(P(math.cos(a), 0.4, math.sin(a))), UP, (math.tau * R / k * 0.94, 15, 78), W.BLUE if (n + 2 * r) % 9 == 0 else APRON if math.sin(a) < -0.45 else BRICK, "he had a green apron on", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, -520 - 76 * r, math.sin(a) * R)] if np.linalg.norm(q) < 1090]
    # and that is his bell, ding a ling a ling
    o = P(700, -60, -470); ax = W.unit(P(0.35, 1, 0)); u, v = W.tangent_pair(ax); [fill(w, o + ax * (150 - 58 * m) + (u * math.cos(b) + v * math.sin(b)) * R, W.unit(u * math.cos(b) + v * math.sin(b) + ax * 0.3), ax, (math.tau * R / k * 0.88, 14, 55), W.BLUE if (n + m) % 6 == 0 else MUFFIN if m == 4 else APRON, "and he rang his bell and they made a law about it", 446, 1130) for (m, (R, k)) in enumerate(((46, 7), (84, 11), (104, 13), (120, 15), (152, 17))) for n in range(k) for b in [math.tau * n / k]]; ball(o - ax * 120, P(36, 36, 36), BRICK, "and he rang his bell and they made a law about it", 22, 12); rod(o + ax * 170, o + ax * 300, 40, BRICK, "and he rang his bell and they made a law about it", 40, 3); [fill(w, o + (X * math.cos(b) + UP * math.sin(b)) * (230 + 50 * g), W.unit(X * math.cos(b) + UP * math.sin(b)), -X * math.sin(b) + UP * math.cos(b), (14, 14, 84), W.BLUE if g else MUFFIN, "and he rang his bell and they made a law about it", 446, 1130) for g in range(2) for b in (-0.5, -0.1, 0.3, 2.7, 3.1, 3.5) if np.linalg.norm(o + (X * math.cos(b) + UP * math.sin(b)) * (230 + 50 * g)) < 1080 and np.linalg.norm(o + (X * math.cos(b) + UP * math.sin(b)) * (230 + 50 * g)) > 490]
    # they are all coming out, with a plate, from all of the doors
    for i in range(9):
        a = math.radians(-150 + 37 * i); d = P(math.cos(a), 0, math.sin(a)); T = P(-math.sin(a), 0, math.cos(a)); o = d * 900 + UP * FY
        [fill(w, o + T * (g - 1) * 84 + UP * (44 + 82 * m), -d, UP, (79, 21, 77), W.BLUE if g != 1 and m in (2,) else APRON if g == 1 and m < 3 else BRICK, "everybody ran out with a plate", 446, 1130) for g in range(3) for m in range(5 if i % 2 else 4) if np.linalg.norm(o + UP * (44 + 82 * m)) < 1090 and not (g == 1 and m < 2 and i % 2)]
        c = d * 760 + UP * (FY + 14); C = (MUFFIN, APRON, BRICK)[i % 3]; k = 1.15 if i % 3 == 0 else 1.5; man(w, c, UP, -d, C, k, ((1.0, 1.7), (1.0, 1.7)), 0.5, part="everybody ran out with a plate"); hd(c + UP * 196 * k, 28 * k + 4, W.unit(-d + UP * 0.7), W.BLUE, (APRON, BRICK, MUFFIN)[i % 3], "everybody ran out with a plate", i % 2 == 0); disc(c + UP * 142 * k - d * 92, UP, 46, W.BLUE, "everybody ran out with a plate", 28, 14)
    for r in range(11): R = 50 + 88 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, W.unit(P(0.1 * math.sin(n * 2.1), 1, 0.1 * math.cos(n * 1.7 + r))), P(-math.sin(a), 0, math.cos(a)), (82, 12, math.tau * R / k * 0.9), W.BLUE if (n * 2 + r) % 7 == 0 else BRICK if (n + r) % 2 else APRON, "it was foggy and you could smell them coming", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY - 6, math.sin(a) * R)] if np.linalg.norm(q) < 1108]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and he rang his bell and they made a law about it", "everybody ran out with a plate", "he came at four o'clock when it was getting dark")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "man": eye([200, 250, -1950], [0, 40, 0], 78),
    "bell": eye([900, 50, -1750], [560, -80, -380], 44),
    "doors": eye([-700, 300, -1700], [0, -480, 0], 58),
}
PARTS = {"nucleus": "Lightship", "membrane": "Gaslights", "cytoplasm": ("Ash", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Artichoke", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Zebra", "Mass", 2), ("Parasaurolophus", "Space", 2), ("Lion", "Mass", 2), ("ViolinBeetle", "Time", 4), ("Elephant", "Charge", 2))]
HIVES = []
