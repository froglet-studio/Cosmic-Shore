"""It is a watch and he is having another look at it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasstilltwentypastthree"
SEED = 3581
NAME = "He Had Gone Without One All His Life and Now Look at Him"
DESCRIPTION = "He had got a new watch. And somebody gave it to him because he had been helpful with some boats. And it was in a case, and it had got a lid, and it ticked. And he was in a coach, and he got it out, and he had a look, and he put it back. And he went past a church, and he got it out again to see if the church was right. And he counted, and he had looked at it a hundred times, and it was one afternoon. And he was thirty two. And he wrote it in his diary, and he said, I am still so childish. And he thought, how did I manage before. And he asked people what time it was so that they would ask him. And then it stopped, and he took it back, and the man wound it up. And he had it by the bed, and it was dark, and he could not see it, but he could hear it, and he lay there and he listened to it. And you had to wind it every night, and he told everybody that. And he decided that it was a trouble, really, and that he would leave it at home. And he left it at home. And he got to the end of the road, and he put his hand in his pocket. And he went back. And there was going to be a plague, and there was going to be a fire, and he did not know that yet. It was twenty past three."
SUBJECT = "Samuel Pepys's diary for 13 May 1665, unable to stop looking at his new watch in the coach all afternoon to see what o'clock it is one hundred times; the watch from Briggs, taken for repair to the watchmaker."
ORIGIN = {
    "maker": "somebody who was pleased with some boats",
    "today": "he is going to have a look in a minute",
    "needs": "a church with a clock on it",
}
MAN, WATCH, COACH = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    k = 44
    for i in range(k):                                                        # and it was in a case: the core is the middle of it
        a = math.tau * i / k; o = P(math.cos(a), math.sin(a), 0); t = P(-math.sin(a), math.cos(a), 0)
        for m, (R, z, n_) in enumerate(((800, -150, -0.8), (838, -80, -0.2), (842, 10, 0.3), (800, 90, 0.9))): fill(w, o * R + Z * z, o * (1 - abs(n_) * 0.6) + Z * n_, t, (82, 14, math.tau * R / k * 0.92), W.BLUE if i % 11 == 0 else WATCH, "it was in a case", 446, 1130)
        [fill(w, o * R + Z * -120, Z, t, (66, 13, math.tau * R / k * 0.92), W.BLUE if m == 1 or i % 2 else COACH, "it had got a face", 446, 1130) for m, R in enumerate((730, 640))]
    for h in range(12):
        a = math.pi / 2 - math.tau * h / 12; o = P(math.cos(a), math.sin(a), 0); t = P(-math.sin(a), math.cos(a), 0)
        for v in ((-0.5, 0.5) if h % 3 == 0 else (0,)): fill(w, o * 684 + t * 44 * v * 1.4 - Z * 160, Z, o, (34, 30, 132 if h % 3 == 0 else 84), MAN, "it had got a face", 446, 1130)
    for h, L, r in ((3 + 20 / 60, 560, 34), (4, 690, 22)):                    # it was twenty past three
        a = math.pi / 2 - math.tau * h / 12; o = P(math.cos(a), math.sin(a), 0); rod(-Z * (486 if L < 600 else 524) + o * 0, o * L - Z * (250 if L < 600 else 280), r, MAN, "it was still twenty past three", 58); fill(w, o * (L + 20) - Z * (245 if L < 600 else 275), Z, o, (74 if L < 600 else 50, 20, 70), W.BLUE, "it was still twenty past three", 446, 1130)
    disc(P(0, 0, -520), Z, 52, WATCH, "it was still twenty past three", 26, 22)
    tube(w, [P(0, 860, -30), P(0, 930, -30)], [60, 64], WATCH, "he had to wind it every night", 11, 38, lambda t, k: W.BLUE if k % 2 else WATCH); [fill(w, P(math.sin(q) * 92, 1000 + math.cos(q) * 74, -30), P(math.sin(q), math.cos(q), 0), P(math.cos(q), -math.sin(q), 0), (28, 28, 50), WATCH if z % 3 else W.BLUE, "he had to wind it every night", 446, 1130) for z in range(12) for q in [math.tau * z / 12] if np.linalg.norm(P(math.sin(q) * 92, 1000 + math.cos(q) * 74, -30)) < 1108]
    for m in range(17): u = m / 16; c = P(120 + 760 * u, 960 - 330 * u - 240 * math.sin(math.pi * u) * 0.4, -80 - 380 * u); (([fill(w, c + (UP if m % 2 else Z) * 26 * g, (Z if m % 2 else UP), P(1, -0.4, -0.4), (20, 20, 66), W.BLUE if m % 5 == 0 else WATCH, "he put it back in his pocket", 446, 1130) for g in (-1, 1)]) if np.linalg.norm(c) < 1080 else None)
    for r in range(8):                                                        # and it had got a lid
        for c_ in range(7):
            x = (c_ - 3) * 92; y = (r - 3.5) * 92; q = math.hypot(x, y)
            if q < 372: p = P(-850 - 0.36 * (x + 330) * 0.7, y * 1.0, -260 - 0.94 * (x + 330) * 0.92 + 200); b_ = 60 * (1 - (q / 372) ** 2); p = p + P(-b_ * 0.94, 0, b_ * 0.36); (fill(w, p, P(-0.94, 0.0008 * y, 0.36), UP, (86, 13, 86), W.BLUE if 210 < q < 290 else WATCH, "it had got a lid", 446, 1130) if 485 < np.linalg.norm(p) < 1108 else None)
    for i in range(-7, 8):                                                    # and he was in a coach
        for r in range(-3, 4): p = P(i * 92, -850 - 0.0001 * (i * 92) ** 2, -420 + r * 96); (fill(w, p, UP, X, (90, 24, 88), W.BLUE if (i + r) % 4 == 0 else COACH, "he was in a coach", 446, 1130) if np.linalg.norm(p) < 1108 else None)
    for x in (-330, 330): c = P(x, -800, -790 + 60); [fill(w, c + P(math.cos(q) * 132, math.sin(q) * 132, 0), P(math.cos(q), math.sin(q), 0), P(-math.sin(q), math.cos(q), 0), (30, 32, 58), W.BLUE if z % 4 == 0 else COACH, "he was in a coach", 446, 1130) for z in range(14) for q in [math.tau * z / 14] if np.linalg.norm(c + P(math.cos(q) * 132, math.sin(q) * 132, 0)) < 1108]; [rod(c + P(math.cos(q), math.sin(q), 0) * 20, c + P(math.cos(q), math.sin(q), 0) * 114, 15, WATCH, "he was in a coach", 42) for z in range(8) for q in [math.tau * z / 8] if np.linalg.norm(c + P(math.cos(q), math.sin(q), 0) * 120) < 1100]
    sp = P(-120, -740, -500); sit(w, sp, W.unit(P(0.3, 0.2, -0.9)), MAN, 2.3, ((1.2, 1.7), (1.0, 0.9)), "he had another look at it"); hh = sp + UP * 318 + P(6, 0, -20); hd(hh, 76, P(0.4, -0.1, -0.9), MAN, W.BLUE, "he had another look at it", 1.8); [ball(hh + P(74 * e, 30 - 46 * m, 10), 38, W.BLUE if m % 2 else COACH, "he had another look at it", 19, 12) for e in (-1, 1) for m in range(4)]
    ch = P(700, -640, -330)                                                   # and he went past a church
    for m in range(6): [fill(w, ch + P(80 * math.cos(q), 84 * m, 80 * math.sin(q)), P(math.cos(q), 0, math.sin(q)), UP, (118, 24, 80), W.BLUE if (m + z) % 3 == 0 else COACH, "he went past a church to see if it was right", 446, 1130) for z in range(4) for q in [math.pi / 4 + math.tau * z / 4]]
    [fill(w, ch + P((78 - 14 * m) * math.cos(q), 520 + 60 * m, (78 - 14 * m) * math.sin(q)), P(math.cos(q), 0.3, math.sin(q)), UP, (100 - 20 * m, 18, 60), WATCH if m % 2 else W.BLUE, "he went past a church to see if it was right", 446, 1130) for m in range(5) for z in range(4) for q in [math.pi / 4 + math.tau * z / 4] if np.linalg.norm(ch + UP * (540 + 60 * m)) < 1105]; disc(ch + P(-30, 390, -124), P(-0.2, 0, -1), 68, W.BLUE, "he went past a church to see if it was right", 26, 14, lambda t: MAN if t > 0.8 else W.BLUE); [fill(w, P(700 - 0 * i, -760, -330 + 100 * i) + P(100 * j, 0, 0), UP, X, (92, 24, 92), COACH, "he went past a church to see if it was right", 446, 1130) for i in (-1, 0, 1) for j in (-1, 0, 1) if np.linalg.norm(P(700 + 100 * j, -760, -330 + 100 * i)) < 1105]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was still twenty past three", "he had another look at it", "he went past a church to see if it was right", "it had got a face", "he had to wind it every night", "it was in a case", "it had got a lid", "he was in a coach")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "watch": eye([0, 100, -2050], [0, 0, 0], 80),
    "man": eye([-420, -360, -1560], [-60, -260, -40], 68),
    "church": eye([880, 60, -1400], [240, -60, -40], 72),
}
PARTS = {"nucleus": "Gears", "membrane": "Clockwork", "cytoplasm": ("Cog", "even"), "sky": "Clockface"}
FLORA = [
    {"species": "BleedingHeart", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "MorningGlory", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Vipera", "Time", 4), ("Tomopteris", "Mass", 4), ("Firefish", "Space", 4), ("Harlequin", "Charge", 4), ("Remora", "Space", 4))]
HIVES = []
