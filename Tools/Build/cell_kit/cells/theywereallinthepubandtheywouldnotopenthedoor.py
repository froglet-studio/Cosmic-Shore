"""She has got her front feet on the reins.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theywereallinthepubandtheywouldnotopenthedoor"
SEED = 3822
NAME = "They All Ran Into the Inn and They Would Not Let Him In"
DESCRIPTION = "It is the mail coach and there is a lioness on it. The Pheasant Inn, near Salisbury. It was in October in 1816, and it was dark, and it was the coach from Exeter, and they were just slowing down. And the driver thought there was a calf running next to the horses. And it jumped. And it was a lioness, and she had got out of a circus down the road. She had hold of the front one, he was called Pomegranate, and he used to be a race horse. And he kicked her. And there was a big dog, and he went for her too. And all the people in the coach got down very fast, and they ran in the inn, and they shut the door and they put a chair against it. And there was one man who was not quick enough. And he banged and he banged, and they looked at him through the window. And she went past him. She brushed against his coat. And she went under a barn, and her keeper crawled in after her with a candle, and he said come on, and they carried her out in a sack. And the horse got better, and they put him in the circus too. You could see them both for a shilling."
SUBJECT = "the lioness that attacked the exeter mail coach at winterslow hut, pheasant inn, 1816"
ORIGIN = {
    "maker": "a driver who thought it was a calf",
    "today": "she has got the front one, and he has kicked her",
    "needs": "a big dog, and could you shut that door",
}
LIONESS, INN, COACH = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # she jumped, and she goes right over the core
    def fur(t, k): return W.BLUE if (k * 5 + int(t * 34)) % 12 == 0 else LIONESS
    ps = [P(700 * math.cos(math.radians(a)) * 1.02, 640 * math.sin(math.radians(a)) + 40, -40 - 150 * (1 - math.sin(math.radians(a)))) for a in (158, 138, 116, 94, 72, 52, 36)]
    tube(w, ps, [150, 178, 164, 158, 176, 172, 130], LIONESS, "it was a lioness and she had got out of a circus", 18, 62, fur, th=9)
    hc = P(800, 320, -300); ball(hc, P(150, 150, 150), LIONESS, "it was a lioness and she had got out of a circus", 50, 10, lambda q: W.BLUE if (q[0] * 7 + q[1] * 9) % 5 < 0.4 else LIONESS); mz = hc + P(24, -56, -140); ball(mz, P(74, 56, 60), W.BLUE, "it was a lioness and she had got out of a circus", 28, 10); ball(mz + P(0, 32, -52), P(26, 17, 14), COACH, "it was a lioness and she had got out of a circus", 14, 10)
    for e in (-1, 1): disc(hc + P(64 * e, 44, -128), W.unit(P(0.3 * e, 0.1, -1)), 27, INN, "it was a lioness and she had got out of a circus", 18, 11); disc(hc + P(112 * e, 132, -10), W.unit(P(0.4 * e, 0.3, -1)), 52, LIONESS, "it was a lioness and she had got out of a circus", 28, 12, lambda t: COACH if t < 0.5 else LIONESS); [fill(w, mz + P(74 * e + 30 * e * 1, 2 + 18 * i, -20), W.unit(P(0, 0.3, -1)), W.unit(P(e, 0.2 * i, 0)), (96, 9, 9), W.BLUE, "it was a lioness and she had got out of a circus", 446, 1130) for i in (-1, 0, 1)]
    for z in (-1, 1): tube(w, [P(640, 330, -110 + 90 * z), P(740, 60, -300 + 70 * z), P(700, -210, -400 + 60 * z), P(660, -330, -440 + 50 * z)], [92, 66, 48, 54], LIONESS, "she had hold of the front one", 11, 50, fur, th=10); [fill(w, P(640 + 26 * j_, -372, -462 + 50 * z), W.unit(P(0, -0.3, -1)), UP, (34, 13, 14), W.BLUE, "she had hold of the front one", 446, 1130) for j_ in (-1, 0, 1)]; tube(w, [P(-660, 280, -110 + 80 * z), P(-840, 120, -160 + 80 * z), P(-800, -120, -190 + 90 * z), P(-900, -260, -210 + 90 * z)], [120, 86, 52, 46], LIONESS, "and it jumped", 12, 52, fur, th=10)
    tube(w, [P(-740, 420, -80), P(-880, 500, -120), P(-950, 400, -180), P(-960, 260, -210)], [36, 27, 25, 34], LIONESS, "and it jumped", 8, 44, lambda t, k: COACH if t > 0.82 else fur(t, k))
    # and this is the front one, he was called Pomegranate, and he used to be a race horse
    def horse(c, f, k, C_, part, rear=0.0):
        s_ = np.cross(UP, f); up = W.unit(UP - f * rear * 0.7) if rear else UP; fw = W.unit(f + UP * rear); A = lambda x, y, z=0: c + fw * x * k + up * y * k + s_ * z * k
        tube(w, [A(-110, 150), A(-40, 150), A(60, 152), A(110, 172)], [54 * k, 58 * k, 56 * k, 46 * k], C_, part, 12, 40 * k + 6, lambda t, q: W.BLUE if q % 12 == 5 else C_, th=10); tube(w, [A(108, 180), A(150, 250), A(164, 300)], [44 * k, 32 * k, 28 * k], C_, part, 9, 34 * k + 4); tube(w, [A(158, 308), A(200, 290), A(248, 258)], [32 * k, 27 * k, 19 * k], C_, part, 9, 30 * k + 4, lambda t, q: W.BLUE if t > 0.8 else C_); [fill(w, A(150, 344, 14 * e), s_ * e, up, (38 * k, 11, 15), C_, part, 446, 1130) for e in (-1, 1)]; [fill(w, A(128 - 8 * i, 226 + 24 * i), s_, up, (24 * k, 34, 24 * k), W.BLUE, part, 446, 1130) for i in range(5)]
        for e in (-1, 1): h1 = A(-96, 110, 26 * e); tube(w, [h1, h1 - UP * 70 * k - f * 10, h1 - UP * 140 * k], [24 * k, 15 * k, 17 * k], C_, part, 7, 36); h2 = A(92, 118, 26 * e); tube(w, [h2, h2 + fw * 60 * k * (1 if rear else 0.2 * e) - UP * 50 * k, h2 + fw * (70 if rear else 10 * e) * k - UP * (120 if rear else 134) * k], [22 * k, 15 * k, 17 * k], C_, part, 7, 36)
        tube(w, [A(-128, 172), A(-164, 120), A(-172, 50)], [15, 17, 9], W.BLUE, part, 5, 34)
    f = W.unit(P(0.96, 0, -0.28)); s_ = np.cross(UP, f)
    horse(P(480, -760, -490), f, 1.35, COACH, "he was called Pomegranate and he kicked her", 0.4); horse(P(110, -850, -560), f, 1.12, INN, "they were just slowing down")
    # the coach, and the driver thought that it was a calf
    c = P(-330, -800, -470)
    for i in range(-2, 3):
        for m in range(4): [fill(w, c + f * 66 * i + UP * (50 + 60 * m) + s_ * 108 * e, s_ * e, UP, (57, 13, 62), W.BLUE if (abs(i) == 1 and m == 2) else INN if m == 0 else COACH, "it was the mail coach from Exeter", 446, 1130) for e in (-1, 1)]
        [fill(w, c + f * 66 * i + UP * 296 + s_ * 70 * j_, UP, f, (62, 14, 66), COACH if (i + j_) % 2 else W.BLUE, "it was the mail coach from Exeter", 446, 1130) for j_ in (-1, 0, 1)]
    for i in (-1, 1): [disc(c + f * 122 * i + s_ * 140 * e + UP * 4, s_ * e, 82 if i < 0 else 66, INN, "it was the mail coach from Exeter", 27, 15, lambda t: W.BLUE if t < 0.3 else INN) for e in (-1, 1)]
    q = c + f * 118 + UP * 306; sit(w, q, f, INN, 1.2, ((1.2, 1.6), (0.9, 2.9)), "the driver thought there was a calf"); hd(q + UP * 147, 39, f, W.BLUE, COACH, "the driver thought there was a calf"); disc(q + UP * 173, UP, 62, COACH, "the driver thought there was a calf", 27, 10)
    # they all ran in the inn, and they are looking at him through the window
    NN = 27
    for n in range(NN):
        a = math.radians(4 + 172 * n / (NN - 1)); o = P(math.cos(a), 0, math.sin(a)); s2 = P(-math.sin(a), 0, math.cos(a)); L = math.radians(172 / (NN - 1)) * 860
        for m in range(8):
            q = o * 860 + UP * (-680 + 108 * m); win = n % 4 == 2 and m in (1, 2, 4, 5)
            if win and m in (1, 4): hd(q + UP * 40 - o * 6, 38, -o, W.BLUE, LIONESS if m == 1 else COACH, "they looked at him through the window"); 
            if win or np.linalg.norm(q) > 1100: continue
            fill(w, q, -o, UP, (100, 10, L * 0.9), W.BLUE if (n % 4 in (1, 3) and m in (1, 2, 4, 5)) else INN, "they all ran in the inn and shut the door", 446, 1130)
        for j_ in range(2): q = o * (850 - 0 * j_) + UP * (190 + 74 * j_) - o * (-20 - 70 * j_); (fill(w, q, W.unit(UP - o * 0.9), s2, (L * 0.9, 13, 96), COACH if (n + j_) % 3 else W.BLUE, "they all ran in the inn and shut the door", 446, 1130) if np.linalg.norm(q) < 1100 else None)
    # there was one man who was not quick enough
    b = P(-600, -700, 260); g = W.unit(P(-0.5, 0, 0.85)); b = P(-560, -760, 170); man(w, b, UP, g, LIONESS, 1.6, ((1.2, 2.6), (1.3, 2.2)), 0.5, part="there was one man who was not quick enough"); hd(b + UP * 314, 48, W.unit(P(0.5, 0, -0.85)), W.BLUE, INN, "there was one man who was not quick enough")
    # and there was a big dog
    beast(w, P(330, -905, -180) + P(0, 40, -470) * 0 + P(-20, 45, -390), UP, W.unit(P(0.9, 0, 0.3)), INN, 1.0, legs=50, ears=26, nose=34, trim=W.BLUE, part="there was a big dog and he went for her too")
    for r in range(6):
        R = 330 + 118 * r; k = round(math.tau * R / 118)
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; y = -880 if math.sin(a) < 0.05 else -780
            if math.hypot(R, y) < 1112: fill(w, P(math.cos(a) * R, y, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (110, 10, math.tau * R / k * 0.92), W.BLUE if (n + 2 * r) % 7 == 0 else COACH if (n + r) % 2 else INN, "it was dark", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was called Pomegranate and he kicked her", "the driver thought there was a calf", "there was a big dog and he went for her too", "it was the mail coach from Exeter")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "horse": eye([450, -250, -1750], [430, -520, -460], 48),
    "coach": eye([-450, -350, -1750], [-280, -620, -470], 44),
    "lioness": eye([500, 700, -1650], [150, 350, -100], 64),
}
PARTS = {"nucleus": "Campfires", "membrane": "Gaslights", "cytoplasm": ("Spore", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("ViolinBeetle", "Time", 4), ("Poodle", "Mass", 4), ("Zebra", "Charge", 2), ("Lyrebird", "Space", 4), ("Butterfly", "Space", 3))]
HIVES = []
