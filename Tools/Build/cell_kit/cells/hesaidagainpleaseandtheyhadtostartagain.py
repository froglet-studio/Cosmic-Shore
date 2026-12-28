"""There is a king on a boat and there is a band on another boat.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaidagainpleaseandtheyhadtostartagain"
SEED = 3783
NAME = "He Liked It So Much That They Had to Do It Three Times"
DESCRIPTION = "There was a king, and he was from Germany, and he did not say much, and people were not sure about him. And his son had better parties. So somebody said, you want to go on the river. And they got a barge, and it was gold, and he sat on it. And it was a warm night, in July, and the tide was coming in, so nobody had to row. And there was another barge next to it, and there were fifty men on it, and they all had an instrument, and they had not got anywhere to put their elbows. And there was a man with a big wig, and he had written it. And it had horns in it. And everybody who had a boat came out in it, and there were so many that you could not see the river, you could have walked over. And it went across the water, and it was lovely. And it was an hour. And they got to the end and they put their things down. And the king said, again. And they did it again. And they got to Chelsea, and he got out, and he had his supper, and they sat in the boat. And one of them had a pie. And at three o'clock in the morning he came down the steps, and he got in. And he said, again, please. And the trumpets had gone all wobbly, and it was getting light, and a man on the big fiddle was asleep, and he was still playing. And it was half past four when they got home. And everybody had seen him. And they thought that he was not so bad. And he hummed it on the stairs."
SUBJECT = "George Frideric Handel's Water Music, first played for King George I on the Thames on 17 July 1717."
ORIGIN = {
    "maker": "a man with a big wig, and fifty men with nowhere to put their elbows",
    "today": "it is three o'clock in the morning and they have got to the end",
    "needs": "a cushion for the big fiddle",
}
BAND, RIVER, HORN = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # it had horns in it, and the core is in the middle of one
    pts = [P(math.cos(v) * R, math.sin(v) * R + 90, -20 + 60 * (v / math.tau - 0.5)) for v, R in ((v, 560 + 44 * v / math.tau) for v in np.linspace(-2.2, -2.2 + math.tau * 1.0, 30))]
    tube(w, pts, [46 + 0.6 * i for i in range(30)], HORN, "it had horns in it", 11, 62, lambda t, k: W.BLUE if k % 5 == 2 else HORN)
    e = pts[-1]; bl = [e, e + P(120, -130, -60), e + P(300, -200, -120), e + P(440, -190, -190), e + P(530, -160, -250)]; 
    bl = [P(-350, -400, 10), P(-150, -520, -60), P(120, -530, -130), P(360, -440, -210), P(520, -330, -280)]; tube(w, bl, [62, 74, 100, 150, 250], HORN, "it had horns in it", 17, 58, lambda t, k: W.BLUE if t > 0.93 else BAND if t > 0.86 else HORN)
    tube(w, [P(-560, 420, -40), P(-760, 560, -120), P(-880, 640, -190)], [36, 26, 20], HORN, "it had horns in it", 8, 48); disc(P(-896, 650, -200), P(-0.8, 0.5, -0.4), 44, W.BLUE, "it had horns in it", 24, 11)
    for i in range(3): c = P(-90 + 90 * i, 600, -60); tube(w, [c, c + UP * 90 + Z * -10], [26, 26], W.BLUE if i == 1 else BAND, "it had horns in it", 7, 40)
    # the tide was coming in so nobody had to row
    for r in range(7):
        R = 330 + 120 * r; k = round(math.tau * R / 122); [fill(w, P(math.cos(a) * R, -790 + 16 * math.sin(4 * a + r), math.sin(a) * R), W.unit(UP + 0.14 * P(math.cos(4 * a + r), 0, math.sin(3 * a))), P(-math.sin(a), 0, math.cos(a)), (112, 12, math.tau * R / k * 0.92), W.BLUE if (n * 2 + r) % 6 == 0 else RIVER, "the tide was coming in", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 790) < 1112]
    def boat(c, d, L, H, B, C_, C2, part):
        s_ = np.cross(UP, d)
        for i in range(round(L / 66)):
            u = (i + 0.5) / round(L / 66) * 2 - 1; hw = B * math.sqrt(max(0.05, 1 - abs(u) ** 2.6)); q = c + d * u * L / 2; lift = 60 * abs(u) ** 3
            [fill(w, q + s_ * hw * z + UP * (lift + H * (0.3 + 0.55 * m)), W.unit(s_ * z - d * -u * 0.25), d, (H * 0.5, 13, 61), C2 if m == 1 else C_, part, 446, 1130) for z in (-1, 1) for m in range(2)]; fill(w, q + UP * (lift + 6), UP, d, (hw * 1.7, 11, 61), C_ if i % 3 else W.BLUE, part, 446, 1130)
    # there was a king and he sat on it
    c = P(-420, -770, -600); d = W.unit(P(1, 0, -0.18)); boat(c, d, 640, 74, 92, HORN, W.BLUE, "it was gold and he sat on it"); s_ = np.cross(UP, d)
    for u in (-90, 90): [rod(c + d * u + s_ * 66 * z + UP * 60, c + d * u + s_ * 66 * z + UP * 380, 15, W.BLUE, "it was gold and he sat on it", 48) for z in (-1, 1)]
    for m in range(4): [fill(w, c + UP * (396 + 34 * m) + d * (124 - 32 * m) * p_ + s_ * (92 - 24 * m) * q_, W.unit(UP * 0.8 + d * p_ + s_ * q_), d if p_ == 0 else s_, (44, 11, (230 - 60 * m) if p_ == 0 else (170 - 46 * m)), BAND if m % 2 else HORN, "it was gold and he sat on it", 446, 1130) for p_, q_ in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    b = c + UP * 60; g = W.unit(P(0.3, 0, -1)); sit(w, b + UP * 40, g, BAND, 1.45, ((0.9, 1.0), (1.0, 2.2)), "there was a king"); h = b + UP * 218; hd(h, 42, g, W.BLUE, W.BLUE, "there was a king", True); [fill(w, h + UP * 46 + P(math.cos(v), 0, math.sin(v)) * 38, P(math.cos(v), 0, math.sin(v)), UP, (22, 11, 30 if i % 2 else 48), HORN, "there was a king", 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 9, endpoint=False))]
    # there were fifty men on the other one
    c = P(400, -770, -560); d = W.unit(P(1, 0, 0.2)); boat(c, d, 780, 66, 120, BAND, W.BLUE, "they all had an instrument"); s_ = np.cross(UP, d)
    for n in range(14):
        b = c + d * (-300 + 100 * (n // 2)) + s_ * (52 if n % 2 else -52) + UP * 30; C_ = (BAND, RIVER, BAND)[n % 3]; tube(w, [b, b + UP * 100], [34, 30], C_, "they all had an instrument", 7, 46, lambda t, k: W.BLUE if k == 1 else C_); h = b + UP * 140; hd(h, 30, P(0, 0, -1), W.BLUE, W.BLUE, "they all had an instrument", True)
        kd = n % 4; q = h - Z * 46 - UP * 14
        if kd == 0: tube(w, [q, q - Z * 50 + UP * 30, q - Z * 90 + UP * 60], [8, 14, 36], HORN, "they all had an instrument", 6, 30)
        elif kd == 1: disc(q - UP * 44, -Z, 38, HORN, "they all had an instrument", 20, 22); rod(q - UP * 24 + X * 24, q + X * 90 + UP * 20, 10, RIVER, "they all had an instrument", 36)
        elif kd == 2: rod(q, q - Z * 90 - UP * 40, 12, HORN, "they all had an instrument", 34)
        else: disc(q - UP * 70, -Z, 56, HORN, "they all had an instrument", 24, 26); rod(q - UP * 20, q + UP * 90, 12, HORN, "they all had an instrument", 36)
    # everybody who had a boat came out in it
    for n in range(11):
        a = math.radians(-8 + 19.5 * n); R = 660 + 110 * (n % 2); c = P(math.cos(a) * R, -770, math.sin(a) * R); d = P(-math.sin(a), 0, math.cos(a)); boat(c, d, 200, 50, 44, (RIVER, BAND)[n % 2], HORN if n % 3 == 0 else W.BLUE, "everybody who had a boat came out in it"); [(tube(w, [c + d * 44 * z + UP * 30, c + d * 44 * z + UP * 100], [24, 22], (BAND, RIVER)[(n + z) % 2], "everybody who had a boat came out in it", 6, 34), ball(c + d * 44 * z + UP * 134, 24, W.BLUE, "everybody who had a boat came out in it", 11, 8)) for z in (-1, 1)]
    for i in range(16): a = math.radians(150 - 9 * i); q = P(math.cos(a) * (840 + 40 * (i % 3)), math.sin(a) * 840, -100 + 30 * (i % 4)); ball(q, P(24, 19, 10), RIVER if i % 2 else BAND, "it was a warm night", 14, 9); fill(w, q + P(20, 48, 0), -Z, UP, (9, 9, 82), RIVER if i % 2 else BAND, "it was a warm night", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was gold and he sat on it", "there was a king", "they all had an instrument", "it had horns in it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "king": eye([-450, -250, -1700], [-400, -560, -600], 46),
    "band": eye([450, -250, -1700], [420, -600, -560], 46),
    "horn": eye([1300, 500, -1500], [0, -20, 0], 60),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Gaslights", "cytoplasm": ("Note", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.35},
    {"species": "MermaidCup", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Amphiprion", "Time", 4), ("Puffer", "Charge", 4), ("Cyanea", "Mass", 4), ("Thunnus", "Space", 4), ("Podiceps", "Space", 4))]
HIVES = []
