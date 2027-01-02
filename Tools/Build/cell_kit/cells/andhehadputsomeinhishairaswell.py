"""He is taking home what he can carry, he said that was all right.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "andhehadputsomeinhishairaswell"
SEED = 3849
NAME = "He Said Take What You Can Carry So He Wore the Big Boots"
DESCRIPTION = "He had been kind to the king's messengers and the king sent for him and said you can go in the treasury and you can have as much gold dust as you can carry on you. So he went home and he put on a great big tunic with a big fold in the front, and he put on the widest boots that he could find. He stamped it down round his legs, he filled up his front, he put it all through his hair, and then he put some in his mouth. He could hardly walk and his cheeks were all round and he did not look like a person. The king laughed so much that he gave him the same again. He bought some horses with it."
SUBJECT = "Alcmaeon of Athens in the gold dust treasury of Croesus king of Lydia at Sardis, Herodotus, kothornoi boots stuffed with gold, cheeks full of gold dust, tunic bulging, hair sprinkled, chariot race win at Olympia"
ORIGIN = {
    "maker": "a man from Athens who had been kind to some messengers",
    "today": "he has got some in his mouth as well",
    "needs": "as much as you can carry, he did say",
}
GOLDDUST, TUNIC, TREASURY = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # he has filled up his front, and that is the core, and he has got a belt under it
    for r in range(7):
        y = -330 + 40 * r - 60; 
        for n in range(30):
            a = math.tau * (n + 0.5 * (r % 2)) / 30; ph = -0.95 + 0.115 * r; d = P(math.cos(a) * math.cos(ph), math.sin(ph), math.sin(a) * math.cos(ph)); fill(w, d * 470, d, W.unit(UP - d * d[1]), (math.tau * 470 * math.cos(ph) / 30 * 0.90, 11, 48), W.BLUE if r == 6 and n % 2 else TUNIC if (n // 3) % 2 else GOLDDUST if r > 4 else TUNIC, "he had a big tunic on with a fold in it", 446, 1130)
    for e in (-1, 1):
        for i in range(8):
            for j_ in range(6): u, v = i / 7, j_ / 5; a = math.pi / 2 - e * (0.42 + 0.60 * v); ph = 0.88 - 1.15 * u; d = P(math.cos(a) * math.cos(ph), math.sin(ph), -math.sin(a) * math.cos(ph)); (fill(w, d * 474, d, W.unit(UP - d * d[1]), (55 * math.cos(ph) + 6, 10, 66), W.BLUE if j_ == 0 else TUNIC, "he had a big tunic on with a fold in it", 446, 1130))
        tube(w, [P(e * 330, 400, -80), P(e * 520, 300, -170), P(e * 640, 110, -260), P(e * 560, -60, -390)], [92, 80, 66, 48], TUNIC, "he could hardly walk", 11, 54, lambda t, k: W.BLUE if 0.52 < t < 0.60 else TREASURY if t > 0.62 else TUNIC)
    # his cheeks are all round, there is some in there
    h = P(0, 640, -60)
    for r in range(10):
        ph = -1.35 + 0.30 * r; k = max(6, round(math.tau * 158 * math.cos(ph) / 50)); 
        for n in range(k):
            a = math.tau * n / k; d = P(math.cos(a) * math.cos(ph), math.sin(ph), math.sin(a) * math.cos(ph)); f_ = 1 + 0.42 * math.exp(-((abs(d[0]) - 0.75) ** 2 + (d[1] + 0.25) ** 2) / 0.12) * (1 if d[2] < 0.35 else 0.3); fill(w, h + P(d[0] * 158 * f_, d[1] * 172, d[2] * 158), d, W.unit(UP - d * d[1] + P(0.001, 0, 0)), (math.tau * 158 * math.cos(ph) / k * 0.90 * (f_ ** 0.5), 11, 46), GOLDDUST if ph > 0.72 or (d[2] > 0.25 and ph > -0.2) else TREASURY, "he did not look like a person", 446, 1130)
    for e in (-1, 1): [fill(w, h + P(e * 62 + 23 * math.cos(b), 48 + 25 * math.sin(b), -172), -Z, W.unit(P(-math.sin(b), math.cos(b), 0)), (13, 13, 18), W.BLUE if n % 2 else TUNIC, "he did not look like a person", 446, 1130) for n in range(8) for b in [math.tau * n / 8]]; fill(w, h + P(e * 62, 48, -178), -Z, UP, (18, 13, 18), TUNIC, "he did not look like a person", 446, 1130); fill(w, h + P(e * 66, 98, -170), -Z, W.unit(P(1, -0.3 * e, 0)), (13, 13, 58), TUNIC, "he did not look like a person", 446, 1130)
    [fill(w, h + P(-46 + 23 * i, -66 + 4 * (i % 2), -196), -Z, X, (24, 15, 20), GOLDDUST if i % 2 else W.BLUE, "and then he put some in his mouth", 446, 1130) for i in range(5)]
    for i in range(46): a = i * W.GOLDEN; u = (i * 0.618) % 1; d = P(math.cos(a), 0, math.sin(a)); fill(w, h + d * (150 + 34 * u) + UP * (150 + 62 * ((i * 0.7549) % 1)), W.unit(d + UP), W.unit(d - UP * 0.4 + 0.4 * P(-d[2], 0, d[0])), (15, 13, 46), W.BLUE if i % 5 == 0 else GOLDDUST, "he put it all through his hair", 446, 1130)
    # they were the widest boots that he could find
    for e in (-1, 1):
        c = P(e * 215, -560, -230)
        for m in range(6): R = 176 - 15 * m if m < 5 else 118; y = 64 - 52 * m; k = 15; [fill(w, c + P(math.cos(b) * R, y, math.sin(b) * R), W.unit(P(math.cos(b), -0.28, math.sin(b))), UP, (math.tau * R / k * 0.9, 13, 48), W.BLUE if m == 0 and n % 2 else GOLDDUST if m == 1 else TUNIC if (n + m) % 6 == 0 else TREASURY, "he put on the widest boots", 446, 1130) for n in range(k) for b in [math.tau * n / k] if np.linalg.norm(c + P(math.cos(b) * R, y, math.sin(b) * R)) > 452]
        for i in range(24): a = i * W.GOLDEN; r_ = 142 * math.sqrt((i + 0.5) / 24); q = c + P(math.cos(a) * r_, 96 + 40 * (1 - r_ / 142), math.sin(a) * r_); (fill(w, q, W.unit(P(math.cos(a) * 0.5, 1, math.sin(a) * 0.5)), P(-math.sin(a), 0, math.cos(a)), (32, 22, 34), W.BLUE if i % 6 == 0 else GOLDDUST, "he stamped it down round his legs", 446, 1130) if np.linalg.norm(q) > 455 else None)
        for i in range(6): [fill(w, c + P(x * 48 * (1 - 0.05 * i), -232 + 30 * (1 if i > 3 else 0) , -70 - 46 * i), UP, Z, (44, 40, 43), GOLDDUST if i > 2 else TREASURY, "he put on the widest boots", 446, 1130) for x in (-1, 0, 1) if np.linalg.norm(c + P(x * 48, -232, -70 - 46 * i)) < 1085]
    # it was a room and it had only got gold in it
    FY = -835
    for r in range(8):
        R = 60 + 92 * r; k = max(6, round(math.tau * R / 104)); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (86, 10, math.tau * R / k * 0.9), W.BLUE if (n * 2 + r) % 7 == 0 else TREASURY if r % 2 else TUNIC, "it was the king's treasury", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY, math.sin(a) * R)] if np.linalg.norm(q) < 1105]
    for g, (x, z, S) in enumerate(((-560, -250, 1.0), (560, -220, 1.1), (-480, 300, 1.2), (500, 320, 1.1), (30, -640, 0.6))):
        for i in range(44 if S > 0.8 else 22): t = (i + 0.5) / (44 if S > 0.8 else 22); a = i * W.GOLDEN; R = 150 * S * math.sqrt(t); q = P(x + math.cos(a) * R, FY + 22 + 170 * S * (1 - math.sqrt(t)), z + math.sin(a) * R); (fill(w, q, W.unit(P(math.cos(a) * 0.9, 1, math.sin(a) * 0.9)), P(-math.sin(a), 0, math.cos(a)), (30, 17, 36), W.BLUE if i % 7 == 0 else GOLDDUST, "as much as you can carry", 446, 1130) if np.linalg.norm(q) < 1105 else None)
    c = P(395, FY + 8, -520); f = W.unit(P(-0.7, 0, -0.5)); man(w, c, UP, f, TREASURY, 1.75, ((1.3, 1.1), (1.2, 1.0)), 0.1, part="the king laughed so much that he gave him it twice"); hd(c + UP * 343, 50, f, W.BLUE, TREASURY, "the king laughed so much that he gave him it twice", True); [fill(w, c + UP * 406 + P(math.cos(b), 0, math.sin(b)) * 44, P(math.cos(b), 0, math.sin(b)), UP, (24, 11, 50), GOLDDUST, "the king laughed so much that he gave him it twice", 446, 1130) for b in [math.tau * n / 8 for n in range(8)]]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he did not look like a person", "and then he put some in his mouth", "he put it all through his hair", "he put on the widest boots", "the king laughed so much that he gave him it twice", "he could hardly walk")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "whole": eye([0, 150, -1950], [0, 0, 0], 66),
    "cheeks": eye([250, 800, -1250], [0, 600, -80], 42),
    "boots": eye([-300, -250, -1750], [30, -640, -300], 46),
}
PARTS = {"nucleus": "Druse", "membrane": "Chandeliers", "cytoplasm": ("Grain", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DragonTree", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1},
    {"species": "Saguaro", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ostrich", "Space", 2), ("Watusi", "Charge", 2), ("Chlamyphorus", "Mass", 4), ("Upupa", "Time", 4), ("Oryx", "Space", 2))]
HIVES = []
