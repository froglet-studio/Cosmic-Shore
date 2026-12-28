"""It is an ice cream and you can eat the plate.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theonewiththeicecreamhadrunoutofbowlsanditwasverywarm"
SEED = 3690
NAME = "He Rolled One Up and He Held It Out Over the Counter"
DESCRIPTION = "It was the biggest fair that there had ever been, and it had a wheel, and it had a palace, and there was an elephant made of almonds. And it was as hot as a drawer. And there was a man and he was selling ice cream, and he had got a queue, and he had got little glass bowls. And they kept walking off with them. And he had one left. And then he had not. And there were forty people, and the front one was a little girl, and she had got her penny held out. And next to him there was a man with waffles. And nobody wanted a waffle, not when it is that hot. And he was only standing there. And they had not spoken, because of something about the awning. And he looked over. And he took one off the iron, and it was still soft, and he rolled it round so that it was a point at the bottom. And he held it out over the counter. And the ice cream man looked at it. And he put a big round one on the top. And the little girl took it, and she looked at it all over, and she said, do I have to bring it back. And there were six people afterwards who said that they were the waffle man. And there was a lady in England who had already done it in a book. And it goes down your sleeve, and you have to go round it, and you have to be quick."
SUBJECT = "The ice cream cone at the St Louis World's Fair of 1904: Ernest Hamwi, the waffle seller, rolls a zalabia for the ice cream vendor who ran out of dishes; Agnes Marshall's earlier cornets."
ORIGIN = {
    "maker": "two men who had not spoken because of an awning",
    "today": "she has got her hands up for it",
    "needs": "somebody to be quick",
}
WAFFLE, FAIR, CREAM = W.TEAMS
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
    # he rolled it round so that it was a point at the bottom, and the core is the ice cream: criss and cross, all the way down
    tip = P(0, -1085, 0); top = -250; Rt = 560
    for h_ in (1, -1):
        for n in range(15):
            a0 = math.tau * n / 15; last = None
            for m in range(15):
                t = m / 14; y = top + (tip[1] - top) * t * 0.93; R = Rt * (1 - t * 0.93); a = a0 + h_ * 1.55 * t; p = P(math.cos(a) * R, y, math.sin(a) * R)
                if last is not None:
                    d = W.unit(p - last); c = (p + last) / 2; o = W.unit(P(c[0], 0.42 * math.hypot(c[0], c[2]), c[2])); (fill(w, c + o * (13 if h_ > 0 else -13), o, d, (38 - 18 * t, 22, np.linalg.norm(p - last) * 0.90), W.BLUE if (m + n) % 7 == 0 else WAFFLE, "he rolled it round so that it was a point at the bottom", 446, 1130) if 500 < np.linalg.norm(c) < 1100 else None)
                last = p
    k = 40; [fill(w, P(math.cos(q) * (Rt + 22), top + 30, math.sin(q) * (Rt + 22)), P(math.cos(q), 0.35, math.sin(q)), UP, (math.tau * Rt / k * 0.94, 30, 78), W.BLUE if z_ % 5 == 0 else WAFFLE, "he rolled it round so that it was a point at the bottom", 446, 1130) for z_ in range(k) for q in [math.tau * z_ / k]]
    # and it goes down your sleeve: it is dripping over the edge, and there is a swirl of it on the top
    for n in range(9): a = math.tau * n / 9 + 0.35; o = P(math.cos(a), 0, math.sin(a)); L = 130 + 210 * ((n * 0.7549) % 1); tube(w, [o * 520 + UP * (top + 90), o * 640 + UP * (top + 60), o * 640 + UP * (top - 40), o * (620 - 0.35 * L) + UP * (top - 60 - L)], [44, 46, 38, 34], CREAM, "it goes down your sleeve and you have to go round it", 8, 44, lambda t, k_: W.BLUE if k_ % 4 == 0 else CREAM)
    pts = []; 
    for m in range(26): t = m / 25; a = 1.2 + 4.4 * math.pi * t; R = 520 * (1 - t) ** 0.8 + 16; y = 170 + 640 * t ** 0.9; pts.append(P(math.cos(a) * R, max(y, math.sqrt(max(0, 545 ** 2 - R * R))), math.sin(a) * R))
    tube(w, pts, [84 - 66 * (m / 25) for m in range(26)], CREAM, "he put a big round one on the top", 9, 62, lambda t, k_: W.BLUE if k_ % 5 == 0 else FAIR if k_ % 9 == 4 else CREAM); ball(P(10, 905, 0), 52, FAIR, "he put a big round one on the top", 25, 14)
    # it had a wheel, and it was the biggest one that there had ever been
    wc = P(0, 90, 640); R = 700
    for z_ in range(44): q = math.tau * z_ / 44; p = wc + P(math.cos(q), math.sin(q), 0) * R + Z * -0.00030 * R * R; (fill(w, p, -Z, P(-math.sin(q), math.cos(q), 0), (46, 24, math.tau * R / 44 * 0.92), W.BLUE if z_ % 4 == 0 else FAIR, "it was the biggest fair and it had a wheel", 446, 1130) if np.linalg.norm(p) < 1096 else None); (fill(w, p + P(math.cos(q), math.sin(q), 0) * 74 - Z * 20, -Z, UP, (72, 40, 64), CREAM if z_ % 8 == 0 else FAIR, "it was the biggest fair and it had a wheel", 446, 1130) if z_ % 4 == 0 and np.linalg.norm(p + P(math.cos(q), math.sin(q), 0) * 74) < 1090 else None)
    for z_ in range(16): q = math.tau * z_ / 16; [(fill(w, wc + P(math.cos(q), math.sin(q), 0) * (440 + 80 * m) - Z * 150, -Z, P(math.cos(q), math.sin(q), 0), (15, 14, 74), W.BLUE if m == 0 else FAIR, "it was the biggest fair and it had a wheel", 446, 1130) if 500 < np.linalg.norm(wc + P(math.cos(q), math.sin(q), 0) * (440 + 80 * m) - Z * 150) < 1090 else None) for m in range(3)]
    # the front one was a little girl, and there were forty people, and there is the man with the waffles
    b = P(-420, -760, -560); f = W.unit(P(0.75, 0, 0.6)); [fill(w, b + UP * (20 + 40 * m) + P(math.cos(q), 0, math.sin(q)) * (92 - 13 * m), W.unit(P(math.cos(q), 0.35, math.sin(q))), UP, (math.tau * (92 - 13 * m) / 8 * 0.92, 12, 38), W.BLUE if m == 0 else FAIR, "the front one was a little girl and she had her penny", 446, 1130) for m in range(5) for q in [math.tau * z_ / 8 for z_ in range(8)]]; hd(b + UP * 260, 50, W.unit(f + UP * 0.5), W.BLUE, WAFFLE, "the front one was a little girl and she had her penny", ) ; [rod(b + UP * 176 + np.cross(UP, f) * 44 * e, b + UP * 330 + f * 110 + np.cross(UP, f) * 30 * e, 20, FAIR, "the front one was a little girl and she had her penny", 40, 3) for e in (-1, 1)]
    for (x, y, z, D_, k_) in ((520, -760, -470, WAFFLE, 1.6), (-700, -640, -260, CREAM, 1.2), (-830, -560, -60, WAFFLE, 1.1), (-860, -500, 160, FAIR, 1.1), (760, -620, -120, CREAM, 1.5)): b = P(x, y, z); f = W.unit(P(-x, 0, -300 - z)); man(w, b, UP, f, D_, k_, ((1.8, 1.6), (1.0, 0.8)) if k_ > 1.3 else ((0.6, 0.8), (0.5, 0.8)), 0.1, part="there were forty people and it was as hot as a drawer") if np.linalg.norm(b) < 1130 else None; hd(b + UP * 194 * k_, 34 * k_ ** 0.7, f, W.BLUE, (CREAM, FAIR)[D_ is CREAM], "there were forty people and it was as hot as a drawer"); disc(b + UP * (194 * k_ + 36), UP, 56 * k_ ** 0.7, D_, "there were forty people and it was as hot as a drawer", 30, 11)
    ir = P(560, -470, -640); [disc(ir + UP * 34 * m, W.unit(P(-0.2, 1, -0.4)), 84, WAFFLE if m % 2 else FAIR, "nobody wanted a waffle not when it is that hot", 30, 13, lambda t: W.BLUE if t > 0.9 else WAFFLE) for m in range(3)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the front one was a little girl and she had her penny", "nobody wanted a waffle not when it is that hot", "it goes down your sleeve and you have to go round it", "there were forty people and it was as hot as a drawer")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cone": eye([0, 40, -2050], [0, -40, 0], 90),
    "girl": eye([-260, -260, -1650], [-160, -480, -300], 60),
    "over": eye([900, 860, -1250], [0, 0, 0], 78),
}
PARTS = {"nucleus": "Icecreamvan", "membrane": "Kites", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "DesertRose", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.35},
    {"species": "Hoodia", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "SpiralAloe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Moloch", "Charge", 3), ("MuskOx", "Mass", 2), ("Bear", "Mass", 2), ("DesertLocust", "Space", 4), ("Heloderma", "Time", 4))]
HIVES = []
