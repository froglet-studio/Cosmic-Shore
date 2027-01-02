"""She has got a boat and she has got oranges.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shehadhercoachwindowdownandhereyesclosed"
SEED = 3816
NAME = "She Had Her Eyes Shut and She Had Some Beer"
DESCRIPTION = "It is a rhinoceros and she is on a cart. She was called Clara. It was in 1741, and there was a sea captain from Holland, and she had been brought up in somebody's drawing room in India, when she was little, and she used to go round the table at dinner. And then she did not fit. So he took her home on his boat, and he rubbed her with fish oil so that she did not dry up. And nobody had seen one, only in a picture, and in the picture it had got armour on and a horn in the wrong place. And he had a big wooden coach made, and it took eight horses, and she went everywhere in it for seventeen years. She went to Vienna and to Venice and to Paris. And ladies in Paris had their hair done like a rhinoceros. She liked oranges, and she liked beer, and she liked it if you blew some tobacco at her. And a man painted her, as big as she was, and he did her as if she was somebody. And in Venice she had rubbed her horn off, so in that one she has not got one, and he is holding it up at the back."
SUBJECT = "clara the rhinoceros touring europe with captain douwe van der meer, painted by oudry and longhi"
ORIGIN = {
    "maker": "a sea captain, and a carpenter in Leiden",
    "today": "she has done Vienna, and it is Venice on Thursday",
    "needs": "an orange, and could somebody do her back",
}
COACH, CLARA, TOWN = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # he had a big wooden coach made, and the core is in it, with her
    WX, WY, WZ = 640, 470, 430
    for x in range(-6, 7):
        px = 104 * x
        for z in (-1, 1):
            for m in range(9):
                y = -WY + 104 * m; op = z < 0 and abs(x) < 5 and 1 < m < 8
                if op or (z > 0 and 2 < m < 7 and x % 3 == 0) or np.linalg.norm(P(px, y, z * WZ)) > 1080 or np.linalg.norm(P(px, y, z * WZ)) < 470: continue
                fill(w, P(px, y, z * WZ), Z * z, UP, (98, 13, 98), W.BLUE if (x + m) % 6 == 0 else TOWN if m in (1, 8) else COACH, "he had a big wooden coach made", 446, 1130)
        for j_ in range(-3, 4):
            a = j_ / 3; q = P(px, WY + 64 + 130 * math.cos(a * math.pi / 2), 138 * j_)
            if np.linalg.norm(q) < 1085: fill(w, q, W.unit(P(0, 1, 0.7 * a)), X, (98, 13, 138), W.BLUE if (x + j_) % 5 == 0 else COACH, "he had a big wooden coach made", 446, 1130)
            q = P(px, -WY - 60, 138 * j_); fill(w, q, UP, X, (98, 14, 132), COACH if (x + j_) % 3 else W.BLUE, "he had a big wooden coach made", 446, 1130)
    for e in (-1, 1): [fill(w, P(676 * e, -WY + 104 * m, 118 * j_), X * e, UP, (98, 13, 112), W.BLUE if (j_ + m) % 5 == 0 else COACH, "he had a big wooden coach made", 446, 1130) for m in range(9) for j_ in range(-3, 4) if (e > 0 or not (0 < m < 7 and abs(j_) < 3))]
    for x in (-430, 430):
        for z in (-560,):
            c = P(x, -660, z); R = 190; [fill(w, c + P(R * math.cos(v), R * math.sin(v), 0), P(math.cos(v), math.sin(v), 0), Z, (44, 24, math.tau * R / 22 * 0.92), W.BLUE if i % 4 == 0 else TOWN, "it took eight horses", 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 22, endpoint=False))]; [rod(c + P(30 * math.cos(v), 30 * math.sin(v), 0), c + P(168 * math.cos(v), 168 * math.sin(v), 0), 16, TOWN, "it took eight horses", 48) for v in np.linspace(0, math.tau, 9, endpoint=False)]; disc(c - Z * 20, -Z, 40, W.BLUE, "it took eight horses", 27, 16)
    # she is looking out at the front, and she has not got her horn on, he is holding it up
    def skin(t, k): return W.BLUE if (k * 5 + int(t * 30)) % 9 == 0 else CLARA
    tube(w, [P(-740, 10, 60), P(-790, 0, -110), P(-820, -50, -270), P(-820, -130, -420), P(-790, -210, -560)], [226, 214, 176, 132, 98], CLARA, "she had been brought up in somebody's drawing room", 18, 62, skin, th=10); hc = P(-790, 0, -200)
    for e, z in ((-1, -1), (1, 1)): c = P(-815 + 78 * z, 70, -300); tube(w, [c, c + P(-16, 66, 12 * z), c + P(-8, 122, 6 * z)], [42, 48, 16], CLARA, "she had been brought up in somebody's drawing room", 9, 36, lambda t, k: W.BLUE if k in (4, 5) else CLARA)
    ball(P(-706, -96, -500), P(24, 26, 26), TOWN, "she had been brought up in somebody's drawing room", 17, 11); [fill(w, P(-824 + 34 * i, -262, -652), -Z, X, (24, 13, 20), TOWN, "she had been brought up in somebody's drawing room", 446, 1130) for i in range(3)]
    for i in range(3): [fill(w, P(-775 - 17 * i + (238 - 16 * i) * math.cos(v), 5 - 20 * i + (238 - 16 * i) * math.sin(v), -20 - 100 * i), W.unit(P(math.cos(v), math.sin(v), -0.2)), Z, (34, 24, 50), W.BLUE if i == 1 else CLARA, "in the picture it had got armour on", 446, 1130) for v in np.linspace(math.pi * 0.2, math.pi * 1.3, 13)]
    # he is holding it up at the back
    b = P(-420, -900, -500); g = W.unit(P(-0.7, 0, -0.7)); b = P(-560, -850, -340); s_ = np.cross(UP, g); man(w, b, UP, g, COACH, 1.7, ((0.6, 2.9), (0.8, 1.1)), 0.3, part="she had rubbed her horn off and he is holding it up"); h = b + UP * 333; hd(h, 52, g, W.BLUE, TOWN, "she had rubbed her horn off and he is holding it up"); [fill(w, h + UP * 44 + P(math.cos(v), 0, math.sin(v)) * 62, UP, P(math.cos(v), 0, math.sin(v)), (62, 14, 54), TOWN, "she had rubbed her horn off and he is holding it up", 446, 1130) for v in np.linspace(0, math.tau, 7, endpoint=False)]; hn = b + UP * 452 + s_ * 88; tube(w, [hn, hn + UP * 60 + g * 8, hn + UP * 124 + g * 30], [34, 24, 7], CLARA, "she had rubbed her horn off and he is holding it up", 8, 30, lambda t, k: W.BLUE if k % 4 == 0 else CLARA)
    # a lady in Paris with her hair done like a rhinoceros, and somebody with oranges and some beer
    b = P(330, -905, -470); b = P(190, -880, -520); g = W.unit(P(-0.75, 0, -0.65)); s_ = np.cross(UP, g); [[fill(w, b + UP * (28 + 46 * m) + P(math.cos(v), 0, math.sin(v)) * R, W.unit(P(math.cos(v), 0.4, math.sin(v))), UP, (math.tau * R / 13 * 0.88, 11, 44), W.BLUE if m % 3 == 1 else TOWN, "ladies in Paris had their hair done like a rhinoceros", 446, 1130) for v in np.linspace(0, math.tau, 13, endpoint=False)] for m, R in enumerate((160, 146, 124, 92, 58))]; tube(w, [b + UP * 262, b + UP * 340], [42, 56], TOWN, "ladies in Paris had their hair done like a rhinoceros", 9, 36); h = b + UP * 398; hd(h, 47, g, W.BLUE, CLARA, "ladies in Paris had their hair done like a rhinoceros"); ball(h + UP * 66, P(50, 52, 50), CLARA, "ladies in Paris had their hair done like a rhinoceros", 24, 10); tube(w, [h + UP * 90 + g * 40, h + UP * 150 + g * 78, h + UP * 220 + g * 84], [24, 17, 6], CLARA, "ladies in Paris had their hair done like a rhinoceros", 7, 28, lambda t, k: W.BLUE if k % 4 == 0 else CLARA)
    b = P(560, -870, -330); g = W.unit(P(-0.8, 0, -0.5)); man(w, b, UP, g, COACH, 1.55, ((1.2, 1.6), (1.2, 1.6)), 0.4, part="she liked oranges and she liked beer"); hd(b + UP * 304, 47, g, W.BLUE, TOWN, "she liked oranges and she liked beer"); q = b + g * 150 + UP * 190; disc(q, UP, 100, W.BLUE, "she liked oranges and she liked beer", 33, 13); [ball(q + UP * (30 + 34 * (i > 3)) + P(42 * math.cos(1.6 * i), 0, 42 * math.sin(1.6 * i)) * (i < 4), 25, CLARA, "she liked oranges and she liked beer", 16, 10) for i in range(5)]
    for n in range(26):
        a = math.radians(6 + 168 * n / 25); o = P(math.cos(a), 0, math.sin(a)); L = math.radians(168 / 25) * 900
        for m in range(4 + (n * 7) % 5):
            q = o * 900 + UP * (-640 + 110 * m)
            if np.linalg.norm(q) < 1105: fill(w, q, -o, UP, (102, 10, L * 0.9), W.BLUE if m % 2 and n % 2 else TOWN, "she went everywhere in it for seventeen years", 446, 1130)
    for r in range(6): R = 300 + 118 * r; k = round(math.tau * R / 118); [fill(w, P(math.cos(a) * R, -925 if math.sin(a) < 0.1 else -800, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (110, 10, math.tau * R / k * 0.92), W.BLUE if (n + 2 * r) % 7 == 0 else CLARA if r % 2 else TOWN, "she went everywhere in it for seventeen years", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 925 if math.sin(a) < 0.1 else 800) < 1112]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she had been brought up in somebody's drawing room", "she had rubbed her horn off and he is holding it up", "ladies in Paris had their hair done like a rhinoceros", "she liked oranges and she liked beer")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "clara": eye([-950, 100, -1750], [-780, -110, -400], 42),
    "horn": eye([-500, -450, -1750], [-420, -640, -420], 48),
    "oranges": eye([450, -500, -1700], [400, -680, -430], 44),
}
PARTS = {"nucleus": "Lightship", "membrane": "Compasses", "cytoplasm": ("Button", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Mangrove", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Uca", "Charge", 4), ("Puffer", "Space", 4), ("Brittlestar", "Time", 4), ("Osprey", "Charge", 3), ("Parthenope", "Mass", 4))]
HIVES = []
