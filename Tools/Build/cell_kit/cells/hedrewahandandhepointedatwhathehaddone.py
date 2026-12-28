"""I did not do it. It was wet when I got here.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hedrewahandandhepointedatwhathehaddone"
SEED = 3967
NAME = "He Left His Book Open for One Night and He Knew Who It Was"
DESCRIPTION = "It is a big book and there is a hole in the writing, it is a stain. And he was a monk, and he had been writing it for weeks and weeks, and he had gone to bed. And he had left it open. And in the morning it was all wet, and it smelled, and it was the cat. And you could not rub it out. And so he had to miss that bit. And he drew a picture of a cat, and he drew two hands, and they are pointing at it. And he wrote, there is nothing missing here, but a cat weed on it in the night. And he said, bad cat. And he said, do not leave your books open at night where cats can come. And that was six hundred years ago, and it still says it. And there is another one with paw marks on, it had trodden in the ink. And it has got all four feet."
SUBJECT = "Deventer manuscript about 1420, Confundatur pessimus cattus, Cologne archive, pointing hands, cat urine; Dubrovnik inky paw prints"
ORIGIN = {
    "maker": "a monk, he is ever so cross",
    "today": "look, look what he has done, right on the good bit",
    "needs": "some fish, for the cat, no, not for the cat",
}
PAGE, INK, CAT = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # it is a page, it is stood up, and the core is what the cat did, it went right through
    PG = "it had taken him weeks and weeks to do it"
    def blot(b): return 470 + 46 * math.sin(3 * b + 0.6) + 34 * math.sin(5 * b - 1) + 18 * math.sin(9 * b)
    for i in range(17):
        for j_ in range(19):
            x, y = (i - 8) * 92, (j_ - 9) * 92 + 40; q = P(x, y, 190 - 0.00022 * x * x); b = math.atan2(y, x)
            if math.hypot(x, y) < blot(b) + 26 or np.linalg.norm(q) > 1085 or y < -800: continue
            fill(w, q, W.unit(P(0.0004 * x * 1.0, 0, -1)), UP, (89, 13, 89), W.BLUE if (3 * i + 7 * j_) % 23 == 0 else INK if i in (0, 16) else PAGE, PG, 446, 1130)
    for n in range(46):
        b = math.tau * n / 46; R = blot(b); [fill(w, P(math.cos(b) * (R - 24 + 40 * g), math.sin(b) * (R - 24 + 40 * g), 150 - 34 * g), W.unit(P(math.cos(b) * 0.5, math.sin(b) * 0.5, -1)), P(math.cos(b), math.sin(b), 0), (62, 13, 40), W.BLUE if (n + g) % 4 == 0 else CAT, "and in the morning it was all wet and it smelled", 446, 1130) for g in range(2) if np.linalg.norm(P(math.cos(b) * (R - 24 + 40 * g), math.sin(b) * (R - 24 + 40 * g), 150 - 34 * g)) > 472]
    # that is the writing, and it has to go round it
    for j_ in range(21):
        y = 780 - 74 * j_; x = -620 + 20 * math.sin(j_ * 2)
        k = 0
        while x < 620:
            L = 34 + 46 * abs(math.sin(j_ * 3.1 + k * 1.9)); b = math.atan2(y, x + L / 2); q = P(x + L / 2, y, 130); k += 1
            if math.hypot(q[0], y) > blot(b) + 74 and np.linalg.norm(q) < 1060 and y > -760: fill(w, q, -Z, X, (22, 12, L * 0.86), CAT if (k == 1 and j_ % 4 == 0) else INK, "and there is nothing missing, it says so", 446, 1130); (fill(w, q + UP * 26, -Z, UP, (12, 12, 26), W.BLUE, "and there is nothing missing, it says so", 446, 1130) if k % 3 == 0 else None)
            x += L + 14
    # those are the hands, he drew them, and they are pointing at it
    for (e, y0) in ((-1, -330), (1, 250)):
        o = P(e * 800, y0, -210); d = W.unit(P(-e, -0.1 if y0 > 0 else 0.35, -0.22)); u = W.unit(UP - d * d[1]); s_ = np.cross(d, u)
        tube(w, [o - d * 60, o + d * 60], [118, 100], CAT, "he drew a hand and he pointed at what he had done", 13, 56, lambda t, k: W.BLUE if k % 4 == 0 else CAT); tube(w, [o + d * 60, o + d * 130, o + d * 220], [66, 88, 80], INK, "he drew a hand and he pointed at what he had done", 12, 44)
        tube(w, [o + d * 210 + u * 44, o + d * 320 + u * 46, o + d * 400 + u * 40], [30, 27, 20], INK, "he drew a hand and he pointed at what he had done", 7, 36, lambda t, k: W.BLUE if t > 0.86 else INK); tube(w, [o + d * 130 + u * 80, o + d * 200 + u * 140, o + d * 250 + u * 150], [28, 26, 20], INK, "he drew a hand and he pointed at what he had done", 7, 34); [tube(w, [o + d * 220 + u * (6 - 40 * g), o + d * 270 + u * (4 - 40 * g) - s_ * 0, o + d * 262 + u * (0 - 40 * g) - Z * 60], [23, 23, 20], INK, "he drew a hand and he pointed at what he had done", 6, 30) for g in range(3)]
    # and that is him, he is going, he has got his tail up, and he does not care
    c = P(400, -560, -560); f = W.unit(P(0.85, 0, -0.35)); s_ = P(-f[2], 0, f[0]); PC = "it was the cat and he did not even say sorry"
    for i in range(9): t = i / 8; o2 = c - f * 190 + f * 360 * t + UP * (12 * math.sin(math.pi * t * 2)); rr = (54, 78, 88, 84, 78, 76, 78, 74, 52)[i]; K = max(7, round(math.tau * rr / 44)); [fill(w, o2 + (s_ * math.cos(b) + UP * math.sin(b)) * rr, s_ * math.cos(b) + UP * math.sin(b), f, (math.tau * rr / K * 0.9, 14, 41), W.BLUE if math.sin(b) < -0.75 else INK if i % 3 == 1 and math.sin(b) > 0 else CAT, PC, 446, 1130) for n in range(K) for b in [math.tau * n / K]]
    [tube(w, [c + f * g * 130 + s_ * e * 44 - UP * 50, c + f * (g * 130 + 40 * e * g) + s_ * e * 46 - UP * 170, c + f * (g * 130 + 40 * e * g + 24) + s_ * e * 46 - UP * 186], [27, 22, 22], CAT, PC, 6, 36, lambda t, k: W.BLUE if t > 0.7 else CAT) for g in (-1, 1) for e in (-1, 1)]; tube(w, [c - f * 180 + UP * 40, c - f * 260 + UP * 140, c - f * 240 + UP * 260, c - f * 180 + UP * 330], [24, 23, 22, 17], CAT, PC, 7, 36, lambda t, k: INK if k % 3 == 1 else CAT)
    hf = W.unit(f * 0.7 - Z * 0.9 + UP * 0.1); hs = W.unit(np.cross(UP, hf)); h = c + f * 230 + UP * 96; ball(h, P(74, 66, 72), CAT, PC, 30, 14); [fill(w, h + hs * e * 42 + UP * (64 + 24 * m), hf, W.unit(UP + hs * e * 0.3), (44 - 24 * m, 18, 32), CAT if m == 0 else INK, PC, 446, 1130) for e in (-1, 1) for m in range(2)]; [ball(h + hf * 66 + hs * e * 28 + UP * 10, P(15, 17, 13), INK, PC, 14, 13) for e in (-1, 1)]; ball(h + hf * 72 - UP * 18, P(26, 17, 16), W.BLUE, PC, 15, 12)
    # those are his feet, he trod in the ink, and it goes all over
    for i in range(17):
        t = i / 16; p_ = P(-560 + 900 * t, 690 - 1180 * t + 130 * math.sin(t * 7), 60); b = math.atan2(p_[1], p_[0])
        if math.hypot(p_[0], p_[1]) < blot(b) + 60: p_ = P(math.cos(b), math.sin(b), 0) * (blot(b) + 70) + Z * 60
        if np.linalg.norm(p_) > 1040: continue
        a = -0.9 + 0.5 * math.cos(t * 7); d = P(math.cos(a), math.sin(a), 0); s2 = P(-math.sin(a), math.cos(a), 0); p_ = p_ + s2 * 36 * (-1) ** i; disc(p_, -Z, 21, CAT, "he had trodden in the ink as well", 20, 12); [fill(w, p_ + d * (36 - 7 * abs(g)) + s2 * g * 19, -Z, d, (15, 12, 19), CAT, "he had trodden in the ink as well", 446, 1130) for g in (-1.5, -0.5, 0.5, 1.5)]
    # that is him in his nightie, and he has got his candle, and he has just seen it
    FY = -790; c = P(-300, FY + 40, -600); f = W.unit(P(0.6, 0, 0.5)); PM = "bad cat, he wrote it down, and it still says it"; man(w, c, UP, f, PAGE, 1.95, ((0.9, 2.8), (0.9, 1.5)), 0.1, part=PM); h = c + UP * 382; hd(h, 56, f, W.BLUE, INK, PM, False); [fill(w, c + UP * (26 + 52 * m) + P(math.cos(b), 0, math.sin(b)) * (120 - 12 * m), W.unit(P(math.cos(b), 0.25, math.sin(b))), UP, (math.tau * (120 - 12 * m) / 11 * 0.88, 13, 48), W.BLUE if (n + m) % 5 == 0 else PAGE, PM, 446, 1130) for m in range(5) for n in range(11) for b in [math.tau * n / 11]]; s_ = P(-f[2], 0, f[0]); q = c + f * 150 + UP * 240; rod(q, q + UP * 70, 24, INK, PM, 34); ball(q + UP * 100, P(20, 34, 20), CAT, PM, 17, 12)
    # and there is his ink, it has gone over, and his feather
    o = P(20, FY + 90, -790); [fill(w, o + X * (62 * m) + (UP * math.cos(b) + Z * math.sin(b)) * R, UP * math.cos(b) + Z * math.sin(b), X, (math.tau * R / 8 * 0.88, 14, 57), W.BLUE if n % 4 == 0 else INK, "and he had knocked it over", 446, 1130) for (m, R) in ((-1, 66), (0, 72), (1, 36)) for n in range(8) for b in [math.tau * n / 8]]; [fill(w, o + P(120 + 44 * i, -60, 30 * math.sin(i * 2)), UP, X, (62 + 24 * (i % 2), 12, 41), INK, "and he had knocked it over", 446, 1130) for i in range(4)]
    for r in range(11): R = 50 + 88 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (82, 11, math.tau * R / k * 0.9), W.BLUE if (n * 2 + r) % 9 == 0 else CAT if (n + r) % 2 else INK, "it was cold and it was not even light", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY, math.sin(a) * R)] if np.linalg.norm(q) < 1108]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was the cat and he did not even say sorry", "he drew a hand and he pointed at what he had done", "bad cat, he wrote it down, and it still says it", "he had trodden in the ink as well", "and there is nothing missing, it says so")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "page": eye([0, 100, -1950], [0, -20, 0], 74),
    "cat": eye([600, -350, -1800], [360, -540, -540], 42),
    "monk": eye([-100, -300, -1850], [-250, -560, -600], 42),
}
PARTS = {"nucleus": "Molecule", "membrane": "Tracery", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PaperLantern", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.3},
    {"species": "GhostOrchid", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "BleedingHeart", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Anglerfish", "Charge", 2), ("Bathypterois", "Time", 4), ("BarnOwl", "Space", 4), ("VampireSquid", "Mass", 4), ("Caligo", "Mass", 4))]
HIVES = []
