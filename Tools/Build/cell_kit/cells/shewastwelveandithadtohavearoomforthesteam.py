"""She has done the wings and she is on the inside.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shewastwelveandithadtohavearoomforthesteam"
SEED = 3820
NAME = "She Was Twelve and She Had Done All the Sums for a Horse"
DESCRIPTION = "It is a horse and it has got wings, and there is a stove in it. Ada Lovelace. It was in 1828, and she was twelve, and she was going to fly. Her father was a poet and he had gone off, and her mother did not want her to be one, so she had sums. She did sums before breakfast. And she looked at a dead crow, and she measured it, to see how much wing you got for how much bird. And she thought of silk and she thought of paper and she thought of wires. She hung up ropes in a room and she called it the flying room. And she was going to write a book with plates in it, Flyology. And then she thought that you would not want to flap all the way yourself. So she thought of a horse. You sat on its back, and there was a steam engine in its tummy, and it worked the wings. She signed her letters, your affectionate Carrier Pigeon. And her mother wrote back that she was neglecting her other lessons. And later on she wrote down some sums for a machine that nobody had built. It was the same sort of thing really."
SUBJECT = "ada lovelace aged twelve and flyology, a steam powered flying horse"
ORIGIN = {
    "maker": "a girl of twelve who had done all the sums",
    "today": "it only wants somebody to light it",
    "needs": "a room to fly in, and some more silk",
}
WINGS, HORSE, WORKS = W.TEAMS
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
    # there is a steam engine in its tummy, and the core is the fire
    for i in range(9):
        z = -260 + 105 * i; R = 560 + 40 * math.sin(math.pi * i / 8); k = 36
        for n in range(k):
            v = math.tau * (n + 0.5) / k; q = P(math.cos(v) * R * 0.94, math.sin(v) * R, z)
            if i % 2 == 0 and np.linalg.norm(q) > 470: fill(w, q, P(math.cos(v), math.sin(v), 0), Z, (52, 13, math.tau * R / k * 0.95), W.BLUE if n % 4 == 0 else HORSE, "it was all ribs and you could see in", 446, 1130)
            elif n % 4 == 0 and np.linalg.norm(q) > 470: fill(w, q, P(math.cos(v), math.sin(v), 0), Z, (150, 18, 34), WORKS, "it was all ribs and you could see in", 446, 1130)
    # wings, she had measured a crow
    for e in (-1, 1):
        sh = P(520 * e, 250, -100); el = P(680 * e, 790, -120); tp = P(1010 * e, 330, -230); tube(w, [sh, el], [56, 44], WORKS, "she looked at a dead crow and she measured it", 10, 50, lambda t, k: W.BLUE if k == 2 else WORKS); tube(w, [el, P(900 * e, 640, -180), tp], [42, 34, 16], WORKS, "she looked at a dead crow and she measured it", 9, 50, lambda t, k: W.BLUE if k == 2 else WORKS)
        for i in range(17):
            u = i / 16; p0 = sh + (el - sh) * min(1, u * 1.7) if u < 0.59 else el + (tp - el) * (u - 0.59) / 0.41; ln = 420 + 330 * math.sin(math.pi * u) ** 0.7 - 60 * u; d = W.unit(P(0.32 * e - 0.3 * e * max(0, u - 0.6), -1, -0.18)); sd = W.unit(P(e, 0.1, -0.25)); nn = W.unit(np.cross(d, sd)); nn = nn if nn[2] < 0 else -nn
            for m in range(7):
                q = p0 + d * (60 + ln / 7 * m) - Z * (18 + 10 * (i % 2)); wd = 40 if m < 6 else 27
                if 560 < np.linalg.norm(q) < 1105: fill(w, q, nn, d, (ln / 7 * 0.93, 12, wd), W.BLUE if m == 5 or (m + i) % 7 == 0 else WINGS, "she thought of silk and she thought of paper", 446, 1130)
        for i in range(12):
            u = i / 11; p0 = sh + (el - sh) * u; [fill(w, p0 + W.unit(P(0.1 * e, -1, -0.2)) * (30 + 74 * m) - Z * 58, -Z, UP, (70, 9, 34), WINGS if (i + m) % 3 else W.BLUE, "she thought of silk and she thought of paper", 446, 1130) for m in range(2)]
    # its neck and its head, and it is looking down to see who is going to get on
    tube(w, [P(60, 480, -250), P(130, 640, -300), P(120, 790, -340), P(50, 880, -350)], [190, 140, 112, 100], HORSE, "you sat on its back", 16, 56, lambda t, k: W.BLUE if k in (4,) else HORSE, th=10); tube(w, [P(60, 890, -350), P(-70, 850, -380), P(-210, 740, -400), P(-290, 670, -400)], [106, 100, 68, 66], HORSE, "you sat on its back", 14, 48, lambda t, k: W.BLUE if t > 0.84 or k == 10 else HORSE, th=10)
    for e in (-1, 1): (ball(P(-60, 885, -486), P(23, 26, 16), WORKS, "you sat on its back", 15, 11) if e > 0 else None); tube(w, [P(66, 960, -350 + 50 * e), P(80, 1000, -350 + 56 * e), P(70, 1045, -350 + 56 * e)], [28, 30, 8], HORSE, "you sat on its back", 8, 34); ball(P(-318, 676, -400 + 60 * e), P(13, 11, 9), WORKS, "you sat on its back", 10, 9)
    for i in range(9): u = i / 8; fill(w, P(176 + 90 * math.sin(math.pi * u) + 40 * u, 930 - 380 * u, -345 + 70 * u) + P(14 * (-1) ** i, 0, 26 * (-1) ** i), W.unit(P(0.4, 0.2, -1)), W.unit(P(0.5, -1, 0)), (84, 12, 64), WINGS if i % 3 else W.BLUE, "you sat on its back", 446, 1130)
    for (x, z, dy) in ((-300, -330, 0), (300, -330, 60), (-330, 430, 0), (330, 430, 0)): tube(w, [P(x, -480, z), P(x * 1.1, -640, z - (120 if dy else 10)), P(x * 1.1, -800 + dy, z - 30)], [104, 66, 48], HORSE, "it was all ribs and you could see in", 12, 54, lambda t, k: W.BLUE if k == 3 else HORSE, th=10); tube(w, [P(x * 1.1, -800 + dy, z - 30), P(x * 1.1, -865 + dy, z - 44)], [58, 74], WORKS, "it was all ribs and you could see in", 12, 40)
    for e in (-1, 1): [fill(w, P(math.cos(v) * R, math.sin(v) * R, -470 - 40 * (R < 480)), -Z, P(-math.sin(v), math.cos(v), 0), (38, 20, math.tau * R / 34 * 0.92), WORKS if (i % 4) else W.BLUE, "there was a steam engine in its tummy", 446, 1130) for R in ((452, 512) if e > 0 else ()) for i, v in enumerate(np.linspace(0, math.tau, 34, endpoint=False))]
    tube(w, [P(0, 560, 260), P(0, 760, 270), P(0, 900, 270)], [70, 62, 92], WORKS, "there was a steam engine in its tummy", 14, 46, lambda t, k: W.BLUE if t > 0.86 else WORKS)
    for i in range(20): a = i * 2.39996; u = i / 19; q = P(60 * math.cos(a) * (1 + 3 * u), 940 + 90 * u, 270 + 60 * math.sin(a) * (1 + 3 * u)); (fill(w, q, W.unit(P(math.cos(a), 1, math.sin(a))), W.unit(P(-math.sin(a), 0, math.cos(a))), (34, 14, 44), W.BLUE, "there was a steam engine in its tummy", 446, 1130) if np.linalg.norm(q) < 1090 else None)
    # she was twelve, and she has got her ruler, and the crow is on the table
    b = P(-60, -885, -560); b = P(-120, -880, -520); g = W.unit(P(0.5, 0, -0.86)); s_ = np.cross(UP, g); [[fill(w, b + UP * (30 + 44 * m) + P(math.cos(v), 0, math.sin(v)) * R, W.unit(P(math.cos(v), 0.4, math.sin(v))), UP, (math.tau * R / 11 * 0.88, 11, 42), W.BLUE if m == 0 or i % 5 == 0 else WINGS, "she did sums before breakfast", 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 11, endpoint=False))] for m, R in enumerate((104, 90, 72, 50))]; tube(w, [b + UP * 206, b + UP * 280], [38, 50], WINGS, "she did sums before breakfast", 9, 36); h = b + UP * 334; hd(h, 46, g, W.BLUE, WORKS, "she did sums before breakfast", True); [tube(w, [b + UP * 266 + s_ * 54 * e, b + UP * 226 + s_ * 74 * e + g * 50, b + UP * (330 if e > 0 else 220) + s_ * 64 * e + g * 110], [16, 14, 11], W.BLUE, "she did sums before breakfast", 6, 30) for e in (-1, 1)]; ru = b + UP * 336 + s_ * 64 + g * 116; [fill(w, ru + UP * 30 * i, g, UP, (27, 11, 32), W.BLUE if i % 2 else WORKS, "she did sums before breakfast", 446, 1130) for i in range(-2, 6)]
    t0 = P(190, -770, -560); [fill(w, t0 + P(66 * i, 0, 66 * j_), UP, X, (62, 16, 62), W.BLUE if (i + j_) % 3 == 0 else WORKS, "she looked at a dead crow and she measured it", 446, 1130) for i in (-2, -1, 0, 1, 2) for j_ in (-1, 0, 1)]; [rod(t0 + P(130 * i, -14, 60 * j_), t0 + P(130 * i, -120, 60 * j_), 18, WORKS, "she looked at a dead crow and she measured it", 40) for i in (-1, 1) for j_ in (-1, 1)]; ball(t0 + UP * 44, P(48, 27, 30), HORSE, "she looked at a dead crow and she measured it", 18, 9); ball(t0 + P(-62, 48, 0), 21, HORSE, "she looked at a dead crow and she measured it", 13, 9); fill(w, t0 + P(-94, 46, 0), UP, X, (26, 11, 10), WORKS, "she looked at a dead crow and she measured it", 446, 1130); [fill(w, t0 + P(6 + 14 * i, 36, 40 * e + 17 * i * e), W.unit(P(0, 1, 0.1 * e)), W.unit(P(0.45, 0, e)), (62, 9, 15), HORSE, "she looked at a dead crow and she measured it", 446, 1130) for e in (-1, 1) for i in range(4)]
    for r in range(6): R = 300 + 122 * r; k = round(math.tau * R / 122); [fill(w, P(math.cos(a) * R, -905, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (114, 10, math.tau * R / k * 0.92), W.BLUE if (n + r) % 5 == 0 else (WINGS, WORKS, HORSE)[(n // 2 + r) % 3], "she called it the flying room", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 905) < 1108]
    for i in range(12): a = math.radians(20 + 140 * i / 11); q = P(math.cos(a) * 900, 520, math.sin(a) * 900); (tube(w, [q, q - UP * 420, q - UP * 840 + P(30 * math.sin(i), 0, 0)], [11, 11, 11], WORKS, "she hung up ropes in a room", 5, 60, lambda t, k: W.BLUE if int(t * 14) % 3 == 0 else WORKS) if i % 2 == 0 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she did sums before breakfast", "she looked at a dead crow and she measured it", "there was a steam engine in its tummy", "you sat on its back")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "ada": eye([50, -450, -1750], [20, -700, -540], 46),
    "head": eye([150, 850, -1750], [-40, 740, -360], 50),
    "wing": eye([-1100, 500, -1650], [-400, 200, -100], 60),
}
PARTS = {"nucleus": "Campfires", "membrane": "Compasses", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Pollen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Spoonwing", "Mass", 4), ("Draco", "Charge", 4), ("Merops", "Time", 4), ("Sagittarius", "Space", 4), ("Rhamphorhynchus", "Space", 4))]
HIVES = []
