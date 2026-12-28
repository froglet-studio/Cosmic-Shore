"""Somebody was up on the balcony with a knife and nothing to do.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hewassupposedtobeguardingtheemperor"
SEED = 3791
NAME = "It Was a Very Long Service and He Did Not Know the Words"
DESCRIPTION = "He was from the north, and he had come down the rivers, and it had taken two years. And he had got a job. And he was a guard for the emperor, and he had a big axe, and he had a red cloak, and he was paid in gold. And the emperor went to church. And it was the biggest one in the world. And it had a dome on it, and it was as if somebody was holding it up on a chain from the sky, and there were forty windows round the bottom and the light came in, and it was all gold. And they were singing, and it was in Greek. And he was up on the balcony, against the marble, and he was watching to see if anybody was going to kill the emperor. And nobody was. And it had been two hours. And he had a look round. And he had his little knife. And he thought, I will just do one line. And it was good marble, and it was nice and soft. And he put his name. And he had to do it with his hand behind him when the priest looked up. And it was in the letters that they have at home, the ones that are all sticks. And it said, Halfdan was here. It said some more, but it has been leaned on. And he blew the dust off. And then it was the end, and they all went out. And that was a thousand years ago. And the emperor has gone, and his gold has gone, and nobody can remember which one it was. And people come up the ramp with a camera, and they do not look at the ceiling. They say, where is Halfdan?"
SUBJECT = "The Halfdan runic inscription carved by a Varangian guard on a marble parapet in the gallery of Hagia Sophia in Constantinople."
ORIGIN = {
    "maker": "a man with an axe, who was a long way from home",
    "today": "they have got to the bit where everybody stands up",
    "needs": "a stool",
}
GUARD, GOLD, MARBLE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # it had a dome on it, as if somebody was holding it up on a chain, and forty windows round the bottom
    for m in range(9):
        ph = math.radians(8 + 9.6 * m); R = 900 * math.cos(ph); y = 60 + 830 * math.sin(ph) * 1.0; k = max(8, round(math.tau * R / 128))
        for n in range(k):
            a = math.tau * (n + 0.5 * (m % 2)) / k; o = P(math.cos(a) * math.cos(ph), math.sin(ph), math.sin(a) * math.cos(ph))
            if math.sin(a) < -0.62 and m < 6: continue
            fill(w, P(math.cos(a) * R, y, math.sin(a) * R), -o, P(-math.sin(a), 0, math.cos(a)), (118, 9, math.tau * R / k * 0.93), W.BLUE if m in (3, 7) and n % 2 else GOLD if (n + 2 * m) % 5 else MARBLE, "it had a dome on it and it was all gold", 446, 1130)
    for n in range(40):
        a = math.tau * n / 40; o = P(math.cos(a), 0, math.sin(a))
        if math.sin(a) < -0.62: continue
        fill(w, o * 905 + UP * 20, -o, UP, (52, 22, 118), GOLD, "forty windows round the bottom", 446, 1130); a2 = a + math.pi / 40; fill(w, P(math.cos(a2), 0, math.sin(a2)) * 930 + UP * 20, -o, UP, (64, 9, 96), W.BLUE, "forty windows round the bottom", 446, 1130)
    for i in range(3): rod(P(0, 905 + 60 * i, 0), P(0, 955 + 60 * i, 0), 22 if i % 2 else 34, W.BLUE, "as if somebody was holding it up on a chain", 50)
    # and under it there are the arches and the marble, and it goes round
    for n in range(12):
        a = math.radians(-34 + 22.6 * n); o = P(math.cos(a), 0, math.sin(a)); cl = o * 890; [fill(w, cl + P(math.cos(v), 0, math.sin(v)) * 38 + UP * (-560 + 92 * m), P(math.cos(v), 0, math.sin(v)), UP, (42, 9, 87), W.BLUE if m in (0, 4) else GUARD if n % 2 else MARBLE, "it was up against the marble", 446, 1130) for m in range(5) for v in np.linspace(0, math.tau, 5, endpoint=False)]
        a2 = a + math.radians(11.3); [fill(w, q, W.unit(P(-math.cos(aa), -0.5 * math.sin(v), -math.sin(aa))), W.unit(P(math.sin(aa) * math.sin(v), math.cos(v), -math.cos(aa) * math.sin(v))), (52, 13, 56), GOLD if j_ % 2 else MARBLE, "it was up against the marble", 446, 1130) for j_, v in enumerate(np.linspace(0.2, math.pi - 0.2, 7)) for aa in [a2 + math.radians(10.4) * math.cos(v)] for q in [P(math.cos(aa) * 890, -170 + 130 * math.sin(v), math.sin(aa) * 890)]] if n < 11 else None
    # he had his little knife, and he put his name, in the letters that are all sticks
    for i in range(-7, 8): [fill(w, P(92 * i, -560 - 86 * m, -560 - 30 * abs(math.cos(i / 7 * 1.2))), W.unit(P(0.0, 0.1, -1)), X, (81, 18, 87), W.BLUE if m == 2 or (abs(i) == 7) else MARBLE, "it was good marble and it was nice and soft", 446, 1130) for m in range(3)]; fill(w, P(92 * i, -506, -520), UP, X, (122, 20, 87), W.BLUE if i % 3 == 0 else MARBLE, "it was good marble and it was nice and soft", 446, 1130)
    RUN = ("|/-", "|v", "|//", "|^", "|v-", "|/", "|-v", "|^/")
    for i, ch in enumerate(RUN):
        x = -300 + 84 * i; z = -604 - 30 * abs(math.cos(x / 92 / 7 * 1.2)); [fill(w, P(x + dx, -604 + dy, z), -Z, W.unit(P(ax, ay, 0)), (15, 16, L), GOLD, "and he put his name", 446, 1130) for c_ in ch for dx, dy, ax, ay, L in {"|": [(0, 0, 0, 1, 128)], "/": [(24, 22, 1, 1, 54)], "v": [(24, 14, 1, -1, 54)], "-": [(26, -34, 1, 0.2, 40)], "^": [(22, 44, 1, -0.9, 46), (-22, 44, 1, 0.9, 46)]}[c_]]
    # he was a guard, and he had a big axe, and he had a red cloak
    b = P(430, -870, -600); g = W.unit(P(-0.8, 0.0, -0.4)); s_ = np.cross(UP, g); b = P(440, -500, -440); b = P(470, -850, -700); man(w, b, UP, g, GUARD, 1.9, ((1.2, 1.7), (0.6, 0.8)), 0.3, part="he was a guard and he had a red cloak"); h = b + UP * 372; hd(h, 62, W.unit(g - Z * 0.4 + UP * 0.2), W.BLUE, GOLD, "he was a guard and he had a red cloak"); [fill(w, h - UP * (30 + 30 * m) + g * (46 - 4 * m) - Z * 16, W.unit(g - Z * 0.5), UP, (66 - 14 * m, 20, 27), GOLD, "he was a guard and he had a red cloak", 446, 1130) for m in range(4)]
    tube(w, [h + UP * 26, h + UP * 66, h + UP * 104], [68, 54, 12], MARBLE, "he was a guard and he had a red cloak", 9, 30, lambda t, k: W.BLUE if k % 3 == 0 else MARBLE); [fill(w, b - g * (62 + 16 * m) + s_ * 50 * j_ + UP * (300 - 62 * m), W.unit(-g + UP * 0.2), UP, (47, 11, 58), GUARD if (m + j_) % 3 else W.BLUE, "he was a guard and he had a red cloak", 446, 1130) for m in range(5) for j_ in (-1, 0, 1)]
    ax = b + P(170, 0, 30); rod(ax, ax + UP * 420, 18, GOLD, "he had a big axe", 56); [fill(w, ax + UP * (370 + 34 * j_) + X * (44 + 40 * i), -Z, UP, (38, 15, 32 + 12 * i), W.BLUE if i == 2 else MARBLE, "he had a big axe", 446, 1130) for i in range(3) for j_ in (-1, 0, 1)]
    kn = b + UP * 262 + g * 150 - Z * 0; rod(kn, kn + W.unit(P(-1, -0.4, 0.3)) * 96, 15, W.BLUE, "he had his little knife", 40)
    # and the emperor is down there, and nobody was going to kill him, and they are singing
    for r in range(6): R = 340 + 122 * r; k = round(math.tau * R / 122); [fill(w, P(math.cos(a) * R, -900 if math.sin(a) < 0.1 else -760, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (116, 11, math.tau * R / k * 0.92), W.BLUE if (n + r) % 4 == 0 else MARBLE if r % 2 else GUARD, "they were singing and it was in Greek", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 900 if math.sin(a) < 0.1 else 760) < 1112]
    for n in range(12): a = math.radians(6 + 15.3 * n); b2 = P(math.cos(a) * (560 + 90 * (n % 2)), -740, math.sin(a) * (560 + 90 * (n % 2))); C_ = (GUARD, GOLD)[n % 2]; tube(w, [b2, b2 + UP * 90, b2 + UP * 190], [62, 46, 40], C_, "they were singing and it was in Greek", 9, 44, lambda t, k: W.BLUE if k == 0 else C_); hd(b2 + UP * 236, 36, W.unit(P(-math.cos(a), 0, -math.sin(a))), W.BLUE, MARBLE, "they were singing and it was in Greek"); ball(b2 + UP * 270, P(36, 24, 36), C_, "they were singing and it was in Greek", 17, 9)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and he put his name", "he was a guard and he had a red cloak", "he had a big axe", "they were singing and it was in Greek")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "name": eye([-50, -500, -1600], [-20, -600, -580], 42),
    "guard": eye([350, -450, -1700], [430, -620, -680], 42),
    "dome": eye([-200, -200, -1750], [0, 350, 200], 66),
}
PARTS = {"nucleus": "Candles", "membrane": "Chandeliers", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Saguaro", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Welwitschia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Stapelia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Midge", "Time", 5), ("Tipula", "Mass", 4), ("Upupa", "Space", 4), ("Hornet", "Charge", 4), ("Cicada", "Time", 4))]
HIVES = []
