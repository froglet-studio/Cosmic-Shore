"""She is off the ground and she has got a drink in her hand.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shehaditinasilverflaskandherdadthrewitdown"
SEED = 3733
NAME = "She Had a Sip Between the Sets and Then She Flew"
DESCRIPTION = "Everybody else played in a corset, and you could see it on the washing line, and it was not very comfortable. And you patted it back, and you said, oh, well played. And she came on, and she had bare arms, and she had a white fur coat over the top, and she had yards of something orange round her head. And she had not got a corset. And you could see her ankles. And she jumped. And nobody had ever seen anybody jump, not like that, with both feet, and one arm right out, like somebody getting an apple. And the queen sat up. And her dad used to put a handkerchief on the court, and she had to hit it, and then he folded it in half, and then he folded it in half again. And then it was a coin. And when it was going badly he threw her down a little silver flask, and it had brandy in, and she had a sip of it, and she did up the top, and she threw it back. And then she went up in the air. And there was a queue right round the ground to see her, and they had to go and build a bigger one. And she lost one match in seven years. And she never looked as if she was running. She only looked as if the ball had been told where she would be."
SUBJECT = "Suzanne Lenglen at Wimbledon in 1919, leaping tennis champion with a bandeau, fur coat and a flask of brandy."
ORIGIN = {
    "maker": "her dad, and a handkerchief",
    "today": "one more set, and a sip of it first",
    "needs": "a bigger ground, there is a queue right round this one",
}
COURT, GRASS, HER = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # she went up in the air, with both feet, and one arm right out, like somebody getting an apple
    g = W.unit(P(-0.55, 0, -0.85)); s_ = np.cross(UP, g); c = P(70, -120, -640); lean = W.unit(UP + g * 0.28)
    tube(w, [c, c + lean * 90, c + lean * 180, c + lean * 235], [58, 54, 74, 40], HER, "she had a sip and then she flew", 11, 36, lambda t, k: W.BLUE if 0.12 < t < 0.34 else HER)
    for m in range(6): R = 66 + 27 * m; dd = c - lean * (10 + 31 * m) - g * 9 * m; [fill(w, dd + (g * math.cos(v) + s_ * math.sin(v)) * R, W.unit(g * math.cos(v) + s_ * math.sin(v) + UP * 0.75), -g * math.sin(v) + s_ * math.cos(v), (40, 10, math.tau * R / 16 * 0.9), W.BLUE if (k_ + m) % 2 else HER, "she had a sip and then she flew", 446, 1130) for k_, v in enumerate(np.linspace(0, math.tau, 16, endpoint=False))]
    h = c + lean * 312; hd(h, 66, W.unit(g + UP * 0.35), W.BLUE, COURT, "she had a sip and then she flew")
    for m in range(2): [fill(w, h + UP * (24 + 21 * m) + (g * math.cos(v) + s_ * math.sin(v)) * (78 - 3 * m), g * math.cos(v) + s_ * math.sin(v), -g * math.sin(v) + s_ * math.cos(v), (19, 12, 32), HER, "yards of something round her head", 446, 1130) for v in np.linspace(0, math.tau, 14, endpoint=False)]
    sh = c + lean * 215; el = sh + W.unit(UP + g * 0.7 + s_ * 0.5) * 150; ha = el + W.unit(UP * 0.9 + g * 0.6 + s_ * 0.2) * 140; tube(w, [sh + s_ * 60, el, ha], [28, 24, 20], W.BLUE, "like somebody getting an apple", 7, 36)
    rd = W.unit(UP * 0.8 + g * 0.6 + s_ * 0.35); rod(ha, ha + rd * 90, 24, HER, "like somebody getting an apple", 40); rc = ha + rd * 185; rn = W.unit(g - rd * (g @ rd)); rs = np.cross(rd, rn)
    [fill(w, rc + (rd * math.cos(v) * 98 + rs * math.sin(v) * 74), rn, W.unit(-rd * math.sin(v) * 98 + rs * math.cos(v) * 74), (18, 24, 34), COURT, "like somebody getting an apple", 446, 1130) for v in np.linspace(0, math.tau, 16, endpoint=False)]; [fill(w, rc + rs * 27 * i, rn, rd, (8, 8, 140 - 26 * abs(i)), W.BLUE, "like somebody getting an apple", 446, 1130) for i in range(-2, 3)]
    a2 = sh + W.unit(-s_ * 0.95 - UP * 0.25 + g * 0.1) * 130; tube(w, [sh - s_ * 60, a2, a2 + W.unit(-s_ * 0.8 + UP * 0.35) * 130], [27, 23, 17], W.BLUE, "she had a sip and then she flew", 7, 36)
    for e in (-1, 1): k0 = c - lean * 150 + s_ * 40 * e; k1 = k0 + W.unit(-UP * 0.8 + (g if e > 0 else -g) * 0.75) * 130; k2 = k1 + W.unit(-UP * (0.7 if e > 0 else 0.25) - g * (0.1 if e > 0 else 1)) * 135; tube(w, [k0, k1, k2], [31, 27, 20], W.BLUE, "you could see her ankles", 7, 38); ball(k2, P(30, 26, 44), HER, "you could see her ankles", 19, 10)
    # the ball had been told where she would be
    bl = rc + rn * 90 + rd * 40; ball(bl, 30, W.BLUE, "the ball had been told where she would be", 17, 9); last = None
    for n in range(60):
        t = n / 59; a = math.radians(-128 - 250 * t); R = 700 + 60 * math.sin(3 * t); q = P(math.cos(a) * R, 330 + 260 * math.sin(math.pi * t) - 340 * t, math.sin(a) * R)
        if last is not None and n % 2: u = W.unit(q - last); fill(w, q, W.unit(P(q[0], 0.3 * q[1], q[2])), u, (20, 11, 44), COURT, "the ball had been told where she would be", 446, 1130)
        last = q
    # it was all marked out, and a net, and it goes round
    for r in range(6):
        R = 540 + 78 * r; k = round(math.tau * R / 108)
        for n in range(k): a = math.tau * (n + 0.5 * (r % 2)) / k; fill(w, P(math.cos(a) * R, -560, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (71, 12, 102), W.BLUE if r in (1, 5) else GRASS, "it was all marked out", 446, 1130) if math.hypot(R, 560) < 1120 else None
    for e in (-1, 1):
        for i in range(8):
            q = P(e * (470 + 58 * i), 0, 40); [fill(w, q + UP * (-524 + 38 * m), Z, X, (12, 12, 50), COURT if m < 4 else W.BLUE, "a net", 446, 1130) for m in range(5)]; fill(w, q + UP * -448 + X * 28, Z, UP, (10, 12, 150), COURT, "a net", 446, 1130)
        rod(P(e * 920, -550, 40), P(e * 920, -330, 40), 26, HER, "a net", 44)
    # her dad put a handkerchief down and she had to hit it, and it had brandy in
    q = P(-470, -540, -520); [fill(w, q + P(38 * i, 4 * ((i + j_) % 2), 38 * j_), UP, X, (35, 12, 35), HER if abs(i) == 1 or abs(j_) == 1 else W.BLUE, "a handkerchief and then it was a coin", 446, 1130) for i in range(-1, 2) for j_ in range(-1, 2)]
    b = P(590, -550, -420); g2 = W.unit(P(-0.7, 0, -0.5)); man(w, b, UP, g2, COURT, 1.75, ((1.4, 2.2), (0.5, 0.7)), 0.0, part="her dad threw it down"); hd(b + UP * 343, 58, W.unit(g2 + UP * 0.4), W.BLUE, HER, "her dad threw it down"); fl = b + g2 * 250 + UP * 420; [fill(w, fl + UP * 34 * m + X * 30 * i, -Z, UP, (28, 30, 31), W.BLUE if m == 2 else HER, "it had brandy in", 446, 1130) for m in range(-1, 3) for i in (-1, 0, 1) if m < 2 or i == 0]
    # there was a queue right round the ground to see her, and the queen sat up
    for r in range(2):
        R = 960 + 70 * r; k = 40
        for n in range(k):
            a = math.radians(-32 + 244 * (n + 0.5 * r) / k); o = P(math.cos(a), 0, math.sin(a)); q = o * (900 + 60 * r) + UP * (-430 + 130 * r); C_ = (COURT, HER, COURT, W.BLUE)[(n * 3 + r) % 4]; tube(w, [q, q + UP * 90], [36, 26], C_, "there was a queue right round", 6, 42); ball(q + UP * 122, 27, W.BLUE if C_ is not W.BLUE else HER, "there was a queue right round", 21, 10)
            fill(w, q - UP * 20, UP, P(-math.sin(a), 0, math.cos(a)), (64, 14, 62), GRASS, "there was a queue right round", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she had a sip and then she flew", "like somebody getting an apple", "you could see her ankles", "it had brandy in")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([-350, 50, -1900], [30, 60, -640], 42),
    "dad": eye([-200, -150, -1650], [500, -260, -430], 52),
    "queue": eye([0, 420, -1000], [0, -300, 600], 80),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Festmasks", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Frond", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Trumpet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Spoonbill", "Space", 3), ("Paradisaea", "Time", 4), ("Ailurus", "Mass", 4), ("Macaw", "Time", 3), ("Corythosaurus", "Charge", 2))]
HIVES = []
