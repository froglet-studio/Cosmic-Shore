"""It is his shadow and it will not go back on.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadtriedwithsoap"
SEED = 3396
NAME = "She Asked Him Whether It Went Over or Under the Heel"
DESCRIPTION = "He had come in at the window to listen to the stories, and the dog had seen him. And she shut the window, quick. And he got out, but his shadow did not. And it came off, just like that. And the dog had it in her mouth. And their mum had a look at it, and it was only an ordinary one, and she thought about hanging it out of the window, but it looked like washing. So she rolled it up and she put it in a drawer. And he came back for it. And he got everything out of all the drawers and he threw it on the floor, and there it was. And he thought that it would just join up, like two drops of water. And it did not. And he got some soap out of the bathroom and he tried to stick it on with that. And he sat down on the floor and he cried. And the girl woke up, and she said, boy, why are you crying. And she saw it on the floor and it was all dirty. And she said, it has got to be sewn on. And he did not know what that was. And she got her needle, and she said, I expect it will hurt a bit. And he said, I will not cry. And he put his teeth together. And she did it, and it was a bit creased. And she had thought about ironing it. And it stood up when he stood up. And he jumped all round the room and it did everything that he did. And he said, how clever I am. And she said, and I did not do anything, I suppose. And he said, you did a little."
SUBJECT = "Peter Pan by J. M. Barrie: Wendy sews Peter's shadow back on in the Darling nursery, soap, Nana the dog, the chest of drawers, the open window."
ORIGIN = {
    "maker": "the window, when it came down",
    "today": "it has got a crease in it",
    "needs": "a thimble",
}
SHADOW, ROOM, BOY = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    import math as M
    def inside(x, y):                                                         # it stood up when he stood up
        hx, hy = x - 0, y - 770
        if (hx / 178) ** 2 + (hy / 190) ** 2 < 1: return True                    # head
        if -290 < x < 120 and 860 + 0.34 * (x + 290) * 0.6 < y < 1040 - abs(x + 90) * 0.45 and y < 1010: return True   # his hat
        if y < 660 and y > -470 and abs(x) < 610 - 0.00042 * (y - 90) ** 2: return True
        for g in (-1, 1):
            a, b, c = np.array([g * 520, 430]), np.array([g * 900, 330 + 60 * g]), np.array([g * 830, -40 + 520 * (g > 0)])
            for p0, p1, r0 in ((a, b, 96), (b, c, 78)):
                d = p1 - p0; t = min(1, max(0, ((np.array([x, y]) - p0) @ d) / (d @ d)))
                if np.linalg.norm(np.array([x, y]) - p0 - d * t) < r0: return True
        return False
    st = 74
    for r in range(-7, 15):
        for q in range(-15, 16):
            x, y = (q + 0.5 * (r % 2)) * st, r * st; z = 40 - 0.00016 * x * x + 44 * M.sin(y * 0.010 + x * 0.004); p = P(x, y, z)
            if not inside(x, y) or np.linalg.norm(P(x, y, 0)) < 474 or np.linalg.norm(p) > 1115: continue
            edge = not (inside(x + st, y) and inside(x - st, y) and inside(x, y + st) and inside(x, y - st)); fill(w, p, P(0.0003 * x, -0.4 * M.cos(y * 0.010 + x * 0.004), -1), UP, (st * 0.96, 18, st * 0.96), W.BLUE if edge and (q + r) % 2 else SHADOW, "it stood up when he stood up", 446, 1130)
    for i in range(34): a = M.tau * i / 34; e = P(M.cos(a), M.sin(a), 0); fill(w, e * 446 + Z * 10, e, Z, (76, 22, 80), SHADOW if i % 3 else W.BLUE, "it stood up when he stood up", 446, 1130)
    for g in (-1, 1):                                                         # and it was a bit creased
        for h in range(15):
            t = h / 14; c = P(g * (270 - 150 * t + 60 * M.sin(t * 5)), -500 - 390 * min(1, t * 1.5) , 30 - 330 * max(0, t - 0.5) * 2 - 60 * t); n = W.unit(P(0, 0.2 + 1.2 * t, -1)); [fill(w, c + X * (z * 58), n, W.unit(P(-g * 0.3, -1 + t * 0.7, -t)), (56, 16, 50), W.BLUE if h % 5 == 4 else SHADOW, "and it was a bit creased", 446, 1130) for z in ((-1.5, -0.5, 0.5, 1.5) if h < 7 else (-1, 0, 1)) if 430 < np.linalg.norm(c + X * z * 58) < 1100]
    by = P(0, -900, -470)                                                     # he said i will not cry
    for g in (-1, 1): tube(w, [by + P(g * 52, 130, 30), by + P(g * 74, 66, 10), by + P(g * 84, 8, 0)], [32, 25, 22], BOY, "he said i will not cry", 8, 34, lambda t, k: ROOM if t > 0.8 else BOY); ball(by + P(g * 90, -6, -30), (30, 22, 50), ROOM, "he said i will not cry", 22, 12)
    tube(w, [by + UP * 120, by + UP * 200, by + UP * 280], [66, 56, 48], BOY, "he said i will not cry", 11, 38, lambda t, k: W.BLUE if k == 1 else BOY); [fill(w, by + P(M.cos(q) * 78, 104 - 16 * (z % 2), M.sin(q) * 78), P(M.cos(q), 0.5, M.sin(q)), P(M.cos(q) * 0.5, -1, M.sin(q) * 0.5), (34, 13, 56), BOY if z % 3 else W.BLUE, "he said i will not cry", 446, 1130) for z, q in enumerate([M.tau * v / 13 for v in range(13)])]
    ball(by + UP * 346, 60, ROOM, "he said i will not cry", 27, 13, lambda q: BOY if q[1] > 0.45 or q[2] > 0.3 else W.BLUE if abs(q[1] - 0.05) < 0.16 and 0.2 < abs(q[0]) < 0.6 else ROOM); [fill(w, by + P(-60 + 40 * m, 408 + 14 * m - 5 * m * m, -10), P(0, 0.5, -1), X, (42, 30, 50), BOY, "he said i will not cry", 446, 1130) for m in range(4)]; tube(w, [by + P(60, 420, 20), by + P(110, 470, 40), by + P(180, 500, 60)], [10, 13, 7], SHADOW, "he said i will not cry", 6, 34)
    for g in (-1, 1): tube(w, [by + P(g * 54, 266, 0), by + P(g * 124, 210, -30), by + P(g * 70, 160, -60)], [20, 16, 14], BOY, "he said i will not cry", 7, 32)
    gl = P(330, -900, -560); f = W.unit(P(-1, 0, 0.1)); tube(w, [gl, gl + UP * 80, gl + UP * 180, gl + UP * 260], [120, 92, 54, 44], ROOM, "it has got to be sewn on", 14, 42, lambda t, k: W.BLUE if k in (0, 3) else ROOM); hd = gl + UP * 326 + f * 14; ball(hd, 56, BOY, "it has got to be sewn on", 25, 13, lambda q: ROOM if q @ f < 0.1 or q[1] > 0.6 else BOY); [ball(hd - f * 50 + P(0, -30 - 34 * m, 0), 24 - 4 * m, ROOM, "it has got to be sewn on", 18, 11) for m in range(3)]
    for g in (-1, 1): tube(w, [gl + P(0, 236, g * 46), gl + P(-80, 200, g * 60), gl + P(-160, 170 + 40 * g, g * 30)], [19, 16, 13], ROOM, "it has got to be sewn on", 7, 32, lambda t, k: BOY if t > 0.8 else ROOM)
    nd = P(150, -690, -590); d = W.unit(P(-0.78, -0.62, 0.1)); rod(nd - d * 40, nd + d * 230, 17, W.BLUE, "she got her needle", 46); fill(w, nd + d * 262, Z, d, (9, 9, 40), W.BLUE, "she got her needle", 446, 1130)
    th = [nd - d * 40, P(330, -480, -620), P(640, -300, -560), P(850, 60, -420), P(800, 480, -330), P(560, 800, -300)]; [rod(p, q, 22, BOY, "over or under the heel", 42, 3) for p, q in zip([M_ for t in range(24) for M_ in [sum(c * math.comb(5, j) * (t / 24) ** j * (1 - t / 24) ** (5 - j) for j, c in enumerate(th))]], [M_ for t in range(1, 25) for M_ in [sum(c * math.comb(5, j) * (t / 24) ** j * (1 - t / 24) ** (5 - j) for j, c in enumerate(th))]])]
    for g in (-1, 1): [fill(w, P(g * 86 + 40 * M.cos(q), -912, -500 + 50 * M.sin(q)), UP, P(M.cos(q), 0, M.sin(q)), (13, 24, 50), W.BLUE, "over or under the heel", 446, 1130) for q in [M.tau * v / 9 for v in range(9)]]
    for d0 in range(4):                                                       # he got everything out of all the drawers
        c = P(-800, -760 + 170 * d0, 60 + 0 * d0); pull = (250, 60, 330, 0)[d0]; fz = -170 - pull; [fill(w, P(c[0] + x * 62, c[1] + y * 66, c[2] + fz), -Z, X, (63, 24, 59), W.BLUE if (abs(x) == 2 and y == 0) else ROOM, "all the drawers", 446, 1130) for x in range(-2, 3) for y in (-1, 0, 1) if np.linalg.norm(P(c[0] + x * 62, c[1] + y * 66, c[2] + fz)) < 1100]
        [fill(w, P(c[0] + g * 158, c[1], c[2] + fz + 50 + 70 * z), X, Z, (170 if pull == 0 else 120, 16, 66), ROOM, "all the drawers", 446, 1130) for g in (-1, 1) for z in range(1 + int(pull // 70)) if np.linalg.norm(P(c[0] + g * 158, c[1], c[2] + fz + 50 + 70 * z)) < 1090]
        if pull > 100: [fill(w, P(c[0] + 60 * M.sin(z * 2.4), c[1] + 84 + 14 * M.sin(z), c[2] + fz + 70 + 32 * z), UP + P(M.sin(z * 3), 0, M.cos(z * 2)) * 0.7, X, (70, 16, 56), W.BLUE if z % 3 == 0 else BOY, "all the drawers", 446, 1130) for z in range(int(pull // 44)) if np.linalg.norm(P(c[0], c[1] + 84, c[2] + fz + 70 + 32 * z)) < 1090]
    for g in (-1, 1): fill(w, P(-800, -760 + 170 * 1.5, -170) * 0 + P(-745 + 0 * g, -420, 430 * 1) , Z, UP, (80, 20, 80), ROOM, "all the drawers", 446, 1130)
    wn = P(740, -260, 330)                                                    # he had come in at the window
    [fill(w, wn + P(x * 74, y * 74, -0.35 * x * 74), W.unit(P(-0.35, 0, -1)), UP, (71, 26, 71) if abs(x) == 3 or abs(y) == 4 or y == 0 or x == 0 else (0.1, 0.1, 0.1), W.BLUE if (x + y) % 4 == 0 else ROOM, "he had come in at the window", 446, 1130) for x in range(-3, 4) for y in range(-4, 5) if (abs(x) == 3 or abs(y) == 4 or y == 0 or x == 0) and np.linalg.norm(wn + P(x * 74, y * 74, -0.35 * x * 74)) < 1100]
    for x in range(-11, 12): [fill(w, P(x * 84, -940, z * 168 + 84 * (x % 2)), UP, Z, (79, 18, 163), W.BLUE if (x * 2 + z) % 5 == 0 else ROOM if x % 3 else BOY, "she saw it on the floor", 446, 1130) for z in range(-6, 7) if np.linalg.norm(P(x * 84, -940, z * 168 + 84 * (x % 2))) < 1085]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she got her needle", "over or under the heel", "he said i will not cry", "it has got to be sewn on", "all the drawers", "he had come in at the window", "and it was a bit creased")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "sewing": eye([120, -640, -1600], [100, -740, 0], 58),
    "above": eye([-760, 700, -1200], [0, 40, 0], 84),
    "side": eye([1100, 60, -1000], [0, 0, 0], 88),
}
PARTS = {"nucleus": "Reels", "membrane": "Closeshave", "cytoplasm": ("Button", "streams"), "sky": "Bedroom"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Drongo", "Charge", 4), ("Microraptor", "Space", 4), ("SugarGlider", "Space", 3), ("Merops", "Time", 4), ("Tapejara", "Mass", 2))]
HIVES = []
