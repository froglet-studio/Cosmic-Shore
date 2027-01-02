"""It is a biscuit and the lumps did not go away.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shehadrunoutoftheothersortandshehadgotanicepick"
SEED = 3698
NAME = "She Thought It Would All Melt and She Shut the Oven Door"
DESCRIPTION = "There was an inn, and it was half way, and you stopped there to change the horses. And she did the cooking, and people came from a very long way for the pudding. And she was doing some biscuits. And she had not got the right chocolate, she had only got a big bar that somebody had given her. And she got an ice pick, and she stabbed it, and it went all over the table in bits. And she thought, it will melt, and it will go brown all the way through. And she put it in, and she shut the door. And there was a clock. And there was a smell, and it went out of the kitchen, and it went along the passage, and all the doors opened, one after another. And she got them out. And they had not melted. They had only sat there. They had gone a bit soft in themselves, but they were still where she had put them. And she looked at them. And there was a lorry driver, and he said, I will have that one. And he shut his eyes. And some people say that she knew exactly what she was doing, and that she had been to college for it. And she had. And the chocolate people came, and they asked if they could write it on the packet. And she said yes, and it was one dollar, and as much chocolate as she could eat until she died. And you have to have it when it is still bendy."
SUBJECT = "Ruth Wakefield of the Toll House Inn, Whitman, Massachusetts, and the first chocolate chip cookies in 1938, an ice pick, a chopped bar and a lifetime supply of chocolate."
ORIGIN = {
    "maker": "a big bar that somebody had given her",
    "today": "you have just broken it in half",
    "needs": "another one",
}
LUMPS, INN, BISCUIT = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # it was still bendy: you have broken it in half, and the core is where it broke, and the lumps have gone into strings
    for e in (-1, 1):
        cc = P(250 * e, 30, 0); tl = 0.16 * e; ex = P(math.cos(tl), math.sin(tl), 0); ey = P(-math.sin(tl), math.cos(tl), 0)
        for fz in (-1, 1):
            for i in range(9):
                for j in range(-8, 9):
                    a, b = 40 + 88 * i, 88 * j; rr = math.hypot(a, b)
                    if rr > 740 or a < 60 + 34 * math.sin(j * 1.9 + e): continue
                    if e > 0 and math.hypot(a - 560, b - 520) < 250: continue
                    z = fz * (150 - 0.00012 * rr * rr) - 60; p = cc + (ex * a * e) + ey * b + Z * (z + 14 * math.sin(i * 2.1 + j * 1.3)); lump = (i * 5 + j * 7) % 11 in (0, 4) and rr < 650
                    if not 500 < np.linalg.norm(p) < 1090: continue
                    fill(w, p, W.unit(P(0, 0, fz) + ex * e * a * 0.0003 + ey * b * 0.0003), ey, (83, 14, 83), W.BLUE if (i + 2 * j) % 9 == 0 else BISCUIT, "you have to have it when it is still bendy", 446, 1130)
                    if lump and 540 < np.linalg.norm(p) < 1030: ball(p + Z * fz * 34, 44, LUMPS, "they were still where she had put them", 27, 15)
        for n in range(26): q = -math.pi / 2 + math.pi * (n + 0.5) / 26; a, b = 772 * math.cos(q), 772 * math.sin(q); p = cc + ex * a * e + ey * b - Z * 60; (fill(w, p + Z * 62 * s_, W.unit(ex * math.cos(q) * e + ey * math.sin(q)), Z, (math.pi * 772 / 26 * 0.92, 16, 116), W.BLUE if n % 6 == 0 else BISCUIT if (n + s_) % 3 else LUMPS, "you have to have it when it is still bendy", 446, 1130) if np.linalg.norm(p) < 1085 and not (e > 0 and math.hypot(a - 560, b - 520) < 270) else None) if False else [(fill(w, p + Z * 62 * s_, W.unit(ex * math.cos(q) * e + ey * math.sin(q)), Z, (math.pi * 772 / 26 * 0.92, 16, 116), W.BLUE if n % 6 == 0 else BISCUIT if (n + s_) % 3 else LUMPS, "you have to have it when it is still bendy", 446, 1130) if np.linalg.norm(p) < 1085 and not (e > 0 and math.hypot(a - 560, b - 520) < 270) else None) for s_ in (-1, 1)]
    for n in range(11):
        y = -640 + 128 * n; z0 = (-60 if abs(y) > 520 else -math.sqrt(max(0, 545 ** 2 - y * y)) if n % 2 else math.sqrt(max(0, 545 ** 2 - y * y))); sg = 70 + 40 * (n % 3); pts = [P(-300, y + 30, z0 * 0.8 - 20), P(-130, y - sg * 0.7, z0), P(20, y - sg, z0), P(150, y - sg * 0.6, z0), P(300, y + 40, z0 * 0.8 - 20)]
        if 330 < abs(y) or n % 2 == 0: tube(w, pts, [30, 17, 11, 17, 30], LUMPS, "they had gone a bit soft in themselves", 6, 48, lambda t, k: W.BLUE if k % 5 == 0 else LUMPS)
    # there was an inn, and it was half way; and she got an ice pick, and it went all over the table in bits
    for i in range(-6, 7): [(fill(w, P(94 * i, -850, -560 + 94 * v), UP, X, (90, 15, 90), W.BLUE if (i + v) % 5 == 0 else INN, "it went all over the table in bits", 446, 1130) if np.linalg.norm(P(94 * i, -850, -560 + 94 * v)) < 1096 else None) for v in (-1, 0, 1, 2)]
    for n in range(18): fill(w, P(-330 + 660 * ((n * 0.618) % 1), -816, -610 + 190 * ((n * 0.7549) % 1)), W.unit(P(math.sin(n), 2, math.cos(n))), P(math.cos(n * 2), 0, math.sin(n * 2)), (44, 26, 40), LUMPS if n % 4 else W.BLUE, "it went all over the table in bits", 446, 1130)
    b = P(-330, -830, -430); f = W.unit(P(0.7, 0, -0.6)); [fill(w, b + UP * (24 + 48 * m) + P(math.cos(q), 0, math.sin(q)) * (110 - 13 * m), W.unit(P(math.cos(q), 0.3, math.sin(q))), UP, (math.tau * (110 - 13 * m) / 10 * 0.92, 13, 46), W.BLUE if P(math.cos(q), 0, math.sin(q)) @ f > 0.6 else INN, "she got an ice pick and she stabbed it", 446, 1130) for m in range(6) for q in [math.tau * z_ / 10 for z_ in range(10)]]; h = b + UP * 352; hd(h, 54, f, W.BLUE, LUMPS, "she got an ice pick and she stabbed it"); hn = b + UP * 440 + f * 130 + X * 0; tube(w, [b + UP * 290 + f * 40, b + UP * 370 + f * 110, hn], [25, 23, 20], INN, "she got an ice pick and she stabbed it", 7, 36); rod(hn, hn - UP * 230 + f * 20, 17, W.BLUE, "she got an ice pick and she stabbed it", 52, 0)
    b = P(350, -830, -440); f = W.unit(P(-0.7, 0, -0.6)); man(w, b, UP, f, LUMPS, 1.8, ((2.0, 2.3), (0.8, 0.9)), 0.1, part="there was a lorry driver and he said i will have that one"); hd(b + UP * 352, 58, W.unit(f + UP * 0.2), W.BLUE, INN, "there was a lorry driver and he said i will have that one"); disc(b + UP * 330 + f * 150, W.unit(f + UP * 0.6), 52, BISCUIT, "there was a lorry driver and he said i will have that one", 28, 14)
    for e in (-1, 1):                                            # the inn itself, with a lamp in each window and a smell coming out of it
        c = P(850 * e, -330, 120); f = W.unit(P(-0.8 * e, 0, -0.6)); al = np.cross(UP, f); [(fill(w, c + al * 80 * i + UP * 82 * j, f, UP, (76, 17, 78), W.BLUE if i in (-1, 1) and j in (-1, 1) else INN, "there was an inn and it was half way", 446, 1130) if 505 < np.linalg.norm(c + al * 80 * i + UP * 82 * j) < 1090 else None) for i in range(-2, 3) for j in range(-3, 3)]; [(fill(w, c + UP * (226 + 46 * m) + al * s_ * (180 - 74 * m), W.unit(UP * 0.8 + al * s_ * 0.6), f, (92, 16, 110), LUMPS, "there was an inn and it was half way", 446, 1130) if np.linalg.norm(c + UP * (226 + 46 * m) + al * s_ * (180 - 74 * m)) < 1090 else None) for m in range(3) for s_ in (-1, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it went all over the table in bits", "she got an ice pick and she stabbed it", "there was a lorry driver and he said i will have that one", "they were still where she had put them", "they had gone a bit soft in themselves")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "biscuit": eye([0, 60, -2050], [0, 0, 0], 86),
    "table": eye([20, -300, -1750], [10, -560, -300], 60),
    "side": eye([1150, 640, -1150], [0, 0, 0], 78),
}
PARTS = {"nucleus": "Candles", "membrane": "Gaslights", "cytoplasm": ("Grain", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Musca", "Space", 4), ("Babirusa", "Time", 4), ("Cockroach", "Time", 4), ("Mouse", "Mass", 4), ("Koala", "Space", 2))]
HIVES = []
