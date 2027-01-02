"""It is a glass case and he is in it and he is having a sit down.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hecomestothemeetingbuthedoesnotvote"
SEED = 3578
NAME = "That Is His Real Coat and That Is Not His Real Head"
DESCRIPTION = "He was a very clever man, and he thought about what was useful. And he thought about graves, and he thought, that is not useful. And he thought, you could have people in your garden instead, next to the trees, and it could be your grandad, and if it rained you could paint him. And so he wrote it all down. And he said, I would like to be sat in my chair, please, and it has to be how I sit when I am thinking. And he wanted his own coat on, and he wanted his hat, and he wanted his stick, and it was called Dapple. And he had a teapot, and it was called Dick. And he had a cat, and it was the Reverend Doctor John Langborn. And he had been carrying the eyes in his pocket, so that they would be ready, and he used to get them out at parties. And then he was dead, and his friend did it all, and it was all perfect, it was only the head, and the head did not come out right. It looked cross. And so there is a wax one, and it has got his own hair on it. And they put him in a university, in the corridor, and he has got a box with a light. And the students go past with their sandwiches. And they say that he comes to the meetings, and they write down that he was there but he did not vote. And he does look like he is just going to say something."
SUBJECT = "Jeremy Bentham's auto-icon, his clothed skeleton with a wax head by Jacques Talrich, made by Dr Southwood Smith after his death in 1832 and kept in a glass case at University College London; his walking stick Dapple and his teapot Dick."
ORIGIN = {
    "maker": "somebody who wanted to be useful",
    "today": "there is a meeting at two",
    "needs": "to be asked what he thinks",
}
COAT, CASE, WAX = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for h in range(5):                                                        # and he wanted his hat: the core is his head
        R = 380 + 74 * h; k = round(math.tau * R / 96)
        for j in range(k): a = math.tau * j / k; p = P(math.cos(a) * R, 430 - 5 * h * h + 30 * math.cos(2 * a) * h / 4, math.sin(a) * R * 0.9); (fill(w, p, P(0.12 * math.cos(a) * h, 1, 0.12 * math.sin(a) * h), P(-math.sin(a), 0, math.cos(a)), (70, 19, 90), W.BLUE if h == 4 and j % 2 else WAX, "he wanted his hat", 446, 1130) if 485 < np.linalg.norm(p) < 1105 else None)
    for r in range(4):
        R = 340 - 12 * r; k = round(math.tau * R / 88); [fill(w, P(math.cos(a) * R, 490 + 84 * r, math.sin(a) * R * 0.92), P(math.cos(a), 0.1, math.sin(a)), UP, (80, 18, 82), COAT if r == 0 else W.BLUE if (j * 2 + r) % 7 == 0 else WAX, "he wanted his hat", 446, 1130) for j in range(k) for a in [math.tau * j / k]]
    disc(P(0, 790, 0), UP, 290, WAX, "he wanted his hat", 76, 17, lambda t: W.BLUE if 0.4 < t < 0.6 else WAX)
    for e in (-1, 1):                                                         # and it has got his own hair on it, and his own coat on
        for i in range(6): a = math.radians(-8 + 34 * i * 0.9); [fill(w, P(e * math.cos(a) * 470, 220 - 84 * m, math.sin(a) * 440 + 10), P(e * math.cos(a), 0, math.sin(a)), UP, (72, 20, 80), W.BLUE if (i + m) % 3 == 0 else WAX, "it has got his own hair on it", 446, 1130) for m in range(5) if np.linalg.norm(P(math.cos(a) * 470, 220 - 84 * m, math.sin(a) * 440)) > 485]
        tube(w, [P(e * 300, -520, 60), P(e * 560, -560, 30), P(e * 640, -700, -200), P(e * 420, -700, -480), P(e * 230, -650, -560)], [150, 150, 112, 84, 58], COAT, "that is his real coat", 16, 54, lambda t, k: W.BLUE if t > 0.93 or (k * 7 + int(t * 23)) % 17 == 0 else COAT)
        for m in range(4): fill(w, P(e * (70 + 44 * m), -490 - 66 * m, -470 - 24 * m), P(0.3 * e, 0.3, -1), P(0.5 * e, -1, 0), (84, 18, 74), W.BLUE, "that is his real coat", 446, 1130)
        tube(w, [P(e * 210, -800, -200), P(e * 230, -790, -480), P(e * 230, -800, -640)], [92, 84, 70], WAX, "he is having a sit down", 11, 50, lambda t, k: W.BLUE if k == 3 else WAX)
    for r in range(4): [fill(w, P(-200 + 100 * i, -510 - 70 * r, -370 - 34 * r), P(0, 0.3, -1), X, (66, 17, 94), CASE if i == 2 else W.BLUE if r % 2 else COAT, "that is his real coat", 446, 1130) for i in range(5) if np.linalg.norm(P(-200 + 100 * i, -510 - 70 * r, -370 - 34 * r)) > 485]
    rod(P(-430, -590, -610), P(470, -690, -650), 26, WAX, "he wanted his stick and it was called Dapple", 56, 5); tube(w, [P(-430, -590, -610), P(-500, -560, -606), P(-510, -500, -600)], [16, 17, 15], W.BLUE, "he wanted his stick and it was called Dapple", 6, 34)
    for x in (-800, 800):                                                     # and he has got a box with a light
        for z in (-420, 420): [fill(w, P(x, y, z), P(1, 0, 1), UP, (44, 44, 88), W.BLUE if n % 4 == 0 else CASE, "he has got a box with a light", 446, 1130) for n, y in enumerate(range(-560, 600, 96)) if np.linalg.norm(P(x, y, z)) < 1105]
        for y in (-600, 610): [fill(w, P(x * 0.98, y, -400 + 100 * j), P(1, 0, 0), Z, (44, 40, 94), CASE, "he has got a box with a light", 446, 1130) for j in range(9) if np.linalg.norm(P(x * 0.98, y, -400 + 100 * j)) < 1108]
        for r in range(6): [fill(w, P(x * 1.0, -470 + 190 * r, -300 + 200 * j), P(1, 0, 0), UP, (184, 8, 176), W.BLUE if (r + j) % 2 else CASE, "you can see him through the glass", 446, 1130) for j in range(4) if np.linalg.norm(P(x, -470 + 190 * r, -300 + 200 * j)) < 1090]
    for i in range(-7, 8):
        for z in (-420, 420): p = P(i * 104, 610, z); (fill(w, p, P(0, 0, 1), X, (46, 42, 98), W.BLUE if i % 5 == 0 else CASE, "he has got a box with a light", 446, 1130) if np.linalg.norm(p) < 1108 and not (z < 0 and abs(i) < 3) else None)
        [fill(w, P(i * 104, -905, z), P(0, 1, 0), X, (92, 24, 98), W.BLUE if (i + z // 100) % 4 == 0 else CASE, "he has got a box with a light", 446, 1130) for z in range(-500, 501, 100) if np.linalg.norm(P(i * 104, -905, z)) < 1108]
    for g in (-1, 1):                                                         # the doors are open
        for r in range(10): [fill(w, P(g * (830 + 0.42 * 80 * m), -500 + 104 * r, -460 - 74 * m), P(1, 0, 0.4 * g), UP, (74, 12 if 0 < m < 3 else 32, 98), CASE if m in (0, 3) or r in (0, 9) else W.BLUE, "you can see him through the glass", 446, 1130) for m in range(4) if np.linalg.norm(P(g * (830 + 34 * m), -500 + 104 * r, -460 - 74 * m)) < 1108 and (m in (0, 3) or r % 2 == 0)]
    tp = P(-560, -800, -560); ball(tp, (62, 52, 62), W.BLUE, "he had a teapot and it was called Dick", 26, 13, lambda q: COAT if abs(q[1]) < 0.22 else W.BLUE); tube(w, [tp + P(56, 0, 0), tp + P(100, 34, 0), tp + P(116, 66, 0)], [18, 13, 11], W.BLUE, "he had a teapot and it was called Dick", 6, 26); [fill(w, tp + P(-64 - 26 * math.sin(q), 34 * math.cos(q), 0), Z, P(-math.cos(q), -math.sin(q), 0), (15, 15, 34), COAT, "he had a teapot and it was called Dick", 446, 1130) for q in (0.3, 1.1, 1.9, 2.7)]
    ct = P(520, -790, -590); ball(ct, (84, 60, 56), COAT, "he had a cat and it was a reverend", 26, 13, lambda q: W.BLUE if q[1] < -0.4 else COAT); hh = ct + P(-74, 74, -14); ball(hh, 48, COAT, "he had a cat and it was a reverend", 22, 12, lambda q: W.BLUE if q[2] < -0.8 else COAT); [tube(w, [hh + P(26 * e, 34, 0), hh + P(34 * e, 82, 0)], [18, 6], COAT, "he had a cat and it was a reverend", 5, 24) for e in (-1, 1)]; tube(w, [ct + P(78, -10, 0), ct + P(130, 30, 0), ct + P(124, 110, 0)], [18, 17, 10], COAT, "he had a cat and it was a reverend", 6, 30); fill(w, hh + P(0, -46, -30), P(0, 0.3, -1), X, (22, 13, 74), W.BLUE, "he had a cat and it was a reverend", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had a teapot and it was called Dick", "he had a cat and it was a reverend", "he wanted his stick and it was called Dapple", "he wanted his hat", "it has got his own hair on it", "that is his real coat")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "case": eye([0, 100, -2050], [0, -20, 0], 80),
    "stick": eye([-520, -360, -1560], [-60, -300, -60], 68),
    "side": eye([1180, 160, -1180], [80, 0, 0], 78),
}
PARTS = {"nucleus": "Books", "membrane": "Script", "cytoplasm": ("Specs", "even"), "sky": "Galleries"}
FLORA = [
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Maize", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hops", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Sloth", "Mass", 2), ("Pteridophora", "Time", 4), ("Argusianus", "Charge", 4), ("LaceBug", "Space", 4), ("Quetzal", "Space", 4))]
HIVES = []
