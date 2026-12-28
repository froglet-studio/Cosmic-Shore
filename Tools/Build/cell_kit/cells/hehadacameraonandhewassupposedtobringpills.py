"""Smile. No, not you, you are too low. Him.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadacameraonandhewassupposedtobringpills"
SEED = 3980
NAME = "The Pigeon Took a Picture and You Can See His Wings In It"
DESCRIPTION = "It is a pigeon and it has got a camera on. And there was a man who had a chemist's shop, and his pigeons used to bring him the prescriptions. And one of them was gone for a month and it came back fat. And he wanted to know where it had been. And so he made a tiny little camera, with a little tiny harness, and it went on its tummy. And it went click all by itself, every half a minute. And he got the pictures, and it was all roofs, and a castle, and the ends of his wings, at the edge. And the postmen thought that he had made it up. And he had a cart that was painted, it was the darkroom and the pigeon house, because pigeons will come back to a house that has moved, if you show them. And he sold the pictures on postcards. And nobody ever found out who had been feeding it."
SUBJECT = "Julius Neubronner, pigeon photography 1907, miniature aerial camera on a breast harness, Kronberg apothecary, mobile dovecote"
ORIGIN = {
    "maker": "a pigeon, he has been somewhere nice",
    "today": "hold still, no, look up, no, that is your wing",
    "needs": "some corn, somebody else has been giving him cake",
}
ROOF, PIGEON, HARNESS = W.TEAMS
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
    # that is him, he is coming straight at you, and the core is the camera, it is on his tummy
    PP = "he had a tiny camera on and it went click by itself"; FY = -800
    for r in range(11):
        ph = math.radians(-72 + 14.4 * r); 
        for n in range(max(6, round(math.tau * 505 * math.cos(ph) / 86))):
            k = max(6, round(math.tau * 505 * math.cos(ph) / 86)); a = math.tau * (n + 0.5 * (r % 2)) / k; d = P(math.cos(a) * math.cos(ph), math.sin(ph), math.sin(a) * math.cos(ph)); q = P(d[0] * 500, d[1] * 540 + 10, d[2] * 500 + 40)
            if np.linalg.norm(q) < 474: q = q * 482 / np.linalg.norm(q)
            if d[2] < -0.25 and math.hypot(q[0], q[1]) < 400: continue
            fill(w, q, W.unit(d + UP * 0.35), W.unit(np.cross(np.cross(d, UP), d) + P(0.001, 0, 0)), (83, 11, 86), W.BLUE if (2 * n + 3 * r) % 11 == 0 else PIGEON, PP, 446, 1130)
    for n in range(30): b = math.tau * n / 30; [fill(w, P(math.cos(b) * R, math.sin(b) * R, z), W.unit(P(math.cos(b) * 0.4, math.sin(b) * 0.4, -1)), P(-math.sin(b), math.cos(b), 0), (t_, 30, math.tau * R / 30 * 0.9), C if n % s_ else W.BLUE, "that is the camera and those are the straps", 446, 1130) for (R, z, t_, C, s_) in ((424, -430, 40, HARNESS, 5), (468, -400, 40, ROOF, 3))]
    for e in (-1, 1):
        for g in (-1, 1): [fill(w, P(e * (360 + 40 * i), g * (330 + 44 * i), -330 + 74 * i), W.unit(P(e, g, -0.6)), W.unit(P(e, g, 1.4)), (62, 17, 84), W.BLUE if i == 2 else HARNESS, "that is the camera and those are the straps", 446, 1130) for i in range(5) if np.linalg.norm(P(e * (360 + 40 * i), g * (330 + 44 * i), -330 + 74 * i)) > 500]
    # those are his wings, they are in the picture as well
    for e in (-1, 1):
        for i in range(13):
            t = i / 12; base = P(e * (440 + 440 * t), 330 + 330 * t, -300 + 130 * t)
            for m in range(6):
                L = 84; q = base + P(e * 34 * m * t, -m * 82 * (1 - 0.10 * t), 16 * m); 
                if np.linalg.norm(q) < 490 or np.linalg.norm(q) > 1090: continue
                fill(w, q, W.unit(P(0.2 * e, 0.35, -1)), W.unit(P(e * 0.55 * t, -1, 0.35)), (45 if i else 60, 11, L), W.BLUE if (m == 3 or (i + m) % 9 == 0) else HARNESS if m == 5 else PIGEON, "you could see the ends of his wings in the picture", 446, 1130)
    H = P(0, 670, -170); tube(w, [P(0, 520, -40), P(0, 610, -110)], [170, 140], PIGEON, PP, 15, 58, lambda t, k: ROOF if k % 2 else HARNESS); ball(H, P(116, 116, 118), PIGEON, PP, 44, 14); [fill(w, H + P(0, -14 - 6 * m, -124 - 40 * m), W.unit(P(0, 1, -0.4)), Z, (46 - 13 * m, 34 - 8 * m, 42), W.BLUE if m == 0 else HARNESS, PP, 446, 1130) for m in range(3)]; [ball(H + P(e * 74, 24, -84), P(27, 29, 22), HARNESS, PP, 20, 13) for e in (-1, 1)]; [ball(H + P(e * 82, 24, -104), P(12, 13, 11), ROOF, PP, 12, 12) for e in (-1, 1)]
    for e in (-1, 1): tube(w, [P(e * 170, -500, -60), P(e * 180, -580, -100)], [34, 24], HARNESS, PP, 7, 44); [fill(w, P(e * 180 + (g - 1) * 34, -606, -140 - 10 * (g == 1)), UP, W.unit(P((g - 1) * 0.6, -0.3, -1)), (18, 18, 74), W.BLUE if g == 1 else HARNESS, PP, 446, 1130) for g in range(3)]
    # and that is what he saw, it is all roofs, and there is the castle
    for i in range(34):
        a = i * W.GOLDEN; R = 260 + 640 * math.sqrt((i + 0.5) / 34); o = P(math.cos(a) * R, FY + 70 + 40 * (i % 3), math.sin(a) * R)
        if np.linalg.norm(o) > 1030 or np.linalg.norm(o - P(-540, FY, -430)) < 230: continue
        an = i * 1.3; u = P(math.cos(an), 0, math.sin(an)); v = P(-math.sin(an), 0, math.cos(an)); C = (ROOF, HARNESS, ROOF)[i % 3]
        [fill(w, o + u * e * 50 + UP * 10, W.unit(u * e + UP * 0.9), v, (90, 15, 120), W.BLUE if (i + e) % 5 == 0 else C, "it was all roofs and he had never seen the tops before", 446, 1130) for e in (-1, 1)]; [fill(w, o + n_ * 62 - UP * 62, n_, UP, (92, 15, 84), W.BLUE if (i % 4) == 0 else PIGEON if i % 2 else HARNESS, "it was all roofs and he had never seen the tops before", 446, 1130) for n_ in (v, -v)]; fill(w, o + v * 26 + UP * 76, u, UP, (30, 30, 50), ROOF if C is not ROOF else HARNESS, "it was all roofs and he had never seen the tops before", 446, 1130)
    o = P(-540, FY + 20, -430); [fill(w, o + P(cx, 40 + 66 * m, cz) + P(math.cos(b), 0, math.sin(b)) * 58, P(math.cos(b), 0, math.sin(b)), UP, (40, 15, 62), W.BLUE if (n + m) % 6 == 0 else ROOF if m == ht else HARNESS, "and that is the castle", 446, 1130) for (cx, cz, ht) in ((-90, 0, 3), (90, 0, 3), (0, 70, 5)) for m in range(ht + 1) for n in range(8) for b in [math.tau * n / 8]]
    # that is his house, it has got wheels, and that is the man, and he is looking up
    o = P(430, FY + 160, -640); [fill(w, o + n_ * H_ + s_ * (i - (k - 1) / 2) * 76 + UP * (72 * m), n_, UP, (71, 17, 67), W.BLUE if m == 1 and i % 2 else (HARNESS if (i + m) % 2 else ROOF), "it had got wheels on and they always found it", 446, 1130) for (n_, s_, H_, k) in ((-Z, X, 80, 4), (Z, X, 80, 4), (X, Z, 156, 2), (-X, Z, 156, 2)) for i in range(k) for m in range(3)]; [fill(w, o + P((i - 1.5) * 80, 200 + 14, e * 44), W.unit(P(0, 1, 0.5 * e)), X, (100, 15, 75), W.BLUE if i % 2 else ROOF, "it had got wheels on and they always found it", 446, 1130) for i in range(4) for e in (-1, 1)]; [fill(w, o + P(ex_ * 110 + math.cos(b) * 62, -84 + math.sin(b) * 62, -112), P(math.cos(b), math.sin(b), 0), P(-math.sin(b), math.cos(b), 0), (24, 18, 33), W.BLUE if n % 4 == 0 else HARNESS, "it had got wheels on and they always found it", 446, 1130) for ex_ in (-1, 1) for n in range(11) for b in [math.tau * n / 11]]
    c = P(70, FY + 14, -780); f = W.unit(P(-0.3, 0, 0.9)); man(w, c, UP, f, HARNESS, 1.75, ((0.9, 2.8), (0.6, 2.6)), 0.1, part="he wanted to know where they had been"); hd(c + UP * 343, 50, W.unit(f + UP), W.BLUE, ROOF, "he wanted to know where they had been", False)
    for i in range(6): a = i * W.GOLDEN + 0.6; q = P(math.cos(a) * 800, 330 + 90 * math.sin(i * 2), 200 + math.sin(a) * 420); f = W.unit(P(-0.4 * math.cos(i), 0, -1)); s_ = P(-f[2], 0, f[0]); (ball(q, P(50, 44, 74), PIGEON, "and there were the other ones and they were jealous", 27, 13), ball(q + f * 78 + UP * 32, P(27, 27, 28), HARNESS, "and there were the other ones and they were jealous", 20, 12), [fill(w, q + s_ * e * (64 + 54 * g) + UP * (26 + 22 * g), W.unit(UP - s_ * e * 0.4), W.unit(f + s_ * e * 0.4), (50, 12, 84 - 20 * g), W.BLUE if g else PIGEON, "and there were the other ones and they were jealous", 446, 1130) for e in (-1, 1) for g in range(2)]) if np.linalg.norm(q) < 980 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "you could see the ends of his wings in the picture", "it had got wheels on and they always found it", "that is the camera and those are the straps", "he wanted to know where they had been")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pigeon": eye([200, 100, -1950], [0, 20, 0], 78),
    "cart": eye([350, -300, -1950], [250, -620, -680], 42),
    "town": eye([-900, 900, -1400], [0, -350, 0], 58),
}
PARTS = {"nucleus": "Lightship", "membrane": "Compasses", "cytoplasm": ("Feather", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "SpiderPlant", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Macroglossum", "Mass", 4), ("SugarGlider", "Space", 3), ("Rhamphorhynchus", "Charge", 4), ("Samara", "Space", 5), ("Owlfly", "Time", 4))]
HIVES = []
