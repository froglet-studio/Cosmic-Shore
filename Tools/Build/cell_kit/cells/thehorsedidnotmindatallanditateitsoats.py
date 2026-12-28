"""It is a balloon and it has got a horse on it, and there is a man on the horse.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thehorsedidnotmindatallanditateitsoats"
SEED = 3747
NAME = "He Went Up on the Horse and the Horse Looked at the View"
DESCRIPTION = "In Paris they had got used to balloons. And there was one every Sunday, and people did not look up. So he said, I will take my horse. And they made a sort of a table and they hung it underneath, and the horse got on. And he got on the horse. And it was a white one and it had ribbons in its tail. And they let go. And it went up over the houses, and everybody on the roofs waved. And it had its legs straight down, and its ears were going round. And there was a dog under a window, and it looked up, and it lay down again. And the man had a bag of oats, and he leaned forward and gave it some, up there by the clouds. And it had a bit of a nose bleed, and it did not mind. And they came down in a field, and there was another horse in it, and that horse has not got over it. And the police said that there was not to be any more of it. So he took a bull up, with a lady on, and she was being Europa. And they said that there was not to be any of that either. And there was a man who went up standing on the top of a horse, and he had wings on. And after that they had one with a donkey, and the donkey would not. It lay down on its back. It had got its feet in the air. And there is a picture of it, and it looks quite happy, and it is going over the cathedral."
SUBJECT = "Pierre Testu-Brissy and the Poitevins' equestrian balloon ascents in Paris, a man on horseback under a balloon."
ORIGIN = {
    "maker": "a man in Paris, where nobody looked up any more",
    "today": "it has its legs straight down and its ears are going round",
    "needs": "a bag of oats",
}
BALLOON, HORSE, PARIS = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # it was a balloon, and you can see in at the front of it, and it goes in to a neck at the bottom
    K = 20
    for n in range(K):
        a = math.tau * (n + 0.5) / K - math.pi / 2; o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); front = o[2] < -0.72
        def prof(z): p_ = math.radians(88 - 168 * z); rr = 690 * math.cos(p_) if p_ > -0.5 else max(150, 690 * math.cos(p_) * (1 - 0.42 * ((-p_ - 0.5) / 0.9))); return rr, 120 + 690 * math.sin(p_) * (1 if p_ > 0 else 0.92)
        for m in range(15):
            if front and 3 < m < 14: continue
            (r0, y0), (r1, y1) = prof(m / 15), prof((m + 1) / 15); A = o * r0 + UP * y0; B = o * r1 + UP * y1; u = W.unit(B - A); nn = np.cross(t, u); nn = nn if nn @ (A + B - UP * 240) > 0 else -nn; wd = math.tau * (r0 + r1) / 2 / K * 0.92
            C_ = BALLOON if n % 2 else HORSE if m in (6, 7) else PARIS
            fill(w, (A + B) / 2, nn, u, (wd, 11, np.linalg.norm(B - A) * 0.93), W.BLUE if m == 5 or m == 8 else C_, "there was one every Sunday", 446, 1130) if wd > 14 else None
    [fill(w, P(math.cos(v), 0, math.sin(v)) * 300 - UP * 500, P(math.cos(v), 0, math.sin(v)), P(-math.sin(v), 0, math.cos(v)), (26, 30, 72), W.BLUE if n % 3 == 0 else BALLOON, "there was one every Sunday", 446, 1130) for n, v in enumerate(np.linspace(0, math.tau, 24, endpoint=False))]
    # they hung a table underneath and the horse got on
    c = P(0, -520, -640); [fill(w, c + P(66 * i, 0, 66 * j_), UP, X, (62, 18, 62), W.BLUE if abs(i) == 4 or abs(j_) == 2 else BALLOON if (i + j_) % 2 else PARIS, "a table and the horse got on", 446, 1130) for i in range(-4, 5) for j_ in range(-2, 3)]
    for i in (-1, 1): [rod(c + P(270 * i, 10, 130 * j_), P(230 * i, -440, -200 + 60 * j_) if j_ > 0 else P(330 * i, 60, -590), 9, W.BLUE, "a table and the horse got on", 48) for j_ in (-1, 1)]
    f = W.unit(P(-0.93, 0, -0.36)); s_ = np.cross(UP, f); beast(w, c + UP * 12, UP, f, HORSE, 1.5, neck=(60, 96), ears=30, nose=50, part="the horse did not mind at all", trim=W.BLUE); hh = c + f * 1.5 * 132 + UP * 1.5 * 214
    [fill(w, c + UP * (1.5 * 214 - 24 * m) + f * (1.5 * 104 - 22 * m), W.unit(-f + UP * 0.5), W.unit(UP - f * 0.8), (14, 40, 30), BALLOON, "the horse did not mind at all", 446, 1130) for m in range(5)]; tube(w, [c - f * 142 + UP * 172, c - f * 190 + UP * 130, c - f * 200 + UP * 40], [17, 24, 9], BALLOON, "the horse did not mind at all", 7, 34)
    q = c + UP * 196 - f * 4; tube(w, [q, q + UP * 74, q + UP * 128], [40, 50, 34], PARIS, "he got on the horse", 10, 34, lambda t_, k: W.BLUE if k == 0 else PARIS); h = q + UP * 178 + f * 6; hd(h, 48, W.unit(f - Z * 0.4), W.BLUE, PARIS, "he got on the horse"); tube(w, [h + UP * 34, h + UP * 44, h + UP * 124], [70, 40, 46], BALLOON, "he got on the horse", 8, 34, lambda t_, k: W.BLUE if 0.3 < t_ < 0.55 else BALLOON)
    for e in (-1, 1): tube(w, [q + UP * 6 + s_ * 40 * e, q - UP * 40 + s_ * 84 * e + f * 34, q - UP * 130 + s_ * 88 * e + f * 14], [25, 23, 18], W.BLUE, "he got on the horse", 7, 34); tube(w, [q + UP * 116 + s_ * 46 * e, q + UP * 90 + s_ * 70 * e + f * 60, q + UP * (110 if e > 0 else 210) + s_ * 50 * e + f * (120 if e > 0 else 70)], [18, 16, 14], PARIS, "he got on the horse", 6, 32)
    # so he took a bull up with a lady on, and there was a donkey, and the donkey would not
    for n, (x, y, z, C_) in enumerate(((-890, 330, -240, HORSE), (890, 270, -220, PARIS))):
        b = P(x, y, z); ball(b, P(130, 146, 130), C_, "there was not to be any of that either", 44, 12, lambda q_: W.BLUE if abs(math.sin(3 * math.atan2(q_[2], q_[0]))) < 0.28 else C_); d = b - UP * 310; g = W.unit(P(-x, 0, -300)); [rod(b - UP * 110 + X * 70 * e, d + X * 80 * e + UP * (100 if n == 0 else 10), 7, W.BLUE, "there was not to be any of that either", 44) for e in (-1, 1)]; [fill(w, d + P(46 * i, 0, 46 * j_), UP, X, (43, 12, 43), BALLOON, "there was not to be any of that either", 446, 1130) for i in range(-2, 3) for j_ in (-1, 0, 1)]
        if n == 0: beast(w, d + UP * 8, UP, g, BALLOON, 0.82, neck=(64, 40), ears=26, nose=42, part="a bull with a lady on", trim=W.BLUE); man(w, d + UP * 100, UP, g, PARIS, 0.8, ((0.6, 2.5), (0.5, 0.8)), 0.0, part="a bull with a lady on"); hd(d + UP * 257, 30, g, W.BLUE, HORSE, "a bull with a lady on", long=1)
        else: beast(w, d + UP * 150, -UP, g, HORSE, 0.82, neck=(64, 40), ears=56, nose=42, part="and the donkey would not", trim=W.BLUE)
    # it went up over the houses, and everybody on the roofs waved
    for r in range(2):
        for n in range(26 + 6 * r):
            a = math.tau * (n + 0.5 * r) / (26 + 6 * r); o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); H = 90 + 44 * ((n * 5 + r) % 4); q = o * (560 + 190 * r) - UP * 900; C_ = (PARIS, W.BLUE, PARIS, BALLOON)[(n + r) % 4]
            if np.linalg.norm(q) > 1110: continue
            [fill(w, q + UP * 46 * (m + 0.5) - o * 44, -o, UP, (96, 13, 43), W.BLUE if m % 2 else C_, "up over the houses", 446, 1130) for m in range(round(H / 46))]; [fill(w, q + UP * (H + 20) - o * 26 * e, W.unit(UP - o * 0.8 * e), t, (60, 11, 98), HORSE if (n + r) % 3 else PARIS, "up over the houses", 446, 1130) for e in (-1, 1)]
            if n % 4 == 1: man(w, q + UP * (H + 44), UP, -o, BALLOON, 0.62, ((0.6, 2.6), (0.6, 2.5)), 0.0, part="everybody on the roofs waved")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the horse did not mind at all", "he got on the horse", "a bull with a lady on", "and the donkey would not")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "horse": eye([-200, -200, -1750], [0, -330, -640], 48),
    "bull": eye([-300, 200, -1600], [-860, 160, -240], 46),
    "donkey": eye([300, 200, -1600], [860, 110, -220], 46),
}
PARTS = {"nucleus": "Molecule", "membrane": "Kites", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Teasel", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Midge", "Space", 5), ("Lacewing", "Time", 4), ("Flyingfish", "Charge", 5), ("Sagittarius", "Mass", 4), ("Owlfly", "Mass", 4))]
HIVES = []
