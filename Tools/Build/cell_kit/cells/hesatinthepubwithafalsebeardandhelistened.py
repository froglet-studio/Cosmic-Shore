"""He did it, my lord. That one. I was behind the pie.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesatinthepubwithafalsebeardandhelistened"
SEED = 3999
NAME = "He Was the Cleverest Man There Was and He Was in the Pub"
DESCRIPTION = "It is a pub and there is a man in the corner with a false beard on, and it is Isaac Newton. And he had finished doing gravity. And they gave him a job, it was looking after the money, and they thought that he would just have a sit down. And he did not. And people were clipping it, they cut a tiny bit off the edge of every coin and they melted it. And one in ten of them was a pretend one. And he got ever so cross. And he put on a disguise and he went in all of the worst pubs, and he sat, and he bought people drinks and he wrote it down. And there was a man called William, and he had a gold coat and a carriage, and he had made thirty thousand pounds, he had made it, with a hammer. And he said in Parliament that Isaac was an idiot. And that was a mistake. And that is why a pound has got words round the edge."
SUBJECT = "Isaac Newton Warden of the Royal Mint, counterfeiter William Chaloner 1699, coin clipping, milled edge"
ORIGIN = {
    "maker": "a man in a false beard, he is Isaac Newton",
    "today": "I am just a man, having a drink, on my own, carry on",
    "needs": "some writing round the edge, so that you can not clip it",
}
COIN, WIG, PUB = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # that is a coin and it is a very big one, and the core is the king, and somebody has had a bit off the edge
    PC = "somebody had cut a bit off the edge and he had melted it"; FY = -790; tl = W.unit(P(-0.16, 0.1, -1)); cu = W.unit(np.cross(UP, tl)); cv = np.cross(tl, cu)
    clip = lambda b: 1 - 0.20 * max(0, math.cos(b - 0.75)) ** 30 - 0.16 * max(0, math.cos(b - 2.7)) ** 40 - 0.15 * max(0, math.cos(b + 0.35)) ** 40
    for r in range(4):
        R = 500 + 80 * r; k = round(math.tau * R / 82)
        for n in range(k):
            b = math.tau * n / k; R2 = R * (clip(b) if r == 3 else 1); q = (cu * math.cos(b) + cv * math.sin(b)) * R2 + P(0, 40, 0)
            if r == 3 and clip(b) < 0.94 or not 485 < np.linalg.norm(q) < 1080: continue
            fill(w, q, tl, cu * math.cos(b) + cv * math.sin(b), (math.tau * R / k * 0.92, 26, 75), W.BLUE if (n + r) % 13 == 0 else COIN, PC, 446, 1130)
    for n in range(62): b = math.tau * n / 62; q = (cu * math.cos(b) + cv * math.sin(b)) * 800 * (1 if clip(b) > 0.94 else clip(b) * 0.98) + P(0, 40, 0); fill(w, q, cu * math.cos(b) + cv * math.sin(b), tl, (44, 24, 104), W.BLUE if n % 2 else COIN, PC, 446, 1130) if 490 < np.linalg.norm(q) < 1090 else None
    for n in range(26): b = math.radians(20 + 320 * n / 25 + 90); q = (cu * math.cos(b) + cv * math.sin(b)) * 660 + tl * 48 + P(0, 40, 0); fill(w, q, tl, W.unit((cu * math.cos(b) + cv * math.sin(b)) + (0.7 if n % 3 == 0 else -0.5 if n % 3 == 1 else 0) * (cv * math.cos(b) - cu * math.sin(b))), (24, 18, 84), WIG if n % 4 else PUB, PC, 446, 1130) if np.linalg.norm(q) < 1080 else None
    # the king has got curls, and a crown made of leaves, and he is looking that way
    for i in range(16): t = i / 15; b = math.radians(70 + 190 * t); q = P(-math.cos(b) * -1 * 470 * 0.98, math.sin(b) * 455 + 20, -230 - 60 * math.sin(t * 3)); ball(q, P(60, 58, 60), WIG, "that is the king and he has got nice hair", 22, 13) if np.linalg.norm(q) > 500 and q[0] < 300 else None
    for i in range(9): b = math.radians(40 + 13 * i); q = P(math.cos(b) * 500, math.sin(b) * 500 + 14, -160); fill(w, q, W.unit(P(math.cos(b), math.sin(b), -0.4)), W.unit(P(-math.sin(b), math.cos(b), -0.4)), (38, 14, 84), PUB if i % 2 else W.BLUE, "that is the king and he has got nice hair", 446, 1130)
    # there he is, that is Isaac Newton, he has got a false beard on, and it is coming off
    PN = "he had a false beard on and he wrote it all down"; c = P(-470, FY + 50, -620); f = W.unit(P(0.75, 0, -0.55)); sit(w, c, f, WIG, 2.3, ((0.8, 0.5), (0.9, 0.7)), PN); H = c + UP * 282; hd(H, 62, f, W.BLUE, WIG, PN, True); s = P(-f[2], 0, f[0])
    [fill(w, H + f * (60 - 6 * g) + s * (8 + 8 * g) - UP * (34 + 34 * g), W.unit(f + s * 0.2), UP, (78 - 16 * g, 26, 34), PUB if g % 2 else W.BLUE, PN, 446, 1130) for g in range(4)]; disc(H + UP * 62, W.unit(UP + s * 0.25), 104, PUB, PN, 34, 16)
    o = c + f * 210 + UP * 110; [fill(w, o + P(math.cos(b), 0, math.sin(b)) * R, UP, P(-math.sin(b), 0, math.cos(b)), (60, 18, math.tau * R / k * 0.9), W.BLUE if n % 4 == 0 else PUB, PN, 446, 1130) for (R, k) in ((34, 4), (98, 9)) for n in range(k) for b in [math.tau * n / k]]; [fill(w, o - UP * (40 + 60 * m), X, UP, (40, 40, 56), PUB, PN, 446, 1130) for m in range(2)]
    [fill(w, o + P(30 * math.cos(n), 46, 30 * math.sin(n)) + UP * 0, P(math.cos(n), 0, math.sin(n)), UP, (30, 12, 66), COIN, PN, 446, 1130) for n in range(0, 6)]; ball(o + UP * 92, P(34, 16, 34), W.BLUE, PN, 14, 11)
    # and that one is William, he has got a gold coat, and he is making pounds with a hammer
    PW = "he had got a hammer and he was making his own"; c = P(450, FY + 14, -640); f = W.unit(P(-0.8, 0, -0.45)); man(w, c, UP, f, COIN, 1.85, ((0.7, 2.1), (0.9, 0.4)), 0.2, part=PW); hd(c + UP * 362, 52, f, W.BLUE, WIG, PW, True); s = P(-f[2], 0, f[0]); h_ = c + f * 110 + UP * 480; [fill(w, h_ + UP * (30 + 40 * g) - f * 14 * g, f, UP, (18, 18, 38), PUB, PW, 446, 1130) for g in range(3)]; fill(w, h_ + UP * 158 - f * 40, UP, f, (62, 56, 112), WIG, PW, 446, 1130)
    a0 = c + f * 200; [fill(w, a0 + UP * (40 + 66 * m), f, UP, (100 - 24 * (m == 1), 90 - 24 * (m == 1), 62), W.BLUE if m == 1 else WIG, PW, 446, 1130) for m in range(3)]; [disc(a0 + UP * (222 + 22 * m) + s * 6 * math.sin(m * 2), UP, 52, COIN, PW, 26, 14) for m in range(3)]
    for i in range(26): a = i * W.GOLDEN; R = 60 + 170 * ((i * 0.7549) % 1); q = P(450, FY + 26, -560) + P(math.cos(a) * R, 6 * (i % 3), math.sin(a) * R * 0.6); disc(q, W.unit(P(0.4 * math.sin(i), 1, 0.4 * math.cos(i * 2))), 28, COIN, PW, 24, 12, lambda t: W.BLUE if t < 0.4 else COIN) if np.linalg.norm(q) < 1050 else None
    # it is a horrible pub, and those are the barrels, and everybody in it is a bad man
    for i in range(9):
        a = math.radians(-14 + 26 * i); d = P(math.cos(a), 0, math.sin(a)); T = P(-math.sin(a), 0, math.cos(a)); PB = "those are the barrels and it was a horrible pub"
        for m in range(3):
            o = d * 880 + UP * (FY + 120 + 236 * m) + T * (0 if m != 1 else 0)
            if np.linalg.norm(o) > 960 + 60 * (m == 0): continue
            for g in range(3): Rb = 112 if g == 1 else 100; [fill(w, o - d * (60 * (g - 1)) + (T * math.cos(b) + UP * math.sin(b)) * Rb, T * math.cos(b) + UP * math.sin(b), d, (math.tau * Rb / 11 * 0.9, 13, 56), W.BLUE if (n + g + m) % 8 == 0 else WIG if g != 1 else PUB, PB, 446, 1130) for n in range(11) for b in [math.tau * n / 11]]
            disc(o - d * 94, -d, 92, PUB, PB, 44, 13, lambda t, i=i: W.BLUE if t < 0.3 else COIN if i % 3 == 0 else PUB)
    for (x, z, C) in ((-640, 60, COIN), (640, 80, PUB), (-300, 600, PUB), (330, 590, COIN), (-60, -790, WIG)): c = P(x, FY + 40, z); f = W.unit(P(-0.6 * x, 0, -300)); sit(w, c, f, C, 1.7, ((0.9, 1.0), (0.4, 0.3)), "and that one had done it as well and he told him"); hd(c + UP * 208, 46, f, W.BLUE, PUB if C is not PUB else WIG, "and that one had done it as well and he told him", False)
    for i in range(24):
        for j_ in range(12):
            x, z = (i - 11.5) * 86, (j_ - 5.5) * 172 + 40 * (i % 2); q = P(x, FY - 8, z)
            if np.linalg.norm(q) < 1100: fill(w, q, UP, Z, (81, 12, 164), W.BLUE if (3 * i + 7 * j_) % 17 == 0 else COIN if (i + 2 * j_) % 5 == 0 else WIG if (i + j_) % 2 else PUB, "those are the barrels and it was a horrible pub", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had a false beard on and he wrote it all down", "he had got a hammer and he was making his own", "somebody had cut a bit off the edge and he had melted it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "coin": eye([-250, 80, -1950], [0, 20, 0], 82),
    "newton": eye([-250, -200, -1850], [-400, -520, -600], 46),
    "william": eye([750, -150, -1750], [390, -500, -580], 46),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Festmasks", "cytoplasm": ("Ash", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Artichoke", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Merops", "Time", 4), ("Tapejara", "Charge", 2), ("Nyctosaurus", "Space", 4), ("Owlfly", "Mass", 4), ("Snakefly", "Charge", 4))]
HIVES = []
