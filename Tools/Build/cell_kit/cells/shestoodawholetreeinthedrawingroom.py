"""You can have that one off it, it is an almond.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shestoodawholetreeinthedrawingroom"
SEED = 3862
NAME = "They Only Had a Branch So She Put a Whole One In a Tub"
DESCRIPTION = "It is a tree and it is indoors. Queen Charlotte, at Windsor. It was on Christmas Day in 1800. She was from Germany, and at home they always had a branch, it was a bit of yew, and they put it in the best room, and you put a candle on every twig and it was like a fairy story. And she had fifteen children, and she used to do that for them. And then one year she thought that she would ask some children who had not got anything, and there were sixty families. So a branch was not going to be big enough. And she had a whole tree pulled up, and she put it in a tub, in the middle of the drawing room. And they came in. And they had never seen a tree in a house. And it had got bits of paper with sweets in, and almonds and raisins in little packets, and fruit, and toys, and it was all lit up with little wax candles. And everybody walked round it, and they looked at it. And then they all got a bit of whatever was on the bit that they were next to. And they got a toy. And they went home. And there was one lady who wrote it down and she said that they were enchanted. And everybody thinks that it was Prince Albert, and he was not born. That was forty years after. She did not say anything. There was a bucket of water, just behind the curtain."
SUBJECT = "queen charlotte's christmas tree at windsor 1800, first christmas tree in england, potted yew with candles"
ORIGIN = {
    "maker": "a queen who had asked some children round",
    "today": "you can have whatever is on that bit",
    "needs": "the bucket of water, it is just behind the curtain",
}
SWEETS, TREE, ROOM = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # it is a whole tree, and it is indoors
    TI = ((-560, 800, 190), (-400, 690, 170), (395, 560, 170), (540, 440, 160), (680, 320, 150), (810, 200, 130))
    for t_i, (y, R, dr) in enumerate(TI):
        nb = max(9, round(math.tau * R / 150))
        for i in range(nb):
            a = math.tau * (i + 0.5 * (t_i % 2)) / nb; d = P(math.cos(a), 0, math.sin(a)); s_ = P(-d[2], 0, d[0]); r0 = R * (0.40 if y > 0 else 0.50); L = R - r0; n_ = 5
            for m in range(n_):
                v = (m + 0.5) / n_; wd = 118 * (1 - 0.62 * v); c = d * (r0 + L * v) + UP * (y - dr * 0.75 * v + 50 * v * v)
                for j_ in (-1, 0, 1): q = c + s_ * j_ * wd * 0.62 - UP * 18 * abs(j_); (fill(w, q, W.unit(UP + d * 0.5 + s_ * 0.35 * j_), W.unit(d + s_ * 0.55 * j_ - UP * 0.4), (wd * 0.52, 10, L / n_ * 1.05), W.BLUE if (i * 3 + m + j_) % 11 == 0 else TREE, "she put a whole one in a tub", 446, 1130) if 455 < np.linalg.norm(q) < 1095 else None)
            tip = d * (R + 6) + UP * (y - dr * 0.75 + 62)
            if np.linalg.norm(tip) < 1050: fill(w, tip + UP * 26, d, UP, (17, 17, 52), W.BLUE, "it was all lit up with little wax candles", 446, 1130); fill(w, tip + UP * 70, d, UP, (18, 13, 30), SWEETS, "it was all lit up with little wax candles", 446, 1130)
            hang = d * (R * 0.80) + UP * (y - dr * 0.75 - 62); kd = (i + t_i) % 3
            if 470 < np.linalg.norm(hang) < 1050:
                if kd == 0: ball(hang, P(32, 32, 32), SWEETS, "bits of paper with sweets in", 20, 11)
                elif kd == 1: fill(w, hang, d, s_, (34, 24, 46), W.BLUE, "bits of paper with sweets in", 446, 1130); [fill(w, hang + s_ * e * 40, d, W.unit(s_ * e), (40, 9, 26), SWEETS, "bits of paper with sweets in", 446, 1130) for e in (-1, 1)]
                else: fill(w, hang, d, UP, (46, 34, 50), SWEETS, "bits of paper with sweets in", 446, 1130); fill(w, hang + d * 22, d, UP, (12, 11, 52), W.BLUE, "bits of paper with sweets in", 446, 1130)
    for e in range(5): b = math.pi / 2 + math.tau * e / 5; fill(w, P(math.cos(b) * 44, 960 + math.sin(b) * 44, 0), -Z, P(math.cos(b), math.sin(b), 0), (34, 17, 76), SWEETS, "it was all lit up with little wax candles", 446, 1130)
    tube(w, [P(0, 420, 0), P(0, 640, 0), P(0, 920, 0)], [60, 42, 17], ROOM, "she put a whole one in a tub", 8, 56); tube(w, [P(0, -450, 0), P(0, -620, 0), P(0, -760, 0)], [74, 82, 90], ROOM, "she put a whole one in a tub", 10, 52)
    for i in range(9): a = math.pi * (1.10 + 0.10 * i) ; d = P(math.cos(a), 0, math.sin(a)); q = d * 462 + UP * (90 * math.sin(4 * a)); 
    # there is a string of them going round the middle
    for lv in range(2):
        for i in range(48):
            a = math.tau * i / 48; q = P(math.cos(a), 0, math.sin(a)) * 520 + UP * ((-130 if lv else 190) + 46 * math.cos(6 * a)); fill(w, q, P(math.cos(a), 0, math.sin(a)), W.unit(P(-math.sin(a), -0.53 * math.sin(6 * a), math.cos(a))), (15, 13, 62), W.BLUE if i % 2 else ROOM, "almonds and raisins in little packets", 446, 1130); (ball(q - UP * 30, P(20, 25, 20), SWEETS, "almonds and raisins in little packets", 15, 10) if i % 4 == 0 else None)
    # it is in a tub, and there are some presents
    for m in range(4): R = 210 + 13 * m; [fill(w, P(math.cos(a) * R, -900 + 46 * m, math.sin(a) * R), P(math.cos(a), -0.2, math.sin(a)), UP, (math.tau * R / 24 * 0.92, 15, 44), W.BLUE if m in (1, 3) and n % 2 else SWEETS, "she put a whole one in a tub", 446, 1130) for n in range(24) for a in [math.tau * n / 24]]
    FY = -915
    for r in range(6):
        R = 290 + 74 * r; k = round(math.tau * R / 100); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (68, 10, math.tau * R / k * 0.91), W.BLUE if (n + r) % 6 == 0 else ROOM, "it was in the drawing room", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] for q in [P(math.cos(a) * R, FY, math.sin(a) * R)] if np.linalg.norm(q) < 1130]
    for i in range(13):
        a = math.tau * i / 13 + 0.12; c = P(math.cos(a) * 500, FY + 8, math.sin(a) * 500); f = W.unit(P(-math.sin(a), 0, math.cos(a))); C = (ROOM, SWEETS)[i % 2]; k = 0.80 + 0.22 * ((i * 0.618) % 1); man(w, c, UP, f, C, k, ((1.1, 2.1), (0.8, 2.3)), 0.6, part="everybody walked round it"); hd(c + UP * 196 * k, 28, f, W.BLUE, C, "everybody walked round it", i % 3 == 0)
        if i % 3 == 0: [fill(w, c + UP * (20 + 28 * m) * k + P(math.cos(b), 0, math.sin(b)) * (60 - 13 * m) * k, W.unit(P(math.cos(b), 0.5, math.sin(b))), UP, (math.tau * (60 - 13 * m) * k / 7 * 0.9, 9, 28 * k), W.BLUE if m == 0 else C, "everybody walked round it", 446, 1130) for m in range(3) for b in [math.tau * n / 7 for n in range(7)]]
    # there was a bucket of water just behind the curtain
    for i in range(7):
        for r in range(9): x = 700 + 42 * i; y = -150 - 82 * r; z = -330 + 30 * math.sin(i * 1.9); q = P(x - 60 * (r / 8.0) * (i / 6.0), y, z); (fill(w, q, W.unit(P(0.7 * math.cos(i * 1.9), 0, -1)), UP, (39, 9, 77), W.BLUE if r % 4 == 0 and i % 2 else ROOM, "it was just behind the curtain", 446, 1130) if np.linalg.norm(q) < 1110 else None)
    c = P(585, FY + 10, -260); [fill(w, c + P(math.cos(b), 0, math.sin(b)) * (48 + 8 * m) + UP * (24 + 40 * m), P(math.cos(b), -0.2, math.sin(b)), UP, (math.tau * (48 + 8 * m) / 9 * 0.9, 11, 38), W.BLUE if m == 1 else TREE, "it was just behind the curtain", 446, 1130) for m in range(3) for b in [math.tau * n / 9 for n in range(9)]]
    c = P(-560, FY + 10, -380); f = W.unit(P(0.7, 0, -0.7)); s_ = W.unit(np.cross(UP, f)); [fill(w, c + UP * (26 + 46 * m) + (f * math.cos(b) + s_ * math.sin(b)) * (124 - 20 * m), W.unit(f * math.cos(b) + s_ * math.sin(b) + UP * 0.45), UP, (math.tau * (124 - 20 * m) / 13 * 0.9, 11, 46), W.BLUE if m == 0 and n % 2 else SWEETS, "she had fifteen children", 446, 1130) for m in range(4) for n in range(13) for b in [math.tau * n / 13]]; ball(c + UP * 236, P(38, 54, 30), SWEETS, "she had fifteen children", 25, 10); hd(c + UP * 330, 38, f, W.BLUE, W.BLUE, "she had fifteen children", True); [rod(c + UP * 262 + s_ * e * 36, c + UP * 206 + s_ * e * 80 + f * 60, 19, SWEETS, "she had fifteen children", 36) for e in (-1, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was all lit up with little wax candles", "bits of paper with sweets in", "she had fifteen children", "everybody walked round it", "almonds and raisins in little packets")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tree": eye([0, 250, -1950], [0, 20, 0], 66),
    "children": eye([-300, -400, -1800], [-60, -760, -300], 44),
    "sweets": eye([-900, 700, -1300], [-150, 420, 0], 48),
}
PARTS = {"nucleus": "Snowglobe", "membrane": "Icicles", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mantid", "Charge", 4), ("Equus", "Time", 2), ("OrchidMantis", "Mass", 4), ("Wasp", "Space", 4), ("Alucita", "Charge", 4))]
HIVES = []
