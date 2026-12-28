"""It is a very nice frock and he keeps treading on it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadtobetoldnottoliftitupsohigh"
SEED = 3872
NAME = "He Was a Very Tall Maid and He Kept Treading on It"
DESCRIPTION = "It is a prince and he has got a frock on with little flowers. And there were soldiers looking for him everywhere, and there was thirty thousand pounds if you found him. And Flora said that he could be her maid. And he was called Betty Burke. And he was from Ireland and she was good at spinning. And he was ever so tall. And he had a bonnet on, with a big hood, so you could not see his chin. And he wanted to have a pistol under it, and she said no, what if they look, and he said if they look there they will find out anyway. And they went over the sea in a little boat. And there was a stream, and he pulled his skirt right up, and they said do not do that. And the next stream he let it all go in the water."
SUBJECT = "Bonnie Prince Charlie disguised as Betty Burke the Irish spinning maid with Flora MacDonald, over the sea to Skye 1746, calico gown with lilac sprigs, hood and petticoat"
ORIGIN = {
    "maker": "Flora, who said that he could be her maid",
    "today": "do not pull it up like that, somebody will see",
    "needs": "his feet, they are ever so big",
}
FROCK, SEA, SOLDIERS = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # it is a hood, and there is a prince in it, and he has not had a shave
    for r in range(8):
        for i in range(27):
            b = math.radians(-52 + 284 * i / 26); R = 470 + 34 * r - 5 * r * r * 0.5; z = 250 - 92 * r; fr = 1 + (0.05 * math.sin(9 * b) if r > 6 else 0); q = P(math.cos(b) * R * fr, math.sin(b) * R * fr * 1.06 + 20, z)
            if 462 < np.linalg.norm(q) < 1090: fill(w, q, W.unit(P(math.cos(b), math.sin(b), -0.25)), Z, (math.radians(284 / 26) * R * 0.92, 9, 84), W.BLUE if r == 6 or (r == 3 and i % 3 == 0) else SOLDIERS if r % 3 == 1 else FROCK, "it was a very big hood", 446, 1130)
    for i in range(44): b = math.radians(-52 + 284 * i / 43); q = P(math.cos(b) * 640, math.sin(b) * 668 + 20, -470 + 26 * (i % 2)); fill(w, q, W.unit(P(math.cos(b), math.sin(b), -1)), P(-math.sin(b), math.cos(b), 0), (78, 9, 62), W.BLUE if i % 2 else SOLDIERS, "it was a very big hood", 446, 1130)
    for e in (-1, 1): c = P(e * 150, 110, -500); [fill(w, c + P(math.cos(b) * 60, math.sin(b) * 40, 0), -Z, W.unit(P(-math.sin(b) * 60, math.cos(b) * 40, 0)), (17, 15, 32), SOLDIERS, "it was a prince really", 446, 1130) for b in [math.tau * n / 11 for n in range(11)]]; ball(c - Z * 8, P(23, 23, 14), SEA, "it was a prince really", 16, 11); [fill(w, c + P((j_ - 2) * 34, 84 + 8 * (1 if j_ in (1, 2, 3) else 0), 6), -Z, X, (17, 13, 31), SOLDIERS, "it was a prince really", 446, 1130) for j_ in range(5)]
    for i in range(46): a = i * W.GOLDEN; u = math.sqrt((i + 0.5) / 46); x = 250 * u * math.cos(a); y = -265 + 90 * u * math.sin(a); z = -math.sqrt(max(1, 505 ** 2 - x * x - y * y)); (fill(w, P(x, y, z), W.unit(P(x, y, z)), W.unit(P(0.2 * math.sin(i), 1, 0)), (13, 13, 27), SOLDIERS, "he had not had a shave", 446, 1130) if abs(x) > 74 or y < -262 else None)
    for i in range(7): fill(w, P(-66 + 22 * i, -190 + 3.2 * abs(i - 3) ** 1.5, -476), -Z, X, (19, 14, 20), FROCK, "he had not had a shave", 446, 1130)
    for i in range(6): fill(w, P(-12 * (i % 2), 40 - 30 * i, -508 - 6 * i), W.unit(P(-0.6, 0, -1)), UP, (28, 13, 28), W.BLUE if i < 5 else FROCK, "it was a prince really", 446, 1130)
    for e in (-1, 1): tube(w, [P(e * 60, -470, -440), P(e * 200, -500, -500), P(e * 260, -430, -500), P(e * 170, -400, -480), P(e * 60, -465, -450)], [26, 38, 40, 34, 20], FROCK, "it was tied up with a bow", 7, 44, lambda t, k: W.BLUE if k % 3 == 0 else FROCK)
    # it is a very nice frock with little flowers, and he keeps treading on it
    for r in range(8):
        y = -500 - 46 * r; R = 250 + 48 * r; k = max(16, round(math.tau * R / 72))
        for n in range(k): a = math.tau * (n + 0.5 * (r % 2)) / k; ff = 1 + 0.06 * math.cos(9 * a) * r / 7; lift = 150 * math.exp(-((a - math.radians(262)) / 0.34) ** 2) * (r / 7.0) ** 2; q = P(math.cos(a) * R * ff, y + lift, math.sin(a) * R * ff * 0.86 + 20); (fill(w, q, W.unit(P(math.cos(a), 0.75, math.sin(a))), W.unit(P(-math.cos(a) * 0.75, 1, -math.sin(a) * 0.75)), (math.tau * R / k * 0.9, 9, 58), W.BLUE if r == 7 else SEA if (n * 2 + r * 3) % 7 == 0 else FROCK, "it was a very nice frock", 446, 1130) if 462 < np.linalg.norm(q) < 1090 else None)
    for e in (-1, 1): c = P(-60 + 84 * e, -826, -590); tube(w, [c + P(0, 30, 90), c + P(0, 8, 0), c + P(14 * e, 0, -90), c + P(20 * e, 12, -150)], [42, 46, 44, 26], SOLDIERS, "his feet were ever so big", 9, 40, lambda t, k: W.BLUE if 0.35 < t < 0.5 else SOLDIERS)
    # there were soldiers looking everywhere
    FY = -872
    for r in range(4): R = 380 + 92 * r; k = round(math.tau * R / 100); [fill(w, q, W.unit(UP + 0.12 * math.sin(5 * a + r) * P(1, 0, 0)), P(-math.sin(a), 0, math.cos(a)), (86, 10, math.tau * R / k * 0.9), W.BLUE if (n + 3 * r) % 7 == 0 else SEA, "they went over the sea in a little boat", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] for q in [P(math.cos(a) * R, FY, math.sin(a) * R)] if np.linalg.norm(q) < 1118]
    for i in range(8):
        a = math.radians((196, 212, 228, 310, 326, 342, 20, 160)[i]); R = 610; c = P(math.cos(a) * R, FY + 8, math.sin(a) * R); f = W.unit(P(-math.sin(a), 0, math.cos(a)) * (1 if i % 2 else -1) + P(0, 0, -0.4)); k = 1.0; man(w, c, UP, f, SOLDIERS, k, ((0.9, 0.5), (0.8, 0.7)), 0.45, part="there were soldiers everywhere"); hd(c + UP * 196, 29, f, W.BLUE, SOLDIERS, "there were soldiers everywhere", False); [fill(w, c + UP * (226 + 13 * m) + W.unit(np.cross(UP, f)) * 26 * (j_ - 1) * (1 if m == 0 else 0.4), UP, f, (24, 12, 66 if m == 0 else 34), W.BLUE if m == 0 else SOLDIERS, "there were soldiers everywhere", 446, 1130) for m in range(2) for j_ in range(3)]; rod(c + f * 40 + UP * 60, c + f * 44 + UP * 262, 12, SEA, "there were soldiers everywhere", 50)
    c = P(560, FY + 70, 330); [fill(w, c + X * (i - 3) * 62 + UP * (32 * m + 3.0 * (i - 3) ** 2) - Z * s_ * (72 - 5 * (i - 3) ** 2), W.unit(P(0, -0.3, -s_)), X, (30, 11, 59), W.BLUE if m and i % 2 else SEA, "they went over the sea in a little boat", 446, 1130) for i in range(7) for m in range(2) for s_ in (-1, 1) if np.linalg.norm(c + X * (i - 3) * 62) < 1080]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his feet were ever so big", "he had not had a shave", "it was a prince really", "there were soldiers everywhere", "it was tied up with a bow")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([0, 100, -1950], [0, -20, 0], 66),
    "feet": eye([250, -450, -1700], [-40, -740, -450], 44),
    "side": eye([-1350, 300, -1000], [0, -60, -100], 58),
}
PARTS = {"nucleus": "Druse", "membrane": "Knotwork", "cytoplasm": ("Feather", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.28},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Amblyrhynchus", "Charge", 4), ("Backswimmer", "Time", 3), ("Porpita", "Space", 4), ("Matamata", "Mass", 4), ("Shoebill", "Charge", 4))]
HIVES = []
