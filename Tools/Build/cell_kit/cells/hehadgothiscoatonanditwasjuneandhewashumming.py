"""It is a chair and it has not got a seat.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadgothiscoatonanditwasjuneandhewashumming"
SEED = 3676
NAME = "He Would Not Have Another One and You Can Hear It Squeak"
DESCRIPTION = "His father had made it for him, and it was only a card table chair, and he had cut the legs off. And it was so low that his nose was nearly on the keys. And he took it everywhere, in a case. And it went to Moscow. And after a while there was not any seat, it was only a sort of cross, made out of wood. And he still sat on it. And he had got a coat on, and a scarf, and a hat, and two pairs of gloves, and it was June. And before he played he put his arms in a bucket of hot water, for twenty minutes. And he did thirty little tunes that are really all the same one. And he hums. You can hear him, he is doing it all the way through, and they could not get it off. And you can hear the chair. And a man in the shop said, there is somebody else on this one. And then when he was thirty one he said, I am not doing concerts any more, there are people there. And he did it all in a room, with a machine. And he would ring you up at three in the morning and he would talk until you had gone to sleep. And they shot one of them off into space, and it is still going, and it is out past everything. And if somebody finds it then they will hear him hum. And it is in a glass box."
SUBJECT = "Glenn Gould's folding chair, made by his father, with no seat left, his humming on the Goldberg Variations, and his Bach prelude on the Voyager golden record."
ORIGIN = {
    "maker": "his father, who had a saw",
    "today": "he is humming",
    "needs": "the bucket of hot water",
}
CHAIR, KEYS, HIM = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # after a while there was not any seat, it was only a sort of cross: the chair is as big as a house and the core is where you would sit
    legs = [(-420, -470), (420, -470), (420, 470), (-420, 470)]
    for n, (x, z) in enumerate(legs):
        o = legs[(n + 1) % 4 if n % 2 == 0 else (n - 1) % 4]; tp = P(x * 1.02, 70 if z < 0 else 860, z * 1.12); bt = P(x * 1.24, -790, z * 1.10)
        for v in (-1, 1): rod(bt + X * 34 * v, tp + X * 34 * v, 46, W.BLUE if v > 0 and n % 2 else CHAIR, "his father had cut the legs off", 86, 0) if False else [fill(w, bt + (tp - bt) * (m + 0.5) / 10 + X * 30 * v, P(0, 0, -1 if z < 0 else 1), W.unit(tp - bt), (54, 60, np.linalg.norm(tp - bt) / 10 * 0.94), W.BLUE if m in (2, 7) else CHAIR, "his father had cut the legs off", 446, 1130) for m in range(10) if 500 < np.linalg.norm(bt + (tp - bt) * (m + 0.5) / 10 + X * 30 * v) < 1096]
    for (a_, b_) in ((P(-430, -420, -520), P(430, -420, -520)), (P(-430, -420, 520), P(430, -420, 520)), (P(-520, -470, -470), P(-520, -470, 470)), (P(520, -470, -470), P(520, -470, 470))):
        d = W.unit(b_ - a_); L = np.linalg.norm(b_ - a_); k = int(L // 86); [fill(w, a_ + d * L * (m + 0.5) / k + UP * 38 * v, W.unit(np.cross(d, UP)), d, (36, 44, L / k * 0.93), W.BLUE if m % 4 == 2 else CHAIR, "his father had cut the legs off", 446, 1130) for m in range(k) for v in (0, 1)]
    for e in (-1, 1): a_, b_ = P(-520 * e, -410, -500), P(520 * e, -410, 500); d = W.unit(b_ - a_); L = np.linalg.norm(b_ - a_); [fill(w, a_ + d * L * (m + 0.5) / 16 + UP * (16 * e), UP, d, (92, 26, L / 16 * 0.93), W.BLUE if m % 5 == 2 else CHAIR, "it was only a sort of cross made out of wood", 446, 1130) for m in range(16) if np.linalg.norm(a_ + d * L * (m + 0.5) / 16) > 500]
    for r in range(4):                                                        # the back of it, with the padding coming out
        for i in range(-4, 5): p = P(92 * i, 490 + 90 * r, 540 + 26 * math.cos(i * 0.4)); (fill(w, p, W.unit(P(0.06 * i, 0, -1)), UP, (88, 24, 86), W.BLUE if (i + r) % 4 == 0 else CHAIR if r in (0, 3) else HIM, "it squeaks on the record", 446, 1130) if np.linalg.norm(p) < 1092 else None)
    # it was so low that his nose was nearly on the keys: the keys go round the front in a big bend, one long keyboard
    n_ = 46
    for i in range(n_):
        a = math.radians(176 + 188 * i / (n_ - 1)); o = P(math.cos(a), 0, math.sin(a)); y = -560 - 60 * math.sin(math.radians(188) * i / (n_ - 1)); al = P(-o[2], 0, o[0]); [fill(w, o * R + UP * y, UP, o, (math.radians(188) / n_ * R * 0.90, 22, 112), W.BLUE if i % 4 else KEYS, "his nose was nearly on the keys", 446, 1130) for R in (760,) if np.linalg.norm(o * R + UP * y) < 1086]
        if i % 7 not in (2, 6): fill(w, o * 738 + al * math.radians(188) / n_ * 370 + UP * (y + 34), UP, o, (32, 34, 130), KEYS, "his nose was nearly on the keys", 446, 1130)
        fill(w, o * 660 + UP * (y + 50), W.unit(-UP * 0 + o), UP, (math.radians(188) / n_ * 660 * 0.94, 16, 120), KEYS if i % 3 else HIM, "his nose was nearly on the keys", 446, 1130) if np.linalg.norm(o * 660 + UP * (y + 50)) > 505 else None
    # him, with his coat on and his scarf, in june
    b = P(-430, -700, -560); f = W.unit(P(0.7, -0.25, 0.4)); sit(w, b, W.unit(P(0.7, 0, 0.4)), HIM, 2.0, ((1.5, 1.0), (1.4, 0.9)), "he had got his coat on and it was june"); h = b + UP * 270 + P(50, 0, 20); hd(h, 76, P(0.4, -0.2, -0.8), W.BLUE, KEYS, "he had got his coat on and it was june"); [fill(w, h - UP * 84 + P(math.cos(q), 0, math.sin(q)) * 58, P(math.cos(q), 0.3, math.sin(q)), P(-math.sin(q), 0, math.cos(q)), (40, 18, 38), CHAIR if z_ % 2 else W.BLUE, "he had got his coat on and it was june", 446, 1130) for z_ in range(9) for q in [math.tau * z_ / 9]]; disc(h + UP * 72, UP, 92, HIM, "he had got his coat on and it was june", 32, 14); [fill(w, h + UP * (98 + 34 * m) + P(math.cos(q), 0, math.sin(q)) * 48, P(math.cos(q), 0, math.sin(q)), UP, (38, 13, 32), HIM, "he had got his coat on and it was june", 446, 1130) for m in range(2) for q in [math.tau * z_ / 8 for z_ in range(8)]]
    # and he hums, and they could not get it off: it goes up out of him and round and off into space
    pts = [h + P(60, 60, -80)] + [P(math.cos(a) * R, y, math.sin(a) * R) for a, R, y in ((math.radians(250), 600, 60), (math.radians(300), 640, 240), (math.radians(350), 700, 380), (math.radians(40), 660, 640), (math.radians(110), 560, 880))]; tube(w, pts, [16, 26, 32, 38, 44, 50], HIM, "you can hear him and they could not get it off", 6, 62, lambda t, k: W.BLUE if int(t * 26) % 3 == 0 else HIM)
    rc = P(560, 700, -330); [fill(w, rc + (X * math.cos(q) + W.unit(P(0, 0.8, 0.6)) * math.sin(q)) * R, W.unit(P(0, 0.6, -0.8)), X * math.cos(q) + W.unit(P(0, 0.8, 0.6)) * math.sin(q), (math.tau * R / 20 * 0.92, 13, 42), W.BLUE if R == 90 or z_ % 5 == 0 else KEYS, "they shot one of them off into space and it is still going", 446, 1130) for R in (46, 90, 134, 178) for z_ in range(20 if R > 60 else 10) for q in [math.tau * z_ / (20 if R > 60 else 10)] if np.linalg.norm(rc) + R < 1150]
    bk = P(430, -640, -640); [fill(w, bk + P(math.cos(q), 0, math.sin(q)) * (74 + 9 * m) + UP * (44 * m - 60), P(math.cos(q), -0.2, math.sin(q)), UP, (math.tau * 80 / 10 * 0.92, 13, 42), W.BLUE if m == 1 else CHAIR, "he put his arms in a bucket of hot water", 446, 1130) for m in range(4) for q in [math.tau * z_ / 10 for z_ in range(10)] if np.linalg.norm(bk) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had got his coat on and it was june", "you can hear him and they could not get it off", "they shot one of them off into space and it is still going", "he put his arms in a bucket of hot water", "it was only a sort of cross made out of wood")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "chair": eye([0, 60, -2050], [0, -20, 0], 88),
    "him": eye([120, -260, -1750], [-140, -460, -300], 60),
    "side": eye([1250, 620, -1100], [0, 0, 0], 78),
}
PARTS = {"nucleus": "Gramophones", "membrane": "Planets", "cytoplasm": ("Note", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Stapelia", "element": "Time", "count": 3, "cap": 6, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("CoconutCrab", "Time", 4), ("Firefish", "Charge", 4), ("Zalophus", "Space", 2), ("Osprey", "Charge", 3), ("Zanclus", "Mass", 4))]
HIVES = []
