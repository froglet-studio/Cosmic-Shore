"""It is a pair of legs and she did not ask for them.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadbeentoldthatshelikedthem"
SEED = 3422
NAME = "The Ones in the Hedge Have Had to Hold on to Each Other"
DESCRIPTION = "He was in charge of the house, and he did not like singing, and he did not like cakes, and he told everybody to go to bed. So they wrote him a letter, and they did it in her writing, and they dropped it on the path. And they got in the hedge. And he came along, and he was practising being important. And he picked it up. And he said, that is how she does her C. And it did not say who it was for. And he thought about it, and he thought, it is me. And it said, some people have got it and some people get it given to them. And it said, I would like you to smile a lot, and I have always liked you in yellow stockings, with the garters going across. And she hated yellow. And she hated garters going across, and her brother had just died. And the hedge was shaking. And he went off and he got them. And he came down the stairs like that, and he was smiling, and he could not feel his feet. And she said, are you not well. And he kissed his hand at her. And they put him in a cupboard in the dark."
SUBJECT = "Malvolio in yellow stockings, cross-gartered, Twelfth Night by Shakespeare: the forged letter, the box tree, Sir Toby Belch, Sir Andrew Aguecheek, Fabian, Maria, Olivia."
ORIGIN = {
    "maker": "the other three, and it was her writing",
    "today": "he is on the stairs",
    "needs": "somebody to say that it was not from her",
}
STOCKING, HEDGE, COAT = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for g in (-1, 1):                                                         # I have always liked you in yellow stockings
        lg = [P(g * 560, 330, -20), P(g * 610, 130, -50), P(g * 640, -110, -30), P(g * 620, -330, 0), P(g * 580, -560, -10), P(g * 560, -770, -20), P(g * 560, -880, -30)]; rr = [138, 128, 132, 150, 122, 88, 84]; tube(w, lg, rr, STOCKING, "liked you in yellow stockings", 16, 52, lambda t, k: W.BLUE if k % 8 == 7 else STOCKING, 19)
        for s_ in (-1, 1):                                                    # with the garters going across
            for m in range(52):
                t = m / 51 * 4.6; j = min(5, int(t)); u = t - j; c = lg[j] * (1 - u) + lg[j + 1] * u; R = rr[j] * (1 - u) + rr[j + 1] * u + 27; a = s_ * (t * 2.3) - math.pi / 2; e = P(math.cos(a), 0, math.sin(a)); fill(w, c + e * R, e, P(-math.sin(a) * s_ * R * 2.3, -215, math.cos(a) * s_ * R * 2.3), (36, 15, 62), W.BLUE if m % 9 == 0 else COAT, "with the garters going across", 446, 1130)
        kn = P(g * 612, 110, -50) + P(0, 0, -176); ball(kn, 34, W.BLUE, "with the garters going across", 20, 12); [[fill(w, kn + P(q * (40 + 46 * m), 30 * math.sin(m * 1.7) + 16, -6), P(0, 0.1, -1), P(q, 0.5 - 0.3 * m, 0), (52 + 14 * (m == 1), 13, 44), COAT, "with the garters going across", 446, 1130) for m in range(3)] for q in (-1, 1)]; [[fill(w, kn + P(q * (22 + 12 * m), -44 - 46 * m, -4), -Z, P(q * 0.3, -1, 0), (30, 11, 44), W.BLUE if m == 2 else COAT, "with the garters going across", 446, 1130) for m in range(3)] for q in (-1, 1)]
        rows(P(g * 430, 545, 30), (270, 230, 250), 60, 18, "he was practising being important", lambda q, m, i: W.BLUE if i % 4 == 0 else HEDGE if i % 4 == 2 else COAT, lambda q: q[1] > -0.9)
        sh = P(g * 565, -930, -60); tube(w, [sh + P(0, 0, 60), sh + P(g * 6, 6, -80), sh + P(g * 20, -4, -210), sh + P(g * 26, -14, -290)], [70, 82, 72, 34], COAT, "he could not feel his feet", 11, 44, lambda t, k: W.BLUE if k == 3 else COAT); [fill(w, sh + P(g * 8 + 34 * x, 92, -120), UP, X, (56, 22, 30), W.BLUE if x else STOCKING, "he could not feel his feet", 446, 1130) for x in (-1, 0, 1)]
    tube(w, [P(0, 520, 60), P(0, 640, 50), P(0, 760, 20), P(0, 850, -10)], [330, 250, 215, 120], COAT, "he was in charge of the house", 20, 52, lambda t, k: W.BLUE if k in (1, 5) else HEDGE if k == 3 else COAT, 19); [ball(P(0, 590 + 66 * m, -276 + 34 * m), 19, STOCKING, "he was in charge of the house", 13, 11) for m in range(4)]
    for h in range(2): [fill(w, P(math.cos(a) * (130 + 52 * h), 872 + 14 * math.sin(i * math.pi / 2 + h), -20 + math.sin(a) * (130 + 52 * h)), UP + P(0, 0.4, 0.5 * math.sin(i * math.pi / 2)), P(math.cos(a), 0, math.sin(a)), (math.tau * (130 + 52 * h) / 26 * 0.9, 12, 52), W.BLUE if h else STOCKING, "he did not like singing", 446, 1130) for i, a in enumerate([math.tau * z / 26 for z in range(26)])]
    hd = P(0, 965, -70); ball(hd, (104, 112, 102), HEDGE, "he was smiling", 34, 15, lambda q: COAT if q[1] > 0.55 or q[2] > 0.5 else HEDGE); [fill(w, hd + P(math.sin(a) * 78, -36 - 34 * math.cos(a) + 34 - 20, -100 - 8 * math.cos(a)), P(math.sin(a) * 0.5, 0, -1), P(math.cos(a), math.sin(a) * 0.8, 0), (30, 18, 20), W.BLUE, "he was smiling", 446, 1130) for a in [math.radians(-70 + 14 * z) for z in range(11)]]; [ball(hd + P(g * 40, 26, -98), 18, W.BLUE, "he was smiling", 12, 11) for g in (-1, 1)]; [fill(w, hd + P(0, -6 - 24 * m, -124 - 8 * m), P(0, 0.3, -1), UP, (20 + 5 * m, 26, 23), STOCKING, "he was smiling", 446, 1130) for m in range(2)]
    tube(w, [P(210, 780, 0), P(450, 800, -110), P(520, 890, -290), P(330, 860, -430)], [86, 72, 58, 44], COAT, "he kissed his hand at her", 11, 44, lambda t, k: W.BLUE if k == 8 else HEDGE if t > 0.85 else COAT); tube(w, [P(-210, 780, 0), P(-520, 820, -40), P(-660, 700, -60), P(-560, 570, -190)], [86, 72, 58, 44], COAT, "he was practising being important", 11, 44, lambda t, k: W.BLUE if k == 8 else COAT)
    for x in range(-13, 14):                                                  # and they got in the hedge
        a = math.radians(90 + x * 7.4); r = 790; c = P(math.cos(a) * r, 0, math.sin(a) * r)
        for h in range(9):
            y = -900 + 76 * h; p = c + UP * y; [fill(w, p - P(math.cos(a), 0, math.sin(a)) * (30 * math.sin(x * 2.1 + h * 1.7)), -P(math.cos(a), 0.15 * math.sin(x + h), math.sin(a)), UP + P(0.2 * math.sin(x * h), 0, 0), (94, 40, 73), W.BLUE if (x * 3 + h * 5) % 13 == 0 else HEDGE, "and they got in the hedge", 446, 1130)] if np.linalg.norm(p) < 1100 else None
    for x in range(-4, 5): [fill(w, P(x * 66 + 10 * math.sin(y), -900 + 64 * y, -560 + 62 * z + 12 * math.sin(x * 2 + y)), (UP if y == 4 else P(0, 0, -1) if z == 0 else P(0, 0, 1)), X, (63, 30, 63), W.BLUE if (x * 2 + y * 3 + z) % 9 == 0 else HEDGE, "the hedge was shaking", 446, 1130) for y in range(5) for z in range(3) if (y == 4 or z != 1) and np.linalg.norm(P(x * 66, -900 + 64 * y, -560 + 62 * z)) < 1105]
    for n in range(3): c = P(-180 + 180 * n, -556 + 16 * (n == 1), -500); ball(c, (62, 68, 60), (STOCKING, COAT, STOCKING)[n], "the ones in the hedge", 26, 13); [ball(c + P(g * 24, 12, -58), 14, W.BLUE, "the ones in the hedge", 10, 10) for g in (-1, 1)]; ball(c + P(0, -10, -68), 14, HEDGE, "the ones in the hedge", 10, 10); [fill(w, c + P(math.cos(a) * 60, 52, math.sin(a) * 60), P(math.cos(a), 0.4, math.sin(a)), UP, (40, 13, 40), (COAT, STOCKING, COAT)[n], "the ones in the hedge", 446, 1130) for a in [math.tau * z / 9 for z in range(9)]]; [tube(w, [c + P(g * 74, -20, -50), c + P(g * 74, 8, -70)], [20, 15], (STOCKING, COAT, STOCKING)[n], "the ones in the hedge", 6, 26) for g in (-1, 1)]
    lt = P(-270, -500, -790) * 0.98; [fill(w, lt + P(56 * x, 56 * y + 12 * abs(x), 0), P(0.4 * x, 0.2, -1), UP, (53, 12, 53), W.BLUE if y != 0 or x == 0 else COAT, "that is how she does her C", 446, 1130) for x in (-1, 0, 1) for y in (-1, 0, 1)]
    ol = P(300, -940, -640); tube(w, [ol, ol + UP * 90, ol + UP * 190, ol + UP * 270], [120, 84, 50, 42], HEDGE, "are you not well", 13, 42, lambda t, k: W.BLUE if k in (0, 3) else HEDGE); ball(ol + UP * 324, 48, STOCKING, "are you not well", 23, 12, lambda q: COAT if q[2] > 0 or q[1] > 0.5 else STOCKING); tube(w, [ol + P(-44, 250, 0), ol + P(-90, 290, -50), ol + P(-30, 330, -76)], [20, 17, 13], HEDGE, "are you not well", 7, 32)
    for x in range(-12, 13): [fill(w, P(x * 88, -990, z * 88), UP, X, (83, 14, 83), W.BLUE if (x + z * 2) % 5 == 0 else HEDGE if (x + z) % 2 else COAT, "they dropped it on the path", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -990, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was smiling", "are you not well", "the ones in the hedge", "that is how she does her C", "he kissed his hand at her", "with the garters going across", "he could not feel his feet", "the hedge was shaking", "he did not like singing")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "smile": eye([-360, 760, -1480], [0, 500, 0], 74),
    "hedge": eye([-60, -480, -1700], [0, -620, 0], 60),
    "side": eye([1180, 60, -760], [0, 0, 0], 92),
}
PARTS = {"nucleus": "Masks", "membrane": "Theatre", "cytoplasm": ("Rose", "even"), "sky": "Donotletgo"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Bee", "Mass", 4), ("Swift", "Space", 3))]
HIVES = []
