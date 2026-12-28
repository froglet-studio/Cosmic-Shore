"""It is an orange and it cost sixpence.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shewasdeadandthenshegotup"
SEED = 3566
NAME = "She Threw One at a Man in the Front and It Was the King"
DESCRIPTION = "She sold oranges. And you had to shout, because everybody was talking, and there was a play on as well. And she stood with her back to it, and she had got a basket, and they were sixpence, and that was a lot. And if somebody was rude to her then she was ruder. And everybody used to come for that and not for the play. And so they said, you had better come up here then. And she could not read. And she had them read it to her, and she got it in one go. And there was one where she was a lady, and she had to stab herself, and it was very sad, and people had got their hankies out. And some men came to carry her off. And she sat up, and she said, put me down, I have got to do the end bit. And the king was in the front, and he laughed so much that he had to hold on to his dog. He had got a lot of dogs. And after that she had a house, and there was a wall, and he would come down his garden and she would be on the top of it, and they had a chat. And she had a bed that was all silver. And when he was dying he said, do not let poor Nelly starve. And they did not."
SUBJECT = "Nell Gwyn, orange seller at the King's Theatre Drury Lane in the 1660s, comic actress and favourite of Charles II; the epilogue to Tyrannick Love where she rises from the bier; the garden wall at Pall Mall, the silver bed and the spaniels."
ORIGIN = {
    "maker": "a lady with a basket",
    "today": "he has caught it and he is laughing",
    "needs": "somebody to do the end bit",
}
STAGE, ORANGE, KING = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for r in range(13):                                                       # and she sold oranges, and there is one that is half undone
        ph = math.radians(12 + 13 * r); R = 640 * math.sin(ph); y = 20 + 640 * math.cos(ph); k = max(6, round(math.tau * R / 88))
        for j in range(k):
            a = math.tau * (j + 0.5 * (r % 2)) / k; q = P(math.cos(a) * math.sin(ph), math.cos(ph), math.sin(a) * math.sin(ph)); da = abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2)))
            if da < 0.95 and 2 < r < 9: continue
            ed = da < 1.12 and 2 < r < 9; fill(w, P(0, 20, 0) + q * 640, q, P(-math.sin(a), 0, math.cos(a)), (86, 24, 84), W.BLUE if ed else STAGE if (j * 7 + r * 3) % 29 == 0 else ORANGE, "she sold oranges", 446, 1130)
    for m in range(40):                                                       # and the peel comes off in one go
        u = m / 39; a = -math.pi / 2 - 0.9 + 6.6 * u; R = 700 + 90 * math.sin(u * 3); p = P(math.cos(a) * R, -120 - 560 * u, math.sin(a) * R * 0.92 - 20)
        [fill(w, p * 1.0 + P(math.cos(a) * 0, -32 + 64 * v, 0), P(math.cos(a), 0.5 * math.sin(4 * a), math.sin(a)), P(-math.sin(a), -0.13, math.cos(a)), (60, 17, 112), W.BLUE if v == 0 and m % 2 else ORANGE, "it came off in one go", 446, 1130) for v in (0, 1) if 490 < np.linalg.norm(p) < 1085]
    lf = P(0, 700, 0); tube(w, [lf - UP * 26, lf + UP * 60], [30, 22], KING, "she sold oranges", 7, 36); [[fill(w, lf + P(e * (60 + 56 * m), 30 + 22 * math.sin(m * 1.1), -10 + 60 * v), P(0.1 * e, 1, 0.5 * v), P(e, 0, 0), (54 - 8 * abs(m - 1), 12, 52), W.BLUE if v == 0 and m % 2 else KING, "she sold oranges", 446, 1130) for m in range(4) for v in (-0.5, 0.5)] for e in (-1, 1)]
    ne = P(-300, 610, -260); u_ = W.unit(P(-0.14, 1, -0.05)); man(w, ne, u_, W.unit(P(0.85, 0, -0.55)), STAGE, 1.75, ((1.7, 2.3), (0.6, 1.1)), 0.35, part="she threw one at the man in the front"); hd(ne + u_ * 336, 62, P(0.5, 0, -0.9), STAGE, ORANGE, "she threw one at the man in the front", 1.4); [ball(P(-90 + 190 * m, 900 - 20 * m * m * 5 + 60 * m, -430 - 40 * m), 40, ORANGE, "she threw one at the man in the front", 20, 12, lambda q: W.BLUE if q[1] > 0.8 else ORANGE) for m in range(4)]
    for e in (-1, 1):                                                         # and there was a play on as well
        for r in range(17):
            for i in range(4): x = e * (800 + 68 * i - 60 * math.sin(r * 0.21)); y = 640 - 84 * r; z = 40 + 60 * math.cos(i * 1.9) ; p = P(x, y, z); (fill(w, p, P(-e * 0.4, 0, -1 + 0.6 * math.sin(i * 1.9)), UP, (62, 13, 80), W.BLUE if i == 0 and r % 2 else ORANGE if i == 0 else STAGE, "there was a play on as well", 446, 1130) if 490 < np.linalg.norm(p) < 1095 else None)
    kg = P(600, -690, -500)                                                   # and the king was in the front, and he laughed so much
    [fill(w, kg + P(66 * i, -34, 62 * j), UP, X, (62, 30, 58), W.BLUE if (i + j) % 2 else STAGE, "the king was in the front", 446, 1130) for i in range(-2, 3) for j in range(-1, 2)]; [fill(w, kg + P(66 * i, 20 + 62 * m, 110), P(0, 0, -1), UP, (62, 22, 58), W.BLUE if m == 4 or abs(i) == 2 else STAGE, "the king was in the front", 446, 1130) for i in range(-2, 3) for m in range(5) if np.linalg.norm(kg + P(66 * i, 20 + 62 * m, 110)) < 1110]
    sit(w, kg, W.unit(P(-0.55, 0.2, -0.8)), KING, 2.3, ((1.2, 1.1), (1.0, 2.4)), "he laughed so much"); hk = kg + P(-10, 320, -30); hd(hk, 82, P(-0.5, 0.35, -0.8), KING, STAGE, "he laughed so much", 2.6); disc(hk + UP * 78, UP, 132, KING, "he laughed so much", 36, 15, lambda t: W.BLUE if t > 0.78 else KING); tube(w, [hk + P(40, 96, 0), hk + P(130, 160, 20), hk + P(210, 110, 40)], [16, 34, 12], W.BLUE, "he laughed so much", 7, 34)
    for n, (x, z, g) in enumerate(((330, -700, -1), (110, -780, 1), (790, -560, 1), (-120, -790, -1))): c = P(x, -800, z) if n != 2 else P(780, -640, -430); ball(c, (62, 40, 38), W.BLUE, "he had got a lot of dogs", 24, 12, lambda q: KING if (int(q[0] * 4) + int(q[1] * 3)) % 2 else W.BLUE); hh = c + P(66 * g, 44, -8); ball(hh, 34, KING, "he had got a lot of dogs", 18, 11, lambda q: W.BLUE if abs(q[0]) < 0.3 else KING); [tube(w, [hh + P(0, 14, 32 * e), hh + P(4, -34, 48 * e), hh + P(0, -64, 44 * e)], [14, 22, 13], KING, "he had got a lot of dogs", 6, 28) for e in (-1, 1)]; tube(w, [c + P(-56 * g, 14, 0), c + P(-96 * g, 56, 0)], [16, 11], KING, "he had got a lot of dogs", 6, 28); [rod(c + P(36 * a, -36, 14 * b), c + P(36 * a, -72, 14 * b), 13, W.BLUE, "he had got a lot of dogs", 20) for a in (-1, 1) for b in (-1, 1)]
    bk = P(-560, -800, -500); tube(w, [bk, bk + UP * 60, bk + UP * 130], [86, 122, 142], STAGE, "she had got a basket", 15, 42, lambda t, k: W.BLUE if (k + int(t * 6)) % 2 else STAGE); [ball(bk + P(math.cos(2.4 * n) * 36 * n ** 0.55, 158 + 44 * (n < 4) + 30 * (n == 0), math.sin(2.4 * n) * 36 * n ** 0.55), 41, ORANGE, "she had got a basket", 20, 12, lambda q: W.BLUE if q[1] > 0.84 else ORANGE) for n in range(10)]; [fill(w, bk + P(math.cos(a) * 140, 130 + math.sin(a) * 200, 0), P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (30, 22, 56), W.BLUE if z % 2 else STAGE, "she had got a basket", 446, 1130) for z in range(11) for a in [math.pi * (z + 0.5) / 11]]
    for x in range(-12, 13): [fill(w, P(x * 92, -880, z * 92), UP, X, (87, 13, 87), W.BLUE if (x + z * 2) % 5 == 0 else KING if (x + z) % 2 else STAGE, "everybody was talking", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 92, -880, z * 92)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she threw one at the man in the front", "he laughed so much", "the king was in the front", "he had got a lot of dogs", "she had got a basket", "she sold oranges", "it came off in one go")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "orange": eye([0, 140, -2050], [0, 20, 0], 78),
    "nelly": eye([-360, 760, -1450], [-60, 360, -40], 70),
    "king": eye([660, -240, -1550], [220, -220, -40], 68),
}
PARTS = {"nucleus": "Segments", "membrane": "Theatre", "cytoplasm": ("Pip", "even"), "sky": "Curtainup"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Bee", "Mass", 3), ("Hare", "Time", 2))]
HIVES = []
