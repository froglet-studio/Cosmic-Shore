"""They have got here ever so quickly and nobody has put any water on it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaidyoucouldputitoutifheboughtit"
SEED = 3854
NAME = "They Had All Brought Buckets and They Just Stood There"
DESCRIPTION = "There were not any firemen in Rome so a rich man got five hundred of his own and they had ladders and buckets and everything. When there was a fire they ran there as fast as they could and then they stopped, and they stood in a row. He went and found the man whose house it was and he said, I will give you a bit of money for it. The man said no. He said all right, and they all watched it for a while and then he said a bit less than that. When the man said yes he clicked his fingers and they put it out. He got most of the street like that. The people next door sold him theirs as well, just in case."
SUBJECT = "Marcus Licinius Crassus and his private fire brigade in ancient Rome, five hundred slaves builders, buying burning insulae cheaply before putting out the fire, Plutarch"
ORIGIN = {
    "maker": "a rich man, who had five hundred of them",
    "today": "that is my offer, and it is going down",
    "needs": "the money, he has got it with him",
}
FLAMES, HOUSES, BUCKETS = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # it is the middle one, it is on fire, and you can see right in
    for r in range(17):
        y = -640 + 74 * r
        for s_ in range(4):
            a0 = math.pi / 4 + s_ * math.pi / 2; n_ = P(math.cos(a0 + math.pi / 4), 0, math.sin(a0 + math.pi / 4)); t_ = P(-n_[2], 0, n_[0])
            for i in range(9):
                x = (i - 4) * 106; q = n_ * 500 + t_ * x + UP * y
                if np.linalg.norm(q) > 1105 or np.linalg.norm(q) < 470: continue
                if n_[2] < -0.5 and (abs(x) < 380 and abs(y) < 330): continue
                if (r % 4) in (1, 2) and i % 2 == 1: 
                    fill(w, q, n_, UP, (56, 11, 46), FLAMES if (r + i) % 3 else W.BLUE, "it was coming out of the windows", 446, 1130) if r % 4 == 1 else None
                    continue
                fill(w, q, n_, t_, (68, 7, 99), W.BLUE if r % 8 == 0 else BUCKETS if r % 4 == 3 and i % 2 == 0 else HOUSES, "it was his house and it was on fire", 446, 1130)
    for i in range(34):
        a = math.tau * i / 34; H = 170 + 190 * ((i * 0.618) % 1); x, z = 470 * max(-1, min(1, 1.35 * math.cos(a))), 470 * max(-1, min(1, 1.35 * math.sin(a))); b0 = P(x, 590, z); sw = P(-math.sin(a), 0, math.cos(a))
        for m in range(7): t = m / 6; q = b0 + UP * (30 + H * t) + sw * 34 * math.sin(4.2 * t + i) - P(x, 0, z) * 0.16 * t; (fill(w, q, W.unit(P(math.cos(a), 0.1, math.sin(a))), W.unit(UP + sw * 0.5 * math.cos(4.2 * t + i)), (66 * (1 - t) ** 0.7 + 14, 24, H / 6 * 0.86), W.BLUE if m == 0 or (m == 6) else FLAMES, "it had got to the roof", 446, 1130) if np.linalg.norm(q) < 1115 else None)
    for i in range(20):
        a = math.tau * i / 20; d = P(math.cos(a), math.sin(a), 0); H = 90 + 60 * ((i * 0.618) % 1)
        for m in range(4): t = m / 3; q = d * (410 + 14 * m) + P(0, 0, -470) * 0.0 - Z * (330 + 60 * m) + UP * (H * t); (fill(w, q, W.unit(d * 0.3 - Z), W.unit(d * 0.4 + UP - Z * 0.3), (52 * (1 - t) + 14, 13, H / 3 * 0.86 + 10), FLAMES if m else W.BLUE, "it was coming out of the windows", 446, 1130) if np.linalg.norm(q) > 470 else None)
    # the houses next door, he had those as well after
    for e in (-1, 1):
        for r in range(9):
            y = -700 + 84 * r; [fill(w, q, -Z, X, (76, 12, 92), W.BLUE if (r % 3 == 1 and i % 2) else BUCKETS if r < 8 else FLAMES, "the people next door sold him theirs as well", 446, 1130) for i in range(4) for q in [P(e * (560 + 99 * i), y, -480 + 75 * i)] if np.linalg.norm(q) < 1100]
    # there is the street and they have got a row of buckets and they are just standing there
    FY = -815
    for r in range(8):
        for i in range(17): x, z = -768 + 96 * i, -740 + 96 * r; q = P(x + 48 * (r % 2), FY, z); (fill(w, q, UP, X, (89, 10, 89), W.BLUE if (i + 3 * r) % 8 == 0 else BUCKETS if (i + r) % 3 else HOUSES, "it was a street in Rome", 446, 1130) if np.linalg.norm(q) < 1115 else None)
    for i in range(11):
        x = -640 + 118 * i; c = P(x, FY + 8, -520 + 14 * (i % 2)); f = -Z
        if np.linalg.norm(c) > 1100 or i in (6, 7): continue
        man(w, c, UP, f, BUCKETS, 0.95, ((0.15, 0.12), (0.15, 0.12)), 0.0, part="they stood in a row"); hd(c + UP * 187, 28, f, W.BLUE, BUCKETS, "they stood in a row", False)
        b0 = c + P(38, 24, -46); [fill(w, b0 + P(math.cos(b), 0, math.sin(b)) * 27, P(math.cos(b), -0.15, math.sin(b)), UP, (17, 9, 44), W.BLUE if n % 3 == 0 else FLAMES, "they had got buckets and everything", 446, 1130) for n in range(7) for b in [math.tau * n / 7]]
    for (x0, e) in ((-740, 1),): [rod(P(x0 + 210 + s_ * 34, FY + 20, -610), P(x0 + 320 + s_ * 34, 60, -540), 15, BUCKETS, "they had got a ladder", 50) for s_ in (-1, 1)]; [fill(w, P(x0 + 210 + 110 * t, FY + 20 + 855 * t, -610 + 70 * t), -Z, X, (13, 13, 52), W.BLUE, "they had got a ladder", 446, 1130) for t in [(j_ + 0.5) / 13 for j_ in range(13)]]
    c = P(70, FY + 8, -650); f = W.unit(P(0.9, 0, -0.45)); man(w, c, UP, f, HOUSES, 1.45, ((1.35, 1.0), (0.6, 0.3)), 0.1, part="he said a bit less than that"); hd(c + UP * 284, 41, f, W.BLUE, W.BLUE, "he said a bit less than that", False); s_ = W.unit(np.cross(UP, f)); [fill(w, c + UP * (52 + 40 * m) + (f * math.cos(b) + s_ * math.sin(b)) * (74 - 8 * m), W.unit(f * math.cos(b) + s_ * math.sin(b)), UP, (math.tau * (74 - 8 * m) / 9 * 0.88, 10, 38), W.BLUE if n % 3 == 0 else HOUSES, "he said a bit less than that", 446, 1130) for m in range(4) for n in range(9) for b in [math.tau * n / 9]]; ball(c + UP * 208 + f * 138, P(28, 34, 28), FLAMES, "he had it with him in a bag", 19, 10)
    c = P(300, FY + 8, -600); f = W.unit(P(-0.9, 0, -0.45)); man(w, c, UP, f, FLAMES, 1.15, ((0.7, 2.3), (0.7, 2.3)), 0.5, part="it was his house and he said no"); hd(c + UP * 225, 34, f, W.BLUE, FLAMES, "it was his house and he said no", False)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he said a bit less than that", "it was his house and he said no", "they stood in a row", "they had got buckets and everything", "he had it with him in a bag", "it had got to the roof", "they had got a ladder")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "street": eye([0, 100, -1950], [0, 0, 0], 66),
    "offer": eye([-150, -420, -1700], [170, -660, -600], 38),
    "roof": eye([800, 950, -1300], [0, 520, 0], 50),
}
PARTS = {"nucleus": "Campfires", "membrane": "Gaslights", "cytoplasm": ("Star", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Macrochelys", "Charge", 4), ("WeaverBird", "Time", 4), ("Silverfish", "Mass", 4), ("Mudskipper", "Space", 4), ("Crayfish", "Charge", 2))]
HIVES = []
