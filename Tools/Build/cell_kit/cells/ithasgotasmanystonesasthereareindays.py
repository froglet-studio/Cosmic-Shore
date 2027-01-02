"""You get in half way up.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "ithasgotasmanystonesasthereareindays"
SEED = 3859
NAME = "It Has Got One Stone for Every Day and You Lie On the Top"
DESCRIPTION = "It is a tower and it is the shape of a bottle, and there is somebody lying down on the top. It is called Cheomseongdae, and it is in Korea, and it is the oldest one that there is. A queen had it made. She was Queen Seondeok, and it was in about 640. And when she was a little girl, somebody sent her dad a picture of some flowers, and there were some seeds with it, and she looked at it, and she said they are not going to smell. And he said how do you know that. And she said that there are not any bees in it. And they grew them, and they did not smell. So she was the queen. And she wanted to know what the stars were up to. And they made it out of stone, and there are about three hundred and sixty two of them, or it is three hundred and sixty five, it depends which ones you count, and there are twenty seven rows, and she was the twenty seventh. And there is a window half way up, and there is no door. You put up a ladder, and you got in at the window, and then there was another ladder. And at the top there were some boards. And you lay on your back. And they were up there every night, and they wrote it down if there was a new one. And there have been earthquakes, and it leans a bit. It has never come down. It has been there for fourteen hundred years, in a field, looking up."
SUBJECT = "cheomseongdae observatory gyeongju, queen seondeok of silla, bottle-shaped stone star-gazing tower, peonies without bees"
ORIGIN = {
    "maker": "a queen who could tell that some flowers would not smell",
    "today": "somebody is lying down on the top of it",
    "needs": "a ladder, and another ladder",
}
PEOPLE, STONE, FIELD = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # there are twenty seven rows, and it is the shape of a bottle
    def Rb(m): t = m / 26; return 700 - 216 * W.unit(P(1, 0, 0))[0] * (3 * t * t - 2 * t ** 3) ** 0.8 if t < 0.8 else 700 - 216 * (3 * t * t - 2 * t ** 3) ** 0.8 + 90 * ((t - 0.8) / 0.2) ** 2 * 0.4
    for m in range(27):
        R = Rb(m); y = -760 + 50 * m; k = round(math.tau * R / 128)
        for n in range(k):
            a = math.tau * (n + 0.5 * (m % 2) + 0.12 * math.sin(m * 3 + n)) / k; d = P(math.cos(a), 0, math.sin(a)); q = d * R + UP * y
            if -260 < y < 260 and d[2] < 0 and abs(q[0]) < 330 - (30 if m % 2 else 0): continue
            if np.linalg.norm(q) > 1110: continue
            fill(w, q, W.unit(d + UP * 0.06), P(-d[2], 0, d[0]), (45, 9, math.tau * R / k * 0.94), W.BLUE if (n * 5 + m * 3) % 13 == 0 else FIELD if (n * 7 + m) % 11 == 0 else PEOPLE if m % 6 == 3 else STONE, "it has got as many stones as there are days", 446, 1130)
    for e in (-1, 1): [fill(w, P(e * 326, -238 + 68 * j_, -560), -Z, UP, (54, 26, 64), W.BLUE if j_ % 3 == 0 else STONE, "you get in half way up", 446, 1130) for j_ in range(8)]; [fill(w, P(-270 + 90 * i, e * 284 + 5, -556), -Z, X, (50, 26, 86), W.BLUE if i % 3 == 0 else STONE, "you get in half way up", 446, 1130) for i in range(7)]
    # there are some boards on the top, and somebody is lying on them
    for lv in range(2):
        for e in (-1, 1): [fill(w, (P(-390 + 98 * i, 616 + 60 * lv, e * 390) if lv == 0 else P(e * 390, 616 + 60 * lv, -390 + 98 * i)), UP, X if lv == 0 else Z, (74, 20, 94), W.BLUE if i % 4 == 1 else STONE, "there were some boards on the top", 446, 1130) for i in range(9)]
    for i in range(8): [fill(w, P(-330 + 94 * i, 664, -280 + 112 * j_), UP, Z, (88, 12, 106), W.BLUE if (i + j_) % 5 == 0 else FIELD, "there were some boards on the top", 446, 1130) for j_ in range(6)]
    c = P(150, 716, -330); man(w, c, W.unit(P(-1, 0.06, 0)), W.unit(P(0, 1, -0.3)), PEOPLE, 1.55, ((1.6, 2.2), (0.3, 1.9)), 0.2, part="you lie down on the top"); hd(c - X * 306 + UP * 24, 44, W.unit(P(0.1, 1, -0.5)), W.BLUE, W.BLUE, "you lie down on the top", False)
    # these are what they are up to
    PTS = [(-760, 560), (-620, 720), (-470, 660), (-380, 820), (-200, 900), (-60, 860), (90, 960), (270, 880), (430, 900), (520, 760), (690, 700), (800, 540)]; prev = None
    for i, (x, y) in enumerate(PTS):
        z = 260 + 60 * math.sin(2 * i); q = P(x, y, z)
        if np.linalg.norm(q) > 1080: q = W.unit(q) * 1080
        for j_ in range(4): b = math.pi * j_ / 4; fill(w, q - Z * 9 * j_, -Z, P(math.cos(b), math.sin(b), 0), (13, 11, 74 if j_ % 2 else 104), PEOPLE if i % 2 else W.BLUE, "they wrote it down if there was a new one", 446, 1130)
        if prev is not None: d = W.unit(q - prev); rod(prev + d * 62, q - d * 62, 8, FIELD, "they wrote it down if there was a new one", 40)
        prev = q
    # there is a ladder, and there is somebody on it
    lb, lt = P(-60, -800, -790), P(-20, -262, -640); ld = W.unit(lt - lb); L = np.linalg.norm(lt - lb)
    for e in (-1, 1): rod(lb + X * e * 52, lt + X * e * 52, 17, PEOPLE, "you put up a ladder", 54)
    for i in range(9): fill(w, lb + ld * (40 + 56 * i), W.unit(np.cross(X, ld)), X, (15, 15, 86), W.BLUE if i % 2 else PEOPLE, "you put up a ladder", 446, 1130)
    c = lb + ld * 200 - Z * 44; man(w, c, ld, Z, FIELD, 1.15, ((0.8, 2.4), (0.8, 2.0)), 0.4, part="you put up a ladder"); hd(c + ld * 226, 33, W.unit(P(0.5, 0.6, 0.4)), W.BLUE, W.BLUE, "you put up a ladder", False)
    # there are not any bees in it
    for r in range(8):
        R = 100 + 104 * r; k = max(8, round(math.tau * R / 106)); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (98, 10, math.tau * R / k * 0.91), W.BLUE if (n + 2 * r) % 7 == 0 else FIELD, "it has been in a field for fourteen hundred years", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] for q in [P(math.cos(a) * R, -812, math.sin(a) * R - 60)] if np.linalg.norm(q) < 1115]
    for i in range(9):
        x, z = ((-620, -330), (-520, -480), (-400, -600), (-700, -180), (-300, -660), (560, -430), (650, -300), (420, -590), (720, -130))[i]; H = 130 + 50 * ((i * 0.618) % 1); b0 = P(x * 0.86, -800, z * 0.86); rod(b0, b0 + UP * H, 12, FIELD, "they are not going to smell", 40)
        for r in range(2): [fill(w, b0 + UP * (H + 16 + 30 * r) + P(math.cos(b), 0, math.sin(b)) * (50 - 15 * r), W.unit(P(math.cos(b), 0.7 + 0.5 * r, math.sin(b))), W.unit(P(-math.cos(b) * (0.7 + 0.5 * r), 1, -math.sin(b) * (0.7 + 0.5 * r))), ((50 - 15 * r) * 0.46, 9, 34 - 8 * r), PEOPLE, "they are not going to smell", 446, 1130) for b in [math.tau * (n + 0.5 * (r % 2)) / 8 for n in range(8)]]
        fill(w, b0 + UP * (H + 78), UP, X, (26, 26, 26), W.BLUE, "they are not going to smell", 446, 1130)
    c = P(270, -802, -690); f = W.unit(P(0.5, 0, -1)); man(w, c, UP, f, PEOPLE, 1.45, ((1.2, 1.7), (0.4, 0.6)), 0.0, part="she was the twenty seventh one"); hd(c + UP * 284, 40, f, W.BLUE, W.BLUE, "she was the twenty seventh one", True); s_ = W.unit(np.cross(UP, f)); [fill(w, c + UP * (30 + 44 * m) + (f * math.cos(b) + s_ * math.sin(b)) * (98 - 18 * m), W.unit(f * math.cos(b) + s_ * math.sin(b) + UP * 0.45), UP, (math.tau * (98 - 18 * m) / 11 * 0.9, 10, 45), W.BLUE if m == 0 else PEOPLE, "she was the twenty seventh one", 446, 1130) for m in range(3) for b in [math.tau * n / 11 for n in range(11)]]; [fill(w, c + UP * (330 + 42 * abs(math.cos(b * 1.0)) ) + (s_ * math.cos(b)) * 36, f, UP, (13, 13, 56), PEOPLE, "she was the twenty seventh one", 446, 1130) for b in (0.0, 0.8, 1.57, 2.34, 3.14)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "you lie down on the top", "you put up a ladder", "she was the twenty seventh one", "they are not going to smell", "you get in half way up", "there were some boards on the top")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tower": eye([0, 250, -1950], [0, 0, 0], 66),
    "top": eye([-450, 1150, -1350], [0, 700, -100], 46),
    "ladder": eye([350, -350, -1800], [80, -600, -600], 44),
}
PARTS = {"nucleus": "Snowglobe", "membrane": "Planets", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Sunflower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hobby", "Time", 3), ("Fox", "Time", 2), ("Rootvole", "Time", 3), ("LeafInsect", "Mass", 4), ("Badger", "Space", 4))]
HIVES = []
