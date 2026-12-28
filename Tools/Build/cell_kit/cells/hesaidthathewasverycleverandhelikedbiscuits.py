"""I am in the wall. No, a bit to the left. You are so slow.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaidthathewasverycleverandhelikedbiscuits"
SEED = 3973
NAME = "There Was Somebody in the Wall and He Knew All the Buses"
DESCRIPTION = "It is a farm on a hill and there is something behind the wood, and it is talking. And there was a mum and a dad and a girl and a dog called Mona. And it said that it was a mongoose and that it came from India. And it said that it was extra extra clever. And they put a biscuit up on the beam for it, and a banana. And it went to town, underneath the bus, and it came back and it told them what the bus man had said. And it killed the rabbits for them. And it sang. And some men came to see it from London and it said that it did not like them, and it threw something. And they got some fur, in an envelope, and it was off the dog. And nobody ever saw it, only its tail. And the girl said when she was old that it was not her."
SUBJECT = "Gef the talking mongoose, Doarlish Cashen, Isle of Man 1931, Irving family, Voirrey, Harry Price, Dalby Spook"
ORIGIN = {
    "maker": "a mongoose, no, you cannot see him, he is in the wall",
    "today": "did you hear that, it said my name",
    "needs": "a biscuit, put it on the beam, he will get it",
}
GEF, WOOD, FARM = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # that is him, he is in between the wall and the other wall, he goes right round, and the core is him talking
    PG = "he said that he was extra extra clever"; FY = -790
    for i in range(66):
        t = i / 65; a = math.radians(232 - 372 * t); y = 210 - 330 * t + 60 * math.sin(t * 9); R = 555; d = P(math.cos(a), 0, math.sin(a)); T = W.unit(P(math.sin(a), -0.10 + 0.16 * math.cos(t * 9), -math.cos(a))); rr = 40 + 62 * math.sin(math.pi * min(1, 0.18 + t * 1.25)) ** 0.8 if t < 0.62 else 58 - 74 * (t - 0.62); K = max(6, round(math.tau * rr / 52)); u = W.unit(np.cross(T, d))
        for n in range(K): b = math.tau * n / K; e = d * math.cos(b) + u * math.sin(b); q = d * R + UP * y + e * rr; (fill(w, q, e, T, (math.tau * rr / K * 0.9, 13, 48), W.BLUE if (n + 2 * i) % 7 == 0 or t > 0.96 else FARM if t > 0.62 and i % 4 == 0 else GEF, PG, 446, 1130) if np.linalg.norm(q) > 474 else None)
    H = P(-400, 250, -520); hf = W.unit(P(0.35, -0.1, -0.95)); hs = W.unit(np.cross(UP, hf)); ball(H, P(96, 84, 100), GEF, PG, 36, 14); [fill(w, H + hf * (96 + 36 * m) + hs * j_ * (26 - 5 * m) - UP * (18 + 4 * m), W.unit(UP + hf * 0.3), hf, (24, 54 - 12 * m, 34), W.BLUE if j_ == 0 else GEF, PG, 446, 1130) for m in range(2) for j_ in (-1, 0, 1)]; ball(H + hf * 170 - UP * 14, P(18, 15, 15), WOOD, PG, 14, 12); [ball(H + hf * 82 + hs * e * 44 + UP * 28, P(18, 20, 16), WOOD, PG, 15, 13) for e in (-1, 1)]; [ball(H + hs * e * 74 + UP * 72, P(34, 34, 18), W.BLUE, PG, 22, 13) for e in (-1, 1)]; [fill(w, H + hf * 130 + hs * e * 62 + UP * (g * 16 - 14), hf, W.unit(hs * e + UP * 0.25 * g), (11, 12, 66), W.BLUE, PG, 446, 1130) for e in (-1, 1) for g in (-1, 0, 1)]
    # those are the boards, and there are gaps, and you can only see a bit of him
    for n in range(38):
        a = math.tau * n / 38; d = P(math.cos(a), 0, math.sin(a)); 
        for m in range(14):
            y = FY + 40 + 92 * m; R = 760; q = d * R + UP * y; op = d[2] < -0.5 and y > -420
            if (n % 3 == 2 and m % 7 not in (0, 6)) or op or np.linalg.norm(q) > 1100: continue
            fill(w, q, d, UP, (math.tau * R / 38 * 0.88, 15, 88), W.BLUE if m % 7 == 6 else WOOD if (n + m // 3) % 4 else FARM, "he was in behind the boards and you could hear him", 446, 1130)
    for y in (-396, ): [fill(w, P(math.cos(a) * 760, y, math.sin(a) * 760), P(math.cos(a), 0, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (40, 62, 110), W.BLUE if n % 4 == 0 else WOOD, "they put a biscuit up on the beam for him", 446, 1130) for n in range(16) for a in [math.radians(-150 + 8 * n)]]
    for (deg, C, k_) in ((-122, FARM, 0), (-98, GEF, 1), (-74, FARM, 0)): a = math.radians(deg); disc(P(math.cos(a) * 760, -330, math.sin(a) * 760), UP, 48, C, "they put a biscuit up on the beam for him", 26, 24, lambda t: W.BLUE if t < 0.4 else C)
    # that is the mum and the dad and that is Voirrey, and that is Mona, she can smell him
    for (i, (x, z, C, k)) in enumerate(((-430, -520, FARM, 1.8), (430, -520, WOOD, 1.7), (110, -640, GEF, 1.3))):
        c = P(x, FY + 100, z); f = W.unit(P(-x * 0.6, 0.0, -400 - z + 0.0)); f = W.unit(P(-0.8 if x > 200 else 0.8 if x < -200 else -0.2, 0, -0.35)); sit(w, c, f, C, k, ((0.8, 2.5), (1.0, 1.4)), "they were having their tea and it said something"); h = c + UP * 124 * k; hd(h, 27 * k + 6, W.unit(f + UP * 0.5), W.BLUE, (WOOD, FARM, WOOD)[i], "they were having their tea and it said something", i > 0); [fill(w, c - UP * (26 + 0 * g) + P(0, 0, 0), UP, X, (110, 34, 110), W.BLUE if g else WOOD, "they were having their tea and it said something", 446, 1130) for g in range(1)]; [rod(c + P(e * 40, -40, g * 40), c + P(e * 40, -100, g * 40), 20, WOOD, "they were having their tea and it said something", 40) for e in (-1, 1) for g in (-1, 1)]
    for r in range(4): R = 40 + 74 * r; k = max(5, round(math.tau * R / 78)); [fill(w, q, UP, P(math.cos(a), 0, math.sin(a)), (math.tau * R / k * 0.9, 20, 68), W.BLUE if (n + r) % 5 == 0 else FARM, "and that is the table, he had the crumbs off it", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY + 190, -440 + math.sin(a) * R * 0.8)] if np.linalg.norm(q) > 474]
    beast(w, P(-140, FY + 84, -760), UP, W.unit(P(-0.8, 0, -0.3)), WOOD, 1.25, legs=52, neck=(50, 56), ears=34, nose=44, tail=((-20, 40), (-10, 70)), part="that is Mona, she did not like it at all")
    # and that is the bus, and he is underneath, he is going to town
    o = P(560, FY + 180, 430); [fill(w, o + P((i - 3) * 88, 84 * m, e * 110), P(0, 0, e), UP, (84, 17, 79), W.BLUE if m == 1 and i % 2 else FARM, "he went to town underneath the bus and he came back", 446, 1130) for i in range(7) for m in range(3) for e in (-1, 1) if np.linalg.norm(o + P((i - 3) * 88, 84 * m, e * 110)) < 1090]; [fill(w, o + P((i - 3) * 88, 200, (j_ - 0.5) * 100), UP, X, (95, 17, 84), W.BLUE if (i + j_) % 3 == 0 else FARM, "he went to town underneath the bus and he came back", 446, 1130) for i in range(7) for j_ in range(2) if np.linalg.norm(o + P((i - 3) * 88, 200, (j_ - 0.5) * 100)) < 1090]
    # that is what he says, it comes out of all of the walls
    for i in range(20): a = i * W.GOLDEN; y = 330 + 330 * ((i * 0.618) % 1); R = min(620, math.sqrt(1050 ** 2 - y * y)); q = P(math.cos(a) * R, y, math.sin(a) * R); d = P(math.cos(a), 0, math.sin(a)); T = P(-math.sin(a), 0, math.cos(a)); [fill(w, q + (T * math.cos(b) + UP * math.sin(b)) * (30 + 32 * g), d, -T * math.sin(b) + UP * math.cos(b), (14, 14, (30 + 32 * g) * 0.7), (GEF, W.BLUE, FARM)[(g + i) % 3], "it knew what the bus man had said and it told them", 446, 1130) for g in range(3) for b in (-0.7, 0, 0.7)]
    for r in range(9): R = 50 + 86 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, UP, X, (82, 12, math.tau * R / k * 0.86), W.BLUE if (n * 2 + r) % 9 == 0 else GEF if (n + r) % 2 else WOOD, "it was a farm on a hill and it was windy", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY, math.sin(a) * R)] if np.linalg.norm(q) < 1108]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he said that he was extra extra clever", "that is Mona, she did not like it at all", "they were having their tea and it said something", "they put a biscuit up on the beam for him")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "wall": eye([-150, 450, -1950], [0, -60, 0], 72),
    "tea": eye([200, -150, -1850], [0, -560, -560], 46),
    "him": eye([-750, 550, -1500], [-300, 120, -350], 48),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Neurons", "cytoplasm": ("Ash", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Hops", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Mass", 4), ("Silverfish", "Time", 5), ("Corgi", "Charge", 4), ("Gallus", "Space", 4), ("Meleagris", "Time", 4))]
HIVES = []
