"""He is trying to do his sums, and they know that he is.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewasonewithamonkeyandtheydiditonpurpose"
SEED = 3924
NAME = "He Hated the Organs so They All Came to His House"
DESCRIPTION = "It is a man at a window and there is a barrel organ outside. And there are five, no, there are ten. And he was making a machine that could do sums, and you have to have it quiet. And he said that a quarter of all of his work had been spoilt by them. And he wrote it all down, there were a hundred and sixty five of them in ninety days. And he had a law made. So then they all came. And there was a brass band for five hours, and there was a man who blew a whistle at him, only at him, every day, for half an hour. And people moved in next door just to annoy him, and they learnt the violin. And they put a dead cat on his step. And when he was very poorly, they came and they played."
SUBJECT = "Charles Babbage's war on street musicians, organ grinders, 1864 Street Music Act, 165 nuisances in ninety days, difference engine, monkey"
ORIGIN = {
    "maker": "a very cross man, he is at the window",
    "today": "shut the window, no, it does not help",
    "needs": "a biscuit, the monkey has had some of it",
}
ORGAN, MONKEY, HOUSE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # it is his house, and it is round, and all of them are outside of it, and the core is his machine that does sums
    for r in range(11):
        y = -500 + 92 * r; R = 545; k = 36
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; d = P(math.sin(a), 0, -math.cos(a)); q = d * R + UP * y; f_ = abs((a + math.pi) % math.tau - math.pi)
            if f_ < 0.62 and -250 < y < 300: continue
            fill(w, q, d, P(d[2], 0, -d[0]), (87, 9, math.tau * R / k * 0.92), W.BLUE if (2 * n + 5 * r) % 12 == 0 else ORGAN if (n % 6 in (2, 3) and r in (5, 6)) else HOUSE, "it is his house and he wants it quiet", 446, 1130)
    for (x, y, sx, sy) in [(e * 330, -200 + 88 * m, 26, 82) for e in (-1, 1) for m in range(6)] + [((i - 3) * 94, v, 88, 28) for i in range(7) for v in (-262, 306)]: fill(w, P(x, y, -math.sqrt(max(0, 575 ** 2 - x * x))), -Z, UP, (sx, 32, sy), W.BLUE if int(x) % 3 == 0 else ORGAN, "it is his window and it is open", 446, 1130)
    for r in range(6):
        ph = 0.95 + 0.115 * r; k = max(5, round(math.tau * 640 * math.cos(ph) / 96)); [fill(w, P(math.cos(a) * 1010 * math.cos(ph), 60 + 870 * math.sin(ph) ** 2 - 40, math.sin(a) * 1010 * math.cos(ph)), W.unit(P(math.cos(a), 1.0, math.sin(a))), P(-math.sin(a), 0, math.cos(a)), (112, 14, math.tau * 1010 * math.cos(ph) / k * 0.9), W.BLUE if (n + r) % 5 == 0 else ORGAN, "it is his house and he wants it quiet", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k]]
    # that is him, and he has got a list, and it is a hundred and sixty five
    c = P(-190, -250, -690); f = W.unit(P(0.2, 0, -1)); man(w, c, UP, f, ORGAN, 1.7, ((0.9, 2.9), (0.9, 1.4)), 0.1, part="he was trying to do his sums"); hd(c + UP * 333, 50, f, W.BLUE, HOUSE, "he was trying to do his sums", False)
    for m in range(9): fill(w, P(-40 + 12 * math.sin(m), -40 - 62 * m, -740 - 16 * math.sin(m * 0.9)), W.unit(P(0.1, 0.2 * math.cos(m * 0.9), -1)), UP, (104, 12, 57), W.BLUE if m % 2 else HOUSE, "he wrote it all down and it was a hundred and sixty five", 446, 1130)
    # and there are all of the organs, and they go right round, and that one has a monkey
    FY = -760
    for i in range(11):
        a = -0.36 + math.tau * i / 11; d = P(math.sin(a), 0, -math.cos(a)); s_ = P(-d[2], 0, d[0]); c = d * 800 + UP * (FY + 120); C = MONKEY if i % 2 else ORGAN; part = "there was one with a monkey" if i == 1 else "they all came to his house"
        [fill(w, c + n_ * o * h + (s_ if abs(np.dot(n_, d)) > 0.5 else d) * (p_ - 0.5) * 82 + UP * (v - 0.5) * 78, n_ * o, UP, (76, 13, 73), W.BLUE if (p_ + v) % 2 else C, part, 446, 1130) for (n_, h) in ((d, 88), (s_, 88)) for o in (-1, 1) for p_ in range(2) for v in range(2)]
        [fill(w, c + s_ * (p_ - 2) * 38 + UP * (130 + 13 * (2 - abs(p_ - 2)) * 2) , d, UP, (28, 28, 74 + 22 * (2 - abs(p_ - 2))), W.BLUE if p_ % 2 else HOUSE, part, 446, 1130) for p_ in range(5)]
        [fill(w, c + s_ * 128 + (d * math.cos(b) + UP * math.sin(b)) * 44, d * math.cos(b) + UP * math.sin(b), s_, (28, 13, 22), HOUSE if n % 2 else W.BLUE, part, 446, 1130) for n in range(8) for b in [math.tau * n / 8]]
        q = c + s_ * 215 - UP * 104; g = W.unit(-d - s_ * 0.6); D2 = ORGAN if i % 2 else MONKEY; man(w, q, UP, g, D2, 1.3, ((1.0, 1.3), (0.7, 2.2 if i % 3 else 0.6)), 0.1, part=part); hd(q + UP * 255, 39, g, W.BLUE, D2, part, i % 4 == 2)
    a = -0.36 + math.tau / 11; d = P(math.sin(a), 0, -math.cos(a)); c = d * 810 + UP * (FY + 330); g = W.unit(P(-0.3, 0, -1)); sit(w, c, g, MONKEY, 1.5, ((0.7, 2.7), (0.8, 2.0)), "there was one with a monkey"); hd(c + UP * 190, 54, g, W.BLUE, MONKEY, "there was one with a monkey", False); [ball(c + UP * 200 + P(-g[2], 0, g[0]) * e * 78, P(27, 30, 20), MONKEY, "there was one with a monkey", 20, 11) for e in (-1, 1)]; [fill(w, c + UP * (262 + 30 * m), UP, g, (62, 24, 62), W.BLUE if m else ORGAN, "there was one with a monkey", 446, 1130) for m in range(2)]; tube(w, [c - g * 60 + UP * 20, c - g * 130 + UP * 60, c - g * 140 + UP * 170, c - g * 90 + UP * 220], [22, 20, 19, 17], MONKEY, "there was one with a monkey", 5, 40, lambda t, k: W.BLUE if k % 3 == 0 else MONKEY)
    # those are the notes, and they are all of them going in at the window
    for i in range(15): t = i / 14; a = 1.0 - 0.5 * t + 0.4 * math.sin(i * 2.4); q = P(math.sin(a) * (960 - 260 * t), -330 + 520 * t + 70 * math.sin(i * 1.9), -math.cos(a) * (960 - 260 * t)); s = 34; (ball(q, P(s, s * 0.8, s), MONKEY if i % 2 else HOUSE, "and it all goes in at the window", 24, 12), rod(q + P(30, 16, 0), q + P(38, 146, 0), 16, MONKEY if i % 2 else HOUSE, "and it all goes in at the window", 42), fill(w, q + P(66, 130, 0), Z, W.unit(P(1, -0.6, 0)), (30, 15, 56), W.BLUE, "and it all goes in at the window", 446, 1130)) if np.linalg.norm(q) < 1010 else None
    for r in range(10): R = 60 + 92 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (86, 11, math.tau * R / k * 0.9), W.BLUE if (n + 2 * r) % 5 == 0 else MONKEY if (n // 2 + r) % 2 else ORGAN if r % 2 else HOUSE, "he had a law made and they still came", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY, math.sin(a) * R)] if np.linalg.norm(q) < 1112]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was one with a monkey", "he was trying to do his sums", "they all came to his house", "he wrote it all down and it was a hundred and sixty five", "and it all goes in at the window")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "house": eye([0, 200, -1950], [0, -40, 0], 66),
    "monkey": eye([500, -100, -1850], [180, -430, -760], 40),
    "street": eye([-1350, 250, -1350], [-300, -400, -200], 54),
}
PARTS = {"nucleus": "Gears", "membrane": "Festmasks", "cytoplasm": ("Note", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PassionFlower", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hornet", "Mass", 4), ("Centrocercus", "Space", 4), ("Cicada", "Charge", 3), ("WeaverBird", "Time", 4), ("Greyhound", "Space", 4))]
HIVES = []
