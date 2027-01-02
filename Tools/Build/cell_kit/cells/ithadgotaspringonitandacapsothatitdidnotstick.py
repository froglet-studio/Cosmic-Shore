"""It is a bit of wire, and he owes somebody fifteen dollars.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "ithadgotaspringonitandacapsothatitdidnotstick"
SEED = 3807
NAME = "He Only Twisted It Because He Was Worrying"
DESCRIPTION = "There was a man who thought of things, and he was no good at money. And he had thought of a sewing machine, and he had not told anybody, because his daughter said that it would put the ladies out of work. And he had thought of a fountain pen, and a thing for sharpening knives, and some shoes for walking on the ceiling, and there was a man in a circus who had those. And he owed somebody fifteen dollars. And he was sitting in his shop, and he was worrying. And he had a piece of wire. And he was winding it round his finger, and he let it go, and it went ping. And he looked at it. And he bent it in the middle, and he put a coil in, so that it pushed. And he put a point on one end. And on the other end he made a little hood, for the point to go in, so that it would not stick in the baby. And it was three hours. And it was finished. There has not been anything wrong with it since. And he drew it, and he sent it in, and they gave him a paper for it. And he went to the man, and he sold it to him, for four hundred dollars. And he gave him his fifteen. And he had three hundred and eighty five, and he was very happy. And the man made a million, and then he made another one. And they had them eight thousand years ago, nearly, but they did not have the hood. And everybody has had one in their trousers. And he went home, and he told his wife. And his button came off."
SUBJECT = "Walter Hunt inventing the safety pin in three hours in 1849 to pay a fifteen dollar debt."
ORIGIN = {
    "maker": "a man who thought of things and was no good at money",
    "today": "it is finished, and it is the same now",
    "needs": "four hundred dollars, he only owes fifteen",
}
WIRE, SHOP, MONEY = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # he wound it round his finger, and he put a coil in, and the core is in the coil
    pts = [P(-900, 470, -60)] + [P(-900 + 500 * u, 470 + 60 * math.sin(math.pi * u), -60) for u in (0.33, 0.66)] + [P(-330 + 60 * i, 540 + 20 * i, -60) for i in range(3)]
    coil = [P(math.cos(v) * 590, math.sin(v) * 590, -150 + 210 * (i / 52)) for i, v in enumerate(np.linspace(math.radians(140), math.radians(140 - 360 * 1.72), 53))]
    tube(w, coil, [44] * 53, WIRE, "he put a coil in so that it pushed", 9, 58, lambda t, k: W.BLUE if k == 2 or (k == 6 and int(t * 60) % 3 == 0) else WIRE, th=10)
    a0 = coil[0]; tube(w, [a0, a0 + P(-140, -330, -20), a0 + P(-210, -720, -40)], [44, 42, 40], WIRE, "he only twisted it because he was worrying", 9, 58, lambda t, k: W.BLUE if k == 2 else WIRE, th=10)
    a1 = coil[-1]; tube(w, [a1, a1 + P(200, -60, 0), a1 + P(330, -300, -40)], [44, 40, 36], WIRE, "he only twisted it because he was worrying", 9, 58, lambda t, k: W.BLUE if k == 2 else WIRE, th=10)
    # and there is one, all finished, and it is as big as a boat, and it has got a little hood on
    y0, y1 = -640, -800; z = -560
    tube(w, [P(-560, y0, z), P(-200, y0 + 10, z), P(200, y0 + 6, z), P(520, y0 - 30, z)], [22, 22, 22, 14], WIRE, "it was finished", 8, 48, lambda t, k: W.BLUE if k == 1 else WIRE); tube(w, [P(-560, y1, z), P(0, y1, z), P(560, y1, z)], [22, 22, 22], WIRE, "it was finished", 8, 48, lambda t, k: W.BLUE if k == 1 else WIRE)
    tube(w, [P(-560 + 0, y0, z)] + [P(-600 + 84 * math.cos(v), (y0 + y1) / 2 + 84 * math.sin(v), z + 20 * i / 6) for i, v in enumerate(np.linspace(math.pi / 2, math.pi / 2 + math.tau * 1.5, 17))] + [P(-560, y1, z)], [22] * 19, WIRE, "it was finished", 7, 40, lambda t, k: W.BLUE if k == 1 else WIRE)
    for i in range(5): x = 500 + 40 * i; hh = 104 - 9 * i; [fill(w, P(x, (y0 + y1) / 2 + hh * math.sin(v), z + 40 * math.cos(v)), P(0, math.sin(v), math.cos(v)), X, (46, 13, 37), W.BLUE if i == 0 else MONEY, "he made a little hood for the point to go in", 446, 1130) for v in np.linspace(0, math.tau, 12, endpoint=False)]
    # he was sitting in his shop, and he was worrying
    c = P(-60, -560, -420); b = P(-30, -560, -560); [fill(w, b + P(60 * i, -16, 60 * j_), UP, X, (56, 18, 56), SHOP if (i + j_) % 2 else W.BLUE, "he was sitting in his shop and he was worrying", 446, 1130) for i in (-1, 0, 1) for j_ in (0, 1)]; g = W.unit(P(0.3, 0, -1)); s_ = np.cross(UP, g); sit(w, b + UP * 26, g, SHOP, 1.35, ((1.1, 1.5), (1.1, 1.3)), "he was sitting in his shop and he was worrying"); h = b + UP * 192; hd(h, 42, W.unit(g - UP * 0.2), W.BLUE, MONEY, "he was sitting in his shop and he was worrying"); [fill(w, h + g * 42 - UP * (28 + 18 * m), g, UP, (34 - 9 * m, 13, 17), MONEY, "he was sitting in his shop and he was worrying", 446, 1130) for m in range(2)]; wr = b + g * 120 + UP * 104; tube(w, [wr - s_ * 60, wr - s_ * 10 + UP * 20, wr + s_ * 20 - UP * 6, wr + s_ * 70 + UP * 24], [7, 7, 7, 7], WIRE, "he only twisted it because he was worrying", 4, 24)
    # he had thought of some shoes for walking on the ceiling, and a sewing machine
    for i in range(-5, 6):
        for j_ in range(4): x = 112 * i; q = P(x, 800 - 0.00035 * x * x, -380 + 116 * j_); (fill(w, q, -UP, X, (106, 9, 108), W.BLUE if (i + 2 * j_) % 7 == 0 else SHOP, "some shoes for walking on the ceiling", 446, 1130) if np.linalg.norm(q) < 1080 else None)
    b = P(330, 760, -400); b = P(300, 768, -420); man(w, b, -UP, W.unit(P(-0.5, 0, -1)), MONEY, 1.05, ((0.9, 2.3), (0.9, 2.3)), 0.9, part="some shoes for walking on the ceiling"); h = b - UP * 206; hd(h, 35, W.unit(P(-0.5, -0.1, -1)), W.BLUE, SHOP, "some shoes for walking on the ceiling")
    c = P(-560, -540, 330); [fill(w, c + P(70 * i, 0, 60 * j_), UP, X, (66, 16, 56), SHOP if (i + j_) % 2 else W.BLUE, "he had thought of a sewing machine and he had not told anybody", 446, 1130) for i in (-1, 0, 1, 2) for j_ in (0, 1)]; tube(w, [c + P(110, 20, 20), c + P(110, 130, 20), c + P(0, 160, 20), c + P(-70, 140, 20), c + P(-70, 60, 20)], [28, 32, 30, 26, 13], MONEY, "he had thought of a sewing machine and he had not told anybody", 8, 38, lambda t, k: W.BLUE if k == 2 else MONEY); disc(c + P(156, 130, 20), X, 48, MONEY, "he had thought of a sewing machine and he had not told anybody", 24, 13)
    # and he owed somebody fifteen dollars, and he got four hundred
    b = P(560, -600, -330); g = W.unit(P(-0.85, 0, -0.5)); [fill(w, b + P(60 * i, -14, 60 * j_), UP, X, (56, 16, 56), SHOP, "he owed somebody fifteen dollars", 446, 1130) for i in (-1, 0, 1) for j_ in (-1, 0, 1)]; man(w, b, UP, g, SHOP, 1.6, ((1.3, 1.5), (0.3, 0.4)), 0.3, part="he owed somebody fifteen dollars"); h = b + UP * 314; hd(h, 52, g, W.BLUE, SHOP, "he owed somebody fifteen dollars"); tube(w, [h + UP * 38, h + UP * 50, h + UP * 140], [76, 48, 50], SHOP, "he owed somebody fifteen dollars", 10, 36, lambda t, k: W.BLUE if 0.25 < t < 0.45 else SHOP); [fill(w, b + g * (150 + 10 * i) + UP * (150 + 13 * i) + np.cross(UP, g) * (14 * i - 20), W.unit(UP + g * 0.3), g, (54, 9, 96), W.BLUE if i % 2 else MONEY, "he owed somebody fifteen dollars", 446, 1130) for i in range(4)]
    for n in range(30):
        a = math.radians(-24 + 228 * n / 29); o = P(math.cos(a), 0, math.sin(a)); [fill(w, o * 890 + UP * (-560 + 112 * m), -o, UP, (math.radians(228 / 29) * 890 * 0.92, 9, 106) if m % 3 else (math.radians(228 / 29) * 890 * 0.98, 34, 20), W.BLUE if m % 3 == 0 else MONEY if (n * 3 + m) % 5 == 0 else SHOP, "he was no good at money", 446, 1130) for m in range(8) if np.linalg.norm(o * 890 + UP * (-560 + 112 * m)) < 1090 and (m % 3 == 0 or n % 3)]
    for r in range(5): R = 420 + 116 * r; k = round(math.tau * R / 116); [fill(w, P(math.cos(a) * R, -620 if math.sin(a) > -0.15 else -900, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (110, 11, math.tau * R / k * 0.92), W.BLUE if (n + r) % 6 == 0 else MONEY if r % 2 else SHOP, "he was no good at money", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 620 if math.sin(a) > -0.15 else 900) < 1108]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was finished", "he was sitting in his shop and he was worrying", "he owed somebody fifteen dollars", "some shoes for walking on the ceiling")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pin": eye([0, -400, -1750], [0, -700, -560], 52),
    "worry": eye([150, -250, -1650], [0, -440, -560], 42),
    "ceiling": eye([200, 350, -1600], [250, 640, -400], 48),
}
PARTS = {"nucleus": "Clocks", "membrane": "Mobiles", "cytoplasm": ("Button", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("ViolinBeetle", "Mass", 4), ("Macaw", "Time", 3), ("Paradisaea", "Charge", 4), ("Argusianus", "Space", 4), ("Poodle", "Time", 4))]
HIVES = []
