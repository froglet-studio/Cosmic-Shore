"""It is a leaf and it has gone in his cup.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hewouldonlydrinkhotwaterandhehadtriedonehundredplants"
SEED = 3682
NAME = "It Went In by Itself and He Did Not Take It Out"
DESCRIPTION = "He was a king and he was a sort of farmer. And he had tried all the plants there are, to see what they did. And he had a see through tummy, and he could look down and see. And he had been poisoned seventy two times, and it was only on a Tuesday. And he said that everybody had got to boil the water first, it is safer. And so he only ever had hot water, and he said that he liked it. And he was sitting under a tree, and they were getting it ready, and there was a big pot. And there was some wind. And there were some leaves, and they came down, very slow, and they went in. And the man said, I am so sorry, I will do you another one. And he said, wait. And it was going brown, and there were little curls coming off it. And it smelt like after it has rained. And he looked at it for a long time. And he had some. And he looked down, and he could see it going round, and it was washing everything, it was like somebody going round with a lamp. And he said, oh. And he had another one. And that was five thousand years ago. And they have it in the afternoon now, and there is a biscuit. And if somebody has had some bad news then you put the kettle on."
SUBJECT = "Emperor Shennong, the divine farmer with a transparent belly, discovering tea in 2737 BC when leaves blew into his pot of boiling water under a tree."
ORIGIN = {
    "maker": "some wind",
    "today": "it has just gone in",
    "needs": "the man to bring the other one",
}
KING, LEAVES, POT = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # and it was going brown, and there were little curls coming off it: the pot is as big as a pond and the core is in the steam
    for r in range(6):
        g = 0.16 + 0.26 * r; R = 880 * math.sin(g + 0.12); y = -820 + 560 * (1 - math.cos(g)); k = max(9, round(math.tau * R / 104)); [fill(w, P(math.cos(q) * R, y, math.sin(q) * R), W.unit(P(-math.cos(q) * math.sin(g), math.cos(g), -math.sin(q) * math.sin(g))), P(math.cos(q) * math.cos(g), math.sin(g), math.sin(q) * math.cos(g)), (math.tau * R / k * 0.92, 9, 140), W.BLUE if (z_ + r) % 7 == 0 else KING if (r == 5 and z_ % 2) else POT, "there was a big pot and they were getting it ready", 446, 1130) for z_ in range(k) for q in [math.tau * z_ / k + 0.1 * r] if 500 < np.linalg.norm(P(math.cos(q) * R, y, math.sin(q) * R)) < 1096]
    for n in range(6):
        a0 = math.tau * n / 6 + 0.3; pts = [P(math.cos(a0 + 0.62 * m) * (560 - 12 * m), -470 + 190 * m, math.sin(a0 + 0.62 * m) * (560 - 12 * m)) for m in range(7)]; tube(w, pts, [30, 34, 36, 32, 28, 22, 12], (KING, POT)[n % 2], "there were little curls coming off it", 6, 60, lambda t, k, D_=(KING, POT)[n % 2]: W.BLUE if int(t * 24) % 4 == 0 else D_)
    # there were some leaves, and they came down very slow, round and round
    for n in range(46):
        t = n / 45; a = 0.4 + 4.6 * math.pi * t; R = 640 + 250 * math.sin(math.pi * (0.15 + 0.8 * t)); c = P(math.cos(a) * R * 0.98, 760 - 1130 * t, math.sin(a) * R * 0.98)
        nrm = W.unit(P(0.6 * math.sin(n * 1.7), 1, 0.6 * math.cos(n * 2.3) - 0.5)); u, v = W.tangent_pair(nrm); u, v = u * math.cos(n) + v * math.sin(n), v * math.cos(n) - u * math.sin(n)
        for m in range(5): p = c + u * 42 * (m - 2) + nrm * 9 * (m - 2) ** 2; (fill(w, p, W.unit(nrm - u * 0.3 * (m - 2)), u, ((22, 58, 74, 54, 20)[m], 17, 40), W.BLUE if m == 2 and n % 2 else LEAVES, "there was some wind and there were some leaves", 446, 1130) if 470 < np.linalg.norm(p) < 1100 else None)
    # he was sitting under a tree, and the tree goes over the top
    tr = P(760, -420, 300); tube(w, [tr, P(800, 100, 260), P(660, 560, 160), P(300, 820, 60), P(-160, 900, -40), P(-560, 800, -120)], [96, 80, 66, 50, 36, 18], POT, "he was sitting under a tree", 9, 74, lambda t, k: W.BLUE if (int(t * 30) + k) % 6 == 0 else KING if k % 3 == 0 else POT)
    for n in range(64):
        t = (n * 0.618) % 1; c = P(720 - 1330 * t, 640 + 300 * math.sin(math.pi * (0.2 + 0.7 * t)), 160 - 300 * t) + P(110 * math.sin(n * 2.4), 70 * math.sin(n * 1.3), 180 * math.cos(n * 2.4)); u = W.unit(P(math.cos(n * 1.1), -0.5, math.sin(n * 1.1))); nrm = W.unit(np.cross(u, P(-u[2], 0, u[0])))
        for m in range(3): p = c + u * 44 * m; (fill(w, p, nrm, u, ((44, 64, 32)[m], 11, 42), W.BLUE if m == 1 and n % 4 == 0 else LEAVES, "he was sitting under a tree", 446, 1130) if 500 < np.linalg.norm(p) < 1090 else None)
    # he had a see through tummy, and he could look down and see: he is sitting on the edge with his cup
    b = P(-560, -520, -560); f = W.unit(P(0.55, 0, -0.75)); up = UP; sd = np.cross(up, f)
    for m in range(6):
        R = (128, 146, 150, 138, 112, 84)[m]
        for z_ in range(12):
            q = math.tau * z_ / 12; o = f * math.cos(q) + sd * math.sin(q)
            if math.cos(q) > 0.55 and 1 <= m <= 3: continue
            fill(w, b + up * (24 + 52 * m) + o * R, W.unit(o + up * 0.1), up, (math.tau * R / 12 * 0.92, 13, 48), W.BLUE if m == 5 or (m == 0 and z_ % 2) else KING, "he had a see through tummy and he could look down and see", 446, 1130)
    tube(w, [b + up * 250 + f * 20, b + up * 190 + f * 60 + sd * 34, b + up * 140 + f * 60 - sd * 40, b + up * 96 + f * 60 + sd * 40, b + up * 60 + f * 60 - sd * 20], [17, 19, 19, 19, 15], LEAVES, "it was washing everything like somebody going round with a lamp", 6, 26, lambda t, k: W.BLUE if int(t * 14) % 3 == 0 else LEAVES)
    h = b + up * 408; hd(h, 74, f, W.BLUE, LEAVES, "he had a see through tummy and he could look down and see"); [ball(h + up * 56 + sd * 40 * e, 22, W.BLUE, "he had a see through tummy and he could look down and see", 17, 10) for e in (-1, 1)]; tube(w, [h - up * 50 + f * 56, h - up * 130 + f * 74, h - up * 200 + f * 60], [30, 22, 9], POT, "he had a see through tummy and he could look down and see", 6, 32)
    for e in (-1, 1): tube(w, [b + up * 296 + sd * 112 * e, b + up * 220 + sd * 176 * e + f * 80, b + up * 290 + sd * 50 * e + f * 190], [36, 31, 24], KING, "it smelt like after it has rained", 7, 40); tube(w, [b + up * 30 + sd * 70 * e + f * 80, b + up * 40 + sd * 190 * e + f * 170, b + up * 10 + sd * 20 * e + f * 240], [44, 40, 28], KING, "he had a see through tummy and he could look down and see", 8, 44)
    cp = b + up * 300 + f * 214; [fill(w, cp + P(math.cos(q), 0, math.sin(q)) * (24 + 15 * m) + UP * 28 * m, W.unit(P(math.cos(q), -0.4, math.sin(q))), UP, (math.tau * (24 + 15 * m) / 9 * 0.92, 11, 28), W.BLUE if m == 2 else POT, "it smelt like after it has rained", 446, 1130) for m in range(3) for q in [math.tau * z_ / 9 for z_ in range(9)]]
    # and the man said, i am so sorry, i will do you another one
    b = P(560, -500, -560); f = W.unit(P(-0.8, 0, -0.5)); man(w, b, W.unit(UP + f * 0.4), f, POT, 1.5, ((1.2, 0.8), (1.2, 0.8)), 0.1, part="i am so sorry i will do you another one"); hd(b + W.unit(UP + f * 0.4) * 292, 48, f, W.BLUE, KING, "i am so sorry i will do you another one")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was washing everything like somebody going round with a lamp", "it smelt like after it has rained", "he had a see through tummy and he could look down and see", "i am so sorry i will do you another one")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pot": eye([0, 140, -2050], [0, 0, 0], 88),
    "tummy": eye([-300, 0, -1700], [-330, -240, -300], 56),
    "over": eye([600, 1100, -1100], [0, -160, 0], 80),
}
PARTS = {"nucleus": "Cauldron", "membrane": "Carpstreamers", "cytoplasm": ("Drop", "even"), "sky": "Stillwater"}
FLORA = [
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Carrot", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hops", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Porcupine", "Space", 3), ("Meleagris", "Mass", 4), ("Equus", "Time", 2), ("Colinus", "Charge", 4), ("Wasp", "Mass", 4))]
HIVES = []
