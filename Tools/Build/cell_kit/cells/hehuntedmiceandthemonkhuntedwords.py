"""Shh, he is writing. No, the cat is hunting. No, it is both of them.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehuntedmiceandthemonkhuntedwords"
SEED = 3960
NAME = "He Wrote a Poem About His Cat in the Back of His Homework"
DESCRIPTION = "It is a little room and there is a monk in it and there is a white cat. And it was a very long time ago, and he was a long way from home. And he was meant to be copying out his grammar. And he looked up, and the cat was looking at the wall, at a mouse hole. And he thought, he is doing his job and I am doing mine. He is after a mouse, and I am after a word. And when he gets one he is ever so pleased, and when I get one so am I. And neither of us minds. And he wrote it down, in the back, next to some sums. And that is the only reason that anybody knows. And his name was Pangur, and it means that he was white. And nobody put what the monk was called."
SUBJECT = "Pangur Ban, ninth century Old Irish poem, Reichenau Primer, Irish monk and white cat, scholar at his work"
ORIGIN = {
    "maker": "a monk, his fingers are cold",
    "today": "shh, he has nearly got one, no, not him, the cat",
    "needs": "a bit of bread, and the crust is for Pangur",
}
STONE, CAT, MONK = W.TEAMS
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
    # it is a little stone house like a bee hive, and it has got no front, and the core is the light he has to see by
    PS = "it was a little room and it was all stones"; FY = -640
    prof = [(-600, 830), (-515, 838), (-430, 836), (-345, 826), (-260, 810), (-175, 788), (-90, 760), (-5, 726), (80, 686), (165, 640), (250, 586), (335, 524), (420, 452), (500, 372), (575, 280), (640, 170)]
    for r, (y, R) in enumerate(prof):
        k = max(7, round(math.tau * R / 104))
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; d = P(math.cos(a), 0, math.sin(a)); j1 = 13 * math.sin(n * 2.9 + r * 1.7); q = d * (R + j1) + UP * (y + 5 * math.sin(n * 1.9))
            if np.linalg.norm(q) < 474 or (d[2] < -0.1 and abs(q[0]) < 620 - max(0, y - 80) * 0.95 and y < 560): continue
            fill(w, q, W.unit(d + UP * (0.06 * r) + P(0.08 * math.sin(n * 3 + r), 0, 0)), UP, (math.tau * R / k * (0.84 + 0.10 * math.sin(n * 5 + r * 3)), 9, 77), W.BLUE if (2 * n + 5 * r) % 12 == 0 else MONK if (3 * n + r) % 14 == 0 else STONE, PS, 446, 1130)
    for i in range(23): t = -1 + 2 * i / 22; x = t * 640; y = 560 - 1160 * abs(t) ** 2.3; q = P(x, y, -math.sqrt(max(0, 560 ** 2 * (1 - 0.6 * abs(t)))) + 0); (fill(w, q, W.unit(P(t * 0.6, 0.3, -1)), W.unit(P(1, -2.6 * abs(t) ** 1.3 * np.sign(t), 0)), (74, 40, 92), W.BLUE if i % 4 == 0 else STONE, PS, 446, 1130) if np.linalg.norm(q) > 474 and np.linalg.norm(q) < 1090 else None)
    # that is him, he is at his desk, and he has got a feather
    c = P(-330, FY + 110, -600); f = W.unit(P(0.75, 0, -0.35)); s_ = P(-f[2], 0, f[0]); PM = "he was writing and he could not think of the word"
    [fill(w, c + s_ * (i - 0.5) * 80 + f * (j_ - 0.5) * 80, UP, f, (75, 34, 75), W.BLUE if i == j_ else STONE, PM, 446, 1130) for i in range(2) for j_ in range(2)]; [rod(c + s_ * e * 60 + f * g * 60 - UP * 20, c + s_ * e * 60 + f * g * 60 - UP * 100, 26, STONE, PM, 44) for e in (-1, 1) for g in (-1, 1)]
    sit(w, c + UP * 30, f, MONK, 2.0, ((1.0, 1.3), (1.0, 1.25)), PM); h = c + UP * 278; hd(h, 56, f, W.BLUE, MONK, PM, False); [fill(w, h + UP * 30 + (f * math.cos(b) + s_ * math.sin(b)) * 58, W.unit(f * math.cos(b) + s_ * math.sin(b) + UP * 0.3), UP, (30, 15, 27), MONK, PM, 446, 1130) for b in [math.tau * n / 11 for n in range(11)]]
    o = c + f * 250 + UP * 130; dn = W.unit(UP - f * 0.55); df = W.unit(f + UP * 0.55); [fill(w, o + s_ * (i - 1.5) * 66 + df * (j_ - 1) * 66, dn, df, (61, 21, 61), W.BLUE if (i + j_) % 4 == 0 else CAT, "it was his grammar and he put it in the back", 446, 1130) for i in range(4) for j_ in range(3)]; [fill(w, o + dn * 26 + s_ * (e * 52) + df * (22 - 23 * m), dn, s_, (12, 14, (84, 62, 78)[m % 3]), MONK if m % 2 else STONE, "it was his grammar and he put it in the back", 446, 1130) for e in (-1, 1) for m in range(4)]; [rod(o + s_ * e * 110 + df * g * 60 - UP * 24, P((o + s_ * e * 110 + df * g * 60)[0], FY + 16, (o + s_ * e * 110 + df * g * 60)[2]), 24, STONE, "it was his grammar and he put it in the back", 56) for e in (-1, 1) for g in (-1, 1)]
    [fill(w, o + dn * (50 + 44 * m) + s_ * (-20 - 24 * m) - df * (10 + 10 * m), W.unit(f + s_ * 0.3), W.unit(dn - s_ * 0.55), ((13, 30, 50, 44, 24)[m], 13, 42), W.BLUE if m % 2 else MONK, PM, 446, 1130) for m in range(5)]
    # and that is Pangur, he is looking at the hole, he has not blinked
    c = P(330, FY + 100, -640); f = W.unit(P(0.7, 0, 0.45)); s_ = P(-f[2], 0, f[0]); PC = "he was looking at the hole and he did not blink"
    for i in range(9): t = i / 8; o2 = c - f * 200 + f * 330 * t + UP * (64 * math.sin(math.pi * min(1, 0.45 + 0.2 * abs(t - 1)) ) - 52 * t + 6); rr = (52, 88, 98, 88, 72, 64, 62, 60, 50)[i]; K = max(7, round(math.tau * rr / 46)); [fill(w, o2 + (s_ * math.cos(b) + UP * math.sin(b)) * rr, s_ * math.cos(b) + UP * math.sin(b), f, (math.tau * rr / K * 0.9, 14, 38), W.BLUE if (n + 2 * i) % 7 == 0 else CAT, PC, 446, 1130) for n in range(K) for b in [math.tau * n / K]]
    h = c + f * 210 - UP * 6; ball(h, P(74, 68, 74), CAT, PC, 32, 14); [fill(w, h + s_ * e * 42 + UP * (66 + 26 * m) + f * 6, f, W.unit(UP + s_ * e * 0.3), (44 - 24 * m, 19, 34), CAT if m == 0 else MONK, PC, 446, 1130) for e in (-1, 1) for m in range(2)]; [ball(h + f * 66 + s_ * e * 28 + UP * 12, P(15, 17, 13), MONK, PC, 14, 13) for e in (-1, 1)]; [fill(w, h + f * 74 + s_ * e * (44 + 10) - UP * (14 + 12 * m), f, W.unit(s_ * e - UP * 0.2 * m), (12, 12, 56), W.BLUE, PC, 446, 1130) for e in (-1, 1) for m in range(2)]
    for m in range(9): fill(w, c - f * (230 + 34 * m) + UP * (-10 + 46 * math.sin(m * 0.6)) + s_ * 22 * math.sin(m), W.unit(UP + s_ * 0.2), W.unit(-f + UP * 0.8 * math.cos(m * 0.6)), (32, 27, 37), W.BLUE if m % 3 == 2 else CAT, PC, 446, 1130)
    [fill(w, c + f * g * 90 + s_ * e * 58 + f * 60 - UP * 74, UP, f, (36, 26, 70), CAT, PC, 446, 1130) for g in (-1, 1) for e in (-1, 1)]
    # that is the hole, and there is somebody in it, and he can see him as well
    m_ = P(690, FY + 74, -330); d = W.unit(P(-0.75, 0, -0.55)); s2 = P(-d[2], 0, d[0]); [fill(w, m_ + (s2 * math.cos(b) + UP * math.sin(b)) * 82 - UP * 40, d, s2 * math.cos(b) + UP * math.sin(b), (56, 40, 40), W.BLUE if n % 3 == 0 else STONE, "there was a mouse and he had his eye on it", 446, 1130) for n in range(8) for b in [math.pi * n / 7]]; q = m_ + d * 60 - UP * 34; ball(q, P(34, 30, 42), MONK, "there was a mouse and he had his eye on it", 22, 12); [disc(q + s2 * e * 26 + UP * 34, d, 17, MONK, "there was a mouse and he had his eye on it", 17, 12) for e in (-1, 1)]; [fill(w, q - d * (54 + 30 * g), UP, W.unit(d + s2 * 0.4 * (-1) ** g), (12, 12, 28), W.BLUE, "there was a mouse and he had his eye on it", 446, 1130) for g in range(3)]
    # those are the words, he is after one, they go round and round and they will not come down
    for i in range(38):
        a = math.tau * i / 38 * 2.0; y = 30 + 400 * i / 38 - 120; R = 520 + 16 * (i % 2); q = P(math.cos(a) * R, y, math.sin(a) * R)
        if q[2] < -120 and abs(q[0]) < 400 and abs(y) < 330 and i % 3: continue
        T = P(-math.sin(a), 0, math.cos(a)); d = P(math.cos(a), 0, math.sin(a)); k = i % 4
        for (u, v, L, vert) in (((-14, 0, 60, 1), (12, 20, 30, 0)), ((0, -24, 44, 0), (-18, 6, 40, 1), (18, 6, 40, 1)), ((0, 0, 58, 1), (0, 28, 44, 0)), ((-18, 0, 48, 1), (18, 0, 48, 1), (0, 0, 26, 0)))[k]: fill(w, q + T * u + UP * v, d, UP if vert else T, (13, 13, L * 0.86 if not vert else L), (MONK, CAT)[i % 2], "he was after a word and he had nearly got it", 446, 1130)
    # there is a bed and a cross, no, a bell, and a pot, and that is everything that he had
    c = P(430, FY + 50, 430); [fill(w, c + P((i - 1.5) * 84, 0, (j_ - 0.5) * 84), UP, X, (79, 40, 79), W.BLUE if (i + j_) % 3 == 0 else MONK, "and that was everything that he had got", 446, 1130) for i in range(4) for j_ in range(2)]
    for (x, z, k_) in ((-520, 330, 0), (-430, 470, 1), (-610, 180, 2)): [fill(w, P(x + math.cos(b) * R, FY + 40 + 42 * m, z + math.sin(b) * R), P(math.cos(b), 0, math.sin(b)), UP, (math.tau * R / 9 * 0.88, 15, 39), W.BLUE if (n + m) % 4 == 0 else (CAT, MONK, CAT)[k_], "and that was everything that he had got", 446, 1130) for (m, R) in enumerate((52, 74, 70, 44)) for n in range(9) for b in [math.tau * n / 9]]
    for r in range(9): R = 50 + 92 * r; k = max(6, round(math.tau * R / 100)); [fill(w, q, W.unit(P(0.07 * math.sin(n * 2.1), 1, 0.07 * math.cos(n * 1.7 + r))), P(-math.sin(a), 0, math.cos(a)), (84, 13, math.tau * R / k * 0.9), W.BLUE if (n * 2 + r) % 7 == 0 else STONE if q[2] < -260 else CAT if (n + r) % 2 else MONK, "it was cold on your feet", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY, math.sin(a) * R)] if np.linalg.norm(q) < 1108]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was looking at the hole and he did not blink", "he was writing and he could not think of the word", "there was a mouse and he had his eye on it", "it was his grammar and he put it in the back", "he was after a word and he had nearly got it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "house": eye([0, 150, -1950], [0, -60, 0], 70),
    "both": eye([60, -200, -1850], [30, -480, -600], 46),
    "mouse": eye([-150, 100, -1600], [450, -540, -500], 40),
}
PARTS = {"nucleus": "Candles", "membrane": "Knotwork", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "NoddingMoss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Groundsel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chlamydoselachus", "Charge", 4), ("Latimeria", "Mass", 4), ("Lepas", "Time", 4), ("Uroplatus", "Space", 4), ("Anteater", "Charge", 4))]
HIVES = []
