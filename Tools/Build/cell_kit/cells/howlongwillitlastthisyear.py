"""It is a goat and it is made of straw and it is as big as a house.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "howlongwillitlastthisyear"
SEED = 3264
NAME = "How Long Do You Think It Will Last This Year"
DESCRIPTION = "Every year they build a goat. It is in the middle of the town, and it is made of straw, and it is as tall as four men standing on each other, and it has got red ribbons on, and it is for Christmas. And every year somebody sets fire to it. They are not supposed to. The first one lasted until New Year's Eve. One of them lasted a day. One of them was not even finished. And they have tried everything. They had guards, and it was cold and the guards went to a restaurant to get warm. They had soldiers. They soaked it in water, and that turned to ice and it was all right, and then it was not. They had two fences and a camera, and somebody made the camera stop. One year somebody dressed up as Father Christmas and somebody else was a gingerbread man, and they shot burning arrows at it. And one year someone ran it over. And they said, somebody rang us up and they wanted to steal it with a helicopter. And one year nobody did anything. It just stood there. And the birds ate it."
SUBJECT = "The Gavle Goat, Gavlebocken, Sweden: the giant straw Yule goat with red ribbons and curled horns in Castle Square, burnt down most years since 1966, fences, guards, webcams, arrows shot by men dressed as Santa and gingerbread men, and jackdaws eating the straw"
ORIGIN = {
    "maker": "the whole town, every single year",
    "today": "it is still there, but it is only Tuesday",
    "needs": "a bucket of water",
}
STRAW, RIBBON, SNOW = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None):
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, e), part, 448.0, 1150.0)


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
    for i in range(560):                                                     # they build a goat and it is made of straw
        g = i * W.GOLDEN; x = 1 - 2 * (i + 0.5) / 560; r = math.sqrt(1 - x * x); q = P(x, math.cos(g) * r, math.sin(g) * r)
        if q[2] < -0.30 and math.hypot(q[0] / 0.82, q[1] / 0.78) < 1: continue
        p = q * P(640, 500, 490); fill(w, p, W.unit(q / P(640, 500, 490)), X + UP * 0.25 * math.sin(i), (30, 24, 84), W.BLUE if i % 13 == 0 else STRAW, "they build a goat and it is made of straw", 446, 1130)
    for e in (-1, 1):                                                        # and it has got red ribbons on
        for i in range(36):
            a = math.tau * i / 36; p = P(e * 470, math.cos(a) * 366, math.sin(a) * 360); p = p * (1 if np.linalg.norm(p) > 540 else 1.0); fill(w, p + P(0, math.cos(a), math.sin(a)) * 26, P(e * 0.4, math.cos(a), math.sin(a)), X, (62, 24, 92), W.BLUE if i % 6 == 0 else RIBBON, "it has got red ribbons on", 446, 1130)
    for (x, z) in ((-390, -250), (-390, 250), (390, -250), (390, 250)):      # as tall as four men
        for m in range(11):
            y = -330 - 58 * m; r = 82 - 3 * m
            for i in range(9): a = math.tau * i / 9; v = P(math.cos(a), 0, math.sin(a)); fill(w, P(x, y, z) + v * r, v, UP + v * 0.05 * math.sin(i), (math.tau * r / 9 * 0.9, 24, 55), RIBBON if m in (4, 9) else W.BLUE if (i + m) % 7 == 0 else STRAW, "it is as tall as four men standing on each other", 446, 1130) if np.linalg.norm(P(x, y, z) + v * r) > 500 else None
    tube(w, [P(-430, 230, -20), P(-590, 400, -40), P(-690, 580, -60)], [210, 170, 140], STRAW, "they build a goat and it is made of straw", 15, 52, lambda t, g: RIBBON if 0.42 < t < 0.60 else W.BLUE if g % 6 == 0 else STRAW)
    tube(w, [P(-660, 640, -60), P(-800, 590, -80), P(-930, 500, -100)], [130, 110, 76], STRAW, "they build a goat and it is made of straw", 13, 46, lambda t, g: RIBBON if 0.62 < t < 0.78 else W.BLUE if g % 6 == 0 else STRAW)
    for j in range(5): [fill(w, P(-890 + 26 * j, 420 - 52 * m, -90 + 14 * (j % 2)), -Z, UP + X * 0.05 * (j - 2), (24, 20, 50), W.BLUE if m == 3 + j % 2 else STRAW, "they build a goat and it is made of straw", 446, 1130) for m in range(4 + j % 2)]      # a beard
    for e in (-1, 1):                                                        # with great big horns
        ho = [P(-660, 740, -60 + 74 * e), P(-560, 900, -60 + 110 * e), P(-330, 940, -50 + 150 * e), P(-130, 830, -40 + 180 * e), P(-60, 670, -30 + 200 * e), P(-150, 560, -30 + 215 * e)]
        tube(w, ho, [62, 60, 54, 46, 36, 22], STRAW, "with great big horns", 10, 44, lambda t, g: RIBBON if int(t * 26) % 5 == 0 else W.BLUE if g % 5 == 0 else STRAW)
        fill(w, P(-760, 650, -70 + 118 * e), Z * e, X, (32, 20, 32), RIBBON, "they build a goat and it is made of straw", 446, 1130); [fill(w, P(-600 + 40 * m, 640 + 13 * m, -60 + e * (150 + 34 * m)), UP, Z * e + X * 0.4, (52 - 12 * m, 20, 40), STRAW, "they build a goat and it is made of straw", 446, 1130) for m in range(3)]
    for j in range(7): [fill(w, P(650 + 40 * m, 180 + 60 * m - 7 * m * m + 20 * j * 0.6, 26 * (j - 3)), Z, X + UP * (1.2 - 0.3 * m), (22, 22, 58), W.BLUE if m == 4 else STRAW, "they build a goat and it is made of straw", 446, 1130) for m in range(5)]
    for i in range(16):                                                      # and every year somebody sets fire to it
        a = 2.4 * i; c = P(420 + 80 * math.cos(a), -850 + 9 * (i % 4), -260 + 80 * math.sin(a) - 60)
        for m in range(3 + i % 4): fill(w, c + UP * 46 * m + P(math.sin(i + m), 0, math.cos(i + m)) * 13, P(math.cos(a), 0, math.sin(a)), UP + X * 0.3 * math.sin(2 * m + i), (40 - 7 * m, 13, 44), W.BLUE if m == 0 else RIBBON if i % 3 == 0 else STRAW, "somebody sets fire to it", 446, 1130)
    fc = P(640, -830, -400); f = W.unit(P(-0.7, 0.0, 0.1)); man(w, fc, UP, f, RIBBON, 1.45, ((1.3, 0.8), (1.3, 0.4)), 0.15, hat=W.BLUE, part="somebody dressed up as Father Christmas")      # and they shot burning arrows at it
    for i in range(9): b = (i - 4) * 0.26; fill(w, fc + f * (150 + 30 * math.cos(b)) + UP * (270 + 170 * math.sin(b)), f * math.cos(b) + UP * math.sin(b), -f * math.sin(b) + UP * math.cos(b), (18, 18, 42), W.BLUE, "somebody dressed up as Father Christmas", 446, 1130)
    for (dx, dy) in ((-250, 340), (-420, 480)): c = fc + P(dx, dy, 40); d = W.unit(P(-1, 0.5, 0.05)); rod(c - d * 80, c + d * 60, 13, W.BLUE, "they shot burning arrows at it", 40); ball(c + d * 88, 26, RIBBON, "they shot burning arrows at it", 15, 13)
    man(w, P(870, -860, -180), UP, W.unit(P(-0.8, 0, -0.2)), STRAW, 1.3, ((0.8, 1.2), (0.8, 1.2)), 0.1, hat=None, part="somebody else was a gingerbread man") if np.linalg.norm(P(870, -860, -180)) < 1112 else man(w, P(640, -860, -20) , UP, W.unit(P(-0.8, 0, -0.4)), STRAW, 1.3, ((0.8, 1.2), (0.8, 1.2)), 0.1, hat=None, part="somebody else was a gingerbread man")
    for n in range(6):                                                       # they had soldiers, and guards, and they had two fences
        a = -math.pi / 2 - 0.9 + 0.30 * n; c = P(math.cos(a) * 640 - 40, -900, math.sin(a) * 640); man(w, c, UP, W.unit(P(-c[0], 0, -c[2])), SNOW, 1.0, ((0.3, 0.3), (0.5, 0.7)), 0.02, hat=RIBBON, part="they had guards and they had soldiers") if n not in (2, 5) else None
    for (R, hh) in ((560, 2), (500, 2)):
        n = round(math.tau * R / 60)
        for i in range(n): a = math.tau * i / n; v = P(math.cos(a), 0, math.sin(a)); [fill(w, P(v[0] * R * 1.12, -905 + 52 * m, v[2] * R * 0.9), v, UP if i % 3 == 0 else P(-v[2], 0, v[0]), (16, 14, 50) if i % 3 == 0 else (14, 13, 56), W.BLUE if i % 3 == 0 else SNOW, "they had two fences and a camera", 446, 1130) for m in range(hh)]
    for n in range(12):                                                      # and the birds ate it
        a = 2.4 * n; c = P(-560 + 100 * n, 560 + 70 * math.sin(a) + 60 * (n % 3), -150 + 160 * math.cos(a)); f = W.unit(P(math.cos(a), 0.1, math.sin(a))); s = np.cross(UP, f)
        if np.linalg.norm(c) > 1040 or np.linalg.norm(c) < 560: continue
        for m in (-1, 0, 1): fill(w, c + f * 32 * m, s, f, (30 - 9 * abs(m), 24, 31), SNOW if m < 1 else W.BLUE, "and the birds ate it", 446, 1130)
        for g in (-1, 1): [fill(w, c + s * g * (32 + 34 * m) + UP * (13 + 13 * m), UP - s * g * 0.3, f, (32, 13, 44 - 10 * m), SNOW if m < 2 else W.BLUE, "and the birds ate it", 446, 1130) for m in range(3)]
    for i in range(-14, 15):                                                 # it is in the middle of the town
        for k in range(-14, 15):
            p = P(68 * i, -955, 68 * k)
            if np.linalg.norm(p) < 1112: fill(w, p, UP, X, (64, 20, 64), W.BLUE if (i + 2 * k) % 5 == 0 else SNOW, "it is in the middle of the town", 446, 1130)
    for n in range(9):
        a = math.pi * (0.10 + 0.80 * n / 8); c = P(math.cos(a) * 900, -890, math.sin(a) * 760); c = c if np.linalg.norm(c) < 1060 else c * P(1, 1, 1) * 0.84; v = W.unit(P(-c[0], 0, -c[2])); t0 = np.cross(UP, v); c = P(c[0], -890 if np.linalg.norm(P(c[0], -890, c[2])) < 1080 else -760, c[2])
        for m in range(6 + n % 3):
            for k in (-1, 0, 1): fill(w, c + t0 * 58 * k + UP * 60 * m, v, UP, (55, 24, 57), STRAW if k and m % 2 else W.BLUE if (m + k + n) % 5 == 0 else SNOW if n % 2 else RIBBON, "it is in the middle of the town", 446, 1130)
        for m in range(3): [fill(w, c + UP * (60 * (6 + n % 3) + 40 * m) + t0 * g * (74 - 28 * m), UP * 0.6 + t0 * g, UP - t0 * g * 0.7, (64, 18, 52), W.BLUE, "it is in the middle of the town", 446, 1130) for g in (-1, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "somebody dressed up as Father Christmas", "they shot burning arrows at it", "somebody sets fire to it", "with great big horns", "somebody else was a gingerbread man", "they had guards and they had soldiers", "and the birds ate it", "it has got red ribbons on", "they build a goat and it is made of straw", "it is as tall as four men standing on each other", "limb", "they had two fences and a camera", "it is in the middle of the town")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "santa": eye([900, -480, -1060], [260, -480, -200], 82),
    "head": eye([-960, 700, -760], [-280, 340, 0], 88),
    "back": eye([420, 260, 1240], [0, 0, 0], 92),
}
PARTS = {"nucleus": "Sheaves", "membrane": "Tussock", "cytoplasm": ("Crowsdontmind", "even"), "sky": "Hamlet"}
FLORA = [
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Narwhal", "Charge", 2), ("YetiCrab", "Mass", 4), ("Smilodon", "Space", 2), ("Elasmotherium", "Time", 2), ("Moose", "Mass", 2))]
HIVES = []
