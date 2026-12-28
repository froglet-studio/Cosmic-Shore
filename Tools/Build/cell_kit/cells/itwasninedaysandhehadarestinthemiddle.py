"""He has got bells on his legs and he is dancing to Norwich.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasninedaysandhehadarestinthemiddle"
SEED = 3782
NAME = "He Danced a Hundred Miles Because of Something He Had Said"
DESCRIPTION = "There was a man, and he was the funny one, and he had been in all the plays. And he had a row with the one who wrote them, because he would put bits in. So he left. And he said, I bet you that I can dance to Norwich. And it is a hundred miles, more than a hundred. And he had bells on his knees, and he had a man with a drum and a whistle, and he had a man to see that it was fair. And everybody in London came out to see him off, and they gave him sixpences and gingerbread. And it was the middle of the winter. And there was a road with holes in it, and he jumped into one, and it was up to his waist. And somebody jumped in after him to see, and he had to pull him out. And there was a butcher, and he said that he would dance with him to the next town, and he did half a mile. And there was a girl, and she said, lend me some bells. And she tucked her skirt up. And she did the whole mile, and she was not even puffed. And there was snow, and he stayed in bed for that. And the innkeepers all wanted him. And in Norwich they had the band out, and there were so many people that he could not see the ground, and he trod on somebody's petticoat, and it came off. And he jumped over the churchyard wall, right at the end, so as to finish. And they measured it. And they hung his shoes up in the town hall. And he wrote it all down, so that people would not make things up about it."
SUBJECT = "Will Kemp, Shakespeare's clown, morris dancing from London to Norwich in nine days in 1600, the Nine Daies Wonder."
ORIGIN = {
    "maker": "a man who was the funny one",
    "today": "he has got to Norwich, and he can not see the ground",
    "needs": "new shoes",
}
KEMP, ROAD, CROWD = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # it is more than a hundred miles, and it goes round
    def rd(t): a = math.radians(-110 + 330 * t); R = 760 - 60 * t; return P(math.cos(a) * R, -640 + 700 * t, math.sin(a) * R), P(math.cos(a), 0, math.sin(a)), P(-math.sin(a), 0, math.cos(a))
    N = 62
    for n in range(N):
        q, o, t = rd((n + 0.5) / N); d = W.unit(rd((n + 0.9) / N)[0] - rd((n + 0.1) / N)[0]); up_ = W.unit(np.cross(d, o)); up_ = up_ if up_[1] > 0 else -up_
        if n == 21: continue
        [fill(w, q + o * 66 * j_, up_, d, (62, 12, 64), W.BLUE if (n * 2 + j_) % 7 == 0 else ROAD, "it is a hundred miles and more than a hundred", 446, 1130) for j_ in (-1, 0, 1) if np.linalg.norm(q + o * 66 * j_) < 1080]
        if n % 7 == 3: s = q + o * 128; fill(w, s + UP * 50, -o, UP, (50, 24, 84), W.BLUE, "it is a hundred miles and more than a hundred", 446, 1130); fill(w, s + UP * 50 - o * 18, -o, UP, (12, 9, 46), KEMP, "it is a hundred miles and more than a hundred", 446, 1130)
    # he had bells on his knees, and he is dancing
    b = P(-250, -560, -640); f = W.unit(P(0.45, 0, -0.9)); s_ = np.cross(UP, f); k_ = 2.0; hp = b + UP * 200
    tube(w, [hp, hp + UP * 100, hp + UP * 190], [62, 72, 80], KEMP, "he was the funny one", 13, 36, lambda t, k: (KEMP, W.BLUE)[k % 2]); [fill(w, hp + UP * -8 + P(math.cos(v), 0, math.sin(v)) * 78, W.unit(P(math.cos(v), 0.6, math.sin(v))), W.unit(P(math.cos(v), -1, math.sin(v))), (34, 11, 62), KEMP if i % 2 else CROWD, "he was the funny one", 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 11, endpoint=False))]
    LG = (([hp - s_ * 36, hp - s_ * 50 + f * 130 + UP * 10, hp - s_ * 40 + f * 150 - UP * 130], "l"), ([hp + s_ * 36, hp + s_ * 50 - f * 20 - UP * 110, hp + s_ * 50 - f * 70 - UP * 230], "r"))
    for pts, _ in LG:
        tube(w, pts, [40, 32, 24], ROAD, "he had bells on his knees", 8, 38, lambda t, k: W.BLUE if k % 3 == 2 else ROAD); [ball(pts[1] + (pts[2] - pts[1]) * 0.14 + P(math.cos(v), 0, math.sin(v)) * 44, 15, W.BLUE if i % 2 else KEMP, "he had bells on his knees", 9, 8) for i, v in enumerate(np.linspace(0, math.tau, 8, endpoint=False))]; fill(w, pts[2] + f * 24 - UP * 18, UP, f, (40, 24, 90), KEMP, "they hung his shoes up in the town hall", 446, 1130); fill(w, pts[2] + f * 76 + UP * 6, W.unit(-f + UP), f, (26, 14, 34), KEMP, "they hung his shoes up in the town hall", 446, 1130)
    h = hp + UP * 268; hd(h, 62, W.unit(f + s_ * 0.2), W.BLUE, CROWD, "he was the funny one"); disc(h + UP * 50, W.unit(UP + s_ * 0.3), 82, KEMP, "he was the funny one", 32, 11); ball(h + UP * 66, P(48, 40, 48), KEMP, "he was the funny one", 18, 9); [fill(w, h + UP * (76 + 40 * m) - f * (30 + 24 * m) - s_ * 30, W.unit(s_ + UP * 0.2), W.unit(UP - f * 0.6), (24 - 4 * m, 9, 38), W.BLUE if m % 2 else ROAD, "he was the funny one", 446, 1130) for m in range(3)]
    for e in (-1, 1):
        sh = hp + UP * 172 + s_ * 82 * e; ha = sh + s_ * 100 * e + UP * 150 + f * 30; tube(w, [sh, sh + s_ * 90 * e + UP * 30, ha], [27, 23, 17], KEMP, "he was the funny one", 8, 36, lambda t, k: W.BLUE if k % 3 == 1 else KEMP); [fill(w, ha + UP * (24 + 30 * i) + s_ * e * (26 + 34 * i) + f * 16 * math.sin(2 * i + j_), W.unit(f + UP * 0.3 * math.cos(2 * i)), W.unit(s_ * e + UP * (0.8 - 0.3 * j_)), (30, 9, 42), W.BLUE, "a clean handkerchief in each hand", 446, 1130) for i in range(4) for j_ in (0,)]
    # he had a man with a drum and a whistle
    b = P(260, -700, -640); g = W.unit(P(-0.7, 0, -0.7)); man(w, b, UP, g, ROAD, 1.35, ((1.2, 2.0), (1.0, 1.0)), 0.8, part="a man with a drum and a whistle"); h = b + UP * 265; hd(h, 44, g, W.BLUE, ROAD, "a man with a drum and a whistle"); rod(h + g * 46 - UP * 16, h + g * 130 - UP * 60, 11, W.BLUE, "a man with a drum and a whistle", 40); dr = b + UP * 130 + np.cross(UP, g) * -86 + g * 40; tube(w, [dr - UP * 40, dr + UP * 40], [56, 56], CROWD, "a man with a drum and a whistle", 11, 40, lambda t, k: W.BLUE if t > 0.6 else CROWD); disc(dr + UP * 48, UP, 54, W.BLUE, "a man with a drum and a whistle", 22, 9)
    # everybody came out to see him, and there were so many that he could not see the ground
    for n in range(46):
        t_ = 0.10 + 0.88 * (n + 0.5) / 46; q, o, t = rd(t_); e = 1 if n % 2 else -1; p = q + o * (142 * e) + UP * 4; g = -o * e; C_ = (CROWD, CROWD, ROAD, KEMP)[n % 4]
        if np.linalg.norm(p + UP * 150) > 1070 or np.linalg.norm(p + UP * 160) < 510 or (p[2] < -330 and p[0] < 420): continue
        tube(w, [p, p + UP * 64, p + UP * 118], [30, 27, 31], C_, "there were so many people that he could not see the ground", 6, 38); ball(p + UP * 152, 26, W.BLUE, "there were so many people that he could not see the ground", 10, 8); fill(w, p + UP * 180, UP, t, (54, 10, 54), C_, "there were so many people that he could not see the ground", 446, 1130); [fill(w, p + UP * 150 + t * 44 * z, t * z, W.unit(UP + t * z * 0.4), (14, 11, 74), C_, "there were so many people that he could not see the ground", 446, 1130) for z in ((-1, 1) if n % 3 == 0 else (1,))]
    # and Norwich, with a spire on it, and a churchyard wall
    q, o, t = rd(0.985); c = P(330, 330, 560); c = P(-420, 330, 520)
    for m in range(6): [fill(w, c + d * 74 + UP * 72 * m + np.cross(UP, d) * 36 * z, d, UP, (68, 13, 67), W.BLUE if (m + z) % 4 == 0 else CROWD, "he jumped over the churchyard wall", 446, 1130) for d in (X, -X, Z, -Z) for z in (-1, 1) if np.linalg.norm(c + UP * 72 * m) < 1040]
    for m in range(5): R = 78 - 15 * m; [fill(w, c + UP * (430 + 62 * m) + P(math.cos(v), 0, math.sin(v)) * R, W.unit(P(math.cos(v), 0.25, math.sin(v))), UP, (math.tau * R / 6 * 0.88, 11, 58), KEMP if m % 2 else W.BLUE, "he jumped over the churchyard wall", 446, 1130) for v in np.linspace(0, math.tau, 6, endpoint=False) if np.linalg.norm(c + UP * (430 + 62 * m)) < 1100]
    # there was a road with a hole in it, and somebody jumped in after him to see
    q, o, t = rd(21.5 / N); [fill(w, q + (o * math.cos(v) + t * math.sin(v)) * 96 - UP * 60, o * math.cos(v) + t * math.sin(v), UP, (44, 10, 84), CROWD, "a road with holes in it", 446, 1130) for v in np.linspace(0, math.tau, 13, endpoint=False)]; ball(q - UP * 20, 28, W.BLUE, "a road with holes in it", 12, 8); [rod(q + t * 34 * z - UP * 30, q + t * 54 * z + UP * 70, 14, ROAD, "a road with holes in it", 44) for z in (-1, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was the funny one", "he had bells on his knees", "a man with a drum and a whistle", "there were so many people that he could not see the ground")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "dance": eye([-50, -150, -1700], [-230, -280, -640], 44),
    "drum": eye([350, -350, -1600], [260, -560, -630], 42),
    "norwich": eye([700, 700, -1700], [-100, 100, 200], 58),
}
PARTS = {"nucleus": "Bells", "membrane": "Festmasks", "cytoplasm": ("Button", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Opisthocomus", "Time", 4), ("Parasaurolophus", "Space", 2), ("Toucan", "Mass", 4), ("Cacatua", "Charge", 4), ("Theraphosa", "Time", 4))]
HIVES = []
