"""That tree was not there. Well, it was, but it was a different one.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theytookoutherealonewhileitwasnoisy"
SEED = 3948
NAME = "In the Night They Changed the Tree for a Different One"
DESCRIPTION = "It is a tree and it is made of iron and there is a man up it. And there was a war, and it was all mud, and there was one tree left, and it had not got any leaves. And you could see for miles from up there, but not if anybody saw you. So a painter went out in the night, and he drew it. And they went back, and they made one just like it out of steel, with real bark on, and a ladder inside, and a little seat. And then they waited for a really noisy night. And they dug up the real one, and they stuck in the pretend one. And in the morning, it was a tree. And nobody said anything. And it was quite a squash, you had to be thin."
SUBJECT = "Observation post tree, First World War camouflage, Solomon J Solomon 1916, steel tree replaced a real one at night"
ORIGIN = {
    "maker": "a soldier, he is inside it, he is quite thin",
    "today": "that is not a tree, no, do not point",
    "needs": "a biscuit, he has got it up there",
}
MUD, WIRE, TREE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # it is a tree and it is open, and there is a ladder in it, and the core is where he is sitting
    prof = [(-760, 470), (-670, 400), (-580, 360), (-490, 440), (-400, 495), (-310, 520), (-220, 535), (-130, 545), (-40, 548), (50, 545), (140, 535), (230, 520), (320, 495), (410, 450), (500, 400), (590, 370), (680, 345), (770, 320)]
    for r, (y, R) in enumerate(prof):
        k = max(8, round(math.tau * R / 88))
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; d = P(math.cos(a), 0, math.sin(a)); j1 = math.sin(n * 2.9 + r * 0.7); q = d * (R + 24 * math.sin(a * 5 + y * 0.004) + 8 * j1) + UP * y; gap = 0.86 if abs(y) < 420 else 0.4 if y > 0 else 0.55
            if np.linalg.norm(q) < 470 or np.linalg.norm(q) > 1095 or (d[2] < 0 and abs(math.atan2(d[0], -d[2])) < gap - 0.05 * math.sin(r * 2.1)): continue
            fill(w, q, W.unit(d + P(-d[2], 0, d[0]) * 0.22 * j1), W.unit(UP + P(-d[2], 0, d[0]) * 0.12 * j1), (math.tau * R / k * 0.9, 9, 86), W.BLUE if (3 * n + 2 * r) % 11 == 0 else WIRE if r in (4, 9, 13) else TREE, "it is made of iron and it has got real bark on", 446, 1130)
    # it has not got any leaves, and the top has come off
    for (b0, y0, L, up) in ((0.4, 640, 330, 0.8), (2.3, 560, 370, 0.5), (3.6, 690, 300, 1.0), (5.5, 600, 300, 0.7)):
        d = P(math.cos(b0), 0, math.sin(b0)); a_ = d * 360 + UP * y0; pts = [a_, a_ + d * L * 0.5 + UP * L * up * 0.35, a_ + d * L * 0.85 + UP * L * up * 0.8]; pts = [p_ * min(1, 1040 / np.linalg.norm(p_)) for p_ in pts]; tube(w, pts, [84, 58, 34], TREE, "it had not got a leaf on it", 8, 56, lambda t, k: W.BLUE if k % 4 == 2 else TREE)
    for n in range(17): a = math.tau * n / 17; d = P(math.cos(a), 0, math.sin(a)); (fill(w, d * 318 + UP * (850 + 26 * math.sin(n * 2.7)), W.unit(d + UP * 0.1), W.unit(UP + d * 0.2), (72, 15, 90 + 34 * math.sin(n * 2.7)), W.BLUE if n % 4 == 0 else TREE, "it had not got a leaf on it", 446, 1130) if True else None)
    # there is the ladder, and that is him, and he has got a telescope
    for e in (-1, 1): rod(P(e * 74 - 0, -770, -300), P(e * 74, -430, -330), 21, WIRE, "there was a ladder and it was a bit of a squash", 78)
    [fill(w, P(0, -740 + 72 * m, -305 - 6 * m), W.unit(P(0, 0.2, -1)), X, (21, 21, 118), W.BLUE if m % 2 else WIRE, "there was a ladder and it was a bit of a squash", 446, 1130) for m in range(5) if np.linalg.norm(P(0, -740 + 72 * m, -305)) > 474]
    c = P(0, 440, -330); [fill(w, c + P((i - 1) * 74, -6, -20 + (j_ - 0.5) * 74), UP, X, (68, 17, 68), W.BLUE if i == 1 else WIRE, "he had got a little seat up there", 446, 1130) for i in range(3) for j_ in range(2)]; f = -Z; sit(w, c + P(0, 14, 0), f, WIRE, 1.6, ((1.1, 1.8), (1.1, 1.7)), "he had got a little seat up there"); h = c + UP * 208; hd(h, 44, f, W.BLUE, MUD, "he had got a little seat up there", False); [fill(w, h + UP * (38 + 17 * m), W.unit(UP), Z, (118 - 50 * m, 16, 118 - 50 * m), WIRE if m == 0 else W.BLUE, "he had got a little seat up there", 446, 1130) for m in range(2)]; rod(h + f * 60, h + f * 210, 24, MUD, "he had got a little seat up there", 48)
    # and that is the real one, they have dug it up, and that is the painter
    FY = -800; pts = [P(660, FY + 60, -560), P(720, FY + 80, -380), P(780, FY + 100, -100), P(800, FY + 120, 160)]; tube(w, [p_ * min(1, 1030 / np.linalg.norm(p_)) for p_ in pts], [92, 80, 74, 66], TREE, "and that is the real one and they had dug it up", 10, 60, lambda t, k: W.BLUE if k % 4 == 0 else TREE)
    c = P(-430, FY + 24, -620); f = W.unit(P(0.7, 0, 0.6)); man(w, c, UP, f, MUD, 1.6, ((1.0, 1.7), (0.9, 1.3)), 0.2, part="a painter had gone out in the night and drawn it"); hd(c + UP * 314, 46, f, W.BLUE, WIRE, "a painter had gone out in the night and drawn it", False); [fill(w, c + UP * 356, UP, f, (128, 17, 128), MUD, "a painter had gone out in the night and drawn it", 446, 1130)]; fill(w, c + UP * 230 + f * 150, W.unit(-f + UP * 0.3), UP, (112, 14, 140), W.BLUE, "a painter had gone out in the night and drawn it", 446, 1130)
    # it is all mud, and there is wire, and it is ever so noisy
    for r in range(11):
        R = 40 + 92 * r; k = max(5, round(math.tau * R / 96))
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; x, z = math.cos(a) * R, math.sin(a) * R; g = lambda x, z: FY + 44 * math.sin(x / 130 + 1) * math.cos(z / 150) + 20 * math.sin(x / 60 + z / 80); q = P(x, g(x, z), z)
            if np.linalg.norm(q) > 1108: continue
            fill(w, q, W.unit(P((g(x - 30, z) - g(x + 30, z)) / 60, 1, (g(x, z - 30) - g(x, z + 30)) / 60)), P(-math.sin(a), 0, math.cos(a)), (87, 17, math.tau * R / k * 0.9), W.BLUE if q[1] < FY - 34 else MUD, "it was all mud and there was only one tree left", 446, 1130)
    for i in range(26):
        t = i * 0.52; a = math.radians(-20 + 7.6 * i); c = P(math.cos(a) * 820, FY + 110, math.sin(a) * 820); T = P(-math.sin(a), 0, math.cos(a)); d = P(math.cos(a), 0, math.sin(a)); [fill(w, c + (d * math.cos(b) + UP * math.sin(b)) * 66 + T * (j_ - 2) * 21, d * math.cos(b) + UP * math.sin(b), W.unit(P(0, 0, 0) - d * math.sin(b) + UP * math.cos(b) + T * 0.3), (15, 13, 74), W.BLUE if (i + j_) % 4 == 0 else WIRE, "and it was all wire", 446, 1130) for j_ in range(5) for b in [math.tau * j_ / 5]]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had got a little seat up there", "a painter had gone out in the night and drawn it", "there was a ladder and it was a bit of a squash", "and that is the real one and they had dug it up")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tree": eye([0, 200, -1950], [0, 0, 0], 70),
    "him": eye([-250, 750, -1700], [0, 560, -360], 40),
    "side": eye([1300, 100, -1500], [150, -250, -100], 60),
}
PARTS = {"nucleus": "Lightship", "membrane": "Signals", "cytoplasm": ("Ash", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Sunflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mantid", "Time", 4), ("Triturus", "Charge", 4), ("Spirobranchus", "Mass", 4), ("OrchidMantis", "Space", 4), ("Alucita", "Time", 4))]
HIVES = []
