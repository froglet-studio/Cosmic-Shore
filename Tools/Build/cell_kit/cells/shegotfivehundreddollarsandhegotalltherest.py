"""She has made a game, and you are not meant to like it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shegotfivehundreddollarsandhegotalltherest"
SEED = 3809
NAME = "She Wanted to Show Them That It Was Not Fair"
DESCRIPTION = "There was a lady, and she was a typist, and she did not think that it was fair. She thought that a few people had got all the land, and everybody else had to pay them for standing on it. And she wanted people to see. So she made a game. And you went round a board. And there were railways, and there was a poor house, and there was a gaol, and there was a corner with a park. And when you went past the start it said, labour upon mother earth produces wages. And if you landed on somebody then you had to give them your money. And in the end one person had got the lot, and everybody else was sitting there with nothing, and they were cross. And she said, there. You see? And there was another way to do it, and in that one everybody shared, and everybody won. And they played it once. And then they all said, can we do the other one. And they loved it. They loved it when somebody had not got any money. And they drew their own ones, on oil cloth, and they put in the names of their own streets, and it went all over, for thirty years. And a man had a go on one, and he had not got a job, and he coloured it in, and he said that he had thought of it. And it was in all the shops. And he was a millionaire, and that was the only thing that he ever thought of. And they gave her five hundred dollars. And she held up her board in the newspaper. And every Christmas somebody goes under the stairs and cries. And she was quite right."
SUBJECT = "Elizabeth Magie's Landlord's Game of 1904, made to show the unfairness of land monopoly, which became Monopoly."
ORIGIN = {
    "maker": "a lady who was a typist",
    "today": "one of them has got the lot",
    "needs": "a turn, it has been two hours",
}
RENT, BOARD, HOUSES = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # you went round a board, and the core is in the middle of it, where the money is
    ax = W.unit(P(0, 0.8, -0.6)); u_ = X; v_ = np.cross(ax, u_); v_ = v_ if v_[2] > 0 else -v_; C0 = P(0, -130, 60); E = 760; ST = 9
    for sd in range(4):
        d, o = ((u_, -v_), (v_, u_), (-u_, v_), (-v_, -u_))[sd]
        for i in range(ST):
            q = C0 + o * E + d * (-E + 2 * E * (i + 0.5) / ST * 1.0); L = 2 * E / ST
            if np.linalg.norm(q) > 1080: continue
            for j_ in range(3): fill(w, q + o * (-66 + 62 * j_), ax, d, (57, 13, L * 0.92), (HOUSES if (i + sd) % 3 == 0 else RENT if (i + sd) % 3 == 1 else W.BLUE) if j_ == 0 else W.BLUE if i in (0, 4) else BOARD, "you went round a board", 446, 1130)
            if i in (0, 4): fill(w, q + ax * 14, ax, W.unit(d + o), (24, 11, 100), RENT, "when you went past the start it said something", 446, 1130); fill(w, q + ax * 15 + d * 20, ax, W.unit(d - o), (22, 10, 56), HOUSES, "when you went past the start it said something", 446, 1130)
            elif (i * 3 + sd) % 2: 
                for z in (-1, 1): c = q - o * 74 + d * 34 * z; [fill(w, c + ax * 34 + dd * 24, dd, ax, (46, 11, 44), HOUSES, "a few people had got all the land", 446, 1130) for dd in (d, -d, o, -o)]; [fill(w, c + ax * 68 + d * 14 * e, W.unit(d * e + ax), W.unit(o), (40, 10, 58), RENT if z > 0 else W.BLUE, "a few people had got all the land", 446, 1130) for e in (-1, 1)]
    for r in range(3): R = 500 + 74 * r; k = round(math.tau * R / 100); [fill(w, C0 + (u_ * math.cos(a) + v_ * math.sin(a)) * R - ax * 8, ax, -u_ * math.sin(a) + v_ * math.cos(a), (66, 11, math.tau * R / k * 0.9), W.BLUE if n % 5 == 0 else BOARD if r % 2 else HOUSES, "labour upon mother earth produces wages", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if abs(R * math.cos(a)) < E - 130 and abs(R * math.sin(a)) < E - 130]
    # the pieces, there is a boot and there is a hat
    q = C0 - v_ * 760 + u_ * -340 + ax * 20; tube(w, [q, q + ax * 90, q + ax * 170], [38, 32, 38], RENT, "there was a boot and there was a hat", 8, 40, lambda t, k: W.BLUE if t > 0.8 else RENT); fill(w, q + ax * 26 - u_ * 60, ax, u_, (54, 46, 88), RENT, "there was a boot and there was a hat", 446, 1130); q = C0 - v_ * 760 + u_ * 340 + ax * 20; disc(q + ax * 10, ax, 92, HOUSES, "there was a boot and there was a hat", 30, 13); tube(w, [q + ax * 20, q + ax * 130], [54, 58], HOUSES, "there was a boot and there was a hat", 10, 38, lambda t, k: W.BLUE if t < 0.35 else HOUSES)
    for i, (x, h_) in enumerate(((-60, 0), (80, 26))): q = C0 - v_ * 780 + u_ * x + ax * (52 + h_); aa = W.unit(u_ + v_ * (0.4 - 0.8 * i)); bb = np.cross(ax, aa); [fill(w, q + dd * 40, dd, aa if abs(dd @ aa) < 0.5 else bb, (78, 12, 78), W.BLUE, "you went round a board", 446, 1130) for dd in (ax, aa, -aa, bb, -bb)]; [fill(w, q + ax * 50 + aa * 20 * e + bb * 20 * f_, ax, aa, (14, 9, 14), RENT, "you went round a board", 446, 1130) for e in (-1, 1) for f_ in (-1, 1)]
    # she wanted to show them, and she held up her board
    b = P(-520, -900, -480); b = P(-600, -880, -380); g = W.unit(P(0.75, 0, -0.6)); s_ = np.cross(UP, g); [[fill(w, b + UP * (28 + 50 * m) + P(math.cos(v), 0, math.sin(v)) * R, W.unit(P(math.cos(v), 0.3, math.sin(v))), UP, (math.tau * R / 10 * 0.88, 11, 47), W.BLUE if m == 0 else HOUSES, "she wanted to show them that it was not fair", 446, 1130) for v in np.linspace(0, math.tau, 10, endpoint=False)] for m, R in enumerate((104, 92, 78, 62, 48))]; tube(w, [b + UP * 270, b + UP * 350], [42, 58], W.BLUE, "she wanted to show them that it was not fair", 9, 40); h = b + UP * 410; hd(h, 48, g, W.BLUE, BOARD, "she wanted to show them that it was not fair", True); ball(h + UP * 48, P(40, 30, 40), BOARD, "she wanted to show them that it was not fair", 18, 9); [tube(w, [b + UP * 336 + s_ * 62 * e, b + UP * 290 + s_ * 90 * e + g * 60, b + UP * 330 + s_ * 70 * e + g * 130], [19, 16, 13], W.BLUE, "she wanted to show them that it was not fair", 6, 34) for e in (-1, 1)]
    q = b + g * 150 + UP * 300; [fill(w, q + s_ * 48 * i + UP * 48 * j_, W.unit(g + UP * 0.1), UP, (44, 13, 44), W.BLUE if i == 0 and j_ == 0 else (RENT, BOARD, HOUSES)[(i + 2 * j_) % 3] if abs(i) + abs(j_) == 2 else BOARD, "she held up her board", 446, 1130) for i in (-1, 0, 1) for j_ in (-1, 0, 1)]
    # one person had got the lot, and everybody else was sitting there with nothing
    b = P(390, -890, -450); g = W.unit(P(-0.3, 0, -1)); sit(w, b + UP * 60, g, RENT, 1.8, ((1.0, 2.5), (1.0, 2.5)), "one person had got the lot"); h = b + UP * 288; hd(h, 54, g, W.BLUE, BOARD, "one person had got the lot"); tube(w, [h + UP * 40, h + UP * 52, h + UP * 150], [84, 52, 55], BOARD, "one person had got the lot", 10, 36, lambda t, k: W.BLUE if 0.25 < t < 0.45 else BOARD)
    for i in range(6): c = b + P(-190 + 74 * (i % 6), 10, -90 - 20 * (i % 2)); [fill(w, c + UP * 17 * m + X * 3 * math.sin(2 * m + i), UP, W.unit(X + Z * 0.12 * math.sin(m)), (44, 13, 74), W.BLUE if m % 3 == 2 else HOUSES if i % 2 else RENT, "one person had got the lot", 446, 1130) for m in range(2 + (i * 5) % 5) if np.linalg.norm(c + UP * 17 * m) < 1090]
    for n, (x, z, C_) in enumerate(((-190, -540, BOARD), (10, -450, HOUSES), (590, -170, BOARD))): b = P(x, -905, z); g = W.unit(P(-0.1 * n, 0, -1)); sit(w, b + UP * 50, g, C_, 1.25, ((0.9, 0.7), (0.9, 0.7)), "everybody else was sitting there with nothing"); hd(b + UP * 202, 40, W.unit(g - UP * 0.5), W.BLUE, C_, "everybody else was sitting there with nothing", n == 1)
    for r in range(4): R = 470 + 122 * r; k = round(math.tau * R / 122); [fill(w, P(math.cos(a) * R, -915, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (116, 10, math.tau * R / k * 0.92), W.BLUE if (n + r) % 5 == 0 else (HOUSES, RENT)[r % 2], "somebody goes under the stairs and cries", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 915) < 1112]
    for i in range(30): a = i * 2.39996; R = 540 + 440 * ((i * 0.7549) % 1); q = P(math.cos(a) * R, 330 + 560 * ((i * 0.5698) % 1), math.sin(a) * R); (fill(w, q, W.unit(P(math.sin(2 * i), 0.7, math.cos(3 * i))), W.tangent_pair(W.unit(P(math.sin(2 * i), 0.7, math.cos(3 * i))))[0], (44, 9, 84), (W.BLUE, HOUSES, RENT)[i % 3], "you had to give them your money", 446, 1130) if 540 < np.linalg.norm(q) < 1080 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she wanted to show them that it was not fair", "she held up her board", "one person had got the lot", "there was a boot and there was a hat")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "lady": eye([-450, -350, -1650], [-540, -600, -380], 44),
    "lot": eye([350, -450, -1700], [340, -720, -540], 46),
    "board": eye([-300, 1000, -1500], [0, -120, 0], 64),
}
PARTS = {"nucleus": "Dice", "membrane": "Pendulums", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("PeacockSpider", "Mass", 4), ("Zebra", "Charge", 2), ("Elephant", "Mass", 1), ("Lyrebird", "Space", 4), ("Lion", "Mass", 2))]
HIVES = []
