"""She only had a cushion and a flask and it was Australia.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shecamedownonaparadeandtheyallhadtorun"
SEED = 3725
NAME = "She Had Told Her Dad That She Would Be Back for Tea"
DESCRIPTION = "She was a typist, and she had never flown over the sea. And she got an aeroplane, and it was second hand, and it was green, and it was made of wood and cloth, and there was nothing over the top of you. And she had a flask, and she had a cushion, and she had a spare propeller, and it was tied on the outside. And she said that she would go to Australia. And the men at the club looked at the floor. And she went. And there was a sandstorm, and she came down in the desert in the middle of it, and she sat on the tail so that it would not blow away, and there were dogs barking. And she ran out of petrol, and she came down on a parade, and all of the soldiers were in rows and then they were not in rows, and she went in at the front door of the barracks. And she went in a ditch, and they mended the wing with some shirts. And there was an ant hill. And it was nineteen days. And everybody in the world was looking at the map. And there it was, all brown, and she was the first one, and she was so tired that she came in a bit bouncy. And they sang to her for weeks. And she had only got one frock with her. And she said, please do not call me anything grand, call me Johnnie."
SUBJECT = "Amy Johnson's solo flight from Croydon to Darwin in 1930 in the Gipsy Moth Jason, first woman to fly alone to Australia."
ORIGIN = {
    "maker": "a typist",
    "today": "a spare propeller, tied on the outside",
    "needs": "another frock",
}
MOTH, CROWD, MAP = W.TEAMS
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
    # everybody in the world was looking at the map: it goes once round, and it begins at home and it ends in the middle of nowhere
    def way(t): a = math.radians(-150 + 292 * t); return a, 640, -470 + 470 * t ** 1.3
    M_ = 58
    for m in range(M_):
        a, R0, y = way((m + 0.5) / M_); t = (m + 0.5) / M_; o = P(math.cos(a), 0, math.sin(a)); tn = P(-math.sin(a), 0, math.cos(a)); sea = (0.10 < t < 0.17) or (0.72 < t < 0.90)
        for r in range(5): R = 540 + 96 * r; y2 = y + 12 * math.sin(9 * t + r) + (14 * math.sin(30 * t) if sea else 0); fill(w, o * R + UP * y2, UP, tn, (88, 11, math.radians(292 / M_) * R * 0.93), W.BLUE if (sea and (m + r) % 2) or r == 4 else CROWD if sea else MAP if 0.2 < t < 0.7 or t > 0.9 else MOTH, "everybody was looking at the map", 446, 1130)
    def at(t, R): a, _, y = way(t); return P(math.cos(a) * R, y, math.sin(a) * R), P(-math.sin(a), 0, math.cos(a)), P(math.cos(a), 0, math.sin(a))
    # nineteen days, one flag for each
    for n in range(19): q, tn, o = at((n + 0.5) / 19, 960); (rod(q, q + UP * 130, 11, W.BLUE, "it was nineteen days", 44, 0), fill(w, q + UP * 108 + tn * 42, o, tn, (44, 9, 74), MOTH if n % 2 else CROWD, "it was nineteen days", 446, 1130)) if np.linalg.norm(q + UP * 130) < 1100 else None
    # there was a sandstorm, and she sat on the tail, and there were dogs barking
    for n in range(12): q, tn, o = at(0.34, 720); v = n * 0.9; c = q + UP * (40 + 30 * n) + (tn * math.cos(v) + o * math.sin(v)) * (30 + 12 * n); (fill(w, c, W.unit(tn * math.cos(v) + o * math.sin(v)), W.unit(-tn * math.sin(v) + o * math.cos(v)), (32, 10, 40 + 12 * n), MAP, "there was a sandstorm", 446, 1130))
    for n in range(3): q, tn, o = at(0.24 + 0.022 * n, 600 + 130 * n); beast(w, q, UP, W.unit(-tn + o * 0.4), CROWD, 0.85, part="there were dogs barking", trim=W.BLUE)
    # she came down on a parade, and all of the soldiers were in rows and then they were not in rows
    for r in range(3):
        for n in range(5): q, tn, o = at(0.47 + 0.028 * n, 580 + 130 * r); g = W.unit((tn if (n + r) % 2 else -tn) + o * (0.5 if r else -0.5)); man(w, q + UP * 8, UP, g, CROWD if (n + r) % 2 else MOTH, 0.95, ((1.6, 2.4), (1.4, 2.4)), 0.8, part="and then they were not in rows"); hd(q + UP * 192, 32, g, W.BLUE, CROWD, "and then they were not in rows")
    # there was an ant hill
    q, tn, o = at(0.94, 620); tube(w, [q, q + UP * 90 + tn * 16, q + UP * 180 - tn * 10, q + UP * 250], [78, 58, 40, 10], MAP, "there was an ant hill", 8, 42, lambda t, k: W.BLUE if k % 3 == 2 else MAP)
    # and here she comes, and there was nothing over the top of her
    c = P(420, 430, -330); f = W.unit(P(-0.80, 0.04, -0.60)); sp = W.unit(np.cross(f, UP)); u = np.cross(sp, f); u = u if u[1] > 0 else -u; k = 1.0
    for z0, R in ((-270, 26), (-210, 36), (-140, 48), (-70, 60), (0, 68), (70, 66), (140, 56)): m_ = 10; [fill(w, c + f * z0 + (sp * math.cos(v) + u * math.sin(v)) * R, sp * math.cos(v) + u * math.sin(v), f, (math.tau * R / m_ * 0.9, 10, 66), W.BLUE if n % 5 == 0 else MOTH, "it was second hand and it was green", 446, 1130) for n in range(m_) for v in [math.tau * n / m_] if not (abs(z0) < 80 and math.sin(v) > 0.7)]
    for e in (-1, 1):
        for i in range(-6, 7): [fill(w, c + f * (50 + 54 * j_) + u * (118 * e + 20) + sp * 52 * i, u, sp, (50, 10, 48), W.BLUE if abs(i) == 6 else MAP if (i, j_) in ((4, 0), (3, 1)) else MOTH, "they mended the wing with some shirts", 446, 1130) for j_ in (-1, 0, 1)]
    for i in (-5, -2, 2, 5): rod(c + f * 50 + sp * 52 * i - u * 96, c + f * 50 + sp * 52 * i + u * 130, 10, W.BLUE, "it was second hand and it was green", 56, 0)
    [fill(w, c - f * 290 + sp * 48 * i, u, sp, (60, 10, 45), MOTH if i % 2 else W.BLUE, "it was second hand and it was green", 446, 1130) for i in range(-2, 3)]; [fill(w, c - f * 296 + u * (34 + 46 * i), sp, u, (66, 10, 43), CROWD, "it was second hand and it was green", 446, 1130) for i in range(3)]
    p = c + f * 200; ball(p, 24, W.BLUE, "it was second hand and it was green", 15, 9); [fill(w, p + (sp * math.cos(v) + u * math.sin(v)) * (44 + 48 * m), f, sp * math.cos(v) + u * math.sin(v), (24, 9, 45), CROWD, "it was second hand and it was green", 446, 1130) for v in (0.6, 0.6 + math.pi) for m in range(2)]
    [rod(c + f * 90 + sp * 26 * e - u * 60, c + f * 100 + sp * 66 * e - u * 160, 12, W.BLUE, "it was second hand and it was green", 50, 0) for e in (-1, 1)]; [disc(c + f * 100 + sp * 74 * e - u * 172, sp, 36, CROWD, "it was second hand and it was green", 18, 14) for e in (-1, 1)]
    h = c + u * 112 - f * 20; hd(h, 40, f, W.BLUE, MAP, "she only had a cushion and a flask"); last = h - u * 26 - f * 26; [rod(last - f * 36 * m + u * 10 * math.sin(m * 1.3), last - f * 36 * (m + 1) + u * 10 * math.sin((m + 1) * 1.3), 18, MAP, "she only had a cushion and a flask", 34, 0) for m in range(5)]
    # the flask, and the cushion, as big as they felt
    q = P(-560, 250, -560); tube(w, [q - UP * 170, q + UP * 110, q + UP * 150, q + UP * 160, q + UP * 250], [84, 84, 56, 74, 66], MAP, "she only had a cushion and a flask", 12, 46, lambda t, k: W.BLUE if 0.66 < t < 0.76 or k == 1 else MOTH if t > 0.76 else MAP)
    q = P(-300, -760, -560); [fill(w, q + P(60 * i, 46 * (1 - (i * i + j_ * j_) / 14), 60 * j_), W.unit(P(0.2 * i, 1, 0.2 * j_)), X, (56, 12, 56), W.BLUE if (i + j_) % 2 else CROWD, "she only had a cushion and a flask", 446, 1130) for i in range(-3, 4) for j_ in range(-3, 4) if abs(i) + abs(j_) < 6]; [fill(w, q + P(60 * i, -40 - 0 * (i * i), 60 * j_), UP, X, (56, 12, 56), CROWD, "she only had a cushion and a flask", 446, 1130) for i in range(-3, 4) for j_ in range(-3, 4) if abs(i) + abs(j_) < 5]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she only had a cushion and a flask", "they mended the wing with some shirts", "there were dogs barking", "and then they were not in rows")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "map": eye([60, 380, -2200], [0, -60, 0], 74),
    "she": eye([-350, 620, -1500], [380, 420, -330], 50),
    "parade": eye([900, 500, 1500], [0, -200, 200], 74),
}
PARTS = {"nucleus": "Dice", "membrane": "Buoys", "cytoplasm": ("Suitcase", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Echidna", "Mass", 3), ("Porcupine", "Time", 1), ("Mola", "Space", 2), ("Heterocentrotus", "Charge", 4), ("Hymenocera", "Space", 4))]
HIVES = []
