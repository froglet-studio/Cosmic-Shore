"""It said ow when they put it on the fire.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itsaidowonthefire"
SEED = 3239
NAME = "He Got Stuck Half Way Through Being a Kettle"
DESCRIPTION = "There was a priest and he liked his tea, and he bought a kettle from a shop, a big iron one. And he put it on the fire and it shouted. It grew a head, and it grew four legs and a big fat tail, and it ran round and round the room, and everybody was trying to hit it with a broom. And then it was a kettle again. So he sold it to a man who mends pots. And in the night it woke him up. It was a tanuki, that is a bit like a badger and a bit like a dog, and he could turn into things, and he could not get all the way back. And he said, do not put me on a fire and do not shut me in a box, and I will do you a show. And he walked on a rope, being a kettle, with a fan and an umbrella. And everybody in the whole of the town came. And the man got rich, and he gave half of it to the temple, and he gave the kettle some rice cakes."
SUBJECT = "Bunbuku Chagama: the tanuki, raccoon dog, who turned into an iron tea kettle and could not turn back, walking the tightrope with a fan and a paper umbrella for the tinker, Japanese folk tale"
ORIGIN = {
    "maker": "a priest who only wanted some tea",
    "today": "half of him is still iron",
    "needs": "not to be put on a fire",
}
FUR, BROLLY, IRON = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None):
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, e), part, 448.0, 1150.0)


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
    for i in range(380):                                                     # a big iron one
        g = i * W.GOLDEN; y = 1 - 2 * (i + 0.5) / 380; r = math.sqrt(1 - y * y); q = P(math.cos(g) * r, y, math.sin(g) * r)
        if q[2] < -0.30 and math.hypot(q[0] / 0.80, q[1] / 0.74) < 1: continue
        fill(w, q * P(530, 480, 530), q, UP - q * q[1], (68, 13, 70), W.BLUE if i % 6 == 0 else IRON, "it was a kettle", 446, 1130)
        if abs(q[1]) < 0.5 and i % 3 == 0: fill(w, q * P(562, 512, 562), q, UP, (24, 28, 24), W.BLUE if i % 2 else IRON, "it was a kettle", 446, 1130)
    for i in range(36):                                                      # the brim of it
        a = math.tau * i / 36; v = P(math.cos(a), 0, math.sin(a)); fill(w, v * 590 - UP * 40, UP, P(-v[2], 0, v[0]), (64, 24, 96), W.BLUE if i % 6 == 0 else IRON, "it was a kettle", 446, 1130) if v[2] > -0.35 else None
    for m in range(3):                                                       # with a lid
        n = 20 - 6 * m; r = 260 - 88 * m
        for i in range(n): a = math.tau * i / n; v = P(math.cos(a), 0, math.sin(a)); fill(w, v * r + UP * (486 + 26 * m), UP + v * 0.3, v, (math.tau * r / n * 0.92, 22, 80), BROLLY if m == 0 else W.BLUE if i % 4 == 0 else IRON, "it was a kettle", 446, 1130)
    ball(P(0, 580, 0), 42, BROLLY, "it was a kettle", 22, 13)
    for i in range(23):                                                      # and a handle
        a = math.pi * i / 22; fill(w, P(math.cos(a) * 400, 400 + math.sin(a) * 440, 0), P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (52, 34, 64), W.BLUE if i % 5 == 2 else IRON, "it was a kettle", 446, 1130)
    hc = P(-740, 130, -190)                                                  # it grew a head
    tube(w, [P(-520, 60, -100), P(-640, 110, -150)], [150, 160], FUR, "it grew a head", 15, 44, lambda t, g: W.BLUE if g % 5 == 0 else FUR)
    for q in W.fibonacci(150):
        p = hc + q * P(170, 160, 160)
        if np.linalg.norm(p) < 1112 and q[0] < 0.6: fill(w, p, q, W.tangent_pair(q)[0], (46, 32, 46), W.BLUE if q[1] > 0.55 or abs(q[1] + 0.1) < 0.1 else FUR, "it grew a head", 446, 1130)
    sn = hc + P(-120, -30, -110); d = W.unit(P(-0.75, -0.12, -0.6)); u = W.unit(UP - d * d[1]); s = np.cross(u, d)
    for m in range(4):
        r = 74 - 13 * m
        for i in range(10): a = math.tau * i / 10; v = s * math.cos(a) + u * math.sin(a); fill(w, sn + d * 34 * m + v * r, v, d, (math.tau * r / 10 * 0.95, 15, 32), W.BLUE if i % 3 == 0 else FUR, "it grew a head", 446, 1130)
    ball(sn + d * 144 + u * 12, 26, IRON, "it grew a head", 15, 13)
    for g in (-1, 1):
        e = hc + d * 128 + s * 84 * g + u * 44; ball(e, 42, IRON, "it grew a head", 20, 13); ball(e + d * 44 + u * 10, 13, W.BLUE, "it grew a head", 9, 13)
        for k in range(3): fill(w, hc + u * (152 + 28 * k) + s * g * (96 + 6 * k), d, u, (62 - 18 * k, 26, 30), FUR if k < 2 else W.BLUE, "it grew a head", 446, 1130)
    tube(w, [P(520, 60, 40), P(690, 170, 10), P(850, 390, -40), P(800, 640, -90)], [90, 124, 116, 40], FUR, "it grew a big fat tail", 14, 48, lambda t, g: IRON if int(t * 3.4) % 2 else W.BLUE if g % 6 == 0 else FUR)
    for (x, z, dx) in ((-300, -190, -40), (-250, 210, 60), (300, -190, 50), (270, 210, -50)):      # and four legs
        tube(w, [P(x, -430, z), P(x + dx, -560, z * 0.7), P(x + dx * 1.4, -660, z * 0.25)], [80, 64, 58], FUR, "it grew four legs", 11, 44, lambda t, g: IRON if t > 1.4 else W.BLUE if g % 5 == 0 else FUR)
        ball(P(x + dx * 1.4 - 24, -690, z * 0.25), (74, 32, 48), IRON, "it grew four legs", 26, 13)
    for i in range(38):                                                      # he walked on a rope
        x = -1010 + 2020 * (i + 0.5) / 38; y = -745 + 0.00006 * x * x * 1.0
        if math.hypot(x, y) < 1105: fill(w, P(x, y, 0), UP + Z * 0.4 * (-1) ** i, X, (44, 44, 50), BROLLY if i % 2 else W.BLUE, "he walked on a rope", 446, 1130)
    tube(w, [P(-430, 280, -330), P(-560, 420, -420), P(-590, 560, -430)], [50, 42, 34], FUR, "he did a show with a fan and an umbrella", 9, 42, lambda t, g: W.BLUE if g % 4 == 0 else FUR)      # an umbrella
    rod(P(-590, 540, -430), P(-560, 860, -330), 17, W.BLUE, "he did a show with a fan and an umbrella", 46)
    ut = P(-552, 940, -300); ua = W.unit(P(0.1, 1, 0.3)); u1 = W.unit(np.cross(ua, Z)); u2 = np.cross(ua, u1)
    for m in range(5):
        r = 40 + 56 * m; n = 20
        for i in range(n):
            a = math.tau * i / n; v = u1 * math.cos(a) + u2 * math.sin(a); p = ut + v * r - ua * (3 + 10 * m + 5 * m * m * 0.6)
            if np.linalg.norm(p) < 1112: fill(w, p, ua + v * 0.12 * m, v, (max(13, math.tau * r / n * 0.92), 20, 54), W.BLUE if m == 3 else BROLLY if i % 2 else IRON if m == 4 else BROLLY, "he did a show with a fan and an umbrella", 446, 1130)
    tube(w, [P(430, 250, -350), P(560, 330, -470), P(560, 420, -540)], [50, 42, 34], FUR, "he did a show with a fan and an umbrella", 9, 42, lambda t, g: W.BLUE if g % 4 == 0 else FUR)      # and a fan
    for i in range(13):
        a = math.pi * (0.10 + 0.8 * i / 12); v = P(math.cos(a), math.sin(a), -0.15)
        for m in range(4): fill(w, P(565, 440, -555) + v * (40 + 48 * m), -Z + X * 0.25 * (-1) ** i, v, (13 + 11 * m, 13, 46), W.BLUE if m == 3 or (m == 2 and i % 3 == 0) else BROLLY if m else FUR, "he did a show with a fan and an umbrella", 446, 1130)
    for e in (-1, 1):                                                        # poles for it
        for i in range(2): rod(P(e * 830, -860 + 0 * i, 90 * (2 * i - 1)), P(e * 800, -650, 0), 28, BROLLY, "he walked on a rope", 50, 3)
    for n in range(19):                                                      # and everybody in the whole of the town came
        a = -math.pi * (0.04 + 0.92 * n / 18); R = 560 + 150 * (n % 2); c = P(math.cos(a) * R, -960 + 34 * (n % 2), math.sin(a) * R); c = c * min(1, 1090 / np.linalg.norm(c)); f = W.unit(P(-c[0], 0, -c[2]))
        man(w, c, UP, f, (IRON, BROLLY, W.BLUE)[n % 3], 0.75, ((0.4, 1.4), (0.5, 1.3)) if n % 3 == 0 else ((0.5, 0.9), (0.6, 0.9)), 0.0, hat=(FUR, IRON, BROLLY)[n % 3], part="everybody in the whole of the town came")
    tp = P(0, -860, 700)                                                     # half of it was for the temple
    for m in range(3):
        for i in range(-5 + m, 6 - m):
            for g in range(3): fill(w, tp + P(66 * i, 150 * m + 100 + 30 * g - 0 * abs(i), 40 - 60 * g - 70), UP * 1.0 - Z * (0.6 if g == 0 else 0), X, (60, 22, 62), W.BLUE if (i + g) % 4 == 0 else IRON, "he gave half of it to the temple", 446, 1130) if np.linalg.norm(tp + P(66 * i, 150 * m + 130, 0)) < 1080 else None
        for i in range(-3 + m, 4 - m): fill(w, tp + P(88 * i, 150 * m + 30, -20), Z, UP, (30, 30, 92), BROLLY, "he gave half of it to the temple", 446, 1130)
    for i in range(9): c = P(330 + 62 * (i % 3) - 31 * (i // 3 % 2), -905 + 44 * (i // 3), -640 + 26 * (i % 2)); ball(c, 27, W.BLUE, "he gave the kettle some rice cakes", 15, 13)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it grew a head", "he did a show with a fan and an umbrella", "it grew a big fat tail", "it grew four legs", "he walked on a rope", "everybody in the whole of the town came", "limb", "he gave the kettle some rice cakes", "it was a kettle", "he gave half of it to the temple")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "head": eye([-760, 60, -1130], [-420, 120, 0], 82),
    "tail": eye([980, 340, -720], [260, 100, 0], 92),
    "crowd": eye([260, -760, -1160], [0, -200, 0], 90),
}
PARTS = {"nucleus": "Crockery", "membrane": "Heisnothim", "cytoplasm": ("Paw", "even"), "sky": "Nearlycalm"}
FLORA = [
    {"species": "Lemon", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Pineapple", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cockroach", "Time", 3), ("Archaeopteryx", "Mass", 4), ("Carnotaurus", "Charge", 2), ("Comet", "Time", 4), ("SugarGlider", "Space", 3))]
HIVES = []
