"""It is a cow and she has got a pattern on.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwentroundtwiceandthebridgecameoutonherbottom"
SEED = 3600
NAME = "He Did a Garden and Then He Looked at the Cows"
DESCRIPTION = "He was a sir, and he had a very long beard and it was red, and he had seven sitting rooms and he sat in all of them. And he did not like it if you argued, and there was a notice about it, and it was when you came in. And he said that it upset his stomach, and that he would not sleep. And he invented things. And he did a stick for mad dogs, and he did a toothbrush that played a tune when you brushed. And he did an egg that was made of rice and smoked meat, and it was for if you were out, and he took it to the shop, and he said to the man, I am Sir George, and I have got my egg with me. And he did a little tiny gun. And it was for wasps. And he did the garden, and it was a good garden, and there was a lake, and there was a hill where he could stand and look at it. And there were cows, and they were white. And he looked at them for some time. And he thought, they are a bit plain. And there was a plate that he liked, and it was a blue one, with a bridge on it and a tree and two birds. And he had a man come out with a stencil. And that is what the cows had."
SUBJECT = "Sir George Sitwell of Renishaw, 1860 to 1943, who had his white cows stencilled in a blue willow pattern, invented a tiny revolver for shooting wasps and the Sitwell egg, and hung a notice asking guests never to contradict him."
ORIGIN = {
    "maker": "somebody who had run out of garden",
    "today": "they are doing the back leg",
    "needs": "a stencil of a bridge",
}
COW, HIM, WASP = W.TEAMS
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
    for r in range(5):                                                        # and there was a plate that he liked: the core is the middle of it
        R = 500 + 96 * r; k = round(math.tau * R / 104)
        for j in range(k): a = math.tau * j / k; p = P(math.cos(a) * R, 90 + math.sin(a) * R, 60 - 0.0006 * (R - 470) ** 2); (fill(w, p, P(-0.2 * math.cos(a), -0.2 * math.sin(a), -1), P(-math.sin(a), math.cos(a), 0), (90, 18, math.tau * R / k * 0.93), WASP if r == 4 and j % 3 else (W.BLUE if j % 2 else COW) if r in (0, 4) else W.BLUE if (j * 3 + r) % 5 else COW, "there was a plate that he liked", 446, 1130) if np.linalg.norm(p) < 1106 else None)
    def cow(c, f, s, dm, z0):                                                 # and they were white, and he thought that they were a bit plain
        f = W.unit(f); sd = W.unit(np.cross(UP, f)); part = "that is what the cows had"
        for m in range(8):
            for z in range(10):
                q = math.tau * z / 10; rr = (118, 152, 160, 156, 156, 162, 158, 120)[m] * s; n = UP * math.sin(q) + sd * math.cos(q); p = c + f * (190 - 54 * m) * s + n * rr; pat = z in (0, 5, 1, 4) and (m + z0) % 4 in (1, 2) or z in (9, 6) and (m + z0) % 3 == 0
                fill(w, p, n, f, (math.tau * rr / 10 * 0.94, 22, 50 * s), W.BLUE if pat else dm, part, 446, 1130) if 485 < np.linalg.norm(p) < 1112 else None
        for a in (-1, 1):
            for b in (-1, 1): q0 = c + f * 150 * a * s + sd * 92 * b * s; tube(w, [q0 - UP * 120 * s, q0 - UP * 215 * s, q0 - UP * 315 * s], [50 * s, 38 * s, 34 * s], dm, part, 7, 48 * s, lambda t, k: W.BLUE if t > 0.86 else dm, 15) if np.linalg.norm(q0 - UP * 310 * s) < 1112 else None
        ball(c - UP * 170 * s - f * 90 * s, (54 * s, 44 * s, 54 * s), WASP, part, 26, 13)
        h = c + f * 330 * s + UP * 100 * s; tube(w, [c + f * 200 * s + UP * 40 * s, h], [100 * s, 78 * s], dm, part, 9, 50 * s, lambda t, k: W.BLUE if k % 4 == 0 else dm, 16); g = W.unit(f * 0.9 - UP * 0.55); tube(w, [h + UP * 24 * s, h + g * 90 * s, h + g * 180 * s], [82 * s, 66 * s, 58 * s], dm, part, 9, 48 * s, lambda t, k: W.BLUE if t > 0.8 else dm, 16)
        for e in (-1, 1): tube(w, [h + UP * 80 * s + sd * 50 * e * s, h + UP * 120 * s + sd * 120 * e * s, h + UP * 200 * s + sd * 130 * e * s], [24 * s, 20 * s, 11 * s], W.BLUE, part, 6, 34 * s, None, 11) if 0 else [fill(w, h + UP * (84 + 40 * v) * s + sd * (62 + 34 * min(v, 1)) * e * s, f, UP * (1 if v else 0.3) + sd * e * (0.2 if v else 1), (30 * s, 28 * s, 48 * s), W.BLUE, part, 446, 1130) for v in range(3)]; fill(w, h + UP * 30 * s + sd * 120 * e * s, f, sd * e - UP * 0.3, (50 * s, 18, 86 * s), dm, part, 446, 1130)
        rod(c - f * 235 * s + UP * 90 * s, c - f * 270 * s - UP * 130 * s, 22 * s, dm, part, 44)
    cow(P(-390, -545, -480), P(-0.98, 0, -0.2), 0.95, COW, 0); cow(P(400, -545, -470), P(0.98, 0, -0.2), 0.95, COW, 1); cow(P(-860, 60, -170), P(0.5, 0, -0.9), 0.62, COW, 2) if 0 else None
    for r in range(3):                                                        # the bridge off the plate, with three people going over it
        for i in range(-6, 7): x = 92 * i; p = P(x, -300 + 180 - 0.0009 * x * x + 0 * r, 0); pass
    b0 = P(30, 640, -120)
    for i in range(-5, 6): x = 78 * i; p = b0 + P(x, 100 - 0.0010 * x * x, 0); [fill(w, p + Z * 62 * v, P(0.002 * x, 1, 0), Z, (76, 20, 60), W.BLUE if i % 2 else HIM, "it had a bridge on it and a tree and two birds", 446, 1130) for v in (-0.5, 0.5) if 485 < np.linalg.norm(p) < 1106]; [rod(p + P(0, 20, -56), p + P(0, 84, -56), 17, HIM, "it had a bridge on it and a tree and two birds", 32) if i % 2 == 0 else None]
    for n in (-1, 0, 1): c = b0 + P(150 * n, 112 - 0.001 * (150 * n) ** 2, 0); man(w, c, UP, W.unit(P(-1, 0, -0.5)), WASP if n else W.BLUE, 0.9, ((1.2, 1.4), (1.2, 1.1)), 0.4, part="it had a bridge on it and a tree and two birds")
    for e in (-1, 1): c = P(330 * e, 930, -230); [fill(w, c + P(e * 0 + 62 * v * u, 24 * abs(v), 0), P(0.3 * v, 1, -0.6), X, (70, 15, 62 - 14 * abs(v)), W.BLUE if v == 0 else COW, "it had a bridge on it and a tree and two birds", 446, 1130) for v in (-2, -1, 0, 1, 2) for u in (1,) if np.linalg.norm(c + P(62 * v, 24, 0)) < 1100]
    for n, (x, y, z, s_) in enumerate(((-800, 330, -470, 1.3), (780, 260, -500, 1.45), (-560, -30, -760, 1.0), (660, 640, -330, 1.0), (900, -120, -330, 0.9))): # and they were wasps
        c = P(x, y, z); f = W.unit(P(-0.8 if x > 0 else 0.8, -0.25, -0.5)); sd = W.unit(np.cross(UP, f)); [ball(c - f * (92 * m) * s_, ((52, 44, 60)[m] * s_, (50, 44, 58)[m] * s_, (52, 44, 60)[m] * s_), WASP, "he did a tiny little gun and it was for wasps", 24 * s_, 26, lambda q, m=m: W.BLUE if (int((q @ f + 2) * 4) % 2 and m == 2) else WASP) for m in range(3)]; fill(w, c - f * 270 * s_, sd, f, (18, 18, 60 * s_), W.BLUE, "he did a tiny little gun and it was for wasps", 446, 1130); [fill(w, c - f * (60 + 40 * v) * s_ + sd * e * (80 + 20 * v) * s_ + UP * (62 + 10 * v) * s_, UP - f * 0.2, sd * e + UP * 0.5 - f * 0.4 * v, (54 * s_, 11, 150 * s_), W.BLUE, "he did a tiny little gun and it was for wasps", 446, 1130) for e in (-1, 1) for v in (0, 1)]
    g = P(20, -800, -600); man(w, g, UP, W.unit(P(0.3, 0.1, -0.9)), HIM, 2.35, ((1.3, 2.3), (1.2, 1.2)), 0.1, part="he had a very long beard and it was red"); hg = g + UP * 450; hd(hg, 74, P(0.2, 0.1, -0.9), W.BLUE, HIM, "he had a very long beard and it was red"); [fill(w, hg + P(24 * v, -70 - 52 * m, -84 + 6 * m), P(0.2 * v, 0, -1), UP, (30, 22, 50), WASP, "he had a very long beard and it was red", 446, 1130) for m in range(4) for v in (-1, 0, 1)]; rod(g + P(180, 470, -110), g + P(270, 500, -130), 26, W.BLUE, "he did a tiny little gun and it was for wasps", 40)
    for n in range(26): a = n * W.GOLDEN; R = 1000 * math.sqrt((n + 0.5) / 26); p = P(math.cos(a) * R * 0.9, -890 + 0.00016 * R * R * 0.4, math.sin(a) * R * 0.8 - 80); (fill(w, p, UP, P(math.cos(a), 0, math.sin(a)), (190, 16, 150), HIM if n % 3 else W.BLUE, "he did the garden", 446, 1130) if np.linalg.norm(p) < 1080 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it had a bridge on it and a tree and two birds", "he did a tiny little gun and it was for wasps", "he had a very long beard and it was red", "that is what the cows had", "he did the garden")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "plate": eye([0, 120, -2050], [0, 20, 0], 82),
    "cow": eye([-760, -200, -1500], [-300, -300, -60], 70),
    "wasps": eye([760, 260, -1500], [340, 60, -60], 72),
}
PARTS = {"nucleus": "Crockery", "membrane": "Cartwheels", "cytoplasm": ("Teacup", "even"), "sky": "Longgrass"}
FLORA = [
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Chestnut", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dynastes", "Time", 4), ("Meleagris", "Mass", 4), ("LeafInsect", "Charge", 4), ("Badger", "Space", 4), ("Rootvole", "Time", 3))]
HIVES = []
