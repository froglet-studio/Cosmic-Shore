"""It is her son and he is a bit bigger than he was.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaidithadslippedhismind"
SEED = 3412
NAME = "His Mum Said That He Had Got His Uncle's Ears"
DESCRIPTION = "He was going to be very rich, and he was thin, and he had tattoos, and he spoke French. And he went off to sea and the ship was never seen again. And everybody said that was that. And his mum did not. She kept a light on in the hall. And she put it in the paper, all the way round the world, has anybody seen my boy. And there was a butcher in Australia, in a place called Wagga Wagga, and he owed some money. And he read it. And he wrote, and he said, dear mum. And he had got the spelling wrong. And she sent him the fare. And he came, and it was twelve years, and he weighed twenty four stone. And he did not have any tattoos. And he did not have any French. And she came in and he was lying on the bed with his face to the wall, with all of his clothes on. And she kissed him. And she said, he looks like his dad, and his ears are like his uncle's. And she gave him a thousand pounds a year. And then she died, and all of the others said, now hang on. And it went to court. And it was the longest one that there had ever been. It was a hundred and two days, and then they had another one, and that was longer. And there were plates with his face on, and there were songs. And half of the country put money in for him, because he was one of them, and they did not care who he was. And they gave him fourteen years. And when he died they put the other man's name on the box."
SUBJECT = "The Tichborne claimant: Arthur Orton, the butcher of Wagga Wagga, claims to be the lost baronet Sir Roger Tichborne, Lady Tichborne recognises him, the longest Victorian trial."
ORIGIN = {
    "maker": "his mum, and she would not hear a word against him",
    "today": "it is the hundred and second day",
    "needs": "to be asked something in French",
}
JUDGE, COAT, CHAIR = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    def cc(q, m, i):                                                          # he is a bit bigger than he was
        if q[2] < 0 and abs(q[0]) < 0.10: return W.BLUE
        return CHAIR if q[1] < -0.62 else W.BLUE if (i * 5 + m * 3) % 17 == 0 else COAT
    rows(P(0, -60, 20), (760, 640, 620), 82, 21, "he weighed twenty four stone", cc, lambda q: not (q[2] < 0 and math.hypot(q[0] / 0.66, (q[1] - 0.09) / 0.76) < 1) and q[1] < 0.9)
    for g in (-1, 1): [fill(w, P(g * (500 + 34 * math.sin(m * 0.7)) * math.cos((y - 20) / 900), y, -390 + 0.0006 * (y - 20) ** 2 * 0.5), W.unit(P(g * 0.4, 0, -1)), P(-g * 0.0009 * (y - 20), 1, 0), (110, 36, 74), W.BLUE if m % 4 == 0 else JUDGE if m > 9 else COAT, "with all of his clothes on", 446, 1130) for m, y in enumerate(range(-460, 520, 78)) if np.linalg.norm(P(g * 500, y, -390)) > 480]
    [ball(P(-330 - 130 * math.cos((y + 40) / 420), y, -455), 34, JUDGE, "with all of his clothes on", 20, 14) for y in range(-420, 330, 150)]
    for m in range(17): t = (m - 8) / 8; fill(w, P(t * 400, -430 - 110 * (1 - t * t), -470 - 40 * (1 - t * t)), P(0, 0.3, -1), P(1, -0.55 * -t, 0), (30, 22, 48), JUDGE if m % 2 else W.BLUE, "they were on a gold chain", 446, 1130)
    fc = P(0, 720, -110); rows(fc, (216, 200, 184), 48, 16, "he had got his uncle's ears", lambda q, m, i: COAT if q[1] > 0.62 or (q[2] > 0.1 and q[1] > 0) else W.BLUE if q[1] < -0.72 else JUDGE)
    for g in (-1, 1): er = fc + P(g * 226, 10, 0); disc(er, P(g * 0.45, 0, -1), 86, JUDGE, "he had got his uncle's ears", 32, 18, lambda t: W.BLUE if 0.4 < t < 0.7 else JUDGE); ball(fc + P(g * 72, 38, -170), 24, W.BLUE, "he had got his uncle's ears", 16, 12); ball(fc + P(g * 72, 36, -192), 11, CHAIR, "he had got his uncle's ears", 10, 10); [fill(w, fc + P(g * (46 + 24 * m), 84 + 8 * (m == 1), -168 + 8 * m), -Z, X, (18, 18, 23), COAT, "he had got his uncle's ears", 446, 1130) for m in range(3)]; [[fill(w, fc + P(g * (150 - 6 * q), -10 - 40 * q, -112 - 12 * q + 34 * z), P(g, 0, -0.6), UP, (32, 24, 38), COAT, "he had got his uncle's ears", 446, 1130) for z in (0, 1)] for q in range(3)]
    ball(fc + P(0, -14, -196), (38, 36, 30), JUDGE, "he had got his uncle's ears", 20, 13); [fill(w, fc + P((m - 2) * 26, -78 + 4 * abs(m - 2), -178), -Z, X, (18, 14, 25), CHAIR, "he had got his uncle's ears", 446, 1130) for m in range(5)]; [fill(w, P((m - 3) * 78, 520 - 12 * abs(m - 3), -250 + 10 * abs(m - 3)), P(0, 0.4, -1), X, (62, 24, 74), W.BLUE if m % 2 else COAT, "with all of his clothes on", 446, 1130) for m in range(7)]
    for g in (-1, 1): ar = [P(g * 700, 200, -80), P(g * 850, -40, -200), P(g * 760, -270, -400), P(g * 560, -380, -600)]; tube(w, ar, [148, 132, 108, 78], COAT, "he had not got any tattoos", 16, 54, lambda t, k: W.BLUE if k == 6 else JUDGE if t > 0.88 else COAT, 18); hh = ar[-1]; [tube(w, [hh + P((z - 1.5) * 34, 0, -20), hh + P((z - 1.5) * 40 - g * 30, -30, -84), hh + P((z - 1.5) * 40 - g * 40, -84, -92)], [22, 21, 16], JUDGE, "he had not got any tattoos", 7, 32) for z in range(4)]
    for g in (-1, 1): [fill(w, P(g * (770 + 0 * z), -420 - 66 * m, -300 + 100 * z), X * g, UP, (95, 26, 62), W.BLUE if m == 0 else CHAIR, "they had to find him a chair", 446, 1130) for m in range(5) for z in range(6) if np.linalg.norm(P(g * 770, -420 - 66 * m, -300 + 100 * z)) < 1090]
    for x in range(-8, 9): [fill(w, P(x * 88, -700, z * 90), UP, X, (85, 26, 85), W.BLUE if (x + z) % 5 == 0 else CHAIR, "they had to find him a chair", 446, 1130) for z in range(-4, 5) if np.linalg.norm(P(x * 88, -700, z * 90)) < 1080]
    mu = P(-470, -930, -480); f = W.unit(P(0.6, 0, -0.5)); tube(w, [mu, mu + UP * 90, mu + UP * 190, mu + UP * 270], [128, 92, 52, 44], CHAIR, "and his mum said that he looks like his dad", 14, 42, lambda t, k: W.BLUE if k in (0, 3) else CHAIR); hd = mu + UP * 326; ball(hd, 52, JUDGE, "and his mum said that he looks like his dad", 24, 13, lambda q: CHAIR if q[2] > 0 or q[1] > 0.4 else JUDGE); [fill(w, hd + P(math.cos(a) * 62, 30, math.sin(a) * 62), P(math.cos(a), 0.3, math.sin(a)), UP, (30, 12, 50), W.BLUE if z % 2 else CHAIR, "and his mum said that he looks like his dad", 446, 1130) for z, a in enumerate([math.tau * v / 13 for v in range(13)])]; cn = mu + P(90, 240, -80); rod(cn - UP * 60, cn + UP * 30, 24, W.BLUE, "she kept a light on in the hall", 30); [fill(w, cn + UP * (54 + 26 * m), Z, UP, (24 - 9 * m, 20 - 7 * m, 26), JUDGE, "she kept a light on in the hall", 446, 1130) for m in range(2)]
    for r in range(3):                                                        # and it was the longest one that there had ever been
        for n in range(8 - r):
            a = math.radians(300 + 17 * n + 6 * r) ; R = 830 + 60 * r; p = P(math.cos(a) * R, -900 + 130 * r, math.sin(a) * R); 
            if np.linalg.norm(p) > 1060: p = p * 1055 / np.linalg.norm(p)
            man(w, p, UP, W.unit(P(-p[0], 0, -p[2])), (JUDGE, CHAIR, COAT)[(n + r) % 3], 0.72, ((0.3, 0.2), (0.9, 1.6 if n % 3 == 0 else 0.3)), 0.0, hat=(COAT if n % 2 else None), part="half of the country put money in for him")
    jg = P(230, -930, -600); tube(w, [jg, jg + UP * 100, jg + UP * 200], [84, 66, 46], JUDGE, "and they gave him fourteen years", 12, 42, lambda t, k: W.BLUE if k == 0 else JUDGE); ball(jg + UP * 254, 48, JUDGE, "and they gave him fourteen years", 23, 12); [fill(w, jg + UP * (300 - 34 * m) + P(g * (30 + 12 * min(m, 2)), 0, -10), P(g * 0.6, 0.3, -1), UP, (34, 18, 32), W.BLUE, "and they gave him fourteen years", 446, 1130) for g in (-1, 1) for m in range(5)]
    for x in range(-12, 13): [fill(w, P(x * 86, -950, z * 86), UP, X, (81, 15, 81), W.BLUE if (x + z * 2) % 5 == 0 else JUDGE if (x + z) % 2 else COAT, "all of the others said now hang on", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 86, -950, z * 86)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had got his uncle's ears", "and his mum said that he looks like his dad", "she kept a light on in the hall", "and they gave him fourteen years", "they were on a gold chain", "half of the country put money in for him", "he had not got any tattoos")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-480, 760, -1400], [0, 380, 0], 72),
    "mum": eye([-260, -560, -1640], [-120, -680, 0], 60),
    "side": eye([1180, 80, -760], [0, 0, 0], 92),
}
PARTS = {"nucleus": "Luggage", "membrane": "Lampions", "cytoplasm": ("Specs", "streams"), "sky": "Library"}
FLORA = [
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
    {"species": "BubbleCoral", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Murex", "Space", 4), ("SeaDragon", "Charge", 4), ("Zalophus", "Mass", 2), ("Chiton", "Time", 4), ("Zanclus", "Space", 4))]
HIVES = []
