"""Halt. Who said that you could sit down?
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hegotitinashopandtheyallmarched"
SEED = 3972
NAME = "He Was Only a Shoemaker but He Had Got the Coat"
DESCRIPTION = "It is a soldier, no, it is not, it is a man who mends shoes. And he was poor, and they would not let him have a paper to say that he could work, because he had not got one to say where he lived, and they would not let him have that one until he had got the other one. And so he went round all of the old clothes shops, and he bought a captain, bit by bit. And he put it on. And he walked along the street, and he saw some soldiers, and he said, you, come with me. And they did. And they all went on the train. And he said, arrest the mayor. And they arrested the mayor. And he took all of the money out of the safe, and he wrote a receipt. And then he went to the station and he got changed. And when the emperor heard he laughed and laughed, and he let him out."
SUBJECT = "Captain of Kopenick, Wilhelm Voigt, 1906 Prussia, shoemaker impostor in a second-hand captain's uniform, town hall treasury"
ORIGIN = {
    "maker": "a captain, he is not one, do not tell the mayor",
    "today": "halt, no, not you, them, well, all right, you as well",
    "needs": "a bit of sausage, he has not had a dinner",
}
COAT, SOLDIER, HALL = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # it is the coat, it is hung up all by itself, and it is ever so grand, and the core is that there is nobody in it
    PC = "he bought it bit by bit and nobody asked him"
    for r in range(13):
        y = -620 + 88 * r; R = 520 + (46 * (3 - r) / 3 if r < 3 else 0) - (0 if r < 10 else 66 * (r - 9)); k = max(12, round(math.tau * R / 90))
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; d = P(math.cos(a), 0, math.sin(a)); q = P(d[0] * R * 1.06, y, d[2] * R * (0.96 if y > -400 else 1))
            if np.linalg.norm(q) < 470 or np.linalg.norm(q) > 1095 or (d[2] < -0.3 and abs(q[0]) < 385 - 0.10 * abs(y) and -400 < y < 400): continue
            fill(w, q, W.unit(d + UP * 0.12 * (r - 6) / 6), UP, (math.tau * R / k * 0.97, 11, 82), W.BLUE if (2 * n + 3 * r) % 14 == 0 else SOLDIER if r in (0, 6) else COAT, PC, 446, 1130)
    for e in (-1, 1):
        for m in range(10): q = P(e * (400 - 14 * abs(m - 5)), -400 + 86 * m, -520); [fill(w, q + P(math.cos(b) * 24, math.sin(b) * 24, -20), -Z, P(math.cos(b), math.sin(b), 0), (28, 24, 26), W.BLUE if g % 3 == 0 else SOLDIER, "it had got gold buttons and he polished them", 446, 1130) for g in range(5) for b in [math.tau * g / 5]]
        for i in range(5): [fill(w, P(e * (350 + 64 * i), 470 - 15 * i, (j_ - 1.5) * 76), W.unit(P(0.25 * e, 1, 0)), X, (71, 24, 60), W.BLUE if j_ in (0, 3) else SOLDIER, "it had got gold on the shoulders", 446, 1130) for j_ in range(4) if np.linalg.norm(P(e * (350 + 64 * i), 470 - 15 * i, (j_ - 1.5) * 76)) > 474]; 
        [fill(w, P(e * (650 + 0 * j_), 380 - 40 * (g % 2), (j_ - 2.5) * 52), X * e, UP, (24, 20, 74), W.BLUE if j_ % 2 else SOLDIER, "it had got gold on the shoulders", 446, 1130) for j_ in range(6) for g in range(1)]
        tube(w, [P(e * 560, 380, 0), P(e * 720, 130, -30), P(e * 760, -150, -60), P(e * 740, -330, -90)], [140, 118, 104, 100], COAT, PC, 13, 60, lambda t, k: SOLDIER if k in (9, 10) else W.BLUE if k % 6 == 5 else COAT)
    # that is his hat, it is only sat there, there is not a head
    for m in range(4): R = (235, 215, 250, 290)[m]; [fill(w, P(math.cos(a) * R, 560 + 74 * m, math.sin(a) * R), W.unit(P(math.cos(a), -0.3 if m > 1 else 0, math.sin(a))), UP, (math.tau * R / 20 * 0.92, 15, 70), W.BLUE if n % 5 == 0 and m == 1 else SOLDIER if m == 0 else COAT, "it had a hat and that was from another shop", 446, 1130) for n in range(20) for a in [math.tau * n / 20]]
    for r in range(4): R = 260 - 72 * r; k = max(5, round(math.tau * R / 80)); [fill(w, P(math.cos(a) * R, 850 + 8 * r, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (68, 14, math.tau * R / k * 0.9), W.BLUE if (n + r) % 5 == 0 else COAT, "it had a hat and that was from another shop", 446, 1130) for n in range(k) for a in [math.tau * n / k]]
    [fill(w, P(math.cos(a) * (270 + 50 * g), 560 - 17 * g, math.sin(a) * (270 + 50 * g)), W.unit(P(0.35 * math.cos(a), 1, 0.35 * math.sin(a))), P(math.cos(a), 0, math.sin(a)), (58, 15, 47), W.BLUE if n % 3 == 0 else HALL, "it had a hat and that was from another shop", 446, 1130) for g in range(2) for n in range(9) for a in [math.radians(-90 + 11 * (n - 4))]]
    # and there he is, he is in it, and they are all marching, left, right, left, right
    FY = -790; c = P(330, FY + 14, -700); f = W.unit(P(0.9, 0, -0.25)); PV = "he said come with me and they all came"; man(w, c, UP, f, COAT, 1.95, ((1.0, 2.9), (0.4, 0.7)), 0.9, part=PV); h = c + UP * 382; hd(h, 56, f, W.BLUE, HALL, PV, False); [fill(w, h + UP * (44 + 24 * m), UP, f, ((86, 104)[m], 21, (86, 104)[m]), COAT if m else SOLDIER, PV, 446, 1130) for m in range(2)]; [fill(w, h + f * 60 + W.unit(np.cross(UP, f)) * e * 28 - UP * (8 - 10 * abs(e)), f, W.unit(np.cross(UP, f) * e + UP * 0.6), (15, 14, 44), HALL, PV, 446, 1130) for e in (-1, 1)]; rod(c + P(-20, 180, -60), c + P(-110, 10, -70), 18, SOLDIER, PV, 48, 2)
    for i in range(10):
        a = math.radians(-82 - 21 * i); d = P(math.cos(a), 0, math.sin(a)); T = P(-math.sin(a), 0, math.cos(a)); c = d * 760 + UP * (FY + 14); man(w, c, UP, T, SOLDIER, 1.6, ((0.9, 0.9 if i % 2 else 0.4), (0.8, 2.3)), 0.9, part="they were soldiers and they did as they were told"); q = c + UP * 313; hd(q, 46, T, W.BLUE, HALL, "they were soldiers and they did as they were told", False); [ball(q + UP * 42, P(48, 32, 52), HALL, "they were soldiers and they did as they were told", 24, 13), fill(w, q + UP * 96, UP, T, (17, 44, 17), W.BLUE, "they were soldiers and they did as they were told", 446, 1130)]; rod(q - T * 40 - UP * 130 + d * 60, q - T * 80 + UP * 150 + d * 60, 16, HALL, "they were soldiers and they did as they were told", 54, 5)
    # that is the mayor, he is being arrested, he does not know why, and that is the safe
    for (i, (x, z)) in enumerate(((640, -330), (760, -60), (700, 200))): c = P(x, FY + 14, z); f = W.unit(P(-0.6, 0, -0.7)); C = (HALL, SOLDIER, HALL)[i]; man(w, c, UP, f, C, 1.75 if i == 0 else 1.6, ((0.6, 2.9), (0.6, 2.8)) if i == 0 else ((0.9, 1.4), (0.3, 0.5)), 0.1, part="he arrested the mayor and he said that it was an order"); q = c + UP * (343 if i == 0 else 313); hd(q, 49, f, W.BLUE, (COAT, HALL, COAT)[i], "he arrested the mayor and he said that it was an order", False); ([ball(c + UP * 196 + f * 24, P(78, 74, 70), HALL, "he arrested the mayor and he said that it was an order", 32, 13)] + [fill(w, c + UP * (250 - 14 * abs(g)) + f * 92 + P(-f[2], 0, f[0]) * g * 30, f, UP, (26, 14, 30), W.BLUE if g % 2 else SOLDIER, "he arrested the mayor and he said that it was an order", 446, 1130) for g in range(-2, 3)] if i == 0 else None)
    c = P(60, FY + 130, -790); [fill(w, c + n_ * 100 + s_ * (i - 0.5) * 100 + UP * (j_ - 0.5) * 100, n_, UP, (95, 21, 95), W.BLUE if (i + j_) % 3 == 0 else HALL, "he took all of the money and he wrote a receipt", 446, 1130) for (n_, s_) in ((X, Z), (-X, Z), (Z, X)) for i in range(2) for j_ in range(2)]; [disc(c + P((i - 1) * 60, -76 + 26 * m, -70), UP, 24, SOLDIER, "he took all of the money and he wrote a receipt", 22, 14) for i in range(3) for m in range(2 + i)]
    for r in range(11): R = 50 + 88 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (82, 11, math.tau * R / k * 0.9), W.BLUE if (n * 2 + r) % 9 == 0 else HALL if (n + r) % 2 else SOLDIER if r % 2 else HALL, "it was in the town hall and it was very shiny", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY - 14, math.sin(a) * R)] if np.linalg.norm(q) < 1108]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he said come with me and they all came", "they were soldiers and they did as they were told", "it had got gold buttons and he polished them", "he arrested the mayor and he said that it was an order")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "coat": eye([100, 250, -1950], [0, 0, 0], 74),
    "marching": eye([-550, -150, -1850], [-100, -560, -640], 48),
    "mayor": eye([1150, -200, -1500], [480, -560, -440], 44),
}
PARTS = {"nucleus": "Bells", "membrane": "Festmasks", "cytoplasm": ("Button", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Macaw", "Time", 3), ("Poodle", "Mass", 4), ("Paradisaea", "Charge", 4), ("Buceros", "Space", 4), ("Caprella", "Mass", 4))]
HIVES = []
