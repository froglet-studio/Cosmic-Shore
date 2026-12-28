"""He is in his bath, and it is round, and it is outside, and it is snowing.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hewasputtingitalldownbeforetheyforgot"
SEED = 3792
NAME = "He Had Thought of the Next Bit and He Had Not Got a Pen"
DESCRIPTION = "There was a man, and he lived in a farm at the end of the world, and he was the cleverest man in it. And he had a bath. And it was round, and it was made of stones that fitted, and the hot water came out of the ground a little way up the hill, and it came down a ditch. And there was a cold one as well, and he had a flat stone to put across to stop it, so that it was just right. And there was a tunnel from his cellar, so that he did not have to go out with nothing on. And it was dark for most of the winter. And he sat in it, up to his beard, and it snowed on his head. And he had a lot of friends, and they got in as well. And he told them about it, about the old ones. He told them about the one who only had one eye, and the one with the hammer who had to dress up as a bride, and the wolf, and the squirrel who runs up and down the tree saying rude things. And nobody was supposed to talk about them any more. And he thought, if I do not write this down then it will be gone. And it had got everything in it, and it had how to make a poem. And somebody said, you were going to say about the squirrel. And he said, was I? And all the lights went green, up above, and they went across. And nobody looked, because they always do that. And his toes had gone like prunes. And the king of Norway was cross with him. But that was a long way off. And he said, pass me the jug."
SUBJECT = "Snorri Sturluson, author of the Prose Edda, and Snorralaug, his round hot spring bath at Reykholt in Iceland, thirteenth century."
ORIGIN = {
    "maker": "the cleverest man in Iceland",
    "today": "his toes have gone like prunes",
    "needs": "a pen that works in the bath",
}
STONES, WATER, SKY = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # it was round, and it was made of stones that fitted
    CY = -520
    for m in range(4):
        R = 760 + 40 * m; k = round(math.tau * R / 132); [fill(w, P(math.cos(a) * R, CY + 74 - 82 * m, math.sin(a) * R), W.unit(P(math.cos(a), 0.3 if m else 1, math.sin(a))), P(-math.sin(a), 0, math.cos(a)), (78 if m else 92, 8, math.tau * R / k * 0.93), W.BLUE if (n * 3 + m) % 7 == 0 else STONES, "it was round and it was made of stones that fitted", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (m % 2)) / k]]
    k = 36; [fill(w, P(math.cos(a) * 690, CY - 10, math.sin(a) * 690), P(-math.cos(a), 0, -math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (112, 14, math.tau * 690 / k * 0.93), STONES if n % 3 else W.BLUE, "it was round and it was made of stones that fitted", 446, 1130) for n in range(k) for a in [math.tau * n / k]]
    # and the hot water came out of the ground
    for r in range(4): R = 250 + 118 * r; k = round(math.tau * R / 108); [fill(w, P(math.cos(a) * R, CY - 26 + 10 * math.sin(5 * a + r), math.sin(a) * R), W.unit(UP + 0.12 * P(math.cos(5 * a + r), 0, math.sin(4 * a))), P(-math.sin(a), 0, math.cos(a)), (106, 13, math.tau * R / k * 0.92), W.BLUE if (n * 2 + r) % 6 == 0 else WATER, "it was just right", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k]]
    for n in range(14):
        a = n * 2.39996; R = 300 + 330 * ((n * 0.618) % 1); q = P(math.cos(a) * R, CY + 40, math.sin(a) * R); [fill(w, q + P(34 * math.sin(i * 0.8 + n), 70 * i, 20 * math.cos(i + n)), W.unit(P(math.cos(n), 0, math.sin(n))), W.unit(P(0.45 * math.cos(i * 0.8 + n), 1, 0)), (34 - 3 * i, 9, 64), W.BLUE if i % 3 == 2 else WATER, "it was steaming", 446, 1130) for i in range(7) if np.linalg.norm(q + UP * 70 * i) > 470]
    d0, d1 = P(800, -400, 0), P(1010, -180, 120); [fill(w, d0 + (d1 - d0) * (i + 0.5) / 5, W.unit(P(-0.7, 1, 0)), W.unit(d1 - d0), (62, 13, 60), WATER if i % 2 else W.BLUE, "it came down a ditch from the hill", 446, 1130) for i in range(5)]
    # he sat in it up to his beard, and it snowed on his head
    b = P(-170, CY + 6, -560); g = W.unit(P(0.35, 0, -1)); s_ = np.cross(UP, g); tube(w, [b, b + UP * 70, b + UP * 110], [112, 104, 62], W.BLUE, "he sat in it up to his beard", 13, 40, lambda t, k: STONES if k % 4 == 0 else W.BLUE); h = b + UP * 196; ball(h, P(82, 90, 82), W.BLUE, "he sat in it up to his beard", 30, 10)
    [fill(w, h + g * (70 - 3 * m) + s_ * (24 * j_ * (1 - m / 9)) - UP * (30 + 34 * m), W.unit(g + s_ * 0.3 * j_), UP, (23, 15, 32), STONES if (m + j_) % 3 else W.BLUE, "he sat in it up to his beard", 446, 1130) for m in range(6) for j_ in (-2, -1, 0, 1, 2)]; [disc(h + g * 74 + s_ * 30 * e + UP * 24, g, 14, SKY, "he sat in it up to his beard", 13, 11) for e in (-1, 1)]; fill(w, h + g * 88 + UP * 2, g, UP, (18, 22, 36), STONES, "he sat in it up to his beard", 446, 1130); [fill(w, h + UP * (88 + 14 * i), UP, X, (110 - 38 * i, 13, 110 - 38 * i), W.BLUE if i == 1 else STONES, "it snowed on his head", 446, 1130) for i in range(3)]
    [tube(w, [b + s_ * 100 * e + UP * 60, b + s_ * 200 * e + UP * (90 + 40 * e) + g * 30, b + s_ * 250 * e + UP * (170 + 80 * e) + g * 60], [32, 27, 20], W.BLUE, "he told them about the old ones", 8, 40, lambda t, k: STONES if k == 1 else W.BLUE) for e in (-1, 1)]
    # he had a lot of friends, and they got in as well
    for n in range(9):
        a = math.radians(-40 + 32.5 * n) if n < 8 else math.radians(-62); a = a if n else math.radians(-28); b2 = P(math.cos(a) * 590, CY + 4, math.sin(a) * 590); g2 = W.unit(P(-math.cos(a), 0, -math.sin(a)) + P(-0.2, 0, -0.5)); C_ = (SKY, STONES)[n % 2]; tube(w, [b2, b2 + UP * 74], [72, 52], W.BLUE, "he had a lot of friends and they got in as well", 9, 38, lambda t, k: C_ if k % 3 == 0 else W.BLUE); hd(b2 + UP * 126, 48, g2, W.BLUE, C_, "he had a lot of friends and they got in as well", n % 3 == 0); disc(b2 + UP * 166, UP, 44, C_, "he had a lot of friends and they got in as well", 22, 10)
    jg = P(150, CY + 60, -720); tube(w, [jg, jg + UP * 50, jg + UP * 110, jg + UP * 140], [34, 50, 32, 40], SKY, "he said pass me the jug", 9, 32, lambda t, k: W.BLUE if 0.3 < t < 0.55 else SKY); tube(w, [jg + X * 44 + UP * 110, jg + X * 90 + UP * 80, jg + X * 50 + UP * 30], [11, 11, 11], SKY, "he said pass me the jug", 5, 30)
    # all the lights went green up above, and nobody looked
    for b_ in range(4):
        for i in range(34):
            u = i / 33; x = -900 + 1800 * u; z = 180 + 150 * b_ + 130 * math.sin(6 * u + b_ * 1.4); y0 = 520 + 60 * math.sin(4 * u + b_) - 0.00028 * x * x + 60 * (b_ == 1); [fill(w, P(x, y0 + 116 * m, z + 20 * m), W.unit(P(-0.7 * math.cos(6 * u + b_ * 1.4), 0, 1)), UP, (47, 9, 108), W.BLUE if m == 0 and i % 2 else SKY if b_ % 2 == 0 or m else WATER, "all the lights went green up above", 446, 1130) for m in range(3) if 500 < np.linalg.norm(P(x, y0 + 116 * m, z + 20 * m)) < 1090]
    # he told them about the wolf, and the squirrel who runs up and down the tree saying rude things
    tr = P(740, -330, 330); tube(w, [tr - UP * 60, tr + UP * 180, tr + UP * 420, tr + UP * 640], [70, 52, 40, 20], STONES, "the squirrel who runs up and down the tree saying rude things", 9, 56, lambda t, k: W.BLUE if k == 2 else STONES); [tube(w, [tr + UP * (240 + 70 * i), tr + UP * (330 + 74 * i) + P(math.cos(2.4 * i), 0, math.sin(2.4 * i)) * 130, tr + UP * (350 + 70 * i) + P(math.cos(2.4 * i), 0, math.sin(2.4 * i)) * 240], [24, 18, 7], STONES, "the squirrel who runs up and down the tree saying rude things", 6, 44) for i in range(5)]; sq = tr + P(-30, 130, -84); ball(sq, P(30, 46, 28), SKY, "the squirrel who runs up and down the tree saying rude things", 18, 9); ball(sq + UP * 56 - Z * 14, 23, SKY, "the squirrel who runs up and down the tree saying rude things", 13, 8); [fill(w, sq - UP * (30 - 30 * i) + X * (40 + 12 * math.sin(i)), X, UP, (30, 13, 28), W.BLUE if i % 2 else SKY, "the squirrel who runs up and down the tree saying rude things", 446, 1130) for i in range(5)]
    for i in range(90): a = i * 2.39996; R = 540 + 480 * ((i * 0.7549) % 1); q = P(math.cos(a) * R, -340 + 1100 * ((i * 0.5698) % 1), math.sin(a) * R); (fill(w, q, W.unit(P(math.sin(i), 1, math.cos(3 * i))), X, (18, 10, 18), W.BLUE, "it snowed on his head", 446, 1130) if 520 < np.linalg.norm(q) < 1090 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he sat in it up to his beard", "he told them about the old ones", "he said pass me the jug", "the squirrel who runs up and down the tree saying rude things")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "beard": eye([0, -150, -1700], [-120, -380, -580], 42),
    "lights": eye([0, -250, -1750], [0, 350, 200], 70),
    "squirrel": eye([500, -100, -1300], [720, -120, 280], 44),
}
PARTS = {"nucleus": "Cauldron", "membrane": "Icicles", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bison", "Time", 2), ("Stag", "Time", 2), ("Megaloceros", "Mass", 2), ("Moose", "Mass", 2), ("Goose", "Time", 4))]
HIVES = []
