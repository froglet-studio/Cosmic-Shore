"""Do you need the toilet? Are you sure? It is nine hours.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "hewascoveredinburrsandhehadtowalkforninehours"
SEED = 4043
NAME = "He Has a Drink Through a Straw and You Must Not Hug Him"
DESCRIPTION = "It is a man and he is all green and prickly, he has got burrs on, eleven thousand of them, they are the ones that stick to your socks. And it is the second Friday in August, in a town by a big red bridge. And he has got on two vests and long johns and a balaclava, and they stick them on him, all over, and he has only got holes for his eyes and his mouth. And he has got flowers on his head and a flag. And he has to hold his arms out all of the time, or he would stick to himself. And there are two men, and they hold him up, and he holds on to two poles with flowers on. And he walks seven miles, and it is nine hours, and he does not say one word. And at every house they give him some whisky, and it is through a straw. And it is lucky. And nobody knows why. And he cannot sit down. And afterwards they peel him."
SUBJECT = "The Burryman, South Queensferry, burdock burrs, Ferry Fair, whisky through a straw"
ORIGIN = {
    "maker": "a man, he is under all of that somewhere",
    "today": "mm, he said, mm mm, it means no thank you",
    "needs": "somebody with a comb, and quite a long time",
}
BURR, FLOWER, FLAG = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # that is him, he is all burrs, there are eleven thousand, and the core is his tummy, and he has got his arms out
    PB = "he had got eleven thousand of them and they stuck to each other"; FY = -800
    def burr(q, d, s, C): t1, t2 = W.tangent_pair(d); [fill(w, q + d * 6, d, t1 if g == 0 else t2, (s * 0.62, 12, s * 0.9), W.BLUE if g else C, PB, 446, 1130) for g in range(1)]; [fill(w, q + (t1 * math.cos(b) + t2 * math.sin(b)) * s * 0.5 + d * 16, -t1 * math.sin(b) + t2 * math.cos(b), W.unit(d + (t1 * math.cos(b) + t2 * math.sin(b)) * 0.7), (11, 9, s * 0.62), C, PB, 446, 1130) for b in (0.4, 2.5, 4.6)]
    for r in range(13):
        y = -640 + 88 * r; R = 505 if abs(y) < 420 else 505 * math.sqrt(max(0.3, 1 - ((abs(y) - 420) / 520) ** 2)); k = round(math.tau * R / 92)
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; q = P(math.cos(a) * R, y, math.sin(a) * R)
            if (math.sin(a) < -0.52 and -330 < y < 330) or np.linalg.norm(q) < 505: continue
            burr(q, W.unit(P(math.cos(a), 0, math.sin(a))), 78, W.BLUE if (3 * n + r) % 13 == 0 else BURR)
    H = P(0, 690, 0); [burr(H + d * P(190, 200, 180), d, 70, BURR) for d in W.fibonacci(70) if not (d[2] < -0.72 and abs(d[1]) < 0.6)]
    PF = "he has only got holes for his eyes and one for the straw"
    for e in (-1, 1): ball(H + P(e * 74, 50, -186), P(36, 32, 18), W.BLUE, PF, 16, 12); ball(H + P(e * 72, 50, -208), P(14, 15, 10), FLAG, PF, 9, 10)
    tube(w, [H + P(0, -70, -200), H + P(30, -110, -330), H + P(60, -190, -400)], [11, 11, 11], FLAG, PF, 5, 42, lambda t, k: W.BLUE if k % 2 else FLAG, th=9); [fill(w, H + P(74, -240 - 0, -410) + P(math.cos(b) * 34, 30 * m, math.sin(b) * 34), P(math.cos(b), 0, math.sin(b)), UP, (32, 10, 28), W.BLUE if m else FLAG, PF, 446, 1130) for m in range(2) for b in [math.tau * n / 7 for n in range(7)]]
    PL = "he has got flowers on his head and he must not put his arms down"
    def flw(q, d, s, C): t1, t2 = W.tangent_pair(d); [fill(w, q + (t1 * math.cos(b) + t2 * math.sin(b)) * s * 0.62, W.unit(d + (t1 * math.cos(b) + t2 * math.sin(b)) * 0.4), t1 * math.cos(b) + t2 * math.sin(b), (s * 0.55, 12, s * 0.74), C, PL, 446, 1130) for b in [math.tau * n / 6 for n in range(6)]]; ball(q + d * 12, P(s * .26, s * .26, s * .26), W.BLUE, PL, 8, 11)
    [flw(H + P(math.cos(b) * R, y, math.sin(b) * R), W.unit(P(math.cos(b), 0.8, math.sin(b))), 62, FLOWER) for (R, y, k) in ((170, 160, 9), (84, 232, 5)) for b in [math.tau * n / k for n in range(k)]]; flw(H + UP * 268, UP, 60, FLOWER)
    # those are his arms, he is holding on to two poles, and they are all flowers, and those are his two friends
    for e in (-1, 1):
        A = [P(e * 480, 380, -40), P(e * 640, 300, -120), P(e * 760, 180, -260)]; [burr(p_ + d * 70, d, 64, BURR) for t in np.linspace(0, 1, 5) for p_ in [A[0] * (1 - t) ** 2 + A[1] * 2 * t * (1 - t) + A[2] * t * t] for d in [W.unit(P(0.3 * e * math.cos(b), math.sin(b), math.cos(b))) for b in [math.tau * n / 6 for n in range(6)]]]
        px = P(e * 800, 0, -290); [fill(w, P(px[0], FY + 60 + 84 * m, px[2]), W.unit(P(-px[0], 0, -px[2])), UP, (30, 30, 79), W.BLUE if m % 2 else FLOWER, "that is his pole and it has got flowers on", 446, 1130) for m in range(16) if np.linalg.norm(P(px[0], FY + 60 + 84 * m, px[2])) < 1070]; [flw(P(px[0], 440 + 0 * m, px[2]) + W.unit(P(math.cos(b), 0.3, math.sin(b))) * 60, W.unit(P(math.cos(b), 0.3, math.sin(b))), 58, FLOWER) for m in range(1) for b in [math.tau * n / 5 for n in range(5)]]
        c = P(e * 560, FY + 12, -560); f = W.unit(P(-0.1 * e, 0, -1)); man(w, c, UP, f, FLAG, 1.9, ((0.5, 1.9), (0.1, 0.2)), 0.25, part="and those are his two friends and they hold him up"); hd(c + UP * 372, 51, f, W.BLUE, FLOWER, "and those are his two friends and they hold him up", False)
    for i in range(9): x = (i - 4) * 78; [fill(w, q, W.unit(P(0, 0.1, -1)), UP, (74, 13, 74), W.BLUE if i == 4 or m == 2 or abs(abs(i - 4) - abs(m - 2) * 1.6) < 0.7 else FLAG, "that is the flag and it goes round his middle", 446, 1130) for m in range(5) for q in [P(x, -640 + 78 * m, -520 + 0.0007 * x * x * 1)] if np.linalg.norm(q) > 510 and q[1] < -330]
    # and that is the bridge, it is red, it is behind, and everybody gives him some whisky
    PR = "that is the bridge and it is red and they are always painting it"
    for i in range(23):
        x = (i - 11) * 84; [fill(w, q, W.unit(P(0, -1, 0)) if m == 0 else Z, W.unit(P(1, sl, 0)), (52, 26, 96), W.BLUE if i % 5 == 0 else FLOWER, PR, 446, 1130) for (m, y, sl) in ((0, -330, 0), (1, -330 + 330 * abs(math.cos(x / 300)), 0.9 * (-1 if math.sin(x / 300) * math.cos(x / 300) > 0 else 1)), (1, -330 - 190 * abs(math.cos(x / 300)), 0.5 * (1 if math.sin(x / 300) * math.cos(x / 300) > 0 else -1))) for q in [P(x, y, 640)] if 560 < np.linalg.norm(q) < 1085]

    for i in range(7):
        a = math.radians(22 + (158 - (22)) * i / max(1, 7 - 1)); c = P(math.cos(a) * 860, FY + 10, math.sin(a) * 860); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (FLOWER, FLAG)[i % len((FLOWER, FLAG))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.45, ((0.2, 0.3), (0.7, 1.9)), 0.15, part="everybody gives him some whisky and it is lucky"); hd(c + UP * 1.45 * 196, 27 * 1.45, W.unit(f + UP * 0.3), W.BLUE, (FLOWER, FLAG)[(i + 1) % len((FLOWER, FLAG))], "everybody gives him some whisky and it is lucky", i % 3 == 0)

    floors.lay(w, "scales", FY - 6, "he walks seven miles and he does not say a word", FLOWER, FLAG)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had got eleven thousand of them and they stuck to each other", "he has only got holes for his eyes and one for the straw", "he has got flowers on his head and he must not put his arms down")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "burryman": eye([-80, 120, -1950], [0, 60, 0], 86),
    "face": eye([200, 640, -1650], [20, 640, -100], 34),
    "friend": eye([200, -350, -1950], [500, -520, -540], 44),
}
PARTS = {"nucleus": "Druse", "membrane": "Knotwork", "cytoplasm": ("Spore", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hogweed", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Goose", "Time", 5), ("MoleCricket", "Space", 4), ("Triturus", "Mass", 4), ("StagBeetle", "Charge", 4), ("Spirobranchus", "Space", 4))]
HIVES = []
