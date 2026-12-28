"""They left some wheat out, and they were too mean to throw it away.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasonasundayandtheywerebothcalledaway"
SEED = 3803
NAME = "They Rolled It and It All Came Out in Separate Bits"
DESCRIPTION = "There were two brothers, and they had a sort of a hospital, and people went there to be told off. And they were not allowed meat, and they were not allowed coffee, and they had to laugh for an hour after dinner, and somebody hosed them. And the big brother was a doctor, and he had a white suit, and he had a white parrot on his shoulder. And the little one did all of the work. And the toast was so hard that a lady broke her teeth, and she wanted ten dollars. So they were trying to make something soft. And they boiled some wheat. And then somebody wanted them, and they went away, and they left it, and it was two days. And it had gone a bit off. And it had cost money, so they did not like to waste it. And they put it through the rollers, and they thought that it would come out in a sheet. And it did not. It came out as flakes. It was one for every bit of wheat. And they put them in the oven, and they went crunchy. And everybody in the hospital wanted some more, and that was unusual. And then he did it with corn. And the little brother said, what about some sugar. And the big one went purple. And there was a man staying there, for his stomach, and he looked in the kitchen, and he went across the road and he started doing it himself. And then there were a hundred factories in that one town. And the brothers did not speak. And the little one put his name on it, in red, in his own writing. And it is still there. It is next to the milk."
SUBJECT = "The Kellogg brothers at the Battle Creek Sanitarium in Michigan in 1894, and the stale wheat that became cereal flakes."
ORIGIN = {
    "maker": "two brothers who do not speak",
    "today": "it has gone crunchy",
    "needs": "some sugar, but do not tell the big one",
}
ROLLER, SPA, FLAKE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # they put it through the rollers, and it came out as flakes, and the core is the bit in the middle
    for y, tw in ((590, 1), (-20 + 0, 0)):
        if not tw: continue
        for i in range(-9, 10):
            k = 20
            for n in range(k):
                v = math.tau * (n + 0.5 * (i % 2)) / k; q = P(88 * i, y + 150 * math.sin(v), 60 + 150 * math.cos(v)); (fill(w, q, P(0, math.sin(v), math.cos(v)), X, (math.tau * 150 / k * 0.92, 11, 83), W.BLUE if (n + i) % 10 == 0 else ROLLER, "they put it through the rollers", 446, 1130) if 470 < np.linalg.norm(q) < 1090 else None)
        for i in range(-9, 10):
            for n in range(18):
                v = math.tau * (n + 0.5 * (i % 2)) / 18; q = P(88 * i, y + 40 + 130 * math.sin(v), -290 + 130 * math.cos(v)); (fill(w, q, P(0, math.sin(v), math.cos(v)), X, (math.tau * 130 / 18 * 0.92, 11, 83), W.BLUE if (n - i) % 9 == 0 else SPA if i % 5 == 0 else ROLLER, "they put it through the rollers", 446, 1130) if 470 < np.linalg.norm(q) < 1090 else None)
    for e in (-1, 1):
        for x in (850,): [fill(w, P(x * e, 640 - 90 * m, 60 + 60 * j_), X * e, UP, (54, 24, 84), W.BLUE if m % 4 == 0 else SPA, "they put it through the rollers", 446, 1130) for m in range(14) for j_ in (-1, 1) if np.linalg.norm(P(x, 640 - 90 * m, 60 + 60 * j_)) < 1085]
    wh = P(930, 590, -10); [fill(w, wh + P(0, math.cos(v), math.sin(v)) * 118, P(0, math.cos(v), math.sin(v)), P(0, -math.sin(v), math.cos(v)), (24, 24, 56), SPA, "they put it through the rollers", 446, 1130) for v in np.linspace(0, math.tau, 12, endpoint=False) if np.linalg.norm(wh + P(0, math.cos(v), math.sin(v)) * 118) < 1140]
    # it was one for every bit of wheat, and it is coming down like leaves
    for i in range(170):
        a = i * 2.39996; u = (i * 0.7549) % 1; R = 470 + 250 * ((i * 0.5698) % 1); q = P(math.cos(a) * R, 470 - 900 * u, math.sin(a) * R * 0.75 - 40)
        if not 500 < np.linalg.norm(q) < 1050: continue
        n_ = W.unit(P(math.sin(2.3 * i), 0.8, math.cos(1.7 * i))); t_ = W.tangent_pair(n_)[0]; s_ = np.cross(n_, t_); fill(w, q, n_, t_, (62, 11, 34), FLAKE, "it came out as flakes", 446, 1130); fill(w, q + s_ * 0 + t_ * 26 + n_ * 9, W.unit(n_ - t_ * 0.6), s_, (52, 10, 26), W.BLUE if i % 4 == 0 else FLAKE, "it came out as flakes", 446, 1130)
    # there is a bowl, and there is a spoon, and it is next to the milk
    for m, (R, y) in enumerate(((560, -500), (540, -580), (480, -660), (390, -730), (270, -780))): k = max(12, round(math.tau * R / 104)); [fill(w, P(math.cos(a) * R, y, math.sin(a) * R - 60), W.unit(P(math.cos(a), -0.35 * m, math.sin(a))), W.unit(P(-math.cos(a) * 0.3 * m, -1, -math.sin(a) * 0.3 * m)), (math.tau * R / k * 0.92, 11, 80), W.BLUE if m == 1 and n % 2 else ROLLER if m == 3 else SPA, "it is next to the milk", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (m % 2)) / k]]
    for r in range(4): R = 130 + 118 * r; k = max(6, round(math.tau * R / 100)); [fill(w, P(math.cos(a) * R, -548 + 12 * math.sin(3 * n + r), math.sin(a) * R - 60), W.unit(UP + 0.25 * P(math.sin(5 * n), 0, math.cos(4 * n + r))), P(-math.sin(a), 0, math.cos(a)), (92, 13, math.tau * R / k * 0.88), W.BLUE if (n + r) % 3 == 0 else FLAKE, "it is next to the milk", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k]]
    sp = [P(300, -540, -330), P(480, -420, -440), P(640, -290, -540), P(780, -170, -620)]; [fill(w, sp[0] + (sp[3] - sp[0]) * (i + 0.5) / 11, W.unit(P(-0.4, 0.8, -0.5)), W.unit(sp[3] - sp[0]), (34 if i > 1 else 86, 16, 62), W.BLUE if i % 3 == 1 else ROLLER, "it is next to the milk", 446, 1130) for i in range(11)]
    # the big brother was a doctor, and he had a white suit, and he had a white parrot on his shoulder
    b = P(-560, -850, -460); b = P(-600, -790, -440); g = W.unit(P(0.6, 0, -0.75)); s_ = np.cross(UP, g); man(w, b, UP, g, W.BLUE, 1.9, ((0.5, 0.6), (1.2, 2.0)), 0.2, part="he had a white suit and he had a white parrot on his shoulder"); h = b + UP * 372; hd(h, 60, g, W.BLUE, SPA, "he had a white suit and he had a white parrot on his shoulder"); [fill(w, h + g * (56 - 4 * m) - UP * (40 + 26 * m), g, UP, (54 - 13 * m, 15, 24), SPA, "he had a white suit and he had a white parrot on his shoulder", 446, 1130) for m in range(3)]; [fill(w, b + g * 72 + UP * (300 - 34 * m), g, UP, (22, 13, 31), ROLLER, "he had a white suit and he had a white parrot on his shoulder", 446, 1130) for m in range(4)]; pc = b + UP * 366 - s_ * 104; ball(pc, P(32, 46, 32), W.BLUE, "he had a white suit and he had a white parrot on his shoulder", 18, 9); ball(pc + UP * 60 + g * 8, 26, W.BLUE, "he had a white suit and he had a white parrot on his shoulder", 14, 9); fill(w, pc + UP * 54 + g * 38, W.unit(g + UP * 0.6), UP, (15, 13, 26), ROLLER, "he had a white suit and he had a white parrot on his shoulder", 446, 1130); [fill(w, pc + UP * (92 + 8 * i) - g * (4 + 15 * i), s_, W.unit(UP - g * 0.5 * i), (11, 9, 38), FLAKE, "he had a white suit and he had a white parrot on his shoulder", 446, 1130) for i in range(3)]
    # and the little one did all of the work, and he said what about some sugar
    b = P(500, -790, -620); g = W.unit(P(-0.75, 0, -0.5)); man(w, b, UP, g, SPA, 1.45, ((1.3, 1.8), (1.2, 1.5)), 0.4, part="the little one did all of the work"); h = b + UP * 284; hd(h, 47, g, W.BLUE, ROLLER, "the little one did all of the work"); sk = b + g * 130 + UP * 120; tube(w, [sk, sk + UP * 60, sk + UP * 120], [56, 62, 44], FLAKE, "he said what about some sugar", 9, 38, lambda t, k: W.BLUE if k % 3 == 0 else FLAKE); [ball(sk + P(-20 * i, 140 - 12 * i * i, -20), 9, W.BLUE, "he said what about some sugar", 8, 8) for i in range(4)]
    # and they had to laugh for an hour, and somebody hosed them
    for n in range(10): a = math.radians(8 + 18.2 * n); b = P(math.cos(a) * 830, -560, math.sin(a) * 830); g = W.unit(P(-math.cos(a), 0, -math.sin(a))); C_ = (SPA, ROLLER, FLAKE)[n % 3]; sit(w, b + UP * 40, g, C_, 1.3, ((0.9, 2.6), (0.9, 2.6)) if n % 2 else ((0.6, 1.0), (0.6, 1.0)), "they had to laugh for an hour after dinner"); hd(b + UP * 202, 42, W.unit(g + UP * 0.6), W.BLUE, C_, "they had to laugh for an hour after dinner", n % 3 == 0); [fill(w, b + P(0, -20 + 64 * m, 0) - g * 44, g, UP, (118, 13, 60), W.BLUE if m == 1 else SPA, "they had to laugh for an hour after dinner", 446, 1130) for m in range(2)]
    for r in range(3): R = 740 + 100 * r; k = round(math.radians(216) * R / 116); [fill(w, P(math.cos(a) * R, -590, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (94, 10, math.radians(216) * R / k * 0.92), W.BLUE if (n + r) % 3 == 0 else SPA, "they had to laugh for an hour after dinner", 446, 1130) for n in range(k) for a in [math.radians(-18 + 216 * (n + 0.5) / k)] if math.hypot(R, 590) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had a white suit and he had a white parrot on his shoulder", "the little one did all of the work", "they had to laugh for an hour after dinner", "it came out as flakes")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "doctor": eye([-450, -250, -1700], [-520, -520, -440], 44),
    "sugar": eye([550, -350, -1650], [470, -620, -600], 42),
    "rollers": eye([500, 700, -1650], [50, 350, -100], 64),
}
PARTS = {"nucleus": "Molecule", "membrane": "Signals", "cytoplasm": ("Grain", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Fig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Raccoon", "Time", 2), ("Cockroach", "Time", 3), ("Mouse", "Mass", 4), ("Myrmecobius", "Space", 4), ("Squirrel", "Space", 2))]
HIVES = []
