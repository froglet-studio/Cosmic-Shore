"""It is a palace made of glass, and there are some birds in it that did not pay.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sheaskedanolddukeandhesaidtwowords"
SEED = 3790
NAME = "They Had Got In Before the Roof Was On and They Liked It"
DESCRIPTION = "It was made of glass, and it was as big as a railway station, and it was round some trees that were there already. And there was going to be an exhibition, with everything in the world in it. And there was a carpet from Persia and there was a diamond, and there was a steam hammer that could crack an egg. And the queen was coming. And there were some sparrows. They had been living in the trees, and nobody had asked them, and now they had got a roof. And they thought that it was very good. And they sat up on the iron, and they did what sparrows do, and it was all over the carpets. And you could not shoot them, because it was glass. And they tried a net, and they tried some lime on the twigs, and a man went up a ladder with a tin tray, banging it. And the queen did not know who to ask. So she asked the old duke, because he had beaten Napoleon. And he came in, and he looked up for quite a long time. And he had a very big nose. And he said, try sparrow hawks, ma'am. And that was all. And he put his hat on. And there is a story that they only sent for the hawk, and it was in a box, and it had not got its hood off, and all the sparrows had a meeting. And they went out by the door, in a line. And six million people came. And there was one who had stayed. It was behind the big organ. And it saw the whole thing."
SUBJECT = "The Great Exhibition of 1851 in Hyde Park, its sparrows, and the Duke of Wellington's advice to Queen Victoria to try sparrowhawks."
ORIGIN = {
    "maker": "some sparrows, they were there first",
    "today": "they are having a meeting about the hawk",
    "needs": "a longer ladder",
}
PALACE, PEOPLE, SPARROWS = W.TEAMS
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
    # it was made of glass, and it was round some trees that were there already
    for s_ in range(9):
        z = -420 + 128 * s_
        for i in range(19):
            v = math.radians(-12 + 204 * i / 18); q = P(math.cos(v) * 830, 60 + math.sin(v) * 780, z); (fill(w, q, P(-math.cos(v), -math.sin(v), 0), P(-math.sin(v), math.cos(v), 0), (38, 20, 140), W.BLUE if i % 6 == 0 else PALACE, "it was made of glass", 446, 1130) if np.linalg.norm(q) < 1085 else None)
            if s_ < 8 and i % 2 == 0: q2 = P(math.cos(v) * 850, 60 + math.sin(v) * 800, z + 64); (fill(w, q2, P(-math.cos(v), -math.sin(v), 0), Z, (28, 13, 84), W.BLUE if (i + s_) % 3 == 0 else PALACE, "it was made of glass", 446, 1130) if np.linalg.norm(q2) < 1085 else None)
    for i in range(9): v = math.radians(20 * i + 10); [fill(w, P(math.cos(v) * r, 60 + math.sin(v) * r * 0.95, -460), -Z, P(math.cos(v), math.sin(v), 0), (24, 16, 84), PALACE if j_ % 2 else W.BLUE, "it was made of glass", 446, 1130) for j_, r in enumerate((560, 660, 760))]
    for r_ in (510, 660): [fill(w, P(math.cos(v) * r_, 60 + math.sin(v) * r_ * 0.95, -474), -Z, P(-math.sin(v), math.cos(v), 0), (22, 16, math.pi * r_ / 20 * 0.9), PALACE, "it was made of glass", 446, 1130) for v in np.linspace(0.08, math.pi - 0.08, 20)]
    for x in (-620, 620):
        c = P(x, -560, 80); tube(w, [c - UP * 60, c + UP * 200, c + UP * 340], [44, 32, 24], PEOPLE, "the trees were there already", 8, 50); [ball(c + UP * 420 + P(math.cos(v) * 90, 60 * (i % 2), math.sin(v) * 90), 92, PALACE, "the trees were there already", 48, 10, lambda q: W.BLUE if q[1] > 0.75 else PALACE, lambda q: q[1] > -0.5) for i, v in enumerate(np.linspace(0, math.tau, 4, endpoint=False))]
    # and there were some sparrows, and they were up on the iron
    def bird(c, f, k_, C_, C2, part, fly=False):
        f = W.unit(f); s_ = np.cross(UP, f); ball(c, P(38, 34, 34) * k_, C_, part, 24 * k_, 9, lambda q: C2 if q[1] < -0.35 else C_); h = c + f * 32 * k_ + UP * 38 * k_; ball(h, 23 * k_, C_, part, 17 * k_, 8); fill(w, h + f * 30 * k_, UP, f, (12 * k_, 11, 24 * k_), W.BLUE, part, 446, 1130); [fill(w, c - f * (46 + 34 * i) * k_ + UP * 8 * k_ * i, UP, f, (26 * k_, 9, 32 * k_), C_, part, 446, 1130) for i in range(2)]
        [fill(w, c + s_ * e * (62 + 42 * i) * k_ + UP * (18 + 16 * i) * k_ - f * 8 * i, W.unit(UP - s_ * e * 0.4), s_ * e, (48 * k_ - 9 * i, 9, 39 * k_), C_ if i % 2 == 0 else W.BLUE, part, 446, 1130) for e in (-1, 1) for i in range(2)] if fly else [fill(w, c + s_ * e * 38 * k_, s_ * e, f, (30 * k_, 10, 54 * k_), W.BLUE, part, 446, 1130) for e in (-1, 1)]
    for i in range(15): x = -490 + 70 * i; bird(P(x, 560 + 60 * math.cos(x / 330), -520 - 10 * (i % 2)) , P(0.3 * math.sin(3 * i), 0, -1), 1.05, SPARROWS, W.BLUE, "there were some sparrows and they thought that it was very good")
    for i in range(26): a = i * 2.39996; R = 560 + 170 * ((i * 0.7549) % 1); q = P(math.cos(a) * R, -260 + 740 * ((i * 0.5698) % 1), math.sin(a) * R); (bird(q, P(-math.sin(a), 0.1, math.cos(a)), 1.25, SPARROWS, W.BLUE, "and they went out by the door in a line", True) if 540 < np.linalg.norm(q) < 1000 else None)
    # the queen was coming, and she asked the old duke, because he had beaten Napoleon
    b = P(-230, -830, -650); g = W.unit(P(0.6, 0, -0.6)); [[fill(w, b + UP * (26 + 46 * m) + P(math.cos(v), 0, math.sin(v)) * R, W.unit(P(math.cos(v), 0.45, math.sin(v))), UP, (math.tau * R / 13 * 0.88, 11, 43), W.BLUE if m == 0 or i % 4 == 0 else PEOPLE, "the queen did not know who to ask", 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 13, endpoint=False))] for m, R in enumerate((150, 132, 108, 78, 48))]; tube(w, [b + UP * 250, b + UP * 320], [38, 52], PEOPLE, "the queen did not know who to ask", 9, 38); h = b + UP * 374; hd(h, 46, g, W.BLUE, SPARROWS, "the queen did not know who to ask", True); [fill(w, h + UP * 50 + P(math.cos(v), 0, math.sin(v)) * 34, P(math.cos(v), 0, math.sin(v)), UP, (20, 11, 30), SPARROWS if i % 2 else W.BLUE, "the queen did not know who to ask", 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 8, endpoint=False))]
    b = P(150, -830, -660); g = W.unit(P(-0.6, 0, -0.5)); s_ = np.cross(UP, g); man(w, b, UP, g, PEOPLE, 1.75, ((0.3, 0.5), (1.0, 1.7)), 0.3, part="he had a very big nose and he said two words"); h = b + UP * 343; hd(h, 57, W.unit(g + UP * 0.3), W.BLUE, W.BLUE, "he had a very big nose and he said two words"); tube(w, [h + g * 52 + UP * 24, h + g * 104 - UP * 4, h + g * 92 - UP * 30], [13, 21, 13], W.BLUE, "he had a very big nose and he said two words", 6, 28); tube(w, [h + UP * 44, h + UP * 56, h + UP * 150], [84, 50, 54], PALACE, "he had a very big nose and he said two words", 10, 36, lambda t, k: W.BLUE if 0.25 < t < 0.45 else PALACE)
    # it was in a box, and it had not got its hood off
    c = P(500, -700, -600); [fill(w, c + d_ * 104 + e_ * 66 * j_ + UP * 0, d_, UP, (20, 18, 230), W.BLUE if j_ == 0 else PEOPLE, "the hawk was in a box and it had not got its hood off", 446, 1130) for d_, e_ in ((X, Z), (-X, Z), (Z, X), (-Z, X)) for j_ in (-1, 0, 1)]; [fill(w, c + UP * y, UP, X, (218, 14, 218) if y < 0 else (60, 14, 218), PALACE if y < 0 else W.BLUE, "the hawk was in a box and it had not got its hood off", 446, 1130) for y in (-126, 126)]; bird(c - UP * 20, P(-0.4, 0, -1), 2.0, SPARROWS, W.BLUE, "the hawk was in a box and it had not got its hood off"); ball(c + UP * 60 + W.unit(P(-0.4, 0, -1)) * 62, 52, PEOPLE, "the hawk was in a box and it had not got its hood off", 22, 9)
    # everything in the world was in it, and a man went up a ladder with a tray
    for r in range(6): R = 370 + 118 * r; k = round(math.tau * R / 116); [fill(w, P(math.cos(a) * R, -850 if math.sin(a) < -0.2 else -640, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (110, 10, math.tau * R / k * 0.92), W.BLUE if (n + 2 * r) % 6 == 0 else PEOPLE if r % 2 else SPARROWS, "it was all over the carpets", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 850 if math.sin(a) < -0.2 else 640) < 1112]
    l0, l1 = P(-560, -830, -560), P(-660, 130, -500); d = W.unit(l1 - l0); [rod(l0 + X * 36 * e, l1 + X * 36 * e, 14, PEOPLE, "a man went up a ladder with a tin tray", 60) for e in (-1, 1)]; [fill(w, l0 + d * 74 * i, -Z, X, (13, 11, 58), W.BLUE, "a man went up a ladder with a tin tray", 446, 1130) for i in range(1, 13)]; b = l0 + d * 560 - Z * 40; man(w, b, UP, P(0, 0, 1), PEOPLE, 1.15, ((0.9, 2.6), (0.9, 2.8)), 0.5, part="a man went up a ladder with a tin tray"); hd(b + UP * 225, 38, W.unit(P(0.4, 0.2, -1)), W.BLUE, SPARROWS, "a man went up a ladder with a tin tray"); disc(b + P(60, 340, -30), W.unit(P(0.3, -0.3, -1)), 62, W.BLUE, "a man went up a ladder with a tin tray", 26, 10)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had a very big nose and he said two words", "the queen did not know who to ask", "the hawk was in a box and it had not got its hood off", "there were some sparrows and they thought that it was very good")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "duke": eye([-50, -350, -1700], [-40, -580, -640], 42),
    "hawk": eye([550, -450, -1600], [480, -690, -590], 40),
    "roof": eye([0, 400, -1750], [0, 480, -400], 56),
}
PARTS = {"nucleus": "Belfry", "membrane": "Birdcages", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Time", 4), ("Meleagris", "Charge", 4), ("Squirrel", "Mass", 3), ("Badger", "Space", 4), ("Greyhound", "Space", 4))]
HIVES = []
