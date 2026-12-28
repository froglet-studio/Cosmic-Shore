"""It is a pot and somebody is going to be a chicken in a minute.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasthreedropsandtheywerehot"
SEED = 3462
NAME = "She Was a Hen by Then and She Had Got Him in the End"
DESCRIPTION = "She had got a boy, and he was not very pretty, and so she thought that he had better be clever. And she made him something. And it had to be stirred for a year and a day. And it was only the first three drops that did it, and the rest would kill you. And she got a boy from the village to do the stirring. And it was the last day, and it spat. And it went on his thumb, and it was hot, so he put it in his mouth. And then he knew everything. And he knew that he had better run. And he was a hare. And she came after him, and she was a dog. And he got to the river and he was a fish. And she was an otter. And he went up, and he was a little bird, and she was a hawk. And she had nearly got him. And there was a barn, and there was a big heap of corn on the floor. And he thought, she will never find me in there, and he was a grain of corn. And she had a look at it. And she was a black hen, with a red comb. And she scratched about. And she ate him. And that ought to have been that. And nine months after that she had a baby, and she looked at it, and it knew everything. And she put it in a bag."
SUBJECT = "Cerridwen and Gwion Bach, the Welsh Tale of Taliesin: the cauldron of inspiration, Awen, brewed for Morfran, three drops on the thumb, the shapeshifting chase as hare and greyhound, salmon and otter, bird and hawk, grain and hen."
ORIGIN = {
    "maker": "the lady who lives at the bottom of the lake",
    "today": "he has only just put his thumb in his mouth",
    "needs": "it to be stirred for a year and a day",
}
POT, HE, SHE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    def nag(c, k, dom, part, g=-1):                                          # a small one, galloping
        c = np.array(c, float); q_ = lambda x, y, z=0: c + P(g * x * k, y * k, z * k); ball(c, (92 * k, 46 * k, 40 * k), dom, part, 26 * k ** 0.5, 12); tube(w, [q_(70, 20), q_(128, 74), q_(150, 92)], [34 * k, 24 * k, 20 * k], dom, part, 7, 30 * k ** 0.5); tube(w, [q_(146, 94), q_(200, 66)], [21 * k, 12 * k], dom, part, 6, 28 * k ** 0.5); [tube(w, [q_(a, -24, z), q_(b, -70, z), q_(d, -100, z)], [15 * k, 10 * k, 8 * k], dom, part, 5, 30 * k ** 0.5, lambda t, k_: W.BLUE if t > 0.85 else dom) for a, b, d, z in ((62, 120, 170, 18), (62, 104, 140, -18), (-66, -110, -166, 18), (-66, -128, -190, -18))]; tube(w, [q_(-88, 14), q_(-140, 34), q_(-196, 20)], [11 * k, 13 * k, 6 * k], W.BLUE, part, 5, 32 * k ** 0.5)
    R = np.array([660, 580, 620])                                              # it had to be stirred for a year and a day
    rows(P(0, -20, 0), R, 80, 14, "it had to be stirred for a year and a day", lambda q, m, i: W.BLUE if (m % 4 == 3) or (m * 5 + i * 3) % 29 == 0 else SHE if m % 4 == 1 and i % 3 == 0 else POT, lambda q: q[1] < 0.56 and not (q[2] < 0 and math.hypot(q[0] * 660, q[1] * 580 - 20) < 440) and np.linalg.norm(q * R) > 460)
    for r, y, s_ in ((560, 330, 1), (610, 366, 0)): k = round(math.tau * r / 78); [fill(w, P(math.cos(a) * r, y, math.sin(a) * r * 0.95), P(math.cos(a), 0.5, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (60, 40, 72), W.BLUE if i % 4 == 0 else POT, "it was only the first three drops that did it", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)])]
    for i in range(44): a = math.tau * i / 44; fill(w, P(math.cos(a) * 466, 0 + math.sin(a) * 456, -500 + 40 * abs(math.cos(a)) + 60 * abs(math.sin(a))), -Z, P(-math.sin(a), math.cos(a), 0), (48, 34, 60), W.BLUE if i % 2 else SHE, "it had to be stirred for a year and a day", 446, 1130)
    for i in range(27): a = math.pi * i / 26; fill(w, P(math.cos(a) * 680, 380 + math.sin(a) * 560, 60), Z, P(-math.sin(a), math.cos(a), 0), (44, 40, 76), W.BLUE if i % 5 == 0 else POT, "the rest would kill you", 446, 1130)
    for a in (-150, -30, 90): q = math.radians(a); tube(w, [P(math.cos(q) * 400, -480, math.sin(q) * 400), P(math.cos(q) * 520, -700, math.sin(q) * 520), P(math.cos(q) * 540, -850, math.sin(q) * 540)], [70, 56, 74], POT, "the rest would kill you", 9, 56, lambda t, k: W.BLUE if t > 0.85 else POT)
    for n in range(13): q = n * W.GOLDEN; r = 60 + 250 * math.sqrt(n / 13); b = P(math.cos(q) * r, -900, math.sin(q) * r); [fill(w, b + UP * (70 * m) + P(20 * math.sin(m * 2 + n), 0, 0), P(math.cos(n), 0, math.sin(n)), UP + P(0.3 * math.sin(m + n), 0, 0), (56 - 13 * m, 22, 80), W.BLUE if m == 0 else (SHE, POT)[n % 2], "it was the last day", 446, 1130) for m in range(3 + n % 2)]
    for n in range(16):                                                       # and it spat
        q = n * W.GOLDEN; r = 120 + 360 * math.sqrt(n / 16); ball(P(math.cos(q) * r, 520 - 0.0003 * r * r + 40 * math.sin(n * 2), math.sin(q) * r), 46 + 26 * abs(math.sin(n * 1.7)), HE if n % 3 else W.BLUE, "and it spat", 32, 12, lambda q_, n=n: W.BLUE if q_[1] > 0.7 else HE)
    for m, (x, y, z) in enumerate(((330, 800, -220), (500, 850, -260), (660, 760, -280))): c = P(x, y, z); ball(c, (42, 42, 42), HE, "three drops", 21, 13, lambda q: W.BLUE if q[0] < -0.4 and q[1] > 0.2 else HE); tube(w, [c + P(-20, 30, 0), c + P(-64, 66, 0)], [27, 5], HE, "three drops", 6, 26)
    b = P(850, -540, -230); [fill(w, P(850 + 0 * y, -900 + 76 * y, -230) + P(60 * c_, 0, 60 * d), P(c_, 0, d), UP, (72, 22, 70), W.BLUE if y % 2 else SHE, "she got a boy from the village", 446, 1130) for y in range(5) for c_, d in ((1, 0), (-1, 0), (0, 1), (0, -1)) if np.linalg.norm(P(850 + 60 * c_, -900 + 76 * y, -230)) < 1110 and y > 1]; f = W.unit(P(-0.8, 0, -0.6)); man(w, b, UP, f, HE, 3.0, ((0.42, 1.62), (1.3, 1.6)), 0.2, part="she got a boy from the village"); hh = b + UP * 546; [ball(hh + f * 62 + UP * 14 + W.unit(np.cross(UP, f)) * 27 * g, 12, W.BLUE, "she got a boy from the village", 10, 11) for g in (-1, 1)]; [fill(w, hh + P(math.cos(q) * 62, 50, math.sin(q) * 62), P(math.cos(q), 0.7, math.sin(q)), UP, (32, 14, 46), SHE, "she got a boy from the village", 446, 1130) for q in [math.tau * z / 9 for z in range(9)]]
    rod(P(700, 60, -420), P(560, 700, -160), 24, W.BLUE, "she got a boy from the village", 56, 3)
    def at(d, y=-850, r=700): return P(math.cos(math.radians(d)) * r, y, math.sin(math.radians(d)) * r), P(-math.sin(math.radians(d)), 0, math.cos(math.radians(d)))
    c, t = at(-58); beast(w, c, UP, t, HE, 1.25, part="and he was a hare"); [tube(w, [c + t * 78 + UP * 84 + Z * 14 * g, c + t * 40 + UP * 160 + Z * 20 * g], [13, 9], W.BLUE, "and he was a hare", 5, 30) for g in (-1, 1)]
    c, t = at(-80); beast(w, c, UP, t, SHE, 1.7, part="and she was a dog")
    c, t = at(-101, -790); tube(w, [c - t * 90, c - t * 20 + UP * 16, c + t * 50 + UP * 6, c + t * 84], [13, 38, 32, 11], HE, "and he was a fish", 9, 28, lambda t_, k: W.BLUE if (k + int(t_ * 6)) % 3 == 0 else HE); [fill(w, c - t * 116 + UP * 26 * g, np.cross(UP, t), t * -1 + UP * 0.8 * g, (32, 10, 60), HE, "and he was a fish", 446, 1130) for g in (-1, 1)]
    c, t = at(-121, -850); tube(w, [c - t * 170 - UP * 20, c - t * 90, c + UP * 14, c + t * 80 + UP * 26, c + t * 120 + UP * 40], [9, 27, 42, 32, 24], SHE, "and she was an otter", 9, 32); ball(c + t * 132 + UP * 50, 33, SHE, "and she was an otter", 17, 11, lambda q: W.BLUE if q @ t > 0.7 else SHE)
    def bird(c, t, k, d, part): ball(c, (32 * k, 30 * k, 32 * k), d, part, 18 * k ** 0.5, 12); ball(c + (t * 40 + UP * 22) * k, 18 * k, d, part, 13 * k ** 0.5, 10); s_ = np.cross(UP, t); [fill(w, c + (s_ * g * (44 + 42 * m) + UP * (18 + 15 * m) - t * 12 * m) * k, UP - s_ * 0.4 * g, s_, (50 * k - 9 * k * m, 10, 40 * k), W.BLUE if m == 2 else d, part, 446, 1130) for g in (-1, 1) for m in range(3)]; fill(w, c - t * 54 * k, UP, t, (38 * k, 10, 52 * k), W.BLUE, part, 446, 1130); fill(w, c + (t * 64 + UP * 18) * k, UP, t, (12 * k, 12 * k, 22 * k), W.BLUE, part, 446, 1130)
    c, t = at(-146, -560, 800); bird(c, t, 1.0, HE, "and he was a little bird"); c, t = at(-172, -440, 800); bird(c, t, 2.1, SHE, "and she was a hawk")
    for n in range(26): q = n * W.GOLDEN; r = 26 * math.sqrt(n); h_ = 130 - 0.9 * r; ball(P(-560 + math.cos(q) * r, -900 + max(0, h_) * 0.8, -330 + math.sin(q) * r), (17, 26, 17), HE if n == 5 else W.BLUE if n % 3 else POT, "he was a grain of corn", 14, 11)
    hn = P(-800, -610, -260); tube(w, [hn + P(-110, 90, 0), hn + P(-60, 10, 0), hn + P(30, 0, 0), hn + P(80, 60, 0), hn + P(96, 120, 0)], [22, 74, 88, 46, 34], SHE, "and she was a black hen", 12, 38, lambda t, k: W.BLUE if (k + int(t * 9)) % 6 == 0 else SHE); [fill(w, hn + P(72 + 26 * m, 172 + 12 * math.sin(m * 2), 0), Z, UP, (24, 14, 40), POT, "and she was a black hen", 446, 1130) for m in range(3)]; fill(w, hn + P(146, 112, 0), UP, X, (18, 18, 44), POT, "and she was a black hen", 446, 1130); [rod(hn + P(10 + 40 * g, -84, 0), hn + P(14 + 40 * g, -170, 0), 14, POT, "and she was a black hen") for g in (0, 1)]
    for x in range(-12, 13): [fill(w, P(x * 88, -975, z * 88), UP, X, (83, 14, 83), W.BLUE if (x + z * 2) % 5 == 0 else HE if (x + z) % 2 else SHE, "he knew that he had better run", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -975, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "three drops", "she got a boy from the village", "and he was a hare", "and she was a dog", "and he was a fish", "and she was an otter", "and she was a black hen", "he was a grain of corn", "and it spat")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pot": eye([0, -100, -1800], [0, -120, 0], 66),
    "chase": eye([-300, -300, -1600], [-60, -520, 0], 72),
    "hen": eye([-1200, -60, -1080], [-200, -240, 0], 74),
}
PARTS = {"nucleus": "Suds", "membrane": "Hares", "cytoplasm": ("Barley", "even"), "sky": "Lanternroom"}
FLORA = [
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hoodia", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "DesertRose", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Heloderma", "Charge", 4), ("Solifuge", "Mass", 4), ("Puffer", "Space", 4), ("Physalia", "Time", 4), ("Vinegaroon", "Space", 4))]
HIVES = []
