"""It is blue and it has got legs, and he does not want it in his taxi.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theythoughtthattheyhadallgoneandhewasintheharbour"
SEED = 3896
NAME = "She Saw a Blue Fin Sticking Out and She Got a Taxi"
DESCRIPTION = "It is a fish and it is ever so old. And everybody had said that there were not any, there had not been any since the dinosaurs. And it was nearly Christmas, and she had gone down to the harbour to say happy Christmas to the sailors. And there was a heap of fish, and there was a blue fin sticking out. And she said that it was the most beautiful fish that she had ever seen. And it was as long as she was, and it had got fins like legs. And the man with the taxi said that he was not having it in his taxi, it was smelly. And she said, then I will get another taxi. And they put it in the back. And nobody had got a fridge that was big enough. And she drew it and she sent the drawing to a man. And he said that a bomb had gone off in his head. And they called it after her."
SUBJECT = "Marjorie Courtenay-Latimer and the coelacanth of East London South Africa, 22 December 1938, trawler Nerine, taxi, sketch to J L B Smith, Latimeria chalumnae"
ORIGIN = {
    "maker": "a lady from the museum, she only came to say happy Christmas",
    "today": "mind his fins, he is a bit slippy",
    "needs": "some ice, there was not enough",
}
TAXI, SCALES, SEA = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # it is the fish, and he is as old as the dinosaurs, and he has got the core in his side
    for i in range(19):
        x = -800 + 82 * i; t = (i + 0.5) / 19; R = 90 + 440 * math.sin(math.pi * t) ** 0.62; R = R * (1 if t < 0.72 else 1 - 0.9 * (t - 0.72)); k = max(10, round(math.tau * R / 92))
        for n in range(k):
            b = math.tau * (n + 0.5 * (i % 2)) / k; q = P(x, 60 + R * math.sin(b), R * 0.95 * math.cos(b)); 
            if np.linalg.norm(q) < 468 or np.linalg.norm(q) > 1095: continue
            if q[2] < -120 and (x / 350) ** 2 + ((q[1] - 40) / 330) ** 2 < 1: continue
            fill(w, q, W.unit(P((t - 0.5) * 0.7 + 0.14, math.sin(b), math.cos(b))), X, (math.tau * R / k * 0.9, 9, 76), W.BLUE if (3 * n + 5 * i) % 13 == 0 else TAXI if i < 3 and (n + i) % 3 == 0 else SCALES, "it was as blue as anything and it had got spots", 446, 1130)
    for e in (1,): c = P(-590, 170, -330); [fill(w, c + P(math.cos(b) * R, math.sin(b) * R, -20 if R < 40 else 0), W.unit(P(-0.35, 0.1, -1)), P(-math.sin(b), math.cos(b), 0), (30, 19, math.tau * max(R, 8) / k * 0.88), TAXI if R in (52,) else W.BLUE if R > 70 else SEA, "he had got a very surprised eye", 446, 1130) for (R, k) in ((14, 3), (52, 10), (86, 15)) for n in range(k) for b in [math.tau * n / k]]
    [fill(w, P(-770 + 24 * i, -20 - 26 * math.sin(i * 0.55), -160 - 46 * i), W.unit(P(-0.7, 0.2, -0.7)), W.unit(P(0.45, 0, -0.9)), (24, 24, 47), TAXI, "he had got a very surprised eye", 446, 1130) for i in range(5)]
    # he has got fins that are like legs, and there are a lot of them
    for (x, y, z, dx, dy, dz) in ((-390, -300, -330, -0.2, -0.8, -0.55), (330, -340, -280, 0.2, -0.8, -0.5), (-390, -300, 330, -0.2, -0.8, 0.55), (330, -340, 280, 0.2, -0.8, 0.5), (230, 480, 0, 0.45, 0.85, 0), (560, -230, 0, 0.6, -0.8, 0)):
        d = W.unit(P(dx, dy, dz)); p0 = P(x, y, z); u = W.unit(np.cross(d, P(0.3, 0.2, 1) if abs(dz) < 0.3 else X)); n0 = np.cross(d, u); tube(w, [p0, p0 + d * 80, p0 + d * 160], [82, 72, 60], SCALES, "he had got legs, or they were nearly legs", 8, 50, lambda t, k: W.BLUE if k == 0 else SCALES)
        [fill(w, p0 + d * (190 * math.cos(b) + 60) * 1.0 + u * 150 * math.sin(b) + d * 46 * m * math.cos(b) + u * 46 * m * math.sin(b), n0, W.unit(d * math.cos(b) + u * math.sin(b)), (36, 11, 42), W.BLUE if m == 1 and j_ % 2 else SEA, "he had got legs, or they were nearly legs", 446, 1130) for j_ in range(9) for b in [math.radians(-80 + 20 * j_)] for m in range(3) if np.linalg.norm(p0 + d * 250) < 1050]
    [fill(w, P(-140 + 30 * j_ + 14 * m, 540 + 54 * m, 0), Z, W.unit(P(0.25, 1, 0)), (25, 13, 50), W.BLUE if j_ % 3 == 0 else SEA, "he had got legs, or they were nearly legs", 446, 1130) for j_ in range(9) for m in range(4)]
    [fill(w, P(720 + 50 * m * math.cos(b) + 40, 60 + (90 + 50 * m) * math.sin(b) * 1.5, 0), Z, W.unit(P(math.cos(b), 1.5 * math.sin(b), 0)), (42, 13, 46), W.BLUE if j_ % 4 == 0 else SEA if j_ != 6 else TAXI, "he had got legs, or they were nearly legs", 446, 1130) for j_ in range(13) for b in [math.radians(-78 + 13 * j_)] for m in range(5) if np.linalg.norm(P(760 + 50 * m * math.cos(b), 60 + (90 + 50 * m) * math.sin(b) * 1.5, 0)) < 1085]
    # that is the taxi and the man is cross
    FY = -880; c = P(-40, FY + 110, -560)
    for i in range(9): x = (i - 4) * 74; top = 150 if 2 < i < 8 else 40; [fill(w, c + P(x, 14 + 74 * m - 20, s_ * 116), P(0, 0, s_), X, (68, 15, 67), W.BLUE if m == 1 else TAXI, "he said that he was not having it in his taxi", 446, 1130) for s_ in (-1, 1) for m in range(3 if top > 100 else 1)]; [fill(w, c + P(x, top + 34 if top > 100 else 56, (j_ - 1) * 78), UP, X, (72, 13, 67), W.BLUE if i % 4 == 0 else TAXI, "he said that he was not having it in his taxi", 446, 1130) for j_ in range(3)]
    for (x, z) in ((-210, -140), (210, -140), (-210, 140), (210, 140)): [fill(w, c + P(x + math.cos(b) * 58, -40 + math.sin(b) * 58, z), P(math.cos(b), math.sin(b), 0), P(-math.sin(b), math.cos(b), 0), (32, 22, 33), W.BLUE if n % 3 == 0 else SEA, "he said that he was not having it in his taxi", 446, 1130) for n in range(10) for b in [math.tau * n / 10]]
    for i in range(3): c = P((-440, 330, 500)[i], FY + 20, (-540, -560, -430)[i]); f = W.unit(P((0.8, -0.7, -0.9)[i], 0, -0.4)); C = (TAXI, SEA, TAXI)[i]; part = ("the man said that it was smelly", "she had only come to say happy Christmas", "the man said that it was smelly")[i]; man(w, c, UP, f, C, 1.35, ((1.0, 2.2), (0.8, 0.5)), 0.1, part=part); hd(c + UP * 265, 40, f, W.BLUE, SCALES if i == 1 else SEA, part, i == 1)
    for r in range(7): R = 120 + 94 * r; k = round(math.tau * R / 98); [fill(w, q, W.unit(P(0.1 * math.sin(4 * a), 1, 0)), P(-math.sin(a), 0, math.cos(a)), (87, 10, math.tau * R / k * 0.9), W.BLUE if (n + r) % 4 == 0 else SEA if (r > 3) else TAXI if n % 3 == 0 else SCALES, "it was down at the harbour", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY, math.sin(a) * R)] if np.linalg.norm(q) < 1112]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had got a very surprised eye", "she had only come to say happy Christmas", "the man said that it was smelly", "he said that he was not having it in his taxi", "he had got legs, or they were nearly legs")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "fish": eye([0, 200, -1950], [0, 0, 0], 66),
    "eye": eye([-1300, 350, -1300], [-520, 120, -100], 48),
    "taxi": eye([200, -350, -1800], [0, -760, -500], 44),
}
PARTS = {"nucleus": "Nautilus", "membrane": "Fishbones", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MermaidCup", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TubeSponge", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Solaster", "Charge", 4), ("Cyanea", "Time", 4), ("Shark", "Mass", 2), ("Stingray", "Mass", 2), ("SpinyLobster", "Space", 4))]
HIVES = []
