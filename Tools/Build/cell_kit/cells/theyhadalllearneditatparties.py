"""It is a horse and he knows the tune.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhadalllearneditatparties"
SEED = 3504
NAME = "They Had Come for a Battle and Somebody Brought a Flute"
DESCRIPTION = "There was a town, and they liked things to be nice. They did not have any cockerels, because of the noise. And somebody saw a man digging, and it made him ache. And they had baths with wine in, and they used to give you a year to choose what to wear for a party. And they had taught their horses to dance. They did it at dinner. They got up on their back legs and they waved their front ones about, and they kept time, and everybody clapped. And then there was a war, and it was with the town next door. And they all rode out, and there were ever so many of them, and they had got yellow coats on. And they looked lovely. And the other ones had not got nearly as many. But there was a man who used to work there, and he used to do the music. And he had gone over to the other side, and he told them something. So they had not brought very many swords. And they waited until they were nice and close. And then they all got their flutes out. And they played the one that they had at parties. And you could see the horses listening. And one of them went up on his back legs. And they all did. And they all danced right over to the other side, and they took everybody with them. And they turned a river on it after that, and nobody could find the town."
SUBJECT = "The dancing horses of Sybaris, taught to dance to the flute at banquets, betrayed in battle against Croton about 510 BC when the Crotoniates played the tune; Athenaeus, Aristotle, the luxury of the Sybarites, the river Crathis."
ORIGIN = {
    "maker": "some people who liked things to be nice",
    "today": "they have just heard the one that they have at parties",
    "needs": "ear plugs",
}
HORSES, PIPERS, GRASS = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    def rear(c, g, k, dom, mane, part, coat=None):                             # a horse, up on his back legs, facing the way g points
        q_ = lambda x, y, z=0: np.array(c, float) + P(g * x * k, y * k, z * k)
        tube(w, [q_(-60, 120), q_(-20, 230), q_(50, 350), q_(90, 430)], [84 * k, 78 * k, 88 * k, 70 * k], dom, part, 15, 46 * k ** 0.5, lambda t, j: W.BLUE if (j * 3 + int(t * 9) * 5) % 17 == 0 else coat if coat is not None and 0.25 < t < 0.7 else dom)
        tube(w, [q_(100, 430), q_(130, 520), q_(140, 600)], [66 * k, 46 * k, 40 * k], dom, part, 11, 40 * k ** 0.5); tube(w, [q_(130, 610), q_(200, 600), q_(268, 560)], [46 * k, 36 * k, 25 * k], dom, part, 10, 36 * k ** 0.5, lambda t, j: W.BLUE if t > 0.84 else dom)
        [fill(w, q_(118, 662, 22 * e), P(g, 0, 0.3 * e), UP, (20 * k, 13, 46 * k), dom, part, 446, 1130) for e in (-1, 1)]; [ball(q_(178, 618, 40 * e), 11 * k, W.BLUE, part, 10 * k, 11) for e in (-1, 1)]; [fill(w, q_(100 - 14 * m, 640 - 44 * m, 0), Z, P(-0.4 * g, 0.9, 0), (40 * k, 22 * k, 38 * k), mane, part, 446, 1130) for m in range(5)]
        for e in (-1, 1):
            tube(w, [q_(100, 380, 44 * e), q_(200, 400 + 40 * e, 52 * e), q_(236, 300 + 50 * e, 50 * e)], [34 * k, 24 * k, 19 * k], dom, part, 8, 36 * k ** 0.5, lambda t, j: W.BLUE if t > 0.85 else dom)
            tube(w, [q_(-60, 130, 50 * e), q_(10 + 20 * e, 60, 60 * e), q_(-60 + 20 * e, -40, 60 * e), q_(-20 + 24 * e, -130, 60 * e)], [62 * k, 44 * k, 27 * k, 24 * k], dom, part, 9, 40 * k ** 0.5, lambda t, j: W.BLUE if t > 0.88 else dom)
        tube(w, [q_(-110, 130), q_(-190, 160), q_(-240, 60), q_(-230, -40)], [22 * k, 34 * k, 30 * k, 8 * k], mane, part, 7, 40 * k ** 0.5)
    rear(P(-640, -430, -160), 1, 1.62, HORSES, PIPERS, "they had taught their horses to dance", GRASS); rear(P(640, -430, -160), -1, 1.62, HORSES, PIPERS, "they had taught their horses to dance", GRASS)
    for n in range(5):                                                        # and they all did
        a = math.radians(30 + 30 * n); g = 1 if n % 2 else -1; c = P(math.cos(a) * 760, -430 + 60 * math.sin(a), 200 + math.sin(a) * 480); rear(c, g, 1.05, PIPERS if n % 2 else HORSES, W.BLUE, "they all did", GRASS if n % 2 else PIPERS)
    for g in (-1, 1): rd = P(-700 * g, 40, -120); man(w, rd + UP * 30, W.unit(UP - X * 0.5 * g), W.unit(P(g, 0.4, 0)), GRASS, 1.5, ((1.1, 2.4), (1.0, 2.0)), 0.3, part="it took everybody with it"); [fill(w, rd + W.unit(UP - X * 0.5 * g) * (210 - 40 * m) + P(-g * (40 + 30 * m), 0, 0), P(-g, 0.4, 0), UP, (76 + 16 * m, 13, 52), W.BLUE if m % 2 else PIPERS, "they had got yellow coats on", 446, 1130) for m in range(4)]
    for n in range(5):                                                        # and then they all got their flutes out
        c = P(-420 + 210 * n, -800 + 14 * abs(n - 2), -600 + 40 * abs(n - 2)); f = W.unit(P(0.15 * (2 - n), 0.4, 1 if False else -0.9)); man(w, c, UP, f, PIPERS, 1.75, ((0.7, 1.6), (0.7, 1.5)), 0.2, hat=W.BLUE if n % 2 else GRASS, part="then they all got their flutes out"); mo = c + UP * 292 + f * 62; g = 1 if n < 2 else -1; rod(mo, mo + P(150 * g, -30, -20), 17, W.BLUE, "then they all got their flutes out", 36)
        [fill(w, mo + P(g * (60 + 44 * m), 90 + 76 * m + 20 * math.sin(n + m), 10), P(0, 0, -1), UP, (14, 11, 56), HORSES if m % 2 else GRASS, "they played the one that they had at parties", 446, 1130) for m in range(3)]; [ball(mo + P(g * (60 + 44 * m) - 16, 62 + 76 * m + 20 * math.sin(n + m), 10), 21, HORSES if m % 2 else GRASS, "they played the one that they had at parties", 13, 11) for m in range(3)]
    for r in range(10): R = 130 + 98 * r; k = max(8, round(math.tau * R / 92)); [fill(w, P(math.cos(a) * R, -850 + 14 * math.sin(4 * a + r), math.sin(a) * R), P(0.15 * math.sin(3 * a), 1, 0.15 * math.cos(3 * a)), P(-math.sin(a), 0, math.cos(a)), (84, 15, 90), W.BLUE if r % 3 == 1 and i % 3 == 0 else PIPERS if r % 4 == 2 else GRASS, "nobody could find the town", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)]) if np.linalg.norm(P(math.cos(a) * R, -850, math.sin(a) * R)) < 1080]
    for n in range(14):                                                       # and it was with a ribbon on
        a = math.radians(20 + 140 * n / 13); p = P(math.cos(a) * 590, math.sin(a) * 590 + 30 * math.sin(n * 1.5), -120); fill(w, p, P(0, 0.3 * math.cos(n * 1.5), -1), P(-math.sin(a), math.cos(a) + 0.2 * math.cos(n * 1.5), 0), (52, 13, 112), W.BLUE if n % 3 == 0 else PIPERS if n % 3 == 1 else GRASS, "they liked things to be nice", 446, 1130)
    [tube(w, [P(860 * g, -820, 260), P(860 * g, -300, 270), P(840 * g, 200, 260)], [52, 44, 50], GRASS, "there was a town", 10, 60, lambda t, k: W.BLUE if k % 3 == 0 else GRASS) for g in (-1, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they had taught their horses to dance", "then they all got their flutes out", "they played the one that they had at parties", "it took everybody with it", "they had got yellow coats on", "they all did")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "horses": eye([0, 160, -1950], [0, 20, 0], 74),
    "flutes": eye([-320, -480, -1600], [0, -320, 0], 74),
    "left": eye([420, 520, -1500], [-300, 120, -80], 70),
}
PARTS = {"nucleus": "Horses", "membrane": "Fiddles", "cytoplasm": ("Note", "even"), "sky": "Moonrise"}
FLORA = [
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PassionFlower", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("FlyingFrog", "Space", 3), ("Macaw", "Time", 3), ("PeacockSpider", "Mass", 4), ("Centrocercus", "Charge", 4), ("Zebra", "Charge", 2))]
HIVES = []
