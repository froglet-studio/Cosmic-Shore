"""It is a cart and it is pretending to be the weather.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasonlysomesaucepans"
SEED = 3498
NAME = "He Had Tied the Saucepans On and He Said He Was Thunder"
DESCRIPTION = "He was a king, and he had built a town, and it was not enough. He wanted to be the one who does the thunder. So he got a cart with four horses, and he got all of the saucepans and all of the kettles, and he tied them on the back with a bit of string. And he had a bridge made, and it was all brass, so that it would be louder. And he put a sheet on, and he went over it as fast as he could go. And it was a horrible noise. And he had got a lot of sticks, and they were on fire, and he threw them. He threw them at people. And that was the lightning. And he shouted, who am I. And they were all lying down in the road by then with their hands on their ears. And they said, you are the one who does the thunder. And he said, that is right. And he said that they could give him the cakes that they used to give to the other one. And he went round again. And there was a cloud. And there had only been the one, and it was quite a small one, and it had stopped. And it all went ever so quiet, except for the saucepans. And the real one does not use any sticks. And after that there was not a cart, and there was not a bridge, and there was not a town. There was a kettle."
SUBJECT = "Salmoneus, king of Elis, who imitated Zeus: he drove a chariot hung with bronze kettles over a brazen bridge to counterfeit thunder and hurled torches for lightning, until the real thunderbolt struck, Virgil, Apollodorus."
ORIGIN = {
    "maker": "somebody who wanted to be the one who does the thunder",
    "today": "there is a cloud and it has only just noticed",
    "needs": "the real thing",
}
CLOUD, PEOPLE, BRASS = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    def nag(c, k, dom, part, g=-1):                                          # a small one, galloping
        c = np.array(c, float); q_ = lambda x, y, z=0: c + P(g * x * k, y * k, z * k); ball(c, (92 * k, 46 * k, 40 * k), dom, part, 26 * k ** 0.5, 12); tube(w, [q_(70, 20), q_(128, 74), q_(150, 92)], [34 * k, 24 * k, 20 * k], dom, part, 7, 30 * k ** 0.5); tube(w, [q_(146, 94), q_(200, 66)], [21 * k, 12 * k], dom, part, 6, 28 * k ** 0.5); [tube(w, [q_(a, -24, z), q_(b, -70, z), q_(d, -100, z)], [15 * k, 10 * k, 8 * k], dom, part, 5, 30 * k ** 0.5, lambda t, k_: W.BLUE if t > 0.85 else dom) for a, b, d, z in ((62, 120, 170, 18), (62, 104, 140, -18), (-66, -110, -166, 18), (-66, -128, -190, -18))]; tube(w, [q_(-88, 14), q_(-140, 34), q_(-196, 20)], [11 * k, 13 * k, 6 * k], W.BLUE, part, 5, 32 * k ** 0.5)
    for i in range(41):                                                       # and he had a bridge made, and it was all brass
        a = math.radians(-14 + 208 * i / 40); R = 500; n_ = P(math.cos(a), math.sin(a), 0); t_ = P(-math.sin(a), math.cos(a), 0)
        for v in range(-2, 3): fill(w, n_ * R + Z * 78 * v, n_, t_, (74, 20, 44), W.BLUE if abs(v) == 2 and i % 2 else BRASS, "he had a bridge made and it was all brass", 446, 1130)
        [fill(w, n_ * 555 + Z * 176 * g, Z * g, n_, (20, 16, 72), W.BLUE if i % 4 == 0 else BRASS, "he had a bridge made and it was all brass", 446, 1130) for g in (-1, 1) if i % 2 == 0]
    for g in (-1, 1): [fill(w, P(g * (520 + 13 * h), -170 - 74 * h, 84 * v), P(g, 0, 0), UP, (78, 24, 68), W.BLUE if (h + v) % 5 == 0 else BRASS, "he had a bridge made and it was all brass", 446, 1130) for h in range(9) for v in (-2, -1, 0, 1, 2)]
    def on(d, r=520): a = math.radians(d); return P(math.sin(a), math.cos(a), 0) * r, P(math.sin(a), math.cos(a), 0), P(math.cos(a), -math.sin(a), 0)
    for n, (d, z) in enumerate(((24, -70), (30, 70))): p, u, t_ = on(d, 620); ax = t_; [None]; ball(p, (104, 62, 48), PEOPLE, "he got a cart with four horses", 34, 12, lambda q: W.BLUE if q[1] > 0.7 else PEOPLE); p = p + Z * z; tube(w, [p + ax * 66, p + ax * 156 + u * 84, p + ax * 190 + u * 100], [50, 38, 32], PEOPLE, "he got a cart with four horses", 9, 36, lambda t, k: W.BLUE if k == 2 else PEOPLE); tube(w, [p + ax * 190 + u * 100, p + ax * 268 + u * 58], [34, 20], PEOPLE, "he got a cart with four horses", 8, 32); [tube(w, [p + ax * a0 - u * 30, p + ax * a1 - u * 64, p + ax * a2 - u * 70], [24, 17, 13], PEOPLE, "he got a cart with four horses", 6, 34, lambda t, k: W.BLUE if t > 0.8 else PEOPLE) for a0, a1, a2 in ((64, 150, 220), (50, 120, 176), (-66, -130, -200), (-76, -150, -230))]
    c, u, t_ = on(-16, 550)                                                    # and he had tied the saucepans on
    for g in (-1, 1):
        [fill(w, c + u * 84 + (u * math.cos(q) + t_ * math.sin(q)) * 82 + Z * 104 * g, u * math.cos(q) + t_ * math.sin(q), t_ * math.cos(q) - u * math.sin(q), (22, 18, 36), W.BLUE if i % 4 == 0 else CLOUD, "he got a cart with four horses", 446, 1130) for i, q in enumerate([math.tau * z / 14 for z in range(14)])]; [fill(w, c + u * (170 + 50 * h) + t_ * 60 * x + Z * 74 * g, Z * g, u, (54, 15, 46), W.BLUE if h == 1 else CLOUD, "he got a cart with four horses", 446, 1130) for x in (-1, 0, 1) for h in (0, 1)]
    [fill(w, c + u * (170 + 50 * h) + t_ * 96 + Z * 46 * v, t_, u, (42, 15, 46), W.BLUE if h else CLOUD, "he got a cart with four horses", 446, 1130) for v in (-1, 0, 1) for h in (0, 1)]; man(w, c + u * 190, W.unit(u + t_ * 0.1), W.unit(t_ - Z * 0.5), BRASS, 1.45, ((1.1, 2.6), (1.0, 1.4)), 0.2, part="he said who am I"); h_ = c + u * 462; [fill(w, h_ + t_ * 44 * math.cos(q) + Z * 44 * math.sin(q) + u * 18 * (i % 2), t_ * math.cos(q) + Z * math.sin(q), u, (24, 13, 40 + 24 * (i % 2)), W.BLUE if i % 2 else BRASS, "he said who am I", 446, 1130) for i, q in enumerate([math.tau * z / 9 for z in range(9)])]
    for n in range(8):                                                        # except for the saucepans
        p, u, t_ = on(-38 - 8 * n, 640 + 60 * math.sin(n * 2.1)); R = 48 + 12 * (n % 3); z = -80 + 150 * ((n * 0.618) % 1); c = p + Z * z; x_ = W.unit(t_ + u * math.sin(n * 1.7)); y_ = np.cross(Z, x_)
        ball(c, (R, R, R), BRASS if n % 3 else W.BLUE, "except for the saucepans", 26, 12, lambda q, n=n: W.BLUE if abs(q[1]) < 0.2 else BRASS if n % 2 else CLOUD, lambda q, y_=y_: q @ y_ < 0.35); [fill(w, c + x_ * (R + 30 + 32 * m), Z, x_, (15, 13, 30), BRASS, "except for the saucepans", 446, 1130) for m in range(3)]
    for n in range(6):                                                        # and he had got a lot of sticks, and they were on fire
        a = math.radians(20 + 29 * n); c = P(math.cos(a) * 800, 300 + 330 * math.sin(a) - 120 * (n % 2), -330 - 60 * (n % 2)); d = W.unit(P(math.cos(a) * 0.8, -0.7, -0.3)); rod(c, c - d * 130, 20, BRASS, "they were on fire and he threw them", 40) if np.linalg.norm(c - d * 130) > 500 else None; [fill(w, c + d * (26 + 30 * m) + P(18 * math.sin(m * 2 + n), 0, 0), P(0, 0.2, -1), d, (52 - 12 * m, 15, 50), W.BLUE if m == 1 else CLOUD, "they were on fire and he threw them", 446, 1130) for m in range(3)]
    for n in range(26):                                                       # and there was a cloud, and there had only been the one
        a = n * W.GOLDEN; r = 290 * math.sqrt((n + 0.5) / 26); c = P(610 + math.cos(a) * r * 1.1, 760 - 0.0006 * r * r + 60 * math.cos(a), 60 + math.sin(a) * r * 0.8); R = 92 - 0.08 * r; ball(c, (R * 1.25, R * 0.72, R), CLOUD, "it was quite a small one and it had stopped", 48, 13, lambda q: W.BLUE if q[1] < -0.72 else CLOUD, lambda q: q[1] > -0.85) if 600 < np.linalg.norm(c) < 1050 else None
    zg = [P(640, 650, -220), P(740, 480, -260), P(660, 460, -270), P(770, 230, -300), P(690, 220, -300), P(790, -60, -320)]; [rod(zg[i], zg[i + 1], 34, W.BLUE if i % 2 else BRASS, "the real one does not use any sticks", 48) for i in range(5)]
    for n in range(9):                                                        # and they were all lying down in the road
        x = -640 + 160 * n; z = -470 + 130 * math.sin(n * 1.9) - 60; g = 1 if n % 2 else -1; c = P(x, -770, z)
        if np.linalg.norm(c) > 1040: continue
        tube(w, [c + P(-66 * g, 6, 0), c + P(20 * g, 14, 0), c + P(130 * g, -2, 30), c + P(210 * g, -6, 40)], [44, 50, 34, 22], PEOPLE if n % 3 else CLOUD, "they were all lying down in the road", 10, 36, lambda t, k: W.BLUE if k % 5 == 0 else PEOPLE); ball(c + P(-128 * g, 14, -8), 44, PEOPLE, "they were all lying down in the road", 23, 11); [tube(w, [c + P(-50 * g, 26, 40 * e), c + P(-90 * g, 60, 74 * e), c + P(-128 * g, 40, 58 * e)], [16, 15, 14], CLOUD, "they were all lying down in the road", 6, 28) for e in (-1, 1)]
    for x in range(-12, 13): [fill(w, P(x * 90, -850, z * 90), UP, X, (85, 15, 85), W.BLUE if (x + z * 2) % 5 == 0 else PEOPLE if (x + z) % 2 else CLOUD, "there was not a town", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 90, -850, z * 90)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he said who am I", "he got a cart with four horses", "except for the saucepans", "the real one does not use any sticks", "they were on fire and he threw them", "they were all lying down in the road")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bridge": eye([0, 220, -1950], [0, 60, 0], 72),
    "cart": eye([-420, 920, -1150], [0, 560, 0], 72),
    "road": eye([380, -420, -1600], [0, -200, 0], 78),
}
PARTS = {"nucleus": "Holdthedoor", "membrane": "Lightning", "cytoplasm": ("Skillet", "even"), "sky": "Longbridge"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 3), ("Beetle", "Time", 2))]
HIVES = []
