"""It is a bottle and it was for a moth.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadforgottenthefernanditdidnotmind"
SEED = 3855
NAME = "He Was Waiting for a Moth and He Got a Fern"
DESCRIPTION = "He wanted to see a moth come out so he put the brown case of it in a bottle with a bit of damp earth and he put the lid on. The moth is not in this. He looked in one day and there was a fern coming up and some grass, and he had been trying to grow ferns outside for years and they all died because of the smoke. It rained inside the bottle every night, by itself, and he did not have to do anything. It went on like that for nearly four years. So he made some big glass boxes and they put them on a ship on the deck, and the plants went all the way to Australia and they were fine. After that everybody had one in the front room."
SUBJECT = "Nathaniel Bagshaw Ward's Wardian case, London doctor 1829, sphinx moth chrysalis in a sealed glass bottle, fern and grass sprouting, terrarium, glazed cases on ship decks to Sydney, tea plants"
ORIGIN = {
    "maker": "a doctor in London who had wanted to see a moth",
    "today": "it rains in there every night, by itself",
    "needs": "the lid, so that you do not take it off",
}
FERN, WINDOW, SHIP = W.TEAMS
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
    # it is a very big bottle and it has got a lid on
    prof = [(-800, 330), (-760, 470), (-640, 560), (-400, 610), (0, 620), (300, 600), (500, 520), (620, 380), (700, 270), (800, 240)]
    for i in range(16):
        a = math.tau * (i + 0.5) / 16; d = P(math.cos(a), 0, math.sin(a)); s_ = P(-d[2], 0, d[0])
        for (y0, r0), (y1, r1) in zip(prof, prof[1:]):
            p, q = d * r0 + UP * y0, d * r1 + UP * y1; L = np.linalg.norm(q - p); k = max(1, round(L / 90)); u_ = (q - p) / L; [fill(w, p + u_ * L * (j_ + 0.5) / k, W.unit(np.cross(s_, u_)), u_, (17, 13, L / k * 0.93), W.BLUE if (i + j_) % 2 else WINDOW, "it was only a bottle", 446, 1130) for j_ in range(k) if np.linalg.norm(p + u_ * L * (j_ + 0.5) / k) > 460]
    for (y, R) in ((-640, 566), (-400, 616), (300, 606), (620, 386)): k = round(math.tau * R / 88); [fill(w, P(math.cos(a) * R, y, math.sin(a) * R), P(math.cos(a), 0, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (15, 12, math.tau * R / k * 0.72), W.BLUE, "it was only a bottle", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5) / k]]
    for m in range(4): R = (262, 288, 288, 250)[m]; [fill(w, P(math.cos(a) * R, 820 + 44 * m, math.sin(a) * R), P(math.cos(a), 0, math.sin(a)), UP, (math.tau * R / 24 * 0.92, 15, 42), W.BLUE if m == 1 and n % 2 else SHIP, "you put the lid on and you leave it", 446, 1130) for n in range(24) for a in [math.tau * n / 24]]
    for r in range(3): R = 45 + 82 * r; k = max(5, round(math.tau * R / 70)); [fill(w, P(math.cos(a) * R, 990, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (74, 11, math.tau * R / k * 0.9), SHIP, "you put the lid on and you leave it", 446, 1130) for n in range(k) for a in [math.tau * n / k]]
    # there is the earth, and then there was a fern
    for r in range(6):
        R = 60 + 88 * r; k = max(6, round(math.tau * R / 78)); [fill(w, P(math.cos(a) * R, -668 + 26 * math.sin(3 * a + r) - 12 * (r == 5), math.sin(a) * R), W.unit(P(0.25 * math.cos(3 * a), 1, 0.25 * math.sin(3 * a))), P(-math.sin(a), 0, math.cos(a)), (76, 17, math.tau * R / k * 0.88), W.BLUE if (n * 3 + r) % 8 == 0 else SHIP, "a bit of damp earth", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k]]
    for i in range(11):
        a = math.tau * i / 11 + 0.14; d = P(math.cos(a), 0, math.sin(a)); s_ = P(-d[2], 0, d[0]); H = 830 + 260 * ((i * 0.618) % 1); pts = []
        for j_ in range(20): t = j_ / 19; cr = max(t - 0.72, 0) / 0.28; pts.append(d * (110 + 400 * math.sin(min(t, 0.72) / 0.72 * math.pi / 2) - 90 * math.sin(cr * math.pi * 1.1)) + UP * (-650 + H * min(t / 0.72, 1) * 0.80 + 105 * math.sin(cr * math.pi * 1.05)) + s_ * 60 * math.sin(3 * t))
        for j_ in range(19):
            p, q = pts[j_], pts[j_ + 1]; L = np.linalg.norm(q - p); u_ = (q - p) / L; n_ = W.unit(np.cross(s_, u_)); m = (p + q) / 2; t = (j_ + 0.5) / 19
            if np.linalg.norm(m) < 455 or np.linalg.norm(m) > 1100: continue
            fill(w, m, n_, u_, (15, 13, L * 0.92), FERN, "there was a fern coming up", 446, 1130)
            wd = 132 * math.sin(math.pi * min(1, 0.18 + t * 0.95)) ** 0.8 * (1 - 0.5 * t)
            if j_ > 1 and wd > 22: [fill(w, m + s_ * e * (14 + wd * 0.5) + u_ * wd * 0.16, W.unit(n_ + s_ * e * 0.35), W.unit(s_ * e + u_ * 0.45), (min(L * 0.74, 34), 9, wd), W.BLUE if j_ % 6 == 0 else FERN, "there was a fern coming up", 446, 1130) for e in (-1, 1)]
    for i in range(26): a = i * W.GOLDEN; r_ = 160 + 330 * ((i * 0.7549) % 1); b0 = P(math.cos(a) * r_, -640, math.sin(a) * r_); H = 70 + 80 * ((i * 0.618) % 1); [fill(w, b0 + UP * H * (j_ + 0.5) / 2 + P(math.cos(a), 0, math.sin(a)) * 12 * j_, P(math.cos(a), 0, math.sin(a)), W.unit(UP + P(math.cos(a), 0, math.sin(a)) * 0.3 * j_), (15 - 4 * j_, 9, H / 2 * 0.9), FERN, "and some grass", 446, 1130) for j_ in range(2) if np.linalg.norm(b0 + UP * H * (j_ + 0.5) / 2) > 460]
    # it is on the window sill, and that is all chimneys out there
    FY = -845
    for r in range(6):
        for i in range(19): x, z = -855 + 95 * i, -470 + 95 * r; q = P(x, FY, z); (fill(w, q, UP, X, (88, 12, 89), W.BLUE if (i + r) % 7 == 0 else WINDOW, "it was on the window sill", 446, 1130) if np.linalg.norm(q) < 1115 else None)
    for i in range(7):
        x = (-900, -790, -700, 700, 790, 890, 960)[i]; H = (520, 700, 430, 600, 760, 480, 380)[i]; b0 = P(x, -520, 260); [fill(w, b0 + UP * 64 * (m + 0.5), -Z, X, (59, 40, 62), W.BLUE if m == int(H // 64) - 1 else WINDOW, "outside they all died because of the smoke", 446, 1130) for m in range(int(H // 64)) if np.linalg.norm(b0 + UP * 64 * (m + 0.5)) < 1095]
        for m in range(5): t = m / 4; q = b0 + UP * (H + 40 + 210 * t) + P(70 * t * t * (1 if x > 0 else -1) * -1, 0, 0); (ball(q, P(26 + 24 * t, 22 + 16 * t, 24), W.BLUE if m % 2 else SHIP, "outside they all died because of the smoke", 25, 10) if np.linalg.norm(q) < 1050 else None)
    # he had only come to look at the moth
    c = P(-690, FY + 8, -470); f = W.unit(P(0.85, 0, 0.1)); man(w, c, UP, f, SHIP, 1.55, ((1.0, 1.4), (0.7, 1.7)), 0.2, part="he had come to see the moth"); hd(c + UP * 304, 44, f, W.BLUE, SHIP, "he had come to see the moth", False); [fill(w, c + UP * (352 + 26 * m), UP, f, (66 if m else 104, 24, 66 if m else 104), SHIP, "he had come to see the moth", 446, 1130) for m in range(3)]
    # and they went to Australia in glass boxes, on a ship
    c = P(560, FY + 60, -500); [fill(w, c + X * (i - 3) * 72 + UP * (30 * m + 0.9 * (i - 3) ** 2 * 3) - Z * s_ * (92 - 5 * (i - 3) ** 2 - 18 * (1 - m)), W.unit(P(0, -0.3, -s_)), X, (29, 12, 68), W.BLUE if m == 1 and i % 2 else SHIP, "they went all the way to Australia and they were fine", 446, 1130) for i in range(7) for m in range(2) for s_ in (-1, 1)]
    for i in range(3):
        b0 = c + P(-120 + 120 * i, 74, 0); [rod(b0 + P(e * 42, 0, g * 40), b0 + P(e * 42, 70, g * 40), 11, WINDOW, "they went all the way to Australia and they were fine", 64) for e in (-1, 1) for g in (-1, 1)]; [fill(w, b0 + P(e * 24, 92, 0), W.unit(P(e * 0.8, 1, 0)), Z, (56, 9, 98), W.BLUE, "they went all the way to Australia and they were fine", 446, 1130) for e in (-1, 1)]; [fill(w, b0 + P(-20 + 20 * j_, 34, 0), -Z, W.unit(P(0.4 * (j_ - 1), 1, 0)), (14, 11, 54), FERN, "they went all the way to Australia and they were fine", 446, 1130) for j_ in range(3)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had come to see the moth", "they went all the way to Australia and they were fine", "you put the lid on and you leave it", "and some grass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bottle": eye([0, 150, -1950], [0, 30, 0], 66),
    "doctor": eye([-900, -300, -1600], [-350, -480, -200], 46),
    "ship": eye([450, -450, -1500], [500, -740, -450], 40),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Climbers", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Sunflower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Enhydra", "Space", 4), ("OrchidMantis", "Time", 4), ("LeafInsect", "Charge", 4), ("HorseshoeCrab", "Mass", 4), ("Brittlestar", "Time", 4))]
HIVES = []
