"""It is red and it is green, and there is a policeman inside.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itworkedverywellandtheneverybodyforgotaboutit"
SEED = 3717
NAME = "It Went Off Bang and They Did Not Have One for Fifty Years"
DESCRIPTION = "The members of parliament could not get across the road. And two of them had been run over. So a man who did railways said, I have got the very thing. And he put up a pillar, and it was twenty feet high, and it was green and it had gold leaves on the top. And it had arms, and when they stuck out you stopped, and when they hung down you could go but you were to be careful. And at night it had a lamp, and it was red, and it was green, and it was gas. And there was a policeman, and he stood at the bottom of it with a handle. And everybody came to see it, and that made it worse. And the horses did not know what green was. And the cabmen said that it was a liberty. And it worked very well, for three weeks. And then one night in January there was a smell. And he thought, that is a funny smell. And he went to light it. And it went off bang, and it took off his hat and it took off his whiskers, and the horses of the guards went straight through the park. And they said, well, that is that, then. And they took it down, and everybody went back to running for it. And it was fifty years before anybody had another go. And they still will not stop for a man in a hat."
SUBJECT = "The first traffic light, John Peake Knight's gas-lit semaphore outside the Houses of Parliament in 1868, which exploded."
ORIGIN = {
    "maker": "a man who did railways",
    "today": "fifty years",
    "needs": "somebody who can smell something funny",
}
RED, GREEN, HORSES = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # it had a lamp at the top, and it was red on one side and it was green on the other, and the core is what is burning in it
    S = 8
    for n in range(S):
        a0, a1_ = math.tau * (n - 0.5) / S, math.tau * (n + 0.5) / S; A = P(math.cos(a0) * 650, 0, math.sin(a0) * 650); B = P(math.cos(a1_) * 650, 0, math.sin(a1_) * 650); o = W.unit(A + B); t = W.unit(B - A); L = np.linalg.norm(B - A); D_ = RED if o[0] < -0.3 else GREEN if o[0] > 0.3 else None
        rod(A - UP * 380, A + UP * 380, 38, HORSES, "he put up a pillar and it had a lamp on the top", 60, 5)
        for i in range(6):
            for j_ in range(9):
                q = (A + B) / 2 + t * L * ((i + 0.5) / 6 - 0.5) * 0.92 + UP * (-344 + 86 * j_)
                if D_ is None and (j_ not in (0, 8)): continue
                fill(w, q, o, UP, (L / 6 * 0.86, 9, 80), W.BLUE if j_ in (0, 8) or (i + j_) % 5 == 0 else D_, "it was red and it was green and it was gas", 446, 1130)
    for r in range(5): R = 650 - 118 * r; y = 420 + 74 * r; k = max(8, round(math.tau * R / 100)); [fill(w, P(math.cos(a) * R, y, math.sin(a) * R), W.unit(P(math.cos(a) * 0.55, 1, math.sin(a) * 0.55)), P(math.cos(a), 0, math.sin(a)), (math.tau * R / k * 0.92, 11, 108), W.BLUE if n % 4 == 0 else GREEN, "it had gold leaves on the top", 446, 1130) for n in range(k) for a in [math.tau * n / k] if (n + r) % 7]
    # it went off bang
    for n in range(13):
        a = math.tau * n / 13; o = W.unit(P(math.cos(a), 0.95 + 0.35 * (n % 2), math.sin(a))); t = P(-math.sin(a), 0, math.cos(a)); b0 = o * 690; tube(w, [b0, b0 + o * 120 + t * 20, b0 + o * 230 - t * 16, b0 + o * (320 + 50 * (n % 2))], [30, 60, 44, 8], RED, "it went off bang", 7, 44, lambda t, k: W.BLUE if k == 1 else RED)
    # and it had arms, and when they stuck out you stopped
    for e, dn in ((-1, 0.0), (1, -0.62)):
        d = W.unit(P(e, dn, -0.12)); n_ = W.unit(np.cross(d, UP)); u_ = np.cross(n_, d); u_ = u_ if u_[1] > 0 else -u_; c = P(690 * e, 40, -60)
        for i in range(7): [fill(w, c + d * (30 + 58 * i) + u_ * 50 * j_, n_, d, (47, 13, 54), W.BLUE if i == 5 else RED if e < 0 else GREEN, "when they stuck out you stopped", 446, 1130) for j_ in (-1, 0, 1)]
    # the pillar, all twenty feet of it
    for j_ in range(8): R = 120 - 7 * j_ if j_ < 7 else 170; [fill(w, P(math.cos(v) * R, -1010 + 74 * j_, math.sin(v) * R), P(math.cos(v), 0, math.sin(v)), UP, (math.tau * R / 10 * 0.9, 13, 69), W.BLUE if j_ in (0, 4) else GREEN, "he put up a pillar and it had a lamp on the top", 446, 1130) for v in [math.tau * m / 10 for m in range(10)]]
    # there was a policeman at the bottom, and it took off his hat and it took off his whiskers
    b = P(-240, -960, -430); f = W.unit(P(0.4, 0, -0.9)); man(w, b, W.unit(UP - X * 0.2), f, HORSES, 1.75, ((1.0, 2.5), (1.0, 2.4)), 0.4, part="there was a policeman and it took off his hat"); h = b + W.unit(UP - X * 0.2) * 343; hd(h, 60, f, W.BLUE, RED, "there was a policeman and it took off his hat"); c = h + P(-150, 170, -60); tube(w, [c, c + UP * 50 - X * 16, c + UP * 104 - X * 34, c + UP * 130 - X * 40], [74, 62, 42, 10], HORSES, "there was a policeman and it took off his hat", 9, 34, lambda t, k: W.BLUE if k == 0 else HORSES); [fill(w, h + P(60 + 34 * m, 30 + 40 * m, -80), P(0, 0, -1), W.unit(P(1, 0.5 * m, 0)), (16, 11, 40), W.BLUE, "it took off his whiskers", 446, 1130) for m in range(4)]
    # the horses went straight through the park, and the cabs went with them
    for n in range(8):
        a = math.radians(-58 + 296 * n / 7); o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)) * (1 if n % 2 else 1); c = o * 720 - UP * 800; f = W.unit(t + UP * (0.45 if n % 2 else 0.1) + o * 0.3); beast(w, c, W.unit(UP - t * (0.45 if n % 2 else 0.1)), f, HORSES if n % 3 else W.BLUE, 1.6, part="the horses of the guards went straight through the park", trim=RED)
    for r in range(4): R = 480 + 104 * r; k = round(math.tau * R / 104); [fill(w, P(math.cos(a) * R, -825 + 8 * r, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (94, 10, 96), W.BLUE if (n + r) % 4 == 0 else GREEN if r % 2 else HORSES, "the members could not get across the road", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.sin(a) > -0.72]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a policeman and it took off his hat", "it took off his whiskers", "when they stuck out you stopped", "the horses of the guards went straight through the park")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "lamp": eye([100, 80, -2200], [0, -60, 0], 74),
    "policeman": eye([-500, -600, -1650], [-120, -700, -200], 60),
    "bang": eye([800, 1000, -1300], [0, 150, 0], 78),
}
PARTS = {"nucleus": "Candles", "membrane": "Gaslights", "cytoplasm": ("Grain", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "BleedingHeart", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Phoenicopterus", "Charge", 4), ("Dytiscus", "Time", 4), ("Beaver", "Mass", 2), ("Aix", "Space", 4), ("WaterBug", "Mass", 4))]
HIVES = []
