"""They have put her through to the wrong one.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shewasmarriedtotheotherundertaker"
SEED = 3826
NAME = "It Was Always Engaged So He Made One With No Lady in It"
DESCRIPTION = "It is a telephone and there is nobody in the middle of it. Almon Strowger, in Kansas City. It was in about 1889, and he was an undertaker. And it had gone quiet. There was another undertaker in the town, and he was very busy. And you had to ask the lady, in those days, you picked it up and you said can I have the undertaker please, and she put a plug in a hole. And the lady was married to the other one. And a friend of his died, and he read about it in the paper, and it was the other man that did it. And he sat in his shop and he thought, what if there was not a lady. He got a box, it was a round box that his collars came in, and he stuck pins in it, in rows, ten and ten. And he had a pencil, in the middle, and it went up and it went round, and it stopped at a pin. And that was it, that was a hundred people. You did it yourself with some buttons. And they opened one in a town in Indiana, and there was a band, and they said no girls, no cross words, no wrong number. And he sold it and he bought a hotel. It went on clicking like that for about a hundred years."
SUBJECT = "almon strowger, undertaker, and the automatic telephone exchange switch made with a collar box and pins"
ORIGIN = {
    "maker": "an undertaker who had gone quiet",
    "today": "it has found the right one, all by itself, click click click",
    "needs": "a number, and please do not shout",
}
PHONE, LADY, TOWN = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # it was a round box that his collars came in, and he stuck pins in it, and the core is in the middle
    for m in range(10):
        y = -430 + 96 * m; k = 40
        for n in range(k):
            v = math.radians(-32 + 244 * n / (k - 1)); o = P(math.cos(v), 0, math.sin(v)); L = math.radians(244 / (k - 1)) * 640; q = o * 640 + UP * y
            fill(w, q, -o, UP, (90, 9, L * 0.92), W.BLUE if m in (0, 9) else PHONE if (n // 4) % 2 else TOWN, "it was a round box that his collars came in", 446, 1130)
            if n % 4 == 2 and 0 < m < 9: a0 = o * 632 + UP * y; hot = (n // 4 == 5 and m == 5); rod(a0, a0 - o * 82, 16, LADY if hot else W.BLUE, "he stuck pins in it in rows", 41); ball(a0 - o * 96, 26 if hot else 20, LADY if hot else PHONE, "he stuck pins in it in rows", 17, 10)
    # it went up and it went round and it stopped at a pin
    v = math.radians(-32 + 244 * 22 / 39); tip = P(math.cos(v), 0, math.sin(v)) * 520 + UP * 50; tube(w, [P(0, 470, 0), P(0, 700, 0), P(0, 860, 0), P(0, 960, 0)], [70, 50, 50, 84], LADY, "it went up and it went round", 13, 48, lambda t, k: W.BLUE if int(t * 14) % 3 == 0 else LADY); disc(P(0, 480, 0), -UP, 250, LADY, "it went up and it went round", 60, 13, lambda t: W.BLUE if t > 0.82 else LADY)
    for i in range(20): a = math.tau * i / 20; fill(w, P(math.cos(a) * 292, 490, math.sin(a) * 292), P(math.cos(a), 0, math.sin(a)), UP, (54, 50, 46), LADY, "it went up and it went round", 446, 1130)
    # you picked it up and you said can I have the undertaker please
    c = P(-380, -860, -480); disc(c, UP, 118, PHONE, "you picked it up and you said can I have the undertaker", 38, 26, lambda t: W.BLUE if t > 0.8 else PHONE); tube(w, [c + UP * 20, c + UP * 90, c + UP * 330], [52, 30, 28], PHONE, "you picked it up and you said can I have the undertaker", 9, 42, lambda t, k: W.BLUE if 0.4 < t < 0.5 else PHONE); g = W.unit(P(0.25, 0.1, -1)); tube(w, [c + UP * 350 - g * 20, c + UP * 352 + g * 40, c + UP * 356 + g * 96], [30, 34, 74], PHONE, "you picked it up and you said can I have the undertaker", 12, 34, lambda t, k: W.BLUE if t > 0.86 else PHONE); s_ = np.cross(UP, g); rc = c + UP * 270 + s_ * 90; tube(w, [rc + UP * 70, rc, rc - UP * 60, rc - UP * 94], [26, 25, 34, 62], PHONE, "you picked it up and you said can I have the undertaker", 11, 34, lambda t, k: W.BLUE if t > 0.86 else PHONE); tube(w, [rc + UP * 70, rc + UP * 40 + s_ * 80, rc - UP * 160 + s_ * 90, c + UP * 30 + s_ * 100], [8, 8, 8, 8], LADY, "you picked it up and you said can I have the undertaker", 4, 34)
    # and she put a plug in a hole, and she was married to the other one
    b = P(370, -890, -590); g = W.unit(P(0.22, 0, 0.97)); s_ = np.cross(UP, g); sit(w, b + UP * 80, g, LADY, 1.7, ((1.2, 2.2), (1.2, 1.7)), "the lady was married to the other one"); h = b + UP * 296; hd(h, 53, g, W.BLUE, LADY, "the lady was married to the other one", True); ball(h + UP * 50 - g * 14, P(44, 36, 44), LADY, "the lady was married to the other one", 21, 9); [fill(w, h + (UP * math.sin(v) + s_ * math.cos(v)) * 66, UP * math.sin(v) + s_ * math.cos(v), g, (26, 14, 30), PHONE, "the lady was married to the other one", 446, 1130) for v in np.linspace(0, math.pi, 9)]
    q = b + g * 210 + UP * 190
    for i in range(-3, 4):
        for j_ in range(-2, 4): fill(w, q + s_ * 54 * i + UP * 54 * j_, -g, UP, (51, 16, 51), W.BLUE if (i + j_) % 2 else TOWN, "she put a plug in a hole", 446, 1130); (fill(w, q + s_ * 54 * i + UP * 54 * j_ - g * 16, -g, UP, (17, 12, 17), LADY, "she put a plug in a hole", 446, 1130) if (i * 2 + j_) % 3 == 0 else None)
    for i in range(4): p0 = q + s_ * (54 * (i * 2 - 3)) + UP * (54 * (i % 3)) - g * 20; p1 = q + s_ * (30 * (i - 1)) - UP * 118 - g * 90; tube(w, [p0, (p0 + p1) / 2 - g * 50 - UP * 40, p1], [8, 8, 8], LADY, "she put a plug in a hole", 4, 32)
    # he was an undertaker, and it had gone quiet
    b = P(560, -890, -150); b = P(-30, -900, -520); g = W.unit(P(-0.4, 0, -0.9)); s_ = np.cross(UP, g); man(w, b, UP, g, TOWN, 1.5, ((0.9, 2.5), (0.3, 0.4)), 0.2, part="he was an undertaker and it had gone quiet"); h = b + UP * 294; hd(h, 45, g, W.BLUE, TOWN, "he was an undertaker and it had gone quiet"); tube(w, [h + UP * 34, h + UP * 44, h + UP * 130], [68, 43, 46], TOWN, "he was an undertaker and it had gone quiet", 10, 34, lambda t, k: PHONE if 0.25 < t < 0.45 else TOWN)
    for i in range(5):
        a = math.radians(26 + 32 * i); o = P(math.cos(a), 0, math.sin(a)); s2 = P(-math.sin(a), 0, math.cos(a)); c = o * 900 + UP * -560; [fill(w, c + s2 * 52 * (u - 1) * (0.7 + 0.12 * min(m, 5) - 0.18 * max(0, m - 4)) * 1.3 + UP * (-260 + 84 * m), -o, UP, (80, 18, 58 * (0.7 + 0.1 * min(m, 5))), W.BLUE if u == 1 and m in (2, 5) else TOWN, "he was an undertaker and it had gone quiet", 446, 1130) for m in range(7) for u in range(3)]
    for i in range(5):
        a = math.radians(10 + 32 * i); o = P(math.cos(a), 0, math.sin(a)) * 900; 
        if i in (0, 4) or True: p0 = o - UP * 760; p1 = o + UP * 420; rod(p0, p1, 26, TOWN, "there was no lady", 66); s2 = P(-math.sin(a), 0, math.cos(a)); [rod(o + UP * y - s2 * 110, o + UP * y + s2 * 110, 18, LADY, "there was no lady", 50) for y in (300, 380)]
    for y in (320, 400):
        pts = [P(math.cos(math.radians(d_)) * 900, y - 46 * abs(math.sin(math.radians((d_ - 10) / 32 * 180))), math.sin(math.radians(d_)) * 900) for d_ in range(10, 139, 8)]; tube(w, pts, [9] * len(pts), W.BLUE, "there was no lady", 4, 70)
    for r in range(6): R = 330 + 118 * r; k = round(math.tau * R / 118); [fill(w, P(math.cos(a) * R, -920, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (110, 10, math.tau * R / k * 0.92), W.BLUE if (n + 2 * r) % 6 == 0 else TOWN if (n + r) % 2 else LADY, "there was another undertaker in the town and he was busy", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 920) < 1112]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the lady was married to the other one", "she put a plug in a hole", "you picked it up and you said can I have the undertaker", "he was an undertaker and it had gone quiet")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "lady": eye([150, -300, -1750], [370, -680, -480], 42),
    "phone": eye([-300, -350, -1750], [-320, -680, -480], 44),
    "pins": eye([-500, 500, -1650], [0, 40, 100], 66),
}
PARTS = {"nucleus": "Clocks", "membrane": "Signals", "cytoplasm": ("Button", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Corgi", "Charge", 4), ("Mouse", "Mass", 4), ("Earwig", "Time", 4), ("Tapirus", "Space", 2), ("Silverfish", "Mass", 5))]
HIVES = []
