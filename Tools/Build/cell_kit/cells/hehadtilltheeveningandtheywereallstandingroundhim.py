"""It is a needle and the hole is at the wrong end.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadtilltheeveningandtheywereallstandingroundhim"
SEED = 3696
NAME = "They All Had a Hole in Them and It Was Near the Point"
DESCRIPTION = "He was making a machine, and it was to do sewing. And his wife did sewing, and she did it all night, and he used to lie in bed and watch her arm. And he had got all of it, he had got the wheel, and he had got the handle, and it would not go. And he had put the hole at the top of the needle, because that is where it is. And he went to sleep on the bench. And he had a dream, and there was a king, and he had a very tall hat. And the king said, make me a machine that sews, and you have got until this evening. And he could not. And there was a drum. And they came to get him, and there were a hundred of them, and they had all got spears. And they were all round him in a ring, and they were pointing in, and they were coming up and they were going down, and they were coming up and they were going down. And he looked. And every one had got a hole in it, and it was right down near the point. And he said, excuse me, can I have a bit more time. And he woke up. And it was four o'clock, and it was cold, and he ran down with nothing on his feet. And he had made one by nine, out of a bit of wire. And it had a race against five ladies, and it won. And it has never once been a dream about the right thing for anybody else."
SUBJECT = "Elias Howe and the lockstitch sewing machine of 1845: his dream of a king's guards whose spears had eye-shaped holes near the tips, which gave him the eye-pointed needle."
ORIGIN = {
    "maker": "his wife, who did it all night",
    "today": "he is just about to say excuse me",
    "needs": "nine o'clock",
}
SPEARS, GUARDS, MACHINE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # and there were a hundred of them, and they had all got spears, and they were pointing in: and every one has got a hole in it, down near the point
    M_ = 58
    for n in range(M_):
        y = 0.94 - 1.62 * (n + 0.5) / M_; a = n * W.GOLDEN; rr = math.sqrt(max(0, 1 - y * y)); o = P(math.cos(a) * rr, y, math.sin(a) * rr)
        if o[2] < -0.80 or (o[1] < -0.45 and o[2] < 0): continue
        t = W.unit(np.cross(o, P(0.3, 1, 0.2))); v = np.cross(o, t); s0 = 530 + 90 * ((n * 0.7549) % 1); D_ = SPEARS if n % 3 else GUARDS
        fill(w, o * (s0 + 14), t, o, (20, 14, 50), W.BLUE, "and every one had got a hole in it near the point", 446, 1130)
        for e in (-1, 1): fill(w, o * (s0 + 68) + v * 26 * e, t, W.unit(o + v * 0.34 * e), (18, 15, 62), W.BLUE if n % 2 else D_, "and every one had got a hole in it near the point", 446, 1130); fill(w, o * (s0 + 128) + v * 26 * e, t, W.unit(o - v * 0.34 * e), (18, 15, 62), D_, "and every one had got a hole in it near the point", 446, 1130)
        fill(w, o * (s0 + 178), t, o, (44, 16, 38), D_, "and every one had got a hole in it near the point", 446, 1130); m_ = int((1080 - s0 - 200) // 70); [fill(w, o * (s0 + 236 + 70 * m), t, o, (24, 22, 66), W.BLUE if m % 3 == 1 else D_, "they were coming up and they were going down", 446, 1130) for m in range(m_)]
    # they were all round him in a ring
    for n in range(17):
        a = math.radians(-24 + 228 * n / 16); o = P(math.cos(a), 0, math.sin(a)); b = o * 930 + UP * (-560 + 36 * (n % 2)); f = -o; D_ = GUARDS if n % 2 else SPEARS
        if np.linalg.norm(b) > 1120: continue
        man(w, b, UP, f, D_, 1.15, ((1.6, 1.0), (0.4, 0.4)), 0.2, part="they were all round him in a ring"); h = b + UP * 224; hd(h, 40, f, W.BLUE, MACHINE, "they were all round him in a ring"); [fill(w, h + UP * (52 + 32 * m), f, UP, (52 - 14 * m, 14, 30), MACHINE if m % 2 else W.BLUE, "they were all round him in a ring", 446, 1130) for m in range(3)]
    # there was a king, and he had a very tall hat
    b = P(0, 560, 330); f = W.unit(P(0, -0.2, -1)); h = P(0, 690, 120); hd(h, 118, f, W.BLUE, GUARDS, "there was a king and he had a very tall hat"); [fill(w, h + UP * (100 + 52 * m) + P(math.cos(q), 0, math.sin(q)) * (104 - 6 * m + 14 * (m == 0)), P(math.cos(q), 0, math.sin(q)), UP, (math.tau * (104 - 6 * m) / 12 * 0.92, 14, 49), W.BLUE if m in (0, 4) else GUARDS if (m + z_) % 2 else SPEARS, "there was a king and he had a very tall hat", 446, 1130) for m in range(5) for z_ in range(12) for q in [math.tau * z_ / 12] if np.linalg.norm(h + UP * (100 + 52 * m)) < 1060]
    # and he is on the bench, and he has got all of it, he has got the wheel and the handle, and it will not go
    m0 = P(120, -700, -560); [fill(w, m0 + P(66 * i, 0, 60 * v), UP, X, (62, 34, 56), W.BLUE if v == 0 and i % 2 else MACHINE, "he had got the wheel and the handle and it would not go", 446, 1130) for i in range(-4, 5) for v in (-1, 0, 1)]; [fill(w, m0 + P(210, 52 + 58 * m, 0), -Z, UP, (74, 70, 54), W.BLUE if m == 1 else MACHINE, "he had got the wheel and the handle and it would not go", 446, 1130) for m in range(3)]; [fill(w, m0 + P(210 - 64 * m, 236 - 5 * m, 0), -Z, X, (56, 62, 60), W.BLUE if m == 3 else MACHINE, "he had got the wheel and the handle and it would not go", 446, 1130) for m in range(7) if np.linalg.norm(m0 + P(210 - 64 * m, 236, 0)) > 510]; [fill(w, m0 + P(-176, 180 - 52 * m, 0), -Z, UP, (44 - 9 * m, 40 - 9 * m, 48), W.BLUE if m == 2 else MACHINE, "he had got the wheel and the handle and it would not go", 446, 1130) for m in range(3)]
    wc = m0 + P(280, 200, 0); [fill(w, wc + P(0, math.cos(q), math.sin(q)) * 92, X, P(0, -math.sin(q), math.cos(q)), (32, 24, 50), W.BLUE if z_ % 3 == 0 else SPEARS, "he had got the wheel and the handle and it would not go", 446, 1130) for z_ in range(10) for q in [math.tau * z_ / 10]]
    b = P(-330, -720, -560); tube(w, [b, b + X * 110 + UP * 26, b + X * 190 + UP * 10], [52, 62, 40], MACHINE, "he went to sleep on the bench", 9, 38); hd(b + X * 238 + UP * 16, 48, P(0.2, 0.3, -1), W.BLUE, GUARDS, "he went to sleep on the bench"); tube(w, [b - X * 20, b - X * 140, b - X * 250 - UP * 10], [44, 34, 24], GUARDS, "he went to sleep on the bench", 8, 40); [fill(w, P(-420 + 92 * i, -800, -560 + 92 * v), UP, X, (88, 16, 88), W.BLUE if (i + v) % 4 == 0 else SPEARS if (i + v) % 2 else MACHINE, "he went to sleep on the bench", 446, 1130) for i in range(-1, 11) for v in (-1, 0, 1) if np.linalg.norm(P(-420 + 92 * i, -800, -560 + 92 * v)) < 1090]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and every one had got a hole in it near the point", "there was a king and he had a very tall hat", "he had got the wheel and the handle and it would not go", "he went to sleep on the bench")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "spears": eye([0, 40, -2050], [0, 0, 0], 88),
    "bench": eye([-60, -320, -1700], [-60, -560, -300], 58),
    "king": eye([700, 900, -1250], [0, 160, 0], 74),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Knotwork", "cytoplasm": ("Pip", "even"), "sky": "Attic"}
FLORA = [
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "PaperLantern", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "BleedingHeart", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Actias", "Space", 4), ("Vipera", "Charge", 4), ("BarnOwl", "Time", 4), ("Comet", "Time", 4), ("Nightjar", "Space", 3))]
HIVES = []
