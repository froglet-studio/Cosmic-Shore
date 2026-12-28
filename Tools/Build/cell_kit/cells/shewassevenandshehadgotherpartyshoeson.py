"""She is standing on a leaf in the middle of a pond.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shewassevenandshehadgotherpartyshoeson"
SEED = 3729
NAME = "He Looked at the Back of It and He Thought of a Roof"
DESCRIPTION = "There was a plant that nobody could get to flower, and it came from the Amazon. And he was a gardener, and he had built it a pond of its own, and it was hot, and he had put a little wheel in to make a current, so that it would think that it was a river. And it liked that. And the leaves came up, and they were folded, and they opened, and they were as big as a cart wheel, and then they were as big as a room. And it flowered. And everybody came, and there was a duke. And he said, I bet that would hold up a person. And he looked round, and there was his daughter, and she was seven. And he picked her up and he put her on it. And she stood there. And it did not go down. And she had got a wand, and she did not know what to do with it. And that night he had one out of the water, and he turned it over, and he looked at the back. And it was all ribs. And there were big ones going out from the middle, and there were little ones going across, and there was hardly anything of it, and it had held up a child. And he had to do a building for the queen, and it had to be as big as eighteen cathedrals, and he had got nine days. And he drew it on a bit of blotting paper. And it was a leaf."
SUBJECT = "Joseph Paxton's daughter Annie standing on a Victoria amazonica lily leaf at Chatsworth in 1849, whose ribs gave him the roof of the Crystal Palace."
ORIGIN = {
    "maker": "a gardener, and a plant that would not flower for anybody else",
    "today": "she is seven and she is standing on it",
    "needs": "somebody to tell her what to do with the wand",
}
ROOF, FLOWER, LEAF = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    def leaf(c, R, up, part, col, k=12, rim=1, back=0):
        up = W.unit(up); a, b = W.tangent_pair(up)
        m = round(R / 58)
        for h_ in range(1, m + 1):
            rr = R * h_ / m; n_ = max(6, round(math.tau * rr / 74))
            for i in range(n_):
                v = a * math.cos(math.tau * (i + 0.5 * (h_ % 2)) / n_) + b * math.sin(math.tau * (i + 0.5 * (h_ % 2)) / n_); fill(w, c + v * rr, up, np.cross(up, v), (55, 11, math.tau * rr / n_ * 0.94), W.BLUE if h_ == m - 1 and i % 3 == 0 else col, part, 446, 1130)
        if rim:
            n_ = round(math.tau * R / 70)
            for i in range(n_): v = a * math.cos(math.tau * i / n_) + b * math.sin(math.tau * i / n_); fill(w, c + v * (R + 34) + up * 34, v, np.cross(up, v), (56, 12, 64), FLOWER if i % 2 else W.BLUE, part, 446, 1130)
    # it held her up, and she did not know what to do with the wand
    c = P(60, -470, -610); leaf(c, 300, UP, "it held her up", LEAF); g = P(0, 0, -1); b = c + UP * 14; man(w, b, UP, g, FLOWER, 1.55, ((1.0, 2.5), (0.4, 0.9)), 0.0, part="she was seven and she had her party shoes on"); h = b + UP * 304; hd(h, 62, g, W.BLUE, FLOWER, "she was seven and she had her party shoes on", long=1)
    for m in range(4): R = 62 + 25 * m; [fill(w, b + UP * (190 - 30 * m) + (X * math.cos(v) + Z * math.sin(v)) * R, W.unit(X * math.cos(v) + Z * math.sin(v) + UP * 0.8), X * -math.sin(v) + Z * math.cos(v), (36, 10, math.tau * R / 12 * 0.9), W.BLUE if m % 2 else FLOWER, "she was seven and she had her party shoes on", 446, 1130) for v in np.linspace(0, math.tau, 12, endpoint=False)]
    q = b + UP * 330 + P(-150, 40, -60); rod(q - UP * 150, q + UP * 60, 15, W.BLUE, "she was seven and she had her party shoes on", 34); [fill(w, q + UP * 90 + (X * math.sin(v) + UP * math.cos(v)) * 34, -Z, X * math.sin(v) + UP * math.cos(v), (20, 12, 48), ROOF, "she was seven and she had her party shoes on", 446, 1130) for v in np.linspace(0, math.tau, 5, endpoint=False)]
    # they came up folded and they opened, and there are more of them all round
    for n, (a0, R, y, r_) in enumerate(((-28, 760, -560, 210), (22, 720, -470, 250), (72, 760, -540, 230), (122, 730, -460, 260), (168, 770, -560, 220), (212, 760, -500, 230))): a = math.radians(a0); leaf(P(math.cos(a) * R, y, math.sin(a) * R), r_, UP + 0.12 * P(-math.cos(a), 0, -math.sin(a)), "they came up folded and they opened", LEAF)
    # the back of it was all ribs, and he looked at it, and it was a roof
    NR = 24
    for n in range(NR):
        v = math.tau * n / NR; o = P(math.cos(v), 0, math.sin(v)); t = P(-math.sin(v), 0, math.cos(v)); K = 13
        for m in range(K):
            p1 = math.radians(88 - 60 * m / K); p2 = math.radians(88 - 60 * (m + 1) / K); A = (o * math.cos(p1) + UP * math.sin(p1)) * 860; B = (o * math.cos(p2) + UP * math.sin(p2)) * 860; mid = (A + B) / 2; nn = W.unit(mid); u = W.unit(B - A); wd = 44 - 1.6 * m
            fill(w, mid, t, u, (74 - 3 * m, 17, np.linalg.norm(B - A) * 0.95), W.BLUE if n % 6 == 0 else ROOF, "the back of it was all ribs", 446, 1130) if m > 1 or n % 2 == 0 else None
            if m in (4, 6, 8, 10, 12): R_ = 860 * math.cos(p2); fill(w, (P(math.cos(v + math.pi / NR), 0, math.sin(v + math.pi / NR)) * math.cos(p2) * 0.99 + UP * math.sin(p2)) * 860, W.unit(mid), P(-math.sin(v + math.pi / NR), 0, math.cos(v + math.pi / NR)), (24, 14, math.tau * R_ / NR * 0.86), ROOF if n % 3 else W.BLUE, "there were little ones going across", 446, 1130)
            if m > 8 and n % 2: fill(w, (P(math.cos(v + math.pi / NR), 0, math.sin(v + math.pi / NR)) * math.cos((p1 + p2) / 2) + UP * math.sin((p1 + p2) / 2)) * 880, nn, u, (58, 10, 58), LEAF, "it was a leaf", 446, 1130)
    # it flowered, and there was a duke
    a = P(500, -330, -480)
    for r in range(4):
        for i in range(9 + 3 * r): v = math.tau * (i + 0.5 * (r % 2)) / (9 + 3 * r); o = P(math.cos(v), 0, math.sin(v)); up_ = 1.5 - 0.42 * r; d = W.unit(o + UP * up_); fill(w, a + o * (30 + 32 * r) + d * 74, W.unit(UP - o * up_), d, (44, 11, 138), (W.BLUE, FLOWER, W.BLUE, FLOWER)[r], "it flowered", 446, 1130)
    b = P(-590, -640, -470); g = W.unit(P(0.6, 0, -0.75)); man(w, b, UP, g, ROOF, 1.9, ((1.3, 1.8), (0.5, 0.7)), 0.0, part="there was a duke"); h = b + UP * 372; hd(h, 60, g, W.BLUE, ROOF, "there was a duke"); tube(w, [h + UP * 48, h + UP * 60, h + UP * 170], [92, 52, 60], ROOF, "there was a duke", 9, 40, lambda t, k: W.BLUE if 0.35 < t < 0.6 else ROOF)
    # he put a little wheel in to make a current
    for r in range(4): R = 560 + 130 * r; k = round(math.tau * R / 150); [fill(w, P(math.cos(a_) * R, -760 + 14 * math.sin(5 * a_ + r), math.sin(a_) * R), UP, P(-math.sin(a_), 0, math.cos(a_)), (34, 10, 118), W.BLUE if (n + r) % 2 else FLOWER, "so that it would think it was a river", 446, 1130) for n in range(k) for a_ in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 760) < 1125]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she was seven and she had her party shoes on", "the back of it was all ribs", "it flowered", "there was a duke")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([-120, -100, -1600], [80, -260, -500], 54),
    "ribs": eye([900, -240, -900], [-60, 560, 60], 80),
    "duke": eye([300, -150, -1500], [-520, -400, -400], 54),
}
PARTS = {"nucleus": "Nautilus", "membrane": "Tracery", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triturus", "Time", 4), ("Pike", "Space", 2), ("StagBeetle", "Mass", 4), ("Egret", "Charge", 4), ("Aix", "Time", 4))]
HIVES = []
