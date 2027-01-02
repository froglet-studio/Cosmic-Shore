"""Nice day for it. Is this France? No, dear. This is Kent.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesatinhisbathandherowedittofrance"
SEED = 4098
NAME = "The Taps Were Still On It and So Was the Plug"
DESCRIPTION = "It is a bath and there is a man in it and he is rowing, and it is the sea. And he had a bath, it was a proper one, it was copper, and it had got a plug, and he said, I am going to row this to France. And everybody said, you can not. And he had a lot of barrels tied on to the sides. And he had two oars. And he went and it was wavy, and the French navy came, and they said, you can not be in a bath. And they towed him in. And he went back and he did it again, and he had a shower in it with a curtain, and it took him nine hours. And he took it to London. And he rowed it up the river. And there were very big ships, and they had to ask who had to get out of the way, and there was a rule, and it was him, it was the bath. And somebody waved from the bridge. And he had got a duck. And when he got home his wife said, where have you been? And he said, I have been in the bath. And she said, you have been a long time. And that is a joke and everybody says it."
SUBJECT = "A comedian rows a bathtub across the English Channel 2005, Thomas Crapper copper bath"
ORIGIN = {
    "maker": "the soap, it has gone, it is in Belgium",
    "today": "row, row, bail, row, no, dear, this is Kent",
    "needs": "a longer plug chain, and a warmer sea",
}
BATH, WAVE, SHIP = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # that is the bath, it is a big one, the core is the bubbles, and it has got feet, and those are the taps
    PB = "that is the bath and it has still got the taps on"; FY = -800
    for r in range(6):
        y = -470 + 92 * r; s_ = 0.80 + 0.055 * r
        k = 38
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; X_, Z_ = math.cos(a) * 900 * s_, math.sin(a) * 610 * s_; q = P(X_, y, Z_); n_ = W.unit(P(math.cos(a) / 900, -0.0004, math.sin(a) / 610)); al = W.unit(P(-math.sin(a) * 900, 0, math.cos(a) * 610)); L = math.tau / k * math.hypot(math.sin(a) * 900, math.cos(a) * 610) * s_
            if 505 < np.linalg.norm(q) < 1085: fill(w, q, n_, al, (87, 10, L * 0.9), W.BLUE if (n + 2 * r) % 13 == 0 else BATH, PB, 446, 1130)
    for n in range(44): a = math.tau * n / 44; q = P(math.cos(a) * 985, 80, math.sin(a) * 700); al = W.unit(P(-math.sin(a) * 985, 0, math.cos(a) * 700)); L = math.tau / 44 * math.hypot(math.sin(a) * 985, math.cos(a) * 700); fill(w, q, UP, al, (76, 34, L * 0.9), W.BLUE if n % 5 == 0 else BATH, PB, 446, 1130)
    for e in (-1, 1): tube(w, [P(760, 120, e * 90), P(770, 260, e * 90), P(720, 330, e * 90), P(640, 330, e * 90), P(610, 270, e * 90)], [34, 32, 30, 28, 30], SHIP, "and those are the taps and that one is hot", 7, 48, lambda t, k: W.BLUE if k == 0 else SHIP, th=11); [fill(w, P(770 + dx * 52, 372, e * 90 + dz * 52), UP, X if dx else Z, (30, 22, 48), W.BLUE if e > 0 else SHIP, "and those are the taps and that one is hot", 446, 1130) for (dx, dz) in ((-1, 0), (1, 0), (0, 1), (0, -1))]
    for (j, d) in enumerate(W.fibonacci(90)):
        if d[1] < 0.05: continue
        q = d * P(620, 540, 540) * (0.98 + 0.22 * ((j * 0.7549) % 1)); R_ = 34 + 40 * ((j * 0.5698) % 1)
        if (d[2] < -0.5 and d[1] < 0.55): continue
        ball(q, P(R_, R_, R_), W.BLUE if j % 3 == 0 else WAVE, "those are the bubbles and they are all his", 30, 10) if 505 + R_ < np.linalg.norm(q) < 1060 else None
    # that is him, he has got two oars, he is wearing a shower hat, and that is the duck
    PM = "that is him and he is only having a bath"; c = P(-430, 130, -330); f = W.unit(P(-0.8, 0, -0.6)); sit(w, c, f, WAVE, 2.4, ((0.9, 1.0), (0.9, 1.0)), PM); hd(c + UP * 293, 66, f, W.BLUE, SHIP, PM, False); s = W.unit(P(-f[2], 0, f[0])); ball(c + UP * 340, P(76, 50, 76), SHIP, PM, 34, 12)
    for (x0, zz) in ((-300, -1), (-300, 1)):
        a_, b_ = P(x0, 190, zz * 560), P(x0 - 110, -640, zz * 850); d = W.unit(b_ - a_); L = np.linalg.norm(b_ - a_); [fill(w, a_ + d * L * (g + 0.5) / 11, W.unit(np.cross(d, X)), d, (24 if g < 8 else 96, 22 if g < 8 else 16, L / 11 * 0.9), W.BLUE if g % 4 == 0 else SHIP, "those are the oars and he has got a blister", 446, 1130) for g in range(11)]
    q = P(330, 150, -640); ball(q, P(84, 56, 62), SHIP, "and that is the duck and it is the captain", 26, 12); ball(q + P(-62, 86, 0), P(44, 42, 42), SHIP, "and that is the duck and it is the captain", 18, 11); fill(w, q + P(-120, 80, 0), UP, X, (32, 14, 40), W.BLUE, "and that is the duck and it is the captain", 446, 1130)
    # that is a very big ship, it has got to get out of the way, and that is the sea, it is bumpy
    PS = "that is a very big ship and it has to go round him"
    for i in range(13): x = -600 + 100 * i; [fill(w, P(x + 30 * m, -330 + 92 * m, 830 - 10 * abs(i - 6)), Z, X, (86, 16, 94), W.BLUE if (i + m) % 6 == 0 else SHIP if m < 3 else WAVE, PS, 446, 1130) for m in range(7 if 3 < i < 9 else 4) if np.linalg.norm(P(x + 30 * m, -330 + 92 * m, 830)) < 1085]
    for m in range(3): [fill(w, P(-120 + 220 * u_ + math.cos(b) * 58, 330 + 88 * m, 800 + math.sin(b) * 58), P(math.cos(b), 0, math.sin(b)), UP, (56, 13, 82), W.BLUE if m == 1 else SHIP, PS, 446, 1130) for u_ in range(2) for n in range(6) for b in [math.tau * n / 6] if np.linalg.norm(P(-120 + 220 * u_, 330 + 88 * m, 800)) < 1030]
    for i in range(21):
        for j in range(21):
            x, z = (i - 10) * 98, (j - 10) * 98; y = FY + 70 + 46 * math.sin(x / 170 + z / 260) + 30 * math.sin(z / 130 - x / 300); q = P(x, y, z)
            if np.linalg.norm(q) < 1090: fill(w, q, W.unit(P(-0.27 * math.cos(x / 170 + z / 260), 1, -0.18 * math.cos(x / 170 + z / 260) - 0.23 * math.cos(z / 130 - x / 300))), X, (90, 12, 88), W.BLUE if y > FY + 125 else WAVE if (i // 2 + j) % 3 else BATH, "that is the sea and it is a bit cold for a bath", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is him and he is only having a bath", "that is the bath and it has still got the taps on", "and that is the duck and it is the captain")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bath": eye([-60, 330, -1950], [0, -20, 0], 90),
    "him": eye([-800, 350, -1650], [-420, 200, -330], 44),
    "duck": eye([500, 300, -1900], [330, 120, -600], 40),
}
PARTS = {"nucleus": "Molecule", "membrane": "Signals", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gharial", "Time", 2), ("Triops", "Charge", 4), ("Betta", "Mass", 4), ("Anhinga", "Space", 4), ("Paddlefish", "Charge", 4))]
HIVES = []
