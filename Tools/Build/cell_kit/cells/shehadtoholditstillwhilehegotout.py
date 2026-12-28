"""Her dad has gone to get them and she has got it all by herself.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shehadtoholditstillwhilehegotout"
SEED = 3854
NAME = "She Held the Boat Still With Two Oars While He Got Out"
DESCRIPTION = "It is a rock and there is a light on it, and there is a very small boat. Grace Darling. It was in September in 1838. Her dad looked after the lighthouse, and there were nine of them in it, and it was quite a long way out. And it had been blowing all night. And it was a quarter to five in the morning, and she looked out of her bedroom window, and there was a big black thing on the rock over there, and it was half of a ship. And they looked with the telescope. And there was somebody moving. And the lifeboat was not going to come in that. And there were only the two of them at home. So they got the rowing boat out. It was meant to have three men in it. And her mum helped them push it off. And they could not go straight there, they had to go all the way round the back, it was a mile. And when they got there he jumped out. And somebody had to keep it there, and not let it go on the rock, and there were two oars, and she had one in each hand, and it was going up and down like that. And there were nine people. They had to go twice. And then everybody wanted a bit of her hair. There were so many people that she said that she would soon be bald. They came past in steam boats and they had their picture taken with it. And she did not like any of it, she wanted to get on."
SUBJECT = "grace darling and her father rowing from longstone lighthouse to the wreck of the forfarshire, farne islands 1838"
ORIGIN = {
    "maker": "a lighthouse keeper's daughter who had looked out of the window",
    "today": "he has jumped out and she has got it all by herself",
    "needs": "another blanket, there are nine of them",
}
LIGHT, WRECK, SEA = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # it is the lamp, and it goes right out over there
    for e in (-1, 1):
        for i in range(8):
            x = 500 + 74 * i; h_ = 34 + 21 * i
            for j_ in range(-3, 4):
                if abs(j_) > 1.2 + 0.3 * i: continue
                q = P(e * x, 60 + j_ * 58, -40 * (1 if e > 0 else -1)); (fill(w, q, W.unit(P(0, 0.15, -1)), X, (50, 8, 68), W.BLUE if (i + j_) % 4 == 0 else LIGHT, "there was a light on it", 446, 1130) if 460 < np.linalg.norm(q) < 1100 else None)
    # it is in a cage, with a hat on
    for n in range(16):
        a = math.tau * n / 16; d = P(math.cos(a), 0, math.sin(a))
        [fill(w, d * 452 + UP * (-300 + 86 * r), d, UP, (22, 22, 80), W.BLUE if (r + n) % 4 == 0 else WRECK, "her dad looked after it", 446, 1130) for r in range(8)]
    for m in range(6): R = 510 * math.cos(m * 0.24) ; y = 390 + 74 * m; k = max(8, round(math.tau * R / 96)); [fill(w, d * R * (1 - 0.06 * m) + UP * y, W.unit(d * (1.1 - 0.15 * m) + UP * (0.5 + 0.2 * m)), P(-d[2], 0, d[0]), (82, 13, math.tau * R * (1 - 0.06 * m) / k * 0.92), W.BLUE if m == 0 and n % 2 else WRECK, "her dad looked after it", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (m % 2)) / k] for d in [P(math.cos(a), 0, math.sin(a))]]
    ball(P(0, 870, 0), P(64, 64, 64), LIGHT, "her dad looked after it", 32, 13)
    for n in range(34): a = math.tau * n / 34; d = P(math.cos(a), 0, math.sin(a)); fill(w, d * 540 - UP * 372, UP, P(-d[2], 0, d[0]), (150, 14, math.tau * 540 / 34 * 0.9), W.BLUE if n % 3 == 0 else WRECK, "her dad looked after it", 446, 1130); fill(w, d * 606 - UP * 320, d, UP, (13, 13, 84), LIGHT, "her dad looked after it", 446, 1130) if n % 2 else None
    for m in range(8):
        y = -430 - 62 * m; R = 250 + 16 * m; k = 22; [fill(w, d * R + UP * y, d, P(-d[2], 0, d[0]), (57, 14, math.tau * R / k * 0.92), W.BLUE if (n % 6 == 0 and m % 3 == 1) else LIGHT if (m // 2) % 2 else WRECK, "there were nine of them in it", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (m % 2)) / k] for d in [P(math.cos(a), 0, math.sin(a))] if np.linalg.norm(d * R + UP * y) > 440]
    # it had been blowing all night
    def sea(x, z): return -790 + 46 * math.sin(x / 110 + z / 190) + 30 * math.sin(z / 85 - x / 260)
    for r in range(9):
        R = 340 + 74 * r; k = max(8, round(math.tau * R / 92))
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; x, z = math.cos(a) * R, math.sin(a) * R - 40; y = sea(x, z); q = P(x, y, z); n_ = W.unit(P(-(sea(x + 9, z) - y) / 9, 1, -(sea(x, z + 9) - y) / 9)); t_ = P(-math.sin(a), 0, math.cos(a)); (fill(w, q, n_, W.unit(t_ - n_ * (t_ @ n_)), (69, 11, math.tau * R / k * 0.91), W.BLUE if y > -748 else SEA, "it was going up and down like that", 446, 1130) if np.linalg.norm(q) < 1125 else None)
    # there is a very small boat, and there are two oars and she has got one in each hand
    BC = P(-190, sea(-190, -600) + 70, -600); bf = W.unit(P(1, 0.22, -0.18)); bs = W.unit(np.cross(UP, bf)); bu = np.cross(bf, bs)
    for i in range(13):
        u = (i - 6) / 6; wd = 86 * math.sqrt(max(1 - u * u * 0.93, 0)); [fill(w, BC + bf * u * 230 + bs * e * wd * (0.7 + 0.15 * m) + bu * (-34 + 32 * m + 26 * u * u), W.unit(bs * e - bu * 0.4), bf, (30, 13, 36), W.BLUE if m == 2 else LIGHT, "it was meant to have three men in it", 446, 1130) for e in (-1, 1) for m in range(3)]
    man(w, BC - bu * 20, bu, W.unit(-bf * 0.4 - Z), LIGHT, 1.35, ((1.6, 1.3), (1.6, 1.3)), 0.2, part="she had to hold it still"); hd(BC + bu * 246, 38, W.unit(bf - Z * 0.7), W.BLUE, WRECK, "she had to hold it still", True); [fill(w, BC + bu * (14 + 34 * m) + (bf * math.cos(b) + bs * math.sin(b)) * (62 - 13 * m), W.unit(bf * math.cos(b) + bs * math.sin(b) + bu * 0.4), bu, (math.tau * (62 - 13 * m) / 8 * 0.9, 10, 35), W.BLUE if m == 0 else LIGHT, "she had to hold it still", 446, 1130) for m in range(3) for b in [math.tau * n / 8 for n in range(8)]]
    for e in (-1, 1): p0 = BC + bu * 130 + bs * e * 40 - Z * 30; p1 = BC + bs * e * 250 - bu * 40 + bf * 40 * e; rod(p0, p1, 14, W.BLUE, "there were two oars", 48); fill(w, p1 + W.unit(p1 - p0) * 30, bu, W.unit(p1 - p0), (40, 12, 74), W.BLUE, "there were two oars", 446, 1130)
    # that is half of a ship, and somebody was moving
    for i in range(26): a = i * 2.39996; u = (i * 0.7549) % 1; q = P(590 + 130 * math.cos(a) * math.sqrt(u), -800 + 60 * (1 - u), -330 + 170 * math.sin(a) * math.sqrt(u)); ball(q, P(54, 40, 50) * (0.7 + 0.5 * ((i * 0.618) % 1)), WRECK, "it was a rock", 40, 15) if i < 13 and np.linalg.norm(q) < 1040 else None
    sf = W.unit(P(0.5, 0.72, 0.45)); ss = W.unit(np.cross(sf, P(0, 0.3, -1))); su = np.cross(ss, sf); S0 = P(520, -720, -360)
    for i in range(9):
        wd = 118 * (1 - (i / 9.5) ** 2.2); [fill(w, S0 + sf * 42 * i + ss * wd * math.sin(b) + su * wd * 0.9 * math.cos(b), W.unit(ss * math.sin(b) + su * math.cos(b)), sf, (math.tau * wd / 14 * 0.92 + 4, 13, 39), W.BLUE if (n + i) % 6 == 0 else LIGHT if n in (0, 1) else WRECK, "it was half of a ship", 446, 1130) for n in range(-5, 6) for b in [math.tau * n / 14]]
    for i, (x, y, z) in enumerate(((450, -720, -540), (560, -725, -560), (660, -700, -470))): man(w, P(x, y, z), UP, W.unit(P(-1, 0, -0.5)), LIGHT, 0.8, ((0.8, 2.9), (0.4, 2.8)), 0.1, part="there was somebody moving"); hd(P(x, y + 157, z), 26, W.unit(P(-1, 0, -0.5)), W.BLUE, LIGHT, "there was somebody moving", False)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she had to hold it still", "there were two oars", "it was meant to have three men in it", "there was somebody moving", "it was half of a ship")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "boat": eye([-250, -350, -1750], [-130, -640, -550], 40),
    "light": eye([0, 250, -1950], [0, -40, 0], 64),
    "wreck": eye([1100, -200, -1500], [480, -600, -400], 42),
}
PARTS = {"nucleus": "Druse", "membrane": "Rainclouds", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 3), ("Moth", "Space", 2))]
HIVES = []
