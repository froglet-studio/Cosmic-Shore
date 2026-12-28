"""That one is nearly ripe.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhadneverseenoneofthemlayanegg"
SEED = 3836
NAME = "They Had Never Seen an Egg So They Thought It Was the Tree"
DESCRIPTION = "It is a tree and there are some geese on it, and they are not sitting on it. Barnacle geese. It was in about 1187, and a man called Gerald went to Ireland, and he wrote down everything that people told him. And there were geese that came in the winter, black and white, thousands of them, and then they went. And nobody had ever seen a nest. And nobody had ever seen an egg. They went to Greenland for that and they did not say. And on the beach there was some wood that had come in from the sea, and there were things stuck on it, on long necks, with a shell, and there was a sort of a feathery bit hanging out. And there you are then. They grew on a tree. It hung over the water, and the shells opened, and there was a foot, and then there was a beak, and then they let go. If they fell in the sea they were a goose and if they fell on the grass they were not. And it was very handy, because there were days when you were not allowed to have meat. And it was not meat, was it. It was a sort of a fruit. And the Pope had to write a letter about it. He said that it did look a lot like a goose."
SUBJECT = "the barnacle goose tree legend, gerald of wales, geese hatching from goose barnacles, eaten in lent"
ORIGIN = {
    "maker": "some monks who had never seen an egg, and it was a Friday",
    "today": "that one is ripe, and that one has let go",
    "needs": "a letter from the Pope",
}
TREE, GEESE, SEA = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # it is an old tree and it leans right over the core
    pts = [P(-700, -760, 240), P(-690, -480, 200), P(-650, -160, 160), P(-560, 200, 120), P(-380, 500, 60), P(-80, 640, 0), P(260, 640, -40), P(560, 520, -60), P(760, 330, -40)]
    tube(w, pts, [150, 118, 104, 98, 88, 76, 62, 46, 28], TREE, "it was a tree and it hung over the water", 12, 72, lambda t, k: (GEESE if k % 8 else W.BLUE) if k % 4 == 0 and int(t * 22) % 3 == 0 else TREE, th=8)
    for (p_, q_, r_, R_) in ((P(-690, -480, 200), P(-900, -280, 120), P(-950, -60, 40), 46), (P(-560, 200, 120), P(-800, 420, 40), P(-860, 560, -40), 44), (P(-80, 640, 0), P(-60, 820, -60), P(120, 960, -120), 40), (P(260, 640, -40), P(420, 800, -40), P(620, 820, 0), 34), (P(-380, 500, 60), P(-420, 640, -180), P(-360, 660, -400), 40), (P(260, 640, -40), P(300, 640, -260), P(360, 560, -460), 34)): tube(w, [p_, (p_ + q_) / 2 + UP * 20, q_, r_], [R_, R_ * 0.8, R_ * 0.6, R_ * 0.35], TREE, "it was a tree and it hung over the water", 7, 56, th=8)
    for a in range(6): b = math.tau * a / 6; tube(w, [P(-700, -700, 240) + P(math.cos(b), 0, math.sin(b)) * 90, P(-700, -790, 240) + P(math.cos(b), 0, math.sin(b)) * 190, P(-700, -830, 240) + P(math.cos(b), 0, math.sin(b)) * 270], [40, 30, 16], TREE, "it was a tree and it hung over the water", 6, 56) if np.linalg.norm(P(-700, -830, 240) + P(math.cos(b), 0, math.sin(b)) * 270) < 1130 else None
    # a goose, and how much of it has come out
    def goose(c, f, k, out, part):
        f = W.unit(f); s_ = W.unit(np.cross(UP, f)); up_ = np.cross(f, s_)
        for m in range(9):
            t = m / 8; r = 74 * k * math.sin(math.pi * (0.10 + 0.82 * t)) ** 0.8; q0 = c + f * (150 * k * (t - 0.5)) + up_ * 14 * k * t; kk = max(6, round(math.tau * r / 40)); [fill(w, q0 + d * r, W.unit(d + f * (0.9 * (t - 0.45))), f, (math.tau * r / kk * 0.9, 17, 24 * k * 0.9), W.BLUE if d @ up_ < -0.35 else GEESE if m % 2 or d @ up_ < 0.2 else TREE, part, 446, 1130) for d in [s_ * math.cos(b) + up_ * math.sin(b) for b in [math.tau * (n + 0.5 * (m % 2)) / kk for n in range(kk)]]]
        n0 = c + f * 76 * k + up_ * 34 * k; tube(w, [n0, n0 + f * 40 * k + up_ * 50 * k, n0 + f * 42 * k + up_ * 118 * k, n0 + f * 62 * k + up_ * 158 * k], [32 * k, 23 * k, 20 * k, 24 * k], TREE, part, 7, 28 * k); h = n0 + f * 70 * k + up_ * 170 * k; ball(h, P(33, 31, 33) * k, W.BLUE, part, 19 * k, 9); rod(h + f * 34 * k, h + f * 78 * k - up_ * 10 * k, 17 * k, GEESE, part, 22 * k)
        if out == "fly":
            for e in (-1, 1): [fill(w, c + s_ * e * (56 + 22 * i) * k + up_ * (36 + 40 * i) * k + f * (-34 * j_ - 9 * i + 40) * k, W.unit(up_ * 0.55 - s_ * e), W.unit(s_ * e * 0.55 + up_), (32 * k, 9, 43 * k), W.BLUE if j_ == 3 else GEESE if i % 2 else TREE, part, 446, 1130) for i in range(5) for j_ in range(4)]
            for e in (-1, 1): rod(c - up_ * 60 * k + s_ * e * 26 * k, c - up_ * 130 * k + s_ * e * 34 * k - f * 20 * k, 11 * k, GEESE, part, 30 * k); fill(w, c - up_ * 138 * k + s_ * e * 34 * k, up_, f, (44 * k, 9, 52 * k), GEESE, part, 446, 1130)
    def pod(top, L, R, op, part):
        # a stalk, and a shell in plates, and somebody looking out of the bottom
        c = top - UP * (L + R * 1.5); tube(w, [top, top - UP * L * 0.5 + X * 12, top - UP * L], [15, 13, 20], TREE, "there were things on it on long necks", 6, 36)
        for m in range(7):
            t = (m + 0.5) / 7; r = R * math.sin(math.pi * (0.06 + 0.84 * t)) ** 0.75; y = R * 1.5 - R * 3.0 * t; k = max(7, round(math.tau * r / 48))
            for n in range(k):
                b = math.tau * n / k; gap = abs(math.sin(b * 1.0)) * op * max(0, t - 0.35) * 1.5; d = P(math.cos(b), 0, math.sin(b))
                fill(w, c + UP * y + d * (r + 26 * gap * (1 if t > 0.5 else 0.4)), W.unit(d + UP * (1.0 - 2.0 * t) * 0.6), UP, (math.tau * r / k * 0.9, 12, R * 3 / 7 * 0.92), GEESE if m in (0, 3, 6) else W.BLUE if n % 4 == 0 else SEA, part, 446, 1130)
        return c - UP * R * 1.4
    st = [(-300, 520, -40, 60, 62, 0.2, 0), (-90, 560, -260, 0, 0, 0, 0), (40, 560, -90, 40, 0, 0, 0)]
    PD = "they grew on a tree"
    for i, (x, y, z, L, R, op, kind) in enumerate(((-372, 640, -330, 60, 58, 0.1, 0), (350, 560, -400, 70, 84, 0.7, 2), (560, 480, -70, 110, 100, 0.9, 3), (740, 320, -40, 90, 72, 0.3, 1), (620, 800, 0, 20, 54, 0.1, 0), (-856, 540, -40, 90, 70, 0.4, 1), (-946, -60, 40, 60, 60, 0.2, 0), (-470, 380, 60, 60, 0, 0, 0), (130, 940, -120, 40, 44, 0.1, 0))):
        if R == 0: continue
        e_ = pod(P(x, y, z), L, R, op, PD)
        if kind == 1: [rod(e_ + X * 14 * j_, e_ + X * 22 * j_ - UP * 46, 10, GEESE, "there was a foot", 24) for j_ in (-1, 1)]; [fill(w, e_ + X * 24 * j_ - UP * 52, UP, -Z, (34, 9, 40), GEESE, "there was a foot", 446, 1130) for j_ in (-1, 1)]
        if kind >= 2: tube(w, [e_ + UP * 20, e_ - UP * 50 - X * 10, e_ - UP * 120 - X * 40, e_ - UP * 150 - X * 90], [30, 24, 22, 26], TREE, "and then there was a beak", 7, 28); h = e_ - UP * 158 - X * 104; ball(h, P(38, 35, 36), W.BLUE, "and then there was a beak", 20, 10); rod(h - X * 36, h - X * 84 - UP * 10, 20, GEESE, "and then there was a beak", 24)
    # that one has let go, and those ones are in the sea and they are a goose
    goose(P(540, -270, -400), P(-0.45, -0.15, -1), 1.45, "fly", "and then they let go")
    goose(P(-170, -640, -560), P(1, 0, -0.35), 1.45, "", "if they fell in the sea they were a goose"); goose(P(260, -690, -420), P(-1, 0, -0.5), 1.1, "", "if they fell in the sea they were a goose"); goose(P(-430, -690, -330), P(0.6, 0, -1), 1.0, "", "if they fell in the sea they were a goose")
    for r in range(8):
        R = 90 + 104 * r; k = max(7, round(math.tau * R / 100))
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; x, z = math.cos(a) * R, math.sin(a) * R - 90; y = -770 + 26 * math.sin(x / 95 + z / 160); q = P(x, y, z)
            if np.linalg.norm(q) > 1120 or np.linalg.norm(q - P(-700, -770, 240)) < 250: continue
            fill(w, q, W.unit(P(-0.27 * math.cos(x / 95 + z / 160), 1, -0.16 * math.cos(x / 95 + z / 160))), P(-math.sin(a), 0, math.cos(a)), (92, 7, math.tau * R / k * 0.9), W.BLUE if math.sin(x / 95 + z / 160) > 0.72 else SEA, "it was the sea", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and then they let go", "and then there was a beak", "there was a foot", "if they fell in the sea they were a goose", "they grew on a tree", "there were things on it on long necks")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "beak": eye([150, 250, -1500], [430, 200, -200], 46),
    "sea": eye([-100, -300, -1750], [30, -560, -400], 46),
    "tree": eye([0, 100, -1950], [0, 60, 0], 66),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Buoys", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
    {"species": "VenusBasket", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("FeatherStar", "Time", 4), ("EagleRay", "Space", 2), ("Gull", "Space", 5), ("Cowfish", "Mass", 4), ("Hymenocera", "Charge", 4))]
HIVES = []
