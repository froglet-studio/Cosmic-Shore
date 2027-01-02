"""It is his wedding, and he is looking at the barrels.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thebrideaskedhimwhathewasthinkingabout"
SEED = 3797
NAME = "He Only Put a Stick In and He Said How Much It Was"
DESCRIPTION = "He had been married before, and she had died, and he wanted to do it properly. So he had made a list, and there were eleven ladies on it, and he gave them all marks. And number four was tall. And he picked number five. And it was the wedding. And everybody was dancing, and they had got some wine in, because it had been a good year and it was cheap, all the way down the Danube, and there were barrels all along the bank. And the wine man came to see how much there was. And he had got a stick. And he put it in at the hole, slantwise, until it touched the corner, and he pulled it out, and he looked where it was wet. And he said, that will be so much. And he did it to a fat one, and he did it to a long thin one, and it was the same stick. And the man who was getting married said, wait. That cannot be right. And he got down on his knees in his good stockings. And he thought, if I cut it in slices, very thin, thinner than ham. And then I add up all the slices. And somebody put a hat on him. And his new wife was standing there, and she had flowers on her head, and they were waiting to do the cake. And he had already done where the planets go. That was before. And he said, it is a very good shape, a barrel, they have got it nearly exactly right and they do not know. And she said, who do not? And she sat down on one. And she was the right one. She waited until he had got to the end."
SUBJECT = "Johannes Kepler at his second wedding in Linz in 1613, watching the wine gauger's rod, and his New Solid Geometry of Wine Barrels."
ORIGIN = {
    "maker": "a man who had already done where the planets go",
    "today": "he has got to the end, and it is nearly dark",
    "needs": "some cake, they were waiting to do the cake",
}
BARREL, RIVER, WEDDING = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # it is a barrel, and he has cut it in slices, thinner than ham, and the core is in the middle
    for m in range(-5, 6):
        x = 150 * m; R = 590 - 6.4 * m * m; k = 34
        for n in range(k):
            a = math.tau * (n + 0.5 * (m % 2)) / k; o = P(0, math.cos(a), math.sin(a)); q = P(x, 0, 0) + o * R + UP * 40
            if math.sin(a) < -0.35 and abs(m) < 4 and math.cos(a) < 0.75: continue
            fill(w, q, o, X, (math.tau * R / k * 0.92, 12, 92), W.BLUE if (m + 5) % 5 == 2 and n % 2 else RIVER if abs(m) in (1, 4) else BARREL, "if I cut it in slices and then I add up all the slices", 446, 1130)
        if abs(m) in (1, 4): [fill(w, P(x, 40, 0) + P(0, math.cos(a), math.sin(a)) * (R + 24), P(0, math.cos(a), math.sin(a)), P(0, -math.sin(a), math.cos(a)), (30, 13, math.tau * R / 30 * 0.92), WEDDING, "if I cut it in slices and then I add up all the slices", 446, 1130) for a in np.linspace(0, math.tau, 30, endpoint=False) if not (math.sin(a) < -0.35 and abs(m) < 4 and math.cos(a) < 0.75)]
    for e in (-1, 1):
        for r in range(5): R = 90 + 88 * r; k = max(6, round(math.tau * R / 96)); [fill(w, P(806 * e, 40 + math.cos(a) * R, math.sin(a) * R), X * e, P(0, -math.sin(a), math.cos(a)), (83, 11, math.tau * R / k * 0.92), W.BLUE if r == 2 and n % 2 else BARREL, "if I cut it in slices and then I add up all the slices", 446, 1130) for n in range(k) for a in [math.tau * n / k] if np.linalg.norm(P(806, 40 + math.cos(a) * R, math.sin(a) * R)) < 1070]
    # the wine man put it in at the hole, slantwise, until it touched the corner
    p0, p1 = P(120, 860, -330), P(640, -330, -480); d = W.unit(p1 - p0); [fill(w, p0 + d * 62 * i, -Z, d, (24, 20, 57), WEDDING if i > 13 else W.BLUE if i % 2 else RIVER, "he had got a stick and he put it in at the hole", 446, 1130) for i in range(21) if 480 < np.linalg.norm(p0 + d * 62 * i) < 1080]
    # he was the one who was getting married, and he got down on his knees in his good stockings
    b = P(-420, -760, -600); g = W.unit(P(0.8, 0, -0.5)); s_ = np.cross(UP, g); tube(w, [b - g * 70 + UP * 26, b + UP * 40, b + UP * 90], [36, 40, 62], W.BLUE, "he got down on his knees in his good stockings", 9, 38); tube(w, [b + UP * 90, b + UP * 190 + g * 30, b + UP * 270 + g * 66], [68, 74, 62], WEDDING, "he got down on his knees in his good stockings", 11, 40, lambda t, k: W.BLUE if k % 4 == 1 else WEDDING); h = b + UP * 350 + g * 100; hd(h, 56, g, W.BLUE, BARREL, "he got down on his knees in his good stockings"); [fill(w, h + g * (46 - 4 * m) - UP * (44 + 24 * m), g, UP, (36 - 8 * m, 14, 22), BARREL, "he got down on his knees in his good stockings", 446, 1130) for m in range(3)]; disc(b + UP * 286 + g * 74, W.unit(UP + g * 0.5), 82, W.BLUE, "he got down on his knees in his good stockings", 28, 10); disc(h + UP * 52, W.unit(UP + s_ * 0.35), 72, WEDDING, "somebody put a hat on him", 27, 11); ball(h + UP * 74, P(40, 32, 40), WEDDING, "somebody put a hat on him", 18, 9); [tube(w, [b + UP * 240 + g * 60 + s_ * 66 * e, b + UP * 210 + g * 150 + s_ * 50 * e, b + UP * 250 + g * 220 + s_ * 20 * e], [25, 21, 16], WEDDING, "he got down on his knees in his good stockings", 7, 38) for e in (-1, 1)]
    def cask(c, d, R, L, C_, C2, part):
        d = W.unit(d); a1, a2 = W.tangent_pair(d)
        for m in range(-2, 3): RR = R * (1 - 0.05 * m * m); k = max(8, round(math.tau * R / 50)); [fill(w, c + d * L / 5 * m + o * RR, o, d, (math.tau * RR / k * 0.9, 11, L / 5 * 0.9), C2 if abs(m) == 1 else W.BLUE if n % 5 == 0 else C_, part, 446, 1130) for n in range(k) for o in [a1 * math.cos(math.tau * n / k) + a2 * math.sin(math.tau * n / k)]]
        [disc(c + d * L * 0.46 * e, d * e, R * 0.76, C_, part, 34, 9) for e in (-1, 1)]
    cask(b + g * 300 + UP * 80, P(0.3, 0, 1), 96, 190, BARREL, RIVER, "and they do not know that they have got it nearly right")
    # and his new wife was standing there, and she had flowers on her head
    b = P(130, -850, -640); b = P(190, -830, -640); g = W.unit(P(-0.6, 0, -0.75)); [[fill(w, b + UP * (26 + 46 * m) + P(math.cos(v), 0, math.sin(v)) * R, W.unit(P(math.cos(v), 0.45, math.sin(v))), UP, (math.tau * R / 12 * 0.88, 11, 43), W.BLUE if m in (0, 2) else WEDDING, "she waited until he had got to the end", 446, 1130) for v in np.linspace(0, math.tau, 12, endpoint=False)] for m, R in enumerate((124, 106, 88, 66, 44))]; tube(w, [b + UP * 250, b + UP * 316], [36, 48], WEDDING, "she waited until he had got to the end", 9, 36); h = b + UP * 368; hd(h, 44, g, W.BLUE, BARREL, "she had flowers on her head", True); [ball(h + UP * 40 + P(math.cos(v), 0, math.sin(v)) * 44, 16, (WEDDING, RIVER, W.BLUE)[i % 3], "she had flowers on her head", 10, 8) for i, v in enumerate(np.linspace(0, math.tau, 9, endpoint=False))]; [tube(w, [b + UP * 300 + np.cross(UP, g) * 50 * e, b + UP * 230 + np.cross(UP, g) * 90 * e, b + UP * 220 + g * 70 + np.cross(UP, g) * 20 * e], [18, 16, 13], W.BLUE, "she waited until he had got to the end", 6, 34) for e in (-1, 1)]
    # everybody was dancing, all the way down the Danube, and there were barrels all along the bank
    for r in range(7):
        R = 330 + 118 * r; k = round(math.tau * R / 120); [fill(w, P(math.cos(a) * R, -850 + (0 if r < 4 else -20) + 14 * math.sin(4 * a + r) * (r > 3) + (250 if math.sin(a) > 0 else 0), math.sin(a) * R), W.unit(UP + (0.12 * P(math.cos(4 * a + r), 0, math.sin(3 * a)) if r > 3 else 0 * X)), P(-math.sin(a), 0, math.cos(a)), (112, 11, math.tau * R / k * 0.92), W.BLUE if (n * 2 + r) % 6 == 0 else RIVER, "it was cheap all the way down the Danube", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 850 - (250 if math.sin(a) > 0 else 0)) < 1108]
    for n in range(8): a = math.radians(-6 + 27.4 * n); c = P(math.cos(a) * 800, -490, math.sin(a) * 800); cask(c, P(-math.sin(a), 0, math.cos(a)), 92, 190, BARREL if n % 2 else WEDDING, RIVER, "there were barrels all along the bank")
    for n in range(8): a = math.radians(14 + 21.7 * n); c = P(math.cos(a) * 560, -580, math.sin(a) * 560); g = P(-math.sin(a), 0, math.cos(a)) * (1 if n % 2 else -1); C_ = (WEDDING, RIVER)[n % 2]; man(w, c, UP, g, C_, 1.05, ((0.9, 2.6), (0.7, 2.2)), 1.2, part="everybody was dancing") if np.linalg.norm(c + UP * 200) > 470 else None; hd(c + UP * 206, 36, W.unit(g - Z * 0.3), W.BLUE, BARREL, "everybody was dancing", n % 2 == 0)
    # and they were waiting to do the cake
    c = P(620, -790, -470); [tube(w, [c + UP * 70 * m, c + UP * (70 * m + 58)], [112 - 32 * m, 108 - 32 * m], WEDDING if m % 2 else W.BLUE, "they were waiting to do the cake", 12 - 2 * m, 56) for m in range(3)]; [disc(c + UP * (70 * m + 64), UP, 100 - 32 * m, W.BLUE if m % 2 else WEDDING, "they were waiting to do the cake", 32, 9) for m in range(3)]; ball(c + UP * 232, 20, RIVER, "they were waiting to do the cake", 12, 9)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he got down on his knees in his good stockings", "she waited until he had got to the end", "they were waiting to do the cake", "he had got a stick and he put it in at the hole")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "knees": eye([-300, -300, -1650], [-300, -560, -600], 44),
    "bride": eye([300, -350, -1650], [250, -620, -620], 42),
    "side": eye([1350, 500, -1400], [0, -20, 0], 62),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Mobiles", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Apteryx", "Mass", 4), ("Colinus", "Charge", 4), ("Lemur", "Mass", 3), ("VelvetWorm", "Space", 4), ("Panda", "Time", 2))]
HIVES = []
