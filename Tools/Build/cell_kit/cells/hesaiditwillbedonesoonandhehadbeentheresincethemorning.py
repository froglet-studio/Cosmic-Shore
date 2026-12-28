"""It is a pot of rice and the fire is a very long way down.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaiditwillbedonesoonandhehadbeentheresincethemorning"
SEED = 3644
NAME = "He Said If That Can Keep You Warm Then This Can Cook"
DESCRIPTION = "It was winter and there was a lake, and it was so cold. And the king said, I will give anybody a bag of gold if they can stand in that all night. And there was a poor man and he did it. And in the morning he was still there. And the king said, however did you do it. And he said, there was a lamp, it was up in the palace in a window, and I looked at it all night. And the king said, oh, so you were getting warm off my lamp. And he did not give him the gold. And the next day somebody very clever did not come to work. And the king sent for him. And he said, I am coming when I have cooked my rice. And the king waited and he waited. And it got to the evening. And he went to look. And there was a fire on the ground, and it was a little one. And there were three long, long poles, and there was a pot, and it was right up at the top. And he was sitting there. And the king said, that will never cook, it is much too far. And he said, it will, your majesty, it is much nearer than your lamp was. And the king did not say anything. And then he went and got the gold."
SUBJECT = "Birbal's khichdi, the tale of Emperor Akbar's clever minister cooking rice in a pot hung far above the fire to win justice for the man who stood all night in the cold lake."
ORIGIN = {
    "maker": "somebody very clever who had not come to work",
    "today": "it is not hot yet",
    "needs": "the king to understand",
}
POLE, FIRE, LAMP = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    top = P(0, 700, 0)                                                        # there were three long long poles and there was a pot, and it was right up at the top: the core hangs under it
    for n in range(3):
        a = math.radians(-90 + 60 + 120 * n); o = P(math.cos(a), 0, math.sin(a)); a0 = o * 760 - UP * 700; b0 = top + o * 60 + UP * 200; L = b0 - a0; N = 19; d = W.unit(L); u = W.tangent_pair(d)
        for m in range(N): c = a0 + L * (m + 0.5) / N; [fill(w, c + (u[0] * math.cos(q) + u[1] * math.sin(q)) * 46, u[0] * math.cos(q) + u[1] * math.sin(q), d, (44, 14, np.linalg.norm(L) / N * 0.93), W.BLUE if m % 5 == 4 else POLE, "there were three long poles and there was a pot at the top", 446, 1130) for z_ in range(6) for q in [math.tau * z_ / 6] if 495 < np.linalg.norm(c) < 1096]
    for m in range(5): t = m / 4; [fill(w, top + UP * (150 + 24 * m) + P(math.cos(q), 0, math.sin(q)) * 92, P(math.cos(q), 0, math.sin(q)), P(-math.sin(q), 0, math.cos(q)), (22, 26, 58), FIRE, "there were three long poles and there was a pot at the top", 446, 1130) for z_ in range(10) for q in [math.tau * z_ / 10]]
    for r in range(7):                                                        # the pot
        th = math.radians(-78 + 21 * r); R = 235 * math.cos(th) if r < 6 else 190; y = 690 + 200 * math.sin(th) * 0.8 if r < 6 else 860; k = max(8, round(math.tau * R / 74)); [fill(w, P(math.cos(q) * R, y - 60, math.sin(q) * R), W.unit(P(math.cos(q) * math.cos(th), math.sin(th), math.sin(q) * math.cos(th))), P(-math.sin(q), 0, math.cos(q)), (70, 24, math.tau * R / k * 0.92), W.BLUE if (j + r) % 4 == 0 else FIRE, "he was cooking his rice", 446, 1130) for j in range(k) for q in [math.tau * (j + 0.5 * (r % 2)) / k] if np.linalg.norm(P(math.cos(q) * R, y - 60, math.sin(q) * R)) > 500]
    [fill(w, P(70 * math.cos(n * 2.4) * (n % 4) * 0.6, 800 + 12 * (n % 3), 70 * math.sin(n * 2.4) * (n % 4) * 0.6), W.unit(P(math.cos(n), 1, math.sin(n))), P(math.sin(n), 0, math.cos(n)), (30, 24, 66), W.BLUE if n % 3 else LAMP, "he was cooking his rice", 446, 1130) for n in range(26)]
    for n in range(26):                                                       # and there was a fire on the ground and it was a little one
        a = 2.399 * n; r = 15 * math.sqrt(n) * 1.9; h = 210 * (1 - r / 180); [fill(w, P(math.cos(a) * r, -780 + 40 + h * m * 0.33, math.sin(a) * r), P(math.cos(a), 0.1, math.sin(a)), UP + P(0.2 * math.sin(n), 0, 0.2 * math.cos(n)), (40 - 11 * m, 14, 66), W.BLUE if m == 2 else FIRE, "there was a fire on the ground and it was a little one", 446, 1130) for m in range(3)]
    for n in range(7): a = math.tau * n / 7; rod(P(math.cos(a) * 210, -800, math.sin(a) * 210), P(-math.cos(a) * 20, -770, -math.sin(a) * 20), 34, POLE, "there was a fire on the ground and it was a little one", 66, 3)
    for r in range(9): R = 300 + 84 * r; k = round(math.tau * R / 112); y = -800 - (R / 1000) ** 2 * 40; [fill(w, P(math.cos(a) * R, y, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (78, 12, math.tau * R / k * 0.92), (W.BLUE if (j + r) % 3 else LAMP) if r < 5 else (W.BLUE if (j * 2 + r) % 5 == 0 else LAMP), "there was a lake and it was so cold", 446, 1130) for j in range(k) for a in [math.tau * (j + 0.5 * (r % 2)) / k] if np.linalg.norm(P(math.cos(a) * R, y, math.sin(a) * R)) < 1104]
    b = P(-280, -790, -480); sit(w, b, W.unit(P(0.7, 0.4, 0.3)), FIRE, 2.1, ((1.1, 1.5), (1.0, 1.2)), "somebody very clever did not come to work"); hd(b + UP * 296, 68, P(0.6, 0.5, -0.4), W.BLUE, LAMP, "somebody very clever did not come to work"); [disc(b + UP * (356 + 26 * m), UP, 88 - 16 * m, W.BLUE if m % 2 else FIRE, "somebody very clever did not come to work", 34, 24) for m in range(3)]
    k_ = P(330, -790, -500); man(w, k_, UP, W.unit(P(-0.5, 0.9, 0.2)), LAMP, 2.0, ((0.9, 0.5), (1.1, 2.3)), 0.4, part="the king said that will never cook"); hd(k_ + UP * 386, 70, P(-0.4, 0.8, -0.4), W.BLUE, POLE, "the king said that will never cook"); [disc(k_ + UP * (452 + 26 * m), UP, 96 - 18 * m, W.BLUE if m % 2 else LAMP, "the king said that will never cook", 36, 24) for m in range(3)]; fill(w, k_ + UP * 560 , P(0, 0, -1), UP, (30, 13, 90), FIRE, "the king said that will never cook", 446, 1130)
    pl = P(690, 330, 560)                                                     # and there was a lamp, it was up in the palace in a window
    for i in range(-3, 4):
        for j in range(-5, 4): p = pl + X * 78 * i + UP * 92 * j; win = abs(i) < 1.5 and -1 <= j <= 1; (fill(w, p, W.unit(P(-0.6, 0, -0.8)), UP, (72, 20, 86), W.BLUE if (i + j) % 3 == 0 else POLE, "there was a lamp up in the palace in a window", 446, 1130) if not win and 500 < np.linalg.norm(p) < 1100 else None)
    ball(pl - Z * 40 + UP * 10, 62, FIRE, "there was a lamp up in the palace in a window", 30, 15); [fill(w, pl - Z * 40 + UP * 10 + W.unit(P(math.cos(q), math.sin(q), 0)) * 104, -Z, P(math.cos(q), math.sin(q), 0), (15, 12, 48), W.BLUE, "there was a lamp up in the palace in a window", 446, 1130) for z_ in range(12) for q in [math.tau * z_ / 12]]
    mn = P(-690, -790, 330); man(w, mn, UP, W.unit(P(0.9, 0.3, 0.3)), POLE, 1.7, ((0.9, 1.0), (0.9, 1.0)), 0.1, part="there was a poor man and he stood in it all night"); hd(mn + UP * 330, 56, P(0.8, 0.4, 0.2), W.BLUE, POLE, "there was a poor man and he stood in it all night")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "somebody very clever did not come to work", "the king said that will never cook", "there was a lamp up in the palace in a window", "he was cooking his rice", "there was a fire on the ground and it was a little one")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pot": eye([0, -40, -2050], [0, 0, 0], 86),
    "king": eye([-260, -420, -1750], [20, -460, -200], 62),
    "down": eye([700, 1100, -1100], [0, 100, 0], 76),
}
PARTS = {"nucleus": "Lamp", "membrane": "Bulrushes", "cytoplasm": ("Ash", "even"), "sky": "Domes"}
FLORA = [
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wolf", "Charge", 2), ("Tarsier", "Mass", 4), ("MoonMoth", "Space", 4), ("Bathypterois", "Time", 4), ("Owl", "Space", 2))]
HIVES = []
