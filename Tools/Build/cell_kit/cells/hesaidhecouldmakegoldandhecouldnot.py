"""He has been locked in and he has made a cup.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaidhecouldmakegoldandhecouldnot"
SEED = 3824
NAME = "He Had Said That He Could Do Gold and He Could Not"
DESCRIPTION = "It is a cup and he is behind it, and the door is locked. Johann Bottger, in Saxony. It was in 1701, and he was nineteen, and he worked in a chemist's. And he did a trick with a coin for his friends, and he said that he could make gold. And it was a silly thing to say, because the King heard about it. In fact two kings did. And he ran away, and the other one caught him, and he locked him up in a castle, and he said right then. And he tried for years. He got out twice and they brought him back. And over the door he wrote, God made a gold maker into a potter. Because there was another man there, and he was trying to make a cup. You could only get cups from China, and the King had thousands of them, he once swapped a whole lot of soldiers for some jars. And nobody knew how they did it. And they tried it in the oven, with this clay and with that clay, and the bricks melted. And they took a pot out and it was red hot, and they dropped it in a bucket of water. And it did not break. It was white, and you could see your fingers through it."
SUBJECT = "johann friedrich bottger, imprisoned alchemist who discovered meissen porcelain for augustus the strong"
ORIGIN = {
    "maker": "a king who had thousands of cups, and a boy who had shown off",
    "today": "they have dropped it in the bucket and it is all right",
    "needs": "to go home, and it is not gold but look",
}
CUPS, DOOR, GUARD = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # it is a teapot and it did not break, and the core is the tea
    def pot(t, n, m): return CUPS if (n + m) % 9 else GUARD
    for m in range(15):
        ph = math.radians(24 + 128 * m / 14); k = round(44 * math.sin(ph))
        for n in range(k):
            a = math.tau * (n + 0.5 * (m % 2)) / k; o = P(math.cos(a) * math.sin(ph), math.cos(ph), math.sin(a) * math.sin(ph)); q = o * P(640, 530, 600)
            fl = math.hypot(q[0], q[1] + 10)
            if (o[2] < 0 and fl < 330) or np.linalg.norm(q) < 465: continue
            band = m in (2, 12); pet = o[2] < 0 and 330 <= fl < 455
            fill(w, q, W.unit(o), P(-math.sin(a), 0, math.cos(a)), (96, 9, math.tau * 620 * math.sin(ph) / k * 0.92), (W.BLUE if n % 2 else GUARD) if band else (DOOR if int(math.atan2(q[1], q[0]) * 8 / math.pi + 16) % 2 else W.BLUE) if pet else CUPS, "it did not break and it was white", 446, 1130)
    tube(w, [P(560, -140, -60), P(740, -40, -90), P(840, 170, -110), P(940, 330, -120)], [140, 100, 70, 58], CUPS, "it did not break and it was white", 15, 54, lambda t, k: W.BLUE if t > 0.86 else GUARD if k == 4 else CUPS, th=10); tube(w, [P(-560, 270, -40), P(-780, 380, -60), P(-950, 220, -80), P(-900, -20, -80), P(-600, -210, -50)], [48, 50, 52, 48, 44], CUPS, "it did not break and it was white", 10, 54, lambda t, k: GUARD if int(t * 16) % 4 == 0 else CUPS, th=11)
    for m, (y, R) in enumerate(((520, 300), (580, 262), (636, 196), (682, 116))): k = round(math.tau * R / 70); [fill(w, P(math.cos(v) * R, y, math.sin(v) * R), W.unit(P(math.cos(v) * 0.5, 1, math.sin(v) * 0.5)), P(-math.sin(v), 0, math.cos(v)), (76, 12, math.tau * R / k * 0.92), W.BLUE if m == 0 else CUPS, "it did not break and it was white", 446, 1130) for n in range(k) for v in [math.tau * (n + 0.5 * (m % 2)) / k]]
    ball(P(0, 752, 0), 58, DOOR, "it did not break and it was white", 30, 11)
    # he locked him up in a castle, with a lock on
    for n in range(23):
        a = math.radians(14 + 152 * n / 22); o = P(math.cos(a), 0, math.sin(a)); L = math.radians(152 / 22) * 900
        for m in range(13):
            q = o * 900 + UP * (-690 + 104 * m)
            if np.linalg.norm(q) > 1100 or (n % 4 == 2 and 3 < m < 9): continue
            fill(w, q, -o, UP, (97, 10, L * 0.9), W.BLUE if m % 6 == 1 or (n % 4 in (1, 3) and 3 < m < 9 and m % 2) else DOOR, "he locked him up in a castle", 446, 1130)
    # and they dropped it in a bucket of water, and he is holding the tongs
    c = P(-60, -880, -540)
    for m in range(4): [fill(w, c + UP * 50 * m + P(math.cos(v), 0, math.sin(v)) * (92 + 9 * m), W.unit(P(math.cos(v), 0, math.sin(v))), UP, (47, 14, 46), W.BLUE if m == 2 else DOOR, "they dropped it in a bucket of water", 446, 1130) for v in np.linspace(0, math.tau, 14, endpoint=False)]
    tube(w, [c + UP * 226, c + UP * 262, c + UP * 306], [26, 50, 58], CUPS, "they dropped it in a bucket of water", 11, 30, lambda t, k: W.BLUE if t > 0.8 else CUPS); [ball(c + P(70 * math.cos(2.4 * i) * (0.6 + 0.1 * i), 220 + 34 * i, 60 * math.sin(2.4 * i)), 13 + i % 3 * 4, W.BLUE, "they dropped it in a bucket of water", 11, 9) for i in range(11)]
    b = P(-360, -900, -470); g = W.unit(P(0.95, 0, -0.3)); s_ = np.cross(UP, g); man(w, b, UP, g, GUARD, 1.7, ((1.2, 2.1), (1.2, 2.1)), 0.5, part="he had said that he could make gold"); hd(b + UP * 333, 51, g, W.BLUE, DOOR, "he had said that he could make gold", True); [rod(b + UP * 330 + g * 130 + s_ * 20 * e, c + UP * 296 - g * 46 + s_ * 26 * e, 10, W.BLUE, "they dropped it in a bucket of water", 40) for e in (-1, 1)]
    # and there is the King, he wanted some gold, and he has got some more jars
    b = P(330, -900, -480); g = W.unit(P(-0.75, 0, -0.65)); s_ = np.cross(UP, g); man(w, b, UP, g, DOOR, 1.95, ((0.5, 0.8), (1.2, 2.3)), 0.3, part="the King had thousands of them"); h = b + UP * 382; hd(h, 58, g, W.BLUE, W.BLUE, "the King had thousands of them", True); [fill(w, h + P(math.cos(v), 0, math.sin(v)) * 56 + UP * (50 + 12 * (i % 2)), P(math.cos(v), 0, math.sin(v)), UP, (34 + 26 * (i % 2), 13, 33), CUPS, "the King had thousands of them", 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 10, endpoint=False))]; [[fill(w, b + UP * (300 - 56 * m) - g * (54 + 16 * m) + s_ * (60 + 8 * m) * j_ * 0.8, -g, UP, (54, 12, 54 + 6 * m), W.BLUE if m == 4 else GUARD, "the King had thousands of them", 446, 1130) for j_ in (-1, 0, 1)] for m in range(5)]
    for i in range(6): c = P(520 + 62 * (i % 3) - 20 * (i // 3), -900, -330 + 100 * (i // 3) - 60 * (i % 3) * 0); c = P(540 + 100 * (i % 3) * 0.9, -900, -340 + 130 * (i // 3)); (tube(w, [c, c + UP * 60, c + UP * 130, c + UP * 180, c + UP * 210], [30, 50, 56, 26, 36], (GUARD, CUPS)[i % 2], "he swapped a whole lot of soldiers for some jars", 9, 36, lambda t, k, i=i: W.BLUE if int(t * 9) % 3 == 1 else (GUARD, CUPS)[i % 2]) if np.linalg.norm(c) < 1100 else None)
    for i in range(5): b = P(-520 - 70 * i, -905, -330 + 105 * i); g = W.unit(P(0.3, 0, -1)); (man(w, b, UP, g, GUARD, 1.25, ((0.2, 0.3), (0.2, 0.3)), 0.4, part="he swapped a whole lot of soldiers for some jars"), hd(b + UP * 245, 38, g, W.BLUE, DOOR, "he swapped a whole lot of soldiers for some jars"), tube(w, [b + UP * 270, b + UP * 350], [42, 26], CUPS, "he swapped a whole lot of soldiers for some jars", 8, 36)) if np.linalg.norm(b) < 1100 else None
    for r in range(6): R = 330 + 118 * r; k = round(math.tau * R / 118); [fill(w, P(math.cos(a) * R, -918, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (110, 10, math.tau * R / k * 0.92), W.BLUE if (n + r) % 2 else GUARD, "they tried it with this clay and with that clay", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 918) < 1112]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they dropped it in a bucket of water", "he had said that he could make gold", "the King had thousands of them", "he swapped a whole lot of soldiers for some jars")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bucket": eye([-150, -450, -1750], [-160, -690, -500], 44),
    "king": eye([450, -400, -1700], [400, -680, -440], 44),
    "pot": eye([-400, 500, -1700], [0, 60, 0], 66),
}
PARTS = {"nucleus": "Cauldron", "membrane": "Birdcages", "cytoplasm": ("Ash", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Warthog", "Time", 4), ("Gallus", "Mass", 4), ("Cockroach", "Time", 4), ("Phrynosoma", "Space", 4), ("Cordylus", "Charge", 4))]
HIVES = []
