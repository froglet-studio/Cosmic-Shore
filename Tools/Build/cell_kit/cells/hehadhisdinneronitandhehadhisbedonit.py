"""He is sitting in the scales and he is having his soup.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadhisdinneronitandhehadhisbedonit"
SEED = 3723
NAME = "He Wanted to Know Where the Rest of It Had Gone"
DESCRIPTION = "He was a doctor, and he had a chair, and it hung from the ceiling on the end of a big arm, and on the other end of the arm there was a weight. And he sat in it and he had his dinner. And he had weighed the dinner. And when he had eaten just enough the chair went down, and it was down off the table, and that was that, and he had to stop. And he weighed himself before and he weighed himself after. And he weighed what went in, and he weighed what came out, and he did not mind telling people. And it did not come to the same. There was some missing. And it was a lot, it was five pounds a day, and he had not seen it go. So he did it again. And he had his bed put on it, and he had his desk put on it, and he worked on it and he slept on it, and he did it for thirty years. And every day some of him went off somewhere. And he worked it out. And it was going off him all the time, like the steam off a horse, and you cannot see it, and it is only you, going out into the room. And he was so pleased. And he told everybody. And his friends came in to see him, and there he was, half way up the wall, with his spoon. And he said, do come in, and please do not lean on anything."
SUBJECT = "Santorio Santorio's weighing chair, the physician of Padua who weighed himself, his food and his excreta for thirty years, insensible perspiration."
ORIGIN = {
    "maker": "a doctor, who had weighed the dinner",
    "today": "five pounds a day, and nobody saw it go",
    "needs": "somebody to pass him the bread",
}
DOCTOR, STEAM, SCALES = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # it hung from the ceiling on the end of a big arm, and on the other end of the arm there was a weight
    d = W.unit(P(1, 0.10, -0.06)); O_ = P(60, 640, -120)
    for i in range(-15, 13): q = O_ + d * 60 * i; th = 62 - 1.6 * abs(i); (fill(w, q + UP * 0, P(0, 0, -1), d, (th, 34, 57), W.BLUE if i % 5 == 0 else SCALES, "it hung on the end of a big arm", 446, 1130), fill(w, q + UP * (th * 0.5 + 9), UP, d, (62, 13, 57), SCALES if i % 5 else W.BLUE, "it hung on the end of a big arm", 446, 1130))
    tube(w, [O_ + UP * 40, O_ + UP * 180, O_ + UP * 300], [34, 26, 60], SCALES, "it hung on the end of a big arm", 9, 44, lambda t, k: W.BLUE if k == 1 else SCALES)
    def chain(A, B, part):
        m_ = round(np.linalg.norm(B - A) / 34); u = W.unit(B - A)
        for m in range(m_): fill(w, A + u * 34 * (m + 0.5), Z if m % 2 else X, u, (24, 9, 31), W.BLUE if m % 4 == 0 else SCALES, part, 446, 1130)
    # he sat in it and he had his soup
    H_ = O_ - d * 720; c = P(H_[0] + 20, -330, -300); f = W.unit(P(0.75, 0, -0.65)); s_ = np.cross(UP, f)
    for e in (-1, 1):
        for g in (-1, 1): chain(H_ - UP * 40, c + s_ * 130 * e + f * 110 * g + UP * (330 if g < 0 else 50), "it hung on the end of a big arm")
    for i in range(-2, 3): [fill(w, c + s_ * 60 * i + f * 60 * j_, UP, f, (56, 16, 56), DOCTOR if (i + j_) % 2 else W.BLUE, "he had a chair and it hung from the ceiling", 446, 1130) for j_ in range(-2, 3)]; [fill(w, c + s_ * 60 * i - f * 140 + UP * (44 + 62 * j_), f, UP, (56, 14, 58), W.BLUE if i in (-2, 2) else SCALES, "he had a chair and it hung from the ceiling", 446, 1130) for j_ in range(6)]
    q = c + UP * 16; sit(w, q, f, DOCTOR, 1.95, ((1.4, 1.1), (1.2, 1.9)), "he had his dinner on it"); h = q + UP * 240; hd(h, 66, f, W.BLUE, DOCTOR, "he had his dinner on it"); tube(w, [h + f * 50 - UP * 40, h + f * 66 - UP * 110], [38, 12], W.BLUE, "he had his dinner on it", 7, 34)
    # when he had eaten just enough the chair went down, and it was down off the table
    T_ = c + f * 300 + UP * 110; disc(T_, UP, 190, SCALES, "that was that and he had to stop", 44, 15, lambda t: W.BLUE if t > 0.85 else SCALES); tube(w, [T_ - UP * 16, T_ - UP * 200, T_ - UP * 330], [40, 30, 84], SCALES, "that was that and he had to stop", 9, 48); tube(w, [T_ + UP * 14, T_ + UP * 54], [44, 72], W.BLUE, "that was that and he had to stop", 11, 40); disc(T_ + UP * 50, UP, 58, STEAM, "that was that and he had to stop", 24, 10); [ball(T_ + s_ * 116 * e + UP * 34 + f * 40, 38, DOCTOR, "that was that and he had to stop", 20, 9) for e in (-1, 1)]
    # it was going off him all the time, like the steam off a horse, and it is only him, going out into the room
    for s2 in range(7):
        last = None
        for m in range(74):
            t = m / 73; a = math.radians(-148) + (1 if s2 % 2 else 0.82) * math.tau * 0.92 * t; R = 620 + 55 * s2 * (0.35 + 0.65 * t) + 50 * math.sin(6 * t + s2); y = -40 + 60 * s2 * 0.6 + 300 * math.sin(2.6 * t + 0.35 * s2) * (0.4 + 0.6 * t) - 120 * t; q = P(math.cos(a) * R, y, math.sin(a) * R); q = q * min(1, 1060 / np.linalg.norm(q))
            if last is not None and (m + s2) % 6: u = W.unit(q - last); fill(w, (q + last) / 2, W.unit(P(q[0], 0.4 * q[1], q[2])), u, (22 + 20 * math.sin(math.pi * t), 10, np.linalg.norm(q - last) * 0.88), W.BLUE if (m + s2) % 5 == 0 else STEAM, "it was going off him all the time", 446, 1130)
            last = q
    # on the other end there was a weight, and he had his bed on it as well, and his desk
    E_ = O_ + d * 700; chain(E_ - UP * 40, E_ - UP * 330, "on the other end there was a weight"); ball(E_ - UP * 450, 118, SCALES, "on the other end there was a weight", 40, 13, lambda q: W.BLUE if abs(q[1]) < 0.16 else SCALES)
    b = P(300, -330, 640)
    for i in range(-3, 4): [fill(w, b + P(62 * i, 0, 62 * j_), UP, X, (58, 14, 58), W.BLUE if i == -3 else DOCTOR if (i + j_) % 2 else STEAM, "he had his bed on it", 446, 1130) for j_ in range(-1, 2)]; fill(w, b + P(200, 70, 62 * 0), X, UP, (180, 14, 110), SCALES, "he had his bed on it", 446, 1130) if i == 0 else None
    for x, z in ((-180, -80), (180, -80), (-180, 80), (180, 80)): chain(P(b[0] + x * 0.2, 560, 420), b + P(x, 12, z), "he had his bed on it")
    # his friends came in to see him, and please do not lean on anything
    for n, (x, z) in enumerate(((330, -640), (520, -480), (-170, -800))): b = P(x, -800, z); g = W.unit(P(-0.75, 0, 0.25 if n < 2 else -0.2)); man(w, b, UP, g, STEAM if n % 2 else SCALES, 1.6, ((0.6, 0.6), (0.9, 2.3)), 0.0, part="his friends came in to see him"); hd(b + UP * 313, 54, W.unit(g + UP * 0.7), W.BLUE, DOCTOR, "his friends came in to see him")
    for r in range(6): R = 130 + 128 * r; k = round(math.tau * R / 122); [fill(w, P(math.cos(a) * R, -820, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (114, 10, 112), W.BLUE if (n + r) % 2 else SCALES if r % 2 else DOCTOR, "it was a room in Padua", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if R < 760]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had his dinner on it", "that was that and he had to stop", "his friends came in to see him", "it was going off him all the time")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "scales": eye([-60, 100, -2200], [-40, 0, 0], 74),
    "dinner": eye([-250, -150, -1650], [-500, -200, -250], 54),
    "friends": eye([1000, -500, -1400], [-100, -330, -200], 70),
}
PARTS = {"nucleus": "Meander", "membrane": "Pendulums", "cytoplasm": ("Fork", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cocoa", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.3},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Koala", "Space", 2), ("Raphus", "Time", 4), ("Lemur", "Mass", 3), ("Myrmecobius", "Charge", 4), ("Tarsier", "Charge", 4))]
HIVES = []
