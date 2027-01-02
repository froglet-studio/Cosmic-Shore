"""It is a roof and there is a man coming out of it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theceilingwasmadeoflead"
SEED = 3447
NAME = "He Had Told the Monk That It Was an Angel Coming"
DESCRIPTION = "It was the best prison there was, it was in the roof of the palace, and the roof was made of lead. And in the summer you cooked. And they did not tell him what he had done, and he thought that it was probably the books. And he found an iron bolt when they let him walk about. And he made a hole in the floor, and it took him for ever, and he kept it under his chair. And the day before he was going, they came in, and they were all smiling. They had got him a nicer room. So then he had to do it all again. And there was a monk upstairs, and they were sending each other books. And he sent him the bolt in a big Bible, with a plate of pasta on the top, so that everybody would look at the pasta. And the monk made a hole from the other side. And they got out, and they were on the roof, and it was foggy, and it was wet, and it was all slippy. And they got in at another window. And then they could not get out of the front door. So he put his good hat on, and he stood at the window. And the man thought that he had been locked in after a party. And he let him out."
SUBJECT = "Giacomo Casanova escapes from the Piombi, the Leads, under the lead roof of the Doge's Palace in Venice in 1756 with the monk Marino Balbi, the iron spike hidden in a Bible under a dish of macaroni, the gondola."
ORIGIN = {
    "maker": "a hundred and fifty years of doges, and one plumber",
    "today": "he has got one leg out and it is foggy",
    "needs": "somebody downstairs who has got the key",
}
CITY, LEAD, MAN = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    nr = W.unit(P(0, 0.62, -0.78)); up = W.unit(P(0, 0.78, 0.62))             # the roof was made of lead
    for i in range(-12, 13):
        for j in range(-13, 9):
            p = X * (i * 80 + 40 * (j % 2)) + up * (j * 80) - nr * (40 + 26 * abs(i / 12) ** 2)
            hx, hy = abs(p[0]) / 455, abs(j * 80) / 440
            if max(hx, hy) < 1 or not 452 < np.linalg.norm(p) < 1095: continue
            fill(w, p, nr, X, (77, 24, 77), W.BLUE if i % 6 == 0 or (i * 7 + j * 3) % 31 == 0 else LEAD, "the roof was made of lead", 446, 1130)
    for i in range(-5, 6):                                                    # and he made a hole
        for g in (-1, 1):
            [fill(w, q - nr * (30 + 72 * h), -d_ * 1.0, along, (76, 22, 70), W.BLUE if (i + h) % 4 == 0 else CITY, "and he made a hole", 446, 1130) for q, d_, along in ((X * i * 82 + up * g * 462, up * g, X), (up * i * 82 + X * g * 478, X * g, up)) for h in range(5) if 455 < np.linalg.norm(q - nr * (30 + 72 * h)) < 1090]
        for g in (-1, 1): [fill(w, q + nr * (34 + 14 * math.sin(i * 2.3 + g)), nr, along, (62 + 18 * math.sin(i * 1.7), 40, 70), W.BLUE if i % 3 == 0 else LEAD, "and he made a hole", 446, 1130) for q, along in ((X * i * 88 + up * g * 500, X), (up * i * 84 + X * g * 520, up)) if np.linalg.norm(q + nr * 34) > 455]
    b = up * 505 + X * -170 + nr * 70                                         # and they got out
    man(w, up * -330 + X * 590 + nr * 40, W.unit(UP + nr * 0.3), W.unit(P(0.5, 0, -1)), MAN, 2.6, ((1.2, 2.2), (1.3, 1.6)), 0.9, hat=W.BLUE, part="and they got out"); hb = up * -330 + X * 590 + nr * 40 + W.unit(UP + nr * 0.3) * 520; [tube(w, [hb, hb + P(70 * v, 60, 30), hb + P(150 * v, 110 + 30 * v, 50), hb + P(210 * v, 60, 60)], [30, 34, 30, 10], W.BLUE if v < 0 else CITY, "he put his good hat on", 7, 38, lambda t, k: W.BLUE if k % 2 else MAN) for v in (-1, 1) if np.linalg.norm(hb) < 1000]
    mk_ = X * -640 + up * -260 + nr * 40; tube(w, [mk_, mk_ + UP * 130, mk_ + UP * 260, mk_ + UP * 340], [140, 120, 92, 56], CITY, "there was a monk upstairs", 14, 48, lambda t, k: W.BLUE if k == 2 else CITY); ball(mk_ + UP * 400, 70, MAN, "there was a monk upstairs", 27, 13, lambda q: W.BLUE if abs(q[1] - 0.45) < 0.15 else CITY if q[1] > 0.6 else MAN); [fill(w, mk_ + P(170 + 40 * x, 200 + 0 * x, -130 + 44 * z), UP, X, (40, 26, 40), MAN if abs(x) < 2 else W.BLUE, "a big Bible, with a plate of pasta on the top", 446, 1130) for x in (-2, -1, 0, 1, 2) for z in (-1, 0, 1)]; [ball(mk_ + P(170 + 60 * math.cos(q), 236 + 12 * (n % 3), -130 + 40 * math.sin(q)), 17, W.BLUE if n % 2 else CITY, "a big Bible, with a plate of pasta on the top", 13, 10) for n, q in enumerate([1.1 * z for z in range(9)])]
    for n in range(3): c = X * (-560 + 560 * n) + up * 700 - nr * 10; rows(c, (150, 190, 150), 54, 15, "it was in the roof of the palace", lambda q, m, i: W.BLUE if m % 4 == 0 else CITY, lambda q: q[1] > -0.2 and np.linalg.norm(c + q * 160) < 1080); rod(c + UP * 190, c + UP * 300, 20, MAN, "it was in the roof of the palace", 36) if np.linalg.norm(c + UP * 290) < 1090 else None
    rp = [X * 330 + up * -560 + nr * 50, X * 420 + up * -700 + nr * 30, P(470, -860, -480), P(420, -960, -330)]; [rod(rp[i], rp[i + 1], 20, W.BLUE, "it was all slippy", 38, 3) for i in range(2)]
    for x in range(-12, 13):                                                  # you could see the water from there
        for z in range(-12, 4): h_ = math.sin(x * 0.7 + z * 0.4); p = P(x * 84, -940 + 14 * h_, z * 84); fill(w, p, UP, X, (81, 20, 81), W.BLUE if h_ > 0.9 else MAN, "it was foggy, and it was wet", 446, 1130) if np.linalg.norm(p) < 1090 else None
    for n in range(2): g_ = P(-250 + 470 * n, -850, -600 + 60 * n); [fill(w, g_ + P(48 * x, 10 + 2.4 * x * x * abs(x) * 0.6, 26 * v), P(0, 0.3, v), X, (40, 13, 47), W.BLUE if abs(x) == 4 else MAN if n else CITY, "it was foggy, and it was wet", 446, 1130) for x in range(-4, 5) for v in (-1, 1)]; man(w, g_ + P(130, 30, 0), UP, W.unit(P(-1, 0, 0)), CITY if n else LEAD, 0.9, ((1.0, 1.2), (0.9, 1.0)), 0.4, hat=W.BLUE, part="it was foggy, and it was wet")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and they got out", "he put his good hat on", "there was a monk upstairs", "a big Bible, with a plate of pasta on the top", "and he made a hole")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "monk": eye([-820, 120, -1360], [-240, 0, 0], 74),
    "canal": eye([80, -560, -1640], [60, -440, 0], 68),
    "roof": eye([640, 860, -1040], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Dontwakehim", "membrane": "Casements", "cytoplasm": ("Key", "even"), "sky": "Rushes"}
FLORA = [
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Musca", "Charge", 4), ("Gallus", "Time", 4), ("Yi", "Space", 4), ("Macroglossum", "Mass", 4), ("Earwig", "Space", 4))]
HIVES = []
