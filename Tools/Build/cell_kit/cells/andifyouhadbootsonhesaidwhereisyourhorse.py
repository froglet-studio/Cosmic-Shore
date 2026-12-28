"""It is a hat and it is white and it is so that you know who he is.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "andifyouhadbootsonhesaidwhereisyourhorse"
SEED = 3577
NAME = "He Was Not the King but You Had to Be Home by Eleven"
DESCRIPTION = "There was a town, and it had got hot water coming out of the ground, and people came to sit in it. And there was nowhere to sit down, and there were chickens in the road, and people had fights with swords. And he turned up, and he was only there for the cards. And somebody who was in charge had just been killed, and it was about a dance. And they said, would you like to do it. And he did not get any money. And he made a list and he put it up. And you could not wear a sword. And you could not wear boots to a dance. And there was a man who came in them, and he said, sir, you have forgotten your horse. And you could not wear an apron, and there was a duchess and she had got one on, and it was worth more than a house, and he took it off her and he threw it on a bench. And she said that she was sorry. And at eleven o'clock he put his hand up, and the band stopped, and it was the middle of a tune, and a princess said, just one more, and he said, no. And he had a white hat, because nobody would pinch a white one. And he had six grey horses, and they had French horns. And he did it for fifty years. And he had not got any money at the end, and they gave him ten pounds a month. And there is a statue, and it is next to the hot water."
SUBJECT = "Richard Beau Nash, Master of Ceremonies and uncrowned King of Bath from 1705 until 1761; the white beaver hat, the rules of the Assembly, the Duchess of Queensberry's apron, Princess Amelia refused another dance after eleven, the Pump Room."
ORIGIN = {
    "maker": "a town with chickens in the road",
    "today": "it is four minutes to eleven",
    "needs": "a pair of shoes",
}
HAT, SPA, BOOT = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for e in (-1, 1):                                                         # and there was a man who came in boots
        fx, fz = 690 * e, -60
        for r in range(12):
            y = -500 + 88 * r; R = 128 + 34 * math.sin(r * 0.42) + (22 if r > 8 else 0); n = 11
            for z in range(n): q = math.tau * (z + 0.5 * (r % 2)) / n; p = P(fx + math.cos(q) * R, y, fz + math.sin(q) * R * 1.12); (fill(w, p, P(math.cos(q), 0, math.sin(q)), UP, (R * 0.50, 17, 82), W.BLUE if r in (9, 10) and z % 2 or r == 0 and z % 3 == 0 else HAT if r > 8 else BOOT, "there was a man who came in boots", 446, 1130) if 485 < np.linalg.norm(p) < 1108 else None)
        for m in range(6):
            for v in (-1, 0, 1): p = P(fx - e * (120 + 66 * m), -540 + 74 * (abs(v) < 1) * (1 - 0.13 * m), fz + v * 82 * (1 - 0.07 * m)); (fill(w, p, P(0, 1, v * 0.8), X, (86, 44, 64), W.BLUE if m == 5 else BOOT, "there was a man who came in boots", 446, 1130) if np.linalg.norm(p) < 1105 else None)
            [fill(w, P(fx + e * (110 - 100 * m), -626 - (26 if m == 0 else 0), fz + 76 * v), UP, X, (72, 76 if m == 0 else 24, 92), W.BLUE if m == 0 and v == 0 else HAT, "there was a man who came in boots", 446, 1130) for v in (-1, 0, 1) if np.linalg.norm(P(fx + e * (110 - 100 * m), -626, fz + 76 * v)) < 1100]
        sp = P(fx, -470, fz + 170); [fill(w, sp + P(0, math.cos(q) * 62, 60 + math.sin(q) * 62), X, P(0, math.cos(q), math.sin(q)), (20, 13, 52), W.BLUE if z % 2 else HAT, "he said sir you have forgotten your horse", 446, 1130) for z in range(9) for q in [math.tau * z / 9]]
        for m in range(3): [fill(w, P(fx + g * 150, 330 + 0 * m - 62 * m, fz), P(g, 0, 0), UP, (50, 11, 58), HAT if m % 2 else W.BLUE, "there was a man who came in boots", 446, 1130) for g in (-1, 1)]
    hc = P(0, 520, -10)                                                       # and he had a white hat, because nobody would pinch a white one: the core is his face
    for h in range(4):
        R = 400 + 62 * h; k = round(math.tau * R / 92)
        for j in range(k): a = math.tau * j / k; ld = 1 + 0.0 * h; y = hc[1] + 118 * (h / 3) ** 1.6 * (0.55 + 0.45 * math.cos(3 * a + math.pi / 2) ** 2) * 1.5; p = P(math.cos(a) * R, y, math.sin(a) * R * 0.86); (fill(w, p, P(-math.cos(a) * 0.5 * h / 3, 1, -math.sin(a) * 0.5 * h / 3), P(-math.sin(a), 0, math.cos(a)), (60, 18, 86), HAT if h == 3 else W.BLUE if (j + h) % 3 else HAT, "he had a white hat", 446, 1130) if 485 < np.linalg.norm(p) < 1108 else None)
    for r in range(4):
        R = 330 - 26 * r ** 1.5; k = round(math.tau * R / 84); [fill(w, P(math.cos(a) * R, 590 + 88 * r, math.sin(a) * R * 0.86), P(math.cos(a), 0.12 * r, math.sin(a)), UP, (78, 18, 84), HAT if r == 0 else W.BLUE if (j + r) % 4 else SPA, "he had a white hat", 446, 1130) for j in range(k) for a in [math.tau * j / k]]
    disc(P(0, 920, 0), UP, 250, W.BLUE, "he had a white hat", 78, 16, lambda t: W.BLUE if t < 0.9 else HAT)
    for n in range(9):                                                        # the hot water, and it was next to the hot water
        a = math.radians(14 + 152 * n / 8); c = P(math.cos(a) * 900, -650, math.sin(a) * 900 - 40)
        tube(w, [c, c + UP * 420], [46, 40], SPA, "it had got hot water coming out of the ground", 9, 60, lambda t, k: W.BLUE if t < 0.12 or t > 0.86 or k % 3 == 0 else SPA) if np.linalg.norm(c + UP * 0) < 1090 else None
        for m in range(3): q = P(math.cos(a) * 890, -200 + 40 * m, math.sin(a) * 890 - 40); fill(w, q, P(math.cos(a), 0, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (36, 60 - 12 * m, 300), W.BLUE if m == 1 else SPA, "it had got hot water coming out of the ground", 446, 1130) if np.linalg.norm(q) < 1105 else None
    for i in range(-6, 7):
        for r in range(8): x = i * 92; z = -560 + 128 * r; p = P(x, -690 + 22 * math.sin(i + r * 1.4), z); (fill(w, p, P(-0.2 * math.cos(i + r * 1.4), 1, 0), X, (108, 12, 86), W.BLUE if math.sin(i + r * 1.4) > 0.7 else SPA, "people came to sit in it", 446, 1130) if 485 < np.linalg.norm(p) < 1105 else None)
    for n, (x, z, dd) in enumerate(((-260, -520, BOOT), (40, -590, HAT), (300, -500, BOOT))): c = P(x, -650, z); ball(c, (92, 60, 74), dd, "people came to sit in it", 32, 13, lambda q: W.BLUE if q[1] > 0.7 else dd); hd(c + UP * 118, 58, P(0.2 * (n - 1), 0.1, -1), dd, W.BLUE, "people came to sit in it"); [fill(w, c + P(0, 178 + 14 * v, 0), UP, X, (110 - 36 * v, 14, 110 - 36 * v), W.BLUE if v else (HAT, SPA, HAT)[n], "people came to sit in it", 446, 1130) for v in (0, 1)]
    ls = P(0, -330, -640); [fill(w, ls + P(58 * i, -44 * m, 0), P(0, 0.1, -1), UP, (54, 14, 41), SPA if (m % 2 and abs(i) < 2 and (i + m) % 3) else W.BLUE, "he made a list and he put it up", 446, 1130) for i in (-1, 0, 1) for m in range(7)]; rod(ls + P(0, 40, 20), ls + P(0, -470, 20), 24, HAT, "he made a list and he put it up", 52)
    ap = P(-470, -560, -620); [fill(w, ap + P(48 * i, -46 * m, -14 * math.sin(m)), P(0.1 * i, 0.2, -1), UP, (44, 12, 43), SPA if m == 5 or m == 0 else W.BLUE, "it was worth more than a house", 446, 1130) for i in range(-2, 3) for m in range(6) if abs(i) <= 1 + m * 0.4]; [fill(w, P(-470 + 66 * i, -850, -560 + 58 * j), UP, X, (58, 24, 62), HAT if (i + j) % 2 else W.BLUE, "it was worth more than a house", 446, 1130) for i in range(-2, 3) for j in (0, 1) if np.linalg.norm(P(-470 + 66 * i, -850, -560 + 58 * j)) < 1105]
    ck = P(480, -640, -590); disc(ck, P(0.15, 0.1, -1), 118, W.BLUE, "everybody had to be home by eleven", 38, 16, lambda t: HAT if t > 0.8 else W.BLUE); [rod(ck + P(0, 0, -24), ck + q, 16, BOOT, "everybody had to be home by eleven", 34) for q in (P(-20, 88, -20), P(-34, 50, -20))]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "everybody had to be home by eleven", "he made a list and he put it up", "it was worth more than a house", "he said sir you have forgotten your horse", "people came to sit in it", "there was a man who came in boots", "he had a white hat")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "boots": eye([0, 100, -2050], [0, 0, 0], 80),
    "hat": eye([-480, 640, -1450], [0, 260, 0], 72),
    "bath": eye([120, -260, -1600], [0, -260, -40], 70),
}
PARTS = {"nucleus": "Teacups", "membrane": "Arches", "cytoplasm": ("Bubbles", "even"), "sky": "Domes"}
FLORA = [
    {"species": "PassionFlower", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "DragonTree", "element": "Time", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Sloth", "Mass", 2), ("Macaw", "Time", 3), ("Geococcyx", "Space", 4), ("PeacockSpider", "Charge", 4), ("Orycteropus", "Space", 4))]
HIVES = []
