"""It is ever so heavy. No, the bag. Well, both.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "theywereinthepubandhesaididcancarrymorethanyou"
SEED = 4054
NAME = "You Must Not Put It Down, Not Even to Be Sick"
DESCRIPTION = "It is a hill and there is a man running up it, and he has got a whole sack of coal on his neck, and his face is all black. And there were two coalmen and they were in the pub, and one of them said, you do look tired. And the other one said, I am as fit as you are, let us have a race and we will see who is the fittest. And a third man was listening and he said, let us do something on Easter Monday, and it will be this. And so they did. And it is eight stone, that is the same as your mummy. And it is nearly a mile and it is all uphill, and it starts at one pub and it ends at the maypole. And you must run. And the last bit is the steepest and there is a man in the middle of the road who falls over every year. And there is a lady in it who won eleven times. And you get your name in a very big book for records. And you can keep the coal, no you can not."
SUBJECT = "World Coal Carrying Championships, Gawthorpe near Ossett Yorkshire, Beehive Inn 1963, maypole green"
ORIGIN = {
    "maker": "the pub, that is the other end, it is downhill",
    "today": "no puff, no, no puff, do not, talk, to me",
    "needs": "a bath, and then another pint, and then a bath",
}
HILL, COAL, POLE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # that is the hill, it goes all the way round the core and up, it is a road, and there is a maypole at the top
    PH = "it is nearly a mile and it is all uphill"; FY = -800
    N = 54
    def rd(t): a = math.radians(-112 + 322 * t); return P(math.cos(a) * 790, -690 + 1100 * t ** 1.15, math.sin(a) * 790)
    for i in range(N):
        t = (i + 0.5) / N; c = rd(t); r_ = W.unit(P(c[0], 0, c[2])); d = W.unit(rd(t + 0.004) - rd(t - 0.004)); L = np.linalg.norm(rd(t + 0.5 / N) - rd(t - 0.5 / N)); up = W.unit(np.cross(d, r_)); up = up if up[1] > 0 else -up
        for g in range(4): q = c + r_ * (g - 1.5) * 74; fill(w, q, up, d, (69, 14, L * 0.92 * (1 + 0.09 * (g - 1.5))), W.BLUE if (g in (1, 2) and i % 6 == 0) else HILL if g in (0, 3) else HILL if (i + g) % 2 else COAL, PH, 446, 1130) if 505 < np.linalg.norm(q) < 1085 else None
        for e in (-1, 1): q = c + r_ * e * 164 - UP * 28; fill(w, q, r_ * e, d, (54, 13, L * 0.9), W.BLUE if i % 9 == 0 else HILL, PH, 446, 1130) if 505 < np.linalg.norm(q) < 1085 and i % 2 == 0 else None
    # those are the men, they are running, they have got a whole sack on their necks and their faces are all black
    def runner(t, C, k, side, nm):
        c = rd(t); r_ = W.unit(P(c[0], 0, c[2])); d = W.unit(rd(t + 0.004) - rd(t - 0.004)); f = W.unit(P(d[0], 0, d[2])); c = c + r_ * side + UP * 18; up = W.unit(UP + f * 0.32); man(w, c, up, f, C, k, ((0.4, 2.0), (0.4, 2.0)), 0.6, part=nm); h = c + up * k * 196; hd(h, 27 * k, f, W.BLUE, COAL, nm, False); s = P(-f[2], 0, f[0]); b0 = c + up * k * 176 - f * k * 48
        for m in range(5): u_ = (m - 2) * k * 34; R = k * (34 - 5 * abs(m - 2)); [fill(w, b0 + s * u_ + (f * math.cos(b) + up * math.sin(b)) * R, f * math.cos(b) + up * math.sin(b), s, (math.tau * R / 6 * 0.86, 13, k * 31), W.BLUE if (n + m) % 6 == 0 else COAL if C != COAL else POLE, nm, 446, 1130) for n in range(6) for b in [math.tau * (n + 0.5 * (m % 2)) / 6]]
    PM = "he said I am as fit as you are and he was not"
    runner(0.03, POLE, 1.8, 0, PM); runner(0.17, COAL, 1.8, 20, "and that is the other one and he had got a whole sack")
    for (i, t) in enumerate((0.30, 0.41, 0.52, 0.63, 0.74, 0.85, 0.95)): runner(t, (POLE, COAL)[i % 2], 1.5, (-30, 30)[i % 2], "there are lots of them now and one fell over")
    # that is the maypole, it is at the top, and it has got ribbons, and there is a man with a very big book
    PP = "that is the maypole and you have to touch it with your bag"; e_ = rd(0.93); base = P(e_[0] * 0.62, e_[1] + 20, e_[2] * 0.62); base = P(0, 520, -160)
    for m in range(7): [fill(w, base + UP * (30 + 82 * m) + P(math.cos(b), 0, math.sin(b)) * 30, P(math.cos(b), 0, math.sin(b)), UP, (40, 12, 78), W.BLUE if (m + n) % 2 else POLE, PP, 446, 1130) for n in range(5) for b in [math.tau * n / 5]] if np.linalg.norm(base + UP * (70 + 82 * m)) < 1080 else None
    for n in range(10):
        b = math.tau * n / 10; a_ = P(0, 1010, -160); z_ = P(math.cos(b) * 520, 560, -160 * 0.4 + math.sin(b) * 520)
        for g in range(7): t = (g + 0.5) / 7; q = a_ + (z_ - a_) * t - UP * 110 * math.sin(math.pi * t); q2 = a_ + (z_ - a_) * (t + 0.07) - UP * 110 * math.sin(math.pi * (t + 0.07)); d = W.unit(q2 - q); nn = W.unit(np.cross(d, P(-math.sin(b), 0, math.cos(b)))); fill(w, q, nn, d, (38, 12, 84), (POLE, HILL, W.BLUE)[n % 3], PP, 446, 1130) if 505 < np.linalg.norm(q) < 1080 else None
    disc(P(0, 1030, -160), UP, 60, COAL, PP, 24, 13) if False else None
    # and that is where they started, it is the pub, and there is a big heap of coal
    PC = "that is all the coal and you can not keep it"
    for i in range(70): a = i * W.GOLDEN; t = i / 70; r = 340 * math.sqrt(t); q = P(math.cos(a) * r - 60, FY + 40 + 250 * (1 - r / 340), math.sin(a) * r + 160); d = W.unit(P(math.cos(a), 1.2, math.sin(a))); fill(w, q, d, W.unit(P(math.sin(3 * i), 0, math.cos(3 * i)) - d * float(np.dot(P(math.sin(3 * i), 0, math.cos(3 * i)), d))), (64, 34, 64), W.BLUE if i % 9 == 0 else COAL, PC, 446, 1130) if np.linalg.norm(q) > 530 else None

    floors.lay(w, "furrows", FY - 6, "that is Yorkshire and it is all like that", POLE, COAL)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he said I am as fit as you are and he was not", "and that is the other one and he had got a whole sack", "that is the maypole and you have to touch it with your bag")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hill": eye([-60, 180, -1950], [0, 40, 0], 86),
    "runner": eye([-500, -250, -1950], [-250, -480, -720], 44),
    "maypole": eye([600, 900, -1550], [0, 640, -100], 56),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Climbers", "cytoplasm": ("Ash", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Gentian", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "PixieCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Platypus", "Mass", 1), ("Pachycephalosaurus", "Time", 2), ("Manis", "Charge", 4), ("Tiger", "Space", 2), ("Dimetrodon", "Time", 2))]
HIVES = []
