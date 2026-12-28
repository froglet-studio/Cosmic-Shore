"""She is not asleep, she says that she is an angel.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyallbreatheditinandthentheywereunderthetable"
SEED = 3912
NAME = "They Tried It After Dinner and the Chairs Went Over"
DESCRIPTION = "It is a table and they are all underneath it. And there was a doctor in Edinburgh, and he wanted something so that you did not feel it when you had a baby. And every night after dinner he and his two friends had a sniff of a different bottle, to see. And one of them nearly did for them. And then there was a little bottle that he had lost, it was under some paper. And they poured it in a glass each. And they all got very jolly and talked a lot. And then there was a crash. And he woke up and he was on the floor, and he said, this is much better. And one of them was snoring, and one was kicking the table. And his niece had a go, and she said, I am an angel, oh I am an angel. And the queen had it."
SUBJECT = "James Young Simpson discovers chloroform at dinner in Queen Street Edinburgh, 4 November 1847, Keith and Duncan, Miss Petrie I am an angel"
ORIGIN = {
    "maker": "his niece, she is an angel",
    "today": "do not pour it on the cloth",
    "needs": "trifle, but have that first",
}
TABLE, GUESTS, BOTTLE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # it is the table, and the core is under it, and so are they
    for r in range(10): R = 45 + 90 * r; k = max(6, round(math.tau * R / 94)); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (84, 12, math.tau * R / k * 0.9), W.BLUE if (n + 2 * r) % 4 == 0 else BOTTLE if r in (4, 8) else TABLE, "they were all under the table", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, 520, math.sin(a) * R)] if np.linalg.norm(q) < 1060]
    for n in range(48):
        a = math.tau * n / 48; d = P(math.cos(a), 0, math.sin(a)); L = 3 + (n % 4 == 0) + (d[2] > 0.3) * 2; [fill(w, d * (905 + 16 * math.sin(n * math.pi / 2) + 6 * m) + UP * (478 - 76 * m), W.unit(d + P(-d[2], 0, d[0]) * 0.4 * math.sin(n * math.pi / 2)), UP, (104, 11, 71), W.BLUE if m == L - 1 or n % 4 == 1 else TABLE, "the cloth was coming off", 446, 1130) for m in range(L) if np.linalg.norm(d * 910 + UP * (478 - 76 * m)) < 1090]
    for i in range(4): a = math.radians(45 + 90 * i); c = P(math.cos(a) * 590, 0, math.sin(a) * 590); [fill(w, c + UP * (480 - 74 * m) + P(math.cos(b), 0, math.sin(b)) * (54 + 18 * math.sin(m * 0.9)), P(math.cos(b), 0, math.sin(b)), UP, ((54 + 18 * math.sin(m * 0.9)) * 0.92, 15, 70), W.BLUE if m % 5 == 2 else TABLE, "they were all under the table", 446, 1130) for m in range(17) for b in [math.tau * n / 7 for n in range(7)] if np.linalg.norm(c + UP * (480 - 74 * m)) < 1080]
    # there are all the bottles, and that is the one
    for i in range(11): a = i * W.GOLDEN; R = 200 + 470 * ((i * 0.7549) % 1); c = P(math.cos(a) * R, 538, math.sin(a) * R); k = 0.8 + 0.6 * ((i * 0.618) % 1); C = BOTTLE if i % 3 else GUESTS; [fill(w, c + UP * (30 + 48 * m) * k + P(math.cos(b), 0, math.sin(b)) * (46, 46, 40, 17, 20)[m] * k, P(math.cos(b), 0, math.sin(b)), UP, ((46, 46, 40, 17, 20)[m] * k * 0.88, 13, 44 * k), W.BLUE if m == 1 else C, "he had lost it under some paper", 446, 1130) for m in range(5) for b in [math.tau * n / 7 for n in range(7)] if np.linalg.norm(c + UP * 250 * k) < 1080]
    # and there they are, and one of them is snoring
    FY = -720
    for i in range(6):
        a = math.radians((-90, -35, -145, 20, 160, 90)[i]); c = P(math.cos(a) * 560, FY + 66, math.sin(a) * 560); f = W.unit(P(-math.sin(a), 0, math.cos(a))) * (1 if i % 2 else -1); u = W.unit(UP * 0.2 + f); nn = W.unit(UP - u * u[1]); C = (GUESTS, BOTTLE)[i % 2]; part = ("and one of them was snoring", "she said I am an angel", "and one of them was kicking the table")[i % 3]; man(w, c - u * 150, u, nn, C, 1.75, ((0.5, 2.4), (0.6, 0.5)) if i % 3 else ((0.9, 1.2), (0.5, 0.4)), 0.5 if i % 3 == 2 else 0.1, part=part); hd(c - u * 150 + u * 343, 52, nn, W.BLUE, TABLE if i % 2 else BOTTLE, part, i % 3 == 1)
    for i in range(3): c = P(-40 + 130 * i, -330 + 90 * i, -700 + 30 * i); [fill(w, c + X * (22 + 44 * m) * e + UP * (8 * m), W.unit(P(-0.2 * e, 1, 0)), X, (80 - 9 * m, 11, 40), W.BLUE if m == 2 else BOTTLE, "she said I am an angel", 446, 1130) for m in range(4) for e in (-1, 1)] if i == 0 else None
    # the chairs all went over
    for i in range(6):
        a = math.radians(30 + 60 * i); c = P(math.cos(a) * 820, FY + 130, math.sin(a) * 820); t_ = P(math.cos(a), 0.0, math.sin(a)); s_ = P(-t_[2], 0, t_[0]); up2 = W.unit(UP * (0.35 if i % 2 else 0.8) + t_); fr = W.unit(np.cross(s_, up2)); [fill(w, c + s_ * (j_ - 1) * 56 + fr * (v - 1) * 56, up2, s_, (52, 17, 52), W.BLUE if (j_ + v) % 2 else TABLE, "and then the chairs went over", 446, 1130) for j_ in range(3) for v in range(3)]; [fill(w, c + s_ * e * 60 + fr * -84 + up2 * (30 + 56 * m), s_, up2, (22, 22, 52), GUESTS, "and then the chairs went over", 446, 1130) for e in (-1, 1) for m in range(4) if np.linalg.norm(c + up2 * 240) < 1090]; [fill(w, c + s_ * e * 60 + fr * g * 60 - up2 * (30 + 50 * m), s_, up2, (22, 22, 46), GUESTS, "and then the chairs went over", 446, 1130) for e in (-1, 1) for g in (-1, 1) for m in range(2) if np.linalg.norm(c + s_ * e * 60 + fr * g * 60 - up2 * 90) < 1090]
    for r in range(9): R = 60 + 92 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (86, 11, math.tau * R / k * 0.9), W.BLUE if (n * (1 + r % 2) + r) % 6 == 0 else GUESTS if r % 2 == 0 else BOTTLE if (n + r) % 2 else TABLE, "it was a very nice carpet", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY - 20, math.sin(a) * R)] if np.linalg.norm(q) < 1112]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she said I am an angel", "and one of them was snoring", "and one of them was kicking the table", "he had lost it under some paper")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "table": eye([0, 150, -1950], [0, -20, 0], 66),
    "under": eye([-500, -150, -1750], [0, -580, -450], 46),
    "top": eye([700, 1250, -1350], [0, 480, 0], 54),
}
PARTS = {"nucleus": "Flasks", "membrane": "Chandeliers", "cytoplasm": ("Spore", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Myrmecobius", "Mass", 4), ("Olm", "Space", 4), ("Babirusa", "Time", 4), ("Panda", "Charge", 2), ("Anteater", "Mass", 4))]
HIVES = []
