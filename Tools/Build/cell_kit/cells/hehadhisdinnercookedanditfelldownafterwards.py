"""Can you hear a creak? I can hear a creak. It is fine.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadhisdinnercookedanditfelldownafterwards"
SEED = 3976
NAME = "He Wanted It Up by Christmas and It Fell Down Again After"
DESCRIPTION = "It is a tower, and it is a house, and it is as tall as a cathedral. And he was the richest boy in England. And he wanted it to be quick. And he had five hundred men, and they did it in the day, and then he had another five hundred, and they did it all night with torches. And he gave them all beer. And they did it so fast that they forgot about the bottom, there was not a proper bottom to it. And it fell down. And he said, oh, I did not see it, what a shame, build it again. And he wanted his Christmas dinner cooked in the new kitchen, and the bricks were still wet. And they brought it in, and he ate it, and the kitchen fell down. And he had a dwarf to open the door, so that the door looked bigger. And it was forty feet. And he sold it. And then it fell down again, and the new man was in at the time, and he did not hear it."
SUBJECT = "William Beckford, Fonthill Abbey, James Wyatt, collapse of the octagonal tower 1825, five hundred workmen by torchlight, Christmas dinner"
ORIGIN = {
    "maker": "a boy, well, he is a man now, he is ever so rich",
    "today": "faster, no, do not look at the bottom, look at the top",
    "needs": "Christmas dinner, eat it quickly",
}
TOWER, TORCH, GARDEN = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # those are the bits, they are all coming down, and he did not see it, he was out
    for i in range(66):
        t = (i * 0.7549) % 1; a = i * W.GOLDEN; q = P(560 + 330 * t ** 0.7 + 60 * math.cos(a), 620 - 1330 * t + 90 * math.sin(a * 2), 300 * math.sin(a) * (0.4 + t) - 80)
        if not 480 < np.linalg.norm(q) < 1080: continue
        n_ = W.unit(P(math.sin(i * 1.7), math.cos(i * 2.3), math.sin(i * 3.1))); fill(w, q, n_, W.tangent_pair(n_)[0], (62 + 24 * (i % 2), 30, 56 + 20 * (i % 3)), W.BLUE if i % 5 == 0 else TORCH if i % 7 == 3 else TOWER, "it fell down and he was cross because he had not seen it", 446, 1130)
    # it is a tower and it has got eight sides, and it is coming down, and the core is the bit in the middle that he forgot
    PT_ = "they did it so fast that they forgot about the bottom"; FY = -800
    def Q(y): lean = max(0, y + 100) / 1000; return P(70 * lean + 210 * lean * lean, 0, 0)
    for m in range(21):
        y = FY + 40 + 84 * m; R = 560 if m < 13 else 560 - 0 * m; R = 530 if m < 13 else (460 if m < 14 else 330 - 17 * (m - 14)); 
        for s in range(8):
            a0 = math.tau * (s + 0.5) / 8; n_ = P(math.cos(a0), 0, math.sin(a0)); T = P(-math.sin(a0), 0, math.cos(a0)); L = R * math.tan(math.pi / 8); k = max(2, round(2 * L / 84))
            for i in range(k):
                x = -L + (i + 0.5) * 2 * L / k; q = n_ * R + T * x + UP * y + Q(y); gone = math.sin(a0 * 2.0 + y / 210 + i) + math.sin(y / 95 + i * 1.7 + s) > 1.15 and -340 < y < 760; win = abs(x) < 50 and m % 7 in (3, 4, 5) and k > 3
                if gone or win or np.linalg.norm(q) < 470 or np.linalg.norm(q) > 1098 or (n_[2] < -0.5 and math.hypot(q[0], y) < 385): continue
                fill(w, q, W.unit(n_ + P(0.12 * math.sin(i * 3 + m), 0, 0.12 * math.cos(s * 2 + m))), W.unit(UP + X * (y + 800) / 6000), (2 * L / k * 0.95, 13, 79), W.BLUE if m in (12, 13) or (2 * i + 3 * m + s) % 15 == 0 else TORCH if m % 7 == 6 else TOWER, PT_, 446, 1130)
    for s in range(8): a0 = math.tau * s / 8; [fill(w, P(math.cos(a0) * 590, FY + 60 + 90 * m, math.sin(a0) * 590) + Q(FY + 60 + 90 * m), P(math.cos(a0), 0, math.sin(a0)), UP, (62, 62, 85), W.BLUE if m % 4 == 3 else TOWER, PT_, 446, 1130) for m in range(12) if not (s in (5, 6, 7) and 4 < m) and np.linalg.norm(P(math.cos(a0) * 590, FY + 60 + 90 * m, math.sin(a0) * 590) + Q(FY + 60 + 90 * m)) < 1095]
    for i in range(9): a = math.radians(-60 + 16 * i); ball(P(math.cos(a) * 860, FY + 60, math.sin(a) * 800), P(112, 74, 100), W.BLUE if i % 3 == 0 else GARDEN, "and there was dust all over the pudding", 52, 11)
    # that is the door, it is as high as a house, and that is the little man who opens it
    for m in range(6): [fill(w, P(e * (112 + 0 * m), FY + 50 + 78 * m, -640), -Z, UP, (52, 40, 73), W.BLUE if m % 3 == 2 else TORCH, "he had a little man so that the door looked bigger", 446, 1130) for e in (-1, 1)]; [fill(w, P((i - 0.5) * 82 - 0, FY + 50 + 78 * m, -600), -Z, UP, (77, 13, 73), W.BLUE if (i + m) % 4 == 0 else GARDEN, "he had a little man so that the door looked bigger", 446, 1130) for i in range(2)]
    for i in range(7): b = math.pi * i / 6; fill(w, P(math.cos(b) * 112, FY + 480 + math.sin(b) * 74, -640), -Z, P(-math.sin(b), math.cos(b), 0), (50, 40, 52), W.BLUE if i == 3 else TORCH, "he had a little man so that the door looked bigger", 446, 1130)
    c = P(60, FY + 14, -740); man(w, c, UP, -Z, TOWER, 0.85, ((0.9, 2.2), (0.3, 0.5)), 0.05, part="he had a little man so that the door looked bigger"); hd(c + UP * 167, 34, -Z, W.BLUE, TORCH, "he had a little man so that the door looked bigger", False)
    # and that is him, he is having his Christmas dinner, he is having it quickly
    o = P(-330, FY + 120, -700); [fill(w, o + P((i - 1.5) * 84, 40, (j_ - 0.5) * 84), UP, X, (80, 21, 80), W.BLUE if (i + j_) % 2 else GARDEN, "and he ate it all up and then the kitchen fell down", 446, 1130) for i in range(4) for j_ in range(2)]; [rod(o + P(e * 130, 20, g * 50), o + P(e * 130, -100, g * 50), 24, GARDEN, "and he ate it all up and then the kitchen fell down", 50) for e in (-1, 1) for g in (-1, 1)]; ball(o + P(10, 100, 0), P(68, 44, 50), TORCH, "and he ate it all up and then the kitchen fell down", 26, 13); [ball(o + P(10 + e * 58, 112, -30), P(18, 32, 18), W.BLUE, "and he ate it all up and then the kitchen fell down", 16, 12) for e in (-1, 1)]; ball(o + P(-120, 84, 0), P(36, 34, 36), TOWER, "and he ate it all up and then the kitchen fell down", 22, 13, lambda q: W.BLUE if q[1] > 0.4 else TOWER)
    c = o + P(-260, -30, 60); sit(w, c, X, TORCH, 1.8, ((1.0, 1.9), (1.0, 1.4)), "and he ate it all up and then the kitchen fell down"); hd(c + UP * 222, 50, X, W.BLUE, TOWER, "and he ate it all up and then the kitchen fell down", False); [fill(w, c - UP * 26 + P(0, 0, 0), UP, X, (110, 62, 110), GARDEN, "and he ate it all up and then the kitchen fell down", 446, 1130)]
    # they did it all night, and they had torches, and they had had a lot of beer
    for i in range(18):
        s = i % 9; a = math.radians(150 + 33 * s); hi = i // 9; R = 690 + 40 * hi; y = (-330, 90)[hi]; q = P(math.cos(a) * R, y, math.sin(a) * R); d = P(math.cos(a), 0, math.sin(a)); T = P(-math.sin(a), 0, math.cos(a))
        if q[2] < -430 and abs(q[0]) < 460: continue
        [fill(w, q + T * (g - 1) * 84 - UP * 20, UP, T, (92, 17, 80), W.BLUE if (g + i) % 4 == 0 else GARDEN, "they worked all night and they had torches", 446, 1130) for g in range(3)]; [rod(q + T * e * 110 - UP * 30, q + T * e * 110 - UP * 330, 20, GARDEN, "they worked all night and they had torches", 74, 4) for e in (-1, 1)]
        man(w, q, UP, -d, (TORCH, GARDEN)[i % 2], 1.2, ((0.9, 2.6), (0.7, 1.4)), 0.3, part="they worked all night and they had torches"); hd(q + UP * 235, 38, -d, W.BLUE, TOWER, "they worked all night and they had torches", False); rod(q + UP * 230 + T * 60, q + UP * 300 + T * 70, 17, W.BLUE, "they worked all night and they had torches", 36); ball(q + UP * 340 + T * 72, P(28, 46, 28), TORCH, "they worked all night and they had torches", 20, 12)
    for r in range(11): R = 50 + 88 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, W.unit(P(0.1 * math.sin(n * 2.1), 1, 0.1 * math.cos(n * 1.7 + r))), P(-math.sin(a), 0, math.cos(a)), (82, 12, math.tau * R / k * 0.9), W.BLUE if (n * 2 + r) % 9 == 0 else TORCH if (n + r) % 4 == 0 else GARDEN, "and he put a wall round it so nobody could look", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY + 6 * math.sin(n * 2.7 + r), math.sin(a) * R)] if np.linalg.norm(q) < 1108]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and he ate it all up and then the kitchen fell down", "he had a little man so that the door looked bigger", "they worked all night and they had torches")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tower": eye([-350, 250, -1950], [80, 0, 0], 74),
    "dinner": eye([-150, -300, -1900], [-200, -580, -680], 44),
    "falling": eye([1300, 500, -1300], [350, -60, 0], 60),
}
PARTS = {"nucleus": "Druse", "membrane": "Icicles", "cytoplasm": ("Ash", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pomegranate", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.58},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Musca", "Space", 4), ("Mouse", "Time", 3), ("Myrmecobius", "Charge", 4), ("Babirusa", "Mass", 4), ("Panda", "Mass", 2))]
HIVES = []
