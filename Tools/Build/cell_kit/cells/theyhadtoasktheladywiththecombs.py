"""It is a penny and you get a towel.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhadtoasktheladywiththecombs"
SEED = 3866
NAME = "It Was a Penny and You Got a Towel and He Did Your Shoes"
DESCRIPTION = "Six million people were coming to see the glass palace and somebody said where are they all going to go. The man who did the plumbing said I will do it, and they said people will not like it, and they did. It was a penny. You got a clean seat and a towel and a comb and a man did your shoes. Eight hundred thousand of them went and somebody wrote it all down. When the glass palace was moved they said now you can take those out, nobody goes to look at them, and he said leave them in. They made a thousand pounds a year. That is why your gran says that she is going to spend a penny."
SUBJECT = "George Jennings and the first public flushing toilets, monkey closets at the Great Exhibition Crystal Palace 1851, spend a penny, 827280 visitors, shoe shine and comb"
ORIGIN = {
    "maker": "George, who did the pipes",
    "today": "that is a clean one, sir",
    "needs": "a penny, it has got to be a whole one",
}
PENNY, LOO, PALACE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # there is a clean seat, and that is the core
    ax = W.unit(P(0, 0.62, -0.78)); u1 = X; v1 = W.unit(np.cross(ax, u1)) * -1
    v1 = v1 if v1[1] > 0 else -v1
    for m in range(3): [fill(w, u1 * math.cos(b) * R + v1 * math.sin(b) * R * 1.10 + ax * (60 - 5 * (m - 1) ** 2), W.unit(ax + (u1 * math.cos(b) + v1 * math.sin(b)) * (0.35 * (m - 1))), W.unit(-u1 * math.sin(b) + v1 * math.cos(b) * 1.1), (60, 15, math.tau * R / 34 * 0.93), W.BLUE if m == 1 and n % 3 == 0 else LOO, "you got a clean seat", 446, 1130) for R in [482 + 64 * m] for n in range(34) for b in [math.tau * n / 34]]
    for r in range(8):
        t = r / 7; y = -120 - 84 * r; R = 560 * (1 - t) ** 0.55 + 150; zc = 60 * t; k = max(10, round(math.tau * R / 84)); [fill(w, q, W.unit(P(math.cos(a), -0.5 + 0.5 * t, math.sin(a))), W.unit(P(math.cos(a) * 0.5 * (1 - t), 1, math.sin(a) * 0.5 * (1 - t))), (math.tau * R / k * 0.9, 12, 82), W.BLUE if r == 2 or (n % 5 == 0 and r % 2) else PALACE if r in (4, 5) and n % 2 else LOO, "he did all of the pipes", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] for q in [P(math.cos(a) * R, y, math.sin(a) * R + zc)] if 470 < np.linalg.norm(q) < 1080]
    for m in range(3): R = 230 + 34 * m; [fill(w, P(math.cos(a) * R, -778 - 26 * m, math.sin(a) * R + 60), W.unit(P(math.cos(a), 0.4, math.sin(a))), P(-math.sin(a), 0, math.cos(a)), (30, 15, math.tau * R / 22 * 0.9), LOO, "he did all of the pipes", 446, 1130) for n in range(22) for a in [math.tau * n / 22]]
    # that is the box with the water in and there is a chain
    for (d_, ht) in ((-Z, 1), (Z, 1)): [fill(w, P((i - 3) * 92, 660 + 72 * r, 130) + d_ * 130, d_, X, (66, 13, 87), W.BLUE if (r == 1 and i % 2) else LOO, "there was a box with the water in", 446, 1130) for i in range(7) for r in range(4) if np.linalg.norm(P((i - 3) * 92, 660 + 72 * r, 130) + d_ * 130) < 1100]
    for e in (-1, 1): [fill(w, P(e * 326, 660 + 72 * r, 130 + (j_ - 1) * 82), P(e, 0, 0), UP, (77, 13, 66), LOO, "there was a box with the water in", 446, 1130) for r in range(4) for j_ in range(3)]
    for i in range(12): fill(w, P(430, 660 - 62 * i, -90), W.unit(P(0, 0, -1)) if i % 2 else X, UP, (24, 13, 52), W.BLUE if i % 2 else PENNY, "you pulled the chain", 446, 1130)
    ball(P(430, -120, -90), P(32, 46, 32), PENNY, "you pulled the chain", 24, 11); rod(P(330, 700, 40), P(440, 690, -90), 18, PENNY, "you pulled the chain", 46); tube(w, [P(-90, 640, 200), P(-90, 560, 330), P(-90, 420, 390), P(-90, 300, 420)], [30, 30, 30, 30], PENNY, "he did all of the pipes", 7, 48)
    # it is a penny and it is the only thing that you need
    c = P(-720, 240, -330); n_ = W.unit(P(0.35, 0.05, -1)); s_ = W.unit(np.cross(UP, n_)); u_ = np.cross(n_, s_)
    for r in range(5): R = 26 + 46 * r; k = max(5, round(math.tau * R / 46)); [fill(w, c + (s_ * math.cos(b) + u_ * math.sin(b)) * R, n_, W.unit(-s_ * math.sin(b) + u_ * math.cos(b)), (42, 26 if r == 4 else 17, math.tau * R / k * 0.9), W.BLUE if r == 3 and n % 2 else PENNY, "it was a penny", 446, 1130) for n in range(k) for b in [math.tau * n / k]]
    for (a0, b0) in ((0.95, 118), (0.60, 122), (0.20, 122), (-0.25, 116)): q = c + (s_ * math.cos(a0 + 1.4) + u_ * math.sin(a0 + 1.4)) * b0 * 0.55 + n_ * 20; fill(w, q, n_, u_, (34, 14, 40), PALACE, "it had the queen on it", 446, 1130)
    ball(c + n_ * 26 + u_ * 20, P(46, 58, 14), PALACE, "it had the queen on it", 26, 12)
    # it was in a glass palace, and there were six million people
    for g, z in enumerate((420, 640, 200)):
        R = math.sqrt(max(1000 ** 2 - z * z, 0)); k = 26; [fill(w, P(math.cos(a) * R, math.sin(a) * R, z), P(math.cos(a), math.sin(a), 0), W.unit(P(-math.sin(a), math.cos(a), 0)), (32, 14, math.pi * 1.12 * R / k * 0.92), W.BLUE if n % 3 == 0 else PALACE, "it was a palace made of glass", 446, 1130) for n in range(k) for a in [math.pi * (-0.06 + 1.12 * (n + 0.5) / k)]]
    for n in range(15): a = math.pi * (0.02 + 0.96 * n / 14); [fill(w, W.unit(P(math.cos(a) * math.sqrt(1 - (z / 1000) ** 2), math.sin(a) * math.sqrt(1 - (z / 1000) ** 2), z / 1000)) * 1000, P(math.cos(a), math.sin(a), 0), Z, (13, 13, 84), W.BLUE if n % 2 else PALACE, "it was a palace made of glass", 446, 1130) for z in (250, 310 + 40, 460 + 20, 570)]
    FY = -858
    for r in range(8):
        for i in range(15): x, z = -700 + 100 * i, -560 + 100 * r; q = P(x, FY, z); (fill(w, q, UP, X, (93, 10, 93), W.BLUE if (i * 2 + r) % 7 == 0 else PENNY if (i + r) % 2 else PALACE, "it was a palace made of glass", 446, 1130) if np.linalg.norm(q) < 1115 else None)
    for i in range(7):
        x = 330 + 74 * i; z = -520 + 78 * i * 0.6; c = P(x, FY + 8, z); C = (PENNY, PALACE)[i % 2]; f = W.unit(P(-1, 0, -0.35)); k = 0.95 + 0.12 * ((i * 0.618) % 1)
        if np.linalg.norm(c + UP * 200) > 1090 or np.linalg.norm(c) > 1110: continue
        man(w, c, UP, f, C, k, ((0.3, 0.2), (0.6, 0.5)), 0.25, part="they were all waiting for a go"); hd(c + UP * 196 * k, 28, f, W.BLUE, C, "they were all waiting for a go", i % 2 == 0); [fill(w, c + UP * (196 * k + 34 + 26 * m), UP, f, (44, 24, 44), C, "they were all waiting for a go", 446, 1130) for m in range(2)] if i % 2 else None
    c = P(-420, FY + 8, -540); f = W.unit(P(0.4, 0, -0.9)); man(w, c, UP, f, PALACE, 1.45, ((1.3, 0.9), (1.2, 1.3)), 0.1, part="there was a lady with the combs"); hd(c + UP * 284, 41, f, W.BLUE, PALACE, "there was a lady with the combs", True); s_ = W.unit(np.cross(UP, f)); [fill(w, c + UP * (26 + 42 * m) + (f * math.cos(b) + s_ * math.sin(b)) * (104 - 17 * m), W.unit(f * math.cos(b) + s_ * math.sin(b) + UP * 0.4), UP, (math.tau * (104 - 17 * m) / 11 * 0.88, 10, 41), W.BLUE if m == 1 and n % 2 else PALACE, "there was a lady with the combs", 446, 1130) for m in range(4) for n in range(11) for b in [math.tau * n / 11]]; b0 = c + UP * 236 + f * 128 - s_ * 30; [fill(w, b0 + s_ * (17 * j_ - 42) + UP * 34, f, UP, (13, 13, 54), PENNY, "there was a lady with the combs", 446, 1130) for j_ in range(6)]; fill(w, b0 + UP * 70, f, s_, (15, 14, 108), PENNY, "there was a lady with the combs", 446, 1130); tw = c + UP * 190 - s_ * 90 + f * 60; [fill(w, tw - UP * 40 * j_, f, s_, (36, 9, 56), W.BLUE if j_ % 2 else LOO, "you got a towel", 446, 1130) for j_ in range(4)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a lady with the combs", "it was a penny", "you pulled the chain", "they were all waiting for a go", "you got a towel")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "loo": eye([0, 350, -1950], [0, 0, 0], 66),
    "penny": eye([-900, 350, -1550], [-560, 80, -250], 46),
    "combs": eye([-100, -450, -1700], [-60, -700, -450], 46),
}
PARTS = {"nucleus": "Nautilus", "membrane": "Tracery", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Peacock", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.4},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "TableCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Buceros", "Time", 4), ("Cassida", "Mass", 3), ("Delphinapterus", "Charge", 2), ("Gurnard", "Space", 4), ("Pagurus", "Space", 4))]
HIVES = []
