"""Is it still there? I cannot see it. Is it that lump?
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyputitinatubeandthetubegotaway"
SEED = 4014
NAME = "It Was Three Thousand Years Old and It Had Got a Captain"
DESCRIPTION = "It is a stone and it is as tall as a church, and it is in a tin, and it is in the sea. And it was a present, from Egypt, and it was lying down in the sand, and nobody knew how to get it home. And a man made an iron tube and put it round it, like a cigar. And it had got a rudder and a mast and a tiny cabin on the top, and a sail, and they called it Cleopatra. And another ship pulled it along on a rope. And there was a dreadful storm, and it rolled over, and they had to cut the rope. And they looked for it in the morning and it had gone. And they said, well, that is that. And somebody else found it. And it was just bobbing about. And they wanted a lot of money for finding it. And it is by the river in London now, and they put a box underneath, and in the box there are some hairpins and a baby's bottle."
SUBJECT = "Cleopatra's Needle obelisk towed in the iron cylinder ship Cleopatra, 1877, lost in the Bay of Biscay"
ORIGIN = {
    "maker": "a captain, he is very wet",
    "today": "I told them it would roll over, I said",
    "needs": "a longer rope, and a hairpin for the box",
}
TIN, SEA, SHIP = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # that is the tin, it is an iron tube, and the stone is in it, and the core is the middle of the stone
    PT_ = "it was in a tin and it was three thousand years old"; FY = -560; ax = W.unit(P(1, 0.16, 0.1)); 
    e1 = W.unit(np.cross(ax, Z)); e2 = np.cross(ax, e1)
    for s_ in range(-11, 12):
        t = s_ * 88; r = 500 if abs(t) < 520 else 500 * max(0.12, 1 - ((abs(t) - 520) / 520) ** 1.5); k = max(6, round(math.tau * r / 84))
        for n in range(k):
            b = math.tau * (n + 0.5 * (s_ % 2)) / k; d = e1 * math.cos(b) + e2 * math.sin(b); q = ax * t + d * r
            if d[2] < -0.30 and abs(t) < 560 and d[1] > -0.80: continue
            if 495 < np.linalg.norm(q) < 1085: fill(w, q, W.unit(d + ax * (0 if abs(t) < 520 else 0.6 * np.sign(t))), ax, (math.tau * r / k * 0.9, 10, 82), W.BLUE if s_ % 4 == 0 and n % 2 else SHIP if s_ in (-6, 6) else TIN, PT_, 446, 1130)
    PO = "there are birds on it and eyes and a wiggly line for the water"
    for s_ in range(-11, 12):
        t = s_ * 86
        for g in range(-1, 2): q = ax * t + e2 * 0 + Z * -470 * 0 + P(0, -0, 0) + e1 * (-g * 84) * 1.0 - e2 * 0; q = ax * t + W.unit(P(0, 0.1, -1)) * -0 + UP * g * 0 ; break
    for e in (-1, 1): [fill(w, ax * (e * (520 + 84 * m)) + UP * u_ + Z * z_, W.unit(P(0, abs(u_) > abs(z_) and np.sign(u_), abs(z_) >= abs(u_) and np.sign(z_)) if u_ or z_ else P(0, 0, -1)), ax, (100, 15, 79), W.BLUE if m % 2 else SHIP, PO, 446, 1130) for m in range(5) for (u_, z_) in ((0, -120 + 9 * m), (0, 120 - 9 * m), (120 - 9 * m, 0), (-120 + 9 * m, 0))]
    # and there is a little cabin on the top, and a mast and a sail, and there are some men in it and they are not happy
    PC = "and he was the captain of a tin and it had got a cabin"; T = P(120, 590, 0)
    for m in range(3): [fill(w, T + P(x, 60 * m, z), W.unit(P(x if abs(x) == 130 else 0, 0, z if abs(z) == 90 else 0)), UP, (80, 14, 55), W.BLUE if m == 1 and (i % 2) else SHIP, PC, 446, 1130) for i, (x, z) in enumerate(((-86, -90), (0, -90), (86, -90), (-86, 90), (0, 90), (86, 90), (-130, -44), (-130, 44), (130, -44), (130, 44)))]
    [fill(w, T + P((i - 1.5) * 84, 190, (j_ - 1) * 80), UP, Z, (79, 14, 75), W.BLUE if (i + j_) % 4 == 0 else TIN, PC, 446, 1130) for i in range(4) for j_ in range(3)]; M = P(-260, 470, 0); tube(w, [M, M + UP * 480], [22, 16], SHIP, PC, 6, 60, th=12)
    for r_ in range(5): [fill(w, q, W.unit(P(0.12 * (g - 2), 0.1, -1)), UP, (76, 12, 66), W.BLUE if (g + r_) % 4 == 0 else SEA, PC, 446, 1130) for g in range(5) for q in [M + P((g - 2) * 80 * (1 - 0.09 * r_), 130 + 71 * r_, -40 + 30 * math.sin(math.pi * r_ / 4))] if np.linalg.norm(q) < 1085]
    c = T + P(260, -30, -20); man(w, c, UP, P(-0.3, 0, -1), SEA, 1.1, ((0.8, 2.0), (0.8, 2.0)), 0.3, part=PC); hd(c + UP * 216, 30, -Z, W.BLUE, SHIP, PC, False)
    # that is the sea, it is dreadful, it is the Bay of Biscay, and that is the rope, they have cut it
    for i in range(27):
        for j_ in range(27):
            x, z = (i - 13) * 82, (j_ - 13) * 82; y = -640 - 60 * 0 + 110 * math.sin(x / 210 + 0.6) * math.cos(z / 260) + 60 * math.sin(z / 130 + x / 300) - 60; q = P(x, y, z); r = np.linalg.norm(q)
            if 520 < r < 1088:
                nx = -110 / 210 * math.cos(x / 210 + 0.6) * math.cos(z / 260) - 60 / 300 * math.cos(z / 130 + x / 300); nz = 110 / 260 * math.sin(x / 210 + 0.6) * math.sin(z / 260) - 60 / 130 * math.cos(z / 130 + x / 300); n_ = W.unit(P(nx, 1, nz)); fill(w, q, n_, W.unit(Z - n_ * n_[2]), (77, 13, 77), W.BLUE if y > -595 else SEA if (i + 2 * j_) % 4 else SHIP, "there was a dreadful storm and it rolled right over", 446, 1130)
    PR = "they had to cut the rope and it went off all by itself"; S = P(-690, -330, -560); fd = W.unit(P(-1, 0.12, -0.25)); sd = W.unit(np.cross(UP, fd))
    for m in range(6): [fill(w, q, W.unit(sd * e + UP * -0.3), fd, (48, 15, 84), W.BLUE if g == 2 and m % 2 else SHIP, PR, 446, 1130) for g in range(3) for e in (-1, 1) for q in [S + fd * (m - 2.5) * 88 + sd * e * (90 - 12 * abs(m - 2.5) ** 1.5 + 14 * g) + UP * (46 * g - 40)] if 500 < np.linalg.norm(q) < 1085]
    tube(w, [S + UP * 90, S + UP * 260 + fd * 10], [44, 40], SHIP, PR, 8, 60, lambda t, k: W.BLUE if k == 1 else SHIP, th=13); [ball(S + UP * (330 + 60 * g) + fd * -40 * g, P(46 + 14 * g, 36 + 8 * g, 40), W.BLUE if g % 2 else TIN, PR, 16, 13) if np.linalg.norm(S + UP * (330 + 60 * g) + fd * -40 * g) < 1020 else None for g in range(4)]; tube(w, [S - fd * 260, S - fd * 330 - UP * 30, S - fd * 390 - UP * 110], [13, 13, 13], TIN, PR, 5, 44, lambda t, k: W.BLUE if k % 2 else TIN, th=10)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was in a tin and it was three thousand years old", "and he was the captain of a tin and it had got a cabin", "they had to cut the rope and it went off all by itself")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tin": eye([-100, 200, -1950], [0, 20, 0], 84),
    "cabin": eye([500, 850, -1500], [40, 560, 0], 52),
    "ship": eye([-1000, -50, -1650], [-560, -300, -400], 52),
}
PARTS = {"nucleus": "Druse", "membrane": "Signals", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.54},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tursiops", "Mass", 2), ("Eel", "Charge", 2), ("SandDollar", "Time", 4), ("Starfish", "Space", 3), ("Lybia", "Mass", 4))]
HIVES = []
