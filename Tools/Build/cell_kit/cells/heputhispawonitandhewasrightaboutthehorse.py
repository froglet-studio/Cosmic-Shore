"""Go on. Ask it. Which one of these cars is from Kansas?
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "heputhispawonitandhewasrightaboutthehorse"
SEED = 3962
NAME = "You Asked Him Which Tree It Was and He Put His Paw On It"
DESCRIPTION = "It is a dog and he has got his paw on a tree. And he was meant to be a hunting dog and he just lay down in the shade. And one day the man said, let us go and sit under a hickory tree. And the dog went to one. And so he said, where is an oak, then. And it went and put its paw on it. And he said, a walnut. And it was. And he said, a stump, and a hazel. And his wife said, no. And he could find a car if you said the number plate. And he could find the man who sells hardware. And somebody said it in Greek, and he did it. And they wrote down all of the horses, on bits of paper, and he put his paw on one, and it won, and he did it seven times. And the man would not have a bet on it, not ever. He did not think that it was fair."
SUBJECT = "Jim the Wonder Dog, Llewellin setter, Marshall Missouri, Sam Van Arsdale, picked seven Kentucky Derby winners, hickory tree"
ORIGIN = {
    "maker": "a man, it is his dog, he does not know how he does it",
    "today": "go on, ask him which one is the hickory",
    "needs": "a ham bone, he has earned it",
}
LEAF, DOG, SLIP = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # it is a tree and it is a hickory, and the core is all of the leaves in the middle, and he knew
    FY = -800; PT_ = "it was a hickory and he knew that it was"
    tube(w, [P(0, FY, 60), P(10, -680, 60), P(-6, -560, 50), P(0, -450, 40)], [170, 122, 112, 138], SLIP, PT_, 15, 58, lambda t, k: W.BLUE if k % 5 == 0 else SLIP)
    for i in range(7): a = math.radians(-64.3 + 51.43 * i); d = P(math.cos(a), 0, math.sin(a)); tube(w, [P(0, -480, 40) + d * 90, d * 440 + UP * -330, d * 600 + UP * (-80 + 60 * (i % 2)), d * 690 + UP * (190 + 90 * (i % 3))], [64, 50, 38, 20], SLIP, PT_, 8, 56, lambda t, k: W.BLUE if k % 4 == 0 else SLIP); tube(w, [P(0, FY + 60, 60) + d * 110, d * 300 + UP * (FY + 24) + P(0, 0, 60), d * 460 + UP * (FY + 2)], [52, 34, 16], SLIP, PT_, 7, 56)
    N = 190
    for i in range(N):
        a = i * W.GOLDEN; v = -0.30 + 1.26 * (i + 0.5) / N; h_ = math.sqrt(max(0, 1 - v * v)); d = P(math.cos(a) * h_, v, math.sin(a) * h_); R = 660 + 120 * math.sin(a * 3 + v * 5) + 60 * ((i * 0.7549) % 1); q = d * R
        if (d[2] < -0.5 and math.hypot(d[0], d[1]) < 0.62) or np.linalg.norm(q) > 1040: continue
        u = W.unit(np.cross(d, P(0.3, 1, 0.2))); v2 = np.cross(d, u); an = i * 1.9; ax = u * math.cos(an) + v2 * math.sin(an); ay = np.cross(d, ax)
        for (g, L, sd) in ((0, 104, 0), (1, 82, 1), (1, 82, -1), (2, 60, 1), (2, 60, -1)): dd = W.unit(ax * (1.0 if sd == 0 else 0.55) + ay * sd * 0.9 - d * 0.2); p_ = q + ax * (60 - 62 * g if sd else 74) + ay * sd * (46 - 4 * g); fill(w, p_, W.unit(d + ay * sd * 0.35), dd, (L * 0.44, 12, L), W.BLUE if (i % 6 == 0 and sd == 0) else DOG if i % 9 == 4 and sd == 0 else LEAF, "it was a hickory and that was an oak", 446, 1130)
    for i in range(16): a = i * W.GOLDEN + 1; q = P(math.cos(a) * 560, -230 - 120 * ((i * 0.618) % 1), math.sin(a) * 560); (ball(q, P(34, 38, 34), DOG, "those are the nuts, that is how you can tell", 24, 13, lambda q_: W.BLUE if q_[1] > 0.7 else DOG) if q[2] > -470 or abs(q[0]) > 260 else None)
    # there he is, he has got his paw on it, and he is looking at you
    c = P(-230, FY + 150, -560); PD = "he put his paw on the right one, he always did"; f = W.unit(P(0.72, 0, 0.42)); s_ = P(-f[2], 0, f[0])
    for i in range(10): t = i / 9; o2 = c - f * 190 + f * 380 * t + UP * (20 * math.sin(math.pi * t)); rr = (62, 84, 94, 92, 90, 94, 102, 104, 92, 70)[i]; K = max(7, round(math.tau * rr / 46)); [fill(w, o2 + (s_ * math.cos(b) + UP * math.sin(b)) * rr, s_ * math.cos(b) + UP * math.sin(b), f, (math.tau * rr / K * 0.9, 14, 39), W.BLUE if math.sin(b) < -0.3 or (n * 3 + i * 2) % 11 == 0 else DOG, PD, 446, 1130) for n in range(K) for b in [math.tau * n / K]]
    [rod(c + f * g * 130 + s_ * e * 48 - UP * 70, c + f * g * 140 + s_ * e * 50 - UP * 134, 42, DOG, PD, 40) for (g, e) in ((-1, -1), (-1, 1), (1, 1))]; tube(w, [c + f * 150 - s_ * 50 - UP * 10, c + f * 210 - s_ * 40 + UP * 40, c + f * 262 + UP * 70 + s_ * 10], [34, 28, 30], DOG, PD, 7, 34, lambda t, k: W.BLUE if t > 0.8 else DOG)
    hf = W.unit(P(0.1, 0.1, -1)); hs = W.unit(np.cross(UP, hf)); h = c + f * 190 + UP * 166 - s_ * 20; ball(h, P(82, 80, 82), DOG, PD, 34, 14, lambda q: W.BLUE if abs(q[0]) < 0.25 and q[2] < 0 else DOG); [fill(w, h + hf * (82 + 32 * m) + hs * j_ * 30 - UP * 22, W.unit(UP + hf * 0.2), hf, (28, 40, 30), W.BLUE if j_ == 0 else DOG, PD, 446, 1130) for m in range(2) for j_ in (-1, 0, 1)]; ball(h + hf * 142 - UP * 8, P(20, 16, 17), LEAF, PD, 15, 12); [ball(h + hf * 72 + hs * e * 38 + UP * 20, P(15, 17, 14), LEAF, PD, 14, 12) for e in (-1, 1)]; [fill(w, h + hs * e * (88 + 6 * m) + UP * (14 - 46 * m), W.unit(hs * e + hf * 0.2), UP, (50 - 10 * m, 16, 44), SLIP if m else DOG, PD, 446, 1130) for e in (-1, 1) for m in range(3)]
    [fill(w, c - f * (212 + 34 * m) + UP * (30 + 26 * m), W.unit(UP + f), W.unit(-f + UP * 0.8), (30, 27, 39), W.BLUE if m == 4 else DOG, PD, 446, 1130) for m in range(5)]
    # that is him with his hat, and he is asking it, and that is the doctor with a list in Greek
    for (x, z, C, k_) in ((210, -700, SLIP, 0), (400, -600, LEAF, 1), (560, -430, SLIP, 2), (-560, -400, LEAF, 3)):
        c2 = P(x, FY + 14, z); f2 = W.unit(P(-x - 100, 0, -520 - z + 60)); man(w, c2, UP, f2, C, 1.6, ((1.0, 1.6 if k_ else 2.2), (0.4, 0.6) if k_ == 0 else (1.0, 1.5)), 0.15, part="and they asked it in Greek and he still knew"); q = c2 + UP * 314; hd(q, 48, f2, W.BLUE, DOG, "and they asked it in Greek and he still knew", False); [fill(w, q + UP * (44 + 24 * m), UP, X, ((120, 74)[m], 20, (120, 74)[m]), C, "and they asked it in Greek and he still knew", 446, 1130) for m in range(2)]
        if k_: [fill(w, c2 + f2 * 140 + UP * (206 + 0 * m), W.unit(-f2 + UP * 0.7), UP, (84, 14, 100), W.BLUE, "and they asked it in Greek and he still knew", 446, 1130) for m in range(1)]
    # and those are the horses, no, they are bits of paper with the horses on, and he has got one
    for i in range(8):
        a = math.radians(208 + 12.5 * i); q = P(math.cos(a) * 890, FY + 22, math.sin(a) * 870); d = W.unit(P(-math.cos(a), 1.7, -math.sin(a))); s2 = P(-math.sin(a), 0, math.cos(a)); u2 = np.cross(d, s2)
        if np.linalg.norm(q) > 1085: q = q * 1070 / np.linalg.norm(q)
        fill(w, q + d * 40, d, s2, (76, 15, 128), DOG if i == 3 else SLIP, "he put his paw on the one that was going to win", 446, 1130); [fill(w, q + d * 60 + s2 * (g - 1) * 32 + u2 * (10 if g % 2 else -6), d, u2 if g % 2 else s2, (12, 13, 32), W.BLUE, "he put his paw on the one that was going to win", 446, 1130) for g in range(3)]
    # that is the car, it is from Kansas
    c = P(500, FY + 80, 330); f = W.unit(P(1, 0, -0.5)); s_ = P(-f[2], 0, f[0]); [fill(w, c + f * (i - 2) * 84 + s_ * (j_ - 0.5) * 92 + UP * (62 * k_), UP, f, (87, 50, 79), W.BLUE if (i + j_ + k_) % 5 == 0 else DOG, "and he could find the car if you told him the number", 446, 1130) for i in range(5) for j_ in range(2) for k_ in range(2) if k_ == 0 or 0 < i < 4]
    for r in range(11): R = 50 + 88 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, W.unit(P(0.12 * math.sin(n * 2.1), 1, 0.12 * math.cos(n * 1.7 + r))), P(-math.sin(a), 0, math.cos(a)), (80, 11, math.tau * R / k * 0.9), W.BLUE if (n * 2 + r) % 9 == 0 else SLIP if (n + r) % 4 == 0 else LEAF, "and he used to go and lie down in the shade", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY + 9 * math.sin(n * 2.7 + r), math.sin(a) * R)] if np.linalg.norm(q) < 1108]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he put his paw on the right one, he always did", "and they asked it in Greek and he still knew", "he put his paw on the one that was going to win", "those are the nuts, that is how you can tell")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tree": eye([250, 200, -1950], [0, -80, 0], 72),
    "him": eye([-50, -350, -1800], [-120, -620, -560], 42),
    "asking": eye([1100, -150, -1500], [80, -560, -500], 46),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Climbers", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Coneflower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ichneumon", "Charge", 4), ("Weevil", "Time", 4), ("Helix", "Space", 4), ("OrchidMantis", "Mass", 4), ("Wasp", "Space", 4))]
HIVES = []
