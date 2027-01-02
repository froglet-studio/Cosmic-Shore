"""They have only got room for one more over the door.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewasnotanywallleftbytheendofit"
SEED = 3857
NAME = "She Did So Many of Them That There Is Not Any Wall Left"
DESCRIPTION = "It is a house and it is all flowers, and there is not any wall. Marianne North. It was in the olden days, and she looked after her dad, and then he died, and she was forty, and she said that she was very sorry but she did not want to get married, it was a terrible experiment. And she packed a bag. And she went to see all of the plants. She went to Jamaica, and Brazil, and Japan, and she went up to her knees in it, and she had some old boots and some oil paints, and she got up when it got light. She did one in a morning. She did a flower as big as your head, with the hill behind it. She went twice round the world. And there was a plant that nobody knew about, and they called it after her, and there were four of those. And Mr Darwin said have you been to Australia, so she went to Australia. And when she came home she asked if she could give it all to Kew, and she would pay for the house. And she hung them all up herself, and it took a year. There are eight hundred and thirty two of them. And they are all touching. They go up to the ceiling like stamps. And she did the wood round the doors with it as well. She wanted there to be a cup of tea in there for people. And they said no. So she painted some tea over the door, and some coffee."
SUBJECT = "marianne north gallery at kew, 832 botanical paintings hung edge to edge, victorian traveller"
ORIGIN = {
    "maker": "a lady who had packed a bag and gone to see all of the plants",
    "today": "that is the last one, and it is tea",
    "needs": "some more wall",
}
PETALS, LEAVES, FRAMES = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # it is a flower as big as your head
    for r in range(2):
        np_ = 8
        for i in range(np_):
            a = math.tau * (i + 0.5 * r) / np_; d = P(math.cos(a), math.sin(a), 0); s_ = P(-math.sin(a), math.cos(a), 0); C = PETALS if r == 0 else LEAVES
            for m in range(8 if r == 0 else 9):
                v = m / (7 if r == 0 else 8); R = 430 + (300 if r == 0 else 390) * v; wd = (150 if r == 0 else 120) * math.sin(math.pi * (0.22 + 0.74 * v)) ** 0.8; z = -150 + 150 * v ** 2 * 1.4 - 60 * math.sin(math.pi * v) if r == 0 else 60 + 100 * v ** 2
                for j_ in (-2, -1, 0, 1, 2): q = d * R + s_ * wd * j_ * 0.4 + Z * (z + 14 * abs(j_)); fill(w, q, W.unit(P(0, 0, -1) - d * 0.35 * v + s_ * -0.12 * j_), d, (wd * 0.4 * 0.9, 12, (300 if r == 0 else 390) / 7.4 * 0.92), W.BLUE if j_ == 0 and m % 2 == 0 else C, "she did a flower as big as your head", 446, 1130) if np.linalg.norm(q) > 440 else None
    for i in range(22): a = math.tau * i / 22; d = P(math.cos(a), math.sin(a), 0); q = d * 250 - Z * 420; rod(d * 300 - Z * 330, q - Z * 60, 11, W.BLUE, "she did a flower as big as your head", 40); ball(q - Z * 74, P(19, 19, 19), PETALS if i % 2 else FRAMES, "she did a flower as big as your head", 14, 9)
    # they are all touching, and they go up like stamps
    PL = "there are eight hundred and thirty two of them"
    rows = ((-470, 118), (-330, 118), (-190, 118), (-50, 118), (90, 118), (230, 118), (370, 118), (510, 118))
    for r, (y, H) in enumerate(rows):
        nn = 17
        for i in range(nn):
            a = math.pi * (-0.06 + 1.12 * (i + 0.5) / nn); d = P(math.cos(a), 0, math.sin(a)); R = 950; q = d * R + UP * y; s_ = P(-d[2], 0, d[0]); W_ = 1.12 * math.pi * R / nn
            if np.linalg.norm(q) > 1105: continue
            C = (PETALS, LEAVES)[(i + r) % 2]; [fill(w, q + UP * e * (H / 2 - 4), -d, s_, (17, 24, W_ * 0.93), W.BLUE if (i * 3 + r) % 5 == 0 else FRAMES, PL, 446, 1130) for e in (-1, 1)]; [fill(w, q + s_ * e * (W_ / 2 - 10), -d, UP, (15, 24, H - 32), FRAMES, PL, 446, 1130) for e in (-1, 1)]
            k_ = (i * 7 + r * 3) % 4
            if k_ == 0: fill(w, q - d * 4 - UP * 16, -d, UP, (13, 10, 56), LEAVES, PL, 446, 1130); [fill(w, q - d * 9 + UP * 14 + (s_ * math.cos(g) + UP * math.sin(g)) * 21, -d, s_ * math.cos(g) + UP * math.sin(g), (15, 9, 24), PETALS, PL, 446, 1130) for g in [math.tau * n / 6 for n in range(6)]]
            elif k_ == 1: [fill(w, q - d * 6 + s_ * (j_ * 21) - UP * (24 - 9 * abs(j_)), -d, W.unit(UP + s_ * 0.45 * j_), (16, 10, 66), LEAVES if j_ % 2 else W.BLUE, PL, 446, 1130) for j_ in range(-2, 3)]
            elif k_ == 2: fill(w, q - d * 4 - UP * 26, -d, s_, (32, 10, W_ - 44), LEAVES, PL, 446, 1130); fill(w, q - d * 4 + UP * 8, -d, s_, (28, 10, W_ - 44), C, PL, 446, 1130); fill(w, q - d * 9 + UP * 28 + s_ * 34, -d, UP, (22, 9, 22), W.BLUE, PL, 446, 1130)
            else: [fill(w, q - d * 6 + UP * (-26 + 17 * j_) + s_ * (12 * math.sin(j_ * 1.6)), -d, s_, (14, 10, 72 - 13 * j_), PETALS if j_ % 2 else W.BLUE, PL, 446, 1130) for j_ in range(4)]
    # she got up when it got light, and she had some old boots
    FY = -800
    for r in range(8):
        R = 90 + 104 * r; k = max(8, round(math.tau * R / 104)); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (97, 10, math.tau * R / k * 0.91), W.BLUE if (n + r) % 5 == 0 else FRAMES if r % 2 else LEAVES, "it is a house and it is all flowers", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] for q in [P(math.cos(a) * R, FY, math.sin(a) * R - 60)] if np.linalg.norm(q) < 1115]
    c = P(-250, FY + 10, -560); f = W.unit(P(1, 0, -0.45)); man(w, c, UP, f, PETALS, 1.6, ((1.5, 2.0), (1.2, 1.3)), 0.1, part="she packed a bag"); hd(c + UP * 314, 44, f, W.BLUE, FRAMES, "she packed a bag", True); s_ = W.unit(np.cross(UP, f)); [fill(w, c + UP * (40 + 40 * m) + (f * math.cos(b) + s_ * math.sin(b)) * (102 - 20 * m), W.unit(f * math.cos(b) + s_ * math.sin(b) + UP * 0.5), UP, (math.tau * (102 - 20 * m) / 11 * 0.9, 10, 41), W.BLUE if m == 0 and n % 2 else PETALS, "she packed a bag", 446, 1130) for m in range(3) for n in range(11) for b in [math.tau * n / 11]]; disc(c + UP * 356, W.unit(UP + f * 0.2), 82, LEAVES, "she packed a bag", 28, 11)
    e0 = P(60, FY + 10, -610); g = W.unit(P(-0.85, 0.1, -0.5)); t_ = W.unit(np.cross(UP, g)); [rod(e0 + t_ * x_, e0 + UP * 300 + t_ * x_ * 0.2, 14, FRAMES, "she did one in a morning", 46) for x_ in (-90, 90)]; [fill(w, e0 + UP * (170 + 44 * j_) + t_ * 44 * i + g * 26, g, UP, (41, 12, 41), W.BLUE, "she did one in a morning", 446, 1130) for i in (-2, -1, 0, 1, 2) for j_ in range(4)]; [fill(w, e0 + UP * 240 + g * 42 + (t_ * math.cos(b) + UP * math.sin(b)) * 34, g, t_ * math.cos(b) + UP * math.sin(b), (22, 10, 40), PETALS, "she did one in a morning", 446, 1130) for b in [math.tau * n / 7 for n in range(7)]]
    # there is a cup of tea over the door
    for (x, C) in ((330, PETALS), (560, FRAMES)):
        c = P(x, FY + 10, -470); [fill(w, c + P(math.cos(b), 0, math.sin(b)) * (50 + 10 * m) + UP * (24 + 38 * m), W.unit(P(math.cos(b), -0.25, math.sin(b))), UP, (math.tau * (50 + 10 * m) / 11 * 0.9, 11, 36), W.BLUE if m == 1 else C, "she painted some tea over the door", 446, 1130) for m in range(3) for b in [math.tau * n / 11 for n in range(11)]]; disc(c + UP * 104, UP, 56, LEAVES, "she painted some tea over the door", 28, 9); tube(w, [c + P(66, 92, 0), c + P(110, 80, 0), c + P(106, 40, 0), c + P(60, 34, 0)], [11, 12, 12, 11], C, "she painted some tea over the door", 5, 26)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she packed a bag", "she did one in a morning", "she painted some tea over the door", "she did a flower as big as your head")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "flower": eye([0, 150, -1950], [0, 40, 0], 66),
    "marianne": eye([-100, -300, -1750], [-40, -620, -540], 42),
    "wall": eye([-900, 300, -1000], [500, 60, 500], 60),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Kites", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Squirrel", "Mass", 3), ("Meleagris", "Time", 4), ("Goose", "Mass", 3), ("Badger", "Charge", 4), ("Helix", "Space", 4))]
HIVES = []
