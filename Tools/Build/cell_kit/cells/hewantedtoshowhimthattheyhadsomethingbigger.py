"""It has come by sea and its hair is falling out.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hewantedtoshowhimthattheyhadsomethingbigger"
SEED = 3817
NAME = "He Said Theirs Were Small and He Sent Him One of Ours"
DESCRIPTION = "It is a moose and it is in somebody's hall in Paris. Thomas Jefferson had it sent. It was in 1787. And there was a very important Frenchman who had written thirty-six books about animals, and he had put that everything in America was smaller, because it was damp there. The bears were small, and the dogs did not bark, and so on. He had not been. And Jefferson was cross. He measured everybody's weasels. And he had dinner with the Frenchman, and he said that a reindeer could walk underneath one of our moose. And the Frenchman said show me. So he wrote to a general, and the general sent twenty men out in the snow, and they got one, and they had to cut a road to get it home, and it took fourteen days. And it had gone off a bit. And it had not got its horns, so they put in some other ones, and they said that he could fix those on. And it came up the stairs with its hair coming out. And the Frenchman was not very well. He said that he would put it in his next book, and then he died."
SUBJECT = "thomas jefferson's moose sent to the comte de buffon to disprove american degeneracy"
ORIGIN = {
    "maker": "a man who was cross, and twenty soldiers in the snow",
    "today": "they have put it on the stairs and it is looking down at him",
    "needs": "another set of horns, those are off something else",
}
MOOSE, HALL, FOLK = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # it had not got its horns so they put in some others, and the core is between them
    def hair(t, k): return W.BLUE if (k * 5 + int(t * 30)) % 8 == 0 else MOOSE
    hc = P(0, -540, -260)
    for e in (-1, 1):
        root = P(70 * e, -470, -180); tube(w, [root, P(230 * e, -470, -120), P(420 * e, -400, -60)], [44, 50, 62], MOOSE, "they had not got its horns so they put in some other ones", 9, 50, hair)
        # a palm, like a great hand, curved round the core
        for i in range(12):
            th = math.radians(-46 + 100 * i / 11)
            for j_ in range(7):
                ph = math.radians(-34 + 68 * j_ / 6); R = 600; o = P(e * math.cos(th) * math.cos(ph), math.sin(th), math.cos(th) * math.sin(ph)); 
                if abs(j_ - 3) > 3 - 2.2 * abs((i - 5.5) / 5.5) ** 2.2 + 0.4: continue
                fill(w, o * R, o, W.unit(UP - o * o[1]), (math.radians(100 / 11) * R * 0.92, 13, math.radians(68 / 6) * R * 0.92 * math.cos(th)), W.BLUE if (i * 3 + j_) % 9 == 0 else MOOSE, "they had not got its horns so they put in some other ones", 446, 1130)
        for i in range(8):
            th = math.radians(-28 + 86 * i / 7); fz = -1 if i % 2 else -0.55; ph = math.radians(-40 if i % 2 else 28); o = P(e * math.cos(th) * math.cos(ph), math.sin(th), math.cos(th) * math.sin(ph)); d = W.unit(o + UP * 0.45 + Z * (-0.5 if i % 2 else 0.4)); a0 = o * 610; ln = 190 + 60 * (i % 3); tube(w, [a0, a0 + d * ln * 0.5, a0 + W.unit(d + UP * 0.35) * ln], [36, 26, 9], MOOSE, "they had not got its horns so they put in some other ones", 7, 44, hair) if np.linalg.norm(a0 + W.unit(d + UP * 0.35) * ln) < 1060 else None
    # it has come up the stairs, and its hair is coming out
    tube(w, [P(0, -600, 40), P(0, -575, -160), P(0, -580, -330), P(0, -680, -450), P(0, -740, -520)], [140, 124, 110, 92, 98], MOOSE, "it came up the stairs with its hair coming out", 16, 54, hair, th=10); [ball(P(84 * e, -560, -372), P(18, 21, 16), FOLK, "it came up the stairs with its hair coming out", 14, 11) for e in (-1, 1)]; [ball(P(44 * e, -724, -614), P(17, 13, 10), FOLK, "it came up the stairs with its hair coming out", 12, 10) for e in (-1, 1)]; [tube(w, [P(120 * e, -470, -200), P(220 * e, -510, -250), P(290 * e, -560, -270)], [38, 44, 12], MOOSE, "it came up the stairs with its hair coming out", 8, 38, lambda t, k: W.BLUE if k in (1, 2) else MOOSE) for e in (-1, 1)]; tube(w, [P(0, -760, -420), P(0, -850, -410), P(0, -910, -390)], [34, 28, 9], MOOSE, "it came up the stairs with its hair coming out", 8, 36, hair)
    tube(w, [P(0, -640, 90), P(0, -590, 260), P(0, -540, 480), P(0, -500, 650)], [160, 200, 212, 130], MOOSE, "it came up the stairs with its hair coming out", 18, 74, hair, th=10); [tube(w, [P(118 * e, -620, z), P(126 * e, -770, z + 10), P(122 * e, -900, z)], [62, 40, 46], MOOSE, "it came up the stairs with its hair coming out", 9, 50, hair) for e in (-1, 1) for z in (170, 540)]
    for i in range(46): a = i * 2.39996; q = P(560 * math.cos(a) * ((i * 0.7549) % 1), -830 + 140 * ((i * 0.5698) % 1), -560 + 240 * math.sin(a) * ((i * 0.7549) % 1)); (fill(w, q, W.unit(P(math.sin(i), 1, 0.3)), W.unit(P(math.cos(3 * i), 0.4, math.sin(3 * i))), (13, 9, 52), MOOSE if i % 3 else W.BLUE, "it came up the stairs with its hair coming out", 446, 1130) if np.linalg.norm(q) < 1080 else None)
    # a very important Frenchman, and he had written thirty six books
    b = P(-440, -900, -420); g = W.unit(P(0.75, 0, -0.65)); s_ = np.cross(UP, g); man(w, b, UP, g, FOLK, 1.75, ((1.4, 2.7), (1.3, 2.6)), 0.4, part="he had put that everything in America was smaller"); h = b + UP * 343; hd(h, 54, g, W.BLUE, W.BLUE, "he had put that everything in America was smaller", True); [ball(h + s_ * 58 * e - UP * 8, P(21, 34, 26), W.BLUE, "he had put that everything in America was smaller", 16, 9) for e in (-1, 1)]
    for i in range(36): c = P(-790 + 92 * (i % 3), -800 + 25 * (i // 3), -170 + 6 * math.sin(3 * i)); t_ = W.unit(P(1, 0, 0.2 * math.sin(2 * i))); (fill(w, c, UP, t_, (112, 22, 78), W.BLUE if i % 5 == 0 else FOLK if i % 2 else HALL, "he had written thirty six books about animals", 446, 1130) if np.linalg.norm(c) < 1110 else None)
    # and Jefferson was cross, and he has got a weasel and he is measuring it
    b = P(470, -900, -420); g = W.unit(P(-0.7, 0, -0.7)); s_ = np.cross(UP, g); man(w, b, UP, g, HALL, 1.9, ((1.2, 1.7), (1.2, 1.7)), 0.3, part="he measured everybody's weasels"); h = b + UP * 372; hd(h, 57, g, W.BLUE, FOLK, "he measured everybody's weasels", True); q = b + g * 170 + UP * 240; tube(w, [q - s_ * 130, q - s_ * 60 + UP * 12, q + s_ * 40, q + s_ * 104 + UP * 16, q + s_ * 142 + UP * 10], [7, 23, 25, 21, 7], MOOSE, "he measured everybody's weasels", 8, 32, hair); [fill(w, q - UP * 38 + s_ * 34 * i, UP, s_, (31, 10, 34), W.BLUE if i % 2 else FOLK, "he measured everybody's weasels", 446, 1130) for i in range(-4, 5)]
    # his hall, in Paris, with a chandelier and a door that was not big enough
    for n in range(30):
        a = math.radians(-22 + 224 * n / 29); o = P(math.cos(a), 0, math.sin(a)); L = math.radians(224 / 29) * 900
        for m in range(12):
            q = o * 900 + UP * (-720 + 108 * m)
            if np.linalg.norm(q) > 1090 or np.linalg.norm(q) < 640 or (n % 5 == 2 and 2 < m < 9): continue
            fill(w, q, -o, UP, (100, 9, L * 0.9), W.BLUE if m in (2, 9) else FOLK if n % 5 in (1, 3) and 2 < m < 9 else HALL, "it was in his hall in Paris", 446, 1130)
    for r in range(6): R = 300 + 118 * r; k = round(math.tau * R / 118); [fill(w, P(math.cos(a) * R, -935, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (110, 10, math.tau * R / k * 0.92), W.BLUE if (n + r) % 2 == 0 else HALL if r % 2 else FOLK, "it was in his hall in Paris", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 935) < 1112]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it came up the stairs with its hair coming out", "he had put that everything in America was smaller", "he measured everybody's weasels", "they had not got its horns so they put in some other ones")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "nose": eye([-150, -450, -1750], [0, -680, -450], 48),
    "weasel": eye([550, -500, -1650], [420, -650, -450], 42),
    "horns": eye([600, 500, -1500], [0, -60, 0], 66),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Chandeliers", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("EagleRay", "Space", 2), ("WhaleShark", "Time", 2), ("Chelmon", "Mass", 4), ("Megaloceros", "Charge", 2), ("Porpita", "Charge", 4))]
HIVES = []
