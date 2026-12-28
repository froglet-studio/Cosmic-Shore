"""It is some moss and it is about as big as your thumb.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadalookatitandthenhegotup"
SEED = 3547
NAME = "Somebody Had Bothered to Make It All the Way Out There"
DESCRIPTION = "They had taken his horse, and they had taken his compass, and they had taken his coat. And they had a look in his boots, and one of them had got a hole in it, so they gave them back. And they gave him his hat back as well, and that was a good thing, because he had got all his notes in it. And then they went off. And there was nothing whichever way he looked, and it was five hundred miles to anybody, and it was the rainy season, and there were lions. And he sat down on the ground. And he thought, well, that is that then. And he was looking at his feet. And there was some moss. And it was a tiny bit. And it was in flower, and it had got a root, and it had got little leaves, and it had got little cups on sticks. And every bit of it was done properly. And he had a really good look at it. And he thought, somebody has gone to a lot of trouble over that, and there is nobody here to see it. And then he thought, there is me. So he got up, and he did not know which way it was, and he went. And there was a village, and it was only at sunset."
SUBJECT = "Mungo Park, the Scottish explorer, robbed and stripped near Kooma in West Africa in August 1796, given heart by a small moss in fructification, later called Fissidens bryoides; his notes kept in the crown of his hat."
ORIGIN = {
    "maker": "nobody he could see, and that was the point",
    "today": "he has been sitting there since they took his coat",
    "needs": "a village at sunset",
}
CUP, MOSS, SAND = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    def shoot(pts, wide, m, part):                                           # and it had got little leaves, in two rows, all of them done properly
        pts = [np.array(p, float) for p in pts]; seg = [np.linalg.norm(b - a) for a, b in zip(pts, pts[1:])]; T = sum(seg)
        def at(u):
            d = min(max(u, 0), 0.9999) * T
            for a, b, l in zip(pts, pts[1:], seg):
                if d <= l: return a + (b - a) * d / l
                d -= l
            return pts[-1]
        for j in range(m):
            u = (j + 0.5) / m; p = at(u); t = W.unit(at(u + 0.04) - at(u - 0.04)); o = W.unit(p); sd = W.unit(np.cross(t, o)); fill(w, p, o, t, (30, 26, T / m * 0.9), W.BLUE if j % 5 == 0 else CUP if j % 5 == 3 else MOSS, part, 446, 1130)
            for e in (-1, 1):
                L_ = wide * (0.45 + 0.75 * math.sin(math.pi * min(1, u * 0.86 + 0.12))); d_ = W.unit(sd * e + t * 0.75); k = max(2, round(L_ / 58))
                [fill(w, p + d_ * (26 + L_ * (i + 0.5) / k) + o * 14 * math.sin(i * 0.9 + j), W.unit(o + 0.25 * e * sd), d_, (66 * (1 - 0.62 * i / k), 13, L_ / k * 0.93), W.BLUE if i == k - 1 and j % 2 else MOSS, part, 446, 1130) for i in range(k)]
    for g, (x, m) in enumerate(((-1, 22), (1, 22))): shoot([P(x * 150, -640, -170), P(x * 500, -430, -200), P(x * 690, 0, -190), P(x * 640, 430, -170), P(x * 400, 760, -140), P(x * 130, 900, -130)], 190, m, "it had got little leaves")
    for x in (-1, 1): shoot([P(x * 90, -640, 170), P(x * 470, -330, 300), P(x * 620, 140, 330), P(x * 520, 560, 300)], 170, 11, "there was a tiny bit of it"); shoot([P(x * 330, -700, -330), P(x * 700, -520, -360), P(x * 920, -230, -330)], 130, 7, "there was a tiny bit of it")
    shoot([P(0, -640, 120), P(0, -300, 480), P(0, 200, 640), P(0, 600, 520)], 200, 12, "there was a tiny bit of it")
    for n, (x, y, z, tx, ty, tz) in enumerate(((-330, -560, -300, -330, 560, -330), (300, -560, -300, 380, 420, -350), (-760, -420, -250, -860, 420, -130), (780, -420, -250, 900, 330, -120), (30, 520, 260, 20, 940, 60))):   # and it had got little cups on sticks
        a, b = P(x, y, z), P(tx, ty, tz); md = (a + b) / 2 + P(0.12 * x, 0, -90 if abs(x) < 400 else 0); md = md * max(1, 500 / np.linalg.norm(md)); a = a * max(1, 480 / np.linalg.norm(a)); tube(w, [a, md, b], [15, 13, 13], CUP, "it had got little cups on sticks", 5, 52, lambda t, k: W.BLUE if int(t * 20) % 5 == 0 else CUP); u_ = W.unit(b - md)
        for h in range(4): r_ = (34, 62, 74, 66)[h]; [fill(w, b + u_ * (22 + 46 * h) + W.tangent_pair(u_)[0] * math.cos(q) * r_ + W.tangent_pair(u_)[1] * math.sin(q) * r_, W.tangent_pair(u_)[0] * math.cos(q) + W.tangent_pair(u_)[1] * math.sin(q), u_, (r_ * 0.64, 14, 46), W.BLUE if h == 3 else CUP, "it had got little cups on sticks", 446, 1130) for z_ in range(8) for q in [math.tau * z_ / 8]]
        for z_ in range(8): q = math.tau * z_ / 8; A, B = W.tangent_pair(u_); v = A * math.cos(q) + B * math.sin(q); fill(w, b + u_ * 232 + v * 76, v, W.unit(u_ + 0.7 * v), (20, 10, 62), SAND if z_ % 2 else W.BLUE, "it had got little cups on sticks", 446, 1130)
    m0 = P(20, -690, -640); sit(w, m0, P(-0.3, 0.2, -1), SAND, 1.9, ((0.9, 1.0), (1.3, 1.9)), "he sat down on the ground"); hc = m0 + P(0, 250, -20); hd(hc, 62, P(-0.2, 0.3, -1), SAND, W.BLUE, "he sat down on the ground")
    disc(hc + UP * 66, UP, 112, SAND, "they gave him his hat back", 34, 13, lambda t: W.BLUE if t > 0.75 else SAND); tube(w, [hc + UP * 80, hc + UP * 190], [58, 50], SAND, "they gave him his hat back", 9, 36, lambda t, k: CUP if t < 0.4 else SAND); [fill(w, hc + P(-60 + 44 * i, 214 + 9 * (i % 2), -4), P(0.3 * (i - 1), 1, 0), X, (50, 9, 40), W.BLUE, "he had got all his notes in it", 446, 1130) for i in range(4)]
    for e in (-1, 1): bt = P(300 + 120 * (e > 0), -770, -640); tube(w, [bt + UP * 150, bt + UP * 40, bt, bt + P(-80, -8, -30)], [48, 40, 42, 32], CUP if e < 0 else SAND, "one of his boots had got a hole in it", 9, 38, lambda t, k, e=e: W.BLUE if t < 0.2 or (e > 0 and k == 2) else CUP if e < 0 else SAND)
    for n in range(3): x = -760 + 110 * n; man(w, P(x, -720 - 30 * n, 60 + 130 * n), UP, P(-0.6, 0, 0.8), SAND, 1.5, ((0.8, 1.2), (0.7, 1.0)), 0.8, hat=CUP, part="they went off")
    for r in range(11):                                                       # and there was nothing whichever way he looked
        for i in range(-10, 11):
            x = i * 96; z = -720 + 144 * r; y = -800 + 46 * math.sin(x * 0.006 + z * 0.004) + 0 * r; p = P(x, y, z)
            if np.linalg.norm(p) < 1115: fill(w, p, P(-0.27 * math.cos(x * 0.006 + z * 0.004), 1, -0.18 * math.cos(x * 0.006 + z * 0.004)), X, (136, 14, 90), W.BLUE if (i + r * 3) % 9 == 0 else CUP if (i * 2 + r) % 11 == 0 else SAND, "there was nothing whichever way he looked", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had got all his notes in it", "they gave him his hat back", "he sat down on the ground", "one of his boots had got a hole in it", "it had got little cups on sticks", "it had got little leaves", "there was a tiny bit of it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "moss": eye([0, 100, -2050], [0, 40, 0], 78),
    "cups": eye([-640, 360, -1500], [-120, 180, 0], 72),
    "him": eye([360, -420, -1550], [40, -240, 0], 70),
}
PARTS = {"nucleus": "Croziers", "membrane": "Tussock", "cytoplasm": ("Spore", "even"), "sky": "Lowpass"}
FLORA = [
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DevilsClaw", "element": "Charge", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "DragonTree", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1},
    {"species": "Boojum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Argyroneta", "Mass", 4), ("Hydrochoerus", "Time", 4), ("FeatherStar", "Charge", 4), ("Beaver", "Space", 2), ("SandDollar", "Time", 4))]
HIVES = []
