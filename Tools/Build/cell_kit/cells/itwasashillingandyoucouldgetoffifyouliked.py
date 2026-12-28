"""It is a train, and it is going round and round, and it has got a fence round it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasashillingandyoucouldgetoffifyouliked"
SEED = 3771
NAME = "It Went Round and Round and They Asked What It Was For"
DESCRIPTION = "There was a man, and he was as tall as a door, and he could throw a hammer over a house. And he had made an engine that went along by itself. And nobody believed it. So he went to London, and he put a fence up, and it was a high one so that you could not look over. And there was a round railway inside, and it was as big as a circus. And he put a carriage on the back, and it was somebody's real carriage with the wheels changed. And his friend's sister thought of the name, and it was Catch Me Who Can. And it was a shilling. And people came in, and they looked at it, and it went past them and it breathed out. And they said, what is it for. And he said, you can go on it. And they said, where does it go. And he said, there. And a man said that he had a horse that could beat it, and it was going to go for twenty four hours, and they never did. And one lady went round eleven times, and she had her umbrella up. And the ground was soft. And it was all right for some weeks, and then one of the rails snapped, and it went off sideways very slowly and lay down. And he had not got any money left to stand it up again. And he went to Peru. And he came back with nothing on but a hat and one spur, nearly. And there were trains by then. They were everywhere. And they all went somewhere."
SUBJECT = "Richard Trevithick's locomotive Catch Me Who Can on a circular track in Bloomsbury, London, in 1808."
ORIGIN = {
    "maker": "a man who could throw a hammer over a house",
    "today": "it has just gone past them, and it breathed out",
    "needs": "a horse, they said that there would be a horse",
}
ENGINE, FENCE, PEOPLE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # there was a round railway inside, and it goes round the core
    TR = 700; TY = -300
    for n in range(46):
        a = math.tau * n / 46; o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); fill(w, o * TR + UP * (TY - 26), UP, o, (30, 13, 230), W.BLUE if n % 4 == 0 else FENCE, "there was a round railway inside", 446, 1130)
        for e in (-1, 1): fill(w, o * (TR + 70 * e) + UP * TY, UP, t, (18, 24, math.tau * (TR + 70 * e) / 46 * 0.92), ENGINE, "there was a round railway inside", 446, 1130)
    def fr(deg, r=0.0, y=0.0): a = math.radians(deg); o = P(math.cos(a), 0, math.sin(a)); return o * (TR + r) + UP * (TY + y), o, P(-math.sin(a), 0, math.cos(a))
    def wheel(c, ax, R, C_):
        t1 = W.unit(np.cross(ax, UP)); [fill(w, c + (t1 * math.cos(v) + UP * math.sin(v)) * R, t1 * math.cos(v) + UP * math.sin(v), -t1 * math.sin(v) + UP * math.cos(v), (20, 15, math.tau * R / 13 * 0.9), C_ if n % 4 else W.BLUE, "an engine that went along by itself", 446, 1130) for n, v in enumerate(np.linspace(0, math.tau, 13, endpoint=False))]; [rod(c + (t1 * math.cos(v) + UP * math.sin(v)) * 14, c + (t1 * math.cos(v) + UP * math.sin(v)) * (R - 10), 8, W.BLUE, "an engine that went along by itself", 44) for v in np.linspace(0, math.tau, 6, endpoint=False)]
    # he had made an engine that went along by itself
    q0, o, t = fr(-86); q1, o1, t1_ = fr(-66); d = W.unit(q1 - q0); B0 = q0 + UP * 150; B1 = q1 + UP * 150
    tube(w, [B0 - d * 20, B1 + d * 20], [92, 92], ENGINE, "an engine that went along by itself", 16, 44, lambda t_, k: W.BLUE if k in (1, 5) else ENGINE)
    for q, s_ in ((B0 - d * 28, -d), (B1 + d * 28, d)): disc(q, s_, 90, PEOPLE if s_ @ d > 0 else ENGINE, "an engine that went along by itself", 34, 12)
    for deg in (-84, -68): [wheel(fr(deg, 106 * e, 78)[0], fr(deg)[1], 78, ENGINE) for e in (-1, 1)]
    ch = B1 - d * 10 + UP * 88; tube(w, [ch, ch + UP * 210, ch + UP * 262], [30, 28, 46], ENGINE, "it went past them and it breathed out", 9, 40, lambda t_, k: W.BLUE if t_ > 0.86 else ENGINE); [ball(ch + UP * (330 + 40 * i) - d * (30 + 86 * i), 44 + 9 * i, W.BLUE, "it went past them and it breathed out", 24 + 4 * i, 9) for i in range(5)]
    cy = B0 + UP * 96 + d * 30; tube(w, [cy, cy + UP * 90], [26, 24], PEOPLE, "an engine that went along by itself", 7, 40); rod(cy + UP * 90, cy + UP * 200, 10, W.BLUE, "an engine that went along by itself", 40); rod(cy + UP * 200 - o * 100, cy + UP * 200 + o * 100, 14, ENGINE, "an engine that went along by itself", 48)
    # and it was somebody's real carriage, and one lady had her umbrella up
    c, o, t = fr(-112, 0, 62); f = t
    for i in range(-2, 3):
        for j_ in (-1, 0, 1): fill(w, c + f * 58 * i + o * 58 * j_ + UP * (16 * (abs(i) == 2)), UP, f, (54, 13, 54), PEOPLE if (i + j_) % 3 else W.BLUE, "it was somebody's real carriage", 446, 1130)
        for e in (-1, 1): [fill(w, c + f * 58 * i + o * 90 * e + UP * (30 + 42 * m), o * e, f, (39, 12, 54), PEOPLE if m == 0 else W.BLUE, "it was somebody's real carriage", 446, 1130) for m in range(2)]
    for i in (-1, 1): [wheel(c + f * 110 * i + o * 104 * e - UP * 14, o, 48, PEOPLE) for e in (-1, 1)]
    for i, C_ in ((-1.2, FENCE), (0.1, ENGINE), (1.3, FENCE)): b = c + f * 62 * i + UP * 20; tube(w, [b, b + UP * 110], [38, 34], C_, "one lady went round eleven times", 8, 38); hd(b + UP * 146, 34, W.unit(o - f * 0.4), W.BLUE, C_, "one lady went round eleven times"); (disc(b + UP * 184, UP, 50, C_, "one lady went round eleven times", 26, 9) if i != 0.1 else None)
    um = c + f * 6 + UP * 330; rod(c + f * 40 + o * 30 + UP * 130, um, 9, W.BLUE, "she had her umbrella up", 50); [fill(w, um + P(math.cos(v), 0, math.sin(v)) * R_ - UP * (R_ * R_ / 240), W.unit(P(math.cos(v) * R_ / 110, 1, math.sin(v) * R_ / 110)), P(-math.sin(v), 0, math.cos(v)), (52, 10, math.tau * R_ / 10 * 0.9), (FENCE, W.BLUE)[n % 2], "she had her umbrella up", 446, 1130) for R_ in (40, 96) for n, v in enumerate(np.linspace(0, math.tau, 10, endpoint=False))]
    # he put a fence up, and it was a high one so that you could not look over
    for n in range(78):
        a = math.radians(-34 + 248 * (n + 0.5) / 78); o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); [fill(w, o * 985 + UP * (-370 + 84 * m), -o, UP, (math.radians(248 / 78) * 985 * 0.86, 10, 80), W.BLUE if m == 2 and n % 6 < 3 else FENCE, "a high one so that you could not look over", 446, 1130) for m in range(4 + (n % 2 == 0)) if np.linalg.norm(o * 985 + UP * (-370 + 84 * m)) < 1100]
    # people came in, and they said, what is it for
    for r in range(4): R = 830 - 150 * r - (60 if r > 1 else 0); [fill(w, P(math.cos(a) * R, -590, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (130, 10, math.tau * R / k * 0.92), W.BLUE if (n + r) % 4 == 0 else PEOPLE, "and he put a fence up", 446, 1130) for k in [round(math.tau * R / 128)] for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if R > 260]
    for n, (x, z, C_) in enumerate(((-520, -780, FENCE), (-380, -860, PEOPLE), (-120, -820, FENCE), (60, -880, PEOPLE), (260, -820, ENGINE), (430, -780, FENCE), (600, -680, PEOPLE))): b = P(x, -578, z); g = P(0.2 * math.sin(3 * n), 0, 1); k_ = 0.95 + 0.1 * (n % 3); (man(w, b, UP, W.unit(g), C_, k_, ((0.4, 0.6), (0.9, 1.9 if n % 3 == 0 else 0.7)), 0.0, part="they said what is it for"), hd(b + UP * 196 * k_, 34, W.unit(g + UP * 0.3), W.BLUE, C_, "they said what is it for"), disc(b + UP * (196 * k_ + 30), UP, 50, FENCE if C_ is not FENCE else ENGINE, "they said what is it for", 24, 8), tube(w, [b + UP * (196 * k_ + 36), b + UP * (196 * k_ + 80)], [30, 32], FENCE if C_ is not FENCE else ENGINE, "they said what is it for", 7, 30)) if np.linalg.norm(b) < 1130 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "an engine that went along by itself", "she had her umbrella up", "they said what is it for", "it went past them and it breathed out")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "engine": eye([250, 0, -1750], [150, -130, -680], 46),
    "carriage": eye([-600, 100, -1700], [-270, -160, -640], 44),
    "over": eye([-300, 900, -1800], [0, -200, 0], 60),
}
PARTS = {"nucleus": "Gears", "membrane": "Signals", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silverfish", "Time", 4), ("Harvestman", "Space", 4), ("Corgi", "Mass", 4), ("Hornet", "Charge", 4), ("Poodle", "Mass", 4))]
HIVES = []
