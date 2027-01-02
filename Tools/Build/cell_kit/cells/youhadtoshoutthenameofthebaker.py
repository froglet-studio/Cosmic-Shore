"""It is a pie tin, and there is not any pie in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "youhadtoshoutthenameofthebaker"
SEED = 3805
NAME = "They Had Eaten the Pie and It Was a Good Shape"
DESCRIPTION = "There was a baker, and he did pies, and he put them in a tin. And the tin had his name on the bottom. And there was a college next door, and they bought the pies, and they ate the pies, on the grass. And then there was a tin. And one of them threw it. He did not mean anything by it. And it went a long way, and it did not go like a stone goes, it sat on the air, and it went round a tree. And it hit somebody on the ear. So after that you had to shout. And you shouted the name of the baker. And it was the thing to do, and there were hundreds of them, going across, in the evening, and there was a dog. And the baker thought that they were all very fond of pies. And there was a man in California, and he was on the beach with his girl, and they were throwing the lid of a pop corn tin. And somebody came up and he said, I will give you a quarter for that. And it had cost him five cents. And he thought, hang on. And he made one out of plastic, and he made it look like a flying saucer, because everybody was seeing them that year. And he told people that there was an invisible wire, and that he was only selling the wire. And then he found out what they shouted. And the baker had shut by then. And when he was very old and he died they made him into some. They mixed him in. And his son gave them out to his friends. And there is one that has got stuck on a roof. And he would have liked that."
SUBJECT = "The Frisbie Pie Company tins thrown by Yale students, and Walter Morrison's flying disc of 1948, later the Frisbee."
ORIGIN = {
    "maker": "a baker, and the people who had eaten it",
    "today": "it has gone round the tree, look out",
    "needs": "the dog, it has got the good one",
}
TREES, STUDENTS, TIN = W.TEAMS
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
    # it had his name on the bottom, and the core is the pie
    ax = W.unit(P(0.12, 0.93, -0.36)); u_ = W.unit(np.cross(ax, Z)); v_ = np.cross(ax, u_); C0 = P(0, -90, 0)
    def ring(R, h, n_f, sz, col, part):
        k = max(8, round(math.tau * R / sz[2])); [fill(w, C0 + o * R + ax * h, n_f(o), t, (sz[0], sz[1], math.tau * R / k * 0.92), col(n), part, 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5) / k] for o, t in [(u_ * math.cos(a) + v_ * math.sin(a), v_ * math.cos(a) - u_ * math.sin(a))] if np.linalg.norm(C0 + o * R + ax * h) > 452]
    for m in range(5): ring(570 + 44 * m, -330 + 74 * m, lambda o: W.unit(o - ax * 0.55), (78, 8, 74), lambda n, m=m: W.BLUE if n % 2 and m in (1, 3) else STUDENTS if n % 4 == 0 else TIN, "it was a pie tin and there was not any pie in it")
    for m in range(2): ring(780 + 74 * m, 36 + 10 * m, lambda o: ax, (69, 9, 88), lambda n, m=m: W.BLUE if m == 1 and n % 3 == 0 else TIN, "it was a pie tin and there was not any pie in it")
    for r in range(4): ring(140 + 118 * r, -372, lambda o: -ax, (108, 8, 110), lambda n, r=r: W.BLUE if (n + r) % 4 == 0 else TIN, "it had his name on the bottom")
    # they had thrown a great many of them, and you had to shout the name of the baker
    def tin(c, n_, R, C_):
        n_ = W.unit(n_); disc(c, n_, R, C_, "somebody threw one and it sat on the air", 34, 10, lambda t: W.BLUE if 0.4 < t < 0.7 else C_); a1, a2 = W.tangent_pair(n_); k = round(math.tau * R / 38); [fill(w, c + (a1 * math.cos(v) + a2 * math.sin(v)) * (R + 24) + n_ * 12, W.unit(a1 * math.cos(v) + a2 * math.sin(v) + n_ * 0.7), -a1 * math.sin(v) + a2 * math.cos(v), (28, 10, math.tau * (R + 24) / k * 0.9), C_, "somebody threw one and it sat on the air", 446, 1130) for v in np.linspace(0, math.tau, k, endpoint=False)]
    for i, (x, y, z, R) in enumerate(((-560, 560, -340, 96), (-180, 720, -380, 84), (250, 700, -400, 92), (620, 520, -330, 80), (790, 180, -300, 92), (-800, 200, -260, 80), (430, 640, 380, 100), (-380, 700, 380, 100))): c = P(x, y, z); tin(c, P(0.35 * math.sin(2 * i), 1, -0.75), R, (TIN, STUDENTS, TIN, TREES)[i % 4]); [fill(w, c - P(1, 0.2 * math.cos(i), 0) * (R + 60 + 50 * j_) + UP * 22 * (k_ - 1), UP, X, (9, 9, 40), W.BLUE, "it went a long way and it did not go like a stone", 446, 1130) for j_ in range(3) for k_ in range(3) if np.linalg.norm(c - X * (R + 60 + 50 * j_)) < 1080]
    # there was a dog
    c = P(-60, -700, -680); f = W.unit(P(0.85, 0.5, -0.15)); s_ = W.unit(np.cross(UP, f)); u2 = np.cross(f, s_) ; u2 = u2 if u2[1] > 0 else -u2; tube(w, [c - f * 120, c, c + f * 110], [48, 54, 58], STUDENTS, "there was a dog", 11, 38, lambda t, k: W.BLUE if k % 4 == 0 else STUDENTS); h = c + f * 170 + u2 * 50; ball(h, 50, STUDENTS, "there was a dog", 22, 10); tube(w, [h + f * 40, h + f * 92 + u2 * 6], [28, 20], W.BLUE, "there was a dog", 8, 30); [fill(w, h - f * 6 + s_ * 44 * e - u2 * 10, s_ * e, W.unit(-u2 - f * 0.4), (32, 12, 62), STUDENTS, "there was a dog", 446, 1130) for e in (-1, 1)]; [tube(w, [c + f * 90 * p_ + s_ * 34 * e - u2 * 30, c + f * (90 * p_ + 60 * p_) + s_ * 38 * e - u2 * 80, c + f * (90 * p_ + 130 * p_) + s_ * 38 * e - u2 * 90], [22, 17, 13], STUDENTS, "there was a dog", 6, 34) for p_ in (-1, 1) for e in (-1, 1)]; tube(w, [c - f * 120 + u2 * 20, c - f * 180 + u2 * 70, c - f * 190 + u2 * 130], [14, 12, 7], STUDENTS, "there was a dog", 5, 30); tin(h + f * 150 + u2 * 20, W.unit(u2 + f * 0.2 - Z * 0.4), 62, TIN)
    # there was a college next door, and they ate them on the grass
    for n, (x, z, g_, ar, C_) in enumerate(((-560, -560, (0.8, 0, -0.5), ((1.3, 1.7), (0.4, 0.5)), STUDENTS), (560, -560, (-0.8, 0, -0.5), ((0.8, 2.8), (0.8, 2.7)), STUDENTS), (-760, -300, (0.6, 0, -0.7), ((0.8, 2.6), (0.6, 0.6)), TREES))):
        b = P(x, -860, z); g = W.unit(P(*g_)); (man(w, b, UP, g, C_, 1.65, ar, 0.9, part="they ate them on the grass and one of them threw it"), hd(b + UP * 323, 52, W.unit(g + UP * 0.4), W.BLUE, TREES if C_ is STUDENTS else STUDENTS, "they ate them on the grass and one of them threw it"), [fill(w, b + UP * (150 + 44 * m) + P(math.cos(v), 0, math.sin(v)) * 66, P(math.cos(v), 0, math.sin(v)), UP, (40, 9, 20), W.BLUE, "they ate them on the grass and one of them threw it", 446, 1130) for m in range(3) for v in np.linspace(0, math.tau, 8, endpoint=False)]) if np.linalg.norm(b) < 1160 else None
    for r in range(6): R = 340 + 122 * r; k = round(math.tau * R / 122); [fill(w, P(math.cos(a) * R, -880 + (190 if math.sin(a) > 0 else 0), math.sin(a) * R), W.unit(UP + 0.07 * P(math.sin(5 * n), 0, math.cos(3 * n))), P(-math.sin(a), 0, math.cos(a)), (116, 10, math.tau * R / k * 0.92), W.BLUE if (n * 2 + r) % 9 == 0 else STUDENTS if r == 2 else TREES, "they ate them on the grass and one of them threw it", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 880 - (190 if math.sin(a) > 0 else 0)) < 1108]
    for n in range(7): a = math.radians(10 + 26.6 * n); c = P(math.cos(a) * 850, -680, math.sin(a) * 850); tube(w, [c, c + UP * 170, c + UP * 280], [40, 30, 24], STUDENTS, "it went round a tree", 7, 50, lambda t, k: W.BLUE if k == 1 else STUDENTS); [ball(c + UP * 370 + P(math.cos(v) * 80, 50 * (i % 2), math.sin(v) * 80), 88, TREES, "it went round a tree", 50, 9, lambda q: W.BLUE if q[1] > 0.8 else TREES, lambda q: q[1] > -0.5) for i, v in enumerate(np.linspace(a, a + math.tau, 3, endpoint=False)) if np.linalg.norm(c + UP * 420) < 1000]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a dog", "they ate them on the grass and one of them threw it", "somebody threw one and it sat on the air", "it went round a tree")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "dog": eye([50, -350, -1700], [0, -650, -680], 44),
    "threw": eye([-450, -450, -1700], [-500, -650, -560], 44),
    "tin": eye([200, 1000, -1500], [0, -150, 0], 62),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Kites", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Squirrel", "Mass", 3), ("Goose", "Time", 4), ("Grasshopper", "Charge", 4), ("Rootvole", "Time", 3), ("Cockroach", "Time", 3))]
HIVES = []
