"""He has got somebody else's hat on.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "heatewithhishandsandhelikedthegarden"
SEED = 3834
NAME = "They Put Him in a Green Suit and He Slept on the Floor"
DESCRIPTION = "It is a boy and he is in the corner of a picture. Peter. They found him in a field in Germany, in 1725, and he was about twelve, and he had been living in a wood, and he ate leaves. He did not say anything. And the King was on his holidays there, he was King of England but he was German, and they sat him down to dinner with a napkin. And he did not want the bread. He wanted the beans, raw, and he ate them with his hands, and he put his face in the dish. And the King thought that he was very funny. And they took him home to London, to the palace. And they put him in a green suit with red stockings, and it was hard work to get it on him. And he would not have a bed. He went round all the dukes and he looked in their pockets, and if there was a nut he had it. And he kissed people. He put on somebody's hat in front of the King. And they had a clever man to teach him, and he learned two things, and they were Peter and King George. And then they got tired of it. And a farmer had him, and he lived there until he was an old man, and he liked the fire, and he liked music, and he used to stand and look at the stars. He had a collar on, with his address."
SUBJECT = "peter the wild boy of hamelin at the court of george i, painted by william kent on the king's staircase at kensington palace"
ORIGIN = {
    "maker": "a boy they found in a field, who had come to the palace",
    "today": "he has got somebody's hat on in front of the King",
    "needs": "some beans, raw, and no plate",
}
HAIR, HAT, COURT = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    def on(x_, y_, R): return W.unit(P(math.sin(x_) * math.cos(y_), math.sin(y_), -math.cos(x_) * math.cos(y_))) * R
    def pat(x_, y_, s_, th, R, col, part, tilt=0.0):
        q = on(x_, y_, R); n = W.unit(q); a = W.unit(np.cross(UP, n)); a = W.unit(a * math.cos(tilt) + np.cross(n, a) * math.sin(tilt)); fill(w, q, n, a, (s_[0], th, s_[1]), col, part, 446, 1130)
    # it is somebody else's hat and it has got three corners
    tl = W.unit(P(0.20, 1, -0.10)); a0 = W.unit(np.cross(tl, Z)); b0 = np.cross(a0, tl)
    for n in range(48):
        a = math.tau * n / 48; d = a0 * math.cos(a) + b0 * math.sin(a); t_ = W.unit(np.cross(tl, d)); cn = 0.5 + 0.5 * math.cos(3 * (a - math.pi / 2)); R = 540 + 210 * cn ** 1.5
        for m in range(4): q = d * (R - 34 * m * 0 + 6 * m) + tl * (232 + 56 * m * (1.25 - 0.55 * cn)); (fill(w, q, W.unit(d - tl * 0.15), t_, (52 * (1.25 - 0.55 * cn), 14, math.tau * R / 48 * 0.94), W.BLUE if m == 3 else HAT, "it was somebody's hat", 446, 1130) if np.linalg.norm(q) < 1120 else None)
        for m in range(2): R2 = R - 62 * (m + 0.6); q = d * R2 + tl * 220; (fill(w, q, tl, t_, (58, 12, math.tau * R2 / 48 * 0.92), HAT, "it was somebody's hat", 446, 1130) if R2 > 440 else None)
    for m in range(6):
        ph = 0.62 + 0.17 * m; R = 480 * math.cos(ph * 0.94); k = max(6, round(math.tau * R / 70)); [fill(w, (a0 * math.cos(a) + b0 * math.sin(a)) * R + tl * (150 + 430 * math.sin(ph)), W.unit((a0 * math.cos(a) + b0 * math.sin(a)) * math.cos(ph) + tl * math.sin(ph)), W.unit(-a0 * math.sin(a) + b0 * math.cos(a)), (80, 13, math.tau * R / k * 0.9), W.BLUE if m == 0 else HAT, "it was somebody's hat", 446, 1130) for a in [math.tau * (n + 0.5 * (m % 2)) / k for n in range(k)]]
    # his hair has never been brushed, and there are leaves in it
    for i in range(96):
        a = -math.pi * 0.5 + (0.62 + (math.tau - 1.24) * ((i * 0.618) % 1)); u = (i * 0.7549) % 1; y0 = 230 - 420 * u; d = P(math.cos(a), 0, math.sin(a)); R0 = math.sqrt(max(446 ** 2 - y0 * y0, 0)) + 10; c = d * R0 + UP * y0
        s_ = P(-d[2], 0, d[0]) * (1 if i % 2 else -1); tube(w, [c, c + d * 70 - UP * 40 + s_ * 30, c + d * 120 - UP * 110 + s_ * 80, c + d * 100 - UP * 180 + s_ * 40], [21, 19, 15, 9], HAIR, "his hair had never been brushed", 4, 52, lambda t, k: W.BLUE if k == 0 and t < 0.5 else HAIR)
        (fill(w, c + d * 126 - UP * 90, W.unit(d + UP * 0.3), W.unit(UP - d * 0.3), (34, 9, 62), COURT, "he had been living in a wood", 446, 1130) if i % 4 == 0 else None)
    # his eyes, and he is looking sideways, and he is grinning
    for e in (-1, 1):
        for i in range(12): a = math.tau * i / 12; pat(e * 0.36 + 0.17 * math.cos(a), 0.08 + 0.19 * math.sin(a), (30, 40), 28, 506, COURT, "he was looking in your pocket", a + math.pi / 2)
        for i in range(7): a = math.tau * i / 6; pat(e * 0.36 + 0.055 + (0.055 * math.cos(a) if i else 0), 0.05 + (0.05 * math.sin(a) if i else 0), (40, 36), 30, 512, HAIR, "he was looking in your pocket", 0)
    for i in range(17): u = i / 8 - 1; pat(0.52 * u, -0.42 + 0.20 * u * u, (40, 34), 32, 506, COURT, "he was grinning", math.atan(0.77 * u)); (pat(0.42 * u, -0.33 + 0.10 * u * u, (44, 27), 26, 500, HAIR, "he was grinning", 0) if abs(u) < 0.9 and i % 2 else None)
    for i in range(5): a = 0.6 + 0.5 * i; pat(0.02 + 0.07 * math.cos(-a), -0.10 + 0.06 * math.sin(-a), (28, 34), 32, 520, HAIR, "he was grinning", 0)
    # he has got a collar with his address on it
    for n in range(34): a = math.tau * n / 34; d = P(math.cos(a), 0, math.sin(a)); [fill(w, d * 330 + UP * (-452 - 30 * m), W.unit(d - UP * 0.4), P(-d[2], 0, d[0]), (27, 18, 57), W.BLUE if m == 1 and n % 3 == 0 else HAT, "he had a collar with his address on", 446, 1130) for m in range(3)]
    disc(P(0, -560, -392), W.unit(P(0, 0.1, -1)), 92, W.BLUE, "he had a collar with his address on", 30, 16, lambda t: HAT if t > 0.72 else W.BLUE); 
    # down there is the King, and his dinner, and there is somebody under it
    FY = -800
    for r in range(6):
        R = 90 + 118 * r; k = max(8, round(math.tau * R / 118))
        for n in range(k): a = math.tau * (n + 0.5 * (r % 2)) / k; q = P(math.cos(a) * R, FY, math.sin(a) * R - 120); (fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (112, 10, math.tau * R / k * 0.93), W.BLUE if (n + r) % 5 == 0 else COURT, "it was the palace", 446, 1130) if np.linalg.norm(q) < 1130 else None)
    for i in range(12): [fill(w, P(-330 + 60 * i, FY + 118, -500 + 56 * j_), UP, X, (53, 14, 57), W.BLUE if (i + j_) % 2 else COURT, "they sat him down to dinner", 446, 1130) for j_ in range(3)]; fill(w, P(-330 + 60 * i, FY + 84, -532), -Z, UP, (57, 9, 56), W.BLUE if i % 2 else COURT, "they sat him down to dinner", 446, 1130)
    for x in (-250, 0, 250): disc(P(x, FY + 134, -480), UP, 58, HAT, "there were beans", 26, 9); [ball(P(x + 26 * math.cos(2.4 * i), FY + 150 + 2 * i, -480 + 26 * math.sin(2.4 * i)), P(12, 9, 12), HAIR, "there were beans", 11, 6) for i in range(6)]
    k0 = P(0, FY, -300); sit(w, k0 + UP * 70, -Z, HAT, 1.7, ((1.2, 1.5), (1.4, 1.7)), "the King thought that he was very funny"); h = k0 + UP * 277; hd(h, 46, W.unit(P(-0.2, -0.1, -1)), W.BLUE, W.BLUE, "the King thought that he was very funny", True); [fill(w, h + UP * 58 + P(math.cos(a), 0, math.sin(a)) * 32, P(math.cos(a), 0, math.sin(a)), UP, (17, 12, 40), HAT, "the King thought that he was very funny", 446, 1130) for a in [math.tau * n / 9 for n in range(9)]]
    p0 = P(-430, FY + 8, -560); man(w, p0, W.unit(P(0.55, 0.75, 0)), W.unit(P(1, -0.4, -0.3)), HAIR, 1.05, ((2.2, 0.8), (2.2, 1.0)), 0.6, part="he put his face in the dish")
    for i, (x, z) in enumerate(((430, -480), (560, -340), (-600, -330))): c = P(x, FY + 8, z); man(w, c, UP, W.unit(P(-x, 0, -500)), HAT if i % 2 else COURT, 1.25, ((0.8, 1.6), (0.5, 0.6)), 0.1, part="he went round all the dukes"); hd(c + UP * 245, 34, W.unit(P(-x, 0, -500)), W.BLUE, W.BLUE, "he went round all the dukes", True)
    man(w, P(350, FY + 8, -400), W.unit(P(0.3, 1, 0)), W.unit(P(1, 0, -0.5)), HAIR, 0.85, ((1.9, 1.0), (1.8, 0.9)), 0.4, part="if there was a nut he had it")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was looking in your pocket", "he was grinning", "he had a collar with his address on", "it was somebody's hat", "he put his face in the dish", "the King thought that he was very funny", "they sat him down to dinner")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "boy": eye([-200, 60, -1750], [0, 60, 0], 56),
    "dinner": eye([-100, -350, -1650], [0, -700, -400], 48),
    "hat": eye([1100, 900, -1200], [0, 250, 0], 54),
}
PARTS = {"nucleus": "Druse", "membrane": "Chandeliers", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Fritillary", "element": "Mass", "count": 4, "cap": 5, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Meleagris", "Charge", 4), ("Pteridophora", "Space", 4), ("Sloth", "Mass", 2), ("Tarsier", "Time", 4), ("LaceBug", "Charge", 4))]
HIVES = []
