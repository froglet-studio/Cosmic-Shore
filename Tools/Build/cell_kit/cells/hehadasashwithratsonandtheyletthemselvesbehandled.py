"""They are looking out of his sash.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadasashwithratsonandtheyletthemselvesbehandled"
SEED = 3814
NAME = "He Had Rats on His Belt and He Bred the Pretty Ones"
DESCRIPTION = "It is a man in a red waistcoat and he is all over rats. Jack Black, in London. It was in about 1850, and he caught rats for the Queen, or he said that he did, and he had it written on his cart. And he had made himself a uniform, because nobody else was going to. He had white trousers, and a green coat, and a big leather belt right across him, and there were two rats on it and a crown, and he had made them himself out of his wife's saucepans. She did not know until she went to do the potatoes. And he used to stand in the street with a cage, and he put his hand in, and they ran up his arm and sat on his shoulder and washed. He had been bitten a great many times and he nearly died of it, twice, and he said that it was the best thing to have some stout. And if he caught one that was a funny colour, a white one or a spotty one, he did not kill it. He took it home. And he sold them to young ladies, to keep in a squirrel cage. All the pet rats come from him, or a good many of them do."
SUBJECT = "jack black, rat catcher to queen victoria, his sash with cast metal rats, and the first fancy pet rats"
ORIGIN = {
    "maker": "a man who had asked nobody",
    "today": "it goes right round, and there is a crown on it",
    "needs": "your hand, he will not bite, he has had his dinner",
}
RATS, CAGE, COAT = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # it was a big belt with rats on, and it goes right round the core
    ax = W.unit(P(0.55, 0.78, -0.30)); u_, v_ = W.tangent_pair(ax); R0 = 680; NN = 46
    def on(a, r=R0, up=0.0): return (u_ * math.cos(a) + v_ * math.sin(a)) * r + ax * up
    for n in range(NN):
        a = math.tau * n / NN; o = u_ * math.cos(a) + v_ * math.sin(a); t_ = -u_ * math.sin(a) + v_ * math.cos(a); L = math.tau * R0 / NN * 0.92
        for j_ in (-1, 0, 1): fill(w, o * R0 + ax * 74 * j_, o, t_, (70, 13, L), W.BLUE if n % 6 == 0 and j_ == 0 else COAT, "there was a big leather belt right across him", 446, 1130)
        for e in (-1, 1): fill(w, o * (R0 + 14) + ax * 122 * e, o, t_, (20, 18, L), W.BLUE if n % 2 else CAGE, "there was a big leather belt right across him", 446, 1130)
    def rat(c, up, f, k, C_, part):
        f = W.unit(f - up * (f @ up)); s_ = np.cross(up, f); tube(w, [c - f * 70 * k + up * 30 * k, c - f * 20 * k + up * 44 * k, c + f * 40 * k + up * 38 * k, c + f * 92 * k + up * 30 * k, c + f * 122 * k + up * 24 * k], [20 * k, 40 * k, 34 * k, 22 * k, 8 * k], C_, part, 9, 30 * k + 6, lambda t, q: W.BLUE if q % 9 == 4 else C_, th=9); [disc(c + f * 66 * k + up * 62 * k + s_ * 22 * e * k, W.unit(f + s_ * 0.6 * e + up * 0.4), 19 * k, C_, part, 14, 9) for e in (-1, 1)]; [fill(w, c + f * 96 * k + up * 42 * k + s_ * 15 * e * k, W.unit(s_ * e + up * 0.5), f, (9, 9, 10), W.BLUE, part, 446, 1130) for e in (-1, 1)]; tube(w, [c - f * 76 * k + up * 26 * k, c - f * 130 * k + up * 16 * k + s_ * 24 * k, c - f * 180 * k + up * 22 * k - s_ * 16 * k, c - f * 226 * k + up * 40 * k], [8, 7, 6, 5], C_, part, 4, 32); [fill(w, c + f * (p_ * 44 - 6) * k + s_ * 26 * e * k + up * 9 * k, up, f, (15 * k, 13, 30 * k), W.BLUE, part, 446, 1130) for p_ in (-1, 1) for e in (-1, 1)]
    for n in range(9):
        a = math.tau * (n + 0.3) / 9; o = u_ * math.cos(a) + v_ * math.sin(a); t_ = -u_ * math.sin(a) + v_ * math.cos(a); rat(o * (R0 + 14), o, t_ * (1 if n % 3 else -1) + ax * 0.35 * math.sin(3 * n), 1.12, RATS, "there were rats on it and he had made them out of his wife's saucepans")
    a = min(np.linspace(0, math.tau, 200), key=lambda q: on(q)[2] + 0.4 * abs(on(q)[0])); o = u_ * math.cos(a) + v_ * math.sin(a); t_ = -u_ * math.sin(a) + v_ * math.cos(a); uu = ax; q0 = o * (R0 + 40); [fill(w, q0 + t_ * 38 * i - uu * 46, o, t_, (35, 20, 30), CAGE, "and a crown", 446, 1130) for i in (-2, -1, 0, 1, 2)]; [fill(w, q0 + t_ * 38 * i + uu * (0 if i % 2 else 14), o, uu, (62 if i % 2 else 88, 16, 18), CAGE, "and a crown", 446, 1130) for i in (-2, -1, 0, 1, 2)]; [ball(q0 + t_ * 38 * i + uu * (42 if i % 2 else 70), 14, W.BLUE, "and a crown", 12, 9) for i in (-2, -1, 0, 1, 2)]
    # he stood in the street with his cage and he put his hand in, and they ran up his arm
    c = P(110, -600, -560)
    for i in range(18):
        v = math.tau * i / 18; tube(w, [c + P(math.cos(v) * 150, 0, math.sin(v) * 150), c + P(math.cos(v) * 150, 130, math.sin(v) * 150), c + P(math.cos(v) * 104, 214, math.sin(v) * 104), c + P(math.cos(v) * 20, 252, math.sin(v) * 20)], [8, 8, 8, 8], CAGE, "he put his hand in the cage", 4, 46)
    for y in (0, 130): [fill(w, c + P(math.cos(v) * 160, y, math.sin(v) * 160), W.unit(P(math.cos(v), 0, math.sin(v))), UP, (22, 13, 52), W.BLUE if i % 3 == 0 else CAGE, "he put his hand in the cage", 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 18, endpoint=False))]
    disc(c - UP * 14, UP, 170, CAGE, "he put his hand in the cage", 44, 13, lambda t: W.BLUE if t < 0.3 else CAGE); [rat(c + P(70 * math.cos(v), 6, 70 * math.sin(v)), UP, P(-math.sin(v), 0, math.cos(v)), 0.62, (RATS, W.BLUE, RATS, RATS)[i], "and he took the funny coloured ones home") for i, v in enumerate((0.4, 2.0, 3.6, 5.2))]
    b = P(-300, -800, -480); g = W.unit(P(0.5, 0, -0.8)); s_ = np.cross(UP, g); man(w, b, UP, g, COAT, 2.05, ((0.8, 1.5), (0.3, 0.4)), 0.3, part="he had made himself a uniform"); h = b + UP * 402; hd(h, 62, g, W.BLUE, CAGE, "he had made himself a uniform"); disc(h + UP * 48, UP, 108, COAT, "he had made himself a uniform", 32, 11); tube(w, [h + UP * 56, h + UP * 128], [60, 68], COAT, "he had made himself a uniform", 11, 38, lambda t, k: CAGE if t < 0.5 else COAT); [fill(w, b + UP * (330 - 21 * i) + g * (62 + 6 * math.sin(i / 3)) + s_ * (52 - 13 * i), g, W.unit(-UP * 21 - s_ * 13), (30, 15, 23), W.BLUE if i % 3 == 0 else CAGE, "he had made himself a uniform", 446, 1130) for i in range(9)]
    arm = b + UP * 310 + s_ * 92; rat(arm + UP * 26, UP, W.unit(-g - s_ * 0.2), 0.5, RATS, "and they ran up his arm and sat on his shoulder"); rat(b + UP * 330 - s_ * 96, UP, g, 0.52, RATS, "and they ran up his arm and sat on his shoulder")
    # a young lady, and she is going to have the white one
    b = P(470, -790, -420); g = W.unit(P(-0.8, 0, -0.5)); s_ = np.cross(UP, g); [[fill(w, b + UP * (26 + 48 * m) + P(math.cos(v), 0, math.sin(v)) * R, W.unit(P(math.cos(v), 0.3, math.sin(v))), UP, (math.tau * R / 11 * 0.88, 11, 45), W.BLUE if m % 3 == 0 else RATS, "he sold them to young ladies", 446, 1130) for v in np.linspace(0, math.tau, 11, endpoint=False)] for m, R in enumerate((128, 116, 98, 76, 54))]; tube(w, [b + UP * 262, b + UP * 340], [42, 58], RATS, "he sold them to young ladies", 9, 38); h = b + UP * 398; hd(h, 48, g, W.BLUE, CAGE, "he sold them to young ladies", True); [tube(w, [b + UP * 324 + s_ * 60 * e, b + UP * 280 + s_ * 74 * e + g * 60, b + UP * 296 + s_ * 26 * e + g * 116], [18, 15, 12], RATS, "he sold them to young ladies", 6, 32) for e in (-1, 1)]; rat(b + UP * 300 + g * 128, UP, -s_, 0.6, W.BLUE, "he sold them to young ladies")
    for r in range(6):
        R = 330 + 118 * r; k = round(math.tau * R / 118)
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; y = -840 if math.sin(a) < 0.1 else -660
            if math.hypot(R, y) < 1100: fill(w, P(math.cos(a) * R, y, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (110, 11, math.tau * R / k * 0.9), W.BLUE if (n * 2 + r) % 7 == 0 else CAGE if (n + r) % 2 else COAT, "he used to stand in the street", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and a crown", "and they ran up his arm and sat on his shoulder", "he had made himself a uniform", "he put his hand in the cage")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "man": eye([-100, -350, -1750], [-130, -560, -500], 46),
    "lady": eye([400, -300, -1650], [360, -580, -480], 42),
    "belt": eye([-900, 700, -1500], [0, 0, 0], 62),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Gaslights", "cytoplasm": ("Grain", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Aphrodita", "Charge", 4), ("LaceBug", "Space", 4), ("Quetzal", "Time", 4), ("Pseudobiceros", "Mass", 4), ("Peafowl", "Charge", 4))]
HIVES = []
