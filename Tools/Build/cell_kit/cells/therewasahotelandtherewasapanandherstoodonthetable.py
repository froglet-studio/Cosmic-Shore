"""It is a tart and it is the wrong way up.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewasahotelandtherewasapanandherstoodonthetable"
SEED = 3681
NAME = "She Dropped It and She Said That Is How We Do It Here"
DESCRIPTION = "There were two sisters and they had a hotel, and it was over the road from the station. And one of them did the talking, and the other one did the cooking. And it was the first day of the hunting, and everybody was hungry, and they had all still got their boots on. And she was behind. And she had put the apples in the pan with the butter and the sugar, and she had forgotten to put the pastry under. And there was a smell. And she looked at it, and it had gone brown, and it had gone too brown. And there were thirty people. And she did not say anything. And she got the pastry, and she put it on the top, like a hat, and she put it back in. And then she had to get it out. And she put a plate on it, and she shut her eyes, and she turned the whole thing over. And there was a noise. And she took off the pan. And it was all the apples, and they were standing up in a ring, and they were shiny, and it was like a church window. And her sister took it in. And she said, it is a speciality. And they had three more. And a man came from a very smart place in Paris and he pretended to be the gardener. And she sacked him for being no good, but he had got it by then."
SUBJECT = "The tarte Tatin, the upside-down caramelised apple tart made by accident by Stephanie Tatin at the Hotel Tatin in Lamotte-Beuvron in the 1880s, run with her sister Caroline."
ORIGIN = {
    "maker": "her sister, who did the talking",
    "today": "she has shut her eyes and turned it over",
    "needs": "the man who is pretending to be a gardener",
}
APPLES, PAN, SISTERS = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # and it was all the apples, and they were standing up in a ring, and it was like a church window: it leans up and faces you, the core is the middle of it
    ax_ = W.unit(P(0, 0.34, -1)); u_, v_ = X, W.unit(np.cross(ax_, X)); v_ = v_ if v_[1] > 0 else -v_
    for ring, (R, k, sz) in enumerate(((560, 17, 86), (740, 23, 92), (905, 28, 92))):
        for n in range(k):
            q = math.tau * n / k + 0.09 * ring; o = u_ * math.cos(q) + v_ * math.sin(q); t = -u_ * math.sin(q) + v_ * math.cos(q); c = o * R + ax_ * (60 - 0.00006 * R * R)
            for m in range(5):
                g = (m - 2) * 0.50; dr = W.unit(ax_ * math.cos(g) + t * math.sin(g)); p = c + dr * sz * 0.80; Wd = sz * 1.62 * (1 - 0.10 * abs(m - 2))
                for s_ in (-1, 1): pp = p + o * Wd * 0.25 * s_; (fill(w, pp, W.unit(dr + o * 0.32 * s_), t, (Wd * 0.47, 15, sz * 0.42), W.BLUE if m == 2 and s_ > 0 else SISTERS if (n % 4 == 0 and m in (1, 3)) else APPLES, "it was all the apples and they were standing up in a ring", 446, 1130) if 455 < np.linalg.norm(pp) < 1120 else None)
    # she had put the pastry on the top like a hat, and now it is underneath
    for r in range(5):
        R = 520 + 112 * r; k = round(math.tau * R / 116); [fill(w, (u_ * math.cos(q) + v_ * math.sin(q)) * R - ax_ * (70 - 6 * (z_ % 2)), ax_, u_ * math.cos(q) + v_ * math.sin(q), (math.tau * R / k * 0.92, 13, 105), W.BLUE if (z_ + r) % 6 == 0 else PAN if (z_ // 2 + r) % 2 else SISTERS, "she put the pastry on the top like a hat", 446, 1130) for z_ in range(k) for q in [math.tau * z_ / k] if 500 < np.linalg.norm((u_ * math.cos(q) + v_ * math.sin(q)) * R - ax_ * 70) < 1090]
    # she took off the pan: it is up in the air, and it is dripping
    pc = P(-420, 860, -330); pn = W.unit(P(0.25, 0.75, 0.55)); a1, a2 = W.tangent_pair(pn); [fill(w, pc + (a1 * math.cos(q) + a2 * math.sin(q)) * R, pn, a1 * math.cos(q) + a2 * math.sin(q), (math.tau * R / k * 0.92, 14, 56), W.BLUE if R == 212 else PAN, "she turned the whole thing over and there was a noise", 446, 1130) for R, k in ((36, 6), (94, 10), (152, 15), (212, 20)) for z_ in range(k) for q in [math.tau * z_ / k] if np.linalg.norm(pc + (a1 * math.cos(q) + a2 * math.sin(q)) * R) < 1120]; [fill(w, pc + (a1 * math.cos(q) + a2 * math.sin(q)) * 246 - pn * 36, a1 * math.cos(q) + a2 * math.sin(q), pn, (math.tau * 246 / 22 * 0.92, 13, 72), PAN, "she turned the whole thing over and there was a noise", 446, 1130) for z_ in range(22) for q in [math.tau * z_ / 22] if np.linalg.norm(pc + (a1 * math.cos(q) + a2 * math.sin(q)) * 246) < 1120]
    hd_ = W.unit(P(1, 0.0, -0.45)); [fill(w, pc + hd_ * (290 + 62 * m) - UP * 10 * m, UP, hd_, (44, 26, 58), W.BLUE if m == 4 else PAN, "she turned the whole thing over and there was a noise", 446, 1130) for m in range(6) if np.linalg.norm(pc + hd_ * (290 + 62 * m)) < 1120]
    # the two of them: one has got her eyes shut, and the other one is doing the talking, and they have all still got their boots on
    for e, D_ in ((-1, SISTERS), (1, PAN)):
        b = P(250 * e - 40, -800, -560); f = P(0.35 * -e, 0, -1); [fill(w, b + UP * (26 + 52 * m) + P(math.cos(q), 0, math.sin(q)) * (104 - 13 * m), W.unit(P(math.cos(q), 0.25, math.sin(q))), UP, (math.tau * (104 - 13 * m) / 10 * 0.92, 13, 50), W.BLUE if (m == 0 or math.sin(q) < -0.7) else D_, "her sister took it in and she said it is a speciality", 446, 1130) for m in range(6) for q in [math.tau * z_ / 10 for z_ in range(10)]]; h = b + UP * 382; hd(h, 58, f, W.BLUE, APPLES, "her sister took it in and she said it is a speciality"); ball(h + UP * 68, 30, APPLES, "her sister took it in and she said it is a speciality", 20, 12); [rod(b + UP * 296 + X * 58 * s_, b + UP * (250 if e < 0 else 380) + X * 120 * s_ + f * 90, 24, D_, "her sister took it in and she said it is a speciality", 38, 3) for s_ in (-1, 1)]
    tb = P(-40, -520, -720); disc(tb, W.unit(P(0, 1, -0.3)), 92, W.BLUE, "her sister took it in and she said it is a speciality", 34, 13); [ball(tb + P(math.cos(q), 0.1, math.sin(q)) * 58 + UP * 26, 24, APPLES, "her sister took it in and she said it is a speciality", 19, 11) for q in [math.tau * z_ / 6 for z_ in range(6)]]
    for n in range(9): a = math.radians(196 + 148 * n / 8); b = P(math.cos(a) * 900, -520, math.sin(a) * 900); man(w, b, UP, W.unit(-b * P(1, 0, 1)), (PAN, SISTERS)[n % 2], 0.82, ((0.6, 1.0), (1.5, 1.5)), 0.0, part="there were thirty people and they had still got their boots on") if abs(math.cos(a)) > 0.55 else None; hd(b + UP * 160, 30, W.unit(-b * P(1, 0, 1)), W.BLUE, (APPLES, PAN)[n % 2], "there were thirty people and they had still got their boots on") if abs(math.cos(a)) > 0.55 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "her sister took it in and she said it is a speciality", "she turned the whole thing over and there was a noise", "there were thirty people and they had still got their boots on", "it was all the apples and they were standing up in a ring")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tart": eye([0, 120, -2050], [0, 20, 0], 86),
    "sisters": eye([80, -260, -1750], [0, -480, -300], 58),
    "pan": eye([700, 1000, -1250], [-60, 160, 0], 76),
}
PARTS = {"nucleus": "Druse", "membrane": "Gaslights", "cytoplasm": ("Spore", "even"), "sky": "Attic"}
FLORA = [
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Dahlia", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hops", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Squirrel", "Space", 2), ("Mouse", "Mass", 4), ("Goose", "Time", 5), ("Weevil", "Charge", 4), ("Poodle", "Charge", 4))]
HIVES = []
