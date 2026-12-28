"""It is a zebra and it is in the wrong wood.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasthequeensanditlivedatthebackofthepalace"
SEED = 3702
NAME = "There Was a Queue to See It and It Bit the Man in Front"
DESCRIPTION = "It came on a ship. And there had been two, and there was only one now. And it was a present for the queen, for getting married. And nobody there had ever seen one, and they thought that somebody had done it with a brush. And it lived in a field at the back of the palace, and there was a guard. And there was a queue, all day, and there were people who sold you things in the queue. And it was cross. And it kicked, and it bit, and there were some songs about it, and they were rude ones. And there was a man who did horses. He had done all the best horses there were, and he had been inside them to see how they went. And they said, would you do this one. And he went, and he stood there with his board. And it looked at him. And it did not have a horse's face, it had its own. And he did it exactly. And he did every stripe, and he did how they go round the corner at the top of the leg, and he got the ears right. And then he had to do the behind of it. And he had never been to where it came from, and he did not know what they had there. And so he did a wood, and it was an English one, and it was a bit damp. And there it is. And it is standing very still, and it is listening. And it is thinking, there are no others."
SUBJECT = "George Stubbs' painting Zebra of 1763: Queen Charlotte's zebra from the Cape, kept at Buckingham House, painted from life in an English woodland."
ORIGIN = {
    "maker": "a man who did horses",
    "today": "it is standing very still and it is listening",
    "needs": "another one",
}
ZEBRA, WOOD, FRAME = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # so he did a wood, and it was an English one, and it was a bit damp: it is in a gold frame and the core is the light coming through
    for t in range(52):
        u = (t + 0.5) / 52 * 4; side = int(u); v = (u - side) * 2 - 1; Wd, Hh = 900, 560; x, y, ax_ = ((v * Wd, Hh, X), (Wd, -v * Hh, UP), (-v * Wd, -Hh, X), (-Wd, v * Hh, UP))[side]
        for g in range(3): xx, yy = x * (1 + 0.075 * g * (side % 2)) , y * (1 + 0.12 * g * (side % 2 == 0)); p = P(xx, yy, 330 - 0.00022 * (xx * xx + yy * yy) - 34 * (g == 1)); (fill(w, p, W.unit(P(0, 0, -1) + P(xx, yy, 0) * 0.0003 * (g - 1)), ax_, (66, 24, (2 * Wd if side % 2 == 0 else 2 * Hh) / 13 * 0.93), W.BLUE if g == 1 and t % 2 else ZEBRA if g == 0 or (g == 2 and t % 3 == 0) else FRAME, "they said would you do this one and there it is", 446, 1130) if 505 < np.linalg.norm(p) < 1096 else None)
    for n in range(9):
        x = -760 + 190 * n + 30 * math.sin(n * 2.2); z = 470 + 40 * math.cos(n * 1.7) - 0.00025 * x * x; th = 46 + 22 * (n % 3 == 0); pts = [P(x, -520, z), P(x + 20 * math.sin(n), -150, z), P(x + 50 * math.sin(n * 1.3), 200, z), P(x + 110 * math.sin(n * 2.1), 500, z - 30)]; tube(w, pts, [th * 1.4, th, th * 0.8, th * 0.4], WOOD if n % 3 else ZEBRA, "and so he did a wood and it was a bit damp", 8, 74, lambda t, k, n=n: W.BLUE if (k * 3 + int(t * 40)) % 11 == 0 else WOOD if n % 3 else ZEBRA, 9)
        for m in range(13): a = m * W.GOLDEN; c = P(x + 60 * math.sin(n * 2.1) + math.cos(a) * 26 * math.sqrt(m) * 1.5, 330 + 170 * ((m * 0.618) % 1) + 30 * math.sin(a), z - 60 - 50 * math.sin(a)); u = W.unit(P(math.cos(a), 0.5 * math.sin(m), -0.4)); (fill(w, c, W.unit(P(0.4 * math.sin(m), 0.5, -1)), u, (62, 12, 84), W.BLUE if m % 6 == 0 else WOOD, "and so he did a wood and it was a bit damp", 446, 1130) if 505 < np.linalg.norm(c) < 1080 else None)
    # it had its own face, and he did every stripe, and he did how they go round the corner at the top of the leg
    c = P(-60, -480, -600); f = P(-1, 0, 0); up = UP; sd = P(0, 0, -1)
    def stripes(pts, rad, n_, step, part, ph=0):
        i_ = [0]
        tube(w, pts, rad, ZEBRA, part, n_, step, lambda t, k: ZEBRA if int(round(t * L_[0] / step)) % 2 == ph else W.BLUE)
    L_ = [0]
    def run(pts, rad, n_, step, part, ph=0): L_[0] = sum(np.linalg.norm(pts[i + 1] - pts[i]) for i in range(len(pts) - 1)); stripes(pts, rad, n_, step, part, ph)
    bp = "and he did every stripe"
    run([c + P(250, 0, 0), c + P(180, 14, 0), c + P(60, -8, 0), c + P(-80, -4, 0), c + P(-180, 24, 0)], [64, 116, 124, 112, 80], 14, 34, bp); run([c + P(-170, 40, 0), c + P(-250, 150, 0), c + P(-300, 268, 0)], [84, 62, 50], 11, 31, bp); hh = c + P(-318, 320, 0); run([hh + P(26, 10, 0), hh + P(-60, -30, -10), hh + P(-160, -92, -16)], [54, 50, 32], 9, 28, "it did not have a horse's face it had its own"); ball(hh + P(-196, -112, -18), 32, WOOD, "it did not have a horse's face it had its own", 20, 12); ball(hh + P(-52, -4, -56), 14, WOOD, "it did not have a horse's face it had its own", 13, 9); [rod(hh + P(24, 50, 22 * e), hh + P(40, 128, 34 * e), 20, ZEBRA if e > 0 else WOOD, "and he got the ears right", 27, 2) for e in (-1, 1)]
    for m in range(9): t = m / 8; p = c + P(-170 - 136 * t + 58, 120 + 240 * t, 0); fill(w, p, sd, W.unit(P(0.6, 0.6, 0)), (30, 20, 62), WOOD if m % 2 else ZEBRA, "and he did every stripe", 446, 1130)
    for (x, dz, ph) in ((-150, -56, 0), (-120, 56, 1), (190, -60, 1), (226, 60, 0)): run([c + P(x, -76, dz), c + P(x + (14 if x > 0 else 0), -180, dz), c + P(x - (6 if x > 0 else 0), -290, dz)], [54 if x > 0 else 44, 27, 21], 8, 27, "and he did how they go round the corner at the top of the leg", ph); fill(w, c + P(x - 6, -326, dz), UP, X, (56, 36, 46), WOOD, "and he did how they go round the corner at the top of the leg", 446, 1130)
    tube(w, [c + P(300, 20, 0), c + P(360, -60, 0), c + P(368, -180, 0)], [15, 14, 24], ZEBRA, "and he did every stripe", 6, 30, lambda t, k: WOOD if t > 0.75 else W.BLUE if k % 2 else ZEBRA)
    for i in range(-7, 8): [(fill(w, P(96 * i, -836 + 7 * math.sin(i * 1.4 + v), -640 + 96 * v), W.unit(P(0.1 * math.sin(i + v), 1, 0.05)), X, (92, 14, 92), W.BLUE if (i * 2 + v) % 7 == 0 else WOOD if (i + v) % 3 else FRAME, "it lived in a field at the back of the palace", 446, 1130) if np.linalg.norm(P(96 * i, -836, -640 + 96 * v)) < 1092 else None) for v in range(0, 5)]
    # there was a man with his board, and there was a queue all day
    b = P(-560, -820, -400); f = W.unit(P(0.8, 0, -0.5)); man(w, b, UP, f, FRAME, 1.5, ((1.5, 1.2), (1.4, 1.2)), 0.0, part="he stood there with his board and it looked at him"); hd(b + UP * 292, 48, f, W.BLUE, WOOD, "he stood there with his board and it looked at him"); q0 = b + UP * 190 + f * 130; [fill(w, q0 + np.cross(UP, f) * 48 * i + UP * 50 * j, W.unit(-f + UP * 0.4), UP, (45, 13, 47), W.BLUE if (i + j) % 2 else FRAME, "he stood there with his board and it looked at him", 446, 1130) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    for n in range(6): b = P(520 + 62 * n, -820 + 66 * n, -430 + 104 * n); f = W.unit(P(-0.7, 0, -0.7)); D_ = (FRAME, WOOD)[n % 2]; (man(w, b, UP, f, D_, 1.25, ((0.5, 0.7), (0.4, 0.6)), 0.1, part="there was a queue and it bit the man in front"), hd(b + UP * 243, 42, f, W.BLUE, (WOOD, FRAME)[n % 2], "there was a queue and it bit the man in front")) if np.linalg.norm(b) < 1130 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it did not have a horse's face it had its own", "and he got the ears right", "and he did how they go round the corner at the top of the leg", "and he did every stripe", "he stood there with his board and it looked at him")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "painting": eye([0, 40, -2050], [0, -20, 0], 86),
    "zebra": eye([-160, -260, -1700], [-90, -470, -300], 54),
    "side": eye([1150, 520, -1200], [0, 0, 0], 78),
}
PARTS = {"nucleus": "Druse", "membrane": "Climbers", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "GooseBarnacle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("FanWorm", "Mass", 4), ("Thunnus", "Space", 4), ("Harlequin", "Time", 4), ("Physalia", "Charge", 4), ("Amblyrhynchus", "Time", 4))]
HIVES = []
