"""It is a room and it is lined with corks.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewasabitaboutabiscuitandthenitwentonabit"
SEED = 3594
NAME = "He Went to Bed for Fifteen Years and He Wrote It All Down"
DESCRIPTION = "The people upstairs were having something done. And there were trams, and there was a tree and he was allergic to it. And so he had some men in, and they did the walls, and they did the ceiling, and it was all cork. And it was like being in a bottle. And they had the shutters shut and they had the curtains shut, and he had got all his jumpers on, and he had got a hot water bottle, and there was a fur coat on top. And he slept in the day, and he got up at night, or he did not get up, he sat up. And he had very big eyes, and he had a moustache, and he had coffee with milk, and there was a croissant. And he wrote it on his knees. And it was about when he was little, and his mum had not come up to say good night. And there was a cake, and it was shaped like a shell, and he dipped it in his tea. And it all came back. And it was a very long book, and one of the sentences goes on for two pages. And they sent it to him to check, and he put some more in. And there was not any room, and so he stuck a bit on the side, and he stuck a bit on that, and you could pull it out and it went all the way across the bed. And she glued them in for him. And there were some musicians, and it was one in the morning, and he sent a taxi, and they came and they played it in the bedroom. And he said, can you do it again. And one night he said to her, something has happened. And she said, what. And he said, I have put, the end."
SUBJECT = "Marcel Proust in the cork-lined bedroom at 102 Boulevard Haussmann, Paris, from 1910, writing In Search of Lost Time; the madeleine, Celeste Albaret pasting in the paperoles, and the Poulet Quartet called out to play at night."
ORIGIN = {
    "maker": "a cake shaped like a shell",
    "today": "he has thought of another bit",
    "needs": "the people upstairs to finish",
}
CORK, BED, PAGE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for i in range(-8, 9):                                                    # and they did the walls and they did the ceiling and it was all cork
        for j in range(-6, 8):
            x = i * 100; y = j * 100 + 10
            for (p, n, t) in ((P(x, y, 560), Z, X),): (fill(w, p, n, t, (92, 13, 92), W.BLUE if (i * 3 + j * 5) % 11 == 0 else PAGE if (i * 3 + j * 5) % 11 == 4 else CORK, "it was all cork", 446, 1130) if 500 < np.linalg.norm(p) < 1106 else None)
    for e in (-1, 1):
        for k_ in range(-7, 6):
            for j in range(-6, 7): p = P(e * 800, j * 100 + 10, k_ * 100); (fill(w, p, X, UP, (92, 13, 92), W.BLUE if (k_ * 3 + j * 5) % 11 == 0 else PAGE if (k_ * 3 + j * 5) % 11 == 4 else CORK, "it was all cork", 446, 1130) if np.linalg.norm(p) < 1106 and not (e < 0 and -3 < k_ < 2 and -2 < j < 5) else None)
    for i in range(-7, 8):
        for k_ in range(-6, 6): p = P(i * 100, 690, k_ * 100); (fill(w, p, UP, X, (92, 13, 92), W.BLUE if (i * 3 + k_ * 5) % 11 == 0 else CORK, "it was all cork", 446, 1130) if np.linalg.norm(p) < 1106 else None)
    for i in range(9): [fill(w, P(-790 + 24 * math.cos(i * 1.9), 420 - 96 * m, -230 + 50 * i), P(1, 0, 0.6 * math.sin(i * 1.9)), UP, (46, 15, 90), W.BLUE if i % 4 == 0 else BED, "they had the curtains shut", 446, 1130) for m in range(7) if np.linalg.norm(P(-790, 420 - 96 * m, -230 + 50 * i)) < 1104]
    for e in (-1, 1):                                                         # and he had very big eyes and he had a moustache: the core is his face
        tube(w, [P(30 * e, -110, -440), P(130 * e, -100, -450), P(240 * e, -120, -430), P(320 * e, -70, -390)], [40, 48, 34, 10], BED, "he had a moustache", 9, 40, lambda t, k: W.BLUE if k % 4 == 0 else BED)
        [fill(w, P(e * (40 + 48 * m), 470 - 14 * m * m, -300 + 10 * m), P(0.1 * e, 0.6, -1), P(e, -0.2 * m, 0), (70, 26, 52), BED, "he had a moustache", 446, 1130) for m in range(6) if np.linalg.norm(P(e * (40 + 48 * m), 470 - 14 * m * m, -300 + 10 * m)) > 488]
        ball(P(e * 520, -330, 90), (210, 150, 90), W.BLUE, "he did not get up he sat up", 60, 16, lambda q, e=e: PAGE if abs(q[1]) > 0.8 or abs(q[0] * e) > 0.86 else W.BLUE)
        [fill(w, P(e * 640, -520 + 110 * m, 190), P(0, 0, -1), UP, (96, 60, 104), W.BLUE if m == 6 else CORK, "he did not get up he sat up", 446, 1130) for m in range(7) if np.linalg.norm(P(640, -520 + 110 * m, 190)) < 1100] if False else None
    for r in range(11):                                                       # the bed, and there was a fur coat on top
        for i in range(-7, 8):
            z = 40 - 82 * r; x = i * 88; kn = 150 * math.exp(-((r - 5.4) / 2.2) ** 2) * math.exp(-(x / 330) ** 2); y = -560 + kn - 0.00026 * x * x - 0.0 * r; p = P(x, y, z); (fill(w, p, P(0.0005 * x, 1, -0.25 * (r - 5.4) * 0.3), X, (80, 24, 84), W.BLUE if (i + r) % 5 == 0 else PAGE if r in (0, 1) else BED, "he had a fur coat on top", 446, 1130) if 485 < np.linalg.norm(p) < 1106 else None)
    for e in (-1, 1): [fill(w, P(e * 700, -660 - 0 * m, 60 - 92 * m), P(e, 0, 0), Z, (150, 24, 88), CORK if m % 3 else W.BLUE, "he had a fur coat on top", 446, 1130) for m in range(9) if np.linalg.norm(P(700, -660, 60 - 92 * m)) < 1106]
    def ribbon(u): a = 2.2 + 7.2 * u; R = 640 + 120 * math.sin(u * 9); return P(math.cos(a) * R * 1.02 * (1 if u < 0.9 else 1), -400 + 900 * u + 40 * math.sin(u * 14), -math.sin(a) * R * 0.80)
    pv = ribbon(0)                                                            # and he stuck a bit on the side, and he stuck a bit on that
    for m in range(1, 76):
        q = ribbon(m / 75); t = W.unit(q - pv); c = (q + pv) / 2; o = W.unit(P(c[0], 0.0, c[2])); s_ = np.cross(t, o); L = np.linalg.norm(q - pv)
        for v in (-1, 0, 1): p = c + s_ * 40 * v; (fill(w, p, o, t, (38, 11, L * 0.94), PAGE if v or m % 2 else W.BLUE, "you could pull it out and it went all the way across", 446, 1130) if 485 < np.linalg.norm(p) < 1100 else None)
        pv = q
    ty = P(310, -500, -560); [fill(w, ty + P(60 * i, 0, 60 * j), UP, X, (56, 16, 56), W.BLUE if abs(i) + abs(j) > 1 else CORK, "there was a cake and it was shaped like a shell", 446, 1130) for i in (-1, 0, 1) for j in (-1, 0, 1)]; [fill(w, ty + P(math.sin(q) * 52, 36 + 8 * (z % 2), -30 + math.cos(q) * 52), P(math.sin(q) * 0.3, 1, math.cos(q) * 0.3), P(math.sin(q), 0, math.cos(q)), (24, 26, 92), CORK if z % 2 else W.BLUE, "there was a cake and it was shaped like a shell", 446, 1130) for z in range(-3, 4) for q in [z * 0.38]]; tube(w, [ty + P(-60, 16, 46), ty + P(-60, 60, 46)], [30, 42], PAGE, "there was a cake and it was shaped like a shell", 8, 24)
    cl = P(-540, -760, -480); man(w, cl, UP, W.unit(P(0.7, 0.2, -0.6)), PAGE, 2.2, ((1.4, 1.5), (1.3, 1.3)), 0.1, part="she glued them in for him"); hd(cl + UP * 420, 66, P(0.6, 0.1, -0.7), W.BLUE, BED, "she glued them in for him", 1.3)
    for n in range(2): c = P(560 + 150 * n, -780 + 30 * n, -540 + 180 * n); man(w, c, UP, W.unit(P(-0.6, 0.1, -0.7)), (BED, CORK)[n], 1.9, ((1.2, 1.7), (1.2, 1.2)), 0.1, part="there were some musicians and it was one in the morning"); hd(c + UP * 366, 58, P(-0.6, 0.1, -0.7), W.BLUE, (BED, CORK)[n], "there were some musicians and it was one in the morning"); ball(c + P(-60, 260, -110), (30, 48, 18), PAGE, "there were some musicians and it was one in the morning", 18, 11); rod(c + P(-120, 200, -140), c + P(20, 330, -140), 11, W.BLUE, "there were some musicians and it was one in the morning", 36)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a cake and it was shaped like a shell", "she glued them in for him", "there were some musicians and it was one in the morning", "he had a moustache", "you could pull it out and it went all the way across", "they had the curtains shut")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "room": eye([0, 100, -2050], [0, -20, 0], 82),
    "cake": eye([420, -140, -1560], [120, -220, -60], 66),
    "pages": eye([-560, 360, -1450], [-100, 0, 0], 74),
}
PARTS = {"nucleus": "Gramophones", "membrane": "Script", "cytoplasm": ("Quill", "even"), "sky": "Bedroom"}
FLORA = [
    {"species": "BleedingHeart", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Cabbage", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefish", "Mass", 4), ("Comet", "Time", 4), ("Whale", "Space", 2), ("Wisp", "Charge", 4), ("VampireSquid", "Time", 4))]
HIVES = []
