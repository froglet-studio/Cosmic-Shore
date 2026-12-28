"""He is standing an egg on its end and they are all watching.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyallsaidtheycouldhavedonethatandhesaidyes"
SEED = 3734
NAME = "He Would Not Tell Them How He Was Going to Do It"
DESCRIPTION = "There was a cathedral, and it had a hole in the top, and it had been like that for a hundred years, and the rain came in. And it was too big for anybody to put a roof on, because there were not enough trees to hold it up while you did it. And somebody said, fill it up with earth, and put pennies in it, and then the children will take it away again. And there was a goldsmith, and he was small, and he was cross. And he said, I can do it, and I do not need any wood. And they said, how. And he said, I am not telling you. And they carried him out. And he came back, and he said, whoever can stand this egg on its end can build it. And they all had a go, and it rolled off the table. And he took it, and he banged it down, and he broke the bottom of it, and there it was. And they said, well, we could have done that. And he said, yes, and you could do the dome, if I told you how. And they gave it to him. And he did two of them, one inside the other, and he laid the bricks like a fish bone, and he had an ox going round and round to work the lift. And he had a kitchen put up there, so that nobody had to come down for their dinner. And it stood up. And it is still up. And nobody is quite sure how he did it."
SUBJECT = "Filippo Brunelleschi and the egg, the contest for the dome of Florence Cathedral in 1418."
ORIGIN = {
    "maker": "a goldsmith, and he was small, and he was cross",
    "today": "a hundred years with no lid on, and the egg",
    "needs": "somebody to stop asking him how",
}
BRICKS, RIBS, MASTERS = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # it was two of them, one inside the other, and he laid the bricks like a fish bone
    NV = 8
    def pt(v, h, R=820): return None
    for s in range(NV):
        v0 = math.tau * (s + 0.5) / NV - math.pi / 2; o = P(math.cos(v0), 0, math.sin(v0)); t = P(-math.sin(v0), 0, math.cos(v0)); K = 15; front = s == NV - 1 or s == 0
        def wall(m): z = math.radians(4 + 72 * m / K); return 720 * math.cos(z) ** 0.92, 10 + 830 * math.sin(z)
        for m in range(K):
            (r0, y0), (r1, y1) = wall(m), wall(m + 1); mid = o * (r0 + r1) / 2 * 0.924 + UP * (y0 + y1) / 2; u = W.unit(o * (r1 - r0) * 0.924 + UP * (y1 - y0)); nn = np.cross(t, u); nn = nn if nn @ mid > 0 else -nn; half = (r0 + r1) / 2 * math.tan(math.pi / NV) * 0.924; L = np.linalg.norm(o * (r1 - r0) * 0.924 + UP * (y1 - y0))
            if front and m > 4: continue
            k = max(1, round(2 * half / 66))
            for i in range(k):
                x = -half + 2 * half * (i + 0.5) / k; fill(w, mid + t * x, nn, W.unit(u + t * (0.75 if (i + m) % 2 else -0.75)), (24, 14, 54), W.BLUE if (i - m) % 6 == 0 else BRICKS, "he laid the bricks like a fish bone", 446, 1130)
        v1 = math.tau * s / NV - math.pi / 2; o1 = P(math.cos(v1), 0, math.sin(v1)); t1 = P(-math.sin(v1), 0, math.cos(v1))
        for m in range(K):
            if s == 0 and m > 4: continue
            (r0, y0), (r1, y1) = wall(m), wall(m + 1); A = o1 * (r0 + 26) + UP * y0; B = o1 * (r1 + 26) + UP * y1; u = W.unit(B - A); nn = np.cross(t1, u); fill(w, (A + B) / 2, nn, u, (50, 34, np.linalg.norm(B - A) * 0.93), RIBS, "he did two of them", 446, 1130)
    for r in range(2): [fill(w, P(math.cos(v), 0, math.sin(v)) * (760 + 50 * r) - UP * (24 + 30 * r), UP, P(-math.sin(v), 0, math.cos(v)), (46, 26, math.tau * 780 / 48 * 0.92), W.BLUE if n % 2 else RIBS, "a cathedral with a hole in the top", 446, 1130) for n in range(48) for v in [math.tau * n / 48]]
    for n in range(24): v = math.tau * n / 24; o = P(math.cos(v), 0, math.sin(v)); t = P(-math.sin(v), 0, math.cos(v)); [fill(w, o * 790 - UP * (100 + 62 * m), o, UP, (52, 18, 57), W.BLUE if m == 1 else RIBS if n % 2 else BRICKS, "a cathedral with a hole in the top", 446, 1130) for m in range(3) if o[2] > -0.55]
    # whoever can stand this egg on its end can build it
    c = P(0, -560, -590)
    disc(c, UP, 270, MASTERS, "they all said they could have done that", 52, 16, lambda t: W.BLUE if 0.5 < t < 0.7 else MASTERS); tube(w, [c - UP * 16, c - UP * 120, c - UP * 250], [44, 34, 96], MASTERS, "they all said they could have done that", 9, 46)
    e0 = c + UP * 128
    for i, q in enumerate(W.fibonacci(150)):
        R_ = P(94, 124, 94) if q[1] < 0 else P(94, 150, 94); y_ = max(-0.86, q[1]); fill(w, e0 + P(q[0] * R_[0], y_ * R_[1], q[2] * R_[2]), W.unit(q / R_), W.tangent_pair(W.unit(q / R_))[0], (37, 11, 37), W.BLUE if i % 5 else BRICKS, "he stood the egg on its end", 446, 1130)
    for n in range(9): v = math.tau * n / 9; fill(w, c + P(math.cos(v), 0, math.sin(v)) * 124 + UP * 22, W.unit(UP + 0.5 * P(math.cos(v), 0, math.sin(v))), P(math.cos(v), 0, math.sin(v)), (24, 9, 34), W.BLUE, "he stood the egg on its end", 446, 1130)
    # they all had a go, and he was small, and he was cross
    for n, (x, z, C_, k_) in enumerate(((-390, -620, RIBS, 1.95), (400, -600, MASTERS, 1.95), (-620, -430, BRICKS, 1.9), (640, -400, RIBS, 1.9))):
        b = P(x, -800, z); g = W.unit(P(-x, 0, -180 if n < 2 else -330)); man(w, b, UP, g, C_, k_, ((1.0, 1.4), (0.5, 0.6 + 0.8 * (n % 2))), 0.0, part="they all had a go"); h = b + UP * 196 * k_; hd(h, 62, g, W.BLUE, C_, "they all had a go"); tube(w, [h + UP * 44, h + UP * 74, h + UP * 116], [62, 74, 48], MASTERS if C_ is not MASTERS else BRICKS, "they all had a go", 10, 36)
        s_ = np.cross(UP, g); [fill(w, b + UP * (30 + 50 * m) + (g * math.cos(v) + s_ * math.sin(v)) * (108 - 9 * m), g * math.cos(v) + s_ * math.sin(v), UP, (72 - 5 * m, 11, 47), C_ if m else W.BLUE, "they all had a go", 446, 1130) for m in range(5) for v in np.linspace(0, math.tau, 8, endpoint=False)]
    b = c + P(150, 12, 40); g = W.unit(P(-0.8, 0, -0.6)); man(w, b, UP, g, RIBS, 1.05, ((1.5, 1.2), (0.6, 1.5)), 0.0, part="he was small and he was cross"); hd(b + UP * 206, 44, g, W.BLUE, BRICKS, "he was small and he was cross")
    # an ox went round and round to work the lift
    q = P(-560, -560, 420); disc(q, UP, 210, BRICKS, "an ox went round and round", 58, 14, lambda t: W.BLUE if t > 0.9 else BRICKS); tube(w, [q, q + UP * 420], [34, 26], MASTERS, "an ox went round and round", 8, 52, lambda t, k: W.BLUE if k % 3 == 0 else MASTERS); beast(w, q + P(130, 20, -130), UP, W.unit(P(0.7, 0, 0.7)), MASTERS, 1.15, neck=(70, 34), ears=30, nose=44, part="an ox went round and round", trim=W.BLUE); rod(q + UP * 400, P(-250, 760, 200), 14, W.BLUE, "an ox went round and round", 50)
    # there was a kitchen up there so that nobody had to come down for their dinner
    T_ = P(0, 880, 60); [fill(w, T_ + P(math.cos(v), 0, math.sin(v)) * 104 + UP * (28 + 56 * m), P(math.cos(v), 0, math.sin(v)), UP, (74, 14, 52), W.BLUE if m == 1 else MASTERS, "a kitchen up at the top", 446, 1130) for m in range(3) for v in np.linspace(0, math.tau, 8, endpoint=False)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he stood the egg on its end", "he laid the bricks like a fish bone", "he was small and he was cross", "they all had a go")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "egg": eye([-100, -250, -1550], [10, -430, -580], 50),
    "dome": eye([300, -200, -1700], [0, 420, 0], 66),
    "ox": eye([-1100, 100, 1100], [-420, -300, 330], 62),
}
PARTS = {"nucleus": "Belfry", "membrane": "Pendulums", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Mass", 4), ("Goose", "Time", 4), ("Weevil", "Charge", 5), ("Helix", "Space", 4), ("Meleagris", "Charge", 4))]
HIVES = []
