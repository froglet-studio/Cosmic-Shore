"""It is a toilet and there are fish in the top of it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "youcouldhearitinthenextcounty"
SEED = 3545
NAME = "He Made One for the Queen and She Said That It Was Loud"
DESCRIPTION = "He was her godson, and he was cheeky. And she had sent him home for it. So he was at home, and he was bored, and he invented something. And it had got a seat, and it had got a big pan, and it had got a tank up on the wall. And you pulled a handle, and everything went away. And nobody had ever had one of those. Everybody had got a pot, and there was a window. And he did a drawing of it, so that anybody could make one, and he put some fish in the tank, and nobody knows if he meant it. And he wrote a book, and it was mostly jokes. And she sent him home again because of the book. But then she came to stay, and she had a go on it. And she was in there a while. And she liked it, and she said, I will have one of those. And they put it in at the palace, and they hung his book up next to it on a chain. And it went whoosh. And you could hear it in the hall, and you could hear it in the chapel. And everybody knew. And so she did not use it very much, and nobody else had one for two hundred years."
SUBJECT = "Sir John Harington's flushing water closet of 1596, the Ajax, described in A New Discourse of a Stale Subject with a drawing showing fish swimming in the cistern; installed for his godmother Elizabeth I at Richmond Palace."
ORIGIN = {
    "maker": "her godson, who had been sent home",
    "today": "it has been going since quarter to nine",
    "needs": "somebody to say something polite",
}
WATER, QUEEN, SEAT = W.TEAMS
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
    N = W.unit(P(0, 0.42, -1)); A = X; B = np.cross(N, A); c0 = P(0, -30, -60)   # and it had got a seat
    for v in range(4): R = 500 + 74 * v; k = round(math.tau * R / 82); [fill(w, c0 + (A * math.cos(a) * 1.0 + B * math.sin(a) * 1.0) * R + N * (46 - 24 * abs(v - 1.5)), N + (A * math.cos(a) + B * math.sin(a)) * 0.4 * (v - 1.5), -A * math.sin(a) + B * math.cos(a), (70, 34, 78), W.BLUE if (i * 3 + v) % 13 == 0 else QUEEN if v == 3 and i % 2 else SEAT, "it had got a seat", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)])]
    for r in range(6):                                                        # and it had got a big pan
        R = 560 - 26 * r - 5 * r * r; k = round(math.tau * R / 84); [fill(w, P(math.cos(a) * R, -170 - 88 * r, math.sin(a) * R * 0.9 + 30), P(math.cos(a), -0.12 * r, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (82, 22, 80), W.BLUE if (i * 5 + r * 2) % 11 == 0 else WATER if (i + r) % 5 == 0 else QUEEN, "it had got a big pan", 446, 1130) for i, a in enumerate([math.tau * (z + 0.5 * (r % 2)) / k for z in range(k)]) if np.linalg.norm(P(math.cos(a) * R, -170 - 88 * r, math.sin(a) * R * 0.9)) > 470]
    for i in range(-6, 7):                                                    # and there was a tank on the wall, and there were fish in it
        for m in range(5):
            p = P(i * 84, 640 + 76 * m, 80); edge = abs(i) == 6 or m in (0, 4)
            if np.linalg.norm(p) > 1110: continue
            fill(w, p, P(0, 0, -1), X, (70, 20 if edge else 11, 80), SEAT if edge else W.BLUE if (i + m) % 5 == 0 else WATER, "it had got a tank up on the wall", 446, 1130); fill(w, p + P(0, 0, 230), P(0, 0, 1), X, (70, 20, 80), SEAT if edge else WATER, "it had got a tank up on the wall", 446, 1130) if np.linalg.norm(p + P(0, 0, 230)) < 1120 else None
    for n, (x, y, g) in enumerate(((-300, 760, 1), (-40, 850, -1), (210, 750, 1), (380, 860, -1))): f = P(x, y, -40); ball(f, (88, 46, 34), SEAT, "he put some fish in it", 26, 12, lambda q, g=g: W.BLUE if abs(q[0] - 0.3 * g) < 0.14 or (q[0] * g > 0.7 and q[1] > 0) else SEAT); [fill(w, f + P(-g * 112, 26 * e, 0), P(0, 0, -1), P(-g, 0.7 * e, 0), (34, 13, 64), QUEEN, "he put some fish in it", 446, 1130) for e in (-1, 1)]
    tube(w, [P(430, 640, 120), P(560, 520, 110), P(640, 300, 90), P(650, 40, 90), P(610, -180, 90)], [44, 44, 44, 44, 40], WATER, "everything went away", 9, 52, lambda t, k: W.BLUE if int(t * 20) % 4 == 0 else WATER)
    rod(P(-560, 700, 0), P(-700, 700, -40), 30, SEAT, "you pulled a handle", 48); [ball(P(-700, 660 - 62 * j, -50), 25, W.BLUE if j % 2 else SEAT, "you pulled a handle", 22, 12) for j in range(8)]; ball(P(-700, 140, -50), (40, 70, 40), QUEEN, "you pulled a handle", 28, 13, lambda q: W.BLUE if abs(q[1]) < 0.15 else QUEEN)
    for s_ in range(5):                                                       # and it went whoosh
        for j in range(26): a = math.tau * (s_ / 5 + j * 0.045); R = 520 - 7.5 * j; y = -250 - 21 * j; p = P(math.cos(a) * R, y, math.sin(a) * R); (fill(w, p, P(math.cos(a) * 0.4, 1, math.sin(a) * 0.4), P(-math.sin(a), -0.2, math.cos(a)), (58, 18, 78), W.BLUE if j % 4 == 0 else WATER, "it went whoosh", 446, 1130) if np.linalg.norm(p) > 470 else None)
    q0 = P(-640, -820, -470)                                                  # and she liked it, and it was loud
    for h in range(6): R = 215 - 27 * h; k = round(math.tau * R / 62); [fill(w, q0 + P(math.cos(a) * R, 54 * h, math.sin(a) * R * 0.8), P(math.cos(a), 0.45, math.sin(a)), P(-math.cos(a) * 0.45, 1, -math.sin(a) * 0.45), (58, 15, 58), W.BLUE if i % 4 == 0 else SEAT if (i + h) % 5 == 0 else QUEEN, "everybody knew", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)]) if np.linalg.norm(q0 + P(math.cos(a) * R, 54 * h, math.sin(a) * R * 0.8)) < 1125]
    tube(w, [q0 + UP * 300, q0 + UP * 420], [78, 92], QUEEN, "everybody knew", 11, 44); [fill(w, q0 + P(math.cos(a) * 118, 470 + 14 * (z % 2), math.sin(a) * 118), P(0.4 * (-1) ** z, 1, 0), P(math.cos(a), 0, math.sin(a)), (36, 12, 92), W.BLUE, "everybody knew", 446, 1130) for z in range(20) for a in [math.tau * z / 20]]; hd(q0 + UP * 556, 84, P(0.35, 0.1, -1), QUEEN, SEAT, "everybody knew"); [tube(w, [q0 + P(80 * e, 420, -10), q0 + P(190 * e, 450, -40), q0 + P(110 * e, 556, -30)], [32, 30, 26], QUEEN, "she said that it was loud", 8, 36, lambda t, k: W.BLUE if t > 0.86 else QUEEN) for e in (-1, 1)]
    g0 = P(600, -800, -520); man(w, g0, UP, W.unit(P(-0.6, 0.1, -0.8)), WATER, 2.5, ((1.5, 1.9), (0.9, 2.6)), 0.3, hat=W.BLUE, part="he was cheeky"); bk = P(830, 80, -230); [fill(w, bk + P(60 * i, 74 * m, 24 * e), P(0.1 * i, 0, -1), UP, (58, 15, 70), W.BLUE if e < 0 and (m + i) % 2 else QUEEN, "they hung his book up on a chain", 446, 1130) for i in (-1, 0, 1) for m in (-1, 0, 1) for e in (-1, 1)]; [ball(bk + P(0, 140 + 50 * j, 0), 19, W.BLUE, "they hung his book up on a chain", 18, 12) for j in range(7)]
    for x in range(-12, 13): [fill(w, P(x * 92, -850, z * 92), UP, X, (87, 14, 87), W.BLUE if (x + z * 2) % 5 == 0 else SEAT if (x + z) % 2 else WATER, "it was mostly jokes", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 92, -850, z * 92)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he put some fish in it", "they hung his book up on a chain", "you pulled a handle", "she said that it was loud", "everybody knew", "he was cheeky", "it went whoosh", "it had got a seat")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "seat": eye([0, 160, -2050], [0, 40, 0], 78),
    "tank": eye([-300, 760, -1500], [-20, 340, 0], 70),
    "queen": eye([-760, 40, -1550], [-240, -100, -40], 70),
}
PARTS = {"nucleus": "Showers", "membrane": "Suits", "cytoplasm": ("Bubbles", "even"), "sky": "Cloister"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 2), ("Crab", "Mass", 3))]
HIVES = []
