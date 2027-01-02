"""It is a chicken and it has not got anything on.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "withnicebroadnailsheputin"
SEED = 3416
NAME = "He Said That There You Are Then It Is a Man"
DESCRIPTION = "There was a very clever man and he had a school, and people came from all over to hear him say things. And he said, what is a man. And they all thought about it. And he said, it is an animal that goes about on two legs, and it has not got any feathers. And they all clapped. And they wrote it down. And there was another man, and he lived in a big pot by the market, and he had a lamp and a stick and one blanket. And he heard about it. And he went and he got a chicken. And he sat outside his pot and he pulled all of its feathers out. It took him until dinner time. And he put it under his arm, and he went up the hill to the school, and he went in at the door in the middle of the lesson. And he put it down on the floor. And it stood there. And he said, I have brought you a man. And nobody said anything. And the chicken went along the front row and it looked at all of them. And they had to have a meeting. And they wrote on the end, with nice broad nails."
SUBJECT = "Diogenes the Cynic and Plato's plucked chicken: man defined as a featherless biped at the Academy in Athens, behold a man, broad flat nails added to the definition."
ORIGIN = {
    "maker": "a hen, and it was quite an ordinary egg",
    "today": "a very clever man has stopped talking",
    "needs": "to know which end of the class to sit at",
}
TOGA, BIRD, POT = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    def cc(q, m, i): return W.BLUE if (m * 3 + i * 5) % 11 == 0 else BIRD
    rows(P(0, -10, 40), (720, 560, 560), 78, 21, "he pulled all of its feathers out", cc, lambda q: not (q[2] < 0 and math.hypot((q[0] + 0.02) / 0.60, q[1] / 0.72) < 1))
    for i in range(44): a = math.tau * i / 44; fill(w, P(-14 + math.cos(a) * 462, -10 + math.sin(a) * 436, -430 - 26 * abs(math.sin(a))), W.unit(P(math.cos(a) * 0.4, math.sin(a) * 0.4, -1)), P(-math.sin(a), math.cos(a), 0), (46, 26, 58), W.BLUE if i % 2 else POT, "he pulled all of its feathers out", 446, 1130)
    tube(w, [P(500, 280, -20), P(610, 430, -80), P(640, 580, -140), P(620, 700, -190)], [176, 118, 84, 78], BIRD, "it looked at all of them", 13, 44, lambda t, k: W.BLUE if k % 3 == 2 else BIRD, 17); hd = P(640, 790, -230); ball(hd, (112, 104, 100), BIRD, "it looked at all of them", 34, 15)
    f = W.unit(P(0.75, -0.1, -0.6)); [fill(w, hd + f * (112 + 34 * m) - UP * 8 * m, W.unit(UP), f, (62 - 20 * m, 46 - 14 * m, 36), POT if m < 2 else W.BLUE, "it looked at all of them", 446, 1130) for m in range(3)]; [ball(hd + W.unit(P(g * 0.62 + 0.30, 0.28, -0.75)) * 108, 21, W.BLUE, "it looked at all of them", 13, 12) for g in (-1, 1)]
    for m in range(5): fill(w, hd + P(-60 + 32 * m, 124 + 14 * math.sin(m * 0.8), -4 * m), P(0.2, 0, -1), UP, (30, 26, 74 - 9 * abs(m - 2)), TOGA, "it looked at all of them", 446, 1130)
    [ball(hd + f * 76 - UP * (96 + 20 * z) + Z * 22 * (z * 2 - 1), (20, 40, 20), TOGA, "it looked at all of them", 18, 12) for z in (0, 1)]
    for z in (-1, 1): tube(w, [P(-120, 440, 40 + 210 * z), P(-270, 640, 30 + 270 * z), P(-420, 700, 20 + 300 * z), P(-500, 600, 10 + 320 * z)], [92, 66, 46, 20], BIRD, "it has not got any feathers", 10, 44, lambda t, k: W.BLUE if k % 4 == 3 else BIRD)
    tube(w, [P(-660, 140, 40), P(-780, 290, 40), P(-850, 400, 40)], [130, 78, 26], BIRD, "it has not got any feathers", 10, 42); rod(P(-850, 410, 40), P(-900, 570, 30), 15, POT, "it has not got any feathers", 40); [fill(w, P(-900 - 14 * m, 590 + 42 * m, 28), Z, UP, (54 - 12 * m, 11, 40), W.BLUE if m == 1 else POT, "it has not got any feathers", 446, 1130) for m in range(3)]
    for g in (-1, 1):                                                         # an animal that goes about on two legs
        a_ = P(190 * g - 20, -520, 30 - 40 * g); b_ = P(220 * g - 60, -700, 40 - 60 * g); c_ = P(200 * g, -905, -40 - 110 * g); tube(w, [a_, b_], [118, 62], BIRD, "goes about on two legs", 11, 44); tube(w, [b_, c_], [40, 34], POT, "goes about on two legs", 8, 40, lambda t, k: W.BLUE if k % 2 else POT); [tube(w, [c_, c_ + W.unit(P(math.sin(q), 0, -math.cos(q))) * 90 - UP * 12, c_ + W.unit(P(math.sin(q), 0, -math.cos(q))) * 170 - UP * 18], [26, 22, 10], POT, "goes about on two legs", 6, 38) for q in (-0.7, 0.1, 0.9, math.pi)]
    jr = P(-760, -690, -330); rows(jr, (240, 200, 200), 52, 17, "he lived in a big pot", lambda q, m, i: W.BLUE if m % 4 == 2 else POT, lambda q: not (q[2] < -0.2 and math.hypot(q[0], q[1]) < 0.66)); [fill(w, jr + P(math.cos(a) * 150, math.sin(a) * 128, -170), P(math.cos(a), math.sin(a), -0.6), P(-math.sin(a), math.cos(a), 0), (40, 34, 46), W.BLUE if z % 2 else TOGA, "he lived in a big pot", 446, 1130) for z, a in enumerate([math.tau * v / 18 for v in range(18)])]
    dg = P(-470, -900, -560); man(w, dg, UP, W.unit(P(0.7, 0, 0.6)), POT, 1.7, ((1.2, 1.3), (0.6, 0.2)), 0.6, hat=None, part="I have brought you a man"); rod(dg + P(-80, 0, 0), dg + P(-80, 330, 0), 13, W.BLUE, "I have brought you a man", 44); tube(w, [dg + P(20, 250, -70), dg + P(40, 200, -86), dg + P(30, 130, -80)], [30, 46, 14], TOGA, "I have brought you a man", 8, 30)
    for n in range(7): a = math.radians(-64 + 21 * n); p = P(math.cos(a) * 700 + 20, -900, math.sin(a) * 700 - 40); p = p * min(1, 1040 / np.linalg.norm(p)); sit(w, p, W.unit(P(-p[0], 0, -p[2] - 200)), TOGA, 1.35, ((0.5, 0.2 + 1.5 * (n == 3)), (0.8, 0.3)), "nobody said anything")
    for g in (-1, 1):
        for d in range(2): c = P(g * (900 - 130 * d), 0, 330 + 330 * d); [fill(w, c + UP * (-820 + 92 * h) + P(math.cos(q), 0, math.sin(q)) * 66, P(math.cos(q), 0, math.sin(q)), UP, (42, 17, 89), W.BLUE if h in (0, 13) or z % 2 and h % 5 == 2 else TOGA, "he had a school", 446, 1130) for h in range(15) for z, q in enumerate([math.tau * v / 9 for v in range(9)]) if np.linalg.norm(c + UP * (-820 + 92 * h)) < 1060]
    bd = P(620, -330, -640); [fill(w, bd + P(0.86 * 62 * x, 62 * y, 0.5 * 62 * x), W.unit(P(0.5, 0, -0.86)), UP, (59, 18, 59), W.BLUE if y in (0,) and x > -2 or y == -1 and x < 1 else POT, "with nice broad nails", 446, 1130) for x in range(-2, 3) for y in range(-2, 3)]; [rod(bd + P(g * 90, -140, 50 * g + 30), bd + P(g * 110, -560, 70 * g + 60), 17, POT, "with nice broad nails", 46) for g in (-1, 1)]
    for i in range(130): a = i * W.GOLDEN; r = 380 + 640 * math.sqrt((i + 0.5) / 130); p = P(math.cos(a) * r, -912 + 20 * (i % 3), math.sin(a) * r * 0.9); d = W.unit(P(math.cos(i * 1.7), 0.35 * math.sin(i), math.sin(i * 1.7))); [fill(w, p + d * 46 * m, UP + P(0.3 * math.sin(i), 0, 0), d, (34 - 12 * abs(m), 10, 44), W.BLUE if m == -1 else BIRD if i % 2 else POT, "and the chicken went along the front row", 446, 1130) for m in (-1, 0, 1) if np.linalg.norm(p) < 1060]
    for x in range(-12, 13): [fill(w, P(x * 88, -965, z * 88), UP, X, (83, 14, 83), W.BLUE if (x + z * 2) % 5 == 0 else TOGA if (x + z) % 2 else POT, "put it down on the floor", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -965, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it looked at all of them", "with nice broad nails", "I have brought you a man", "he lived in a big pot", "nobody said anything", "goes about on two legs", "it has not got any feathers")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "head": eye([980, 760, -1180], [240, 260, 0], 76),
    "class": eye([-160, -600, -1660], [40, -680, 0], 62),
    "side": eye([-1180, 160, -740], [0, -60, 0], 92),
}
PARTS = {"nucleus": "Clutch", "membrane": "Scrollwork", "cytoplasm": ("Feather", "even"), "sky": "Gateways"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Mass", 3), ("Bee", "Mass", 3))]
HIVES = []
