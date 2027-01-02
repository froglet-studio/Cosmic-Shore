"""Open wide. No, wider. Is that a street lamp?
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hecouldswallowaswordandsohecouldswallowthat"
SEED = 3984
NAME = "The Doctor Wanted to Look Down and He Knew a Man"
DESCRIPTION = "It is a man and he has got his head right back, and there is a pipe going in. And there was a doctor, and he wanted to see somebody's tummy, from the inside, when they were still using it. And nobody could look round the corner. And he thought, I will have a straight pipe. And they all said, nobody can swallow that, it is as long as your arm. And he went to a show, and there was a man, and he was swallowing swords. And he said to him, would you like to come round to mine. And he did it, he put his head back, and it went all the way down, it was forty seven centimetres. And the doctor had a lamp and some mirrors. And he looked. And it was too dark, he could not see a thing. But it did go in. And they did it properly after that, and it is because of him."
SUBJECT = "Adolf Kussmaul 1868 Freiburg, first gastroscopy on a sword swallower, rigid tube endoscope, Desormeaux lamp"
ORIGIN = {
    "maker": "a man, he is looking straight up",
    "today": "it is only a sword, it is only a sword, it is only a sword",
    "needs": "a drink of water, but not yet",
}
SKIN, COAT, SWORD = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # that is him, and he has got his head right back, and the core is his tummy, and that is what the doctor wants to see
    PS = "he put his head back and it went all the way down"; FY = -830
    def sil(y): return 560 if y < -200 else 560 + 60 * math.sin((y + 200) / 560 * math.pi) if y < 360 else max(120, 560 - 1.25 * (y - 360))
    for r in range(15):
        y = -640 + 84 * r; 
        if y > 640: continue
        R = sil(y) * (0.94 if y < -400 else 1); k = max(7, round(math.tau * R / 90))
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; q = P(math.cos(a) * R, y, math.sin(a) * R * 0.84)
            if np.linalg.norm(q) < 476: q = q * 484 / np.linalg.norm(q)
            if q[2] < -120 and math.hypot(q[0] / 400, (q[1] - 10) / 430) < 1: continue
            fill(w, q, W.unit(P(math.cos(a), 0.25 if y > 360 else 0, math.sin(a))), UP, (math.tau * R / k * 0.9, 12, 78), W.BLUE if (3 * n + 2 * r) % 17 == 0 else COAT if y < -380 else SKIN, PS, 446, 1130)
    for n in range(30): b = math.tau * n / 30; q = P(math.cos(b) * 410, 10 + math.sin(b) * 440, -400 + 60 * abs(math.cos(b))); fill(w, q, W.unit(P(0.4 * math.cos(b), 0.3 * math.sin(b), -1)), W.unit(P(-math.sin(b) * 410, math.cos(b) * 440, 0)), (38, 28, 80), W.BLUE if n % 5 == 0 else COAT, "that is the inside and nobody had seen it", 446, 1130) if np.linalg.norm(q) > 480 else None
    # that is his head, it is back, and those are his moustaches, and that is the pipe
    H = P(0, 730, -20); PH = "his head was right back and he could not say anything"
    for r in range(5):
        for n in range(13): a = math.tau * n / 13; ph = math.radians(-50 + 25 * r); d = P(math.cos(a) * math.cos(ph), math.sin(ph), math.sin(a) * math.cos(ph)); q = H + P(d[0] * 150, d[1] * 130, d[2] * 180); fill(w, q, d, W.unit(np.cross(P(-math.sin(a), 0, math.cos(a)), d)), (70 * math.cos(ph) + 6, 13, 60), W.BLUE if (n + r) % 8 == 0 else COAT if d[2] > 0.45 else SKIN, PH, 446, 1130) if ph < 0.75 else None
    for e in (-1, 1): [fill(w, H + P(e * (70 + 52 * g), 128 + 14 * g + 30 * (g == 3), -30 - 10 * g), W.unit(P(0, 0.4, -1)), W.unit(P(e, 0.2 + 0.5 * (g > 1), 0)), (46 - 8 * g, 24, 54), COAT, PH, 446, 1130) for g in range(4)]; ball(H + P(e * 62, 60, -164), P(24, 26, 20), W.BLUE, PH, 18, 12)
    PP = "it was a pipe and it was as long as your arm"
    for i in range(9): y = 500 + 66 * i; [fill(w, P(math.cos(b) * 44, y, -20 + math.sin(b) * 44), P(math.cos(b), 0, math.sin(b)), UP, (32, 13, 60), W.BLUE if (i + n) % 5 == 0 else SWORD, PP, 446, 1130) for n in range(7) for b in [math.tau * n / 7] if y < 1080]
    # there is the doctor, he has got a ladder, and he has got a lamp, and he is looking down it
    PD = "the doctor looked down it and it was too dark"; a_, b_ = P(560, FY + 20, -470), P(330, 700, -250); al = W.unit(b_ - a_); sd = W.unit(np.cross(al, P(-0.3, 0, -1))); L = np.linalg.norm(b_ - a_)
    for e in (-1, 1): [fill(w, q, W.unit(np.cross(al, sd)), al, (30, 24, 90), W.BLUE if i % 5 == 0 else SWORD, PD, 446, 1130) for i in range(int(L / 98)) for q in [a_ + al * (50 + 98 * i) + sd * e * 78] if np.linalg.norm(q) > 490]
    [fill(w, q, W.unit(np.cross(al, sd)), sd, (26, 22, 126), SWORD, PD, 446, 1130) for i in range(int(L / 84)) for q in [a_ + al * (40 + 84 * i)] if np.linalg.norm(q) > 490]
    c = P(400, 540, -330); f = W.unit(P(-0.9, 0, 0.45)); u = W.unit(UP + f * 0.5); man(w, c, u, f, COAT, 1.55, ((1.0, 1.5), (0.8, 2.0)), 0.3, part=PD); hd(c + u * 304, 46, W.unit(f - UP * 0.2), W.BLUE, SWORD, PD, False); ball(c + u * 250 + f * 190 + UP * 30, P(44, 54, 44), SWORD, PD, 28, 13)
    # and those are all of his swords, he has not brought them in, and that is the bucket, just in case
    for i in range(9):
        a = math.radians(154 + 26 * i) if i < 9 else 0; q0 = P(math.cos(a) * 800, FY + 50, math.sin(a) * 800)
        if q0[2] < -560 and abs(q0[0]) < 250: q0 = q0 * 1.0
        L_ = 320 + 90 * ((i * 5) % 3); T = P(-math.sin(a), 0, math.cos(a)); d = P(math.cos(a), 0, math.sin(a)); up = W.unit(UP + T * 0.22 * (-1) ** i); ps = "he had got nine swords and he had left them outside"
        [fill(w, q, d, up, (52 - (40 if g < 1 else 0), 14, 72), W.BLUE if g % 4 == 2 else SWORD, ps, 446, 1130) for g in range(int(L_ / 78)) for q in [q0 + up * (30 + 78 * g)] if np.linalg.norm(q) < 1100]; t_ = q0 + up * (40 + 78 * int(L_ / 78)); fill(w, t_, d, W.unit(np.cross(d, up)), (26, 28, 180), SKIN, ps, 446, 1130); fill(w, t_ + up * 58, d, up, (30, 30, 78), COAT, ps, 446, 1130); ball(t_ + up * 118, P(24, 24, 24), SKIN, ps, 18, 12)
    o = P(-330, FY + 90, -640); [fill(w, o + P(math.cos(b) * (84 + 12 * m), 62 * (m - 1), math.sin(b) * (84 + 12 * m)), W.unit(P(math.cos(b), -0.2, math.sin(b))), UP, (40, 14, 58), W.BLUE if m == 1 and n % 2 else COAT if m == 2 else SWORD, "and there was a bucket, just in case", 446, 1130) for m in range(3) for n in range(13) for b in [math.tau * n / 13]]
    for (i, (x, z)) in enumerate(((-640, -300), (-560, 380), (590, 370), (90, 700), (-740, 50), (740, 50))): c = P(x, FY + 14, z); f = W.unit(P(-x, 0, -z)); man(w, c, UP, f, (COAT, SWORD)[i % 2], 1.4, ((0.7, 1.8), (0.3, 0.5)), 0.1, part="nobody can swallow that, they said"); hd(c + UP * 274, 42, f, W.BLUE, (SWORD, SKIN)[i % 2], "nobody can swallow that, they said", False)
    for r in range(12): R = 40 + 86 * r; k = max(5, round(math.tau * R / 100)); [fill(w, q, UP, P(math.cos(a), 0, math.sin(a)), (math.tau * R / k * 0.9, 13, 78), W.BLUE if (n + r) % 9 == 0 else COAT if r % 3 == 0 else SWORD, "it was in a lecture and there were seats", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY - 6, math.sin(a) * R)] if np.linalg.norm(q) < 1105]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the doctor looked down it and it was too dark", "he had got nine swords and he had left them outside", "it was a pipe and it was as long as your arm", "and there was a bucket, just in case")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "man": eye([-150, 100, -1950], [0, 60, 0], 78),
    "doctor": eye([900, 900, -1550], [220, 640, -200], 44),
    "swords": eye([-1000, 300, -1500], [-200, -420, 0], 60),
}
PARTS = {"nucleus": "Lightship", "membrane": "Fiddles", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BleedingHeart", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Peacock", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Vipera", "Mass", 4), ("Caligo", "Space", 4), ("BarnOwl", "Charge", 4), ("Comet", "Time", 4), ("StarMole", "Mass", 4))]
HIVES = []
