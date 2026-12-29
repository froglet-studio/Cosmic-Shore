"""It is a wheel and she is going to be really cross.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhadnotreadthewillproperly"
SEED = 3430
NAME = "She Had Got Both of Her Girls on the Back"
DESCRIPTION = "Her husband had been a king, and he was careful, and when he died he left half of it to the emperor and half of it to his girls. And he thought, that will keep everybody happy. And the men came from the emperor and they counted it, and they took all of it. They took the chairs. And she said, excuse me. And they hit her. And they hurt the girls. So she got her chariot out. And she was very tall, and she had a great lot of red hair and it came down to her knees, and she had a gold thing round her neck as thick as a rope. And she put the girls on the back. And she went round everybody, in the cart, and she stopped at every lot and she said it again, look at these two. And they all came. They brought their wives, and they brought the dinner. And she let a hare go out of the front of her dress, to see which way it went. And it went the right way. And they burnt down three towns, and one of them was London. You can dig down and there is a red line. And people say that there were knives on the wheels, and there were not, somebody put them on the statue. And they say that she is under platform ten."
SUBJECT = "Boudica, queen of the Iceni, revolt against the Romans in AD 60: her chariot with her two daughters, the torc, the red hair, the hare let loose, Camulodunum, Londinium and Verulamium burnt, Thornycroft's statue with scythed wheels, King's Cross."
ORIGIN = {
    "maker": "her husband, and he had been careful",
    "today": "she has stopped at every lot and said it again",
    "needs": "platform ten",
}
CART, HORSE, HAIR = W.TEAMS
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
    for zc, th in ((-250, 0), (330, 0.1)):                                     # it is a wheel
        for r, (R, wd) in enumerate(((505, 60), (572, 66))):
            k = round(math.tau * R / 74); [fill(w, P(math.cos(a) * R, math.sin(a) * R, zc + 32 * z), P(math.cos(a), math.sin(a), 0) if r else Z * z, P(-math.sin(a), math.cos(a), 0), ((60, 34, 71) if r else (wd, 24, 71)), W.BLUE if (r == 0 and i % 10 == 0) or (r == 1 and i % 5 == 0) else HAIR if r else CART, "it is a wheel", 446, 1130) for i, a in enumerate([math.tau * v / k + th for v in range(k)]) for z in (-1, 1)]
        for n in range(12):
            a = math.tau * n / 12 + 0.13; e = P(math.cos(a), math.sin(a), 0); [fill(w, e * R + Z * zc, Z, e, (38 - 6 * abs(math.sin(j * 1.57)), 34, 44), W.BLUE if j == 0 else HAIR if n % 3 == 0 else CART, "it is a wheel", 446, 1130) for j, R in enumerate((400, 444)) if np.linalg.norm(e * R + Z * zc) > 452]
    for x in range(-7, 8): [fill(w, P(x * 76 - 40, 650, z * 76 - 0), UP, X, (73, 26, 73), W.BLUE if (x + z) % 6 == 0 else CART, "she put the girls on the back", 446, 1130) for z in range(-4, 5)]; [[fill(w, P(x * 76 - 40, 700 + 72 * h, z * 340), P(0, 0, z), UP, (73, 22, 69), W.BLUE if h == 1 and x % 2 else HAIR if (x + h) % 4 == 0 else CART, "she put the girls on the back", 446, 1130) for h in range(2 if x > -5 else 1)] for z in (-1, 1) if x < 3]
    qn = P(190, 660, -60); man(w, qn, UP, W.unit(P(0.8, 0, -0.5)), CART, 1.95, ((1.4, 2.2), (0.9, 0.9)), 0.3, hat=None, part="she was very tall"); hq = qn + UP * 182 * 1.95; [fill(w, hq + P(math.cos(a) * 46, -56, math.sin(a) * 46), UP, P(-math.sin(a), 0, math.cos(a)), (22, 20, 28), W.BLUE if z % 2 else HAIR, "as thick as a rope", 446, 1130) for z, a in enumerate([math.tau * v / 10 for v in range(10)])]; rod(qn + P(150, 190, -90), qn + P(210, 420, -110), 14, HORSE, "she was very tall", 44)
    for s_ in range(11):                                                      # she had a great lot of red hair
        b = hq + P(-20, 30 - 7 * s_, -40 + 9 * s_); pts = [b, b + P(-150, 20 - 14 * s_, 10 * (s_ - 5)), b + P(-330, -30 - 26 * s_ + 40 * math.sin(s_), 24 * (s_ - 5)), b + P(-500, -80 - 40 * s_ - 30 * math.sin(s_ * 1.4), 40 * (s_ - 5)), b + P(-660, -190 - 46 * s_, 50 * (s_ - 5))]; tube(w, pts, [30, 34, 34, 27, 9], HAIR, "it came down to her knees", 7, 48, lambda t, k, s_=s_: W.BLUE if (k + s_ * 2) % 7 == 0 else HAIR)
    for n, x in enumerate((-60, -250)): g_ = P(x, 664, -170 + 40 * n); man(w, g_, UP, W.unit(P(0.6, 0, -0.8)), (HORSE, CART)[n], 1.15, ((0.8, 0.8), (0.4, 0.2)), 0.0, hat=None, part="both of her girls"); hh = g_ + UP * 190 * 1.15; [tube(w, [hh + P(-20, 10, 20 * (z - 1)), hh + P(-80, -50, 24 * (z - 1)), hh + P(-120, -140, 28 * (z - 1))], [20, 19, 9], HAIR, "both of her girls", 6, 32) for z in range(3)]
    for n in range(2):                                                        # she got her chariot out
        c = P(700 - 60 * n, -560 + 20 * n, -330 + 420 * n) if n else P(660, -560, -420); f = W.unit(P(0.93, 0, -0.18)); tube(w, [c - f * 230 + UP * 210, c - f * 80 + UP * 220, c + f * 90 + UP * 215], [104, 126, 112], HORSE, "she got her chariot out", 14, 48, lambda t, k: W.BLUE if k == 5 else HORSE, 17); nk = [c + f * 110 + UP * 260, c + f * 200 + UP * 400, c + f * 250 + UP * 500]; tube(w, nk, [90, 66, 54], HORSE, "she got her chariot out", 11, 42, lambda t, k: W.BLUE if k == 2 else HORSE); h_ = nk[-1] + UP * 30; hf = W.unit(f + UP * -0.55); tube(w, [h_ - hf * 40, h_ + hf * 60, h_ + hf * 160], [54, 44, 28], HORSE, "she got her chariot out", 9, 36, lambda t, k: W.BLUE if t > 0.8 else CART if k == 2 else HORSE); [fill(w, h_ - hf * 40 + UP * 64 + Z * 24 * g, f, UP, (22, 13, 58), HORSE, "she got her chariot out", 446, 1130) for g in (-1, 1)]; [fill(w, nk[0] * (1 - t) + nk[2] * t - f * (92 - 26 * t) + UP * 26, Z, UP - f * 0.6, (70, 15, 60), HAIR if m % 2 else W.BLUE, "she got her chariot out", 446, 1130) for m, t in enumerate((0, 0.25, 0.5, 0.75, 1.0))]
        for q, sw in ((-200, -0.6), (-160, 0.7), (80, 0.9), (110, -0.5)): b = c + f * q + UP * 130 + Z * (40 if sw > 0 else -40); tube(w, [b, b + f * 90 * sw - UP * 120, b + f * 60 * sw - UP * 250], [48, 32, 24], HORSE, "she got her chariot out", 8, 44, lambda t, k: W.BLUE if t > 0.85 else HORSE)
        rod(P(330, 420, -60 + 120 * n) if 0 else P(560, 470, 340 * (n - 0.5) * 0.5), c - f * 60 + UP * 340, 24, CART, "she got her chariot out", 50, 4)
    for n in range(11):                                                       # and they all came
        a = math.radians(196 + 14.5 * n); p = P(math.cos(a) * 640 - 40, -930, math.sin(a) * 600 * 0.95); man(w, p, UP, W.unit(P(-p[0], 0, 0.1 * p[2] + 300)), (CART, HAIR, HORSE)[n % 3], 1.05 + 0.1 * (n % 3), ((1.4, 2.0) if n % 2 else (0.8, 0.4), (0.7, 0.3)), 0.4, hat=(W.BLUE if n % 4 == 0 else None), part="and they all came"); rod(p + P(60, 20, 0), p + P(60, 310, 0), 11, W.BLUE if n % 2 else CART, "and they all came", 44) if n % 2 == 0 else None
    hr = P(-120, -900, -690); f = W.unit(P(-1, 0, -0.1)); tube(w, [hr - f * 60, hr, hr + f * 60 + UP * 14], [26, 38, 28], W.BLUE, "she let a hare go", 8, 32); ball(hr + f * 98 + UP * 34, 27, W.BLUE, "she let a hare go", 15, 11); [tube(w, [hr + f * 84 + UP * 56 + Z * 12 * g, hr + f * 50 + UP * 110 + Z * 16 * g], [10, 8], HAIR, "she let a hare go", 5, 28) for g in (-1, 1)]
    for t_, (x, z) in enumerate(((-620, 330), (-60, 620), (470, 560))):       # they burnt down three towns
        for n in range(4): c = P(x + 130 * (n % 2) - 60, -900, z + 120 * (n // 2) - 60); [fill(w, c + v * 48 + UP * 20, v, UP if abs(v[1]) < 0.5 else X, (92, 18, 88), W.BLUE if n == t_ else CART, "they burnt down three towns", 446, 1130) for v in (X, -X, Z, -Z)]; [fill(w, c + UP * (100 + 50 * q) + X * 14 * math.sin(q * 1.7 + n) + X * g * 17 * (1 - 0.2 * q), P(0.4 * g, 0, -1), UP + X * 0.3 * math.sin(q + n), (40 - 8 * q, 16, 48), W.BLUE if q == 0 and n % 2 else HAIR, "they burnt down three towns", 446, 1130) for q in range(4) for g in (-1, 1)]
    for x in range(-12, 13): [fill(w, P(x * 88, -965, z * 88), UP, X, (83, 14, 83), W.BLUE if (x + z * 2) % 5 == 0 else HAIR if (x + z) % 2 else HORSE, "there is a red line", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -965, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "as thick as a rope", "both of her girls", "she was very tall", "she let a hare go", "it came down to her knees", "she got her chariot out", "and they all came")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "queen": eye([620, 900, -1300], [60, 420, 0], 74),
    "horses": eye([560, 220, -1560], [260, -100, 0], 76),
    "crowd": eye([-160, -560, -1680], [0, -700, 0], 62),
}
PARTS = {"nucleus": "Shields", "membrane": "Chariots", "cytoplasm": ("Spark", "streams"), "sky": "Steeples"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 4), ("Swift", "Space", 3))]
HIVES = []
