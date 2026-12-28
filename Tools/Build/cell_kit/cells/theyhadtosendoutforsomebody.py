"""It is a boat and nobody can shift it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhadtosendoutforsomebody"
SEED = 3420
NAME = "She Got Off Her Wolf and She Gave It One Push"
DESCRIPTION = "He was the one that everybody liked, and he was dead. It was only a bit of a plant that did it. And they had got his ship, and it was the biggest one that there was, and they were going to put him on it, and set light to it, and let it go. And they had put his horse on, and his dad had bent down and put his gold ring on him, and he said something in his ear, and nobody knows what. And then they all pushed. And it did not move. And they were gods, and there were a lot of them, and one of them had a hammer. And they went red. So they sent out for somebody. And she came on a wolf. And it was as big as a barn, and she was driving it with snakes. And she got down, and it took four of them to hold the wolf, and they had to sit on it. And she went round to the front, and she put her hands on it. And she gave it one push. And it went down so fast that all the rollers caught fire, and the ground shook. And the one with the hammer was so cross that he wanted to hit her, and they said, leave it."
SUBJECT = "Balder's funeral, Norse mythology, Prose Edda: the ship Hringhorni, the giantess Hyrrokkin riding a wolf with vipers for reins, Thor's hammer, Odin's ring Draupnir, mistletoe, Nanna."
ORIGIN = {
    "maker": "all of them, and it was too big",
    "today": "there are four people sitting on a wolf",
    "needs": "one push",
}
SHIP, GOD, FIRE = W.TEAMS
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
    ys = lambda x: -340 + 470 * (abs(x) / 880) ** 2.7; zb = lambda x: 30 + 350 * max(0.0, 1 - (x / 900) ** 2) ** 0.6
    for x_ in range(-11, 12):                                                 # it was the biggest one that there was
        x = x_ * 79; sl = (ys(x + 20) - ys(x - 20)) / 40
        for h in range(7):
            for g in (-1, 1):
                y = ys(x) - 34 - 62 * h; z = g * (zb(x) + 40) * (1 - 0.018 * h * h - 0.02 * h); fill(w, P(x, y, z), P(0, -0.12 * h, g), P(1, sl, -g * (zb(x + 20) - zb(x - 20)) / -40 * -1), (59, 22, 82), W.BLUE if h == 0 or (h == 4 and x_ % 2) else GOD if h == 2 else SHIP, "it was the biggest one that there was", 446, 1130)
        fill(w, P(x, ys(x) - 34 - 62 * 7, 0), -UP, P(1, sl, 0), (150, 26, 82), SHIP if x_ % 4 else W.BLUE, "it was the biggest one that there was", 446, 1130)
        fill(w, P(x, ys(x) - 120, 0), UP, P(1, sl, 0), (2 * zb(x) * 0.8, 16, 74), SHIP if x_ % 2 else W.BLUE, "it was the biggest one that there was", 446, 1130) if abs(x) > 460 else None
    for n in range(9): x = (n - 4) * 158; disc(P(x, ys(x) - 44, -zb(x) - 74), P(0, 0.1, -1), 74, FIRE, "there were a lot of them", 37, 15, lambda t, n=n: W.BLUE if t < 0.3 else FIRE if n % 2 else GOD)
    for g in (-1, 1): pt = [P(g * 850, 70, 0), P(g * 935, 300, 0), P(g * 900, 520, 0), P(g * 760, 670, 0)] + ([P(-580, 690, 0), P(-510, 560, 0), P(-610, 480, 0)] if g < 0 else []); tube(w, pt, [96, 84, 72, 66, 52, 40, 26][:len(pt)], SHIP, "it was the biggest one that there was", 11, 52, lambda t, k: W.BLUE if k % 4 == 3 else GOD if k % 4 == 1 else SHIP, 18)
    hd = P(740, 740, 0); f = W.unit(P(0.82, 0.12, -0.45)); s_ = W.unit(np.cross(UP, f)); ball(hd, 104, SHIP, "and let it go", 36, 15); [tube(w, [hd + f * 60 + UP * 20 * g, hd + f * 150 + UP * 50 * g, hd + f * 230 + UP * (84 if g > 0 else -90)], [62 - 12 * (g < 0), 48 - 10 * (g < 0), 26], SHIP, "and let it go", 9, 40, lambda t, k: W.BLUE if t > 0.75 else SHIP) for g in (-1, 1)]; [ball(hd + f * 50 + s_ * g * 84 + UP * 50, 26, FIRE, "and let it go", 14, 12) for g in (-1, 1)]; [fill(w, hd - f * (50 + 50 * m) + UP * (110 - 26 * m), s_, UP - f * 0.8, (44, 14, 92 - 10 * m), FIRE if m % 2 else W.BLUE, "and let it go", 446, 1130) for m in range(4)]
    for i in range(52): a = math.tau * i / 52; e = P(math.cos(a), math.sin(a), 0); [fill(w, e * (482 + 30 * z * z) + UP * 30 + Z * 44 * z, e + Z * 0.5 * z, P(-math.sin(a), math.cos(a), 0), (42, 20, 56), W.BLUE if i % 13 == 0 else FIRE, "put his gold ring on him", 446, 1130) for z in (-1, 0, 1)] if e[1] > -0.50 else None
    for n in range(8): a = math.tau * (n + 0.5) / 8; c = P(math.cos(a) * 640, 60 + math.sin(a) * 560, 170); [fill(w, c + P(math.cos(q) * 56, math.sin(q) * 56, 0), P(math.cos(q), math.sin(q), 0), P(-math.sin(q), math.cos(q), 0), (26, 15, 33), W.BLUE if z % 5 == 0 else FIRE, "put his gold ring on him", 446, 1130) for z, q in enumerate([math.tau * v / 10 for v in range(10)])] if c[1] > -80 else None
    for n in range(7):                                                        # all the rollers caught fire
        x = (n - 3) * 178; tube(w, [P(x, -905, -430), P(x, -905, -120), P(x, -905, 200), P(x, -905, 430)], [54, 54, 54, 54], GOD, "all the rollers caught fire", 9, 62, lambda t, k: W.BLUE if k in (0, 13) else GOD); 
        for m in range(2): b = P(x + 84 * (m - 0.5), -850, -500 - 30 * m); H = 5 - (n + m) % 2; [fill(w, b + UP * 50 * q + X * (g * 58 * (0.8, 1.0, 0.7, 0.42, 0.24)[q] * 0.5 + 12 * math.sin(q + n)), P(0.3 * g, 0, -1), UP + X * (0.22 * math.sin(q + n) - 0.2 * g * (q > 1)), (56 * (0.8, 1.0, 0.7, 0.42, 0.24)[q], 14, 48), W.BLUE if q == 0 else FIRE, "all the rollers caught fire", 446, 1130) for q in range(H) for g in (-1, 1)]
    gi = P(-760, -950, -330); f = W.unit(P(1, 0, 0.12)); gi = P(-650, -890, -400); man(w, gi, UP, W.unit(P(0.92, 0, 0.3)), GOD, 3.0, ((1.5, 1.5), (1.4, 1.2)), 1.2, hat=None, part="she put her hands on it")
    gh = gi + UP * 580 + P(20, 0, 0); [tube(w, [gh + P(-20, 40 - 30 * z, 30 * (z - 1.5)), gh + P(-120, 20 - 40 * z, 50 * (z - 1.5)), gh + P(-190, -90 - 40 * z, 60 * (z - 1.5))], [28, 26, 10], FIRE, "she put her hands on it", 7, 40, lambda t, k: W.BLUE if k % 3 == 2 else FIRE) for z in range(4) if 1]
    wf = P(520, -800, -520); fw = W.unit(P(-0.9, 0, -0.25)); beast(w, wf, UP, fw, GOD, 2.0, part="she came on a wolf"); [sit(w, wf + UP * (205 - 14 * z) - fw * (100 * z - 70), W.unit(P(0, 0, -1)), (SHIP, FIRE, SHIP)[z], 0.95, ((0.8, 1.9), (0.9, 0.3)), "it took four of them to hold the wolf") for z in range(3)]; man(w, wf + fw * 330 + P(0, -60, 20), UP, -fw, FIRE, 0.95, ((1.4, 1.2), (1.4, 1.0)), 0.6, hat=SHIP, part="it took four of them to hold the wolf"); [tube(w, [wf + fw * 210 + UP * 210, wf + fw * 60 + UP * 330 + Z * 60 * g, wf - fw * 120 + UP * (300 + 40 * g) + Z * 90 * g, wf - fw * 190 + UP * 390 + Z * 70 * g], [13, 16, 15, 20], FIRE, "she was driving it with snakes", 6, 34, lambda t, k: W.BLUE if k % 2 else FIRE) for g in (-1, 1)]
    th = P(60, -940, -660); man(w, th, UP, W.unit(P(-0.9, 0, 0.2)), SHIP, 1.5, ((0.7, 1.9), (0.5, 0.2)), 0.5, hat=FIRE, part="the one with the hammer"); hm = th + P(-50, 420, -10); rod(hm - UP * 80, hm + UP * 40, 15, FIRE, "the one with the hammer", 34); [fill(w, hm + P(38 * z, 72, 0), UP, X, (60, 54, 36), W.BLUE if z else GOD, "the one with the hammer", 446, 1130) for z in (-1, 0, 1)]
    for n in range(8): x = 330 - 130 * n; p = P(x, -930, 400 + 40 * (n % 2)); man(w, p, UP, W.unit(P(0.4, 0, -1)), (SHIP, FIRE, GOD)[n % 3], 1.1, ((1.4, 1.4), (1.4, 1.2)), 0.9, hat=W.BLUE if n % 3 == 0 else None, part="and then they all pushed")
    for x in range(-12, 13): [fill(w, P(x * 88, -985, z * 88), UP, X, (83, 14, 83), W.BLUE if (x + z * 2) % 5 == 0 else GOD if (x + z) % 2 else SHIP, "the ground shook", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -985, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the one with the hammer", "she was driving it with snakes", "it took four of them to hold the wolf", "she put her hands on it", "she came on a wolf", "and let it go", "there were a lot of them", "put his gold ring on him")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "push": eye([-760, -260, -1500], [-200, -440, 0], 72),
    "wolf": eye([420, -560, -1660], [260, -700, 0], 60),
    "prow": eye([1120, 620, -900], [120, 60, 0], 86),
}
PARTS = {"nucleus": "Campfires", "membrane": "Longships", "cytoplasm": ("Ash", "streams"), "sky": "Fjord"}
FLORA = [
    {"species": "TableCoral", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SlipperLobster", "Space", 4), ("Megaptera", "Time", 2), ("Hammerhead", "Charge", 2), ("Amblyrhynchus", "Mass", 4), ("Aurelia", "Time", 4))]
HIVES = []
