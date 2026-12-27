"""It is an airship and you could have had it for your breakfast.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewasnotasausagetobehad"
SEED = 3557
NAME = "It Was a Quarter of a Million Cows and It Went Up"
DESCRIPTION = "He was a count, and he had got a big moustache, and he wanted to go up in the sky in something as long as a street. And it wanted a lot of gas, and the gas wanted to get out. And they tried rubber, and it made sparks. And they tried silk, and it leaked. And then somebody thought about sausages. Because there is a skin, and it is out of the middle of a cow, and it is so thin that you can read the paper through it. And nothing gets through. And if you wet two of them and you put them on top of each other then they are one. So they had a room, and it was all ladies, and they had wet hands, and they stuck them on in rows, and there were seven layers. And you got one bit out of each cow. And it was a quarter of a million cows for one of them. And so you were not allowed to have a sausage. And they went round to all the butchers, and it was the law. And there were men looking in people's bins. And it went up, and it was silver, and it was enormous, and it was very quiet. And everybody looked at it. And somebody said, that is our dinner, that is."
SUBJECT = "Goldbeater's skin, ox intestine membrane, used for the gas cells of Count Zeppelin's airships, about 250,000 cattle for each, when sausage making was forbidden in Germany and its neighbours in the First World War."
ORIGIN = {
    "maker": "a count with a very big moustache",
    "today": "they are on the fifth layer",
    "needs": "a quarter of a million cows",
}
COW, SKIN, FOLK = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for i in range(-10, 11):                                                  # and it was as long as a street, and it was mostly cow
        x = i * 90; R = 640 * math.sqrt(max(0.05, 1 - (x / 990) ** 2)); k = max(8, round(math.tau * R / 88))
        for j in range(k):
            a = math.tau * (j + 0.5 * (i % 2)) / k; p = P(x, 60 + math.sin(a) * R * 0.86, math.cos(a) * R + 40)
            if p[2] < -60 and (x / 620) ** 2 + ((p[1] - 60) / 430) ** 2 < 1: continue
            if not 480 < np.linalg.norm(p) < 1110: continue
            pat = math.sin(x * 0.0085 + 1.4) + math.sin(p[1] * 0.0105 + 0.6) + math.sin(p[2] * 0.008 + x * 0.004); fill(w, p, P(x * 0.0005, math.sin(a), math.cos(a)), X, (84, 12, 84), W.BLUE if i in (-5, 0, 5) and j % 2 else COW if pat > 0.25 else SKIN, "it was a quarter of a million cows", 446, 1130)
    for i in range(40): a = math.tau * i / 40; p = P(math.cos(a) * 625, 60 + math.sin(a) * 440, -330 - 60 * abs(math.sin(a))); fill(w, p, P(0, 0, -1), P(-math.sin(a) * 625, math.cos(a) * 440, 0), (54, 32, 76), W.BLUE if i % 4 == 0 else FOLK, "it was so thin that you can read the paper through it", 446, 1130)
    hc = P(-930, 170, -260); ball(hc, (112, 128, 118), COW, "it was out of the middle of a cow", 36, 14, lambda q: W.BLUE if abs(q[0]) < 0.25 and q[2] < 0 else COW); mz = hc + P(-20, -90, -100); ball(mz, (84, 60, 66), W.BLUE, "it was out of the middle of a cow", 28, 13); [disc(mz + P(30 * e, 6, -66), P(0, 0, -1), 13, FOLK, "it was out of the middle of a cow", 13, 13) for e in (-1, 1)]
    for e in (-1, 1): disc(hc + P(56 * e, 34, -106), P(0.4 * e, 0, -1), 25, FOLK, "it was out of the middle of a cow", 18, 14); tube(w, [hc + P(74 * e, 108, 0), hc + P(130 * e, 160, -10), hc + P(120 * e, 226, -20)], [25, 20, 7], W.BLUE, "it was out of the middle of a cow", 7, 32); fill(w, hc + P(118 * e, 60, 10), P(0, 0.3, -1), P(e, 0.2, 0), (50, 15, 74), COW, "it was out of the middle of a cow", 446, 1130) if e > 0 else None
    for a in (0.5, 2.1, 3.7, 5.3): [fill(w, P(870 + 50 * m, 60 + math.sin(a) * (250 + 58 * r), 40 + math.cos(a) * (250 + 58 * r)), P(0, math.cos(a), -math.sin(a)), X, (54, 18, 48), W.BLUE if (m + r) % 3 == 0 else FOLK, "it went up", 446, 1130) for m in range(3) for r in range(3) if np.linalg.norm(P(870 + 50 * m, 60 + math.sin(a) * (250 + 58 * r), 40 + math.cos(a) * (250 + 58 * r))) < 1112]
    tube(w, [P(980, 60, 0), P(1060, -40, -40), P(1040, -200, -60)], [20, 17, 15], COW, "it went up", 7, 42); ball(P(1036, -250, -62), (28, 42, 28), W.BLUE, "it went up", 18, 12)
    [tube(w, [P(-60 + 60 * e, -530, -60 + 50 * (e % 2)), P(-60 + 62 * e, -600, -64 + 50 * (e % 2))], [32, 15], COW, "it was out of the middle of a cow", 8, 34, lambda t, k: W.BLUE if t > 0.6 else COW) for e in range(4)]
    for s_ in range(3):                                                       # and you were not allowed to have a sausage
        for j in range(17): u = j / 16; x = -780 + 1560 * u; p = P(x, -500 - 150 * s_ - 190 * math.sin(math.pi * u) * (0.8 - 0.1 * s_) + 60 * s_, -420 - 100 * s_ - 60 * math.sin(math.pi * u)); d = P(1, -0.38 * math.cos(math.pi * u), 0); (ball(p, (46, 25, 25), COW, "there was not a sausage to be had", 20, 12, lambda q: W.BLUE if abs(q[0]) > 0.86 else COW) if np.linalg.norm(p) < 1110 and (s_ < 2 or 3 < j < 13) else None)
    for n, (x, z) in enumerate(((-560, -400), (-250, -480), (250, -480), (560, -400))): man(w, P(x, -390, z), UP, W.unit(P(-0.3 * (1 if x > 0 else -1), 0, 1)), FOLK, 1.35, ((1.0, 2.2), (1.0, 1.7)), 0.1, hat=W.BLUE, part="it was all ladies and they had wet hands")
    [fill(w, P(x * 86, -412, -440), UP, X, (80, 22, 190), W.BLUE if x % 3 == 0 else SKIN, "it was all ladies and they had wet hands", 446, 1130) for x in range(-8, 9) if np.linalg.norm(P(x * 86, -412, -440)) > 500]
    co = P(80, 690, -330); [tube(w, [co + P(20 * e, -30, -142), co + P(100 * e, -50, -138), co + P(190 * e, 0, -110), co + P(214 * e, 62, -90)], [26, 34, 26, 9], COW, "he had got a big moustache", 8, 30, lambda t, k: W.BLUE if k % 4 == 0 else COW) for e in (-1, 1)]; hd(co, 118, P(0, -0.2, -1), FOLK, W.BLUE, "he had got a big moustache"); [fill(w, co + P(math.cos(q) * 118, 78, math.sin(q) * 118), UP, P(math.cos(q), 0, math.sin(q)), (48, 17, 62), FOLK, "he had got a big moustache", 446, 1130) for z in range(14) for q in [math.tau * z / 14]]; tube(w, [co + UP * 90, co + UP * 160], [96, 104], SKIN, "he had got a big moustache", 12, 38)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had got a big moustache", "it was out of the middle of a cow", "it was all ladies and they had wet hands", "there was not a sausage to be had", "it went up", "it was so thin that you can read the paper through it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "ship": eye([0, 100, -2050], [0, 0, 0], 80),
    "cow": eye([-820, 160, -1500], [-300, 40, -40], 70),
    "ladies": eye([420, -300, -1550], [60, -180, 0], 72),
}
PARTS = {"nucleus": "Cattle", "membrane": "Stitches", "cytoplasm": ("Bubbles", "even"), "sky": "Cloudtops"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Bee", "Mass", 3), ("Swift", "Space", 2))]
HIVES = []
