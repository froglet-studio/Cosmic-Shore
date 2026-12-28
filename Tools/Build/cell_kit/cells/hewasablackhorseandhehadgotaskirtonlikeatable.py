"""It is only Dave. Dave, take it off. It is not Dave.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "hewasablackhorseandhehadgotaskirtonlikeatable"
SEED = 4044
NAME = "He Danced and He Fell Down and Then They Sang Him Up Again"
DESCRIPTION = "It is a horse and it is not very like a horse, it is a big round black table with a cloth on, and there is a man in the middle, and he has got a face with a red tongue. And it is May day and it is in Cornwall, and there are flags and bluebells on every single drainpipe. And they were singing at midnight, outside the pub, and it was quite quiet. And then in the morning the door opens and he comes out of the stable, and the drums go. And he goes round and round and his skirt swings out, and there is a lady with a stick with a pad on it and she shows him where to go. And if he gets you under the skirt then you will have a baby. And then he goes all slow, and he goes down on the ground, and everybody strokes him, and the song goes sad. And then there is a big bang on the drum, and up he goes. And there are two of them and they are cross with each other."
SUBJECT = "Padstow Obby Oss, May Day, teaser with club, Old Oss and Blue Ribbon Oss, accordions and drums"
ORIGIN = {
    "maker": "a lady with a stick, she is showing him the way",
    "today": "up, up, no, not me, UP, him, him",
    "needs": "a sit down, and a stable, and one more go",
}
OSS, SKIRT, FLAGS = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # that is the oss, he is a big round table with a cloth on, and the core is looking out of the top, and his skirt is going round
    PO = "he is a horse and he is as round as a table"; FY = -800
    for r in range(7):
        R = 440 + 76 * r; k = round(math.tau * R / 84); y = -40 - (30 * r if r < 4 else 90 + 74 * (r - 3)) + 0; y = -330 + (6 - r) * 8 if r < 6 else -330
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; tl = 0.16 * math.sin(a + 0.6); q = P(math.cos(a) * R, -250 + R * tl, math.sin(a) * R)
            if 505 < np.linalg.norm(q) < 1085: fill(w, q, W.unit(P(-0.16 * 0.56, 1, -0.16 * 0.82)), P(math.cos(a), tl, math.sin(a)), (math.tau * R / k * 0.9, 14, 73), W.BLUE if r == 6 and n % 3 == 0 else FLAGS if r == 5 else OSS, PO, 446, 1130)
    PK = "and that is his skirt and it goes round when he does"
    for n in range(60):
        a = math.tau * n / 60; tl = 0.16 * math.sin(a + 0.6); fl = 0.5 + 0.35 * math.sin(7 * a)
        for m in range(4): R = 930 + 34 * fl * m * 0.7; q = P(math.cos(a) * R, -250 + 930 * tl - 46 - 78 * m, math.sin(a) * R); fill(w, q, W.unit(P(math.cos(a), 0.4 * fl, math.sin(a)) + P(-math.sin(a), 0, math.cos(a)) * 0.5 * math.cos(7 * a)), W.unit(P(0.35 * math.cos(a) * fl, -1, 0.35 * math.sin(a) * fl)), (93, 13, 75), W.BLUE if m == 3 and n % 2 else SKIRT, PK, 446, 1130) if np.linalg.norm(q) < 1088 and not (math.sin(a) < -0.62 and m > 1) else None
    # that is his head, it is a mask, it is on the core, it has got a pointy hat and a red tongue and he is ever so fierce
    PF = "that is his face and it has got a red tongue"
    for m in range(6): R = 400 - 62 * m; k = max(6, round(math.tau * R / 80)); [fill(w, q, W.unit(P(math.cos(a), 0.65, math.sin(a))), W.unit(P(-0.65 * math.cos(a), 1, -0.65 * math.sin(a))), (math.tau * R / k * 0.9, 14, 96), W.BLUE if (n + m) % 4 == 0 else SKIRT if (n - m) % 4 == 1 else OSS, PF, 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (m % 2)) / k] for q in [P(math.cos(a) * R, 330 + 92 * m, math.sin(a) * R)] if np.linalg.norm(q) > 500]
    for e in (-1, 1): ball(P(e * 160, 130, -484), P(66, 50, 26), W.BLUE, PF, 26, 14); ball(P(e * 150, 120, -512), P(24, 26, 14), SKIRT, PF, 14, 12); [fill(w, P(e * (80 + 56 * g), 226 + 16 * g, -470 + 8 * g), W.unit(P(0, 0.4, -1)), W.unit(P(e, 0.35, 0)), (26, 22, 55), FLAGS, PF, 446, 1130) for g in range(3)]
    [fill(w, P((g - 3) * 46, -110 + 10 * abs(g - 3), -506 + 5 * abs(g - 3)), W.unit(P(0, 0, -1)), UP, (20, 20, 52), W.BLUE, PF, 446, 1130) for g in range(7)]; tube(w, [P(0, -170, -520), P(20, -230, -640), P(10, -330, -700)], [44, 38, 26], SKIRT, PF, 7, 50, lambda t, k: W.BLUE if k == 0 else SKIRT, th=12)
    # that is the teaser, she has got a stick with a pad on, and those are the drums, and those are the flags
    PT_ = "she shows him where to go and he goes there"; c = P(-420, FY + 12, -740); f = W.unit(P(0.6, 0, 0.45)); man(w, c, UP, W.unit(P(0.6, 0, -0.5)), FLAGS, 1.8, ((0.8, 1.9), (0.3, 0.4)), 0.35, part=PT_); hd(c + UP * 353, 49, W.unit(P(0.6, 0.2, -0.6)), W.BLUE, SKIRT, PT_, True); p0 = c + UP * 330 + P(110, 0, -60); d = W.unit(P(0.75, 0.6, 0.1)); [fill(w, p0 + d * (30 + 60 * g), W.unit(np.cross(d, Z)), d, (17, 17, 56), W.BLUE if g % 2 else FLAGS, PT_, 446, 1130) for g in range(3)]; disc(p0 + d * 260, -Z, 74, SKIRT, PT_, 30, 14, lambda t: W.BLUE if t < 0.4 else SKIRT)
    for (i, (x, z)) in enumerate(((440, -720), (650, -480), (-690, -440))): c = P(x, FY + 12, z); f = W.unit(P(-0.6 * np.sign(x), 0, -0.6)); man(w, c, UP, f, (FLAGS, SKIRT, FLAGS)[i], 1.6, ((0.6, 1.4), (0.9, 0.9)), 0.1, part="and those are the drums and they go boom boom boom"); hd(c + UP * 314, 43, f, W.BLUE, OSS, "and those are the drums and they go boom boom boom", i == 1); dr = c + f * 110 + UP * 150; [fill(w, dr + P(math.cos(b), 0, math.sin(b)) * 66 + UP * 48 * m, P(math.cos(b), 0, math.sin(b)), UP, (49, 12, 45), W.BLUE if (n + m) % 3 == 0 else SKIRT, "and those are the drums and they go boom boom boom", 446, 1130) for m in range(2) for b in [math.tau * n / 8 for n in range(8)] for n in [int(b * 8 / math.tau + .5)]]; disc(dr + UP * 78, UP, 62, W.BLUE, "and those are the drums and they go boom boom boom", 24, 12)
    for g in range(4):
        a0 = math.radians(30 + 90 * g + 10); a1 = a0 + math.radians(100)
        for i in range(15): t = i / 14; a = a0 + (a1 - a0) * t; q = P(math.cos(a) * 850, 560 - 200 * math.sin(math.pi * t), math.sin(a) * 850); [fill(w, q - UP * 40 * m, W.unit(P(-math.cos(a), 0, -math.sin(a))), UP, (62 - 26 * m, 12, 38), (FLAGS, W.BLUE, SKIRT)[i % 3], "there were flags and there were bluebells on all of the drainpipes", 446, 1130) for m in range(2)] if np.linalg.norm(q) < 1080 else None

    for i in range(8):
        a = math.radians(14 + (166 - (14)) * i / max(1, 8 - 1)); c = P(math.cos(a) * 840, FY + 10, math.sin(a) * 840); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (FLAGS, OSS)[i % len((FLAGS, OSS))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.4, ((0.2, 0.3), (0.7, 1.9)), 0.15, part="everybody sang it and it never stopped all day"); hd(c + UP * 1.4 * 196, 27 * 1.4, W.unit(f + UP * 0.3), W.BLUE, (FLAGS, OSS)[(i + 1) % len((FLAGS, OSS))], "everybody sang it and it never stopped all day", i % 3 == 0)

    floors.lay(w, "whirl", FY - 6, "that is the street and it goes down to the sea", FLAGS, SKIRT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he is a horse and he is as round as a table", "that is his face and it has got a red tongue", "she shows him where to go and he goes there")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "oss": eye([-80, 200, -1950], [0, 30, 0], 86),
    "teaser": eye([-100, -300, -1950], [-330, -520, -700], 44),
    "above": eye([700, 1250, -1250], [0, -60, 0], 62),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Bunting", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Corythosaurus", "Mass", 2), ("PeacockSpider", "Time", 4), ("Centrocercus", "Space", 4), ("ViolinBeetle", "Charge", 4), ("Paradisaea", "Mass", 4))]
HIVES = []
