"""He has not worked out how you stop.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadnotthoughtaboutstopping"
SEED = 3841
NAME = "He Came In on Wheels and He Was Playing the Violin"
DESCRIPTION = "It is a very big mirror and it was five hundred pounds. John Joseph Merlin, in Soho. It was in about 1760. He made clocks, and he made a silver swan that eats a fish, and he made a chair that you could drive yourself, and he had made some shoes, and they had little metal wheels on. Nobody had ever seen them. And there was a party, at Mrs Cornelys's, and it was a masked one, and everybody was there. And he thought that he would come in on them. And he thought that it would be good if he was playing the violin. And the doors opened. And he came in very fast, and it was beautiful, everybody said so, he went all down the room, and he was playing. And he had not thought about how you stop. He had not thought about how you turn a corner either. And at the end of the room there was a mirror. He could see a man coming the other way with a violin. And he went straight in it. And it was in bits, and so was the violin, and so was he, a bit. And it was a hundred years before anybody made any that went round corners. He was all right. He went to the next one as a barmaid, and he had a bar on wheels, and he served people as he went past."
SUBJECT = "john joseph merlin, inventor of roller skates, crashing into a mirror at carlisle house soho while playing the violin"
ORIGIN = {
    "maker": "a clock maker who had made some shoes with wheels on",
    "today": "he can see a man coming the other way with a violin",
    "needs": "something to hold on to",
}
FRAME, MERLIN, GLASS = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # it is a very big mirror and he has just gone in it
    def ov(a, k): return P(math.cos(a) * 700 * k, math.sin(a) * 560 * k + 90, 0)
    for r in range(5):
        k1 = 0.60 + 0.088 * r; kk = 26 + 4 * r
        for n in range(kk):
            if (n * 7 + r * 5) % 6 == 0: continue
            a = math.tau * (n + 0.35 * (r % 3)) / kk; c = ov(a, k1); ex = 1.0 - r / 4.6; d = W.unit(P(math.cos(a), math.sin(a), 0)); h_ = (n * 0.618 + r * 0.31) % 1; q = c + Z * (230 - 420 * ex * h_) + d * 34 * ex
            if np.linalg.norm(q) < 470: continue
            n_ = W.unit(P(0.9 * ex * math.sin(5 * h_ * math.tau), 0.9 * ex * math.cos(3 * h_ * math.tau), -1)); al = W.unit(d - n_ * (d @ n_)); fill(w, q, n_, al, (40 + 38 * h_, 8, 56), W.BLUE if (n + r) % 4 == 0 else GLASS, "it was a very big mirror", 446, 1130)
    for i in range(54):
        a = i * 2.39996; u = (i * 0.618) % 1; v = (i * 0.7549) % 1; d = W.unit(P(math.cos(a), math.sin(a) * 0.9, -0.55 - 0.5 * v)); q = d * (560 + 420 * u); al = W.unit(d + P(0.4 * math.sin(i), 0.4 * math.cos(i), 0)); (fill(w, q, W.unit(np.cross(al, P(math.sin(3 * i), 1, 0.3))), al, (17 + 26 * v, 7, 50 + 56 * (1 - u)), W.BLUE if i % 3 == 0 else GLASS, "it was in bits", 446, 1130) if q[1] > -520 else None)
    # it had a gold frame with curly bits
    for r in range(3):
        kk = 54
        for n in range(kk): a = math.tau * n / kk; c = ov(a, 1.07 + 0.072 * r) + Z * (200 - 40 * (r == 1)); t_ = W.unit(ov(a + 0.03, 1.1) - ov(a - 0.03, 1.1)); d = W.unit(P(math.cos(a), math.sin(a), 0)); L = np.linalg.norm(ov(a + math.tau / kk, 1.07 + 0.072 * r) - ov(a, 1.07 + 0.072 * r)); (fill(w, c, W.unit(d * (r - 1) * 0.9 - Z), t_, (45, 14, L * 0.93), W.BLUE if r == 1 and n % 3 == 0 else FRAME, "it was five hundred pounds", 446, 1130) if np.linalg.norm(c) < 1110 else None)
    for i in range(10):
        a = math.tau * (i + 0.5) / 10; c = ov(a, 1.30) + Z * 190; e = 1 if i % 2 else -1; d = W.unit(P(math.cos(a), math.sin(a), 0)); t_ = P(-d[1], d[0], 0) * e
        if np.linalg.norm(c) > 1010: continue
        tube(w, [c + (d * math.sin(b) + t_ * math.cos(b)) * (74 - 9 * b) for b in [0.75 * j_ for j_ in range(8)]], [24, 23, 21, 19, 17, 15, 13, 11], FRAME, "it was five hundred pounds", 5, 34)
    # he has got the violin, and he has not worked out how you stop
    FY = -700; c = P(-150, FY + 40, -560); lean = W.unit(P(0.42, 1, 0.10)); f = W.unit(P(1, -0.05, 0.30)); man(w, c, lean, f, MERLIN, 2.0, ((1.5, 2.1), (1.7, 1.7)), 1.15, part="he had not thought about stopping"); h = c + lean * 392; hd(h, 54, f, W.BLUE, W.BLUE, "he had not thought about stopping", True); [fill(w, h + f * 34 + W.unit(np.cross(lean, f)) * e * 26 + lean * 6, f, lean, (24, 14, 14), GLASS, "he had not thought about stopping", 446, 1130) for e in (-1, 1)]
    for i in range(7): t = i / 6; [fill(w, c + lean * (250 - 26 * i) - f * (50 + 40 * i) + UP * 34 * math.sin(1.4 * i) + Z * e * (20 + 8 * i), W.unit(np.cross(f, Z)), f, (40, 9, 44), MERLIN if (i + e) % 3 else W.BLUE, "he had not thought about stopping", 446, 1130) for e in (-1, 1)]
    v0 = c + lean * 326 + f * 96 - Z * 40; vd = W.unit(f * 1 - UP * 0.05 - Z * 0.5); vs = W.unit(np.cross(vd, UP)); vn = np.cross(vs, vd)
    for i in range(9): t = i / 8; wd = 46 * (1 - 0.45 * math.exp(-((t - 0.5) / 0.14) ** 2)) * math.sin(math.pi * (0.12 + 0.76 * t)) ** 0.4; [fill(w, v0 + vd * 17 * i + vs * wd * m * 0.66, vn, vd, (wd * 0.62, 22, 16), FRAME, "and he was playing", 446, 1130) for m in (-1, 0, 1)]
    rod(v0 + vd * 150, v0 + vd * 290, 15, FRAME, "and he was playing", 34); rod(v0 + vd * 60 + vn * 32 - vs * 150, v0 + vd * 70 + vn * 32 + vs * 170, 9, W.BLUE, "and he was playing", 44)
    # little metal wheels
    for s_ in ((c + f * 104 - Z * 26), (c - f * 128 + Z * 20)):
        for e in (-1, 1): ce = s_ + f * 34 * e - UP * 22; [fill(w, ce + (f * math.cos(b) + UP * math.sin(b)) * 19, W.unit(f * math.cos(b) + UP * math.sin(b)), W.unit(-f * math.sin(b) + UP * math.cos(b)), (24, 9, 13), W.BLUE if n % 2 else GLASS, "they had little metal wheels on", 446, 1130) for n in range(8) for b in [math.tau * n / 8]]
    # it is all down the room, and everybody is looking
    for r in range(7):
        R = 84 + 104 * r; k = max(8, round(math.tau * R / 104))
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; q = P(math.cos(a) * R, FY - 34, math.sin(a) * R - 130)
            if np.linalg.norm(q) > 1120 or np.linalg.norm(q) < 460: continue
            fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (98, 7, math.tau * R / k * 0.92), W.BLUE if (n + r) % 5 == 0 or abs(q[2] + 520 - 0.28 * q[0]) < 52 and q[0] < -120 else GLASS, "everybody was there", 446, 1130)
    for i, (x, z) in enumerate(((-640, -240), (-520, -90), (-760, -20), (480, -420), (620, -300), (560, -130), (740, -100), (330, -600))):
        c = P(x, FY - 26, z); f = W.unit(P(-x, 0, -300 - z)); C = (MERLIN, FRAME)[i % 4 == 3]; man(w, c, UP, f, C, 1.12, ((0.5, 2.5) if i % 2 else (1.4, 1.6), (0.6, 2.3)), 0.1, part="it was a masked one"); h = c + UP * 220; hd(h, 32, f, W.BLUE, C, "it was a masked one", i % 2 == 0); s_ = W.unit(np.cross(UP, f)); [fill(w, h + f * 34 + s_ * e * 17 + UP * 8, f, s_, (17, 11, 30), C, "it was a masked one", 446, 1130) for e in (-1, 1)]
        if i % 2 == 0: [fill(w, c + UP * (28 + 38 * m) + P(math.cos(b), 0, math.sin(b)) * (92 - 22 * m), W.unit(P(math.cos(b), 0.5, math.sin(b))), UP, (math.tau * (92 - 22 * m) / 10 * 0.88, 9, 38), W.BLUE if m == 0 and n % 2 else C, "it was a masked one", 446, 1130) for m in range(3) for n in range(10) for b in [math.tau * n / 10]]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and he was playing", "he had not thought about stopping", "they had little metal wheels on", "it was five hundred pounds", "it was a masked one")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "merlin": eye([-250, -150, -1750], [-60, -440, -500], 46),
    "mirror": eye([0, 100, -1950], [0, 80, 0], 64),
    "room": eye([900, 0, -1500], [100, -450, -300], 50),
}
PARTS = {"nucleus": "Lightship", "membrane": "Chandeliers", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Macaw", "Time", 3), ("Corythosaurus", "Space", 2), ("PeacockSpider", "Charge", 4), ("Velociraptor", "Mass", 2), ("Parasaurolophus", "Charge", 2))]
HIVES = []
