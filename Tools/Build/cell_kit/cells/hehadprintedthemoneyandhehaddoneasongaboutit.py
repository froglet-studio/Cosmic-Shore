"""That is the opera house, there, it is on the map.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadprintedthemoneyandhehaddoneasongaboutit"
SEED = 3908
NAME = "He Sold Everybody a House and He Had Made the Country Up"
DESCRIPTION = "It is a map and there is a town on it and there is not a town. And he was a soldier and he came home and he said that he was the prince of somewhere. And it was called Poyais. And it had got a bank, and an opera house, and the rivers had bits of gold in. And he had a book about it, and money with his face on, and there was a guitar song. And people gave him everything they had got, for a field. And there was a man who was going to be the shoemaker to the princess. And they went on a ship, two ships. And there was a beach and there were some trees, and that was all that there was. And they had brought a chest of the money. And he went to France and he did it again."
SUBJECT = "Gregor MacGregor, Cazique of Poyais, the invented country, land certificates, printed Poyais dollars, 1822 to 1823, Mosquito Coast"
ORIGIN = {
    "maker": "the shoemaker to the princess, he has got a ticket",
    "today": "go round the back, go on",
    "needs": "some money, it has got a very nice picture on",
}
PAINT, JUNGLE, GOLDS = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # it is the opera house and it has got a dome, and it is only the front of it
    z0 = -440
    for i in range(13):
        for r in range(12):
            x, y = (i - 6) * 92, -610 + 84 * r; 
            if x * x + (y - 0) ** 2 < 372 ** 2: continue
            if y > 300 and abs(x) > 420: continue
            win = r in (2, 3, 6, 7) and i in (0, 1, 11, 12) and (i in (1, 11)); q = P(x, y, z0); (fill(w, q, -Z, UP, (86, 11, 77), JUNGLE if win else W.BLUE if (i * 3 + r * 2) % 9 == 0 else GOLDS if r in (4, 10) else PAINT, "that is the opera house, it is on the map", 446, 1130) if 462 < np.linalg.norm(q) < 1090 else None)
    for r in range(4): hw = 5 - r; [fill(w, P((i - hw / 2 + 0.5) * 92, 350 + 84 * r + 50, z0 - 14), -Z, X, (74, 13, 84), W.BLUE if (i + r) % 3 == 0 else GOLDS, "that is the opera house, it is on the map", 446, 1130) for i in range(hw)]
    for n in range(31): a = math.tau * n / 31; [fill(w, P(math.cos(a) * R, math.sin(a) * R, z0 - 40), -Z, P(-math.sin(a), math.cos(a), 0), (40, 24, math.tau * R / 31 * 0.9), (W.BLUE if n % 2 else PAINT) if R > 400 else GOLDS, "that is the opera house, it is on the map", 446, 1130) for R in (385, 432)]
    for i in (-4, -3, 3, 4): x = i * 118; [fill(w, P(x + math.cos(b) * 42, -600 + 76 * m, z0 - 80 + math.sin(b) * 42), P(math.cos(b), 0, math.sin(b)), UP, (48, 13, 71), W.BLUE if m % 4 == 3 else PAINT, "it had got a bank as well", 446, 1130) for m in range(9) for b in [math.tau * n / 5 for n in range(5)] if np.linalg.norm(P(x, -600 + 76 * m, z0 - 80)) > 470]
    [fill(w, P(0, 800 + 54 * m, z0 + 10), -Z, UP, (20, 20, 49), W.BLUE if m % 2 else PAINT, "it had got a flag and he had done it himself", 446, 1130) for m in range(3)]; [fill(w, P(40 + 50 * i, 900 - 40 * r, z0 + 10 + 14 * math.sin(i)), W.unit(P(0.2, 0, -1)), X, (37, 9, 46), (GOLDS, W.BLUE)[(i + r) % 2], "it had got a flag and he had done it himself", 446, 1130) for i in range(4) for r in range(2)]
    # and round the back it is only some sticks holding it up
    for x in (-500, -250, 0, 250, 500):
        for (y0, z1) in ((330, 560), (-60, 330)):
            if np.linalg.norm(P(x, y0, z0 + 30)) < 470 or abs(x) < 300: 
                if abs(x) < 300: continue
            rod(P(x, y0, z0 + 40), P(x * 1.12, -700, z1 - 200), 30, GOLDS, "and round the back it is only some sticks", 74)
    for x in (-540, 540): [rod(P(x, y, z0 + 30), P(x, y - 60, 60), 26, PAINT, "and round the back it is only some sticks", 70) for y in (-300, 100)]
    # that is what there was, there was a beach and there were some trees
    FY = -720
    for r in range(10): R = 60 + 92 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, W.unit(P(0.14 * math.sin(4 * a + r), 1, 0.1 * math.cos(3 * a))), P(-math.sin(a), 0, math.cos(a)), (86, 11, math.tau * R / k * 0.9), W.BLUE if (3 * n + r) % 8 == 0 else JUNGLE if q[2] > 60 or r > 7 else GOLDS, "there was a beach and that was all that there was", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY + 10 * math.sin(3 * a + r), math.sin(a) * R)] if np.linalg.norm(q) < 1112]
    for i in range(9): a = math.radians(8 + 20.5 * i); R = 640 + 110 * (i % 2); p0 = P(math.cos(a) * R, FY + 10, math.sin(a) * R); H = 720 + 200 * (i % 3) * 0.6; ln = P(0.10 * math.cos(i * 2.0), 1, 0.10 * math.sin(i * 2.0)); [fill(w, p0 + ln * 62 * (m + 0.5), W.unit(P(math.cos(a), 0, math.sin(a))), W.unit(ln), (38 - 1.3 * m, 34 - 1.3 * m, 57), W.BLUE if m % 3 == 0 else GOLDS, "there was a beach and that was all that there was", 446, 1130) for m in range(int(H // 62)) if np.linalg.norm(p0 + ln * 62 * (m + 0.5)) < 1080]; top = p0 + ln * H; [fill(w, q, W.unit(UP + d * 0.5 * m), W.unit(d - UP * (0.5 * m - 0.5)), (48 - 8 * m, 10, 66), W.BLUE if m == 1 and v % 3 == 0 else JUNGLE, "there was a beach and that was all that there was", 446, 1130) for v in range(8) for b in [math.tau * v / 8] for d in [P(math.cos(b), 0, math.sin(b))] for m in range(4) for q in [top + d * (44 + 60 * m) + UP * (28 - 17 * (m - 1) ** 2)] if np.linalg.norm(q) < 1090]
    # and there are the people, with their boxes, and that is him with the crown on
    for i in range(6): c = P((-560, -400, -250, 260, 420, 580)[i], FY + 20, (-560, -640, -700, -700, -640, -540)[i]); f = W.unit(P(-c[0] * 0.5, 0, 500)); C = (JUNGLE, PAINT)[i % 2]; man(w, c, UP, f, C, 1.15, ((0.4, 0.4), (0.5, 2.3 if i == 3 else 0.4)), 0.15, part="they had given him everything they had got"); hd(c + UP * 225, 35, f, W.BLUE, GOLDS, "they had given him everything they had got", i % 2 == 0); [fill(w, c + X * 105 + UP * (28 + 48 * m) - Z * 20, UP, X, (62, 42, 84 - 20 * m), W.BLUE if m else GOLDS, "they had brought a chest of the money", 446, 1130) for m in range(2)]
    c = P(20, FY + 20, -740); f = -Z; man(w, c, UP, f, GOLDS, 1.6, ((0.8, 2.3), (0.8, 2.3)), 0.1, part="he said that he was the prince of it"); hd(c + UP * 314, 46, f, W.BLUE, PAINT, "he said that he was the prince of it", False); [fill(w, c + UP * 366 + P(math.cos(b), 0, math.sin(b)) * 44, P(math.cos(b), 0, math.sin(b)), UP, (25, 13, 40 + 24 * (n % 2)), PAINT, "he said that he was the prince of it", 446, 1130) for n in range(10) for b in [math.tau * n / 10]]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he said that he was the prince of it", "they had given him everything they had got", "they had brought a chest of the money", "and round the back it is only some sticks")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "front": eye([0, 150, -1950], [0, 0, 0], 66),
    "prince": eye([-350, -300, -1750], [0, -540, -650], 46),
    "back": eye([1100, 450, 1500], [0, -60, 0], 58),
}
PARTS = {"nucleus": "Lightship", "membrane": "Compasses", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "MushroomCoral", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lybia", "Time", 4), ("Puffer", "Space", 4), ("Euprymna", "Mass", 4), ("Tridacna", "Charge", 4), ("Stingray", "Mass", 2))]
HIVES = []
