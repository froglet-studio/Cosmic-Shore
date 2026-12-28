"""It only needs one hand.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadmadetheseatsthatshotyououtoftheplane"
SEED = 3837
NAME = "He Did It With One Hand and He Gave It to Everybody"
DESCRIPTION = "It is a belt and it goes in one place. Nils Bohlin, in Sweden. It was in 1958. And before that he had made aeroplanes, and he did the seats, and they were the sort that threw you out. And he came to the car people, and they said that they would like it the other way round. They would like one that kept you in. And there was a belt already, and it went across your tummy, and the buckle was in the middle, and it was the buckle that did it. And the racing drivers had one like a parachute, and it took two people to get you in. And he said that nobody is going to do that to go to the shops. It has got to be one hand. And it has got to be so easy that you do it when you are cross. So he had one bit across you and he had one bit over your shoulder, and they came down to the same place, next to the seat, like a V lying on its side. And he tried it with an egg. And it took him about a year. And then the car people had a meeting, and they could have had a lot of money for it, from everybody, for ever. And they said no, have it. It is too good for just us. And they opened it up, and all the other cars put it in. They think that it is about a million people. He used to say that it was only a matter of finding out where to put the ends."
SUBJECT = "nils bohlin, volvo three-point seat belt 1959, patent left open to all car makers"
ORIGIN = {
    "maker": "a man in Sweden who used to make seats that threw you out",
    "today": "click",
    "needs": "nothing, you can have it",
}
SEAT, BELT, CAR = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # somebody is sitting in it and it is a very big seat
    def web(p_, q_, m_, W_, part, n=17, R0=452):
        pts = [];
        for i in range(n + 1): t = i / n; v = W.unit(np.array(p_) * (1 - t) ** 2 + np.array(m_) * 2 * t * (1 - t) + np.array(q_) * t * t); pts.append(v)
        for i in range(n):
            a_, b_ = pts[i], pts[i + 1]; c_ = W.unit(a_ + b_); t_ = W.unit(b_ - a_); s_ = W.unit(np.cross(c_, t_)); L = np.linalg.norm(b_ - a_) * R0
            for j_ in range(5): fill(w, W.unit(c_ * R0 + s_ * (j_ - 2) * 27) * R0 + c_ * (6 if j_ in (0, 4) else 0), c_, t_, (24, 18, L * 0.93), W.BLUE if j_ in (0, 4) and i % 2 == 0 else BELT, part, 446, 1130)
        return pts
    BK = (-0.80, -0.56, -0.42)
    web((0.66, 0.74, 0.16), BK, (0.10, 0.10, -1.25), 130, "one bit went over your shoulder", 19); web((0.86, -0.50, 0.12), BK, (0.10, -0.92, -0.95), 130, "one bit went across you", 17, 476)
    # the buckle, and they both go in the same place
    b0 = W.unit(P(*BK)); bx = W.unit(np.cross(UP, b0)); by = np.cross(b0, bx); c = b0 * 528
    for i in range(5):
        for j_ in range(6): fill(w, c + bx * (i - 2) * 36 + by * (j_ - 3.4) * 36, b0, by, (33, 38, 33), W.BLUE if (i, j_) in ((1, 4), (2, 4), (3, 4)) else CAR if j_ >= 3 and 1 <= i <= 3 else SEAT, "they came down to the same place", 446, 1130)
    for j_ in range(5): fill(w, c - by * (150 + 38 * j_) + b0 * -8, b0, by, (56, 18, 35), BELT, "they came down to the same place", 446, 1130)
    # the loop that it hangs on, up on the side of the car
    s0 = W.unit(P(0.66, 0.74, 0.16)) * 500; disc(s0 + P(46, 46, 0), W.unit(P(0.2, 0.2, -1)), 74, CAR, "it hung on the side of the car", 26, 22, lambda t: W.BLUE if t > 0.7 else CAR)
    for i in range(14): y = 560 - 78 * i; q = P(660 + 40 * math.sin(i / 4.0), y, 60); [fill(w, q + Z * 54 * j_, W.unit(P(-1, 0, -0.4)), UP, (50, 22, 74), W.BLUE if i % 5 == 2 and j_ == 0 else CAR, "it hung on the side of the car", 446, 1130) for j_ in range(3)]
    # the back of the seat, in rolls, and the bit for your head, and the bit that you sit on
    for r in range(13):
        y = -460 + 78 * r; hw = 650 - 9 * abs(r - 5) ** 1.55
        for i in range(11):
            u = (i - 5) / 5; x = u * hw; z = 520 - 230 * abs(u) ** 2.4 - 26 * math.cos(u * 5 * math.pi); q = P(x, y, z); n = W.unit(P(-0.55 * u * abs(u) ** 0.4, 0, -1))
            if np.linalg.norm(q) > 452: fill(w, q, n, UP, (hw / 5 * 0.93, 8, 73), W.BLUE if abs(i - 5) == 5 and r % 2 else SEAT, "it was a very comfy seat", 446, 1130)
    for r in range(4):
        for i in range(7): u = (i - 3) / 3; q = P(u * 210, 600 + 62 * r, 430 - 70 * abs(u) ** 2 - 20 * math.sin(math.pi * r / 3)); fill(w, q, W.unit(P(-0.4 * u, 0, -1)), UP, (64, 14, 58), W.BLUE if r in (0, 3) and i % 2 else SEAT, "it was a very comfy seat", 446, 1130)
    for r in range(8):
        for i in range(11): u = (i - 5) / 5; q = P(u * 520, -520 - 30 * math.cos(u * 5 * math.pi) - 46 * math.sin(math.pi * r / 9), 300 - 100 * r); (fill(w, q, UP, Z, (96, 8, 93), W.BLUE if abs(i - 5) == 5 and r % 2 else SEAT, "it was a very comfy seat", 446, 1130) if np.linalg.norm(q) > 470 else None)
    # the steering wheel is down at the front of him, and the road is coming
    c = P(150, -660, -700); n = W.unit(P(0, 0.75, -0.66)); a_ = X; b_ = np.cross(n, a_)
    for i in range(26): t = math.tau * i / 26; d = a_ * math.cos(t) + b_ * math.sin(t); fill(w, c + d * 190, n, W.unit(-a_ * math.sin(t) + b_ * math.cos(t)), (34, 32, 42), W.BLUE if i % 6 == 0 else CAR, "it was only to go to the shops", 446, 1130)
    disc(c, n, 58, CAR, "it was only to go to the shops", 28, 26); [rod(c + d * 62, c + d * 172, 24, CAR, "it was only to go to the shops", 40) for d in (a_, -a_, -b_)]
    # he tried it with an egg
    e0 = P(-330, -690, -640); [[fill(w, e0 + UP * (92 * math.sin(p_) + (14 if p_ > 0 else 0)) + P(math.cos(a), 0, math.sin(a)) * 74 * math.cos(p_), W.unit(P(math.cos(a) * math.cos(p_), math.sin(p_), math.sin(a) * math.cos(p_))), W.unit(P(-math.cos(a) * math.sin(p_), math.cos(p_), -math.sin(a) * math.sin(p_))), (math.tau * 74 * math.cos(p_) / 10 * 0.88, 11, 33), W.BLUE, "he tried it with an egg", 446, 1130) for a in [math.tau * k_ / 10 for k_ in range(10)]] for p_ in (-1.1, -0.7, -0.3, 0.1, 0.5, 0.9, 1.25)]
    for i in range(9): t = i / 8; q = e0 + P(70 - 140 * t, 70 - 130 * t, -78 - 24 * math.sin(math.pi * t)); fill(w, q, W.unit(P(0.3 - 0.6 * t, 0.3 - 0.6 * t, -1)), W.unit(P(-140, -130, 0)), (30, 12, 22), BELT, "he tried it with an egg", 446, 1130)
    [fill(w, e0 + P(-28 + 56 * i, 26, -92), -Z, UP, (13, 12, 17), CAR, "he tried it with an egg", 446, 1130) for i in (0, 1)]
    for r in range(3): [fill(w, e0 + P(-110 + 44 * i, -106, -40 + 44 * r), UP, X, (40, 16, 40), SEAT, "he tried it with an egg", 446, 1130) for i in range(6)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "one bit went over your shoulder", "one bit went across you", "they came down to the same place", "he tried it with an egg", "it was only to go to the shops")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "belt": eye([-250, 60, -1750], [0, 0, 0], 56),
    "buckle": eye([-900, -300, -1200], [-380, -330, -250], 44),
    "egg": eye([-250, -350, -1700], [-120, -640, -600], 44),
}
PARTS = {"nucleus": "Druse", "membrane": "Signals", "cytoplasm": ("Grain", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hammerhead", "Mass", 2), ("Eunice", "Time", 4), ("Uca", "Charge", 4), ("Harlequin", "Space", 4), ("Tridacna", "Mass", 4))]
HIVES = []
