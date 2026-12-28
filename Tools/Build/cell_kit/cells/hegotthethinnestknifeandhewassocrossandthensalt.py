"""It is a very thin chip and he has sent it back twice.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hegotthethinnestknifeandhewassocrossandthensalt"
SEED = 3685
NAME = "He Did It to Be Rude and They Asked Him for Some More"
DESCRIPTION = "He was the cook, and he did not like being told. And there was a man at table nine, and he was very rich, and he had some fried potatoes. And he sent them back. And he said, they are too thick. And the cook looked at them. And he did some more, and they were thinner. And the plate came back again. And the lady who carried it did not say anything, she only put it down. And he said, right. And he got the sharpest knife there was. And he cut it so thin that you could see the lake through it. And he boiled it in the fat until it was hard, so that you could not get a fork in it. And he put on so much salt. And he threw it on the plate, and it went like leaves. And he stood behind the door and he looked through the crack. And the man picked one up, with his fingers. And it went crunch. And everybody in the whole dining room looked round. And he had another one. And then the lady at table ten said, can we have what he is having. And after that he had his own place, and there was a basket on every table, and rich people had to stand in a queue, he would not let them in first. And it was his sister who did it really, she dropped a bit in by accident. And you cannot have only one."
SUBJECT = "George Crum, cook at Moon's Lake House in Saratoga Springs in 1853, and the invention of the potato chip for a customer who sent his fries back; his sister Kate Wicks."
ORIGIN = {
    "maker": "a man at table nine",
    "today": "he is looking through the crack in the door",
    "needs": "table ten, who would like what he is having",
}
SALT, COOK, CHIPS = W.TEAMS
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
    # he threw it on the plate, and it went like leaves: every one is a saddle, and you could see the lake through it
    for n in range(50):
        t = (n + 0.5) / 50; y = 0.86 - 1.28 * t; a = n * W.GOLDEN; rr = math.sqrt(max(0, 1 - y * y)); R = 700 + 260 * ((n * 0.7549) % 1); c = P(math.cos(a) * rr, y, math.sin(a) * rr) * R
        if c[2] < -300 and abs(c[0]) < 420 and abs(c[1]) < 400: continue
        nrm = W.unit(c * 0.6 / R + P(math.sin(n * 1.9), math.cos(n * 2.7), math.sin(n * 0.8)) * 0.7); u, v = W.tangent_pair(nrm); S = 124 + 30 * ((n * 0.5698) % 1); D_ = (CHIPS, CHIPS, CHIPS, COOK, CHIPS)[n % 5]
        for i in range(-1, 2):
            for j in range(-1, 2):
                if abs(i) + abs(j) == 2: wd = 0.62
                else: wd = 0.92
                p = c + u * S * 0.62 * i + v * S * 0.62 * j + nrm * S * 0.24 * (i * i - j * j); (fill(w, p, W.unit(nrm - u * 0.62 * i + v * 0.62 * j), u, (S * 0.60 * wd, 11, S * 0.60 * wd), W.BLUE if i == 0 and j == 0 and n % 2 else D_, "he cut it so thin that you could see the lake through it", 446, 1130) if 470 < np.linalg.norm(p) < 1100 else None)
    # and he put on so much salt
    for n in range(90): a = n * W.GOLDEN; R = 500 + 480 * ((n * 0.7549) % 1); y = 640 - 1000 * ((n * 0.5698) % 1); c = P(math.cos(a) * R, y, math.sin(a) * R); (fill(w, c, W.unit(P(math.sin(n), 1, math.cos(n))), W.unit(P(math.cos(n * 2), 0.3, 1)), (24, 24, 24), W.BLUE if n % 3 else SALT, "he put on so much salt", 446, 1130) if 480 < np.linalg.norm(c) < 1080 else None)
    sh = P(420, 800, -330); sd_ = W.unit(P(-0.55, -0.75, -0.2)); s1, s2 = W.tangent_pair(sd_); [fill(w, sh + sd_ * hh + (s1 * math.cos(q) + s2 * math.sin(q)) * rr, s1 * math.cos(q) + s2 * math.sin(q), sd_, (math.tau * rr / 12 * 0.92, 14, 58), W.BLUE if hh in (-90, 90) else SALT, "he put on so much salt", 446, 1130) for hh, rr in ((-90, 78), (-30, 80), (30, 84), (90, 92)) for q in [math.tau * z_ / 12 for z_ in range(12)]]; disc(sh + sd_ * 124, sd_, 90, SALT, "he put on so much salt", 36, 14, )
    # the table, and the plate, and he picked one up with his fingers, and it went crunch
    for r in range(4): R = 90 + 118 * r; k = max(7, round(math.tau * R / 108)); [fill(w, P(math.cos(q) * R, -640 - (0 if r < 3 else 14), math.sin(q) * R * 0.86 - 330), UP, P(math.cos(q), 0, math.sin(q)), (math.tau * R / k * 0.92, 15, 108), W.BLUE if (z_ + r) % 2 else SALT, "there was a man at table nine", 446, 1130) for z_ in range(k) for q in [math.tau * z_ / k] if 520 < np.linalg.norm(P(math.cos(q) * R, -640, math.sin(q) * R * 0.86 - 330)) < 1080]
    for n in range(20): q = math.tau * n / 20; fill(w, P(math.cos(q) * 512, -704, math.sin(q) * 440 - 330), P(math.cos(q), 0, math.sin(q)), UP, (132, 13, 108), W.BLUE if n % 5 == 0 else SALT, "there was a man at table nine", 446, 1130) if np.linalg.norm(P(math.cos(q) * 512, -704, math.sin(q) * 440 - 330)) < 1090 else None
    for r in (74, 128, 176): k = round(math.tau * r / 50); [fill(w, P(math.cos(q) * r - 20, -606 + 0.0008 * r * r, math.sin(q) * r - 520), W.unit(P(-math.cos(q) * 0.3, 1, -math.sin(q) * 0.3)), P(math.cos(q), 0, math.sin(q)), (math.tau * r / k * 0.92, 11, 46), W.BLUE if r == 176 else COOK, "the plate came back again", 446, 1130) for z_ in range(k) for q in [math.tau * z_ / k]]
    for n in range(9): q = math.tau * n / 9; c = P(math.cos(q) * 62 - 20, -548 + 26 * (n % 3), math.sin(q) * 62 - 520); nn = W.unit(P(math.sin(n * 2), 1, math.cos(n * 3))); u, v = W.tangent_pair(nn); [fill(w, c + u * 26 * i + nn * 8 * i * i, W.unit(nn - u * 0.5 * i), u, (46, 10, 25), CHIPS, "the plate came back again", 446, 1130) for i in (-1, 0, 1)]
    for (x, z, D_, up_) in ((-430, -560, COOK, 0), (430, -560, SALT, 1), (-300, -140, SALT, 0), (330, -120, COOK, 0)):
        b = P(x, -800, z); f = W.unit(P(-x, 0, -330 - z)); man(w, b, UP, f, D_, 1.45, ((1.7, 1.0) if x < 0 else (1.2, 0.8), (1.0, 0.8)), 0.0, part="everybody in the whole dining room looked round") if 520 < np.linalg.norm(b + UP * 200) and np.linalg.norm(b) < 1140 else None; hd(b + UP * 282, 46, f if x < -400 else P(0.6 * -np.sign(x), 0, -0.8), W.BLUE, (CHIPS, COOK)[D_ is COOK], "everybody in the whole dining room looked round") if np.linalg.norm(b + UP * 282) > 520 else None
    # he stood behind the door and he looked through the crack
    dc = P(-760, -230, -330); al = W.unit(P(0.75, 0, -0.65)); nn = W.unit(np.cross(al, UP)); nn = nn if nn[2] < 0 else -nn
    for i in range(-2, 3):
        for j in range(-4, 5): p = dc + al * 82 * i + UP * 84 * j; gap = i == 1; (fill(w, p, nn, UP, (77, 20, 79), W.BLUE if (i in (-1, 0) and j in (2, 3)) else COOK if (i + j) % 6 else CHIPS, "he stood behind the door and he looked through the crack", 446, 1130) if not gap and 520 < np.linalg.norm(p) < 1090 else None)
    h = dc + al * 82 + UP * 120 + nn * 14; hd(h, 40, nn, W.BLUE, SALT, "he stood behind the door and he looked through the crack"); [fill(w, h + UP * (46 + 42 * m) + P(math.cos(q), 0, math.sin(q)) * (34 + 14 * m), P(math.cos(q), 0, math.sin(q)), UP, (30 + 8 * m, 12, 39), W.BLUE if m < 2 else SALT, "he stood behind the door and he looked through the crack", 446, 1130) for m in range(3) for q in [math.tau * z_ / 7 for z_ in range(7)]]; tube(w, [h - UP * 60, h - UP * 170, h - UP * 290], [32, 34, 38], SALT, "he stood behind the door and he looked through the crack", 7, 40)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he stood behind the door and he looked through the crack", "the plate came back again", "everybody in the whole dining room looked round", "he put on so much salt")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "chips": eye([0, 60, -2050], [0, 0, 0], 86),
    "table": eye([60, -160, -1750], [-20, -480, -300], 60),
    "door": eye([-160, 120, -1600], [-500, -160, -260], 60),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Fishbones", "cytoplasm": ("Fork", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Artichoke", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cockroach", "Time", 4), ("Babirusa", "Mass", 4), ("Gallus", "Space", 4), ("Macrotermes", "Charge", 4), ("Symphysodon", "Time", 4))]
HIVES = []
