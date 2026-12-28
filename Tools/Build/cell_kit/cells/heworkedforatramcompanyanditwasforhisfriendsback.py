"""It is a lot of little teeth and they have let go.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "heworkedforatramcompanyanditwasforhisfriendsback"
SEED = 3695
NAME = "It Came Open on the Steps of the Opera House"
DESCRIPTION = "He was a big man, and he had a friend with a bad back who could not do his boots up. And it was buttons, and there were eighteen on each one, and you had a special hook. And he thought, what if they all did it at once. And he made one, and it had hooks on this side and it had eyes on that side, and there was a little sledge that ran up the middle. And he took it to the fair, and millions of people went past it, and they went to look at the big wheel. And he sold twenty, and it was to the post office, for the bags. And he did it again, and it was in a skirt. And there was a lady, and she had one, and she was going up some steps. And it was very quiet. And it started at the bottom. And it went all the way up by itself, prrrrrt, and there was nothing she could do. And you had to take it out before you washed it and sew it in again after, and there was a little book. And then there was a man from Sweden, and he was sad, and so he worked all night, and he made the teeth small and he gave them each a dimple to sit in. And they held hands. And somebody did it up and down on a boot, and he said, listen to that, it is called what it says. And there is always a bit of your shirt in it."
SUBJECT = "Whitcomb Judson's clasp locker of 1893, the first zip fastener, which kept bursting open, and Gideon Sundback's hookless fastener with dimpled teeth."
ORIGIN = {
    "maker": "a big man with a friend who could not do his boots up",
    "today": "it has got to the top all by itself",
    "needs": "the bit of your shirt",
}
CLOTH, TEETH, LADY = W.TEAMS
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
    # there were hooks on this side and there were eyes on that side: they are together at the top and at the bottom, and it has come open in the middle, and that is where the core is
    N = 34
    def ed_(t, e): y = 1010 - 2010 * t; op = max(0, math.sin(math.pi * min(1, max(0, (t - 0.10) / 0.80)))) ** 0.8; return P(e * (26 + 600 * op), y * (1.0 if abs(y) < 900 else 0.99), -120 + 90 * op)
    for e in (-1, 1):
        for n in range(N):
            t = (n + (0.25 if e > 0 else -0.25) + 0.5) / N; c = ed_(t, e); d = W.unit(ed_(t + 0.01, e) - ed_(t - 0.01, e)); o = W.unit(np.cross(d, Z) * 1.0); o = o if o[0] * e > 0 else -o
            if not 505 < np.linalg.norm(c) < 1085: continue
            fill(w, c + o * 16, -Z, o, (34, 44, 92), W.BLUE if n % 6 == 0 else TEETH, "the teeth had each got a dimple to sit in", 446, 1130); fill(w, c - o * 40 , -Z, d, (36, 52, 44), TEETH, "the teeth had each got a dimple to sit in", 446, 1130) if np.linalg.norm(c - o * 40) > 500 else None
            for m in range(1, 6): p = c + o * (24 + 84 * m) + Z * (40 * math.sin(t * 22 + m * 0.9) + 26 * m); sl = 40 * 22 / 2010 * math.cos(t * 22 + m * 0.9); (fill(w, p, W.unit(P(0, 0, -1) - d * sl), o, (2010 / N * 1.12, 12, 79), W.BLUE if m == 5 or (m == 1 and n % 2) else LADY if (n + m) % 9 == 0 else CLOTH, "he had made it and it was in a skirt", 446, 1130) if 505 < np.linalg.norm(p) < 1090 else None)
    # there was a little sledge that ran up the middle, and it has got a handle
    sc = P(0, 760, -230)
    for (x, y, wd, h) in ((0, 60, 190, 60), (-62, -4, 80, 66), (62, -4, 80, 66), (-46, -70, 74, 64), (46, -70, 74, 64), (0, -132, 92, 56)): fill(w, sc + P(x, y, 0), -Z, UP, (wd * 0.92, 36, h * 0.92), W.BLUE if y == -132 else LADY, "there was a little sledge that ran up the middle", 446, 1130)
    for z_ in range(18): q = math.tau * z_ / 18; fill(w, sc + P(66 * math.cos(q), -260 + 120 * math.sin(q), -44), -Z, P(-66 * math.sin(q), 120 * math.cos(q), 0), (30, 20, 34), W.BLUE if z_ % 4 == 0 else LADY, "there was a little sledge that ran up the middle", 446, 1130)
    # she was going up some steps, and it was very quiet
    for r in range(6):
        y = -880 + 62 * r; z = -640 + 96 * r; [(fill(w, P(98 * i, y, z), UP, X, (94, 15, 91), W.BLUE if (i + r) % 6 == 0 else CLOTH if r % 2 else LADY, "she was going up the steps of the opera house", 446, 1130) if 505 < np.linalg.norm(P(98 * i, y, z)) < 1092 else None) for i in range(-7, 8)]; [(fill(w, P(98 * i, y - 32, z - 48), -Z, X, (94, 11, 42), LADY if r % 2 else CLOTH, "she was going up the steps of the opera house", 446, 1130) if 505 < np.linalg.norm(P(98 * i, y - 32, z - 48)) < 1092 else None) for i in range(-7, 8)]
    b = P(-330, -760, -500); f = W.unit(P(0.3, 0, 1)); [(fill(w, b + UP * (24 + 50 * m) + P(math.cos(q), 0, math.sin(q)) * (128 - 17 * m), W.unit(P(math.cos(q), 0.35, math.sin(q))), UP, (math.tau * (128 - 17 * m) / 12 * 0.92, 13, 47), W.BLUE if m == 0 else LADY, "there was nothing that she could do", 446, 1130) if z_ != 9 else None) for m in range(6) for z_ in range(12) for q in [math.tau * z_ / 12]]; hd(b + UP * 356, 56, P(0.8, 0, -0.5), W.BLUE, TEETH, "there was nothing that she could do"); tube(w, [b + UP * 290 + X * 50, b + UP * 210 + X * 130 - Z * 30, b + UP * 130 + X * 40 - Z * 110], [25, 23, 19], LADY, "there was nothing that she could do", 7, 36)
    b = P(400, -790, -560); f = W.unit(P(-0.8, 0, -0.4)); tube(w, [b + UP * 10, b + UP * 120, b + UP * 230, b + UP * 290], [96, 110, 96, 60], CLOTH, "he was a big man and he had a friend with a bad back", 11, 44, lambda t, k: W.BLUE if k % 5 == 0 else CLOTH); hd(b + UP * 356, 58, f, W.BLUE, LADY, "he was a big man and he had a friend with a bad back"); [rod(b + UP * 250 + np.cross(UP, f) * 80 * e, b + UP * 330 + np.cross(UP, f) * 150 * e, 24, CLOTH, "he was a big man and he had a friend with a bad back", 38, 3) for e in (-1, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a little sledge that ran up the middle", "the teeth had each got a dimple to sit in", "there was nothing that she could do", "he was a big man and he had a friend with a bad back")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "zip": eye([0, 40, -2050], [0, 0, 0], 88),
    "lady": eye([-60, -260, -1750], [-20, -520, -300], 60),
    "side": eye([1150, 500, -1200], [0, 0, 0], 78),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Chandeliers", "cytoplasm": ("Button", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owl", "Space", 2), ("Ailurus", "Mass", 4), ("Fox", "Time", 2), ("Anglerfish", "Charge", 2), ("Tapirus", "Mass", 2))]
HIVES = []
