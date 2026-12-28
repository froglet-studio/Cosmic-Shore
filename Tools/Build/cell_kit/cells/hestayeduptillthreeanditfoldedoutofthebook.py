"""It is a very small jumping thing and it is as big as a door.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hestayeduptillthreeanditfoldedoutofthebook"
SEED = 3663
NAME = "He Glued Its Feet Down and It Still Would Not Keep Still"
DESCRIPTION = "He had a little brass tube with a glass at each end, and he had a ball of water with a lamp behind it, so that there would be enough light. And he looked at everything there was in the house. And he looked at the point of a needle and it was not sharp. And he looked at a full stop and it was a big splodge. And he looked at some cork and it had little rooms in it, and he said, I will call those cells. And then there was a flea. And you could not get it to keep still. And so he gave it some brandy, and it lay down. And it had a suit of armour on, and it was all polished. And he drew it, and it was as big as a cat, and you had to fold it out of the book. And a man in London bought the book, and he sat up until two in the morning, and he said it was the most ingenious one he had ever read. And there was a louse as well, and it was holding a hair, and that one was even bigger. And he had let it have its dinner on his arm. And people had thought that it would be ugly in there. And he said, it is not, it is the things that we make that are ugly, when you get up close. And he had a row with Newton, and there is not a picture of him."
SUBJECT = "Robert Hooke's Micrographia, 1665, the great fold-out engraving of a flea, the needle point, the full stop and the cork cells, seen with his microscope and water globe lamp."
ORIGIN = {
    "maker": "a man with a very small brass tube",
    "today": "it has had some brandy and it is thinking about it",
    "needs": "him to unfold it a bit more",
}
FLEA, PAGE, BRASS = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # it had a suit of armour on, and it was all polished: big plates one over another, over the top and round the back, and the core is in it
    for m in range(9):
        x0 = -470 + 130 * m; R = 640 * math.sqrt(max(0.05, 1 - ((x0 - 60) / 800) ** 2)); k = round(math.tau * R / 84)
        for u in range(2):
            for z_ in range(k):
                q = math.tau * z_ / k; o = P(0, math.cos(q) * 0.94, math.sin(q)); p = P(x0 + 62 * u + 46 * math.cos(q), 0, 0) + o * (R + 34 - 26 * u) + UP * 40
                if p[2] < 0 and math.hypot(p[0] - 20, p[1]) < 455: continue                # you can see in
                (fill(w, p, W.unit(o - X * 0.34), W.unit(X + o * 0.34), (math.tau * R / k * 0.94, 11, 66), W.BLUE if u == 0 and z_ % 4 == 0 else BRASS if m % 3 == 1 else FLEA, "it had a suit of armour on and it was all polished", 446, 1130) if 500 < np.linalg.norm(p) < 1096 else None)
        for g in (-1, 1): b = P(x0 + 90, 40 + (R + 40) * 0.80 * 0.94, g * (R + 40) * 0.56); (rod(b, b + W.unit(P(0.9, 0.5, 0.35 * g)) * 120, 13, W.BLUE, "and there were hairs on it and they were as thick as a pencil", 38, 3) if np.linalg.norm(b) < 1000 else None)
    h = P(-700, -20, -230); ball(h, 176, FLEA, "it was as big as a cat and you had to fold it out", 56, 17, lambda q: W.BLUE if q[0] > 0.55 else FLEA); ball(h + P(-60, 50, -150), 50, PAGE, "it was as big as a cat and you had to fold it out", 22, 14); [tube(w, [h + P(-110, -120, -40 * e), h + P(-150, -250, -50 * e), h + P(-120, -390, -60 * e)], [30, 22, 11], FLEA, "it was as big as a cat and you had to fold it out", 7, 44) for e in (-1, 1)]; [rod(h + P(-120, 110, -30 * e), h + P(-210, 230, -50 * e), 14, W.BLUE, "it was as big as a cat and you had to fold it out", 36, 3) for e in (-1, 1)]
    for (x, z, kx, ky, fx, S) in ((-430, -470, -190, -300, -330, 1.0), (-90, -520, -10, -230, -300, 1.05), (330, -410, 330, 320, 120, 1.5)):   # and it could jump over the church: the back ones are the biggest
        for g in (1, -1):
            a_ = P(x, -380, z * g); kn = a_ + P(kx, ky, -50 * g); ft = kn + P(-fx * 0.2 + (150 if S > 1.2 else -60), -330 * (1.5 if S > 1.2 else 0.7), -20 * g); tl = ft + P(-170, -40, 0)
            for (c1, c2, r1, r2) in ((a_, kn, 62 * S, 40 * S), (kn, ft, 40 * S, 22 * S), (ft, tl, 22 * S, 14)): tube(w, [c1, (c1 + c2) / 2, c2], [r1, (r1 + r2) / 2 * 1.08, r2], FLEA if g > 0 or S > 1.2 else BRASS, "it could jump right over the church", 8, 54, lambda t, k: W.BLUE if t > 0.86 else FLEA) if np.linalg.norm(c2) < 1140 else None
    for i in range(-7, 8):                                                     # you had to fold it out of the book
        for j in range(-4, 5):
            x, z = 126 * i, 120 * j; y = -800 + 34 * abs(((i + 7) % 5) - 2.5) ; p = P(x, y, z); (fill(w, p, W.unit(P(-0.25 if (i + 7) % 5 < 2.5 else 0.25, 1, 0)), X, (118, 10, 114), W.BLUE if (i + 7) % 5 == 0 or (j % 2 == 0 and i % 3 == 0) else PAGE, "it was as big as a cat and you had to fold it out", 446, 1130) if np.linalg.norm(p) < 1090 else None)
    b0 = P(690, 760, -330); d = W.unit(P(-0.62, -0.66, -0.10)); u, v_ = W.tangent_pair(d)     # a little brass tube with a glass at each end
    for m in range(8): R = (92, 92, 72, 72, 72, 54, 54, 34)[m]; [fill(w, b0 + d * 62 * m + (u * math.cos(q) + v_ * math.sin(q)) * R, u * math.cos(q) + v_ * math.sin(q), d, (math.tau * R / 11 * 0.93, 15, 58), W.BLUE if m in (1, 4) else BRASS, "he had a little brass tube with a glass at each end", 446, 1130) for z_ in range(11) for q in [math.tau * z_ / 11] if np.linalg.norm(b0 + d * 62 * m) < 1090]
    gl = P(-430, 760, -430); ball(gl, 112, BRASS, "there was a ball of water with a lamp behind it", 40, 13, lambda q: W.BLUE if q[0] * 0.7 + q[1] * 0.7 > 0.75 else BRASS); lp = gl + P(-210, -10, 20); [fill(w, lp + UP * (34 * m - 40) + P(math.cos(q), 0, math.sin(q)) * (30 - 7 * m), P(math.cos(q), 0.2, math.sin(q)), UP, (30, 13, 34), PAGE, "there was a ball of water with a lamp behind it", 446, 1130) for m in range(4) for q in [math.tau * z_ / 5 for z_ in range(5)]]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had a little brass tube with a glass at each end", "there was a ball of water with a lamp behind it", "and there were hairs on it and they were as thick as a pencil", "it could jump right over the church", "it was as big as a cat and you had to fold it out")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "flea": eye([0, 60, -2050], [0, -40, 0], 86),
    "face": eye([-900, 60, -1650], [-420, -60, -200], 60),
    "legs": eye([900, -500, -1450], [100, -240, 0], 76),
}
PARTS = {"nucleus": "Microscope", "membrane": "Tracery", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "PaperLantern", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Waterscorpion", "Charge", 4), ("Symphysodon", "Time", 4), ("Fox", "Time", 2), ("Musca", "Mass", 4), ("Shoebill", "Space", 4))]
HIVES = []
