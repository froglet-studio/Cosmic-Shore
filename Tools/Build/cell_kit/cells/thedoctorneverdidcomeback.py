"""It is a letter and it is from a king that nobody has met.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thedoctorneverdidcomeback"
SEED = 3503
NAME = "He Said He Had Got a Fountain and Would They Like Some"
DESCRIPTION = "A letter came, and it was from a king. And nobody had ever heard of him. And he said that he had got seventy two other kings, and they all did what he said. And he said that he had a river, and it was made of stones, and there was no water in it, and it went along like a real one, and it stopped on Saturdays. And he had ants as big as dogs, and they dug up gold. And there was a tree and it had got a lamp on it. And there was a fountain, and if you had three drinks out of it then you were thirty two. And it did not matter how old you had been. And in front of his house there was a mirror, and it was up a lot of stairs, and it was on one pillar, and that was on two, and that was on four. And you could look in it, and you could see everybody in the whole country, and what they were up to. And he had thirty thousand people for dinner every day. And he said, come and see me. And it did not say where. And everybody copied it out, and they had it in every language there was. And they all wanted to go. And one king wrote him a nice letter back, and he gave it to his doctor. And he said, take him that. And the doctor said, where. And he set off. And they went on looking for four hundred years, and they looked in a lot of very hot places. And there was not any king. Somebody had made him up. And he had such nice writing."
SUBJECT = "Prester John, legendary priest king of the East: the forged Letter of about 1165 to Emperor Manuel, with the fountain of youth, the magic mirror on tiers of pillars, the river of stones and the gold digging ants; physician Philip sent by the Pope."
ORIGIN = {
    "maker": "a man with very nice writing",
    "today": "it has only just come and they have all had a turn at reading it",
    "needs": "an address",
}
KINGS, RIVER, GOLD = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for r, (R, sz) in enumerate(((486, 70), (560, 62), (628, 50))):            # there was a mirror, and you could see everybody in the whole country
        k = round(math.tau * R / 74)
        for i in range(k):
            a = math.tau * (i + 0.5 * (r % 2)) / k; fill(w, P(math.cos(a) * R, math.sin(a) * R, -60 + 26 * r), P(0.3 * math.cos(a) * (r - 1), 0.3 * math.sin(a) * (r - 1), -1), P(math.cos(a), math.sin(a), 0), (68, 26 if r == 1 else 16, sz), W.BLUE if r == 1 and i % 3 == 0 else KINGS if r == 1 and i % 3 == 1 else GOLD, "you could see everybody in the whole country", 446, 1130)
    for n in range(24):
        a = math.tau * (n + 0.5) / 24; L_ = 3 if n % 2 else 2
        if -math.sin(a) > 0.72: continue
        for m in range(L_): fill(w, P(math.cos(a), math.sin(a), 0) * (700 + 80 * m) + P(0, 0, 10), P(0, 0, -1), P(math.cos(a), math.sin(a), 0), (58 - 17 * m, 15, 74), W.BLUE if m == L_ - 1 else GOLD if n % 2 else KINGS, "you could see everybody in the whole country", 446, 1130)
    def pillar(x, y0, y1, z, r, part):
        tube(w, [P(x, y0, z), P(x, (y0 + y1) / 2, z), P(x, y1, z)], [r, r * 0.8, r], KINGS, part, 9, 44, lambda t, k: W.BLUE if t < 0.12 or t > 0.88 or (k + int(t * 14)) % 7 == 0 else KINGS); [fill(w, P(x + q * r * 0.9, y1 + 14, z), UP, X, (r * 0.86, 15, r * 2.2), GOLD, part, 446, 1130) for q in (-1, 0, 1)]
    for lv, (k, y0, y1, gap) in enumerate(((3, -690, -760, 0),)): pass
    for x in (-105, 105): pillar(x, -790, -655, -40, 52, "it was on one pillar, and that was on two, and that was on four")
    for x in (-390, -260, 260, 390): pillar(x, -800, -560, 20, 46, "it was on one pillar, and that was on two, and that was on four")
    for h in range(5): [fill(w, P(x * 88, -850 - 0 * h, -300 - 76 * h + 0), UP, X, (82, 30, 70), W.BLUE if (x + h) % 4 == 0 else GOLD if h % 2 else KINGS, "it was up a lot of stairs", 446, 1130) for x in range(-4 - h // 2, 5 + h // 2)] if h < 1 else [fill(w, P(x * 88, -850 - 26 * h, -300 - 76 * h), UP, X, (82, 30, 70), W.BLUE if (x + h) % 4 == 0 else GOLD if h % 2 else KINGS, "it was up a lot of stairs", 446, 1130) for x in range(-4 - h // 2, 5 + h // 2) if np.linalg.norm(P(x * 88, -850 - 26 * h, -300 - 76 * h)) < 1090]
    for i in range(30):                                                       # it was made of stones, and there was no water in it
        for v in range(5):
            t = i / 29; a = math.radians(200 + 250 * t); r = 760 + 86 * v; p = P(math.cos(a) * r, -600 - 60 * math.cos(a * 2) - 24 * v + 26 * math.sin(i * 1.7 + v * 2.1), -math.sin(a) * r * 0.9)
            if not 480 < np.linalg.norm(p) < 1080 or (p[2] < -200 and abs(p[0]) < 460): continue
            fill(w, p, P(0.5 * math.sin(i * 2.3 + v), 1, 0.5 * math.cos(i * 1.3 + v * 1.9)), P(math.sin(a + v), 0.2, math.cos(a + v)), (72 + 16 * math.sin(i * 3 + v), 44, 70), W.BLUE if (i * 3 + v * 5) % 9 == 0 else RIVER, "it was made of stones and there was no water in it", 446, 1130)
    for n in range(3):                                                        # and he had ants as big as dogs, and they dug up gold
        c = P(500 + 130 * n, -520 + 110 * n, -500 + 200 * n); f = W.unit(P(-0.8, 0.1, -0.5)); s_ = W.unit(np.cross(UP, f)); [ball(c + f * d, R, RIVER if m != 1 else KINGS, "he had ants as big as dogs", 26, 12, lambda q: W.BLUE if q[1] > 0.75 else RIVER) for m, (d, R) in enumerate(((-86, 56), (0, 36), (76, 44)))]
        [tube(w, [c + f * 24 * m + s_ * 30 * e, c + f * 44 * m + s_ * 96 * e + UP * 44, c + f * 64 * m + s_ * 136 * e - UP * 60], [12, 11, 9], RIVER, "he had ants as big as dogs", 5, 40) for m in (-1, 0, 1) for e in (-1, 1)]; ball(c + f * 150 - UP * 8, 34, GOLD, "they dug up gold", 20, 12); [rod(c + f * 104 + s_ * 18 * e + UP * 26, c + f * 160 + s_ * 50 * e + UP * 84, 11, W.BLUE, "he had ants as big as dogs", 34) for e in (-1, 1)]
    fn = P(-640, -560, -420)                                                  # and there was a fountain, and if you had three drinks out of it then you were thirty two
    for m, (R, y) in enumerate(((150, 0), (100, 130), (56, 240))): disc(fn + UP * y, UP, R, KINGS, "there was a fountain", 44, 15, lambda t: RIVER if t < 0.7 else W.BLUE); [fill(w, fn + P(math.cos(q) * R, y + 24, math.sin(q) * R), P(math.cos(q), 0, math.sin(q)), UP, (R * 0.44, 15, 44), GOLD if i % 2 else KINGS, "there was a fountain", 446, 1130) for i, q in enumerate([math.tau * z / 13 for z in range(13)])]
    rod(fn, fn + UP * 250, 40, KINGS, "there was a fountain", 56, 3); [tube(w, [fn + UP * 280, fn + P(math.cos(q) * 50, 350, math.sin(q) * 50), fn + P(math.cos(q) * 112, 250, math.sin(q) * 112), fn + P(math.cos(q) * 130, 170, math.sin(q) * 130)], [12, 14, 13, 9], RIVER, "there was a fountain", 5, 36, lambda t, k: W.BLUE if int(t * 9) % 3 == 0 else RIVER) for q in [math.tau * z / 7 for z in range(7)]]
    man(w, P(-420, -790, -600), UP, W.unit(P(-0.7, 0.2, 0.3)), GOLD, 1.7, ((1.1, 1.8), (0.8, 0.8)), 0.1, hat=W.BLUE, part="then you were thirty two")
    lt = P(250, -790, -610); man(w, lt, UP, W.unit(P(0.2, 0.2, -1)), KINGS, 2.0, ((0.9, 1.4), (0.9, 1.4)), 0.1, hat=GOLD, part="a letter came"); [fill(w, lt + P(34 * x, 250 + 40 * y, -120 - 10 * y), P(0, 0.4, -1), X, (32, 10, 38), W.BLUE if y % 2 else RIVER, "a letter came", 446, 1130) for x in (-2, -1, 0, 1, 2) for y in range(4)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a fountain", "he had ants as big as dogs", "they dug up gold", "a letter came", "then you were thirty two", "it was on one pillar, and that was on two, and that was on four")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "mirror": eye([0, 160, -1950], [0, 0, 0], 72),
    "fountain": eye([-500, 100, -1500], [-300, -260, -100], 70),
    "ants": eye([780, -160, -1400], [260, -260, -80], 72),
}
PARTS = {"nucleus": "Crowns", "membrane": "Palmgrove", "cytoplasm": ("Eggshell", "even"), "sky": "Domes"}
FLORA = [
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "DragonTree", "element": "Time", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ceratotherium", "Space", 2), ("Cobra", "Mass", 1), ("Badger", "Charge", 4), ("Upupa", "Time", 4), ("Bactrianus", "Charge", 2))]
HIVES = []
